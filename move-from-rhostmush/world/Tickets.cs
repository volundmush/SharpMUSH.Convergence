using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Authorization;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>
/// Writes the tickets of the archive as the jobs package keeps its own jobs. A ticket keeps its number, replies and
/// outcomes become messages, and everything else that happened becomes a line in the job's log.
/// </summary>
internal static class Tickets
{
	public static async Task<int> ImportAsync(LightningDatabase world, string archive)
	{
		if (await Moving.OpenAsync(world, "jobs") is not { } move) return 1;
		var store = move["store"];
		if (await move.ValueAsync(store, "COUNTER") is not ("" or "0"))
		{
			Console.Error.WriteLine("There are jobs already. Run this once, before anybody files one, so that the tickets keep their numbers.");
			return 1;
		}

		var (buckets, made) = await BucketsAsync(world, move, archive);
		var now = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
		int jobs = 0, entries = 0, open = 0, highest = 0, marks = 0;
		List<(string, MString)> index = [];
		foreach (var ticket in Moving.Read(archive, "ticket"))
		{
			var number = ticket.GetProperty("id").GetInt32();
			var filed = ticket.GetProperty("at").GetInt64();
			var due = ticket.GetProperty("due").GetInt64();
			var owner = move.Person(ticket.GetProperty("owner"));
			var events = ticket.GetProperty("events").EnumerateArray().Select(entry => new Event(entry, move.Person(entry.GetProperty("by")))).ToArray();
			var helpers = ticket.GetProperty("helpers").EnumerateArray().Select(move.Person).Append(owner).ToHashSet();
			var outcome = ticket.GetProperty("status").GetString() switch
			{
				"Completed" => "completed",
				"Canceled" => "canceled",
				"Denied" => "denied",
				"Pending" => null,
				var other => throw new InvalidOperationException($"A ticket has the status {other}, which this does not know.")
			};
			var closed = outcome is null ? 0 : events.LastOrDefault(happened => happened.Outcome is not null, events.LastOrDefault())?.At ?? filed;
			var answers = events.Where(happened => happened.Public).ToArray();
			var state = outcome is not null ? "closed" : events.Length == 0 ? "new" : answers is [.., var last] && !helpers.Contains(last.By) ? "player" : "staff";
			var updated = events.Select(happened => happened.At).Append(filed).Max();

			List<(string Name, MString Value)> writes =
			[
				("JOB`NUM", Moving.Plain(number)), ("JOB`BUCKET", Moving.Plain(buckets[ticket.GetProperty("bucket").GetInt32()])),
				("JOB`TITLE", Moving.Text(ticket, "title")), ("JOB`STATE", Moving.Plain(state)), ("JOB`PRIORITY", Moving.Plain("normal")),
				("JOB`FILED`AT", Moving.Plain(filed)), ("JOB`FILED`BY", Moving.Plain(owner)), ("JOB`DUE", Moving.Plain(due)),
				("JOB`TURN`AT", Moving.Plain(closed > 0 ? closed : updated)), ("JOB`UPDATED`AT", Moving.Plain(updated)),
				("JOB`PUBLIC`AT", Moving.Plain(answers.Select(happened => happened.At).Append(filed).Max())),
				// The old answers say nothing about how long staff take here.
				("JOB`STATS`SKIP", Moving.Plain(1)), ("JOB`ENTRIES", Moving.Plain(events.Length + 1)),
				.. Entry(1, "reply", owner, filed, Moving.Text(ticket, "text"), string.Empty)
			];
			if (outcome is not null) writes.AddRange([("JOB`OUTCOME", Moving.Plain(outcome)), ("JOB`CLOSED`AT", Moving.Plain(closed)), ("JOB`STATS`CLOSED", Moving.Plain(1))]);
			// Staff already know which of these are late; without this every handler hears of each one when the server starts.
			if (outcome is null && due < now) writes.Add(("JOB`OVERDUE`FIRED", Moving.Plain(1)));
			if (answers.FirstOrDefault(happened => !helpers.Contains(happened.By)) is { } first) writes.Add(("JOB`ANSWERED`AT", Moving.Plain(first.At)));
			foreach (var (at, happened) in events.Index()) writes.AddRange(Entry(at + 2, happened.Kind, happened.By, happened.At, happened.Text, happened.Action));
			foreach (var handler in ticket.GetProperty("handlers").EnumerateArray()) writes.Add(($"JOB`HANDLER`{move.Key(handler)}", Moving.Plain(Since(events, move.Person(handler), filed))));
			foreach (var helper in ticket.GetProperty("helpers").EnumerateArray()) writes.Add(($"JOB`HELPER`{move.Key(helper)}", Moving.Plain(filed)));
			foreach (var reader in ticket.GetProperty("read").EnumerateArray())
			{
				writes.Add(($"JOB`READ`{move.Key(reader)}", Moving.Plain(reader.GetProperty("at").GetInt64())));
				marks++;
			}

			var job = await move.MakeAsync($"Job {number}", store, null, filed);
			await move.WriteAsync(job, writes);
			index.Add(($"INDEX`{number}", Moving.Plain(job.Object().DBRef.ToString())));
			jobs++;
			entries += events.Length + 1;
			if (outcome is null) open++;
			highest = Math.Max(highest, number);
		}

		await move.WriteAsync(store, [.. index, ("COUNTER", Moving.Plain(highest))]);
		Console.WriteLine($"Jobs: {jobs} with their old numbers, {open} of them open, in {buckets.Count} buckets, {made} of them new. {entries} messages and log lines, {marks} read marks.");
		return 0;
	}

