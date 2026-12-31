using System.Globalization;
using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;
using SharpMUSH.Library.Services.DatabaseConversion.Rhost;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>
/// Puts the characters' info and sheet files, saved descriptions, finger fields, short descriptions, time zones and watch
/// lists where the info, multidescer, finger, time and watch packages keep theirs.
/// </summary>
internal static class Characters
{
	internal static readonly string[] FileTrees =
		["INFOFILE", "PINFOFILE", "ABIFILE", "COPFILE", "RESFILE", "NPCFILE", "EXTFILE", "COMFILE", "APPLICATIONFILE"];

	/// <summary>What the info package writes at the root of a kind it has no note of its own for.</summary>
	private const string RootNote = "One branch per file: NAME, TEXT, SET, BY, LOCKED, LOCKEDAT, SUMMARY, ORDER, VALUE. Written by the Info Files object.";

	public static async Task<int> ImportAsync(LightningDatabase world, string archive)
	{
		if (await Moving.OpenAsync(world, "info") is not { } move || await Moving.OpenAsync(world, "watch") is not { } watch
			|| await Moving.OpenAsync(world, "multidescer") is not { } descriptions || await Moving.OpenAsync(world, "finger") is null
			|| await Moving.OpenAsync(world, "time") is null) return 1;
		if (await move.HasAnyAsync([.. FileTrees, "MULTIDESC"]))
		{
			Console.Error.WriteLine("Some characters have files or descriptions already. Run this once, before anybody plays.");
			return 1;
		}

		var lost = 0;
		var kinds = new Dictionary<string, Func<AnySharpObject, IReadOnlyList<JsonElement>, Task>>
		{
			["file"] = (who, files) => FilesAsync(move, move["info"], who, files),
			["piece"] = (who, pieces) => PiecesAsync(descriptions, descriptions["multidescer"], who, pieces),
			["field"] = (who, fields) => FieldsAsync(move, who, fields),
			["short"] = (who, texts) => ShortAsync(move, who, texts[0])
		};
		foreach (var (kind, write) in kinds)
		{
			var entries = Moving.Read(archive, kind).ToArray();
			foreach (var held in entries.GroupBy(entry => entry.GetProperty("who").GetProperty("ref").GetString()))
			{
				if (move.Find(held.First().GetProperty("who")) is { } who) await write(who, [.. held]);
				else lost += held.Count();
			}

			Console.WriteLine($"{kind}: {entries.Length}");
		}

		lost += await ZonesAsync(world, move, [.. Moving.Read(archive, "zone")]);
		Console.WriteLine($"last on: {await LastOnAsync(move)}");
		lost += await WatchesAsync(watch, [.. Moving.Read(archive, "watch")]);
		Console.WriteLine($"{lost} entries belong to characters who are not in this world.");
		return 0;
	}

	private static async Task FilesAsync(Moving move, AnySharpObject package, AnySharpObject who, IReadOnlyList<JsonElement> files)
	{
		foreach (var group in files.GroupBy(file => file.GetProperty("tree").GetString()!))
		{
			var note = await move.ValueAsync(package, $"DATA`ROOT`{group.Key}");
			await move.WriteAsync(who, (group.Key, Moving.Plain(note.Length > 0 ? note : RootNote)));
			await move.ProtectAsync(who, group.Key);
			await move.WriteAsync(who, group.SelectMany((file, index) =>
			{
				var branch = $"{group.Key}`{index + 1}`";
				var locked = file.GetProperty("locker") is { ValueKind: JsonValueKind.Object };
				return new (string, MString)[]
				{
					(branch + "NAME", Moving.Text(file, "name")),
					(branch + "TEXT", Moving.Text(file, "text")),
					(branch + "SUMMARY", Moving.Text(file, "summary")),
					(branch + "ORDER", Moving.Plain(file.GetProperty("order").GetString()!)),
					(branch + "VALUE", Moving.Plain(file.GetProperty("value").GetString()!)),
					(branch + "SET", Moving.Plain(file.GetProperty("at").GetInt64())),
					(branch + "BY", Moving.Plain(move.Person(file.GetProperty("by")))),
					(branch + "LOCKED", Moving.Plain(locked ? move.Person(file.GetProperty("locker")) : string.Empty)),
					(branch + "LOCKEDAT", locked ? Moving.Plain(file.GetProperty("locked").GetInt64()) : MarkupText.Empty)
				};
			}));
		}
	}

	/// <summary>
	/// A saved description becomes a piece in the slot for whole descriptions. Its text is the imported attribute, which
	/// is softcode here as DESCRIBE is. The one the character wears now is worn here too.
	/// </summary>
	private static async Task PiecesAsync(Moving move, AnySharpObject package, AnySharpObject who, IReadOnlyList<JsonElement> pieces)
	{
		await move.WriteAsync(who, ("MULTIDESC", Moving.Plain(await move.ValueAsync(package, "DATA`ROOT"))));
		await move.ProtectAsync(who, "MULTIDESC");
		var worn = 0;
		foreach (var (piece, index) in pieces.Select((piece, index) => (piece, index)))
		{
			var branch = $"MULTIDESC`PIECE`{index + 1}`";
			var text = await move.TextAsync(who, $"INFO.DESC.{piece.GetProperty("id").GetString()}.BODY");
			if (text.Length == 0) throw new InvalidOperationException($"A saved description of {who.Object().DBRef} is missing in this world.");
			await move.WriteAsync(who, (branch + "NAME", Moving.Text(piece, "name")), (branch + "SLOT", Moving.Plain("whole")), (branch + "TEXT", text));
			if (piece.GetProperty("worn").GetBoolean()) worn = index + 1;
		}

		if (worn == 0) return;
		var code = Moving.Plain($"[u(%!/MULTIDESC`PIECE`{worn}`TEXT)]");
		await move.WriteAsync(who, ("MULTIDESC`WORN", Moving.Plain(worn)), ("MULTIDESC`LAST", code), ("DESCRIBE", code));
	}

