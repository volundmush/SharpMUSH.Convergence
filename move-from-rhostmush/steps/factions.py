#!/usr/bin/env python3
"""Makes Convergence's factions groups in the running game: members, ranks, titles, permissions, boards and rooms.

    python3 factions.py <flatfile> keys <file>
    MOVE_PASSWORD=... python3 factions.py <flatfile> make|check <server> <account of #1>

"keys" needs no server: it writes one line for each faction, its old number and its group's key. "make" types the
commands staff would type. "check" reads everything back and compares it with the flatfile. All print counts only.
"""
import collections, pathlib, re, sys
import game
from colours import expected, shown, styled
from flatfile import DESCRIPTION, objects, world
from game import evaluate, lines, typed
from rhosttext import plain

FACTION = 33  # the object every faction has as its parent
BOARD = 42  # the parent of every faction's boards
KEY = 20  # the most characters a group's key has
# What a faction does when it has no option of its own: the defaults on its parent. Staff set the last three.
DEFAULTS = {"INVITE": "3", "KICK": "2", "STARTRANK": "4", "OPEN": "0", "TITLESELF": "1", "HIDDEN": "1", "PRIVATE": "1", "CANLEAVE": "1"}
YESNO = {"open": "OPEN", "titles": "TITLESELF", "hidden": "HIDDEN", "private": "PRIVATE", "leave": "CANLEAVE"}
RANKS = {1: "Leader", 2: "Second", 3: "Officer", 4: "Member"}
RDESC = "rdesc"  # the old game's own permission: whoever had it changed the saved descriptions of the faction's rooms
COMMON = ["invite", "members", "title", "moderate", "subgroups", "manage"]
MEANING = {RDESC: "change the saved descriptions of the rooms open to the group"}
UNUSED = "kept from the old game, where no lock asked for it"

count, different = collections.Counter(), collections.Counter()


def stop(why):
    sys.exit(why)


