using Microsoft.Extensions.Logging.Abstractions;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Database.Lightning.Store;
using SharpMUSH.Library.Models;
using SharpMUSH.Library.Services.Interfaces;
using SharpMUSH.Plugins.Scene.Import;

if (args is not [var step and ("accounts" or "scenes" or "boards" or "tickets" or "characters" or "choices" or "rooms" or "check" or "list"), var path, .. var rest] || !Directory.Exists(path)
	|| step != "check" && rest.Length != 1)
{
	Console.Error.WriteLine("Usage: accounts <world> <parent number> | scenes <world> <scenes.jsonl.gz> | boards <world> <boards.jsonl.gz> | tickets <world> <boards.jsonl.gz> | characters <world> <characters.jsonl.gz> | choices <world> <characters.jsonl.gz> | rooms <world> <rooms.jsonl.gz> | list <world> <file> | check <world> [file for the poses]");
	return 2;
}

MarkupRegistry.Default = MarkupRegistry.Empty.WithAnsi();
await using var world = new LightningDatabase(NullLogger<LightningDatabase>.Instance,
	new LightningStoreOptions { Path = path, MapSize = 64L << 30 }, new NoPasswords(), relations: null);
return step switch
{
	"accounts" => await Accounts.ImportAsync(world, int.Parse(rest[0].TrimStart('#'))),
	"scenes" => await Scenes.ImportAsync(new LightningSceneStorage(world), rest[0]),
	"boards" => await Boards.ImportAsync(world, rest[0]),
	"tickets" => await Tickets.ImportAsync(world, rest[0]),
	"characters" => await Characters.ImportAsync(world, rest[0]),
	"choices" => await Choices.ImportAsync(world, rest[0]),
	"rooms" => await Rooms.ImportAsync(world, rest[0]),
	"list" => await Listing.WriteAsync(world, rest[0]),
	_ => await Check.PrintAsync(new LightningSceneStorage(world), rest.FirstOrDefault())
};

/// <summary>The store asks for a password service only when it makes or changes a character, which this never does.</summary>
internal sealed class NoPasswords : IPasswordService
{
	public string HashPassword(string pw) => throw new NotSupportedException();
	public bool PasswordIsValid(string pw, string hash) => throw new NotSupportedException();
	public ValueTask SetPassword(SharpPlayer user, string hashedPassword) => throw new NotSupportedException();
	public string GenerateRandomPassword() => throw new NotSupportedException();
	public bool NeedsRehash(string hash) => throw new NotSupportedException();
	public ValueTask RehashPasswordAsync(SharpPlayer player, string plaintext) => throw new NotSupportedException();
}
