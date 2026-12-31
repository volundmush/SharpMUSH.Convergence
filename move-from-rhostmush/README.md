# Moving Convergence MUSH to SharpMUSH

One script, `move.py`, turns the old game's files into a finished SharpMUSH game. It compares every part with the old game and stops when something differs. This page has the steps. [what-moves.md](what-moves.md) says what each part of the old game becomes and what is left behind.

The script changes nothing in the old game's files, and works in a folder of its own on your computer. You can run the whole move as often as you like before the real one. It takes about ten minutes.

## Before you start

You need:

- Linux with Python 3, git and Docker. Docker has to be running.
- The .NET SDK that `global.json` in SharpMUSH's source names (11.0.100).
- SharpMUSH's source, newer than version 1.4.0: the next release, or the main branch until it is out. The game's server must run the same version.
- 10 GB of free disk.
- `room-pictures.zip` and `newcomer-rooms.txt`, beside `move.py`. They come with the archive `move-tools.tar.gz` and are not in the public repository: the pictures are 35 MB, and the texts are the game's own.

## 1. Collect the old game's files

All the commands below are typed in the folder this page is in.

Take these from the old game after it has stopped for good. For a rehearsal, any recent copy will do.

- The database, as a flatfile (`netrhost.db.flat`).
- The mail, which is two files (`RhostMUSH.dump.mail` and `RhostMUSH.dump.folder`).
- `netrhost.conf`, `codesuite.conf` and `objects.conf`, all in one folder.
- The backup of the scene database (an `.sql` file).

Unpack any that are compressed. They hold password hashes and private texts, so keep them out of repositories and shared folders.

## 2. Fill in move.conf

```
cp move.conf.example move.conf
```

Open `move.conf` in an editor. Set the paths to the files above and to SharpMUSH's source, and choose a name for the portal account that will play #1. Each setting has a remark that explains it.

## 3. Check and build

```
python3 move.py ready
```

This looks for everything the move needs and says what is missing. Then it builds SharpMUSH and the tool that writes to the game's database. It ends with "Ready."

## 4. Make the game

```
python3 move.py all
```

It asks you to choose the password for the account of #1. Then it does these five steps, and starts and stops the server itself:

| Step | What it does | Time |
|---|---|---|
| `import` | Reads the old database, mail and settings into a new game | 30 seconds |
| `accounts` | Makes the players' accounts, and puts in the scenes and poses | 40 seconds |
| `packages` | Does the first setup and installs the packages in `packages.txt` | 1 minute |
| `data` | Puts in boards, tickets, and what the characters and rooms keep: info files, saved descriptions, finger fields, alts and more | 20 seconds |
| `game` | Types the commands in `settings.txt` and `newcomer-rooms.txt` as #1, makes the themes, groups, channels and radio, places the rooms on the map, and gives 65 of them a picture | 3 to 4 minutes |

After each part it prints what it compared. `different {}` means that nothing differs. It ends with "The game is ready to try."

The `accounts` step may name accounts that it had to rename. Write those down, because their players need to know the new name.

If it stops, see "When something goes wrong" below.

## 5. Put the game on its server

The finished game is the folder `work/game`. Copy that folder to the server, next to SharpMUSH's Compose file. With `docker-compose.prod.yml`, type this there:

```
docker compose -f docker-compose.prod.yml stop sharpmush-server socketserver
docker compose -f docker-compose.prod.yml run --rm --no-deps -v ./game:/new:ro --entrypoint sh sharpmush-server -c 'rm -rf data/lightning data/lightning.* data/wiki-assets && cp -r /new/. data/'
docker compose -f docker-compose.prod.yml start socketserver sharpmush-server
```

The second command deletes the game that server has now, and puts the new one in its place.

## 6. Let the staff try it

The old code is still in the game at this point. It no longer answers, so it can be compared with the new.

Try at least these, as a player and as staff:

- Make a new account and character in a telnet client. It starts in the Welcome Room. Read `rules`, type `I Agree`, and look at `+ready` in Character Creation.
- Sign in with an old account and its old password, and play one of its characters.
- `look`, `+finger`, `+where`, `+who`, `+port`, `+map`
- `+bb`, `+request`, `+scenes`, and an old scene on the website
- `+info`, `+abi`, `+desc`, `+theme`, `+group`, `+channel`, `+radio`, `+help`

What people change on the server while they try is lost in step 7.

## 7. Delete the old code

Do this when the staff are content:

```
python3 move.py clean
```

It deletes 1,215 objects: the old systems, their library, and their stores of accounts, tickets, boards, factions, channels, frequencies and themes. Rooms, exits, characters and regions stay. It also gives everything that #1 made during the move to the package manager character, so that nothing depends on #1. This takes about a minute.

Then put the game on its server again, as in step 5. Now it can open.

## 8. After the game opens

- As a staff wizard, not as #1, type `+config travel/sweep=yes`. It turns on the idle sweep, and the job that does it belongs to whoever types this.
- Tell the player of each renamed account the new name.
- Tell everybody what is different for them. [what-moves.md](what-moves.md) lists it.
- Keep the files from step 1 for as long as somebody may ask for something from the old game.
- Delete the folder `work` on your computer. It holds private texts.

## When something goes wrong

The script says which part stopped and why. Correct the cause and type `python3 move.py all` again. It goes on with the step that stopped, from the copy it made before that step.

| Command | What it does |
|---|---|
| `python3 move.py status` | Shows which steps are done |
| `python3 move.py undo data` | Puts the game back as it was before `data`, or before any other step you name. The steps from there on have to be done again |
| `python3 move.py game` | Does one step |
| `MOVE_SHOW=1 python3 move.py game` | Also shows each command and the game's answer. These can hold names and private texts |

What the server itself says is in `work/server.log`. To begin again with newer files from the old game, type `python3 move.py undo import`, then `python3 move.py all`.

To leave out a package or add one, change `packages.txt` before step 4. To change a setting, change `settings.txt`.

## Known problems

- The server log can say "Execution budget exhausted (PID 1)" once at a start: with 727 tickets, the first check for overdue jobs can take too long on a server that has just started. The next check comes five minutes later, so nothing is lost.

## What is in this folder

| File | What it is |
|---|---|
| `move.py` | The script |
| `move.conf.example` | The settings to fill in |
| `packages.txt` | The packages the game gets |
| `settings.txt` | The commands that fit the packages to the old game, and stop the old code |
| `room-pictures.zip` | The pictures for the rooms. Keep it packed. Only in the archive |
| `newcomer-rooms.txt` | The texts of the Welcome Room and Character Creation, with the commands as they are now. Only in the archive |
| `steps` | The parts of the script, one for each kind of data |
| `world` | The tool that writes to the game's database while the server is stopped |
| `what-moves.md` | What becomes what |
