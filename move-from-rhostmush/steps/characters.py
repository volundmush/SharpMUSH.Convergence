#!/usr/bin/env python3
"""Reads what Convergence's characters keep in softcode out of the RhostMUSH flatfile, one JSON object per line:
info and character sheet files, saved descriptions, finger fields, short descriptions, time zones, watch lists, alt
groups and name colours.

    python3 characters.py netrhost.db.flat characters.jsonl.gz

Prints counts only.
"""
import collections, colorsys, gzip, json, re, sys, zoneinfo
from flatfile import DESCRIPTION, objects, person, world

ACCOUNTS = 105
# Their name for each kind of file, and the tree the info package keeps that kind in.
FILES = {"INFO": "INFOFILE", "PINF": "PINFOFILE", "ABI": "ABIFILE", "COPY": "COPFILE", "RES": "RESFILE", "NPC": "NPCFILE",
         "EXT": "EXTFILE", "COM": "COMFILE", "APP": "APPLICATIONFILE"}
FIELDS = {"FINGER.JOB": "OCCUPATION", "FINGER.SPECIES": "SPECIES", "FINGER.QUOTE": "QUOTE", "FINGER.PROFILE": "PROFILE", "FINGER.SKILLS": "SKILLS",
          "OOCFINGER.DISCORD": "DISCORD", "OOCFINGER.EMAIL": "EMAIL"}
ZONES = {zone.lower(): zone for zone in zoneinfo.available_timezones()} | {"us/centeral": "US/Central"}
# Zones that name no place. Each guess is the reading that fits the hours its players posed in; checked against 43
# accounts whose zone is known, the same estimate came within four hours for 40.
ZONES |= {"gmt+5": "America/New_York", "gmt-5": "America/New_York", "utc-6": "America/Chicago", "utc+3": "America/Sao_Paulo", "ast": "America/Halifax"}
LETTERS = {"r": "red", "g": "green", "y": "yellow", "b": "blue", "m": "purple", "c": "cyan", "w": "strong", "x": "muted"}
HUES = [(15, "red"), (42, "orange"), (70, "yellow"), (165, "green"), (200, "cyan"), (255, "blue"), (290, "purple"), (345, "pink"), (361, "red")]
GROUPS = {"ME": "ME", "SPEAKER": "SPEAKER", "OTHER": "OTHERS", "QUOTES": "QUOTES"}

world.update(objects(sys.argv[1]))
count = collections.Counter()
out = gzip.open(sys.argv[2], "wt", encoding="utf-8")


def put(kind, held, **fields):
    count[kind] += 1
    out.write(json.dumps({"kind": kind, "who": person(f"#{held['n']}"), **fields}, ensure_ascii=False) + "\n")


def zone(value):
    """The zone's own spelling, or the guess above."""
    found = ZONES.get(value.lower())
    count["time zones that name no place"] += found is None
    return found


