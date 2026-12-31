using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Extensions;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>Puts the descriptions saved on rooms where the roomdesc package keeps its own.</summary>
internal static class Rooms
{
	public static async Task<int> ImportAsync(LightningDatabase world, string archive)
	{
		if (await Moving.OpenAsync(world, "roomdesc") is not { } move) return 1;
		var entries = Moving.Read(archive, "room").ToArray();
		var rooms = entries.GroupBy(entry => entry.GetProperty("who").GetProperty("ref").GetString())
			.Select(held => (Room: move.Find(held.First().GetProperty("who")), Entries: held.ToArray())).ToArray();
		foreach (var (room, _) in rooms)
			if (room is not null && (await move.TextAsync(room, "ROOMDESC")).Length > 0)
			{
				Console.Error.WriteLine("Some rooms have saved descriptions already. Run this once, before anybody saves one.");
				return 1;
			}

		int saved = 0, shown = 0, lost = 0;
		var root = Moving.Plain(await move.ValueAsync(move["roomdesc"], "DATA`ROOT"));
		foreach (var (found, held) in rooms)
		{
			if (found is not { } room)
			{
				lost += held.Length;
				continue;
			}

			await move.WriteAsync(room, ("ROOMDESC", root));
			await move.ProtectAsync(room, "ROOMDESC");
			foreach (var (entry, index) in held.Select((entry, index) => (entry, index)))
			{
				var branch = $"ROOMDESC`ENTRY`{index + 1}`";
				// The imported attribute is softcode here, as DESCRIBE is.
				var text = await move.TextAsync(room, $"INFO.DESC.{entry.GetProperty("id").GetString()}.BODY");
				if (text.Length == 0) throw new InvalidOperationException($"A saved description of {room.Object().DBRef} is missing in this world.");
				await move.WriteAsync(room, (branch + "NAME", Moving.Text(entry, "name")), (branch + "TEXT", text),
					(branch + "BY", Moving.Plain(move.Person(entry.GetProperty("by")))), (branch + "AT", Moving.Plain(entry.GetProperty("at").GetInt64())));
				saved++;
				if (!entry.GetProperty("shown").GetBoolean()) continue;
				await move.WriteAsync(room, ("ROOMDESC`SHOWN", Moving.Plain(index + 1)), ("DESCRIBE", text));
				shown++;
			}
		}

		Console.WriteLine($"{saved} descriptions, {shown} of them shown, {lost} on rooms that are not in this world.");
		return 0;
	}
}
