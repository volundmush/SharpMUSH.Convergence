using System.Text.Json;
using SharpMUSH.Database.Lightning;
using SharpMUSH.Library.Extensions;
using SharpMUSH.Library.Models;

namespace SharpMUSH.Plugins.Scene.Import;

/// <summary>
/// Writes the boards of the archive as the bboards package keeps its own: boards inside its store, posts inside their
/// board, replies as comments on the post, and what each reader has read in the package's id sets.
/// </summary>
internal static class Boards
{
	/// <summary>Until the factions are groups, only staff read their boards.</summary>
	private const string StaffOnly = "role^wizard|perm^softcode.bboards.admin";

	/// <summary>RhostMUSH's architects and everyone above them, which Convergence's staff-written board asked for.</summary>
	private const string ArchitectsUp = "role^architect|role^councilor|role^royalty|role^wizard";

	private sealed class Board
	{
		public required AnySharpObject Object { get; init; }
		public required long Key { get; init; }
		public long Active { get; set; }
		public List<long> Posts { get; } = [];
		public List<long> Comments { get; } = [];
		public List<(long Last, string Post)> Hot { get; } = [];
		public Dictionary<string, long> Numbers { get; } = [];
	}

	private sealed class Post
	{
		public required AnySharpObject Object { get; init; }
		public required Board Board { get; init; }
		public required long Number { get; init; }
		public long Active { get; set; }
		public List<long> Comments { get; } = [];
	}

	/// <summary>The longest name <c>+bbnewgroup</c> takes.</summary>
	private const int MaxName = 40;

