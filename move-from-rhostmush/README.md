# Moving Convergence MUSH to SharpMUSH

One script, `move.py`, prepares the new server, turns the old game's files into a finished SharpMUSH game and puts it on the server. It compares every part with the old game and stops when something differs. [what-moves.md](what-moves.md) says what each part of the old game becomes and what is left behind.

The script changes nothing in the old game's files. You can rehearse the whole move as often as you like while the old game stays open.

## Before you start

You need:

- The new server, with AlmaLinux 9 or 10, Ubuntu or Debian, 4 GB of memory and 20 GB of free disk. AlmaLinux 8 has a Python that is too old for the script. Type all the commands there, as `root`.
- The domain at Cloudflare, with these DNS records and an origin certificate (**SSL/TLS > Origin Server > Create Certificate**):

| Type | Name | Content | Proxy status |
|---|---|---|---|
| A | `new` | The server's IPv4 address | Proxied (orange cloud) |
| A | `telnet` | The server's IPv4 address | DNS only (grey cloud) |

- The old game's files. [Step 2](#2-put-in-the-old-games-files) lists them. Everything else is in this repository.

## 1. Prepare the server

```
dnf install -y git python3
git clone https://github.com/volundmush/SharpMUSH.Convergence.git /opt/convergence
cd /opt/convergence/move-from-rhostmush
python3 move.py setup
```

On Ubuntu or Debian the first line is `apt-get install -y git python3`.

It asks for the domain, a name for the website account that will play #1, Caddy or Traefik, whether Watchtower installs new releases by itself, and the certificate. Then it installs Docker if that is missing, gets the newest SharpMUSH release into `/opt/SharpMUSH`, writes its settings and downloads the game's parts. You can run it again to change an answer.

The move needs SharpMUSH 1.4.2 or later. Until that is out, `setup` says so and stops.

## 2. Put in the old game's files

Put these seven files in `/opt/convergence/move-from-rhostmush/old` on the new server. `setup` makes that folder. For a rehearsal, any recent copy will do.

| File | What it is | Where it is on the old server |
|---|---|---|
| `netrhost.db.flat` | The database | `data` in the game's folder, after `@dump/flat` in the game |
| `RhostMUSH.dump.mail` | The mail | `data` in the game's folder, after `wmail/unload` in the game |
| `RhostMUSH.dump.folder` | The mail folders | The same |
| `netrhost.conf` | The settings | The game's folder |
| `codesuite.conf` | More settings | The game's folder |
| `objects.conf` | More settings | The game's folder |
| `scenes.sql` | The scene database | Make it with `mysqldump -u <user> -p <database> > scenes.sql`. `rhost_mysql.conf` in the game's folder names both: `mysql_user` and `mysql_base` |

The game's folder is the one with `netrhost.conf` in it. The backup of the scene database may have any name that ends in `.sql`. The files may be packed (`.gz`, `.bz2` or `.xz`) and may lie in folders of their own in `old`, but `codesuite.conf` and `objects.conf` have to be beside `netrhost.conf`.

They hold password hashes and private texts, so keep them out of repositories and shared folders.

## 3. Rehearse

In `/opt/convergence/move-from-rhostmush`:

```
python3 move.py rehearse
```

It asks you to choose the password for the account of #1. Then it makes the game, puts it on the server and tries the website and telnet. This takes about ten minutes. These are the steps:

| Step | What it does |
|---|---|
| `import` | Reads the old database, mail and settings into a new game |
| `accounts` | Makes the players' accounts, and puts in the scenes and poses |
| `packages` | Does the first setup and installs the packages in `packages.txt` |
| `data` | Puts in boards, tickets, and what the characters and rooms keep: info files, saved descriptions, finger fields, alts and more |
| `game` | Types the commands in `settings.txt` and `newcomer-rooms.txt` as #1, makes the themes, groups, channels and radio, places the rooms on the map, and gives 65 of them a picture |

