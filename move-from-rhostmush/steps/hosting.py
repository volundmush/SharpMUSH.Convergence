"""The parts of move.py that look after the server: its setup, putting the game in place, the checks and the backups."""
import json, pathlib, re, secrets, shutil, socket, subprocess, sys, time, urllib.request

SOURCE = "https://github.com/SharpMUSH/SharpMUSH.git"
OLDEST = "1.4.2"  # the first release that the move works with
CERTIFICATES = pathlib.Path("/etc/sharpmush/web-tls")


def run(*command, cwd=None):
    if subprocess.run([str(part) for part in command], cwd=cwd).returncode:
        sys.exit(f"This command failed: {' '.join(str(part) for part in command)}")


def said(*command, cwd=None):
    """What a command prints, or None when it fails."""
    result = subprocess.run([str(part) for part in command], cwd=cwd, capture_output=True, text=True)
    return None if result.returncode else result.stdout.strip()


def fetched(url):
    for wait in (2, 10, 0):
        try:
            with urllib.request.urlopen(url, timeout=60) as answer:
                return answer.read()
        except OSError as fault:
            if not wait:
                sys.exit(f"{url} cannot be downloaded: {fault}. Type the same command again in a while.")
            time.sleep(wait)


def question(text, usual=""):
    return input(f"{text}{f' [{usual}]' if usual else ''}: ").strip() or usual


# The settings of the server, deploy/.env.

def read_env(deploy):
    file = deploy / ".env"
    lines = file.read_text().splitlines() if file.exists() else []
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


def write_env(deploy, **values):
    """Sets lines in deploy/.env. A line that is there, also with a # in front, is replaced where it stands."""
    file = deploy / ".env"
    text = file.read_text()
    for key, value in values.items():
        line = f"{key}={value}"
        for pattern in (rf"^{key}=.*$", rf"^# ?{key}=.*$"):
            if re.search(pattern, text, re.M):
                text = re.sub(pattern, lambda _: line, text, count=1, flags=re.M)
                break
        else:
            text = text.rstrip("\n") + f"\n{line}\n"
    file.write_text(text)
    file.chmod(0o600)


# Setup.

def install_tools():
    """What the move uses and a new server can lack."""
    lost = [name for name in ("git", "curl", "openssl") if not shutil.which(name)]
    if not lost:
        return
    print("\nInstalling", *lost, flush=True)
    if shutil.which("dnf"):
        run("dnf", "install", "-y", "-q", *lost)
    else:
        run("apt-get", "update", "-q")
        run("apt-get", "install", "-y", "-q", *lost)


def install_docker():
    if said("docker", "compose", "version"):
        return
    print("\nInstalling Docker", flush=True)
    if subprocess.run(["sh"], input=fetched("https://get.docker.com")).returncode:
        sys.exit("Docker could not be installed. The lines above say why.")
    if not said("docker", "compose", "version"):
        sys.exit("Docker was installed, but \"docker compose version\" does not work.")


def numbers(version):
    return tuple(map(int, version.split(".")))


def release():
    """The newest release of SharpMUSH that can be downloaded in full. It has to be new enough for the move."""
    # The socket server's image is the last one that a release makes.
    url = "https://hub.docker.com/v2/repositories/sharpmush/sharpmush-socketserver/tags?page_size=50"
    names = [one["name"] for one in json.loads(fetched(url))["results"]]
    newest = max((name for name in names if re.fullmatch(r"\d+\.\d+\.\d+", name)), key=numbers, default="0.0.0")
    if numbers(newest) < numbers(OLDEST):
        sys.exit(f"SharpMUSH {OLDEST} is not out yet, and the move needs it. Type the same command again when it is.")
    return newest


