#!/usr/bin/env python3
"""Moves Convergence MUSH to SharpMUSH. README.md is the guide. Run it on the new server, as root.

    python3 move.py setup      prepare the server: Docker, SharpMUSH, the certificate and the settings
    python3 move.py rehearse   make the new game from the files in "old", and put it on the server to try
    python3 move.py open       opening day: the same with the last files, without the old code, under the real address
    python3 move.py check      try the website and telnet
    python3 move.py backups    turn on the nightly copy to a DigitalOcean Space
    python3 move.py update     put the newest SharpMUSH release on the server, once the game is there

    python3 move.py status     which steps are done
    python3 move.py undo STEP  put the game back as it was before STEP
    python3 move.py STEP       do one step

"rehearse" and "open" go through these steps, and go on where they stopped:

    import     read the old game's database, mail and settings into a new world
    accounts   accounts and scenes
    packages   the first setup and every package
    data       boards, tickets, and what the characters and rooms keep
    game       settings, themes, factions, channels, radio, the map and the room pictures
    clean      delete the old code (only "open" does this)

The script copies the game before every step. Each step compares its result with the old game and stops when something
differs. It prints counts, never names or texts.
"""
import bz2, configparser, contextlib, getpass, gzip, hashlib, json, lzma, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time, urllib.error, urllib.request

HOME = pathlib.Path(__file__).resolve().parent
STEPS = HOME / "steps"
ORDER = ["import", "accounts", "packages", "data", "game", "clean"]
ACCOUNTS = 105  # the parent of the old game's account objects
MASTER_ROOM = 30
sys.path.insert(0, str(STEPS))
import game, hosting  # noqa: E402


CONF = HOME / "move.conf"


def settings():
    kept = configparser.ConfigParser(interpolation=None)
    kept.read([HOME / "move.conf.example", CONF])
    return kept


conf = settings()


def path(key):
    return (HOME / os.path.expanduser(conf["move"][key].strip())).resolve()


# The old game's files. They may lie anywhere in the folder "old", packed or not.

OLD = {"flatfile": ("netrhost.db.flat", "the database"), "mail": ("RhostMUSH.dump.mail", "the mail"),
       "mail folders": ("RhostMUSH.dump.folder", "the mail folders"), "config": ("netrhost.conf", "the settings"),
       "scenes": ("*.sql", "the backup of the scene database")}
UNPACK = {".gz": gzip.open, ".bz2": bz2.open, ".xz": lzma.open}


def old(key):
    name, what = OLD[key]
    folder = path("old")
    for ending, opened in UNPACK.items():
        for packed in sorted(folder.rglob(name + ending)):
            whole = packed.with_suffix("")
            if whole.exists() and whole.stat().st_mtime >= packed.stat().st_mtime:
                continue
            print(f"Unpacking {packed.name}", flush=True)
            part = packed.with_suffix(".part")
            with opened(packed) as source, open(part, "wb") as target:
                shutil.copyfileobj(source, target)
            part.replace(whole)
    found = sorted(folder.rglob(name))
    if key == "config":
        whole = [one for one in found if all((one.parent / name).is_file() for name in ("codesuite.conf", "objects.conf"))]
        if found and not whole:
            sys.exit("Put codesuite.conf and objects.conf beside netrhost.conf. Without them the game gets the wrong Master Room.")
        found = whole
    if not found:
        sys.exit(f"{name} is not in {folder}: {what} of the old game.")
    if len(found) > 1:
        sys.exit(f"There is more than one {name}. Keep the one to use: " + ", ".join(str(one.relative_to(folder)) for one in found))
    return found[0]


def work(name):
    return path("folder") / name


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


def image():
    """The server's program: the same image that the game runs on."""
    return f"sharpmush/sharpmush-server:{hosting.read_env(deploy()).get('SHARPMUSH_IMAGE_TAG') or 'latest'}"


def deploy():
    return path("sharpmush") / "deploy"


SERVER, BROKER, NETWORK = "convergence-move-server", "convergence-move-nats", "convergence-move"


def remove_containers():
    """Also those of a run that was cut off."""
    if hosting.said("docker", "ps", "-q", "--filter", f"name={SERVER}"):
        subprocess.run(["docker", "stop", "-t", "120", SERVER], capture_output=True)
    subprocess.run(["docker", "rm", "-f", SERVER, BROKER], capture_output=True)
    subprocess.run(["docker", "network", "rm", NETWORK], capture_output=True)