	private static async Task FieldsAsync(Moving move, AnySharpObject who, IReadOnlyList<JsonElement> fields)
	{
		// A PROFILE of the player's own would be shown to everybody as the root of the fields.
		if (await move.TextAsync(who, "PROFILE") is { Length: > 0 } before)
			await move.WriteAsync(who, ("PROFILE-BEFORE", before), ("PROFILE", Moving.Plain("Finger fields, one leaf each.")));
		await move.WriteAsync(who, fields.Select(field => ("PROFILE`" + field.GetProperty("key").GetString(), Moving.Text(field, "text"))));
		await move.FlagAsync(who, "PROFILE", "visual");
		foreach (var field in fields.Where(field => !field.GetProperty("hidden").GetBoolean()))
			await move.FlagAsync(who, "PROFILE`" + field.GetProperty("key").GetString(), "visual");
	}

	/// <summary>+shortdesc. A SHORTDESC the character set by hand, which the old command did not read, is kept beside it.</summary>
	private static async Task ShortAsync(Moving move, AnySharpObject who, JsonElement entry)
	{
		var text = Moving.Text(entry, "text");
		var before = await move.TextAsync(who, "SHORTDESC");
		if (before.Length > 0 && before.ToPlainText() != text.ToPlainText()) await move.WriteAsync(who, ("SHORTDESC-BEFORE", before));
		await move.WriteAsync(who, ("SHORTDESC", text));
	}

	/// <summary>An account gets the zone chosen for it, else the one most of its characters have; a character with another keeps its own.</summary>
	private static async Task<int> ZonesAsync(LightningDatabase world, Moving move, IReadOnlyList<JsonElement> entries)
	{
		int lost = 0, own = 0, accounts = 0;
		List<(AnySharpObject Who, string Zone, string? Chosen, string? Account)> zones = [];
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is not { } who) lost++;
			else zones.Add((who, entry.GetProperty("zone").GetString()!, entry.GetProperty("account").GetString(), (await world.GetAccountForCharacterAsync(who.Object().DBRef))?.Id));
		}

		foreach (var account in zones.GroupBy(zone => zone.Account))
		{
			var shared = account.Key is null ? null : account.First().Chosen ?? account.GroupBy(zone => zone.Zone).MaxBy(same => same.Count())!.Key;
			if (shared is not null && AccountHolders.ForAccount(account.Key) is { } holder)
			{
				await move.WriteAsync(holder, ("TZ", Moving.Plain(shared)));
				accounts++;
			}

			foreach (var zone in account.Where(zone => zone.Zone != shared))
			{
				await move.WriteAsync(zone.Who, ("TZ", Moving.Plain(zone.Zone)));
				own++;
			}
		}

		Console.WriteLine($"zone: {entries.Count}, on {accounts} accounts, {own} characters with their own");
		return lost;
	}

	/// <summary>The old game kept when a character was last on in GAME.LASTON; +finger and +who read LASTLOGOUT.</summary>
	private static async Task<int> LastOnAsync(Moving move)
	{
		var dated = 0;
		foreach (var player in move.Players)
		{
			if (!long.TryParse(await move.ValueAsync(player, "GAME.LASTON"), out var at) || at <= 0) continue;
			if ((await move.TextAsync(player, "LASTLOGOUT")).Length > 0) continue;
			await move.WriteAsync(player, ("LASTLOGOUT", Moving.Plain(DateTimeOffset.FromUnixTimeSeconds(at).ToString("ddd MMM dd HH:mm:ss yyyy", CultureInfo.InvariantCulture))));
			foreach (var flag in (string[])["wizard", "locked", "no_clone"]) await move.FlagAsync(player, "LASTLOGOUT", flag);
			dated++;
		}

		return dated;
	}

	private static async Task<int> WatchesAsync(Moving move, IReadOnlyList<JsonElement> entries)
	{
		var lost = 0;
		Dictionary<string, List<string>> watchers = [], lists = [];
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is not { } who)
			{
				lost++;
				continue;
			}

			var watcher = who.Object().DBRef.ToString();
			foreach (var target in entry.GetProperty("targets").EnumerateArray().Select(move.Find).OfType<AnySharpObject>().Select(found => found.Object().DBRef.ToString()).Distinct())
			{
				if (target == watcher) continue;
				ListOf(lists, watcher).Add(target);
				ListOf(watchers, target).Add(watcher);
			}
		}

		foreach (var person in lists.Keys.Union(watchers.Keys))
		{
			var branch = $"WATCH`{person.TrimStart('#').Replace(':', '_')}";
			await move.WriteAsync(move["store"], (branch, Moving.Plain(person)),
				(branch + "`LIST", Moving.Plain(string.Join(' ', lists.GetValueOrDefault(person, [])))),
				(branch + "`BY", Moving.Plain(string.Join(' ', watchers.GetValueOrDefault(person, [])))));
		}

		Console.WriteLine($"watch: {entries.Count} lists, {lists.Values.Sum(list => list.Count)} people watched");
		return lost;
	}

	private static List<string> ListOf(Dictionary<string, List<string>> held, string key)
		=> held.TryGetValue(key, out var list) ? list : held[key] = [];
}