def get_sharpmush(deploy, version):
    """The files of this release, in /opt/SharpMUSH, and the setting that makes the server run releases."""
    print(f"\nGetting SharpMUSH {version}", flush=True)
    quiet = ("git", "-c", "advice.detachedHead=false")
    if (deploy / "docker-compose.prod.yml").exists():
        run(*quiet, "fetch", "--quiet", "--depth", "1", "origin", "tag", f"v{version}", "--no-tags", cwd=deploy)
        if copy := own_watchtower(deploy):  # it would stop git when this release brings the file
            copy.unlink(missing_ok=True)
        run(*quiet, "checkout", "--quiet", f"v{version}", cwd=deploy)
    else:
        run(*quiet, "clone", "--quiet", "--depth", "1", "--branch", f"v{version}", SOURCE, deploy.parent)
    if not (deploy / ".env").exists():
        shutil.copy(deploy / ".env.example", deploy / ".env")
    write_env(deploy, SHARPMUSH_IMAGE_TAG="latest")


AGENT = "docker-compose.update-agent.yml"
WATCHTOWER = "docker-compose.watchtower.yml"


def own_watchtower(deploy):
    """The path of deploy/docker-compose.watchtower.yml while it is our copy, and not a file of the release."""
    return None if said("git", "ls-files", "--error-unmatch", WATCHTOWER, cwd=deploy) else deploy / WATCHTOWER


def turn_on_updates(deploy, by_itself):
    """Lets staff install a new release on the website, at Admin > Server > Updates. With by_itself, Watchtower does it too."""
    env = read_env(deploy)
    files = [file for file in env["COMPOSE_FILE"].split(":") if file not in (AGENT, WATCHTOWER)]
    if (deploy / AGENT).exists():
        files.append(AGENT)
    if by_itself:
        files.append(WATCHTOWER)
        if copy := own_watchtower(deploy):
            shutil.copy(pathlib.Path(__file__).with_name("watchtower.yml"), copy)
    else:
        said("docker", "rm", "-f", "sharpmush-watchtower")
    write_env(deploy, COMPOSE_FILE=":".join(files), SHARPMUSH_DEPLOY_DIR=deploy.resolve(),
              SHARPMUSH_UPDATE_AGENT_TOKEN=env.get("SHARPMUSH_UPDATE_AGENT_TOKEN") or secrets.token_hex(32))
    if by_itself or "SHARPMUSH_WATCHTOWER" in env:  # releases after 1.4.2 have Watchtower themselves, and read this
        write_env(deploy, SHARPMUSH_WATCHTOWER=int(by_itself))


def has_watchtower(deploy):
    return WATCHTOWER in read_env(deploy).get("COMPOSE_FILE", "").split(":")


def right_version(image):
    """Stops when the server's program is not a release that is new enough."""
    version = said("docker", "image", "inspect", image, "--format", '{{index .Config.Labels "org.opencontainers.image.version"}}') or ""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or numbers(version) < numbers(OLDEST):
        sys.exit(f"This server does not have SharpMUSH {OLDEST} or a later release yet. Type this first: python3 move.py setup")


def update(deploy):
    get_sharpmush(deploy, release())
    turn_on_updates(deploy, has_watchtower(deploy))
    run("docker", "compose", "pull", "--quiet", cwd=deploy)
    run("docker", "compose", "up", "-d", cwd=deploy)


def pasted(what, ending):
    print(f"\nPaste the {what} here, all of it, and press Enter:")
    lines = []
    for line in sys.stdin:
        if line.strip():
            lines.append(line.strip())
        if re.fullmatch(ending, line.strip()):
            return "\n".join(lines) + "\n"
    sys.exit(f"The {what} was not complete.")


def certificate_fault(domain):
    """What is wrong with the two files, or None."""
    pem, key = CERTIFICATES / "origin.pem", CERTIFICATES / "origin.key"
    if not pem.exists() or not key.exists():
        return "There is no certificate yet."
    public = said("openssl", "x509", "-in", pem, "-noout", "-pubkey")
    if not public:
        return "The certificate cannot be read."
    if public != said("openssl", "pkey", "-in", key, "-pubout"):
        return "The private key does not belong to the certificate."
    for name in (domain, f"new.{domain}"):
        if "does match" not in (said("openssl", "x509", "-in", pem, "-noout", "-checkhost", name) or ""):
            return f"The certificate is not for {name}."


