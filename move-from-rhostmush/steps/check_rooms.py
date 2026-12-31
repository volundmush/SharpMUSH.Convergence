#!/usr/bin/env python3
"""Compares the rooms' saved descriptions in the world with the flatfile.

    python3 check_rooms.py netrhost.db.flat rooms.jsonl.gz listing.jsonl

Prints counts only; it must say "different {}".
"""
import collections, gzip, json, re, sys
from flatfile import DESCRIPTION, objects, world
from rhosttext import plain

def bare(text):
    """The text without the colour calls and %b the import writes in a room's code, which the old text says with colour codes."""
    text = text.replace("%b", " ")
    while (less := re.sub(r"\[ansi\([^,()\[\]]*,([^\[\]]*)\)\]", r"\1", text)) != text:
        text = less
    return " ".join(text.split())


world.update(objects(sys.argv[1]))
rooms = {}
for line in open(sys.argv[3], encoding="utf-8"):
    entry = json.loads(line)
    if entry["kind"] == "room":
        rooms[entry["made"] // 1000, entry["name"].upper()] = entry["values"]
same, different, place = collections.Counter(), collections.Counter(), collections.Counter()
for line in gzip.open(sys.argv[2], "rt", encoding="utf-8"):
    entry = json.loads(line)
    number, made = entry["who"]["ref"].lstrip("#").split(":")
    old = world[int(number)]["a"]
    values = rooms.get((int(made), entry["who"]["name"].upper()), {})
    place[number] += 1
    at = f"ROOMDESC`ENTRY`{place[number]}`"
    body = plain(old[f"INFO.DESC.{entry['id']}.BODY"]).strip()
    for what, here, there in (("name", values.get(at + "NAME"), plain(entry["name"]).strip()),
                              ("text", values.get(at + "TEXT", "").strip(), body),
                              ("date", values.get(at + "AT"), str(entry["at"])),
                              ("author", values.get(at + "BY", "").split(":")[-1][:-3], entry["by"]["ref"].split(":")[-1]),
                              ("shown", values.get("ROOMDESC`SHOWN") == str(place[number]), entry["shown"]),
                              ("description", values.get("DESCRIBE", "").strip(), plain(old.get(DESCRIPTION, "")).strip())):
        if what in ("text", "description"):
            here, there = bare(here), bare(there)
        (same if here == there else different)[what] += 1
print("same", dict(same))
print("different", dict(different))
sys.exit(bool(different))