@contextlib.contextmanager
def server(**settings):
    """Runs a server on the world while the block runs, apart from the one players use. Only this computer reaches it."""
    remove_containers()
    if answers("/health"):
        sys.exit(f"Another program answers at {address()}. Stop it, or set another \"port\" in move.conf.")
    settings = {"SHARPMUSH_LIGHTNING_PATH": work(WORLD), "Wiki__AssetRoot": work(GAME) / "wiki-assets", "NATS_URL": f"nats://{BROKER}:4222",
                "SHARPMUSH_MAP_PICTURES_PATH": work("map-pictures"), "ASPNETCORE_URLS": "http://+:8080", "SHARPMUSH_BACKUP_PACKAGE_KEEP": "0"} | settings
    hosting.said("docker", "network", "create", NETWORK)
    if hosting.said("docker", "run", "-d", "--name", BROKER, "--network", NETWORK, "nats:2.14-alpine", "-js") is None:
        sys.exit("The message broker did not start. Does Docker run?")
    command = ["docker", "run", "--name", SERVER, "--network", NETWORK, "-p", f"127.0.0.1:{conf['move']['port'].strip()}:8080",
               "-v", f"{path('folder')}:{path('folder')}", "-v", f"{path('old')}:{path('old')}:ro"]
    command += [part for name, value in settings.items() for part in ("-e", f"{name}={value}")]
    with open(work("server.log"), "a") as log:
        process = subprocess.Popen([*command, image()], stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    try:
        yield process
    finally:
        killed = False
        if process.poll() is None:
            subprocess.run(["docker", "stop", "-t", "120", SERVER], capture_output=True)
            process.wait(30)
            killed = process.returncode == 137
        remove_containers()
        if killed:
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
    # The tool runs among the server's own files, so that it has the server's version of everything.
    files = [part for name in ("ConvergenceMove.dll", "SharpMUSH.Plugins.Scene.Abstractions.dll") for part in ("-v", f"{work('tool') / name}:/app/{name}:ro")]
    call(what, "docker", "run", "--rm", "-v", f"{path('folder')}:{path('folder')}", *files, "--entrypoint", "dotnet", image(),
         "exec", "--runtimeconfig", "/app/SharpMUSH.Server.runtimeconfig.json", "/app/ConvergenceMove.dll", step, work(WORLD), *rest)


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
    """Looks for everything the move needs, and builds the tool that writes to the world."""
    if not (deploy() / ".env").exists():
        sys.exit("Do this first: python3 move.py setup")
    hosting.right_version(image())
    if not conf["move"]["account"].strip():
        sys.exit("Fill in \"account\" in move.conf: a name for the website account that will play #1.")
    for name in ("newcomer-rooms.txt", "room-pictures.zip"):
        if not (HOME / name).is_file():
            sys.exit(f"{name} is missing beside move.py. Get it from the repository again: git checkout {name}")
    for key in OLD:
        old(key)
    with open(old("flatfile"), "rb") as flat:
        if flat.read(1) != b"+":
            sys.exit("netrhost.db.flat is not a flatfile. The running database, netrhost.db, does not work here.")
    # A copy that was cut off, or that was taken while the old game was still writing it, lacks its end.
    for key, end in (("flatfile", b"***END OF DUMP***"), ("scenes", b"-- Dump completed")):
        with open(old(key), "rb") as file:
            file.seek(max(0, file.seek(0, os.SEEK_END) - 200))
            if end not in file.read():
                sys.exit(f"The end of {old(key).name} is missing. Make the file again and copy it once more.")
    path("folder").mkdir(parents=True, exist_ok=True)
    path("folder").chmod(0o700)
    free = shutil.disk_usage(path("folder")).free >> 30
    if free < 5 and record().get("import") != "done":
        sys.exit(f"The disk has {free} GB free. The copies of the game need 5.")
    build_tool()


def build_tool():
    built = hosting.said("docker", "image", "inspect", image(), "--format", "{{.Id}}")
    if not built:
        sys.exit("Docker does not run, or the server's image is not here. Do this first: python3 move.py setup")
    mark = work("tool") / "image"
    if mark.exists() and mark.read_text() == built:
        return
    shutil.rmtree(work("tool"), ignore_errors=True)
    app, scene = work("tool") / "app", work("tool") / "scene"
    app.mkdir(parents=True)
    scene.mkdir()
    # The scene plugin's source, as it was when the image was made.
    made_from = hosting.said("docker", "image", "inspect", image(), "--format", '{{index .Config.Labels "org.opencontainers.image.revision"}}')
    for file in json.loads(hosting.fetched(f"https://api.github.com/repos/SharpMUSH/SharpMUSH/contents/SharpMUSH.Plugins.Scene/Storage?ref={made_from}")):
        (scene / file["name"]).write_bytes(hosting.fetched(file["download_url"]))
    call("Building the tool that writes to the world", "docker", "run", "--rm", "-v", f"{app}:/to", "--entrypoint", "sh", image(),
         "-c", "cp *.dll plugins/scene/*.dll /to/")
    hosting.run("docker", "run", "--rm", "--network", "none", "-v", f"{HOME / 'world'}:/from:ro", "-v", f"{work('tool')}:/tool", "mcr.microsoft.com/dotnet/sdk:11.0",
                "sh", "-c", "mkdir /tmp/world && cp /from/*.cs /from/*.csproj /tmp/world/ && dotnet build /tmp/world -c Release -v quiet --nologo "
                "-clp:ErrorsOnly -nowarn:MSB3277 -p:App=/tool/app -p:Scene=/tool/scene -o /tool")
    shutil.copy(app / "SharpMUSH.Plugins.Scene.Abstractions.dll", work("tool"))
    shutil.rmtree(app)
    mark.write_text(built)


def bring_in(private):
    files = {"PENNMUSH_DATABASE_PATH": "flatfile", "PENNMUSH_MAIL_DATABASE_PATH": "mail", "PENNMUSH_MAIL_FOLDERS_PATH": "mail folders", "PENNMUSH_CONFIG_PATH": "config"}
    files = {name: str(old(key)) for name, key in files.items()}
    work("server.log").unlink(missing_ok=True)
    work(GAME).mkdir(exist_ok=True)
    print("Reading the old game")
    # The server reads and checks the old game, then stops by itself. The second start opens the world it made.
    with server(**files) as process:
        try:
            process.wait(900)
        except subprocess.TimeoutExpired:
            sys.exit(f"The import did not end. {work('server.log')} says how far it came.")
    if "is validated; a process restart is required" not in work("server.log").read_text(errors="replace"):
        sys.exit(f"The import failed. {work('server.log')} says why.")
    with server(**files) as process:
        until_ready(process)
        if not game.ask("GET", "setup/status")["needsSetup"]:
            sys.exit("Somebody has set up this game already.")
    for left in ("previous", "dataprotection-keys.previous", "imports", "backups"):  # the empty world the import replaced
        shutil.rmtree(work(f"{WORLD}.{left}"), ignore_errors=True)


def accounts(private):
    tool("Making the accounts", "accounts", ACCOUNTS)
    script("Reading the scenes", "scenes.py", old("scenes"), private / "scenes.jsonl.gz")
    tool("Putting in the scenes", "scenes", private / "scenes.jsonl.gz")
    tool("Reading them back", "check", private / "poses.txt")
    script("Comparing them with the backup", "check_scenes.py", old("scenes"), private / "poses.txt")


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
    flat = old("flatfile")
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
    # A rehearsal has its website at another address than the open game.
    domain = conf["move"]["domain"].strip()
    site = f"https://{domain if record().get('opening') else f'new.{domain}'}"
    for number, line in enumerate((HOME / file).read_text().replace("https://convergencemush.org", site).splitlines(), 1):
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
        play_on(old("flatfile"), online(), private / "groups.txt")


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
        script("Deleting the old code, and handing over what #1 made", "clean.py", old("flatfile"), *online())


DO = {"import": bring_in, "accounts": accounts, "packages": packages, "data": data, "game": play, "clean": clean}


def do(step):
    done = record()
    if done.get(step) == "done":
        sys.exit(f"{step} is done already. To do it again: python3 move.py undo {step}")
    for before in ORDER[:ORDER.index(step)]:
        if done.get(before) != "done":
            sys.exit(f"Do this step first: python3 move.py {before}")
    ready()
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
    with tempfile.TemporaryDirectory(dir=path("folder"), prefix="private-") as private:
        DO[step](pathlib.Path(private))
    note(**{step: "done"})
    print(f"\n{step} is done.")


# The whole way: setup, rehearsals and opening day.

def set_up_server():
    if os.geteuid():
        sys.exit("Run this as root.")
    version = hosting.release()
    domain = hosting.question("The game's domain", conf["move"]["domain"].strip())
    account = conf["move"]["account"].strip()
    while not (name := hosting.question("A name for the website account that will play #1", account)):
        pass
    text = (CONF if CONF.exists() else HOME / "move.conf.example").read_text()
    for key, value in (("domain", domain), ("account", name)):
        text = re.sub(rf"^{key} =.*$", lambda _: f"{key} = {value}", text, flags=re.M)
    CONF.write_text(text)
    path("old").mkdir(exist_ok=True)
    path("old").chmod(0o700)
    hosting.set_up(deploy(), version, domain, record().get("opening") is not None or is_open())
    for one in ("nats:2.14-alpine", "mcr.microsoft.com/dotnet/sdk:11.0"):
        hosting.run("docker", "pull", "--quiet", one)
    print(f"\nThe server is ready. Put the old game's files in {path('old')}, then type: python3 move.py rehearse")


def is_open():
    """Whether players use the game on the server. .env says so too, for when the folder "work" is gone."""
    under_way = record().get("opening") in ("started", "on the server")
    return not under_way and hosting.read_env(deploy()).get("SHARPMUSH_DOMAIN") == conf["move"]["domain"].strip()


def not_open():
    if is_open():
        sys.exit("The game is open. This would delete what people have done in it since.")


def fingerprint(*keys):
    whole = hashlib.sha256()
    for key in keys:
        with open(old(key), "rb") as file:
            while piece := file.read(1 << 20):
                whole.update(piece)
    return whole.hexdigest()


def same_files():
    """Begins again when the old game's files are not the ones that the finished steps used."""
    files = fingerprint(*OLD)
    if record().get("import") and record().get("files") not in (None, files):
        print("The files in the folder \"old\" have changed, so the move begins again.")
        begin_again()
    note(files=files)


def make(steps):
    left = [step for step in steps if record().get(step) != "done"]
    if {"packages", "game", "clean"} & set(left):
        password()
    for step in left:
        do(step)


def begin_again():
    if record().get("import"):
        undo("import")
    note(on_server=None)


def rehearse():
    not_open()
    if record().get("opening"):
        sys.exit("Opening day has begun. Go on with: python3 move.py open")
    ready()
    if record().get("on_server"):  # the last rehearsal got to its end, so this is a new one
        begin_again()
    same_files()
    note(rehearsed=fingerprint("flatfile"))
    make(ORDER[:-1])
    hosting.put(deploy(), work(GAME))
    note(on_server="yes")
    good = hosting.check(deploy(), conf["move"]["domain"].strip())
    print(f"\nThe game is on the server, at https://new.{conf['move']['domain'].strip()}." if good else
          "\nThe game is on the server, but not everything answers. Correct what is named above, then type: python3 move.py check")


def open_game():
    not_open()
    domain = conf["move"]["domain"].strip()
    if not record().get("opening"):
        ready()
        if fingerprint("flatfile") == record().get("rehearsed"):
            print("The database in the folder \"old\" is the one from the rehearsal. What players did since then is not in it.")
        if hosting.question("Is the old game stopped, and are its last files in the folder \"old\"? Type yes").lower() != "yes":
            sys.exit("Nothing was changed.")
        begin_again()
        note(opening="started")
    if record()["opening"] == "started":
        same_files()
        make(ORDER)
        hosting.write_env(deploy(), SHARPMUSH_DOMAIN=domain)
        hosting.put(deploy(), work(GAME))
        note(opening="on the server")
    print(f"\nNow change the DNS records of {domain} in Cloudflare, as the guide says.")
    input("Press Enter when that is done: ")
    if not hosting.check(deploy(), domain):
        sys.exit("\nCorrect what is named above, then type this again: python3 move.py open")
    note(opening="done")
    print(f"\nThe game is open, at https://{domain}.")


def main(arguments):
    step = arguments[-1] if arguments else ""
    if arguments == ["setup"]:
        set_up_server()
    elif arguments == ["rehearse"]:
        rehearse()
    elif arguments == ["open"]:
        open_game()
    elif arguments == ["check"]:
        sys.exit(0 if hosting.check(deploy(), conf["move"]["domain"].strip()) else 1)
    elif arguments == ["backups"]:
        hosting.backups(deploy())
    elif arguments == ["update"]:
        if not is_open() and not record().get("on_server"):
            sys.exit("There is no game on the server yet.")
        hosting.update(deploy())
    elif arguments == ["status"]:
        for one in ORDER:
            print(f"{one:10}{record().get(one, 'not yet')}")
        print(f"{'opening':10}{record().get('opening', 'not yet')}")
    elif arguments == ["undo", step]:
        not_open()
        undo(step)
    elif arguments == [step] and step in ORDER:
        not_open()
        do(step)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    os.umask(0o077)
    for end in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):  # so that the server is stopped and the private files go
        signal.signal(end, lambda *_: sys.exit("\nStopped. Type the same command again to go on."))
    main(sys.argv[1:])
