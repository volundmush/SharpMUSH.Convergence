#!/usr/bin/env python3
"""Makes Convergence's channels and radio frequencies in the running game, with who is on them, short names, titles,
alteregos, who gagged them, and who may join, speak and moderate.

    MOVE_PASSWORD=... python3 channels.py <flatfile> make|check <server> <account of #1> <groups>

<groups> is the file "factions.py keys" writes: each old faction's number and the key of its group. "check" reads
everything back and compares it with the flatfile. Both print counts only.
"""
import collections, re, sys
import game
from colours import coloured, expected, shown, styled
from flatfile import DESCRIPTION, objects, world
from game import character, evaluate, here, run, typed
from rhosttext import plain

CHANNEL, RADIO = 38, 40  # the parents of the old channels and frequencies
KEEP = 2000  # lines of recall, as the old game kept
PIECE = 40  # how many players one question or command names
OLD = {CHANNEL: "CHANNELS", RADIO: "RADIO"}
flat, step, server, account, keys_file = sys.argv[1:]
check = step == "check"
groups = dict(line.split()[:2] for line in open(keys_file))
count, different = collections.Counter(), collections.Counter()


def pieces(items):
    return [items[at:at + PIECE] for at in range(0, len(items), PIECE)]


def about(players, expression):
    """What the expression says of each player (%i0)."""
    said = []
    for piece in pieces(players):
        said += evaluate("iter(" + " ".join(piece) + f",{expression},,|)").split("|")
    if len(said) != len(players):
        sys.exit(f"The game answered for {len(said)} of {len(players)} characters.")
    return dict(zip(players, said))


def characters(refs):
    found = [character(ref) for ref in refs.split() if re.match(r"#\d+", ref)]
    count["refs that name nobody here"] += found.count(None)
    return list(dict.fromkeys(filter(None, found)))


def compare(what, found, wanted):
    count["compared"] += 1
    if found != wanted:
        different[what] += 1


STAFF = {2: "role^guildmaster|role^architect|role^councilor|role^wizard|role^immortal", 4: "role^councilor|role^wizard|role^immortal", 5: "role^wizard|role^immortal"}
TERMS = {"LK.ISAPPROVED/1": "role^approved|" + STAFF[2], "LK.GTEBITTYPE/4": STAFF[4], "LK.MEMBER/1": "", "LK.MODERATE/1": "", "LK.ADMIN/1": "", "": ""}


def keys(lock):
    """An old lock as the choices of a new one. LK.MEMBER, LK.MODERATE and LK.ADMIN are the lists, which are added apart."""
    choices = []
    for term in lock.split("|"):
        if found := re.fullmatch(r"LK\.FACMEMBER/#(\d+)", term):
            choices += evaluate(f"u({group}/FUN`API`LOCK,{groups[found[1]]},members)").split("|")
        elif found := re.fullmatch(r"LK\.FACLTERANK/#(\d+)_(\d+)", term):
            choices += [f"GROUPS`MEMBER`{groups[found[1]].upper()}`RANK:{rank}" for rank in range(1, int(found[2]) + 1)]
        elif term in TERMS:
            choices += TERMS[term].split("|")
        else:
            sys.exit(f"The old lock {term} is not one this tool knows.")
    return choices


def joined(*lists):
    return "|".join(dict.fromkeys(choice for choices in lists for choice in choices if choice))


def allows(lock, who, old, faction):
    """Whether an old lock let somebody in, worked out from the old rules; who is what about() found."""
    for term in lock.split("|"):
        if term == "LK.ISAPPROVED/1" and (old["approved"] or int(who["bittype"]) >= 2):
            return True
        if term == "LK.GTEBITTYPE/4" and int(who["bittype"]) >= 4:
            return True
        if term.startswith("LK.FACMEMBER") and who[faction, "in"] == "1":
            return True
        if (rank := re.search(r"LTERANK/#\d+_(\d+)", term)) and who[faction, "rank"].isdigit() and int(who[faction, "rank"]) <= int(rank[1]):
            return True
    return False


world.update(objects(flat))
game.connect(server, account)

