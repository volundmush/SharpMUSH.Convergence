#!/usr/bin/env python3
"""Compares what settings.txt gave each character with the flatfile. Prints counts only.

    MOVE_PASSWORD=... python3 check_settings.py <flatfile> <server> <account of #1>
"""
import collections, re, sys, time
import game
from flatfile import objects, world
from game import character, evaluate, lines

TRIES = 10  # The game types some lines once for each character, and that can still be going on: look again for a while.
world.update(objects(sys.argv[1]))
game.connect(*sys.argv[2:])
game.meet_everybody()
store = evaluate("first(lsearch(all,name,Chargen Store))")
old = {objid: held["a"] for held in world.values() if held["player"] and not held["gone"] and (objid := character(f"#{held['n']}"))}


def known(refs):
    """The objids that people of the old game have here, without those who are gone."""
    return [objid for ref in refs.split() if (objid := character(ref))]


for left in reversed(range(TRIES)):
    same, different = collections.Counter(), collections.Counter()
    now = {}
    everyone = list(old)
    for at in range(0, len(everyone), 40):
        stamp = f"edit(edit(%i0,#,),:,_)"
        asked = [f"t(testlock(role^approved,%i0))", f"get({store}/APP`[{stamp}]`CREATED)", f"get({store}/APP`[{stamp}]`DECIDED)",
                 "get(%i0/CALLS`TO)", "get(%i0/CALLS`FROM)", "get(%i0/TRAVEL`BACK)", "get(%i0/PREF`FINGER`NOTICES`READ)"]
        for line in lines("iter(" + " ".join(everyone[at:at + 40]) + ",%i0|" + "|".join(f"[{one}]" for one in asked) + ",,%r)"):
            who, *said = line.split("|")
            now[who] = said
    for who, a in old.items():
        role, created, decided, to, by, back, notice = now[who]
        date = a.get("GAME.APPROVED", "").strip()
        approved = bool(re.match(r"[1-9]", date))
        for what, has, wanted in (("approved", role == "1", approved), ("approval date", (created, decided), (date, date) if approved else ("", "")),
                                  ("last called", to.split(), known(a.get("GAME.LASTCALL_SEND", ""))), ("last called by", by.split(), known(a.get("GAME.LASTCALL_RECEIVE", ""))),
                                  ("room for +ic", back.split(":")[0], (re.match(r"#\d+", a.get("GAME.SWEPT_FROM", "")) or [""])[0]),
                                  ("finger notice", notice == "1", bool(a.get("AFINGER", "").strip()))):
            (same if has == wanted else different)[what] += 1
    # +port goes to the rooms with JUMP_OK. The Welcome Room, #67, and two empty rooms without exits are not among them.
    regions = {"#70", "#111", "#112", "#113", "#114", "#666", "#848"}
    for line in lines("iter(lsearch(all,type,room),%i0 [hasflag(%i0,JUMP_OK)] [zone(%i0)],,%r)"):
        room, flag, zone = line.split(" ", 2)
        count = "rooms for +port" if flag == "1" else "other rooms"
        (same if (flag == "1") == (zone.split(":")[0] in regions and room not in ("#67", "#123", "#310")) else different)[count] += 1
    # Nobody but #1 has Limbo, which has no exits, as home.
    homes = lines("iter(setdiff(lsearch(all,type,player),#1),num(home(%i0)),,%r)")
    same["home"], different["home"] = len(homes) - homes.count("#0"), homes.count("#0") + (evaluate("num(config(default_home))") != "#68")
    for what, has, wanted in (("new channels", evaluate("trim(config(channel_flags))"), "player"),
                              ("new scenes", evaluate("get(first(iter(lsearch(all,name,Scene Logger),if(hasattr(%i0,DATA`CONFIG`DEFAULT-STATUS),%i0)))/DATA`CONFIG`DEFAULT-STATUS)"), "new"),
                              ("who makes frequencies", evaluate("iter(lsearch(all,name,Radio),get(%i0/DATA`CONFIG`CREATE-LOCK))").strip().lower(), "role^approved"),
                              ("joining a scene by posing", evaluate("iter(lsearch(all,name,Scene Logger),get(%i0/DATA`CONFIG`JOIN-BY-POSING))"), "1")):
        (same if has == wanted else different)[what] += 1
    different += collections.Counter()  # leaves out the zeros
    if not different or not left:
        break
    time.sleep(3)
print("same", dict(same), "\ndifferent", dict(different))
sys.exit(bool(different))
