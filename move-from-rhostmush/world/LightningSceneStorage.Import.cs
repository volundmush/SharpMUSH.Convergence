using System.Security.Cryptography;
using System.Text;
using SharpMUSH.Library.Plugins.Storage.Lightning;
using SharpMUSH.Plugins.Scene.Import;

namespace SharpMUSH.Plugins.Scene.Storage;

/// <summary>
/// Storing scenes that were played in another game. Unlike a scene played here, an imported one brings its own
/// dates, its deleted poses and the names of people this game has no character for. Each scene is one write, so an
/// import that stops leaves whole scenes, and the next run goes on after them.
/// </summary>
public sealed partial class LightningSceneStorage
{
	/// <summary>The rows of the plugin's own bookkeeping table that say which archived scene became which one here.</summary>
	private const string ImportedKind = "imported";

	/// <summary>The detail that keeps the members an imported scene had who are not in this game.</summary>
	public const string FormerMembersKey = "former cast";

	/// <summary>The highest number an imported scene keeps; a larger one is given a new number.</summary>
	private const long HighestKeptNumber = 1_000_000_000;

	/// <summary>What the import reads of an object's row in the provider's <c>obj</c> table.</summary>
	private sealed record ObjectCreatedRecord
	{
		public string Name { get; init; } = "";
		public long CreationTime { get; init; }
	}

	/// <summary>The scenes of <paramref name="source"/> this game already has, by their id there.</summary>
	public IReadOnlySet<string> ImportedScenes(string source)
	{
		var prefix = Keys.Composite(ImportedKind, source + ":");
		return _accessor.Read(tx => tx.Range(_meta, prefix)
			.Select(entry => Keys.ReadStr(entry.Key.AsSpan(prefix.Length)))
			.ToHashSet(StringComparer.Ordinal));
	}

	/// <summary>How many scenes, poses and deleted poses are stored, listed or not.</summary>
	public (int Scenes, int Poses, int Deleted) CountStored()
		=> _accessor.Read(tx =>
		{
			var deleted = tx.Range(_poses, []).Select(entry => Decode<ScenePoseRecord>(entry.Value).IsDeleted).ToList();
			return (tx.Range(_scenes, []).Count(), deleted.Count, deleted.Count(gone => gone));
		});

	/// <summary>
	/// The game's objects by the second they were created and their name, for finding a character whose number the
	/// database import changed. One that shares both with another object is left out.
	/// </summary>
	public IReadOnlyDictionary<(long Created, string Name), long> ObjectsByCreation()
		=> _accessor.Read(tx => tx.Range(_objects, [])
			.Select(entry => (Number: Keys.ReadDbref(entry.Key), Object: Decode<ObjectCreatedRecord>(entry.Value)))
			.GroupBy(found => CreationKey(found.Object.CreationTime / 1000, found.Object.Name))
			.Where(group => group.Count() == 1)
			.ToDictionary(group => group.Key, group => group.Single().Number));

	/// <summary>
	/// Moves the scene counter past <paramref name="highest"/>, so a scene that needs a new number does not take one
	/// a later scene of the same archive would have kept.
	/// </summary>
	public async Task ReserveSceneNumbersAsync(long highest, CancellationToken ct)
		=> await _accessor.WriteAsync(tx =>
		{
			var key = Keys.Str("scene_id");
			var last = tx.TryGet(_meta, key, out var bytes) ? Keys.ReadDbref(bytes) : 0;
			if (highest <= HighestKeptNumber && highest > last) tx.Put(_meta, key, Keys.Dbref(highest));
			return true;
		}, ct);

	/// <summary>The number <paramref name="sceneId"/> is, when an imported scene could keep it.</summary>
	public static long? KeptNumber(string sceneId)
		=> long.TryParse(sceneId, out var number) && number is > 0 and <= HighestKeptNumber && number.ToString() == sceneId ? number : null;