def letters(name):
    """A group's key before it is cut short: the letters and digits of a name."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def number(ref):
    return int(re.match(r"#(\d+)", ref)[1])


class Faction:
    """One faction as the flatfile has it."""

    def __init__(self, held):
        a = self.a = held["a"]
        self.number, self.name = held["n"], plain(held["name"]).strip()
        self.made = a["__OBJID_INTERNAL"]
        self.short = plain(self.option("ABBREVIATION")).strip()
        # A long name's key would be cut off in the middle of a word, so the abbreviation is the key.
        self.first = self.name if len(letters(self.name)) <= KEY or len(letters(self.short)) < 2 else self.short
        self.key = letters(self.first)[:KEY]
        self.ranks = dict(RANKS)
        for name, value in a.items():
            if found := re.fullmatch(r"RANK\.(\d+)\.NAME", name):
                self.ranks[int(found[1])] = plain(value).strip()
        if sorted(self.ranks) != list(range(1, len(self.ranks) + 1)):
            stop("A faction's ranks have a gap in their numbers, which groups can't have.")
        # Two ranks of a group can't have one name. A later one gets its number behind it.
        seen = set()
        for rank in sorted(self.ranks):
            if self.ranks[rank].lower() in seen:
                self.ranks[rank] += f" {rank}"
                count["ranks that got their number behind a name used twice"] += 1
            seen.add(self.ranks[rank].lower())
        self.everyone = sorted(plain(self.option("ALLPERM")).lower().split())
        self.members, self.titles, self.granted = {}, {}, {}
        for ref in a.get("MEMBERS", "").split():
            who = world[number(ref)]
            if not who["player"] or who["gone"] or ref != f"#{who['n']}:{who['a'].get('__OBJID_INTERNAL')}":
                stop("A faction has a member who is not in the flatfile.")
            stem = f"FAC.#{self.number}_{self.made}."
            rank = self.members[ref] = int(who["a"][stem + "RANK"])
            if title := plain(who["a"].get(stem + "TITLE", "")).strip():
                self.titles[ref] = title
            own = set(plain(who["a"].get(stem + "PERM", "") + " " + who["a"].get(stem + "GRANT", "") + " " + a.get(f"RANK.{rank}.PERM", "")).lower().split())
            if rank <= int(self.option("INVITE")):
                own |= {"invite", "title"}
            if rank <= int(self.option("KICK")):
                own |= {"members"}
            if rank <= 2:
                own |= {"moderate"}
            # Rank 1 has every permission of a group.
            if rank > 1 and own - set(self.everyone):
                self.granted[ref] = sorted(own - set(self.everyone))
        self.invited = [ref for ref in a.get("INVITES", "").split() if ref not in self.members]
        if a.get("APPLICATIONS", "").strip():
            stop("A faction has applications waiting, which this does not know.")
        ranked = " ".join(value for name, value in a.items() if re.fullmatch(r"RANK\.\d+\.PERM", name))
        self.own = sorted(set(plain(ranked).lower().split()) | set(self.everyone) | {word for words in self.granted.values() for word in words} - set(COMMON))
        self.boards = sorted((held for held in world.values() if held["loc"] == self.number and held["parent"] == BOARD and not held["gone"]), key=lambda held: int(held["a"]["ORDER"]))
        self.rooms = [held for held in world.values() if not held["player"] and self.number in map(number, held["a"].get("FACTION", "").split())]
        self.about = plain(a.get(DESCRIPTION, "")).strip()
        if re.search(r"[*_`#<>\[\]|~\\]|^\s*([-+=]|\d+[.)])\s", self.about, re.M):
            stop("A faction's description has a character that Markdown reads as formatting, which this does not know.")

    def option(self, name):
        return self.a.get(f"CONFIG.{name}.VALUE", DEFAULTS.get(name, "")).strip()

    def abbreviation(self):
        """The abbreviation as the old game has it, with its colours, when a group can have it."""
        return self.option("ABBREVIATION") if re.fullmatch(r"[A-Za-z]{1,6}", self.short) else ""


def run(command, done="Done:"):
    """The package's answer has to say it is done."""
    game.run(command, done)


def character(ref):
    return game.character(ref) or stop("A character of the old game is not in this one.")


def owner_of(package, name):
    found = evaluate(f"first(iter(lsearch(all,name,{name}),if(hasattr(%i0,{package}),objid(%i0))))")
    return found if re.fullmatch(r"#\d+:\d+", found) else stop(f"This game has no {name} object. Install groups, bboards and groups-bboards first.")


def room(held):
    """The room's objid, when it is the one from the old game."""
    found = evaluate(f"objid(#{held['n']})")
    return found if found[:-3] == f"#{held['n']}:{held['a']['__OBJID_INTERNAL']}" else stop("A room of the old game has another number here.")


def lock_of(where):
    return evaluate(f"if(member(lcstr(llocks({where})),user:rdesc),lock({where}/user:rdesc))")


def boards_waiting():
    """The boards in no category, as number and name, in the order of their numbers."""
    found = [line.split("~", 1) for line in lines(f"iter(u({bboards}/FUN`API`BOARDS),if(not(strlen(get(%i0/CATEGORY))),u({bboards}/FUN`API`PATH,%i0)~[name(%i0)]),,%r)") if line]
    return sorted((int(place), name) for place, name in found)


def give_boards(faction):
    """Gives the group the faction's boards, one after the other. That locks each to the members, puts it under the
    group's name in the list, and starts its number with the abbreviation. Until now the boards are in no category, in
    the order of the factions, and only staff can read them."""
    for board in faction.boards:
        name = plain(board["name"]).strip()
        if "NEXTID" in board["a"]:
            waiting = boards_waiting()
            if not waiting or waiting[0][1] != name:
                stop("A faction's board is not where the boards step puts it. Run the boards step first.")
            path = waiting[0][0]
        else:
            if posts_of(board):
                stop("A faction's board with posts was not found.")
            run(f"+bbnewgroup {typed(name)}")
            path = boards_waiting()[-1][0]
            count["boards nobody had used, made now"] += 1
        run(f"+group/board {faction.key}={path}")
        count["boards"] += 1


