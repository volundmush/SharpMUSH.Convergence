using SharpMUSH.Library.DiscriminatedUnions;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>Puts a scene archive into the world. Running it again adds only what is missing.</summary>
internal static class Scenes
{
	public static async Task<int> ImportAsync(LightningSceneStorage scenes, string archive)
	{
		var header = await SceneArchive.ReadHeaderAsync(archive);
		var highest = 0L;
		// Every line is read before anything is written, so a damaged archive changes nothing.
		await foreach (var entry in SceneArchive.ReadAsync(archive))
		{
			if (entry is ArchivedSceneLog log && LightningSceneStorage.KeptNumber(log.Scene.Id) is { } number) highest = Math.Max(highest, number);
		}

		await scenes.ReserveSceneNumbersAsync(highest, CancellationToken.None);
		var known = scenes.ImportedScenes(header.Source);
		var objects = scenes.ObjectsByCreation();
		int added = 0, skipped = 0, renumbered = 0, poses = 0;
		await foreach (var entry in SceneArchive.ReadAsync(archive))
		{
			switch (entry)
			{
				case ArchivedPlot plot:
					await scenes.ImportPlotAsync(header.Source, plot, objects, CancellationToken.None);
					break;
				case ArchivedSceneLog log when known.Contains(log.Scene.Id):
					skipped++;
					break;
				case ArchivedSceneLog log:
					if (await scenes.ImportSceneAsync(header, log, objects, CancellationToken.None) != log.Scene.Id) renumbered++;
					added++;
					poses += log.Poses.Count;
					break;
			}
		}

		Console.WriteLine($"Scenes: {added} added with {poses} poses, {renumbered} under a new number, {skipped} there already.");
		return 0;
	}
}
