using SharpMUSH.Library.Services.DatabaseConversion.Rhost;
using System.IO.Compression;
using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>How the text of a scene archive marks its colour.</summary>
[JsonConverter(typeof(JsonStringEnumConverter<SceneArchiveColour>))]
public enum SceneArchiveColour
{
	/// <summary>No colour: every character is the text.</summary>
	[JsonStringEnumMemberName("none")]
	None,

	/// <summary>ANSI escape sequences.</summary>
	[JsonStringEnumMemberName("ansi")]
	Ansi,

	/// <summary>RhostMUSH's <c>%c</c> and <c>%x</c> codes (<see cref="RhostColourText"/>).</summary>
	[JsonStringEnumMemberName("rhostmush")]
	RhostMush
}

/// <summary>
/// The first line of a scene archive. <paramref name="Source"/> names the game the scenes come from; with a scene's
/// own id it tells the import which scenes it already has.
/// </summary>
public sealed record SceneArchiveHeader(string Format, int Version, string Source, SceneArchiveColour Colour = SceneArchiveColour.None)
{
	public const string FormatName = "sharpmush-scenes";
	public const int CurrentVersion = 1;
}

/// <summary>
/// Someone the archive names. <paramref name="Objid"/> is the object they were in the old game
/// (<c>#12:1720565836</c>, creation time in seconds), or null for a name alone.
/// </summary>
public sealed record ArchivedPerson(string Name, string? Objid = null);

/// <summary>A member of an archived scene, with the role they had: <c>owner</c>, <c>participant</c> or another word.</summary>
public sealed record ArchivedMember(string Name, string? Objid = null, string Role = "participant", DateTimeOffset? Joined = null);

public sealed record ArchivedPlot(string Id, string Title, string Description = "", ArchivedPerson? Owner = null,
	DateTimeOffset? Created = null, DateTimeOffset? Updated = null);

/// <summary>A scene. The poses on the lines after it, up to the next scene, are its poses, in order.</summary>
public sealed record ArchivedScene(string Id, string Title, DateTimeOffset Created, string Status = "finished", bool Public = true,
	string Summary = "", ArchivedPerson? Owner = null, DateTimeOffset? LastActivity = null, DateTimeOffset? Scheduled = null)
{
	public IReadOnlyList<ArchivedMember> Members { get; init; } = [];

	/// <summary>The ids of the archive's plots the scene belongs to.</summary>
	public IReadOnlyList<string> Plots { get; init; } = [];

	/// <summary>Anything else kept with the scene, such as its <c>outcome</c> or <c>playercap</c>.</summary>
	public IReadOnlyDictionary<string, string> Details { get; init; } = new Dictionary<string, string>();
}

/// <summary>
/// One pose. <paramref name="ShowAs"/> is the name it was posed under when that is not the author's own.
/// </summary>
public sealed record ArchivedPose(ArchivedPerson Author, DateTimeOffset Created, string Text, string Type = PoseTypes.InCharacter,
	string ShowAs = "", bool Deleted = false)
{
	/// <summary>Anything else kept with the pose, such as the <c>channel</c> it was said on.</summary>
	public IReadOnlyDictionary<string, string> Details { get; init; } = new Dictionary<string, string>();
}

/// <summary>One line of an archive after its header: exactly one of the three.</summary>
public sealed record SceneArchiveLine(ArchivedPlot? Plot = null, ArchivedScene? Scene = null, ArchivedPose? Pose = null);

/// <summary>A scene with its poses, as the import stores it: all of it or none.</summary>
public sealed record ArchivedSceneLog(ArchivedScene Scene, IReadOnlyList<ArchivedPose> Poses);

/// <summary>A line of an archive that could not be read. The message names the line and is safe to show.</summary>
public sealed class SceneArchiveException(int line, string reason) : Exception($"Line {line}: {reason}");

/// <summary>
/// Reads a scene archive: JSON Lines, gzipped or not, that starts with a <see cref="SceneArchiveHeader"/>. The file is
/// read as a stream, so an archive of any length needs only the memory of its longest scene.
/// </summary>
public static class SceneArchive
{
	private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
	{
		UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
		RespectNullableAnnotations = true,
		RespectRequiredConstructorParameters = true
	};

	public static async Task<SceneArchiveHeader> ReadHeaderAsync(string path, CancellationToken ct = default)
	{
		using var reader = Open(path);
		return ReadHeader(await reader.ReadLineAsync(ct));
	}

