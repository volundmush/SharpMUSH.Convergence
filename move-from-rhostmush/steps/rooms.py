#!/usr/bin/env python3
"""Reads the descriptions saved on Convergence's rooms with +rdesc out of the RhostMUSH flatfile, one JSON object per line.

    python3 rooms.py netrhost.db.flat rooms.jsonl.gz

Prints counts only.
"""
import collections, gzip, json, re, sys
from flatfile import DESCRIPTION, objects, person, world

world.update(objects(sys.argv[1]))
count = collections.Counter()
with gzip.open(sys.argv[2], "wt", encoding="utf-8") as out:
    for held in world.values():
        a = held["a"]
        names = [name for name in a if re.fullmatch(r"INFO\.DESC\.\d+\.NAME", name)]
        if held["player"] or not names:
            continue
        count["rooms"] += 1
        for name in sorted(names, key=lambda name: int(name.split(".")[2])):
            number = name.split(".")[2]
            stem = f"INFO.DESC.{number}."
            meta = dict(part.split("~", 1) for part in a[stem + "META"].split("|"))
            shown = a.get("DESC.NAME", "").lower() == a[name].lower() and a.get(DESCRIPTION, "").strip() == a[stem + "BODY"].strip()
            count["descriptions"] += 1
            count["shown"] += shown
            out.write(json.dumps({"kind": "room", "who": person(f"#{held['n']}"), "id": number, "name": a[name], "shown": shown,
                                  "at": int(meta["DateModified"]), "by": person(meta["Author"])}, ensure_ascii=False) + "\n")
print(dict(count))