	/// <summary>Adds an archive's plot, or leaves the one an earlier run added.</summary>
	public async Task ImportPlotAsync(string source, ArchivedPlot plot, IReadOnlyDictionary<(long, string), long> objects, CancellationToken ct)
		=> await _accessor.WriteAsync(tx =>
		{
			var id = ImportedPlotId(source, plot.Id);
			if (tx.TryGet(_plots, Keys.Str(id), out _)) return true;
			var created = plot.Created?.ToUnixTimeMilliseconds() ?? UtcMillis();
			tx.Put(_plots, Keys.Str(id), Encode(new ScenePlotRecord
			{
				Id = id,
				Title = plot.Title,
				Description = plot.Description,
				OwnerDbref = FindPerson(tx, plot.Owner, objects),
				OwnerName = plot.Owner?.Name ?? "",
				CreatedAt = created,
				UpdatedAt = plot.Updated?.ToUnixTimeMilliseconds() ?? created
			}));
			return true;
		}, ct);

	/// <summary>
	/// Adds an archived scene with its members and poses, and answers the number it has here. It keeps the number it
	/// had when that is free. Nobody is told: the scene was played long ago.
	/// </summary>
	public async Task<string> ImportSceneAsync(SceneArchiveHeader archive, ArchivedSceneLog log,
		IReadOnlyDictionary<(long, string), long> objects, CancellationToken ct)
	{
		var texts = log.Poses.Select(pose => MarkupTextSerializer.Serialize(SceneArchive.Styled(pose.Text, archive.Colour))).ToArray();
		return await _accessor.WriteAsync(tx =>
		{
			var id = KeptNumber(log.Scene.Id) is not null && ReadScene(tx, log.Scene.Id) is null
				? log.Scene.Id
				: NextCounter(tx, "scene_id").ToString();
			var former = ImportMembers(tx, id, log.Scene, objects);
			for (var i = 0; i < log.Poses.Count; i++) ImportPose(tx, id, (uint)(i + 1), log.Poses[i], texts[i], objects);
			if (log.Poses.Count > 0) SetPoseSeq(tx, id, (uint)log.Poses.Count);

			var scene = ImportedRecord(tx, id, log, former, objects);
			tx.Put(_scenes, Keys.Str(id), Encode(scene));
			tx.Put(_meta, Keys.Composite(ImportedKind, $"{archive.Source}:{log.Scene.Id}"), Keys.Str(id));
			AddIndex(tx, IdxAll, id);
			AddIndex(tx, StatusIndexKey(scene.Status), id);
			if (scene.ScheduledFor is not null) AddIndex(tx, IdxScheduled, id);
			foreach (var plot in log.Scene.Plots) LinkPlot(tx, ImportedPlotId(archive.Source, plot), id);
			return id;
		}, ct);
	}

	private SceneRecord ImportedRecord(ITx tx, string id, ArchivedSceneLog log, IReadOnlyList<string> former,
		IReadOnlyDictionary<(long, string), long> objects)
	{
		var scene = log.Scene;
		var owner = FindPerson(tx, scene.Owner, objects);
		var meta = scene.Details.Where(detail => detail.Value.Length > 0)
			.ToDictionary(detail => detail.Key.Trim().ToLowerInvariant(), detail => detail.Value);
		if (scene.Title.Length > 0) meta["title"] = scene.Title;
		if (scene.Summary.Length > 0) meta["summary"] = scene.Summary;
		if (former.Count > 0) meta[FormerMembersKey] = string.Join('|', former);

		return new SceneRecord
		{
			Id = id,
			Status = scene.Status.Trim().ToLowerInvariant(),
			IsPublic = scene.Public,
			ScheduledFor = scene.Scheduled?.ToUnixTimeMilliseconds(),
			StartedAt = scene.Created.ToUnixTimeMilliseconds(),
			LastActivityAt = (scene.LastActivity ?? log.Poses.LastOrDefault()?.Created ?? scene.Created).ToUnixTimeMilliseconds(),
			PoseCount = log.Poses.Count(pose => !pose.Deleted),
			OwnerDbref = owner,
			OwnerName = scene.Owner?.Name ?? "",
			StarterDbref = owner,
			StarterName = scene.Owner?.Name ?? "",
			Meta = meta
		};
	}