def hand_over(where, attribute):
    """Gives an attribute #1 wrote by hand to the character that owns the package, which owns all the others."""
    run(f"@chown {where}/{attribute}={keeper}", "")


def answers(faction):
    """What a lock on each permission answers for each member: who, permission, and 1 or 0."""
    asked = COMMON + faction.own
    for line in lines(f"iter(lsearch(all,type,player,elock,role^group-{faction.key}),objid(%i0)~[iter({' '.join(asked)},strmatch(permission(%i1,group.{faction.key}.%i0),1))],,%r)"):
        who, said = line.split("~")
        said = said.split()
        if len(said) != len(asked):
            sys.exit(f"The game answered for {len(said)} of {len(asked)} permissions.")
        yield from ((who, permission, answer) for permission, answer in zip(asked, said))


def wanted_of(faction, who):
    """The permissions a member should have: all of them at rank 1."""
    ref = next((ref for ref in faction.members if character(ref) == who), None)
    return COMMON + faction.own if faction.members.get(ref) == 1 else faction.granted.get(ref, []) + faction.everyone


def make(faction):
    key = faction.key
    run(f"+group/create {typed(faction.first)}")
    if evaluate(f"u({groups}/FUN`API`KEY,{key})") != key:
        stop("A group got another key than its faction's.")
    if faction.first != faction.name:
        run(f"+group/set {key}/name={typed(faction.name)}")
    if faction.abbreviation():
        run(f"+group/set {key}/abbreviation={styled(faction.abbreviation())}")
    if faction.option("CATEGORY"):
        run(f"+group/set {key}/category={typed(plain(faction.option('CATEGORY')))}")
    for setting, option in YESNO.items():
        run(f"+group/set {key}/{setting}={'yes' if faction.option(option) == '1' else 'no'}")
    for rank, name in sorted(faction.ranks.items()):
        if rank > 4:
            run(f"+group/addrank {key}/{typed(name)}")
        elif name != RANKS[rank]:
            run(f"+group/namerank {key}/{rank}={typed(name)}")
    run(f"+group/set {key}/start={faction.option('STARTRANK')}")
    for permission in faction.own:
        run(f"+group/addpermission {key}/{permission}={MEANING.get(permission, UNUSED)}")
    if faction.everyone:
        run(f"+group/grant {key}/members={' '.join(faction.everyone)}")
    for ref, rank in sorted(faction.members.items(), key=lambda pair: pair[1]):
        who = character(ref)
        run(f"+group/add {key}/{who}={rank}")
        if ref in faction.titles:
            run(f"+group/title {key}/{who}={typed(faction.titles[ref])}")
        if ref in faction.granted:
            run(f"+group/grant {key}/{who}={' '.join(faction.granted[ref])}")
    # A wizard can't be given a permission by the package, only by #1.
    for who, permission, answer in answers(faction):
        if answer == "0" and permission in wanted_of(faction, who):
            run(f"@permission/allow {who}=group.{key}.{permission}", "allows")
            count["permissions of wizards, given by #1"] += 1
    for ref in faction.invited:
        run(f"+group/invite {key}/{character(ref)}", "You invited")
    if faction.about:
        run(f"+group/set {key}/description={typed(faction.about)}")
    # What no command sets: when the faction was made.
    run(f"&GROUP`{key}`CREATED {store}={faction.made}", "")
    hand_over(store, f"GROUP`{key}`CREATED")
    give_boards(faction)
    for held in faction.rooms:
        run(f"@lock/user:rdesc {room(held)}=perm^group.{key}.{RDESC}", "")


