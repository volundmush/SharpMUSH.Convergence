using System.Globalization;
using System.IO.Compression;
using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;
using SharpMUSH.Library.Models.IdSets;
using SharpMUSH.Library.Services.DatabaseConversion.Rhost;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>What the boards and the tickets both need: the archive, a package's objects, people, and writes.</summary>
internal sealed class Moving
{
	private readonly LightningDatabase _world;
	private readonly Dictionary<string, AnySharpObject> _refs;
	private readonly Dictionary<int, AnySharpObject> _byNumber;
	private readonly ILookup<(long, string), AnySharpObject> _byCreation;
	private readonly SharpObjectFlag _noCommand;

	private Moving(LightningDatabase world, Dictionary<string, AnySharpObject> refs, List<AnySharpObject> objects, SharpPlayer owner, SharpObjectFlag noCommand)
	{
		_world = world;
		_refs = refs;
		_byNumber = objects.ToDictionary(found => found.Object().DBRef.Number);
		_byCreation = objects.ToLookup(found => (found.Object().CreationTime / 1000, found.Object().Name.ToUpperInvariant()));
		Owner = owner;
		_noCommand = noCommand;
	}

	public SharpPlayer Owner { get; }

	public IEnumerable<AnySharpObject> Players => _byNumber.Values.Where(found => found is SharpPlayer);

	public IEnumerable<AnySharpObject> Rooms => _byNumber.Values.Where(found => found is SharpRoom);

	public AnySharpObject this[string reference] => _refs[reference];

	public static async Task<Moving?> OpenAsync(LightningDatabase world, string package)
	{
		List<AnySharpObject> objects = [];
		await foreach (var found in world.GetAllTypedObjectsAsync()) objects.Add(found);
		var byNumber = objects.ToDictionary(found => found.Object().DBRef.Number);
		var refs = (await world.GetPackageObjectsAsync(package))
			.Where(record => DBRef.TryParse(record.Objid, out var named) && byNumber.ContainsKey(named!.Value.Number))
			.ToDictionary(record => record.Ref, record => byNumber[DBRef.Parse(record.Objid).Number]);
		if (!refs.TryGetValue(package, out var main))
		{
			Console.Error.WriteLine($"This world has no {package} package. Start the server once and install it, then stop the server.");
			return null;
		}

		return new Moving(world, refs, objects, await main.Object().Owner.WithCancellation(CancellationToken.None), (await world.GetObjectFlagAsync("NO_COMMAND"))!);
	}

	public static IEnumerable<JsonElement> Read(string archive, params string[] kinds)
	{
		using var reader = new StreamReader(new GZipStream(File.OpenRead(archive), CompressionMode.Decompress));
		while (reader.ReadLine() is { } line)
		{
			var entry = JsonDocument.Parse(line).RootElement;
			if (kinds.Contains(entry.GetProperty("kind").GetString())) yield return entry;
		}
	}

	/// <summary>
	/// The object a person of the archive is here: the one with their number when it was made in the same second, else
	/// the one with their name made in that second. One that is gone keeps its old number, which nothing else can match.
	/// </summary>
	public string Person(JsonElement person) => Find(person) is { } found
		? found.Object().DBRef.ToString()
		: person.GetProperty("ref").GetString()!.Split(':') is [var number, { Length: > 0 } made] ? $"{number}:{made}000" : string.Empty;

	public AnySharpObject? Find(JsonElement person)
	{
		if (person.GetProperty("ref").GetString()!.TrimStart('#').Split(':') is not [var bareNumber, var bareMade]
			|| !int.TryParse(bareNumber, out var number) || !long.TryParse(bareMade, out var made)) return null;
		if (_byNumber.TryGetValue(number, out var same) && same.Object().CreationTime / 1000 == made) return same;
		return _byCreation[(made, person.GetProperty("name").GetString()!.ToUpperInvariant())].ToArray() is [var moved] ? moved : null;
	}

	/// <summary>A person's key in the jobs package's attribute names: their objid without #, and _ for the colon.</summary>
	public string Key(JsonElement person) => Person(person).TrimStart('#').Replace(':', '_');