	/// <summary>Seats the members who are in this game, and answers the names of those who are not.</summary>
	private List<string> ImportMembers(ITx tx, string id, ArchivedScene scene, IReadOnlyDictionary<(long, string), long> objects)
	{
		List<string> former = [];
		foreach (var member in scene.Members)
		{
			if (FindPerson(tx, new ArchivedPerson(member.Name, member.Objid), objects) is not { } number)
			{
				former.Add(member.Name);
				continue;
			}

			var key = Keys.Composite(id, number);
			if (tx.TryGet(_participants, key, out _)) continue;
			tx.Put(_participants, key, Encode(new SceneMemberRecord
			{
				SceneId = id,
				MemberDbref = number,
				MemberName = ObjectName(tx, number) ?? member.Name,
				Role = member.Role.Trim().ToLowerInvariant(),
				GrantedAt = (member.Joined ?? scene.Created).ToUnixTimeMilliseconds()
			}));
			AddIndex(tx, MemberIndexKey(number), id);
		}

		return former;
	}

	private void ImportPose(ITx tx, string sceneId, uint seq, ArchivedPose pose, string markup,
		IReadOnlyDictionary<(long, string), long> objects)
	{
		var poseId = NextCounter(tx, "pose_id").ToString();
		var author = FindPerson(tx, pose.Author, objects);
		var created = pose.Created.ToUnixTimeMilliseconds();
		var key = PoseKey(sceneId, seq);
		tx.Put(_poses, key, Encode(new ScenePoseRecord
		{
			Id = poseId,
			SceneId = sceneId,
			AuthorDbref = author,
			AuthorName = pose.Author.Name,
			ShowAsName = pose.ShowAs,
			Source = "import",
			Type = PoseTypes.Normalize(pose.Type) is string type ? type : PoseTypes.InCharacter,
			Meta = pose.Details.ToDictionary(),
			CreatedAt = created,
			IsDeleted = pose.Deleted,
			CurrentEditSeq = 1
		}));
		tx.Put(_poseIdx, Keys.Str(poseId), key);
		WriteEdit(tx, poseId, 1, author, pose.Author.Name, markup, created);
	}

	/// <summary>
	/// The object <paramref name="person"/> is here: the one with their number when it was created in the same second,
	/// else the one with their name created in that second. A number alone proves nothing, since numbers are reused.
	/// </summary>
	private long? FindPerson(ITx tx, ArchivedPerson? person, IReadOnlyDictionary<(long, string), long> objects)
	{
		if (person?.Objid?.TrimStart('#').Split(':') is not [var bareNumber, var bareCreated]
			|| !long.TryParse(bareNumber, out var number) || !long.TryParse(bareCreated, out var created)) return null;
		if (CreatedAt(tx, number) == created) return number;
		return objects.TryGetValue(CreationKey(created, person.Name), out var moved) && CreatedAt(tx, moved) == created ? moved : null;
	}

	/// <summary>The second <paramref name="number"/> was created, or null when there is no such object.</summary>
	private long? CreatedAt(ITx tx, long number)
		=> tx.TryGet(_objects, Keys.Dbref(number), out var bytes) ? Decode<ObjectCreatedRecord>(bytes).CreationTime / 1000 : null;

	private static (long Created, string Name) CreationKey(long created, string name) => (created, name.ToUpperInvariant());

	/// <summary>An imported plot's id: the same for the same plot every time, and none of the characters ids are split at.</summary>
	private static string ImportedPlotId(string source, string plotId)
		=> Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes($"{source}:{plotId}")))[..32];
}