def compare(what, found, wanted):
    count["compared"] += 1
    if found != wanted:
        different[what] += 1


def posts_of(board):
    return len([post for post in board["a"].get("POSTS", "").split() if "." not in post])


def look(faction):
    key, get = faction.key, lambda leaf: evaluate(f"get({store}/GROUP`{faction.key}`{leaf})")
    compare("name", evaluate(f"get({store}/GROUP`{key})"), faction.name)
    compare("made", get("CREATED"), faction.made)
    compare("abbreviation", shown(f"get({store}/GROUP`{key}`ABBREVIATION)"), expected(faction.abbreviation()))
    compare("category", get("CATEGORY"), plain(faction.option("CATEGORY")))
    compare("starting rank", get("START"), faction.option("STARTRANK"))
    compare("members' permissions", sorted(get("MEMBERPERMISSIONS").split()), faction.everyone)
    for setting, option in YESNO.items():
        compare(setting, get(setting.upper()) or "0", faction.option(option))
    compare("ranks", lines(f"iter(u({groups}/FUN`RANK`LIST,{key}),%i0 [u({groups}/FUN`RANK`NAME,{key},%i0)],,%r)"), [f"{rank} {name}" for rank, name in sorted(faction.ranks.items())])
    compare("own permissions", sorted(evaluate(f"u({groups}/FUN`PERMISSION`LIST,{key})").split()), sorted(COMMON + faction.own))
    if faction.about:
        page = evaluate(f"wiki({typed(get('WIKI'))},markdown)")
        compare("description", " ".join(page.replace("\\\n", "\n").split()), " ".join(faction.about.split()))

    leaf = lambda name: f"[get(%i0/GROUPS`MEMBER`{key}`{name})]"
    held = {}
    for line in lines(f"iter(lsearch(all,type,player,elock,role^group-{key}),objid(%i0)~{leaf('RANK')}~{leaf('PERMISSIONS')}~{leaf('TITLE')},,%r)"):
        who, rank, granted, title = line.split("~", 3)
        held[who] = int(rank), sorted(granted.split()), title
    wanted = {character(ref): (rank, faction.granted.get(ref, []), faction.titles.get(ref, "")) for ref, rank in faction.members.items()}
    compare("who is a member", sorted(held), sorted(wanted))
    for who in wanted:
        for index, what in enumerate(("rank", "permissions given by name", "title")):
            compare(what, held.get(who, (None,) * 3)[index], wanted[who][index])
    count["members"] += len(held)
    for who, permission, answer in answers(faction):
        # From version 1.3.0 of the package on, a wizard has every permission of every group.
        if who in wizards and answer == "1":
            continue
        compare("what a lock answers", answer, "1" if permission in wanted_of(faction, who) else "0")
    invited = evaluate(f"iter(lsearch(all,type,player,elock,GROUPS`INVITED`{key}:*),objid(%i0))").split()
    compare("invitations", sorted(invited), sorted(map(character, faction.invited)))
    count["invitations"] += len(invited)

    if faction.boards:
        found = lines(f"iter(u({groups_boards}/FUN`BOARDS,{key}),u({bboards}/FUN`API`PATH,%i0)~[name(%i0)]~[words(u({bboards}/FUN`STORE`POSTS,%i0))]~[iter(read post moderate,u({bboards}/FUN`API`LOCK,%i1,%i0),,~)],,%r)")
        found.sort(key=lambda line: int(re.search(r"\d*$", line.split("~")[0])[0] or 0))
        members, moderators = (evaluate(f"u({groups}/FUN`API`LOCK,{key},{who})") for who in ("members", "moderators"))
        compare("boards, their numbers, posts and locks", [line.lower() for line in found],
                ["~".join([f"{faction.short}{place}", plain(board["name"]).strip(), str(posts_of(board)), members, members, moderators]).lower() for place, board in enumerate(faction.boards, 1)])
        compare("colours of the numbers", shown(f"u({bboards}/FUN`DISPLAY`NUMBER,{faction.short}1)")[:-1], expected(faction.abbreviation()))
        compare("letters of the numbers", {re.sub(r"\d+$", "", line.split("~")[0]) for line in found}, {faction.short})
        count["boards"] += len(found)
    for held_room in faction.rooms:
        compare("room", lock_of(room(held_room)).lower(), f"perm^group.{key}.{RDESC}")


