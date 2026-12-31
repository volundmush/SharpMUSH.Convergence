# What moves, and what becomes of it

The amounts are from the trial on 2026-12-29. A later copy of the old game gives slightly other numbers.

## Accounts

Each of the old game's account objects becomes a portal account with the same name, password and characters. The old password hashes are deleted from the game.

- 155 accounts, with 431 of the 434 characters. Three characters belonged to no account.
- 16 accounts have no character. They are kept.
- One account has another name now, because its own is reserved. The `accounts` step says which.

A player who forgot the password asks staff, who set a new one in the portal under Admin, Accounts.

## Scenes

Scenes keep their numbers, dates, casts and deleted poses. There are 1,525, with 235,586 poses. Poses keep their colours. Titles, pitches and outcomes are plain text, so the colour codes in 280 pitches are dropped.

| Old game | Now |
|---|---|
| Status 0, 1, 2, 3 | Scheduled, active, paused, finished |
| Status -1 (deleted) | Cancelled and private, so no list shows it |
| Channel category 0, 1, 2, 3, 4 | Pose type ic, ooc, system, channel, radio. The last three keep the channel's name |
| Actor type 0, 1, 2 | Participant, tagged, owner |
| Another name in `actrole` | The name the pose shows, beside its real author |
| Pitch, outcome, capacity | Summary, the detail `outcome`, player cap |

A person is matched to a character by number and creation time, or by name and creation time. Anyone else keeps their name on the poses, and the scene's `former cast` detail lists them.

`+scene/create` makes a new scene, and `+scene/start` begins it, as before. Whoever poses in the room of a running scene joins it.

## Boards and tickets

- **Boards** (25) keep their order in the categories OOC and IC, numbered without gaps. A faction's boards belong to its group. The list shows them under the group's name, numbered with its abbreviation, such as MED1 and MED2. Three factions have a board of the same name, and keep it.
- **Posts** (979, with 178 replies) keep their title, author, date and text. Nineteen posts and replies have no author or date in the old game itself. A post like that becomes "Untitled post" by "Unknown", dated as the post before it. Posts do not expire.
- **Read marks** go to the reader's account.
- **Tickets** (727) keep their numbers. Replies and outcomes become messages. Claims, helpers and archiving become log lines. The buckets have the old names and answer within 14 days, except Staff. Debug, which the old game marked "to be deleted", is turned off.

## Characters and rooms

