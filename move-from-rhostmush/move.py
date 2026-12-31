#!/usr/bin/env python3
"""Moves Convergence MUSH to SharpMUSH. README.md is the guide.

    python3 move.py ready      check move.conf and the files, and build SharpMUSH and the tool that writes to the world
    python3 move.py all        do every step below that is not done yet, up to and with "game"

    python3 move.py import     read the old game's database, mail and settings into a new world
    python3 move.py accounts   accounts and scenes
    python3 move.py packages   the first setup and every package
    python3 move.py data       boards, tickets, and what the characters and rooms keep
    python3 move.py game       settings, themes, factions, channels, radio, the map and the room pictures
    python3 move.py clean      delete the old code, once the staff have tried the game

    python3 move.py status     which steps are done
    python3 move.py undo STEP  put the game back as it was before STEP

The script starts and stops the server itself. It copies the game before every step. Each step compares its result with
the old game and stops when something differs. It prints counts, never names or texts.
"""
import configparser, contextlib, getpass, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time, urllib.error, urllib.request

HOME = pathlib.Path(__file__).resolve().parent
STEPS = HOME / "steps"
ORDER = ["import", "accounts", "packages", "data", "game", "clean"]
ACCOUNTS = 105  # the parent of the old game's account objects
MASTER_ROOM = 30
sys.path.insert(0, str(STEPS))
import game  # noqa: E402


def settings():
    file = HOME / "move.conf"
    if not file.exists():
        sys.exit("There is no move.conf. Copy move.conf.example to move.conf and fill it in.")
    conf = configparser.ConfigParser(interpolation=None)
    conf.read(file)
    return conf


conf = settings() if sys.argv[1:] else None


def path(section, key):
    return (HOME / os.path.expanduser(conf[section][key].strip())).resolve()


def work(name):
    return path("move", "folder") / name


GAME = "game"  # the finished game: the folder that goes to the real server
WORLD = "game/lightning"


# The record of the finished steps, and the copies of the game.

def record():
    file = work("progress.json")
    return json.loads(file.read_text()) if file.exists() else {}


def note(**changes):
    kept = record() | changes
    work("progress.json").write_text(json.dumps({key: value for key, value in kept.items() if value}, indent=1))


def copy_game(step):
    """Copies the game to before-STEP."""
    target, part = work(f"before-{step}"), work(f"before-{step}.part")
    shutil.rmtree(part, ignore_errors=True)
    shutil.copytree(work(GAME), part)
    shutil.rmtree(target, ignore_errors=True)
    part.rename(target)


def undo(step):
    """Puts the game back as it was before the step, and forgets that step and the ones after it."""
    if step not in ORDER:
        sys.exit(f"Name the step to undo: {', '.join(ORDER)}.")
    if record().get(step) is None:
        sys.exit(f"{step} has not run, so there is nothing to undo.")
    if step != "import" and not work(f"before-{step}").exists():
        sys.exit(f"There is no copy of the game from before {step}.")
    if answers("/health"):
        sys.exit(f"A server answers at {address()}. Stop it first.")
    shutil.rmtree(work(GAME), ignore_errors=True)
    if step != "import":
        shutil.copytree(work(f"before-{step}"), work(GAME))
    note(**{after: None for after in ORDER[ORDER.index(step):]})
    print(f"The game is as it was before {step}.")


# The server.

def address():
    return f"http://127.0.0.1:{conf['move']['port'].strip()}"


def answers(where="/ready"):
    try:
        with urllib.request.urlopen(address() + where, timeout=5) as answer:
            return answer.status == 200
    except (urllib.error.URLError, OSError):
        return False


def need_docker():
    if "NATS_URL" not in os.environ and (not shutil.which("docker") or subprocess.run(["docker", "info"], capture_output=True).returncode):
        sys.exit("Docker does not run. The server needs it for its message broker.")