	/// <summary>A thing inside <paramref name="place"/>, as the packages make theirs.</summary>
	public async Task<AnySharpObject> MakeAsync(string name, AnySharpObject place, AnySharpObject? parent, long? made = null)
	{
		var container = place is SharpThing within ? (AnySharpContainer)within : throw new InvalidOperationException("Things go inside things.");
		var at = await _world.CreateThingAsync(name, container, Owner, container, made * 1000);
		if (await _world.GetObjectNodeAsync(at) is not AnySharpObject thing) throw new InvalidOperationException($"{at} was not made.");
		if (parent is not null) await _world.SetObjectParent(thing, parent);
		await _world.SetObjectFlagAsync(thing, _noCommand);
		return thing;
	}

	/// <summary>What is inside <paramref name="place"/>, in the order it was made.</summary>
	public async Task<List<AnySharpObject>> ContentsAsync(AnySharpObject place)
	{
		List<AnySharpObject> held = [];
		await foreach (var at in _world.GetContentRefsAsync(place.Object().DBRef))
			if (await _world.GetObjectNodeAsync(at) is AnySharpObject found) held.Add(found);
		return [.. held.OrderBy(found => found.Object().DBRef.Number)];
	}

	/// <summary>Writes the attributes that have a value; an empty one is an attribute the packages leave unset.</summary>
	public async Task WriteAsync(AnySharpObject target, params IEnumerable<(string Name, MString Value)> attributes)
		=> await WriteAsync(target.Object().DBRef, attributes);

	public async Task WriteAsync(DBRef target, params IEnumerable<(string Name, MString Value)> attributes)
	{
		var writes = attributes.Where(attribute => attribute.Value.Length > 0)
			.Select(attribute => new AttributeWrite(attribute.Name.Split('`'), attribute.Value, Owner, [])).ToArray();
		if (!await _world.SetAttributesAsync(target, writes)) throw new InvalidOperationException($"{target} took no attributes.");
	}

	public async Task<string> ValueAsync(AnySharpObject held, string attribute)
	{
		var value = string.Empty;
		await foreach (var found in _world.GetAttributeAsync(held.Object().DBRef, attribute.Split('`'))) value = found.Value.ToPlainText();
		return value;
	}

	/// <summary>An attribute's value with its styling; empty when there is none.</summary>
	public async Task<MString> TextAsync(AnySharpObject held, string attribute)
	{
		var value = MarkupText.Empty;
		await foreach (var found in _world.GetAttributeAsync(held.Object().DBRef, attribute.Split('`'))) value = found.Value;
		return value;
	}

	public async Task FlagAsync(AnySharpObject target, string attribute, string flag)
	{
		if (!await _world.SetAttributeFlagAsync(target.Object(), attribute.Split('`'), (await _world.GetAttributeFlagAsync(flag))!))
			throw new InvalidOperationException($"{target.Object().DBRef}/{attribute} did not take {flag}.");
	}

	/// <summary>Flags the root of a package's own tree on a character, so only staff code changes it.</summary>
	public async Task ProtectAsync(AnySharpObject target, string root)
	{
		await FlagAsync(target, root, "wizard");
		await FlagAsync(target, root, "no_command");
	}

	/// <summary>Whether any player has one of <paramref name="attributes"/>.</summary>
	public async Task<bool> HasAnyAsync(params string[] attributes)
	{
		foreach (var player in Players)
			foreach (var attribute in attributes)
				if ((await TextAsync(player, attribute)).Length > 0) return true;
		return false;
	}

	public async Task LockAsync(AnySharpObject target, string name, string key)
		=> await _world.SetLockAsync(target.Object(), name, new SharpLockData { LockString = key, Creator = Owner.Object.DBRef });

	public async Task AddIdsAsync(DBRef holder, string set, IEnumerable<long> ids)
	{
		List<IdBox> runs = [];
		long? first = null, last = null;
		foreach (var id in ids.Distinct().Order())
		{
			if (id == last + 1) { last = id; continue; }
			if (first is { } from) runs.Add(new IdBox(new IdRange(from, last!.Value)));
			first = last = id;
		}

		if (first is null) return;
		runs.Add(new IdBox(new IdRange(first.Value, last!.Value)));
		if (await _world.ChangeIdSetAsync(new IdSetRef(holder, set), IdSelection.Of([.. runs]), IdSetChange.Add) is Error<string> error)
			throw new InvalidOperationException($"{set}: {error.Value}");
	}

	public static MString Text(JsonElement entry, string name) => RhostColourText.Read(entry.GetProperty(name).GetString()!.TrimEnd());

	public static MString Plain(string text) => MarkupText.Plain(text);

	public static MString Plain(long number) => MarkupText.Plain(number.ToString(CultureInfo.InvariantCulture));
}
