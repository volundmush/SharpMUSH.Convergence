using System.Text.Json;
using System.Text.RegularExpressions;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>Puts the alt groups, the accounts' own watch lists and the name colours where the alts, watch and colors packages keep theirs.</summary>
internal static partial class Choices
{
	public static async Task<int> ImportAsync(LightningDatabase world, string archive)
	{
		if (await Moving.OpenAsync(world, "alts") is not { } alts || await Moving.OpenAsync(world, "watch") is not { } watch
			|| await Moving.OpenAsync(world, "colors") is not { } colors) return 1;
		await foreach (var held in world.GetAttributesAsync(alts["store"].Object().DBRef, "ACCOUNT`*"))
		{
			Console.Error.WriteLine($"The Alts Store holds choices already ({held.LongName}). Run this once, before anybody plays.");
			return 1;
		}

		var lost = await GroupsAsync(world, alts, [.. Moving.Read(archive, "alt")]);
		lost += await WatchesAsync(world, watch, [.. Moving.Read(archive, "accountwatch")]);
		lost += await ColoursAsync(world, colors, [.. Moving.Read(archive, "color")]);
		lost += await NamesAsync(colors, [.. Moving.Read(archive, "names")]);
		Console.WriteLine($"{lost} entries belong to characters who are not in this world.");
		return 0;
	}

	/// <summary>
	/// A character with the number 0 showed nobody, so it is kept off the account's public list. An account where every
	/// character had 0 keeps a private list, which is how an account starts.
	/// </summary>
	private static async Task<int> GroupsAsync(LightningDatabase world, Moving move, IReadOnlyList<JsonElement> entries)
	{
		var lost = 0;
		List<(int Account, string Objid, int Group)> members = [];
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is { } who && await AccountAsync(world, who) is { } account)
				members.Add((account, who.Object().DBRef.ToString(), entry.GetProperty("group").GetInt32()));
			else lost++;
		}

		var listed = members.GroupBy(member => member.Account).Where(account => account.Any(member => member.Group > 0)).ToArray();
		foreach (var account in listed)
		{
			var branch = $"ACCOUNT`NODE_ACCOUNTS_{account.Key}";
			await move.WriteAsync(move["store"], (branch, Reference(account.Key)), (branch + "`PUBLIC", Moving.Plain(1)));
			await move.WriteAsync(move["store"], account.Where(member => member.Group is 0).Select(member => ($"{branch}`HIDDEN`{Key(member.Objid)}", Moving.Plain(member.Objid))));
			await move.WriteAsync(move["store"], account.Where(member => member.Group > 1).Select(member => ($"{branch}`GROUP`{Key(member.Objid)}", Moving.Plain(member.Group))));
		}

		Console.WriteLine($"alts: {listed.Length} accounts with a public list, {listed.Sum(account => account.Count(member => member.Group > 1))} characters in a group of their own, {listed.Sum(account => account.Count(member => member.Group is 0))} kept off a list");
		return lost;
	}

	private static async Task<int> WatchesAsync(LightningDatabase world, Moving move, IReadOnlyList<JsonElement> entries)
	{
		int lost = 0, watched = 0;
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is not { } who || await AccountAsync(world, who) is not { } account)
			{
				lost++;
				continue;
			}

			await move.WriteAsync(move["store"], ($"ACCOUNT`{account}", Reference(account)));
			foreach (var target in entry.GetProperty("targets").EnumerateArray().Select(move.Find))
			{
				if (target is null)
				{
					lost++;
					continue;
				}

				// The package refuses someone on the account itself.
				if (await AccountAsync(world, target) == account) continue;
				var objid = target.Object().DBRef.ToString();
				await move.WriteAsync(move["store"], ($"ACCOUNT`{account}`WATCH`{Key(objid)}", Moving.Plain(who.Object().DBRef.ToString())),
					($"WATCH`{Key(objid)}", Moving.Plain(objid)), ($"WATCH`{Key(objid)}`ACCOUNT`{account}", Moving.Plain(1)));
				watched++;
			}
		}

		Console.WriteLine($"account watch lists: {entries.Count}, {watched} people watched");
		return lost;
	}

	private static async Task<int> ColoursAsync(LightningDatabase world, Moving move, IReadOnlyList<JsonElement> entries)
	{
		var lost = 0;
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is not { } who || await AccountAsync(world, who) is not { } account)
			{
				lost++;
				continue;
			}

			var name = $"PREF`COLORS`NAMES`{entry.GetProperty("group").GetString()}";
			if (entry.GetProperty("person") is { ValueKind: JsonValueKind.Object } person)
			{
				if (move.Find(person) is not { } coloured)
				{
					lost++;
					continue;
				}

				name = $"COLORS`PERSON`{Key(coloured.Object().DBRef.ToString())}";
			}

			await move.WriteAsync(AccountHolders.For(account), (name, Moving.Plain(entry.GetProperty("tone").GetString()!)));
		}

		Console.WriteLine($"colours: {entries.Count}");
		return lost;
	}

	/// <summary>The names the package itself would take: well formed, no common word, and nobody else's.</summary>
	private static async Task<int> NamesAsync(Moving move, IReadOnlyList<JsonElement> entries)
	{
		int lost = 0, refused = 0, kept = 0;
		var most = int.Parse(await move.ValueAsync(move["colors"], "DATA`NAMES`MOST"));
		var common = (await move.ValueAsync(move["colors"], "DATA`SMALLWORDS")).Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries).ToHashSet(StringComparer.OrdinalIgnoreCase);
		var owners = move.Players.OfType<AnySharpObject>()
			.SelectMany(player => (player is SharpPlayer { Aliases: { } aliases } ? aliases : []).Prepend(player.Object().Name).Select(name => (Name: name, player.Object().DBRef.Number)))
			.ToLookup(owner => owner.Name, owner => owner.Number, StringComparer.OrdinalIgnoreCase);
		foreach (var entry in entries)
		{
			if (move.Find(entry.GetProperty("who")) is not { } who)
			{
				lost++;
				continue;
			}

			var wanted = entry.GetProperty("names").EnumerateArray().Select(name => name.GetString()!).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
			var good = wanted.Where(name => name.Length is >= 2 and <= 40 && Shape().IsMatch(name) && !common.Contains(name)
				&& owners[name].All(number => number == who.Object().DBRef.Number)).Take(most).Order(StringComparer.OrdinalIgnoreCase).ToArray();
			kept += good.Length;
			refused += wanted.Length - good.Length;
			await move.WriteAsync(who, ("COLORS`NAMES", Moving.Plain(string.Join('|', good))));
		}

		Console.WriteLine($"other names: {kept} on {entries.Count} characters, {refused} left out: another player's name, a common word, or not a name");
		return lost;
	}

	private static async Task<int?> AccountAsync(LightningDatabase world, AnySharpObject who)
		=> (await world.GetAccountForCharacterAsync(who.Object().DBRef))?.Id is { } id && int.TryParse(id[(id.IndexOf('/') + 1)..], out var key) ? key : null;

	private static MString Reference(int account) => Moving.Plain(AccountHolders.Prefix + account);

	private static string Key(string objid) => objid.TrimStart('#').Replace(':', '_');

	[GeneratedRegex(@"^[\p{L}\p{N}][\p{L}\p{N} '._-]*[\p{L}\p{N}]$")]
	private static partial Regex Shape();
}