radio = evaluate("first(iter(lsearch(all,name,Radio),if(hasattr(%i0,CMD`RADIO),%i0)))")
if not re.fullmatch(r"#\d+", radio):
    sys.exit("This game has no radio package. Install radio from SharpMUSH's package library first.")
if evaluate(f"hasattr({radio},DATA`CONFIG`REAL-NAMES)") != "1":
    sys.exit("The radio package is too old. Install version 1.14.0 or newer.")
group = evaluate("first(iter(lsearch(all,name,Groups),if(hasattr(%i0,FUN`API`LOCK),%i0)))")
for number, key in groups.items():
    if evaluate(f"u({group}/FUN`API`KEY,{key})") != key:
        sys.exit(f"This game has no group with the key given for #{number}.")

# Channels have a title and no more. This object, the mogrifier of every channel, reads two things from the speaker's own
# attributes, as the old game did: CHANTITLE`<CHANNEL>, a title that is code, and CHANALTEREGO`<CHANNEL>, another name.
NAMES = "Channel Names"
names = evaluate(f"first(lsearch(all,name,{NAMES}))")
if not names and not check:
    run(f"@create {NAMES}", "Created")
    names = evaluate(f"first(lsearch(all,name,{NAMES}))")
    run(f"@chown {names}=[config(package_manager)]")
    run(f"@set {names}=!halt")  # @chown sets it, and a halted object's code is shown instead of run
    run(f"@tel {names}=[config(package_manager)]")
    run(f"@power {names}=see_all", "granted")
    run(f"&MOGRIFY`TITLE {names}=[if(hasattr(%#,CHANTITLE`%<channel>),u(%#/CHANTITLE`%<channel>),%<value>)]", "Set")
    run(f"&MOGRIFY`PLAYERNAME {names}=[if(hasattr(%#,CHANALTEREGO`%<channel>),get(%#/CHANALTEREGO`%<channel>)%b%(%<value>%),%<value>)]", "Set")

# The Ancestor Player draws every player's channel lines: CHANCOLOR`<CHANNEL> on the listener colours the channel's name.
painter = evaluate("config(ancestor_player)")
if not check:
    run(f"&CHATFORMAT {painter}=[if(cand(hasattr(%!,CHANCOLOR`%<channel>),strmatch(%<default>,<%<channel>>*)),<[ansi(get(%!/CHANCOLOR`%<channel>),%<channel>)]>[mid(%<default>,add(strlen(%<channel>),2),100000)],%<default>)]", "Set")
if check:
    compare("Channel Names runs its code", evaluate(f"hasflag({names},halt)"), "0")
    compare("Channel Names keeps a plain title", evaluate(f"uargs({names}/MOGRIFY`TITLE,channel,nothing,value,plain)"), "plain")
lister = evaluate("first(lsearch(all,name,Old Command Names))")  # +channel of the package old-commands reads CATEGORY`<CHANNEL>
if not lister.startswith("#"):
    sys.exit("The package old-commands is not installed.")
game.meet_everybody()
one = next(objid for objid in here.values() if objid.startswith("#1:"))
players = [(held, objid) for held in world.values() if held["player"] and not held["gone"] and (objid := character(f"#{held['n']}"))]
missing = [objid for objid, said in about([objid for held, objid in players if re.match(r"[1-9]", held["a"].get("GAME.APPROVED", ""))], "t(testlock(role^approved,%i0))").items() if said != "1"]
if missing:
    sys.exit(f"{len(missing)} approved characters have no role approved. The lines of settings.txt come first.")
if check:
    everybody = list(dict.fromkeys(here.values()))
    state = {objid: {} for objid in everybody}
    questions = {"bittype": "bittype(%i0)"} | {(key, "in"): f"t(testlock(role^group-{key},%i0))" for key in groups.values()} | {(key, "rank"): f"get(%i0/GROUPS`MEMBER`{key.upper()}`RANK)" for key in groups.values()}
    for name, question in questions.items():
        for objid, said in about(everybody, question).items():
            state[objid][name] = said
    past = {objid: {"approved": int(re.sub(r"\D.*", "", held["a"].get("GAME.APPROVED", "")) or 0) > 0} for held, objid in players}

