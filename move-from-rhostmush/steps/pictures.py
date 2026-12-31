"""Puts the pictures of room-pictures.zip on the game's rooms.

    pictures.py make  ADDRESS ACCOUNT   uploads what the game's image library lacks, and gives each room its picture
    pictures.py check ADDRESS ACCOUNT   reads the rooms and the pictures back and compares them with rooms.json

rooms.json holds for each picture the room's name, the file, the words for people who can't see it, and the point the
portal keeps in view when it crops the picture ("0.5 0.3": the middle, a third from the top).
"""
import collections, hashlib, json, pathlib, sys, urllib.error, urllib.request, uuid, zipfile
import game

PICTURES = zipfile.ZipFile(pathlib.Path(__file__).resolve().parent.parent / "room-pictures.zip")
WANTED = json.loads(PICTURES.read("rooms.json"))
MAP = "first(squish(iter(lsearch(all,type,thing),if(hasattr(%i0,ROOMS`PLACE),%i0))))"


def fingerprint(content):
    return hashlib.sha256(content).hexdigest()


def rooms():
    """The objid of each picture's room. A name counts only on the map, and has to be there exactly once."""
    place = game.evaluate(f"objid({MAP})")
    if not place.startswith("#") or place.startswith("#-"):
        sys.exit("The game has no map yet. The pictures go in after it.")
    found = collections.defaultdict(list)
    for line in game.lines(f"iter(lsearch(all,type,room),if(match(lzone(%i0),num({place})),objid(%i0) [name(%i0)]),,%r)"):
        ref, _, name = line.strip().partition(" ")
        found[name].append(ref)
    if wrong := [f"{one['room']} ({len(found[one['room']])})" for one in WANTED if len(found[one["room"]]) != 1]:
        sys.exit("These names do not belong to exactly one room on the map: " + ", ".join(wrong))
    return {one["room"]: found[one["room"]][0] for one in WANTED}


def library():
    """The pictures the game has: name and content of the file, and the address."""
    have, skip = {}, 0
    while page := game.ask("GET", f"wiki-assets?skip={skip}&take=500"):
        have |= {(one["fileName"], one["sha256"].lower()): one["url"] for one in page}
        skip += len(page)
    return have


def upload(name, content):
    edge = uuid.uuid4().hex
    body = (f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + content + f"\r\n--{edge}--\r\n".encode()
    request = urllib.request.Request(game.server + "wiki-assets", body, {"content-type": f"multipart/form-data; boundary={edge}", "authorization": "Bearer " + game.token})
    try:
        with urllib.request.urlopen(request, timeout=120) as answer:
            return json.loads(answer.read())["url"]
    except urllib.error.HTTPError as error:
        sys.exit(f"The game did not take {name} (answer {error.code}). {error.read().decode('utf-8', 'replace')[:300]}")


def besides(room):
    """What the room says apart from its picture: its description, and every saved one."""
    return game.evaluate(f"sha1([get({room}/DESCRIBE)]|[get({room}/ROOMDESC`SHOWN)]|[iter(setdiff(lattr({room}/ROOMDESC`**),[lattr({room}/ROOMDESC`IMAGE)] [lattr({room}/ROOMDESC`IMAGE`**)]),%i0=[get({room}/%i0)],,|)])")


def make():
    where, have, new = rooms(), library(), 0
    home = game.evaluate("objid(loc(me))")
    for one in WANTED:
        room, content = where[one["room"]], PICTURES.read(one["file"])
        address = have.get((one["file"], fingerprint(content)))
        if not address:
            address, new = upload(one["file"], content), new + 1
        before = besides(room)
        game.run(f"@tel/quiet me={room}")
        if game.evaluate("objid(loc(me))") != room:
            sys.exit(f"#1 cannot enter {one['room']}.")
        game.run(f"+rdesc/image here={address}", "has a new picture")
        game.run(f"+rdesc/alt here={game.typed(one['words'])}", "are saved")
        for name in ("ROOMDESC`IMAGE`FOCAL", "IMAGE`FOCAL"):
            game.run(f"&{name} {room}={one['focal']}")
        if besides(room) != before:
            sys.exit(f"The descriptions of {one['room']} changed. That must not happen.")
    game.run(f"@tel/quiet me={home}")
    print(f"{len(WANTED)} rooms have their picture. {new} pictures were uploaded, {len(WANTED) - new} were there already.")


def check():
    where, different = rooms(), {}
    for one in WANTED:
        room = where[one["room"]]
        address, words, focal = (game.evaluate(f"get({room}/{name})") for name in ("IMAGE", "IMAGE`ALT", "IMAGE`FOCAL"))
        wrong = [what for what, same in (("words", words == one["words"]), ("point in view", focal == one["focal"])) if not same]
        try:
            with urllib.request.urlopen(game.server.removesuffix("/api/") + address, timeout=60) as answer:
                shown = answer.read()
        except (urllib.error.URLError, ValueError):
            shown = b""
        if fingerprint(shown) != fingerprint(PICTURES.read(one["file"])):
            wrong.append("picture")
        if wrong:
            different[one["room"]] = wrong
    print(f"{len(WANTED)} pictures compared, different {different}")
    if different:
        sys.exit(1)


game.connect(*sys.argv[2:4])
{"make": make, "check": check}[sys.argv[1]]()
