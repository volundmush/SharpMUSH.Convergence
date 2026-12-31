#!/usr/bin/env python3
"""Makes Convergence's themes in the running game: their wiki pages, casts, holders, files and status.

    MOVE_PASSWORD=... python3 themes.py <flatfile> make|check <server> <account of #1>

The themes package makes them, with the commands staff would type. "check" reads everything back and compares it with
the flatfile. Both print counts only.
"""
import collections, re, sys
import game
from flatfile import DESCRIPTION, objects, person, world
from game import character, evaluate, here, typed
from rhosttext import CHAR, CODE, plain

THEMES = 98  # the object that holds the old themes
FILE = re.compile(r"INFO\.THEME\.(\d+)\.NAME")
flat, check, server, account = sys.argv[1], sys.argv[2] == "check", sys.argv[3], sys.argv[4]
count, different = collections.Counter(), collections.Counter()


def run(command, done="Done:"):
    """The package's answer has to say it is done."""
    game.run(command, done)


def styled(text):
    """Text with colour codes as typed text with ansi() around each coloured part."""
    said, codes, at = "", "", 0
    text = CHAR.sub(lambda m: chr(int(m[2], 16)) if m[1] else chr(int(m[3])), text)
    for code in [*CODE.finditer(text), None]:
        part = typed(text[at:code.start() if code else None])
        said += f"[ansi({codes},{part})]" if codes and part else part
        if code:
            at, letter = code.end(), code[0][-1]
            codes = "" if letter == "n" else codes + letter
    return said


def markdown(text):
    """A description as Markdown that shows the same lines: bold for what was bold or underlined, other colours dropped."""
    text = CHAR.sub(lambda m: chr(int(m[2], 16)) if m[1] else chr(int(m[3])), text)
    paragraphs = []
    bold = False
    for line in text.strip().split("\n"):
        shown, at = "", 0
        line = line.strip()
        for code in [*CODE.finditer(line), None]:
            part = re.sub(r"[\\*_`<>\[\]~|]", r"\\\g<0>", line[at:code.start() if code else None])
            if bold and part.strip():
                part = re.sub(r"^(\s*)(.*?)(\s*)$", r"\1**\2**\3", part)
            shown += part
            if code:
                at, letter = code.end(), code[0][-1].lower()
                bold = letter in "hu" or bold and letter != "n"
        paragraphs.append(re.sub(r"^([#+=-]|\d+[.)])(?=\s|$)", lambda m: m[1][:-1] + "\\" + m[1][-1], shown.strip()))
    # A line break inside a paragraph stays one.
    return re.sub(r"(?<=[^\n])\n(?=[^\n])", "\\\\\n", re.sub(r"\n{3,}", "\n\n", "\n".join(paragraphs)))


def bare(text):
    return " ".join(re.sub(r"\\(?=\n)", "", text).replace("**", "").replace("\\", "").split())


def compare(what, found, wanted):
    count["compared"] += 1
    if found != wanted:
        different[what] += 1


world.update(objects(flat))
old = sorted((held for held in world.values() if held["loc"] == THEMES and not held["gone"]), key=lambda held: held["n"])
game.connect(server, account)

package = evaluate("first(iter(lsearch(all,name,Themes),if(cand(strmatch(name(%i0),Themes),hasattr(%i0,CMD`THEME)),%i0)))")
store = evaluate(f"first(iter(lcon({package}),if(strmatch(name(%i0),Theme Store),num(%i0))))")
if not re.fullmatch(r"#\d+", store):
    sys.exit("This game has no themes package. Install themes from Convergence's package repository first.")
game.meet_everybody()
if not check and evaluate(f"nattr({store}/THEME`*)") != "0":
    sys.exit("This game has themes already. Run this once, before anybody makes one.")

