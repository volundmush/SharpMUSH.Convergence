"""Old text with its colours: as ansi() to type, and as what a terminal then shows, for the comparisons."""
import re
from game import evaluate, typed
from rhosttext import CHAR, CODE


def coloured(text):
    """Old text as pairs of a character and its colour codes: ("h", "+xterm157") is bold and a colour."""
    pairs, codes, at = [], (), 0
    text = CHAR.sub(lambda m: chr(int(m[2], 16)) if m[1] else chr(int(m[3])), text)
    for code in [*CODE.finditer(text), None]:
        pairs += [(letter, codes) for letter in text[at:code.start() if code else None]]
        if code:
            at, word = code.end(), re.sub(r"^%+[cxCX]", "", code[0])
            if word[:2].lower() == "0x":
                word = f"+xterm{int(word, 16)}"
            elif word[0] == "<":
                inside = word[1:-1].strip()
                word = "#" + (inside.lstrip("#").lower() if len(inside.split()) == 1 else "".join(f"{int(part):02x}" for part in inside.split()))
            if word in "nN":
                codes = ()
            elif len(word) > 1 or word in "xrgybmcw":  # a letter colour, or a full one: the last one shows
                codes = (*[c for c in codes if len(c) == 1 and c not in "xrgybmcw"], word)
            elif word not in codes:
                codes = (*codes, word)
    return pairs


def styled(text):
    """Old text as typed text, with ansi() around each coloured part."""
    said, part, last = "", "", ()
    for letter, codes in [*coloured(text), ("", None)]:
        if codes != last and part:
            part = re.sub("^ | $", "%b", typed(part))  # ansi() leaves out a space at either end
            for code in reversed(last):
                part = f"ansi({code},{part if part.startswith('ansi(') else part})"
            said += f"[{part}]" if last else part
            part = ""
        part, last = part + letter, codes
    return said


def drawn(text):
    """What render(...,ansi) sent, as pairs of a character and what a terminal shows: bold and the rest, and its colour."""
    pairs, on, colour = [], set(), ""
    for code, letter in re.findall(r"\x1b\[([\d;]*)m|([^\x1b])", text):
        if letter:
            pairs.append((letter, tuple(sorted(on)), colour))
            continue
        parts = code.split(";")
        while parts:
            one = parts.pop(0)
            if one in ("", "0"):
                on, colour = set(), ""
            elif one == "38":
                size = 2 if parts[0] == "5" else 4
                colour, parts = ";".join(["38", *parts[:size]]), parts[size:]
            elif 30 <= int(one) <= 37:
                colour = one
            else:
                on.add(one)
    return pairs


def expected(text):
    """Old text as drawn() should give it."""
    pairs = []
    for letter, codes in coloured(text):
        on, colour = set(), ""
        for code in codes:
            if code in "xrgybmcw":
                colour = str(30 + "xrgybmcw".index(code))
            elif code.startswith("+xterm"):
                colour = "38;5;" + code[6:]
                if 8 <= int(code[6:]) <= 15:  # the bright ones are drawn as bold and the plain colour
                    on.add("1")
                    colour = str(int(code[6:]) + 22)
            elif code[0] == "#":
                colour = "38;2;" + ";".join(str(int(code[at:at + 2], 16)) for at in (1, 3, 5))
            else:
                on.add({"h": "1", "u": "4", "f": "5", "i": "7"}.get(code.lower(), code))
        pairs.append((letter, tuple(sorted(on)), colour))
    return pairs


def shown(expression):
    return drawn(evaluate(f"render({expression},ansi)"))