	/// <summary>
	/// The archive's plots and scenes, in the order they come. Throws <see cref="SceneArchiveException"/> at the first
	/// line that cannot be read.
	/// </summary>
	public static async IAsyncEnumerable<SceneArchiveEntry> ReadAsync(string path, [EnumeratorCancellation] CancellationToken ct = default)
	{
		using var reader = Open(path);
		ReadHeader(await reader.ReadLineAsync(ct));

		ArchivedScene? scene = null;
		List<ArchivedPose> poses = [];
		var number = 1;
		while (await reader.ReadLineAsync(ct) is { } text)
		{
			number++;
			if (string.IsNullOrWhiteSpace(text)) continue;
			switch (Parse<SceneArchiveLine>(text, number))
			{
				case { Pose: { } pose, Scene: null, Plot: null }:
					if (scene is null) throw new SceneArchiveException(number, "a pose comes before any scene.");
					if (PoseTypes.Normalize(pose.Type) is Error<string> refused) throw new SceneArchiveException(number, refused.Value);
					poses.Add(pose);
					break;
				case { Scene: { } next, Pose: null, Plot: null }:
					if (string.IsNullOrWhiteSpace(next.Id)) throw new SceneArchiveException(number, "a scene has no id.");
					if (scene is not null) yield return new ArchivedSceneLog(scene, poses);
					(scene, poses) = (next, []);
					break;
				case { Plot: { } plot, Scene: null, Pose: null }:
					if (string.IsNullOrWhiteSpace(plot.Id)) throw new SceneArchiveException(number, "a plot has no id.");
					yield return plot;
					break;
				default:
					throw new SceneArchiveException(number, "a line holds one plot, scene or pose.");
			}
		}

		if (scene is not null) yield return new ArchivedSceneLog(scene, poses);
	}

	/// <summary>An archive's text as styled text, its line endings as the game keeps them.</summary>
	public static MarkupText Styled(string text, SceneArchiveColour colour)
	{
		var lines = text.ReplaceLineEndings("\n");
		return colour switch
		{
			SceneArchiveColour.RhostMush => RhostColourText.Read(lines),
			SceneArchiveColour.Ansi => MarkupString.Ansi.AnsiEscapeParser.Parse(lines),
			_ => MarkupText.Plain(lines)
		};
	}

	private static StreamReader Open(string path)
	{
		var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 16, FileOptions.SequentialScan);
		var gzipped = file.ReadByte() == 0x1F && file.ReadByte() == 0x8B;
		file.Position = 0;
		return new StreamReader(gzipped ? new GZipStream(file, CompressionMode.Decompress) : file);
	}

	private static SceneArchiveHeader ReadHeader(string? line)
	{
		const string expected = "this is not a scene archive: the first line must be its header.";
		if (string.IsNullOrWhiteSpace(line)) throw new SceneArchiveException(1, expected);
		SceneArchiveHeader header;
		try
		{
			header = Parse<SceneArchiveHeader>(line, 1);
		}
		catch (SceneArchiveException)
		{
			throw new SceneArchiveException(1, expected);
		}

		if (header.Format != SceneArchiveHeader.FormatName) throw new SceneArchiveException(1, expected);
		if (header.Version != SceneArchiveHeader.CurrentVersion)
			throw new SceneArchiveException(1, $"this server reads version {SceneArchiveHeader.CurrentVersion} of the format, and the archive is version {header.Version}.");
		return string.IsNullOrWhiteSpace(header.Source)
			? throw new SceneArchiveException(1, "the header does not name the game the scenes come from.")
			: header;
	}

	/// <summary>The line as <typeparamref name="T"/>. The error says where in the line, never what it holds.</summary>
	private static T Parse<T>(string line, int number)
	{
		try
		{
			return JsonSerializer.Deserialize<T>(line, Options) ?? throw new SceneArchiveException(number, "the line is empty.");
		}
		catch (JsonException error)
		{
			var place = string.IsNullOrEmpty(error.Path) || error.Path == "$" ? "it is not valid JSON" : $"{error.Path[2..]} cannot be read";
			throw new SceneArchiveException(number, $"{place}.");
		}
	}
}

/// <summary>What an archive holds after its header: a plot, or a scene with its poses.</summary>
public union SceneArchiveEntry(ArchivedPlot, ArchivedSceneLog);