After each part it prints what it compared. `different {}` means that nothing differs.

The `accounts` step may name accounts that it had to rename. Write those down, because their players need to know the new name.

## 4. Let the staff try it

The game is at `https://new.` and your domain. Everything people change there is lost at the next rehearsal and on opening day.

Try at least these, as a player and as staff:

- Make a new account and character in a telnet client. It starts in the Welcome Room. Read `rules`, type `I Agree`, and look at `+ready` in Character Creation.
- Sign in with an old account and its old password, and play one of its characters.
- `look`, `+finger`, `+where`, `+who`, `+port`, `+map`
- `+bb`, `+request`, `+scenes`, and an old scene on the website
- `+info`, `+abi`, `+desc`, `+theme`, `+group`, `+channel`, `+radio`, `+help`

To change what the move does, change `settings.txt` or `packages.txt` and rehearse again.

## 5. Open the game

Make the files of step 2 a last time, then stop the old game for good. Put the files in `old` in place of the earlier ones, under the same names. Then type:

```
python3 move.py open
```

It makes the game once more from these files and deletes the old code: 1,215 objects in the rehearsals. Rooms, exits, characters and regions stay. It also gives everything that #1 made during the move to the package manager character, so that nothing depends on #1. Then it puts the game on the server under the real domain, and waits while you point the domain's DNS record at the server.

Once the game is open, the script refuses every command that would replace it.

## 6. After the game opens

- As a staff member who has the `immortal` role, not as #1, type `+config travel/sweep=yes`. It turns on the idle sweep, and the job that does it belongs to whoever types this.
- Tell the player of each renamed account the new name.
- Tell everybody what is different for them. [what-moves.md](what-moves.md) lists it.
- `python3 move.py backups` turns on a nightly encrypted copy to a DigitalOcean Space.
- The website shows new SharpMUSH releases at **Admin > Server > Updates**, and a wizard can install them there. `setup` turns this on.
- With Watchtower, the game server and the renderer get a new release by themselves, within five minutes. Players stay connected. The connection server keeps its old version until a wizard updates it on that page, because that disconnects everybody. The page warns the players first.
- `python3 move.py update` installs the newest release on the server, without a warning to the players. It also gets the newest settings files, so use it when a release's notes ask for a change to the server.
- Keep the files from step 2 for as long as somebody may ask for something from the old game. Delete the folder `work`: it holds private texts.

## When something goes wrong

The script says which part stopped and why. Correct the cause and type the same command again. It goes on with the step that stopped, from the copy it made before that step.

| Command | What it does |
|---|---|
| `python3 move.py check` | Tries the website and telnet, and says what to correct |
| `python3 move.py status` | Shows which steps are done |
| `python3 move.py undo data` | Puts the game back as it was before `data`, or before any other step you name. The steps from there on have to be done again |
| `python3 move.py game` | Does one step |
| `MOVE_SHOW=1 python3 move.py game` | Also shows each command and the game's answer. These can hold names and private texts |

What the server itself says during a step is in `work/server.log`. The other settings of the script are in `move.conf`.

## Known problems

- The server log can say "Execution budget exhausted (PID 1)" once at a start: with 727 tickets, the first check for overdue jobs can take too long on a server that has just started. The next check comes five minutes later, so nothing is lost.

## What is in this folder

| File | What it is |
|---|---|
| `move.py` | The script |
| `move.conf.example` | The settings. `setup` makes `move.conf` from it |
| `packages.txt` | The packages the game gets |
| `settings.txt` | The commands that fit the packages to the old game, and stop the old code |
| `room-pictures.zip` | The pictures for the rooms. Keep it packed |
| `newcomer-rooms.txt` | The texts of the Welcome Room and Character Creation, with the commands as they are now |
| `steps` | The parts of the script, one for each kind of data |
| `world` | The tool that writes to the game's database while the server is stopped |
| `what-moves.md` | What becomes what |
