using System.Net.Mail;
using SharpMUSH.Library;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;
using SharpMUSH.Database.Lightning;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>
/// Makes a SharpMUSH account from each of the game's own account objects: things under one parent, with the
/// password hash in <c>_PASSWORD</c>. Each character names its account in <c>_ACCOUNT</c>.
/// </summary>
internal static class Accounts
{
	private const string Password = "_PASSWORD";
	private const string Account = "_ACCOUNT";

	/// <summary>The accounts every SharpMUSH game has.</summary>
	private static readonly HashSet<string> Reserved = new(["admin", "system"], StringComparer.OrdinalIgnoreCase);

	public static async Task<int> ImportAsync(LightningDatabase world, int parent)
	{
		var existing = await world.GetAllAccountsAsync();
		if (existing.Any(account => !Reserved.Contains(account.Username)))
		{
			Console.Error.WriteLine($"This world has {existing.Count} accounts already. Run this once, on a freshly imported world.");
			return 1;
		}

		List<AnySharpObject> objects = [];
		await foreach (var found in world.GetAllTypedObjectsAsync()) objects.Add(found);

		Dictionary<int, (AnySharpObject Object, string? Hash)> accounts = [];
		foreach (var thing in objects.Where(found => found.IsThing))
		{
			if (await ParentAsync(thing) != parent || await thing.HasFlag("RECOVER")) continue;
			accounts[thing.Object().DBRef.Number] = (thing, await ValueAsync(world, thing, Password));
		}

		var linked = new Dictionary<int, List<DBRef>>();
		int players = 0, unlinked = 0;
		foreach (var player in objects.Where(found => found.IsPlayer && found.Object().DBRef.Number != 1))
		{
			if (await player.HasFlag("RECOVER")) continue;
			players++;
			if (await ValueAsync(world, player, Account) is { } value && DBRef.TryParse(value, out var named)
				&& accounts.TryGetValue(named!.Value.Number, out var account)
				&& (named.Value.CreationMilliseconds is not { } created || created / 1000 == account.Object.Object().CreationTime / 1000
					|| created == account.Object.Object().CreationTime / 1000))
			{
				if (!linked.TryGetValue(named.Value.Number, out var characters)) linked[named.Value.Number] = characters = [];
				characters.Add(player.Object().DBRef);
			}
			else unlinked++;
		}

		var names = existing.Select(account => account.Username).Concat(Reserved).ToHashSet(StringComparer.OrdinalIgnoreCase);
		int emails = 0, noPassword = 0, renamed = 0, count = 0;
		foreach (var (number, (thing, hash)) in accounts.OrderBy(entry => entry.Key))
		{
			var name = thing.Object().Name.Trim();
			var (wanted, email) = NameOf(name);
			var username = wanted;
			for (var i = 2; !names.Add(username); i++) username = $"{wanted}{i}";
			if (username != wanted)
			{
				renamed++;
				Console.WriteLine($"  The account from #{number} is named {username}: its own name is taken or reserved. Tell its player.");
			}

			var usable = hash?.StartsWith("$6$", StringComparison.Ordinal) == true;
			if (email is not null) emails++;
			if (!usable) noPassword++;
			var made = await world.CreateAccountAsync(username, email, usable ? hash! : string.Empty);
			foreach (var character in linked.GetValueOrDefault(number) ?? [])
			{
				await world.LinkCharacterToAccountAsync(made.Id!, character);
				count++;
			}
		}

		var cleared = 0;
		foreach (var found in objects)
		{
			if (await ValueAsync(world, found, Password) is { } value && value.StartsWith('$')
				&& await world.ClearAttributeAsync(found.Object().DBRef, [Password])) cleared++;
		}

		Console.WriteLine($"Accounts: {accounts.Count} made, {count} characters linked of {players}, {accounts.Keys.Count(number => !linked.ContainsKey(number))} accounts without a character, "
			+ $"{emails} with an email address, {renamed} renamed, {noPassword} without a usable password.");
		Console.WriteLine($"{unlinked} characters are in no account. {Password} was cleared on {cleared} objects.");
		return 0;
	}

	/// <summary>The user name and email address an account object called <paramref name="name"/> gets.</summary>
	private static (string Username, string? Email) NameOf(string name)
	{
		var email = !name.Contains(' ') && MailAddress.TryCreate(name, out var address) && address.Address == name ? name : null;
		return ((email is null ? name : email[..email.LastIndexOf('@')]).Replace('@', '_'), email);
	}

	/// <summary>The account made from an account object with no characters, which is found by its name.</summary>
	public static async Task<SharpAccount?> FindAsync(LightningDatabase world, string name)
		=> await world.GetAccountByUsernameAsync(NameOf(name.Trim()).Username);

	private static async Task<int?> ParentAsync(AnySharpObject found)
		=> await found.Object().Parent.WithCancellation(CancellationToken.None) is AnySharpObject parent ? parent.Object().DBRef.Number : null;

	private static async Task<string?> ValueAsync(LightningDatabase world, AnySharpObject found, string attribute)
	{
		string? value = null;
		await foreach (var held in world.GetAttributeAsync(found.Object().DBRef, [attribute])) value = held.Value.ToPlainText().Trim();
		return value is { Length: > 0 } ? value : null;
	}
}
