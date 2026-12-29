![Room descriptions logo](logo.webp)

# roomdesc

`+rdesc`: more than one description for a room. One room can stand for several places, or change with the season
or the scene. The room, and each of its descriptions, can have a picture.

![The descriptions a room has, with `+rdesc`](shots/roomdesc.webp)

*The descriptions a room has, with `+rdesc`.*

```
> +rdesc ballroom=Candles light a long hall of mirrors.
[RDESC] Done: Saved 'ballroom'. +rdesc/switch ballroom shows it.
> +rdesc/switch ballroom
[RDESC] Done: The room shows 'ballroom' now.
```

- **Reading.** `+rdesc` lists the descriptions of the room you are in, and `+rdesc <name>` reads one without
  changing the room. The start of a name is enough when only one matches.
- **Saving.** `+rdesc <name>=<text>` saves a description or replaces its text. `+rdesc/save <name>` saves the
  description the room has at the moment, code and all.
- **Showing.** `+rdesc/switch <name>` makes the room show it. `+rdesc/noisy <name>` also tells everyone in the room.
- **Pictures.** `+rdesc/image here=<address>` gives the room a picture, and `+rdesc/image <name>=<address>` gives one
  description its own. `/alt` says what a picture shows.
- **Tidying.** `+rdesc/rename <name>=<new name>` and `+rdesc/delete <name>`. The one the room shows can't be deleted.
- **Nothing lost.** A description written another way, such as with `@describe`, is saved before the room shows
  another: as `original` the first time, `kept-<id>` after that.
- **Evaluated once.** What is typed is evaluated as the player and kept as `decompose()` of the result, so it shows
  as typed and is never run again.

## Pictures

```
> +rdesc/image here=/api/wiki-assets/3f2a/laketown.webp
[RDESC] Done: This room has a new picture. +rdesc/alt here=<words> says what it shows.
> +rdesc/alt here=Houses on stilts over a green lake
[RDESC] Done: The words for this room's picture are saved.
```

- The picture is written to the room's `IMAGE` and ``IMAGE`ALT``, which the portal's Play page, exit previews, map and
  the usual `look` read (`help image`).
- A description without a picture shows the room's own, the one set with `here`. A picture set by hand, with
  `&IMAGE here=<address>`, is the room's own too, with its ``IMAGE`BANNER`` and ``IMAGE`FOCAL``.
- `+rdesc/image <name>=none` takes a picture away, and `+rdesc/image` says which one the room shows.
- An address starts with `https://`, or with `/` on the game's own site. The portal shows no other.
- A room that shows a picture gets the power `Send_Image`: without it, `look` prints the words and no picture.
- The Play page of everyone in the room changes at once: the package runs what answers ``ROOM`CONTENTS`` on the event
  handler, with the cause `scene`.
- `look` draws the picture through the Ancestor Room's `@descformat`, which a new SharpMUSH game has. An imported game may
  have no Ancestor Room.

`+help rdesc pictures` is a guide for staff, from uploading a picture to what to check when it does not show.

## Who may change them

Whoever controls the room, and whoever passes its `rdesc` lock:

```
> @lock/user:rdesc here==*Ann
> @lock/user:rdesc here=role^stagehand
```

The first lets in Ann, the second everybody with the role `stagehand`. They can change the room's saved descriptions
and pictures, and nothing else about it. Everybody in the room can read them, unless the setting `public` is off.

## Storage

On the room, under a root flagged `wizard` and `no_command` the first time the package writes it:

| Attribute | Holds |
|---|---|
| ``ROOMDESC`ENTRY`<id>`NAME`` | The description's name |
| ``ROOMDESC`ENTRY`<id>`TEXT`` | Its text, as code for `DESCRIBE` |
| ``ROOMDESC`ENTRY`<id>`BY`` | The objid of the player who last wrote it |
| ``ROOMDESC`ENTRY`<id>`AT`` | When, in seconds |
| ``ROOMDESC`ENTRY`<id>`IMAGE`` | The address of its picture, with the words in ``IMAGE`ALT`` below it |
| ``ROOMDESC`IMAGE`` | The room's own picture, with `ALT`, `BANNER` and `FOCAL` below it |
| ``ROOMDESC`SHOWN`` | The id of the one the room shows |
| ``ROOMDESC`TOP`` | The highest id deleted, so an id is never given out twice |

The room's `DESCRIBE` is a copy of the `TEXT` it shows, so `look` and the portal read it as they always do, and a room
keeps its description when the package is removed. With `show-name` on, `DESCRIBE` reads the name and the text from
the room.

## Settings

Kept on the Room Descriptions object. The `roomdesc-config` bridge registers them with `+config`
(`+config roomdesc`):

| Setting | Type | Default | What it changes |
|---|---|---|---|
| `length` | integer | 8000 | The longest text of one description; the game's attribute limit caps it |
| `max-entries` | integer, 1 to 1000 | 50 | Descriptions one room may keep |
| `name-length` | integer, 1 to 60 | 40 | The longest name |
| `public` | yes or no | yes | Whether everyone in a room may list and read its saved descriptions |
| `show-name` | yes or no | no | Whether a room shows the name of its description above the text |

## Objects

- **Room Descriptions**, in the master room, `WIZARD`: the command and settings.
- **Room Descriptions Help**, inside it: the `+help rdesc` and `+help rdesc pictures` topics. The `roomdesc-help` bridge registers it with the
  `+help` librarian.