for held in sorted((held for held in world.values() if held["parent"] in OLD and held["n"] != RADIO and not held["gone"]), key=lambda held: held["n"]):
    a, sort = held["a"], held["parent"]
    kind = "channels" if sort == CHANNEL else "frequencies"
    category = a.get("CATEGORY", "").strip()  # the heading a channel had in the list
    ref = f"#{held['n']}:{a['__OBJID_INTERNAL']}"
    locks = {what: a.get(what + "LOCK", "") for what in ("TALK", "MODERATE", "ADMIN")}
    if sort == CHANNEL:
        locks |= {what: "LK.GTEBITTYPE/4" for what in ("MODERATE", "ADMIN") if not locks[what]}
    factions = set(re.findall(r"LK\.FAC\w+/#(\d+)", "|".join(locks.values())))
    if factions - groups.keys():
        count[kind + " waiting for a group"] += 1
        continue
    faction = groups[factions.pop()] if factions else None
    # A channel's name has no spaces here, because "+name text" ends the name at the first one.
    name = held["name"].strip().replace(" ", "-") if sort == CHANNEL else held["name"].strip()
    colours = a.get("#220", held["name"]).strip()
    if sort == CHANNEL:
        colours = colours.replace(" ", "-") if "<" not in colours else re.sub(r"(<[^>]*>)|[ ]", lambda m: m[1] or "-", colours)
    if plain(colours) != name:
        colours = name
    # A frequency's name in one colour is stored plain with the colour beside it, so a player can still choose their own.
    # A name in several colours has no such place, and keeps them in the name itself.
    colour = ""
    if sort == RADIO:
        looks = {codes for letter, codes in coloured(colours)}
        if len(looks) == 1:
            codes = looks.pop()
            colour = "".join(sorted(codes)) if all(len(code) == 1 for code in codes) else codes[0] if len(codes) == 1 else ""
            if codes and not colour:
                looks.add(codes)
        count["frequency names in several colours"] += bool(looks)
    members, moderators, admins = characters(a.get("MEMBERS", "")), characters(a.get("MODERATORS", "")), characters(a.get("ADMINS", "") + " " + a.get("OWNER", ""))
    # A character is on when its own list has the channel, or the channel's list has the character. /leave took somebody
    # off both, so whoever is on their own list alone never left: the channel lost them.
    on = characters(a.get("JOINED", ""))
    lost = [objid for player, objid in players if held["n"] in map(int, re.findall(r"#(\d+)", player["a"].get("CHANNELS." + OLD[sort], ""))) and objid not in on]
    count["put back on, because only their own list had it"] += len(lost)
    on += lost
    listed = lambda people: [f"=#{objid[1:].split(':')[0]}" for objid in people]
    wizards = STAFF[5].split("|")
    leaders = evaluate(f"u({group}/FUN`API`LOCK,{faction},moderators)").split("|") if faction else []
    admin = joined(keys(locks["ADMIN"]), wizards, listed(admins))
    moderate = joined(leaders, keys(locks["MODERATE"]), admin.split("|"), listed(moderators))
    # An empty lock lets everybody in. A frequency without one was its members' alone; a channel was everybody's.
    talk = "" if sort == CHANNEL and not locks["TALK"] else joined(keys(locks["TALK"]) if locks["TALK"] else [], moderate.split("|"), listed(members))
    # The old game sent nothing to somebody who was on it but no longer passed its lock, such as a former member of a
    # faction. Here they would hear it, so they are not put on.
    if check:
        leads = about(list(state), f"t(testlock({'|'.join(leaders)},%i0))") if faction else {}
        may = {}
        for objid, who in state.items():
            before = past.get(objid, {"approved": False})
            runs = int(who["bittype"]) >= 5 or objid in admins or allows(locks["ADMIN"], who, before, faction)
            keeps = runs or objid in moderators or allows(locks["MODERATE"], who, before, faction) or leads.get(objid) == "1"
            may[objid] = (keeps or objid in members or allows(locks["TALK"], who, before, faction) or sort == CHANNEL and not locks["TALK"], keeps, runs)
        passing = [objid for objid in on if may[objid][0]]
    else:
        passes = about(on, f"t(testlock({talk},%i0))") if talk and on else {}
        passing = [objid for objid in on if passes.get(objid, "1") == "1"]
    count["on one without passing its lock, left out"] += len(on) - len(passing)
    count["of those, former members of a group"] += (len(on) - len(passing)) * bool(faction)
    on = passing
    gagged = [objid for objid in characters(a.get("GAGGED", "")) if objid in on]
    titles, egos, shades, words = {}, {}, {}, []
    # What a channel has no place for goes on the character, under the channel's name: code is an attribute that holds a
    # title as code, mask the other name, paint the colour of the channel's name.
    code, mask, paint = {}, {}, {}
    stem = "CHANINFO." + ref.replace(":", "_")
    for player, objid in players:
        mine = player["a"]
        if title := mine.get(stem + ".TITLE", "").strip():
            if re.search(r"\[\w+\(", title):
                if title != "[u(chantitle)]" or sort != CHANNEL:
                    sys.exit(f"A title on the channel from #{held['n']} is code this tool does not know.")
                code[objid] = "u(%!/CHANTITLE)"
            elif a.get("CONFIG.TITLES.VALUE") == "0":
                count["titles on a frequency without titles, left out"] += 1
            elif sort == CHANNEL and objid not in on:
                code[objid] = styled(title)  # shows again when they come back
            else:
                titles[objid] = title
        if ego := mine.get(stem + ".ALTEREGO", "").strip():
            if sort == RADIO:
                egos[objid] = ego
            else:
                mask[objid] = styled(ego)
        owner = re.match(r"#(\d+)", mine.get("_ACCOUNT", ""))
        if owner and int(owner[1]) in world and (shade := world[int(owner[1])]["a"].get(stem + ".COLOR", "").strip()):
            if sort == RADIO and objid in on:
                shades[objid] = shade.lower() if shade[0] == "#" else shade
            elif sort == CHANNEL and objid in on:
                paint[objid] = shade.lower() if shade[0] == "#" else "+" + shade if shade.startswith("xterm") else shade
        for key, value in mine.items():
            if (word := re.fullmatch(rf"CHANNELS\.{OLD[sort]}\.ALIAS\.(\S+)", key)) and value.split(":")[0] == f"#{held['n']}":
                words.append((objid, word[1].upper() if sort == CHANNEL else word[1].lower()))
    text = a.get(DESCRIPTION, "").strip()

    if sort == CHANNEL:
        there = evaluate(f"cowner({typed(name)})").startswith("#") and not evaluate(f"cowner({typed(name)})").startswith("#-")
    else:
        number = evaluate(f"squish(iter(u({radio}/FUN`IDS),if(strmatch(u({radio}/FUN`NAME,%i0),{typed(name)}),%i0)))")
        there = number.isdigit()

    if not check:
        if there:
            count[kind + " here already"] += 1
            continue
        if sort == CHANNEL:
            run(f"@channel/add {styled(colours)}=player quiet", "created")
            if one not in on:
                run(f"@channel/off {typed(name)}=#1", "leave")
            if text:
                run(f"@channel/describe {typed(name)}={styled(text)}", "description set")
            run(f"@channel/buffer {typed(name)}={KEEP}")
            for piece in pieces([objid for objid in on if objid != one]):
                run(f"@dolist/inline {' '.join(piece)}=@channel/on {typed(name)}=##")
            for objid, title in titles.items():
                run(f"@force/inline {objid}=@channel/title {typed(name)}={typed(styled(title))}")
            for objid in gagged:
                run(f"@force/inline {objid}=@channel/gag {typed(name)}")
            for objid, word in words:
                run(f"@set {objid}=CHANALIAS`{word}:{typed(name)}", "Set")
            for what in ("join", "speak", "see") if talk else ():
                run(f"@clock/{what} {typed(name)}={talk}", "lock set")
            run(f"@clock/mod {typed(name)}={moderate}", "lock set")
            run(f"@channel/mogrifier {typed(name)}={names}")
            if category:
                run(f"&CATEGORY`{name} {lister}={category}", "Set")
            for objid, value in code.items():
                run(f"&CHANTITLE`{name} {objid}={value}", "Set")
            for objid, value in mask.items():
                run(f"@set {objid}=CHANALTEREGO`{name}:{value}", "Set")
            for objid, value in paint.items():
                run(f"&CHANCOLOR`{name} {objid}={value}", "Set")
        else:
            run(f"+radio/create {name}={typed(a.get('CATEGORY', '').strip())}", "Done:")
            number = evaluate(f"get({radio}/DATA`COUNTER)")
            branch = f"DATA`FREQUENCY`{number}`"
            run(f"+radio/options {name}/keep={KEEP}", "Done:")
            leaves = {"NAME": typed(name) if colour else styled(colours), "COLOR": colour, "DESC": styled(text), "LOCK`TALK": talk, "LIST`MEMBER": " ".join(members), "LIST`MODERATOR": " ".join(moderators)}
            if faction:
                leaves |= {"LOCK`MODERATE": joined(moderate.split("|"), ["perm^softcode.radio.moderate"]), "LOCK`ADMIN": joined(admin.split("|"), ["perm^softcode.radio.admin"])}
            for leaf, value in leaves.items():
                if value:
                    run(f"@set {radio}={branch}{leaf}:{value}", "Set")
            run(f"@set {radio}={branch}LIST`ADMIN:{' '.join(admins)}" if admins else f"@wipe {radio}/{branch}LIST`ADMIN")
            for piece in pieces(on):
                run(f"@dolist/inline {' '.join(piece)}=@feed/join radio/{number}=##")
            for piece in pieces(gagged):
                run(f"@dolist/inline {' '.join(piece)}=@feed/gag radio/{number}=##")
            for leaf, values in {"TITLE": titles, "ALTEREGO": egos, "COLOR": shades}.items():
                for objid, value in values.items():
                    value = value if leaf == "COLOR" else styled(value)
                    run(f"@set {radio}=DATA`PLAYER`{objid.replace('#', '').replace(':', '_')}`{leaf}`{number}:{value}", "Set")
            for objid, word in words:
                if not re.fullmatch(r"[a-z0-9.-]+", word) or word == "all":
                    sys.exit(f"A short name for the frequency from #{held['n']} is not one +radio allows.")
                run(f"@set {radio}=DATA`PLAYER`{objid.replace('#', '').replace(':', '_')}`ALIAS`{number}:{word}", "Set")
    else:
        compare("missing", there, True)
        if not there:
            continue
        full = {objid.split(":")[0]: objid for objid in state}
        if sort == CHANNEL:
            compare("name", shown(f"cinfo({typed(name)},name)"), expected(colours))
            compare("description", shown(f"cdesc({typed(name)})"), expected(text))
            compare("recall", evaluate(f"cbuffer({typed(name)})"), str(KEEP))
            found = [full[number] for number in evaluate(f"cwho({typed(name)},all)").split()]
            status = about(found, f"cstatus(%i0,{typed(name)})") if found else {}
            off = [objid for objid, said in status.items() if "GAG" in said.upper()]
            get = lambda objid: f"ctitle({objid},{typed(name)})"
            has = {objid for objid, said in about(found, f"t(strlen(ctitle(%i0,{typed(name)})))").items() if said == "1"} if found else set()
            asks = {what: evaluate(f"clock({typed(name)}/{what})") for what in ("join", "speak", "see", "mod")}
            asks = {what: f"t(testlock({lock},%i0))" if lock else "1" for what, lock in asks.items()}
            level = {"join": 1, "speak": 1, "see": 1, "mod": 2}
            for objid, word in words:
                compare("short name", evaluate(f"get({objid}/CHANALIAS`{word})"), name)
            compare("category of a channel", evaluate(f"get({lister}/CATEGORY`{name})"), category)
            compare("mogrifier", evaluate(f"num(cmogrifier({typed(name)}))"), names)
            for objid, value in code.items():
                compare("title kept on the character", evaluate(f"t(strlen(u({objid}/CHANTITLE`{name})))"), "1")
            for objid, value in mask.items():
                compare("alterego on a channel", evaluate(f"hasattr({objid},CHANALTEREGO`{name})"), "1")
            for objid, value in paint.items():
                said = evaluate(f"render(uargs({objid}/CHATFORMAT,channel,{typed(name)},default,<{typed(name)}> Somebody waves),ansi)")
                compare("own colour for a channel", said, evaluate(f"render(<[ansi({value},{typed(name)})]> Somebody waves,ansi)"))
            count["titles kept on the character"] += len(code)
            count["alteregos on a channel"] += len(mask)
            count["own colours for a channel"] += len(paint)
        else:
            leaf = lambda key: evaluate(f"get({radio}/DATA`FREQUENCY`{number}`{key})")
            painted = f"u({radio}/FUN`PAINT,{colour},get({radio}/DATA`FREQUENCY`{number}`NAME))" if colour else f"get({radio}/DATA`FREQUENCY`{number}`NAME)"
            compare("name", shown(painted), expected(colours))
            compare("colour", leaf("COLOR"), colour)
            compare("description", shown(f"get({radio}/DATA`FREQUENCY`{number}`DESC)"), expected(text))
            compare("category", leaf("CATEGORY"), a.get("CATEGORY", "").strip())
            compare("recall", evaluate(f"feedinfo(radio/{number},max_messages)"), str(KEEP))
            for key, wanted in {"MEMBER": members, "MODERATOR": moderators, "ADMIN": admins}.items():
                compare("list", sorted(leaf("LIST`" + key).split()), sorted(wanted))
            found = evaluate(f"feedwho(radio/{number})").split()
            off = evaluate(f"feedwho(radio/{number},gag)").split()
            branch = lambda what, objid: f"get({radio}/DATA`PLAYER`{objid.replace('#', '').replace(':', '_')}`{what}`{number})"
            get = lambda objid: branch("TITLE", objid)
            holders = lambda what: {"#" + key.split("`")[2].replace("_", ":") for key in evaluate(f"lattr({radio}/DATA`PLAYER`*`{what}`{number})").split() if "`" in key}
            has = holders("TITLE")
            compare("alterego", holders("ALTEREGO"), set(egos))
            compare("short name", {objid: evaluate(branch("ALIAS", objid)) for objid in holders("ALIAS")}, dict(words))
            # Typed after a dot, it has to mean this frequency, whatever else the player is on.
            for objid, word in words:
                key = objid.replace("#", "").replace(":", "_")
                compare("short name finds", evaluate(f"setq(viewer_key,{key})[u({radio}/FUN`FIND`OWN,{word})]"), number)
                compare("short name is another's name", evaluate(f"words(iter(u({radio}/FUN`JOINED,{objid}),if(cand(neq(%i0,{number}),strmatch(edit(u({radio}/FUN`NAME,%i0),%b,),{word})),1)))"), "0")
            compare("own colour", {objid: evaluate(branch("COLOR", objid)) for objid in holders("COLOR")}, shades)
            for objid, ego in egos.items():
                compare("alterego", shown(branch("ALTEREGO", objid)), expected(ego))
            asks = {what: f"u({radio}/FUN`{call},{number},%i0)" for what, call in {"join": "CAN`JOIN", "speak": "CAN`TALK", "mod": "IS`MOD", "admin": "IS`ADMIN"}.items()}
            level = {"join": 1, "speak": 1, "mod": 2, "admin": 3}
        compare("who is on", sorted(found), sorted(on))
        compare("who had it off", sorted(off), sorted(gagged))
        compare("title", has, set(titles))
        for objid, title in titles.items():
            compare("title", shown(get(objid)), expected(title))
        count["people on " + kind] += len(found)
        count["who has one gagged"] += len(off)
        count["titles"] += len(titles)
        count["alteregos"] += len(egos)
        count["short names for " + kind] += len(words)
        # Every player against the old rules, as the game answers now. What a group lets its moderators do is new.
        for what, question in asks.items():
            for objid, answer in about(list(state), question).items():
                compare("who may " + what, answer == "1", may[objid][level[what] - 1])
    count[kind] += 1

print(dict(count))
if check:
    print("different", dict(different))
    sys.exit(bool(different))
