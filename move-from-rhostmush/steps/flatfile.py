"""Reads the RhostMUSH flatfile."""
import re

world = {}
DESCRIPTION = "#6"


def objects(path):
    """Every object of the flatfile by its number: its name, place, parent, and attributes ("a")."""
    data = open(path, "rb").read().decode("utf-8", "replace")
    # A line that ends in \r goes on in the next one, unless the value itself ends in \r and the next line is the file's:
    # an attribute's number with a value after it, or the end of an object. SharpMUSH's import reads it the same way.
    data = re.sub(r"\r\n(?=>\d+\n(?!>\d+\n|<\n)|<\n(?:!\d+\n|\*\*\*END))", "\n", data)
    lines = re.split(r"(?<!\r)\n", data)
    names, found, at = {}, {}, 0
    while not lines[at].startswith("!"):
        if lines[at].startswith("+A"):
            names[int(lines[at][2:])] = lines[at + 1].split(":", 1)[1]
            at += 1
        at += 1
    while lines[at].startswith("!"):
        thing = {"n": int(lines[at][1:]), "name": lines[at + 1], "loc": int(lines[at + 2])}
        at += 7
        depth = lines[at].count("(") - lines[at].count(")")
        at += 1
        while depth > 0:
            depth += lines[at].count("(") - lines[at].count(")")
            at += 1
        if not re.fullmatch(r"-?\d+", lines[at]):
            at += 1
        thing["parent"] = int(lines[at + 1])
        flags = int(lines[at + 3])
        thing["player"] = flags & 7 == 3
        thing["gone"] = bool(flags & 0x1000) or thing["loc"] == -1 and thing["parent"] == -1
        at += 15
        while lines[at] != "-1":
            at += 1
        at += 1
        thing["a"] = {}
        while lines[at] != "<":
            number, value = int(lines[at][1:]), lines[at + 1]
            at += 2
            while not (lines[at][:1] in "><" and re.fullmatch(r">\d+|<", lines[at])):
                value += "\n" + lines[at]
                at += 1
            value = re.sub(r"^\x01-?\d*:-?\d+:", "", value)
            # RhostMUSH misread such a line when it loaded its own flatfile: the number of the next attribute became the
            # last line of a post, and that attribute was lost. The number is no part of the post.
            if (stray := re.search(r"\r\n>(\d+)$", value)) and names.get(int(stray[1]), "").startswith("P_"):
                value = value[:stray.start()]
            thing["a"][names.get(number, f"#{number}")] = value.replace("\r\n", "\n").replace("\r", "\n")
        at += 1
        found[thing["n"]] = thing
    return found


def person(ref):
    """"#5:1728840419", and the name now; the seconds are looked up when only the number was kept."""
    number, _, made = ref.lstrip("#").partition(":")
    held = world.get(int(number))
    now = held["a"].get("__OBJID_INTERNAL", "") if held else ""
    made = made or now
    return {"ref": f"#{number}:{made}", "name": held["name"] if held and now == made else ""}


def text(value):
    """The author typed %r for a line break and the game kept some as typed."""
    return re.sub(r"(?<!\d)%r", "\n", value, flags=re.I)