	public static async Task<int> ImportAsync(LightningDatabase world, string archive)
	{
		if (await Moving.OpenAsync(world, "bboards") is not { } move) return 1;
		var store = move["store"];
		if (!await ClearStartingBoardsAsync(world, move, store)) return 1;

		long.TryParse(await move.ValueAsync(store, "SEQ"), out var sequence);
		Dictionary<string, long> categories = [];
		Dictionary<int, Board> boards = [];
		List<AnySharpObject> order = [];
		var ofFactions = 0;
		var hooks = await HooksAsync(move);

		foreach (var entry in Moving.Read(archive, "board"))
		{
			// A faction's board is in no category yet: it gets its group's when the group gets the board.
			var ofFaction = entry.GetProperty("faction").ValueKind != JsonValueKind.Null;
			var made = boards[entry.GetProperty("number").GetInt32()] = await NewBoardAsync(entry.GetProperty("name").GetString()!,
				ofFaction ? string.Empty : entry.GetProperty("category").GetString()!);
			await move.WriteAsync(made.Object, ("DESCRIBE", Moving.Text(entry, "about")));
			if (entry.GetProperty("postLock").GetString() is { Length: > 0 } key)
			{
				if (key != "LK.GTEBITTYPE/2" || ofFaction) throw new InvalidOperationException($"A board has the post lock {key}, which this does not know.");
				await move.LockAsync(made.Object, "bbpost", ArchitectsUp);
			}

			if (!ofFaction) continue;
			await move.LockAsync(made.Object, "bbread", StaffOnly);
			ofFactions++;
		}

		await move.WriteAsync(store,
			[("ORDER", Refs(order)), ("CATS", Moving.Plain(string.Join(' ', categories.Values))),
				.. categories.Select(category => ($"CAT`{category.Value}", Moving.Plain(category.Key)))]);

		Dictionary<(int, string), Post> posts = [];
		var now = Moving.Plain(DateTimeOffset.UtcNow.ToUnixTimeSeconds());
		var unsigned = 0;
		foreach (var entry in Moving.Read(archive, "post", "reply"))
		{
			var board = boards[entry.GetProperty("board").GetInt32()];
			var id = entry.GetProperty("id").GetString()!;
			var number = ++sequence;
			var at = entry.GetProperty("at").GetInt64();
			var signed = entry.GetProperty("by").ValueKind != JsonValueKind.Null;
			if (!signed) unsigned++;
			var by = signed ? move.Person(entry.GetProperty("by")) : string.Empty;
			var name = signed ? entry.GetProperty("name").GetString()! : "Unknown";
			board.Numbers[id] = number;
			board.Active = Math.Max(board.Active, at);

			if (entry.GetProperty("kind").GetString() == "post")
			{
				var made = await move.MakeAsync($"Post {number}", board.Object, move["post_proto"], at);
				var title = Moving.Text(entry, "title");
				var edited = entry.GetProperty("edited").GetInt64();
				await move.WriteAsync(made, ("SEQ", Moving.Plain(number)), ("TITLE", title.Length > 0 ? title : Moving.Plain("Untitled post")),
					("BY", Moving.Plain(by)), ("NAME", Moving.Plain(name)), ("AT", Moving.Plain(at)), ("FORMAT", Moving.Plain("mush")),
					("EDITED", edited > at ? Moving.Plain(edited) : MarkupText.Empty),
					("TEXT", Moving.Text(entry, "text")), ("C", Moving.Plain("Comments, one branch per comment, by sequence number.")));
				posts[(entry.GetProperty("board").GetInt32(), id)] = new Post { Object = made, Board = board, Number = number, Active = at };
				board.Posts.Add(number);
				continue;
			}

			var post = posts[(entry.GetProperty("board").GetInt32(), id[..id.IndexOf('.')])];
			var comment = $"C`{number}";
			await move.WriteAsync(post.Object, (comment, Moving.Plain(at)), ($"{comment}`BY", Moving.Plain(by)), ($"{comment}`NAME", Moving.Plain(name)),
				($"{comment}`FORMAT", Moving.Plain("mush")), ($"{comment}`TEXT", Moving.Text(entry, "text")),
				($"{comment}`ROOT", Moving.Plain(number)), ($"{comment}`END", Moving.Plain(number)));
			post.Comments.Add(number);
			post.Active = Math.Max(post.Active, at);
			board.Comments.Add(number);
		}

		foreach (var post in posts.Values)
		{
			var last = post.Comments.LastOrDefault(post.Number);
			await move.WriteAsync(post.Object, ("ACTIVE", Moving.Plain(post.Active)), ("LAST", Moving.Plain(last)),
				("THREAD", Moving.Plain(string.Join(' ', post.Comments))));
			await move.AddIdsAsync(post.Object.Object().DBRef, "bboards_comments", post.Comments);
			if (post.Comments.Count > 0) post.Board.Hot.Add((last, post.Object.Object().DBRef.ToString()));
		}

		foreach (var board in boards.Values)
		{
			await move.WriteAsync(board.Object, ("ACTIVE", board.Active > 0 ? Moving.Plain(board.Active) : now), ("RENUM", Moving.Plain(sequence)),
				("HOT", Moving.Plain(string.Join(' ', board.Hot.OrderBy(post => post.Last).Select(post => post.Post).TakeLast(300)))));
			await move.AddIdsAsync(board.Object.Object().DBRef, "bboards_posts", board.Posts);
			await move.AddIdsAsync(board.Object.Object().DBRef, "bboards_comments", board.Comments);
		}

		await move.WriteAsync(store, ("SEQ", Moving.Plain(sequence)), ("RENUM", Moving.Plain(sequence)));

		var (readers, marks, lost) = await ReadersAsync(world, move, archive, boards);
		Console.WriteLine($"Boards: {boards.Count} in {categories.Count} categories. {ofFactions} of them belong to factions, and only staff may read those for now. "
			+ $"{posts.Count} posts, {posts.Values.Sum(post => post.Comments.Count)} comments, {unsigned} of them with no author or date in the source.");
		Console.WriteLine($"Read marks: {marks} for {readers} readers; {lost} readers were not found.");
		return 0;

		async Task<Board> NewBoardAsync(string name, string category)
		{
			if (name.Length > MaxName || name.AsSpan().ContainsAny('/', '|')) throw new InvalidOperationException("A board name is one the boards don't take.");
			if (category.Length > 0 && !categories.ContainsKey(category)) categories[category] = ++sequence;
			var number = ++sequence;
			var made = await move.MakeAsync(name, store, move["board_proto"]);
			await move.WriteAsync(made, [("KEY", Moving.Plain(number)), ("AT", Moving.Plain(DateTimeOffset.UtcNow.ToUnixTimeSeconds())), ("ACTIVE", Moving.Plain(DateTimeOffset.UtcNow.ToUnixTimeSeconds())),
				("CATEGORY", category.Length > 0 ? Moving.Plain(categories[category]) : MarkupText.Empty),
				("UP", Moving.Plain(store.Object().DBRef.ToString())), .. hooks]);
			order.Add(made);
			return new Board { Object = made, Key = number };
		}
	}

