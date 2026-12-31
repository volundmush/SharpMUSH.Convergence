"""Talks to the running game as the character #1. themes.py, factions.py, channels.py and move.py share this."""
import json, os, re, sys, time, urllib.error, urllib.request
from flatfile import person

token, server, here = None, "", {}


def ask(method, path, body=None, may_fail=False):
    """One request to the portal. With may_fail, a refusal comes back as (status, text) instead of ending the step."""
    head = {"content-type": "application/json"} | ({"authorization": "Bearer " + token} if token else {})
    request = urllib.request.Request(server + path, None if body is None else json.dumps(body).encode(), head, method=method)
    try:
        with urllib.request.urlopen(request, timeout=900) as answer:
            said = answer.read()
            return json.loads(said) if said else None
    except urllib.error.HTTPError as error:
        said = error.read().decode("utf-8", "replace")
        if may_fail:
            return error.code, said
        sys.exit(f"{method} {path.split('?')[0]} answered {error.code}. {said[:300] if error.code in (401, 403, 409, 503) else ''}")
    except urllib.error.URLError:
        sys.exit(f"Nothing answers at {server}. The server has stopped. work/server.log says why.")


def token_of(answer):
    return next(value for key, value in answer.items() if key.lower().endswith("token") and value)


def connect(address, account):
    """Signs in with the password in MOVE_PASSWORD and plays the character #1."""
    global token, server
    server = address.rstrip("/") + "/api/"
    answer = ask("POST", "auth/account-login", {"usernameOrEmail": account, "password": os.environ["MOVE_PASSWORD"]}, may_fail=True)
    if isinstance(answer, tuple):
        sys.exit(f"The game did not accept the account {account} and its password (answer {answer[0]}).")
    token = token_of(answer)
    one = next((c for c in ask("GET", "account/characters") if c.get("dbrefNumber", c.get("key")) == 1), None)
    if not one:
        sys.exit(f"The account {account} does not play #1.")
    made = next(value for key, value in one.items() if "creat" in key.lower())
    token = ask("POST", "auth/switch-character", {"characterKey": 1, "characterCreationTime": made}).get("accountSessionToken") or token
    # Right after a start the server is slow, and refuses what takes it more than two seconds. Try something harmless first.
    for _ in range(20):
        warm = {"expression": "words(iter(lsearch(all,type,room),name(%i0)[zone(%i0)],,|),|)"}
        if not isinstance(ask("POST", "commands/eval", warm, may_fail=True), tuple):
            return
        time.sleep(1)
    sys.exit("The server refuses every request. work/server.log says why.")


def evaluate(expression):
    return ask("POST", "commands/eval", {"expression": expression})["result"]


def lines(expression):
    return [line for line in evaluate(expression).split("\n") if line]


def say(command):
    """Runs a command as #1 and gives back what the game answered."""
    return "\n".join(map(str, ask("POST", "commands", {"command": command, "result": None})["output"]))


def run(command, done=None):
    """Runs a command as #1. With done, the answer has to hold it."""
    said = say(command)
    if done and done not in said:
        if os.environ.get("MOVE_SHOW"):
            print(command, "\n", said)
        sys.exit(f"The game refused a {command.split(' ')[0]} command. To see the command and the answer, which can hold names, "
                 "run the step again with MOVE_SHOW=1 in front.")


def typed(text):
    """The text as somebody would type it so that the game reads every character as itself."""
    return re.sub(r"  +", lambda run: "%b" * len(run[0]), re.sub(r"[\\%\[\](){},;^#$*]", r"\\\g<0>", text)).replace("\n", "%r").replace("\t", "%t")


def meet_everybody():
    """Fills here: every character's objid, by number and second made and by name and second made."""
    everyone = evaluate("lsearch(all,type,player)").split()
    for at in range(0, len(everyone), 40):
        for line in lines("iter(" + " ".join(everyone[at:at + 40]) + ",objid(%i0) [name(%i0)],,%r)"):
            objid, _, name = line.partition(" ")
            number, _, born = objid.lstrip("#").partition(":")
            here[int(number), born[:-3]] = here[name.upper(), born[:-3]] = objid


def character(ref):
    """The objid a person of the old game has here: by number and second made, else by name and second made."""
    who = person(ref)
    number, _, made = who["ref"].lstrip("#").partition(":")
    if number.isdigit() and (int(number), made) in here:
        return here[int(number), made]
    return here.get((who["name"].upper(), made))