flat, step, *rest = sys.argv[1:] if len(sys.argv) > 3 else stop(__doc__)
if step not in ("keys", "make", "check"):
    stop(__doc__)
world.update(objects(flat))
factions = [Faction(held) for held in sorted(world.values(), key=lambda held: held["n"]) if held["parent"] == FACTION and not held["gone"]]
if len({faction.key for faction in factions}) != len(factions):
    stop("Two factions would get one key.")
if step == "keys":
    pathlib.Path(rest[0]).write_text("".join(f"{faction.number} {faction.key}\n" for faction in factions))
    print(f"{len(factions)} keys written.")
    sys.exit()

game.connect(*rest)

groups, bboards, groups_boards = owner_of("CMD`GROUP", "Groups"), owner_of("FUN`API`BOARDS", "BBoards"), owner_of("SWITCH`BOARD", "Group Boards")
store = evaluate(f"objid(first(iter(lsearch(all,name,Groups Store),%i0)))")
keeper = evaluate(f"owner({groups})")
wizards = set(evaluate("iter(lsearch(all,type,player,elock,perm^game.wizard),objid(%i0))").split())
game.meet_everybody()

# The faction a player had selected, when they are in it.
selected = {f"#{held['n']}": faction for held in world.values() if held["player"] and not held["gone"] and held["a"].get("FACTION", "").startswith("#")
            for faction in factions if number(held["a"]["FACTION"]) == faction.number and any(number(ref) == held["n"] for ref in faction.members)}
if step == "make":
    if evaluate(f"nattr({store}/GROUP`*)") != "0":
        stop("This game has groups already. Run this once, before anybody makes one.")
    if any(lock_of(room(held)) for faction in factions for held in faction.rooms):
        stop("One of the factions' rooms has an rdesc lock already.")
    for faction in factions:
        make(faction)
        count["groups"] += 1
        count["members"] += len(faction.members)
        count["titles"] += len(faction.titles)
        count["members with permissions of their own"] += len(faction.granted)
        count["invitations"] += len(faction.invited)
        count["rooms"] += len(faction.rooms)
        count["abbreviations that are too long"] += bool(faction.short) and not faction.abbreviation()
    for ref, faction in selected.items():
        run(f"&GROUPS`SELECTED {character(ref)}={faction.key}", "")
        hand_over(character(ref), "GROUPS`SELECTED")
    count["selected"] = len(selected)
else:
    compare("groups", sorted(evaluate(f"u({groups}/FUN`API`GROUPS)").split()), sorted(faction.key for faction in factions))
    for faction in factions:
        look(faction)
        count["groups"] += 1
    for ref, faction in selected.items():
        compare("selected", evaluate(f"u({groups}/FUN`MEMBER`SELECTED,{character(ref)})"), faction.key)
    # Everything the groups keep, on the store and on each character, belongs to the package's owner, not to #1.
    compare("owner of the store's attributes", set(evaluate(f"iter(lattr({store}/**),owner({store}/%i0))").split()), {keeper})
    for ref in {ref for faction in factions for ref in [*faction.members, *faction.invited]}:
        who = character(ref)
        compare("owner of a character's group attributes", set(evaluate(f"iter(lattr({who}/GROUPS) [lattr({who}/GROUPS`**)],owner({who}/%i0))").split()), {keeper})
print(dict(count))
if step == "check":
    print("different", dict(different))
    sys.exit(bool(different))