def certificate(domain):
    if not certificate_fault(domain):
        return
    print("\nThe certificate from Cloudflare (SSL/TLS > Origin Server > Create Certificate):")
    while True:
        pem = pasted("origin certificate", "-----END CERTIFICATE-----")
        key = pasted("private key", "-----END (RSA |EC )?PRIVATE KEY-----")
        CERTIFICATES.mkdir(parents=True, exist_ok=True)
        CERTIFICATES.chmod(0o700)
        for name, text in (("origin.pem", pem), ("origin.key", key)):
            (CERTIFICATES / name).write_text(text)
            (CERTIFICATES / name).chmod(0o600)
        fault = certificate_fault(domain)
        if not fault:
            print("The certificate and its key fit.")
            return
        print(f"{fault} Try again.")


def set_up(deploy, version, domain, opened):
    """Installs Docker and this release of SharpMUSH, and writes deploy/.env. Asks which web server to use."""
    install_tools()
    install_docker()
    get_sharpmush(deploy, version)
    had = "traefik" if "traefik" in read_env(deploy).get("COMPOSE_FILE", "") else "caddy"
    while (web := question("\nWhat serves the website, caddy or traefik?", had).lower()) not in ("caddy", "traefik"):
        print("Type caddy or traefik.")
    had_watchtower = "yes" if has_watchtower(deploy) else "no"
    while (by_itself := question("Install new SharpMUSH releases without asking, with Watchtower? yes or no", had_watchtower).lower()) not in ("yes", "no"):
        print("Type yes or no.")
    files = "docker-compose.prod.yml" + (":docker-compose.traefik.yml" if web == "traefik" else "")
    certificate(domain)
    # Half of the memory, as .env.example advises.
    half = int(re.search(r"MemTotal:\s+(\d+)", pathlib.Path("/proc/meminfo").read_text())[1]) // 2048
    write_env(deploy, COMPOSE_FILE=files, SHARPMUSH_DOMAIN=domain if opened else f"new.{domain}", SHARPMUSH_WEB_EDGE="cloudflare",
              SHARPMUSH_WEB_CERT_DIR=CERTIFICATES, SHARPMUSH_SERVER_MEMORY=f"{half}m")
    turn_on_updates(deploy, by_itself == "yes")
    if web != had:  # both use the same address, so the other one has to go first
        subprocess.run(["docker", "rm", "-f", f"sharpmush-{had}"], capture_output=True)
    print("\nDownloading the parts of the game", flush=True)
    run("docker", "compose", "pull", "--quiet", cwd=deploy)


# Putting the game in place.

def put(deploy, game):
    """Deletes the game the server has, and puts this one in its place."""
    print("\nPutting the game on the server", flush=True)
    run("docker", "compose", "stop", "sharpmush-server", "socketserver", cwd=deploy)
    run("docker", "compose", "run", "--rm", "--no-deps", "-v", f"{game}:/new:ro", "--entrypoint", "sh", "sharpmush-server", "-c",
        "rm -rf data/lightning data/lightning.* data/wiki-assets && cp -r /new/. data/", cwd=deploy)
    run("docker", "compose", "up", "-d", cwd=deploy)


CLOUDFLARE = {
    "404": "Another website answers, or SHARPMUSH_DOMAIN in .env is not this name.",
    "521": "Cloudflare cannot reach the server. Let ports 80 and 443 through its firewall, and check the address in the DNS record.",
    "522": "Cloudflare cannot reach the server. Let ports 80 and 443 through its firewall, and check the address in the DNS record.",
    "525": "Cloudflare does not accept the certificate. Make a new one, delete /etc/sharpmush/web-tls, and run setup again.",
    "526": "Cloudflare does not accept the certificate. Make a new one, delete /etc/sharpmush/web-tls, and run setup again.",
    "301": "Cloudflare sends the visitor in circles. Set the encryption mode for this name to Full (strict).",
    "308": "Cloudflare sends the visitor in circles. Set the encryption mode for this name to Full (strict).",
    "000": "The name does not lead anywhere yet. Check the DNS record. A new one can take some minutes.",
}