@contextlib.contextmanager
def server(**settings):
    """Runs the server on the world while the block runs. It answers on this computer only."""
    if answers("/health"):
        sys.exit(f"Another program answers at {address()}. Stop it, or set another \"port\" in move.conf.")
    need_docker()
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PENNMUSH_") and key != "MOVE_PASSWORD"}
    environment |= {"SHARPMUSH_LIGHTNING_PATH": str(work(WORLD)), "Wiki__AssetRoot": str(work(GAME) / "wiki-assets"),
                    "SHARPMUSH_MAP_PICTURES_PATH": str(work("map-pictures")), "ASPNETCORE_ENVIRONMENT": "Production", "DOTNET_ENVIRONMENT": "Production",
                    "ASPNETCORE_URLS": address(), "SHARPMUSH_BACKUP_PACKAGE_KEEP": "0", **settings}
    with open(work("server.log"), "a") as log:
        process = subprocess.Popen(["dotnet", "run", "-c", "Release", "--no-build", "--no-launch-profile"], cwd=path("move", "source") / "SharpMUSH.Server",
                                   env=environment, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    try:
        yield process
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(120)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                sys.exit("The server did not stop within two minutes and was ended. Do this step again.")


def until_ready(process):
    print("Starting the server", flush=True)
    for _ in range(300):
        if process.poll() is not None:
            sys.exit(f"The server stopped by itself. The end of {work('server.log')} says why.")
        if answers():
            return
        time.sleep(1)
    sys.exit(f"The server was not ready after five minutes. The end of {work('server.log')} says why.")


# Running the parts.

def call(what, *command):
    """Runs one part. It prints its own counts; when it fails, the step ends."""
    print(f"\n{what}", flush=True)
    if subprocess.run([str(part) for part in command]).returncode:
        sys.exit(f"\nStopped at: {what}. Nothing after it was done.")


def script(what, name, *rest):
    call(what, sys.executable, STEPS / name, *rest)


def tool(what, step, *rest):
    call(what, "dotnet", work("tool") / "ConvergenceMove.dll", step, work(WORLD), *rest)


def online():
    return address(), conf["move"]["account"].strip()


def password():
    if "MOVE_PASSWORD" not in os.environ:
        account = conf["move"]["account"].strip()
        if record().get("packages") == "done":
            os.environ["MOVE_PASSWORD"] = getpass.getpass(f"Password of the account {account}: ")
            return
        while True:
            chosen = getpass.getpass(f"Choose a password for the account {account}, which plays #1: ")
            if chosen == getpass.getpass("The same password again: "):
                break
            print("The two are not the same.")
        os.environ["MOVE_PASSWORD"] = chosen


def ready():
    source = path("move", "source")
    for key, what in (("flatfile", "the old game's database"), ("mail", "the old game's mail"), ("mail folders", "the old game's mail folders"),
                      ("config", "the old game's main configuration file"), ("scenes", "the backup of the scene database")):
        if not path("old game", key).is_file():
            sys.exit(f"{path('old game', key)} is not there. Set \"{key}\" in move.conf: {what}.")
    for name in ("codesuite.conf", "objects.conf"):
        if not (path("old game", "config").parent / name).is_file():
            sys.exit(f"Put {name} beside {path('old game', 'config').name}. Without it the game gets the wrong Master Room.")
    with open(path("old game", "flatfile"), "rb") as flat, open(path("old game", "scenes"), "rb") as scenes:
        if flat.read(1) != b"+" or scenes.read(2) == b"\x1f\x8b":
            sys.exit("Unpack the database and the scene backup first. move.conf names a file that is still packed.")
    for name in ("newcomer-rooms.txt", "room-pictures.zip"):
        if not (HOME / name).is_file():
            sys.exit(f"Put {name} beside move.py. It comes with the archive move-tools.tar.gz and is not in the public repository.")
    if not (source / "SharpMUSH.sln").exists():
        sys.exit(f"{source} is not SharpMUSH's source. Set \"source\" in move.conf.")
    if not conf["move"]["account"].strip():
        sys.exit("Fill in \"account\" in move.conf: a name for the portal account that will play #1.")
    if not shutil.which("dotnet"):
        sys.exit("There is no dotnet command. Install the .NET SDK that global.json in SharpMUSH's source names.")
    need_docker()
    path("move", "folder").mkdir(parents=True, exist_ok=True)
    path("move", "folder").chmod(0o700)
    free = shutil.disk_usage(path("move", "folder")).free >> 30
    if free < 10:
        sys.exit(f"The disk has {free} GB free. The copies of the game need 10.")
    quiet = ("-c", "Release", "-v", "quiet", "--nologo", "-clp:ErrorsOnly")
    call("Building SharpMUSH (a few minutes the first time)", "dotnet", "build", *quiet, source / "SharpMUSH.Server", "-p:SkipFormatVerification=true")
    call("Building the tool that writes to the world", "dotnet", "build", *quiet, HOME / "world" / "ConvergenceMove.csproj", f"-p:SharpMush={source}", "-o", work("tool"))
    print("\nReady. Next: python3 move.py all")


def bring_in(private):
    old = {"PENNMUSH_DATABASE_PATH": "flatfile", "PENNMUSH_MAIL_DATABASE_PATH": "mail", "PENNMUSH_MAIL_FOLDERS_PATH": "mail folders", "PENNMUSH_CONFIG_PATH": "config"}
    old = {name: str(path("old game", key)) for name, key in old.items()}
    work("server.log").unlink(missing_ok=True)
    work(GAME).mkdir(exist_ok=True)
    print("Reading the old game")
    # The server reads and checks the old game, then stops by itself. The second start opens the world it made.
    with server(**old) as process:
        try:
            process.wait(900)
        except subprocess.TimeoutExpired:
            sys.exit(f"The import did not end. {work('server.log')} says how far it came.")
    if "is validated; a process restart is required" not in work("server.log").read_text(errors="replace"):
        sys.exit(f"The import failed. {work('server.log')} says why.")
    with server(**old) as process:
        until_ready(process)
        if not game.ask("GET", "setup/status")["needsSetup"]:
            sys.exit("Somebody has set up this game already.")
    for left in ("previous", "dataprotection-keys.previous", "imports", "backups"):  # the empty world the import replaced
        shutil.rmtree(work(f"{WORLD}.{left}"), ignore_errors=True)


def accounts(private):
    tool("Making the accounts", "accounts", ACCOUNTS)
    script("Reading the scenes", "scenes.py", path("old game", "scenes"), private / "scenes.jsonl.gz")
    tool("Putting in the scenes", "scenes", private / "scenes.jsonl.gz")
    tool("Reading them back", "check", private / "poses.txt")
    script("Comparing them with the backup", "check_scenes.py", path("old game", "scenes"), private / "poses.txt")


def package_groups():
    """packages.txt as pairs of a source and the packages of one line."""
    for line in (HOME / "packages.txt").read_text().splitlines():
        if ":" in line and not line.startswith("#"):
            source, _, names = line.partition(":")
            yield source.strip(), names.split()


def installed():
    return {entry["package"]["id"] for entry in game.ask("GET", "packages")}


def remote(key):
    """The name the server has for a package repository. It is added when the server does not have it."""
    url, branch = conf["packages"][key].strip(), conf["packages"].get(f"{key} branch", "").strip() or None
    known = next((one for one in game.ask("GET", "packages/remotes") if one["url"].lower().removesuffix(".git") == url.lower()), None)
    if known and (known.get("branch") or None) == branch:
        return known["name"]
    name = known["name"] if known else f"convergence-{key}" if key == "library" else key
    game.ask("POST", "packages/remotes", {"name": name, "url": url, "trust": "community", "branch": branch})
    return name


def install(source, names):
    missing = [name for name in names if name not in installed()]
    if not missing:
        return
    print("Installing", *missing, flush=True)
    wanted = [{"targetId": name, "action": 0, "source": {"remote": source, "path": name}} for name in missing]
    plan = game.ask("POST", "packages/batches/plan", {"intents": wanted})
    if plan["blockers"] or not plan.get("reviewToken"):
        sys.exit("The server refuses these packages: " + " ".join(dict.fromkeys(blocker["message"] for blocker in plan["blockers"])))
    state = game.ask("POST", "packages/batches/apply", {"reviewToken": plan["reviewToken"]})
    while str(state["state"]) in ("Pending", "Running", "0", "1"):
        time.sleep(1)
        state = game.ask("GET", "packages/batches/" + state["id"])
    if lost := [name for name in missing if name not in installed()]:
        said = " ".join(str(step.get("message") or "") for step in state["steps"])
        sys.exit(f"Not installed: {' '.join(lost)}. {said}".strip())


def packages(private):
    with server() as process:
        until_ready(process)
        set_up(*online())


def set_up(where, account):
    if game.ask("GET", "setup/status")["needsSetup"]:
        print(f"\nMaking the account {account}, which plays #1")
        said = game.ask("POST", "setup/complete", {"username": account, "password": os.environ["MOVE_PASSWORD"]}, may_fail=True)
        if isinstance(said, tuple):
            sys.exit(f"The server refused the account: {said[1]} Change it in move.conf, or run the step again with another password.")
    game.connect(where, account)
    if game.evaluate("config(master_room)").lstrip("#") != str(MASTER_ROOM):
        sys.exit(f"The Master Room is not #{MASTER_ROOM}. Check the configuration files, then: python3 move.py undo import")
    for handler in game.ask("GET", "setup/wizard")["handlers"]:
        if not handler["dbref"]:
            print(f"Making the {handler['kind']} handler")
            game.ask("PUT", f"setup/wizard/handlers/{handler['kind']}", {"mode": "create"})
    # The old game has no Ancestor Room and no Ancestor Player. The packages shortdescs and colors write on them, and the
    # line below lets a room show its picture in "look", as on a new SharpMUSH game.
    if game.evaluate("t(isdbref(config(ancestor_room)))") != "1":
        game.run("@dig Ancestor Room")
        game.run("@config/set ancestor_room=[after(first(lsearch(all,name,Ancestor Room)),#)]")
        game.run("&DESCFORMAT [config(ancestor_room)]=[localize(setq(description,if(or(strlen(%0),hasattrp(%!,DESCRIBE)),%0,You see nothing special.))"
                 "[if(hasattrval(%!,IMAGE),figure(v(IMAGE),v(IMAGE`ALT),,left,%q<description>),%q<description>)])]")
        if "figure" not in game.evaluate("get(config(ancestor_room)/DESCFORMAT)"):
            sys.exit("The Ancestor Room could not be made.")
    if game.evaluate("t(isdbref(config(ancestor_player)))") != "1":
        game.run("@create Ancestor Player")
        game.run("@config/set ancestor_player=[after(first(lsearch(all,name,Ancestor Player)),#)]")
    groups = list(package_groups())
    shipped = [name for source, names in groups if source == "server" for name in names]
    have = {package["id"] for package in game.ask("GET", "setup/wizard")["packages"] if package["installed"]}
    if not set(shipped) <= have:
        print(f"Installing {len(shipped)} packages that come with SharpMUSH", flush=True)
        game.ask("PUT", "setup/wizard/packages", {"installed": sorted(have | set(shipped))})
    for source, names in groups:
        if source in ("library", "convergence"):
            install(remote(source), names)
    game.ask("POST", "setup/wizard/finish")
    wanted = {name for source, names in groups if source != "map" for name in names}
    if lost := wanted - installed():
        sys.exit(f"Not installed: {' '.join(sorted(lost))}.")
    print(f"{len(wanted)} packages are in.")


def data(private):
    flat = path("old game", "flatfile")
    script("Reading the boards and tickets", "boards.py", flat, private / "boards.jsonl.gz")
    tool("Putting in the boards", "boards", private / "boards.jsonl.gz")
    tool("Putting in the tickets", "tickets", private / "boards.jsonl.gz")
    script("Reading what the characters keep", "characters.py", flat, private / "characters.jsonl.gz")
    tool("Putting in their files, descriptions, fields, time zones and watch lists", "characters", private / "characters.jsonl.gz")
    tool("Putting in the alts, the accounts' watch lists and the name colours", "choices", private / "characters.jsonl.gz")
    script("Reading the rooms' saved descriptions", "rooms.py", flat, private / "rooms.jsonl.gz")
    tool("Putting them in", "rooms", private / "rooms.jsonl.gz")
    tool("Reading everything back", "list", private / "listing.jsonl")
    script("Comparing the boards and tickets", "check_boards.py", private / "boards.jsonl.gz", private / "listing.jsonl")
    script("Comparing the characters", "check_characters.py", private / "characters.jsonl.gz", private / "listing.jsonl")
    script("Comparing the rooms", "check_rooms.py", flat, private / "rooms.jsonl.gz", private / "listing.jsonl")


def type_lines(file):
    """Types a file line by line as #1. A line the game does not know or refuses ends the step."""
    print(f"\nTyping {file}", flush=True)
    for number, line in enumerate((HOME / file).read_text().splitlines(), 1):
        if not line or line.startswith("@@"):
            continue
        started = time.time()
        said = game.say(line)
        if os.environ.get("MOVE_SHOW"):
            print(f"{number} {time.time() - started:.1f}s {line[:60]} => {said[:120]!r}")
        if re.search(r"Huh\?|#-1|#-2|[Pp]ermission denied|I don't|I can't|[Nn]o such|[Uu]nknown|not a valid|time limit", said):
            sys.exit(f"Line {number} of {file} was refused: {said[:300]}")


def place_map():
    for source, names in package_groups():
        if source == "map":
            install(remote("convergence"), names)
    said = game.say("@trigger/inline [first(lsearch(all,eval,\\[hasattr(##,ROOMS`PLACE)\\]))]/ROOMS`PLACE")
    if "Every room of the game is on the map" not in said:
        sys.exit(f"Not every room is on the map. The game said: {said[:500]}")
    print("Every room is on the map.")


def play(private):
    with server() as process:
        until_ready(process)
        play_on(path("old game", "flatfile"), online(), private / "groups.txt")


def play_on(flat, where, keys):
    game.connect(*where)
    type_lines("settings.txt")
    # Players may join and speak on a channel that staff make later. No command sets this, only the portal.
    game.ask("PATCH", "configuration", {"Flag.ChannelFlags": ["player"]})
    # The website's default look, dark and light: the old game's colours. The package theme-convergence brings both.
    for theme in ("convergence-classic", "convergence-classic-light"):
        game.ask("PUT", "themes/default", {"themeId": theme})
    script("Comparing approval, calls and travel", "check_settings.py", flat, *where)
    script("Making the themes (about a minute)", "themes.py", flat, "make", *where)
    script("Comparing the themes", "themes.py", flat, "check", *where)
    script("Making groups of the factions (about a minute)", "factions.py", flat, "make", *where)
    script("Comparing the groups", "factions.py", flat, "check", *where)
    script("Listing the groups", "factions.py", flat, "keys", keys)
    script("Giving the staff their titles", "staff.py", flat, "make", *where)
    script("Comparing them", "staff.py", flat, "check", *where)
    script("Making the channels and radio frequencies", "channels.py", flat, "make", *where, keys)
    script("Comparing them (about a minute)", "channels.py", flat, "check", *where, keys)
    type_lines("newcomer-rooms.txt")
    print("\nPutting the map on the game's rooms", flush=True)
    place_map()
    script("Putting the pictures on the rooms", "pictures.py", "make", *where)
    script("Comparing the pictures", "pictures.py", "check", *where)


def clean(private):
    # A start of its own, so that nothing the old code was still doing is left.
    with server() as process:
        until_ready(process)
        script("Deleting the old code, and handing over what #1 made", "clean.py", path("old game", "flatfile"), *online())


DO = {"import": bring_in, "accounts": accounts, "packages": packages, "data": data, "game": play, "clean": clean}


def do(step):
    done = record()
    if done.get(step) == "done":
        sys.exit(f"{step} is done already. To do it again: python3 move.py undo {step}")
    for before in ORDER[:ORDER.index(step)]:
        if done.get(before) != "done":
            sys.exit(f"Do this step first: python3 move.py {before}")
    if not (work("tool") / "ConvergenceMove.dll").exists():
        sys.exit("Do this first: python3 move.py ready")
    if step in ("packages", "game", "clean"):
        password()
    print(f"\n== {step} ==", flush=True)
    game.server = address() + "/api/"
    if done.get(step) == "started":
        undo(step)
    elif step != "import":
        copy_game(step)
    note(**{step: "started"})
    # The old game's texts, posts and tickets pass through this folder. It is deleted however the step ends.
    with tempfile.TemporaryDirectory(dir=path("move", "folder"), prefix="private-") as private:
        DO[step](pathlib.Path(private))
    note(**{step: "done"})
    print(f"\n{step} is done.")


def main(arguments):
    match arguments:
        case ["ready"]:
            ready()
        case ["status"]:
            for one in ORDER:
                print(f"{one:10}{record().get(one, 'not yet')}")
        case ["undo", step]:
            undo(step)
        case ["all"]:
            left = [step for step in ORDER if step != "clean" and record().get(step) != "done"]
            if {"packages", "game"} & set(left):
                password()
            for step in left:
                do(step)
            print(f"\nThe game is ready to try. It is in {work(GAME)}. README.md says how to put it on its server.")
        case [step] if step in ORDER:
            do(step)
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    os.umask(0o077)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("Stopped."))  # so that the server is stopped and the private files go
    main(sys.argv[1:])
