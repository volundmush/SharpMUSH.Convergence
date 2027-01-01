using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>Reads the boards and the jobs back out of the packages' objects, one JSON line each, for check_boards.py.</summary>
internal static class Listing
{
	private static readonly string[] Trees = [.. Characters.FileTrees.Select(tree => tree + "**"), "MULTIDESC**", "PROFILE**", "SHORTDESC**", "COLORS**", "TZ", "DESCRIBE", "INFO.DESC.*"];

	public static async Task<int> WriteAsync(LightningDatabase world, string file)
	{
		if (await Moving.OpenAsync(world, "bboards") is not { } boards || await Moving.OpenAsync(world, "jobs") is not { } jobs) return 1;
		await using var lines = new StreamWriter(file);
		var things = 0;
		foreach (var (held, kind) in (await UnderAsync(boards, boards["store"])).Select(found => (found, "board"))
			.Concat((await jobs.ContentsAsync(jobs["store"])).Select(found => (found, "job"))))
		{
			var values = new SortedDictionary<string, string>(StringComparer.Ordinal);
			await foreach (var attribute in world.GetAttributesAsync(held.Object().DBRef, "**"))
				values[attribute.LongName!] = attribute.Value.ToPlainText();
			var place = held is SharpThing thing ? (await thing.Location.WithCancellation(CancellationToken.None)).Object().DBRef.ToString() : null;
			await lines.WriteLineAsync(JsonSerializer.Serialize(new { kind, at = held.Object().DBRef.ToString(), name = held.Object().Name, made = held.Object().CreationTime, place, values }));
			things++;
		}

		foreach (var found in await PlayersAsync(world))
		{
			var values = new SortedDictionary<string, string>(StringComparer.Ordinal);
			foreach (var tree in Trees)
				await foreach (var attribute in world.GetAttributesAsync(found.Object.DBRef, tree))
					values[attribute.LongName!] = attribute.Value.ToPlainText();
			var account = AccountHolders.ForAccount((await world.GetAccountForCharacterAsync(found.Object.DBRef))?.Id);
			if (account is { } holder) values["ACCOUNT"] = holder.ToString();
			if (account is { } zoned)
				foreach (var tree in (string[])["TZ", "PREF`COLORS**", "COLORS**"])
					await foreach (var attribute in world.GetAttributesAsync(zoned, tree)) values["ACCOUNT`" + attribute.LongName] = attribute.Value.ToPlainText();
			await lines.WriteLineAsync(JsonSerializer.Serialize(new { kind = "player", at = found.Object.DBRef.ToString(), name = found.Object.Name, made = found.Object.CreationTime, values }));
			things++;
		}

		if (await Moving.OpenAsync(world, "roomdesc") is { } rooms)
			foreach (var found in rooms.Rooms)
			{
				var values = new SortedDictionary<string, string>(StringComparer.Ordinal);
				foreach (var tree in (string[])["ROOMDESC**", "DESCRIBE"])
					await foreach (var attribute in world.GetAttributesAsync(found.Object().DBRef, tree)) values[attribute.LongName!] = attribute.Value.ToPlainText();
				if (!values.ContainsKey("ROOMDESC")) continue;
				await lines.WriteLineAsync(JsonSerializer.Serialize(new { kind = "room", at = found.Object().DBRef.ToString(), name = found.Object().Name, made = found.Object().CreationTime, values }));
				things++;
			}

		foreach (var package in (string[])["watch", "alts"])
		{
			if (await Moving.OpenAsync(world, package) is not { } kept) continue;
			var values = new SortedDictionary<string, string>(StringComparer.Ordinal);
			await foreach (var attribute in world.GetAttributesAsync(kept["store"].Object().DBRef, "**")) values[attribute.LongName!] = attribute.Value.ToPlainText();
			await lines.WriteLineAsync(JsonSerializer.Serialize(new { kind = package, values }));
		}

		Console.WriteLine($"{things} objects listed.");
		return 0;
	}

	private static async Task<List<SharpPlayer>> PlayersAsync(LightningDatabase world)
	{
		List<SharpPlayer> players = [];
		await foreach (var player in world.GetAllPlayersAsync()) players.Add(player);
		return players;
	}

	private static async Task<List<AnySharpObject>> UnderAsync(Moving move, AnySharpObject place)
	{
		List<AnySharpObject> all = [];
		foreach (var held in await move.ContentsAsync(place)) all.AddRange([held, .. await UnderAsync(move, held)]);
		return all;
	}
}