| Old game | Now |
|---|---|
| `+info`, `+pinfo` | The same commands. Summary, order, author, dates and locks are kept. A `/` in a file's name becomes `-` |
| `+abi`, `+res`, `+npc`, `+com`, `+ext`, `+cop` | The same commands, from the package `sheet-files`. An ability's modifier is its number |
| `+app` files | `+application`, because `+app` is now for character approval |
| `+mdesc` | `+desc`. Each saved description is one whole piece, and the one worn stays worn |
| `+finger`, `+oocfinger` | The same commands. A field the player hid stays hidden. A character's page on the website shows the fields of `+finger` to every visitor, and never those of `+oocfinger`. `+finger` also shows the character's theme and factions |
| `SHORT-DESC` | `SHORTDESC`, for `+shortdesc`. A different `SHORTDESC` is kept as `SHORTDESC-BEFORE` |
| `TIMEZONE` | The account's time zone. GMT+5, GMT-5, UTC+3, UTC-6 and AST name no place, so those players get the zone that fits the hours they posed in |
| `GAME.LASTON` | `LASTLOGOUT`, which `+finger` and `+oocfinger` show as "Last on" |
| `GAME.WATCH`, and `WATCH` on an account | The `+watch` lists of the character and the account |
| `GAME.ALT` | `+alts` groups with the same numbers. 0 keeps a character off the list. An account where every character had 0 or no number keeps a private list |
| `COLOR.*` on an account | `+color`, as the nearest of the package's colour words |
| `GAME.COLOR_ALIAS` | The character's other names for `+color`. Another player's name or a common word is left out (9 of 56) |
| `GAME.APPROVED` | The role `approved`. The date goes to the character's record for `+app` |
| `GAME.LASTCALL_SEND`, `GAME.LASTCALL_RECEIVE` | Whom the character last called, and who called them |
| `GAME.SWEPT_FROM` | The room `+ic` goes back to |
| A home in Limbo (#0), which has no exits | The OOC Nexus (#68). Six players had it |
| `+rdesc` | The same command. The description shown stays shown |
| Staff titles, and `DUTY` | The duties `+staff` shows, in the old order. Whoever had "On" is on duty. Staff change the titles under `+config staff/duties`, and `+staff/on` and `+staff/off` say who is on duty |
| `look` | Shows the region a room is in, and where each exit leads |
| Rooms in a region that let approved players in | The rooms `+port` reaches (114). #123 and #310, two empty rooms without exits, are left out, so nobody gets stuck off the map. Only OOC Land is open before approval, as before |
| The idle sweep | The same four hours. It sends people to the OOC Nexus. The old one sent them home |

Not moved, and still on the characters and rooms as attributes that nothing reads:

- Requests to meet that nobody answered (102 characters). They ran out after ten minutes.
- The summaries of 54 saved descriptions, `AFINGER` on 60 characters and `FINGER.ORIGIN` on one. Whoever had an `AFINGER` is told who reads their profile, with the package's own notice.
- `THEME` on a room, which opened its saved descriptions to a theme.

Sheet files on characters that were destroyed are not moved.

## New players

A new character starts in the Welcome Room, reads `disclaimer` and `rules`, and types `I Agree`. That leads to Character Creation, puts the character on the channels Guest and Character-Discussions, and makes the OOC Nexus its home.

There `profile`, `sheet`, `backstage` and `theme` show the old texts with the commands as they are now. `+ready` lists what the character still needs, and `+ready/submit <text>` sends it to staff as a ticket in the bucket Apps. Staff approve it with `+app/approve <name>`.

## Themes

`+theme` and `+tinfo` are the same commands, from the package `themes`. There are 180 themes.

- The description becomes a wiki page in the category Themes. Line breaks and bold text are kept. Other colours are not (3 pages). A `:` in a name is ` -` in the page's title.
- Approved themes are listed and locked, retired ones are unlisted, and waiting ones are private until staff approve them.
- The owner becomes the theme's holder. Those the owner let in may still edit it.
- Three theme files have a text but no name. The old game did not show them, and they are not moved.

## Factions

A faction becomes a group. There are 13, with 217 members.

| Old game | Now |
|---|---|
| The faction | A group. Its key is the letters and digits of its name. A name with more than 20 of them gets its key from the abbreviation |
| Category, abbreviation, open, hidden, private, may leave, may set own title, starting rank | The group's setting of the same meaning |
| Description | The group's wiki page |
| Ranks | The same numbers and names |
| Titles, invitations, the faction a player had selected | The same |
| Ranks that could invite | The permissions `invite` and `title`, for each member of those ranks |
| Ranks that could remove members | The permission `members`, for each member of those ranks |
| Ranks 1 and 2 | Rank 1 has every permission. Rank 2 has `moderate`, for the group's boards |
| A faction's own permissions | The group's own permissions, with the same names, given to the same members |
| Boards | The group's boards. Members read and post, moderators moderate |
| Rooms whose saved descriptions a faction could change | The room's lock `user:rdesc`, which asks for the group's permission `rdesc` |

What is different:

- A permission belongs to a member, not to a rank. Whoever is promoted later needs `+group/grant`. Whoever is demoted keeps what they have until `+group/revoke`.
- Every wizard has every permission of every group.
- A group's leader who is approved can change its wiki page. In the old game only staff could change a description.
- The website's Characters page can list the characters by group, with their ranks. Every visitor sees this. `+config groups/page=no` turns it off.
- Two ranks of one group can't share a name. Three ranks got their number behind their name.
- Everybody's joining date is the day of the move, because the old game did not keep one.
- Names, titles and descriptions lose their colours. Abbreviations keep theirs.
- A selected faction is not moved when the player is not in it.

The old game had no factions inside factions and no applications waiting. The script stops if a newer copy has an application waiting.

## Channels and radio

There are 15 channels and 16 radio frequencies.

| Old game | Now |
|---|---|
| Channel | A SharpMUSH channel with the same name, colours and description. Two names had spaces, and have `-` instead |
| Radio frequency | A `+radio` frequency with the same name, colour, description and category. Players can choose their own colour for it with `+radio/color` |
| Who is on, and who is gagged | The same characters, and those the old game had dropped (see below). As before, a gag ends when the player logs out |
| Category of a channel (Official, Faction) | The heading it has in `+channel`. Staff change it with `+channel/category <channel>=<word>`. `@channel/list` has no headings |
| Short name for a channel | The same: `<short name> <message>`. `comlist` lists them |
| Short name for a frequency | The same, typed after a dot: `.<short name> <message>`. `+radio/alias` lists them |
| Title, and alterego on a frequency | The same, with their colours. The character's real name follows an alterego in brackets, as before (`+config radio/real-names`) |
| Who may speak (`TALKLOCK`) | The locks to join, speak and see. For approved characters: the role `approved`, or staff. For a faction's members: its group |
| Who may moderate or run it | One lock on a channel (`mod`), two on a frequency. "Rank 3 and higher" is the group's ranks 1, 2 and 3. A group's moderators may moderate too |
| Lists of members, moderators and admins | The same lists on a frequency, and part of the locks on a channel |
| Owner of a frequency | One of its admins |
| Lines kept for recall | 2,000, as before. The old lines are not moved |

What is different:

- One frequency's name has several colours. It keeps them for everybody, so `+radio/color` has no effect on it until staff rename the frequency to something else and back with `+radio/rename`, which drops the old colours.
- Whoever runs a channel can change everything about it except delete it. The old game kept some of that from moderators.
- Eight frequencies belong to six of the groups. Whoever joins the group is tuned in to its frequencies, and whoever leaves it is tuned out. `+group/frequency <group>=<frequency>` gives a group another one.
- The web portal's Play page lists the frequencies a player may use, below the channels, with what was said on them and a box to talk in.
- Players can join a new channel and speak on it. Staff who want something else name it: `@channel/add <channel>=<privileges>`.
- Every approved player can make a radio frequency with `+radio/create`. `+config radio/create-lock` decides who can.
- Guests can't use the radio. `+config radio/guests=yes` lets them.

Characters the old game had dropped:

The old game wrote down twice who is on a channel or frequency: on the channel, and on the character. `/leave` removed both. In 877 places, for 222 characters, only the character still had it. They had never left, but heard nothing. The script puts them back on, except where they no longer pass the lock. Whoever doesn't want to be on a channel leaves it with `@channel/off <channel>`, or a frequency with `+radio/leave <frequency>`.

Titles as code, alteregos and own colours on a channel:

A SharpMUSH channel has room for one plain title and no more. The rest is stored on the character, under the channel's name, and works for every player:

| Attribute on the character | What it does | Read by |
|---|---|---|
| ``CHANTITLE`<CHANNEL>`` | A title that is code, worked out again for each line (three characters). It also holds two titles for a channel the character had left, and they show again when the character comes back | The object "Channel Names", the mogrifier of every channel |
| ``CHANALTEREGO`<CHANNEL>`` | Another name on that channel, with the real name behind it in brackets (one character) | "Channel Names" |
| ``CHANCOLOR`<CHANNEL>`` | The character's own colour for the channel's name (three choices). Nobody else sees it | `CHATFORMAT` on the Ancestor Player |

`+channel/alterego <channel>=<name>` and `+channel/color <channel>=<colour>` set the last two, as in the old game. A player who sets a `@chatformat` draws every channel line with it, so `+channel/color` has no effect for that player.

Recording a frequency in a scene: join the scene, then `+radio/log <frequency>` writes what you hear on it into that scene. `+radio/stoplog <frequency>` ends that.

What is not moved:

- 15 places where the character no longer passes the lock: 13 on channels or frequencies of a faction they are not a member of, two on ones for approved characters. They can join again once they pass it.
- Two titles on a frequency that showed no titles. Nobody saw them in the old game, and here everybody would.

## The map

The 70 rooms of Grand Convergence are placed on the map, which becomes their first zone. The zones they had follow it, in the same order. Numbers, names, descriptions, exits, owners, parents and flags stay the same.

`+port` shows a room's first zone as its area, so these 70 rooms are listed under Grand Convergence and not under their Shell. `+zdig` and `+zopen` still use the room's Shell.

65 of the 70 rooms get a picture, which the old game did not have, with words for people who can't see it. `+rdesc/image here=<address>` changes a room's picture, and `+rdesc/alt here=<words>` the words. The descriptions stay as they were.

## Colours of the game

Players and visitors see the old game's colours until they choose a theme of their own:

- On telnet: magenta double lines, green table headings, and the old colours for speech. It is the theme `convergence`, set with `@config/set layout_theme=convergence`, and `+config colors`.
- On the website: the themes Convergence Classic, for dark mode, and Convergence Classic Light, for light mode, from the package `theme-convergence`. Staff choose other defaults at `/admin/themes`.

## Commands

The old commands work under their old names or say what to use now. `+help channels` explains the old `+channel` switches.

`+avail` is new: players set when they are free or busy, and find a time that suits a group. The website shows it below the scene schedule.

These go with the old code in the step `clean`, and nothing replaces them:

- `+decomp`, `+commandtree`, `+searchtree`, `+searchbyobj` and `+searchdb`. `@decompile` and `@scan` do most of what they did.
- API Object, the old website's link to the game.
- The old meters. The scenes already hold the lines about them, and `+meter` starts empty.

## Who owns what

What a package writes belongs to the package manager character (`@config package_manager`), whoever types the command. The script works as #1, and the step `clean` gives that same character what #1 made: about 4,400 attributes, the 15 channels, the Ancestor Player and the Ancestor Room. No attribute, channel or object that the new code uses is left with #1.

#1 stays named in two places, which give nobody a right: as the maker of each group, and as the one who set the lock on 6 rooms.
