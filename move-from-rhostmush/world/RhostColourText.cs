using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;

namespace SharpMUSH.Library.Services.DatabaseConversion.Rhost;

/// <summary>
/// Reads finished text that RhostMUSH wrote its colour codes into (<c>%ch%crRuby%cn waves.</c>), such as a scene
/// line kept in a SQL database, into styled spans.
/// </summary>
/// <remarks>
/// <para>Colour, and the characters Rhost writes as <c>%&lt;u2019&gt;</c>, are all that is read. The text is never evaluated: brackets, <c>%#</c>, <c>%r</c> and everything else stay
/// the characters they are, because the game had already evaluated the line when it stored it. For softcode, which
/// is still to be evaluated, use <see cref="Softcode.ColourSubstitutionRewriter"/>.</para>
/// <para>Codes are <c>%c</c> or <c>%x</c> with a letter (a capital colours the background), <c>0x</c> and two hex
/// digits for one of the 256 terminal colours (<c>0X</c> for the background), or <c>&lt;#rrggbb&gt;</c> and
/// <c>&lt;r g b&gt;</c>. A capital <c>%C</c> or <c>%X</c> colours the background too. A code stays on until <c>%cn</c> or the end of the text. One that names no colour stays
/// as text.</para>
/// </remarks>
public static partial class RhostColourText
{
	/// <summary><paramref name="text"/> with its colour codes turned into styled spans.</summary>
	public static MString Read(string text)
	{
		// An escape character in the source could start a terminal sequence of its own, such as a link.
		var plain = ControlCharacters().Replace(text, string.Empty);
		if (!Code().IsMatch(plain)) return MarkupText.Plain(plain);

		return AnsiEscapeParser.Parse(Code().Replace(plain, code => code.Groups["character"].Success ? Character(code)
			: Escape(code) is { } sgr ? $"\u001b[{sgr}m" : code.Value));
	}

	/// <summary>The character a code such as <c>%&lt;233&gt;</c> or <c>%&lt;u2019&gt;</c> stands for; none for a control character.</summary>
	private static string Character(Match code)
	{
		var written = code.Groups["character"].ValueSpan;
		var value = written[0] is 'u' or 'U'
			? int.Parse(written[1..], NumberStyles.HexNumber, CultureInfo.InvariantCulture)
			: int.Parse(written, CultureInfo.InvariantCulture);
		return !Rune.IsValid(value) || value < 32 && value is not ('\n' or '\t') || value is >= 127 and < 160 ? string.Empty : new Rune(value).ToString();
	}

	/// <summary>The ANSI SGR parameters <paramref name="code"/> stands for, or null when it names no colour.</summary>
	private static string? Escape(Match code)
	{
		if (code.Groups["letter"] is { Success: true, ValueSpan: [var letter] })
			return Letter(IsUpper(code) ? char.ToUpperInvariant(letter) : letter);

		if (code.Groups["index"].Success)
		{
			var layer = code.Groups["layer"].ValueSpan is "X" ? 48 : 38;
			return $"{layer};5;{int.Parse(code.Groups["index"].ValueSpan, NumberStyles.HexNumber, CultureInfo.InvariantCulture)}";
		}

		var ground = IsUpper(code) ? 48 : 38;
		if (code.Groups["hex"].Success)
		{
			var rgb = int.Parse(code.Groups["hex"].ValueSpan, NumberStyles.HexNumber, CultureInfo.InvariantCulture);
			return $"{ground};2;{rgb >> 16};{(rgb >> 8) & 0xFF};{rgb & 0xFF}";
		}

		var channels = code.Groups["channel"].Captures
			.Select(channel => int.Parse(channel.ValueSpan, CultureInfo.InvariantCulture)).ToArray();
		return channels.All(channel => channel <= 255) ? $"{ground};2;{string.Join(';', channels)}" : null;
	}

	/// <summary>A code typed with two percent signs is read as one, so the letter is not always second.</summary>
	private static bool IsUpper(Match code) => char.IsUpper(code.ValueSpan.TrimStart('%')[0]);

	private static string? Letter(char letter) => letter switch
	{
		'n' or 'N' => "0",
		'h' or 'H' => "1",
		'u' or 'U' => "4",
		'f' or 'F' => "5",
		'i' or 'I' => "7",
		_ => "xrgybmcw".IndexOf(letter) is >= 0 and var foreground ? $"{30 + foreground}"
			: "XRGYBMCW".IndexOf(letter) is >= 0 and var background ? $"{40 + background}"
			: null
	};

	[GeneratedRegex(@"%<(?<character>\d{3}|[uU][0-9a-fA-F]{4,6})>|(?<!%)%?%[cCxX](?:0(?<layer>[xX])(?<index>[0-9a-fA-F]{2})|<\s*\#?(?<hex>[0-9a-fA-F]{6})\s*>|<\s*(?<channel>\d{1,3})\s+(?<channel>\d{1,3})\s+(?<channel>\d{1,3})\s*>|(?<letter>[a-zA-Z]))")]
	private static partial Regex Code();

	[GeneratedRegex(@"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]")]
	private static partial Regex ControlCharacters();
}