	/// <summary>Marks what each reader had read, and the boards they had left, on their account or their character.</summary>
	private static async Task<(int Readers, int Marks, int Lost)> ReadersAsync(LightningDatabase world, Moving move, string archive, Dictionary<int, Board> boards)
	{
		Dictionary<int, string> accounts = [];
		await foreach (var player in world.GetAllPlayersAsync())
		{
			if (await move.ValueAsync(player, "_ACCOUNT") is { Length: > 0 } value && DBRef.TryParse(value, out var named)
				&& await world.GetAccountForCharacterAsync(player.Object.DBRef) is { } account) accounts.TryAdd(named!.Value.Number, account.Id!);
		}

		int readers = 0, marks = 0, lost = 0;
		foreach (var entry in Moving.Read(archive, "reader"))
		{
			var person = entry.GetProperty("holder");
			var number = int.Parse(person.GetProperty("ref").GetString()!.TrimStart('#').Split(':')[0]);
			var holder = entry.GetProperty("account").GetBoolean()
				? AccountHolders.ForAccount(accounts.GetValueOrDefault(number) ?? (await Accounts.FindAsync(world, person.GetProperty("name").GetString()!))?.Id)
				: move.Find(person) is { } character
					? AccountHolders.ForAccount((await world.GetAccountForCharacterAsync(character.Object().DBRef))?.Id) ?? character.Object().DBRef
					: null;
			if (holder is not { } reader)
			{
				lost++;
				continue;
			}

			var read = entry.GetProperty("read").EnumerateObject()
				.SelectMany(board => board.Value.EnumerateArray().Select(id => boards[int.Parse(board.Name)].Numbers[id.GetString()!])).ToArray();
			await move.AddIdsAsync(reader, "bboards_seen", read);
			await move.WriteAsync(reader, entry.GetProperty("left").EnumerateArray()
				.Select(board => ($"BBOARD`B{boards[board.GetInt32()].Key}`LEFT", Moving.Plain(DateTimeOffset.UtcNow.ToUnixTimeSeconds()))));
			readers++;
			marks += read.Length;
		}

		return (readers, marks, lost);
	}

	/// <summary>Takes away the boards the package starts with. Stops when anybody has posted on one.</summary>
	private static async Task<bool> ClearStartingBoardsAsync(LightningDatabase world, Moving move, AnySharpObject store)
	{
		List<AnySharpObject> starting = [];
		foreach (var found in await move.ContentsAsync(store))
		{
			if ((await move.ContentsAsync(found)).Count > 0)
			{
				Console.Error.WriteLine("The boards hold posts already. Run this once, before anybody uses them.");
				return false;
			}

			starting.Add(found);
		}

		foreach (var board in starting) await world.DeleteObjectAsync(board.Object().DBRef);
		foreach (var category in (await move.ValueAsync(store, "CATS")).Split(' ', StringSplitOptions.RemoveEmptyEntries))
			await world.ClearAttributeAsync(store.Object().DBRef, ["CAT", category]);
		return true;
	}

	/// <summary>The notes on what each hook gets, which every new board carries.</summary>
	private static async Task<(string, MString)[]> HooksAsync(Moving move)
	{
		List<(string, MString)> hooks = [];
		foreach (var hook in (await move.ValueAsync(move["bboards"], "DATA`HOOKS")).Split(' ', StringSplitOptions.RemoveEmptyEntries))
			hooks.Add(($"ON`{hook}", Moving.Plain(await move.ValueAsync(move["bboards"], $"DATA`HOOKDOC`{hook}"))));
		return [.. hooks];
	}

	private static MString Refs(IEnumerable<AnySharpObject> objects) => Moving.Plain(string.Join(' ', objects.Select(found => found.Object().DBRef)));
}
