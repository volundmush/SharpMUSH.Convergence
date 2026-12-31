namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>Reads the scenes back the way the game does and prints counts to compare with the source database's.</summary>
internal static class Check
{
	public static async Task<int> PrintAsync(LightningSceneStorage scenes, string? listing)
	{
		var types = new SortedDictionary<string, int>();
		var statuses = new SortedDictionary<string, int>();
		await using var lines = listing is null ? StreamWriter.Null : new StreamWriter(listing);
		int total = 0, live = 0, authored = 0, styled = 0, leftover = 0, members = 0, former = 0, misplaced = 0, longest = 0;
		long first = long.MaxValue, last = 0;
		foreach (var scene in await scenes.ListScenesAsync("recent", count: int.MaxValue))
		{
			total++;
			statuses[scene.Status] = statuses.GetValueOrDefault(scene.Status) + 1;
			await lines.WriteLineAsync(System.Text.Json.JsonSerializer.Serialize(new[]
				{ scene.Id, scene.Meta.GetValueOrDefault("title"), scene.Meta.GetValueOrDefault("summary"), scene.Meta.GetValueOrDefault("outcome") }));
			if (await scenes.GetMembersAsync(scene.Id) is IReadOnlyList<SceneMember> cast) members += cast.Count;
			if (scene.Meta.GetValueOrDefault(LightningSceneStorage.FormerMembersKey) is { } gone) former += gone.Split('|').Length;
			if (await scenes.GetPosesAsync(scene.Id) is not IReadOnlyList<ScenePose> all) continue;
			var poses = all.Where(pose => !pose.IsDeleted).ToList();
			longest = Math.Max(longest, poses.Count);
			if (poses.Count != scene.PoseCount) misplaced++;
			foreach (var pose in poses)
			{
				live++;
				await lines.WriteLineAsync(System.Text.Json.JsonSerializer.Serialize(new object?[] { scene.Id, pose.CreatedAt, pose.Type, pose.AuthorName, pose.AuthorDbref, pose.ShowAsName, pose.Content }));
				types[pose.Type] = types.GetValueOrDefault(pose.Type) + 1;
				if (pose.AuthorDbref is not null) authored++;
				(first, last) = (Math.Min(first, pose.CreatedAt), Math.Max(last, pose.CreatedAt));
				if (MarkupTextSerializer.Deserialize(pose.Markup).Runs.Length > 0) styled++;
				if (pose.Content.Contains("%ch", StringComparison.OrdinalIgnoreCase) || pose.Content.Contains("%cn", StringComparison.OrdinalIgnoreCase)) leftover++;
			}
		}

		var stored = scenes.CountStored();
		Console.WriteLine($"Stored: {stored.Scenes} scenes, {stored.Poses} poses, {stored.Deleted} of them deleted.");
		Console.WriteLine($"Listed scenes: {total} ({string.Join(", ", statuses.Select(s => $"{s.Key} {s.Value}"))}), {members} members, {former} former members, {misplaced} with a wrong pose count.");
		Console.WriteLine($"Live poses: {live} ({string.Join(", ", types.Select(t => $"{t.Key} {t.Value}"))}), {authored} by a character in the game, longest scene {longest}.");
		Console.WriteLine($"Dates {DateTimeOffset.FromUnixTimeMilliseconds(first):u} to {DateTimeOffset.FromUnixTimeMilliseconds(last):u}. {styled} styled, {leftover} still showing a colour code.");
		return 0;
	}
}