def tone(value):
    """The colors package's word nearest to an old colour: an xterm number, #rrggbb or RhostMUSH letters."""
    value = value.strip().lower().removeprefix("xterm")
    if re.fullmatch(r"#[0-9a-f]{6}", value):
        red, green, blue = (int(value[at:at + 2], 16) for at in (1, 3, 5))
    elif value.isdigit() and 16 <= int(value) < 232:
        number = int(value) - 16
        red, green, blue = (55 + 40 * part if part else 0 for part in (number // 36, number // 6 % 6, number % 6))
    elif value.isdigit() and 232 <= int(value) < 256:
        red = green = blue = 8 + 10 * (int(value) - 232)
    elif letters := [LETTERS[letter] for letter in value if letter in LETTERS]:
        return letters[-1]
    else:
        count["colours nobody can read, left out"] += 1
        return None
    hue, light, strength = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    if strength < 0.15 or light in (0, 1):
        return "strong" if light > 0.7 else "muted"
    return next(word for limit, word in HUES if hue * 360 < limit)


chosen = {}
for held in world.values():
    if held["parent"] == ACCOUNTS and "CONFIG.TIMEZONE.VALUE" in held["a"] and not held["gone"]:
        chosen[held["n"]] = zone(held["a"]["CONFIG.TIMEZONE.VALUE"])

for held in world.values():
    a = held["a"]
    if not held["player"]:
        # Rooms keep descriptions the same way; they wait for a package that does what +rdesc did.
        count["descriptions saved on rooms, left as they are"] += sum(bool(re.fullmatch(r"INFO\.DESC\.\d+\.NAME", name)) for name in a)
        count["files on other objects, left as they are"] += sum(bool(re.fullmatch(r"INFO\.(?!DESC\.)\w+\.\d+\.NAME", name)) for name in a)
        continue
    count["characters marked as destroyed"] += held["gone"]
    for name in sorted(a):
        if not (file := re.fullmatch(r"INFO\.(\w+)\.(\d+)\.NAME", name)):
            continue
        kind, number = file.groups()
        stem = f"INFO.{kind}.{number}."
        if kind == "DESC":
            put("piece", held, id=number, name=a[name], worn=a.get("DESC.NAME", "").lower() == a[name].lower() and a.get(DESCRIPTION, "").strip() == a[stem + "BODY"].strip())
            continue
        meta = dict(part.split("~", 1) for part in a[stem + "META"].split("|"))
        count[FILES[kind]] += 1
        # A / splits a character from a file when somebody reads it.
        count["file names with a /, written as - now"] += "/" in a[name]
        put("file", held, tree=FILES[kind], name=a[name].replace("/", "-"), at=int(meta["DateModified"]), by=person(meta["Author"]), text=a[stem + "BODY"].strip(),
            summary=a.get(stem + "SUMMARY", "").strip(), **{leaf.lower(): str(int(a[stem + leaf])) if a.get(stem + leaf, "").strip() else "" for leaf in ("ORDER", "VALUE")},
            locker=person(meta["LockedBy"]) if "LockedBy" in meta else None, locked=int(meta.get("Locked", 0)))
    for name, key in FIELDS.items():
        own, _, leaf = name.partition(".")
        shown, hidden = a.get(name, "").strip(), a.get(f"{own}._{leaf}", "").strip()
        count["fields with a public and a hidden text, public kept"] += bool(shown and hidden)
        if shown or hidden:
            put("field", held, key=key, text=shown or hidden, hidden=not shown)
    if a.get("SHORT-DESC", "").strip():
        put("short", held, text=a["SHORT-DESC"].strip())
    if a.get("TIMEZONE") and (found := zone(a["TIMEZONE"])):
        put("zone", held, zone=found, account=chosen.get(int(a.get("_ACCOUNT", "#-1").lstrip("#").split(":")[0])))
    if a.get("GAME.WATCH", "").strip():
        put("watch", held, targets=[person(ref) for ref in a["GAME.WATCH"].split()])
    if names := [name.strip() for name in a.get("GAME.COLOR_ALIAS", "").split("|") if name.strip()]:
        put("names", held, names=names)

# What a player chose for the account. It is filed under one of its characters, the one last on, because the account
# itself has another number here.
members = collections.defaultdict(list)
for held in world.values():
    if held["player"] and not held["gone"] and (own := held["a"].get("_ACCOUNT", "").lstrip("#").split(":")[0]):
        members[int(own)].append(held)
for number, those in members.items():
    # A character shows the others with its number; 0 or no number shows nobody.
    groups = {held["n"]: int(held["a"].get("GAME.ALT", "").strip() or 0) for held in those}
    if any(groups.values()):
        for held in those:
            put("alt", held, group=groups[held["n"]])
for held in world.values():
    if held["parent"] != ACCOUNTS or held["gone"]:
        continue
    settings = {name: value for name, value in held["a"].items() if value.strip() and re.fullmatch(r"WATCH|COLOR\.(#[\d:]+|(ME|SPEAKER|OTHER|QUOTES)\.VALUE)", name)}
    if not settings:
        continue
    if not members[held["n"]]:
        count["colours and watch lists of accounts without a character, left out"] += len(settings)
        continue
    who = max(members[held["n"]], key=lambda one: int(re.sub(r"\D.*", "", one["a"].get("GAME.LASTON", "").strip()) or 0))
    for name, value in settings.items():
        if name == "WATCH":
            put("accountwatch", who, targets=[person(ref) for ref in value.split()])
        elif found := tone(value):
            kind = name.split(".")[1]
            put("color", who, group=GROUPS.get(kind, ""), person=None if kind in GROUPS else person(kind), tone=found)
out.close()
print(dict(count))
