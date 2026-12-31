#!/usr/bin/env python3
"""Deletes Convergence's old code and hands over what #1 made. The last step of the move.

    MOVE_PASSWORD=... python3 clean.py <flatfile> <server> <account of #1>
"""
import collections, re, sys
import game
from flatfile import objects, world
from game import evaluate, lines, run, say

# The old systems in the Master Room, the library (#4), Color Palette (#1717) and the stores of accounts, tickets, boards,
# factions, channels, frequencies and themes.
OLD = [4, 5, 8, 9, 11, 29, 32, 35, 37, 39, 43, 51, 59, 60, 61, 62, 63, 64, 65, 75, 98, 100, 104, 178, 179, 190, 198, 199, 200, 203,
       226, 229, 367, 368, 564, 693, 698, 751, 790, 844, 1636, 1717]
REGIONS = [70, 90, 111, 112, 113, 114, 115, 666, 848]  # rooms are in these, and +region uses them
IN_OLD = [70, 90, 111, 666, 848]  # the regions the old Region System holds
PARENTS = [21, 26, 28]  # the old parents of characters
HOLD = [4, 11, 98, 229]  # old objects a character may stand in
AT_ONCE = 50

flat, server, account = sys.argv[1:]
world.update(objects(flat))
game.connect(server, account)


def pieces(items):
    return [items[at:at + AT_ONCE] for at in range(0, len(items), AT_ONCE)]


def about(numbers, expression):
    said = []
    for piece in pieces(numbers):
        said += evaluate("iter(" + " ".join(f"#{number}" for number in piece) + f",{expression},,|)").split("|")
    if len(said) != len(numbers):
        sys.exit(f"The game answered for {len(said)} of {len(numbers)} objects.")
    return dict(zip(numbers, said))


def is_old(number, objid):
    """Whether the object with this number is still the one the old game had, and not something made since."""
    return number in world and objid == f"#{number}:{world[number]['a'].get('__OBJID_INTERNAL', '')}000"


# Everything to delete: the objects above and all the things in them.
found = [number for number, said in about(OLD, "t(isdbref(%i0))").items() if said == "1"]
layer = found
while layer:
    held = {int(number) for said in about(layer, "iter(lcon(%i0),if(hastype(%i0,THING),after(num(%i0),#)))").values() for number in said.split()}
    layer = sorted(held - set(found) - set(REGIONS))
    found += layer
objids, types = about(found, "objid(%i0)"), about(found, "type(%i0)")
new = [number for number in found if types[number] != "THING" or not is_old(number, objids[number])]
if new:
    sys.exit(f"{len(new)} of the {len(found)} objects to delete were not in the old game: {' '.join(f'#{number}' for number in new[:20])}. "
             "Nothing was deleted.")
print(f"{len(found)} old objects.")

# The regions leave the old Region System and lose the old parent. Characters lose theirs, and leave the old objects.
for number in IN_OLD:
    run(f"@tel #{number}=[config(master_room)]")
for number in evaluate("lsearch(all,parent,#80)").split():
    run(f"@parent {number}")
for parent in PARENTS:
    for piece in pieces(evaluate(f"lsearch(all,type,player,parent,#{parent})").split()):
        run(f"@dolist/inline {' '.join(piece)}=@parent ##")
for said in about([number for number in HOLD if number in found], "iter(lcon(%i0),if(hastype(%i0,PLAYER),num(%i0)))").values():
    for who in said.split():
        run(f"@tel {who}=[config(player_start)]")

for piece in pieces(sorted(found, reverse=True)):
    names = " ".join(f"#{number}" for number in piece)
    run(f"@dolist/inline {names}=@set ##=!SAFE")
    run(f"@dolist/inline {names}=@destroy/instant/override ##")
left = [number for number, said in about(found, "objid(%i0)").items() if is_old(number, said)]
if left:
    sys.exit(f"{len(left)} old objects could not be deleted: {' '.join(f'#{number}' for number in left[:20])}.")
print(f"{len(found)} objects deleted.")

# Attributes that #1 set on other objects go to the character that owns what the packages write.
keeper = evaluate("objid(config(package_manager))")
one = evaluate("objid(#1)")
handed = collections.Counter()
for number in range(3):  # a second round finds what the first left, and the third should find nothing
    mine = []
    everything = [ref for sort in ("player", "thing", "room", "exit") for ref in evaluate(f"lsearch(all,type,{sort})").split() if ref != "#1"]
    for piece in pieces(everything):
        mine += lines("iter(" + " ".join(piece) + ",iter(lattr(%i0/**),if(strmatch(owner(%i1/%i0),#1),%i1/%i0),,%r),,%r)")
    mine = [name for name in mine if name.strip()]
    if not mine:
        break
    for piece in pieces(mine):
        run(f"@dolist/inline {' '.join(piece)}=@atrchown ##={keeper}")
    handed["attributes"] = max(handed["attributes"], len(mine))
else:
    sys.exit(f"{len(mine)} attributes still belong to #1.")
for name in evaluate("channels()").split():  # a channel's name has no spaces
    if evaluate(f"objid(cowner({game.typed(name)}))") == one:
        run(f"@channel/chown {game.typed(name)}={keeper}")
        handed["channels"] += 1
if any(evaluate(f"objid(cowner({game.typed(name)}))") == one for name in evaluate("channels()").split()):
    sys.exit("Some channels still belong to #1.")
for made in ("ancestor_player", "ancestor_room"):
    if evaluate(f"owner(config({made}))") == "#1":
        run(f"@chown [config({made})]={keeper}")
        run(f"@set [config({made})]=!halt")  # @chown sets it
        if evaluate(f"owner(config({made}))") == "#1":
            sys.exit(f"#1 still owns the object of {made}.")
        handed["objects"] += 1
print("Handed over from #1:", dict(handed))