	private sealed class Event
	{
		public Event(JsonElement entry, string by)
		{
			By = by;
			At = entry.GetProperty("at").GetInt64();
			var words = Moving.Text(entry, "text");
			Text = entry.GetProperty("tag").GetString() is { Length: > 0 } tag ? MarkupText.Concat(words, Moving.Plain($"\n\nTag: {tag}")) : words;
			(Kind, Action) = entry.GetProperty("kind").GetString() switch
			{
				"REPLY" => ("reply", string.Empty),
				"COMPLETE" => ("reply", "outcome:completed"),
				"CANCEL" => ("reply", "outcome:canceled"),
				"DENY" => ("reply", "outcome:denied"),
				"CLAIM" or "ASSIGN" => ("action", "claim"),
				"UNCLAIM" => ("action", "unclaim"),
				"ADDHELPER" => ("action", "helper"),
				"ARCHIVE" => ("action", "archive"),
				var other => throw new InvalidOperationException($"A ticket has the event {other}, which this does not know.")
			};
		}

		public string Kind { get; }
		public string Action { get; }
		public string By { get; }
		public long At { get; }
		public MString Text { get; }
		public bool Public => Kind == "reply";
		public string? Outcome => Action.StartsWith("outcome:", StringComparison.Ordinal) ? Action : null;
	}

	private static long Since(Event[] events, string handler, long filed)
		=> events.LastOrDefault(happened => happened.Action == "claim" && happened.By == handler)?.At ?? filed;

	private static (string, MString)[] Entry(int number, string kind, string by, long at, MString text, string action) =>
	[
		($"JOB`ENTRY`{number}`KIND", Moving.Plain(kind)), ($"JOB`ENTRY`{number}`BY", Moving.Plain(by)), ($"JOB`ENTRY`{number}`AT", Moving.Plain(at)),
		($"JOB`ENTRY`{number}`TEXT", text), ($"JOB`ENTRY`{number}`FORMAT", Moving.Plain("softcode")), ($"JOB`ENTRY`{number}`ACTION", Moving.Plain(action))
	];

	/// <summary>The bucket of each old one: ours with that name, or a new one with its permission and role, as +bucket/create makes it.</summary>
	private static async Task<(Dictionary<int, string> Buckets, int Made)> BucketsAsync(LightningDatabase world, Moving move, string archive)
	{
		var main = move["buckets"];
		Dictionary<string, AnySharpObject> held = new(StringComparer.OrdinalIgnoreCase);
		foreach (var found in await move.ContentsAsync(main)) held[found.Object().Name] = found;
		List<(string, MString)> hooks = [];
		foreach (var hook in (await move.ValueAsync(move["jobs"], "DATA`HOOK`NAMES")).Split(' ', StringSplitOptions.RemoveEmptyEntries))
			hooks.Add(($"ON`{hook}", Moving.Plain(await move.ValueAsync(move["jobs"], $"DATA`HOOK`DOC`{hook}"))));
		var acknowledge = Moving.Plain(await move.ValueAsync(move["jobs"], "DATA`CONFIG`ACKNOWLEDGE"));

		Dictionary<int, string> buckets = [];
		var made = 0;
		foreach (var entry in Moving.Read(archive, "bucket"))
		{
			var name = entry.GetProperty("name").GetString()!;
			if (!held.TryGetValue(name, out var bucket))
			{
				made++;
				var slug = name.ToLowerInvariant().Replace(' ', '_').Replace('-', '_');
				var scope = $"softcode.jobs.{slug}";
				bucket = await move.MakeAsync(name, main, main);
				await move.WriteAsync(bucket, [("DESCRIPTION", Moving.Text(entry, "about")), ("SLUG", Moving.Plain(slug)), ("ACKNOWLEDGE", acknowledge), .. hooks]);
				await move.LockAsync(bucket, "file", "#TRUE");
				await move.LockAsync(bucket, "work", $"perm^softcode.jobs.admin|perm^{scope}");
				var at = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
				await world.UpsertCustomPermissionAsync(new CustomPermission(scope, "Jobs", $"Work jobs in the {name} bucket.", at));
				await world.UpsertRoleAsync(new SharpRole
				{
					Slug = $"job-admin-{slug}", Name = $"Job Admin - {name}", Category = "Jobs", CreatedAt = at, UpdatedAt = at,
					Permissions = new Dictionary<string, PermissionState> { [scope] = PermissionState.Allow }
				});
			}

			buckets[entry.GetProperty("number").GetInt32()] = bucket.Object().DBRef.ToString();
		}

		return (buckets, made);
	}
}