def inside():
    """Whether the game itself answers, asked past the web server."""
    address = said("docker", "inspect", "sharpmush-server", "--format", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}")
    try:
        with urllib.request.urlopen(f"http://{address}:8080/api/health", timeout=5) as answer:
            return answer.status == 200
    except OSError:
        return False


def telnet(host):
    try:
        with socket.create_connection((host, 4201), 10) as line:
            return bool(line.recv(1))
    except OSError:
        return False


def check(deploy, domain):
    """Tries the game the way players reach it. Gives back whether everything answered."""
    print("\nChecking the game. This can take a few minutes.", flush=True)
    for _ in range(60):
        if inside():
            break
        time.sleep(3)
    else:
        print(f"The game does not start. In {deploy}, type: docker compose logs --tail 50 sharpmush-server")
        return False
    print("The game has started.")
    web = read_env(deploy)["SHARPMUSH_DOMAIN"]
    for _ in range(12):
        answer = said("curl", "-s", "-m", "10", "-w", "\n%{http_code}", f"https://{web}/api/health") or "000"
        body, _, status = answer.rpartition("\n")
        good = status == "200" and '"ready"' in body
        if good:
            break
        time.sleep(5)
    print(f"https://{web} works." if good else f"https://{web} does not work (answer {status}). {CLOUDFLARE.get(status, '')}")
    host = f"telnet.{domain}"
    line = telnet(host)
    print(f"{host}, port 4201, works." if line else f"{host}, port 4201, does not answer. Check its DNS record (grey cloud) and the firewall.")
    return good and line


# Backups.

def backups(deploy):
    """Turns on the nightly encrypted copy to a DigitalOcean Space, and makes the first one."""
    print("The nightly copy goes to a DigitalOcean Space. You need the Space and an access key for it.")
    region, space = question("Region of the Space, such as nyc3"), question("Name of the Space")
    key, secret = question("Access key"), question("Secret key")
    if not all((region, space, key, secret)):
        sys.exit("All four are needed. Nothing was changed.")
    had = read_env(deploy).get("RESTIC_PASSWORD")
    password = had or said("openssl", "rand", "-base64", "32")
    write_env(deploy, COMPOSE_PROFILES="backup", RESTIC_REPOSITORY=f"s3:https://{region}.digitaloceanspaces.com/{space}/sharpmush",
              RESTIC_PASSWORD=password, AWS_ACCESS_KEY_ID=key, AWS_SECRET_ACCESS_KEY=secret)
    run("docker", "compose", "up", "-d", cwd=deploy)
    first_copy(deploy)
    print(f"\nThe nightly copy is on. Keep this password in a password manager. Nobody can read the copies without it:\n\n    {password}\n")


def first_copy(deploy):
    # The Space gets the copies that the game makes of itself. Until its first one, there is no game to send.
    while said("docker", "compose", "exec", "-T", "backup", "ls", "/data/backup/latest/", cwd=deploy) is None:
        input("In the game, as #1 or a staff wizard, type @backup. Press Enter here when it says that the backup is done: ")
    print("Making the first copy", flush=True)
    end = time.time() + 120
    # The container prepares the Space by itself when it starts.
    while said("docker", "compose", "exec", "-T", "backup", "timeout", "30", "restic", "cat", "config", cwd=deploy) is None:
        if time.time() > end:
            sys.exit("The Space does not answer, or refuses the key. Check the four answers and run this again.")
        time.sleep(5)
    if said("docker", "compose", "exec", "-T", "backup", "backup", cwd=deploy) is None:
        sys.exit(f"The copy failed. In {deploy}, this says why: docker compose logs backup")
    if not json.loads(said("docker", "compose", "exec", "-T", "backup", "restic", "snapshots", "--json", cwd=deploy) or "[]"):
        sys.exit("The copy is not in the Space.")
