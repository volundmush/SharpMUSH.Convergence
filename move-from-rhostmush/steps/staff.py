#!/usr/bin/env python3
"""Puts the titles, the order and the on-duty marks of the old +staff in the staff package's list of duties.

    MOVE_PASSWORD=... python3 staff.py <flatfile> make <server> <account of #1>
    MOVE_PASSWORD=... python3 staff.py <flatfile> check <server> <account of #1>    compare; prints counts only

The old +staff listed the members of one faction, in the order they are kept there.
"""
import collections, re, sys
import game
from flatfile import objects, world
from game import character, evaluate, run, typed
from rhosttext import plain

flat, what, *where = sys.argv[1:]
world.update(objects(flat))
game.connect(*where)
game.meet_everybody()

wizlist = next((held["a"] for held in world.values() if "CMD.WIZLIST" in held["a"] and not held["gone"]), None)
if wizlist is None:
    sys.exit("The old game has no staff list.")
admin = wizlist["CONFIG.ADMIN.VALUE"].strip()
stem = f"FAC.{admin.replace(':', '_')}."
staff, used = [], collections.Counter()
for place, ref in enumerate(world[int(admin[1:].split(":")[0])]["a"]["MEMBERS"].split(), 1):
    old, objid = world[int(ref[1:].split(":")[0])]["a"], character(ref)
    title = plain(old.get(stem + "TITLE", "")).strip()
    if not objid or not title:
        print("a member of staff who is gone, or has no title: 1")
        continue
    word = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:26] or "duty"
    used[word] += 1
    key = word if used[word] == 1 else f"{word}-{used[word]}"
    # 5, 15, 25: a new one starts at 50, and the game answers a change to what it already is with a warning.
    staff.append((key, title, objid, place * 10 - 5, old.get("DUTY", "").strip().lower().startswith("on")))

if what == "make":
    for key, title, objid, order, on in staff:
        run(f"+config/add staff/duties/{key}={typed(title)}", "Done:")
        run(f"+config staff/duties/{key}/holder={objid.split(':')[0]}", "Done:")
        run(f"+config staff/duties/{key}/order={order}", "Done:")
        if on:
            run(f"@force/inline {objid}=+staff/on")
    print(f"titles: {len(staff)}, on duty: {sum(on for *_, on in staff)}")
else:
    store = evaluate("first(lsearch(all,name,Staff Store))")
    same, different = collections.Counter(), collections.Counter()
    for key, title, objid, order, on in staff:
        at = f"{store}/DUTY`{key.upper()}"
        for name, has, wanted in (("title", evaluate(f"get({at})"), title), ("holder", evaluate(f"get({at}`HOLDER)"), objid),
                                  ("order", evaluate(f"get({at}`ORDER)"), str(order)),
                                  ("on duty", evaluate(f"hasattr({store},ONDUTY`{objid[1:].replace(':', '_')})"), str(int(on)))):
            (same if has == wanted else different)[name] += 1
    (same if sum(name.count("`") == 1 for name in evaluate(f"lattr({store}/DUTY`*)").split()) == len(staff) else different)["number of titles"] += 1
    print("same", dict(same), "\ndifferent", dict(different))
    sys.exit(bool(different))