for held in old:
    a, name = held["a"], plain(held["name"]).strip()
    is_ref = lambda ref: re.match(r"#\d+", ref)
    owner = character(a["OWNER"]) if is_ref(a.get("OWNER", "")) else None
    helpers = [found for ref in a.get("ADMINS", "").split() if (found := character(ref)) and found != owner]
    cast = [found for held_by in world.values() if held_by["player"] and not held_by["gone"] and (mine := re.match(r"#(\d+)", held_by["a"].get("GAME.THEME", "")))
            and int(mine[1]) == held["n"] and (found := character(f"#{held_by['n']}"))]
    status = "retired" if a.get("RETIRED") == "1" else "approved" if a.get("APPROVED") == "1" else "waiting"
    text = markdown(a.get(DESCRIPTION, ""))
    born = a.get("__OBJID_INTERNAL", "")
    files = []
    for key in sorted(a, key=lambda key: [int(part) if part.isdigit() else 0 for part in key.split(".")]):
        if found := FILE.fullmatch(key):
            stem = f"INFO.THEME.{found[1]}."
            meta = dict(part.split("~", 1) for part in a[stem + "META"].split("|"))
            files.append({"NAME": a[key].replace("/", "-"), "TEXT": a[stem + "BODY"].strip(), "SUMMARY": a.get(stem + "SUMMARY", "").strip(),
                          "ORDER": a.get(stem + "ORDER", "").strip(), "SET": meta["DateModified"], "BY": character(meta["Author"]) or person(meta["Author"])["ref"] + "000",
                          "LOCKED": (character(meta["LockedBy"]) or "") if "LockedBy" in meta else "", "LOCKEDAT": meta.get("Locked", "") if "LockedBy" in meta else ""})
    if not check:
        run(f"+theme/create {typed(name)}" + (f"={typed(text)}" if text else ""))
        number = evaluate(f"get({store}/NEXT)")
        branch = f"THEME`{number}`"
        if owner:
            run(f"+theme/transfer {typed(name)}={owner}")
        for helper in helpers:
            run(f"+theme/grant {typed(name)}={helper}")
        for member in cast:
            run(f"+theme/add {typed(name)}={member}")
        if a.get("CATEGORY", "").strip():
            run(f"+theme/category {typed(name)}={typed(a['CATEGORY'].strip())}")
        if a.get("SPIREWAY_LINK", "").strip():
            run(f"+theme/spireway {typed(name)}={typed(plain(a['SPIREWAY_LINK']).strip())}")
        if status != "waiting":
            run(f"+theme/approve {typed(name)}")
        if status == "retired":
            run(f"+theme/retire {typed(name)}")
        # What no command sets: when the theme was made, by whom, and the files with their own dates and authors.
        if born:
            run(f"@set {store}={branch}AT:{born}", "")
        if owner:
            run(f"@set {store}={branch}BY:{owner}", "")
        if files:
            run(f"@set {store}={branch}TINFO:One branch per file.", "")
        for index, file in enumerate(files, 1):
            for leaf, value in file.items():
                if value:
                    run(f"@set {store}={branch}TINFO`{index}`{leaf}:{styled(value)}", "")
    else:
        number = evaluate(f"last(first(iter(lattr({store}/THEME`*),if(not(comp(get({store}/%i0),{typed(name)})),%i0))),`)")
        branch = f"THEME`{number}`"
        leaf = lambda key: evaluate(f"get({store}/{branch}{key})")
        compare("name", number.isdigit(), True)
        compare("status", leaf("STATUS"), status)
        compare("holder", leaf("HOLDER"), owner or "")
        compare("helpers", sorted(leaf("HELPERS").split()), sorted(helpers))
        compare("category", leaf("CATEGORY").lower(), a.get("CATEGORY", "").strip().lower())
        compare("spireway", leaf("SPIREWAY"), plain(a.get("SPIREWAY_LINK", "")).strip())
        compare("made", leaf("AT"), born)
        compare("locked", leaf("LOCKED") not in ("", "0"), status != "waiting")
        members = evaluate(f"iter(lsearch(all,type,player,elock,THEMES`MEMBER:{number}),objid(%i0))").split()
        compare("cast", sorted(members), sorted(cast))
        count["characters"] += len(members)
        compare("description", bare(evaluate(f"wiki({typed(leaf('PAGE'))},markdown)")), " ".join(plain(a.get(DESCRIPTION, "")).split()) or "Nobody has described this theme yet.")
        for index, file in enumerate(files, 1):
            for key, value in file.items():
                compare("file " + key.lower(), leaf(f"TINFO`{index}`{key}").strip(), plain(value).strip())
    count["themes"] += 1
    count["files"] += len(files)
    count["files with no name, left on the old object"] += sum(bool(re.fullmatch(r"INFO\.THEME\.\d+\.BODY", key)) and key[:-4] + "NAME" not in a for key in a)
    count["descriptions with colours, which are gone"] += bool(re.search(r"%[cx][^nhu<0]", a.get(DESCRIPTION, ""), re.I))
print(dict(count))
if check:
    print("different", dict(different))
    sys.exit(bool(different))
