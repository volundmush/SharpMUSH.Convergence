![Room descriptions logo](logo.webp)

# roomdesc

`+rdesc`: more than one description for a room. One room can stand for several places, or change with the season
or the scene.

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
- **Tidying.** `+rdesc/rename <name>=<new name>` and `+rdesc/delete <name>`. The one the room shows can't be deleted.
- **Nothing lost.** A description written another way, such as with `@describe`, is saved before the room shows
  another: as `original` the first time, `kept-<id>` after that.
- **Evaluated once.** What is typed is evaluated as the player and kept as `decompose()` of the result, so it shows
  as typed and is never run again.

## Who may change them

Whoever controls the room, and whoever passes its `rdesc` lock:

```
> @lock/user:rdesc here==*Ann
> @lock/user:rdesc here=role^stagehand
```

The first lets in Ann, the second everybody with the role `stagehand`. They can change the room's saved descriptions
and nothing else about it. Everybody in the room can read them, unless the setting `public` is off.

## Storage

On the room, under a root flagged `wizard` and `no_command` the first time the package writes it:

| Attribute | Holds |
|---|---|
| ``ROOMDESC`ENTRY`<id>`NAME`` | The description's name |
| ``ROOMDESC`ENTRY`<id>`TEXT`` | Its text, as code for `DESCRIBE` |
| ``ROOMDESC`ENTRY`<id>`BY`` | The objid of the player who last wrote it |
| ``ROOMDESC`ENTRY`<id>`AT`` | When, in seconds |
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
- **Room Descriptions Help**, inside it: the `+help rdesc` topic. The `roomdesc-help` bridge registers it with the
  `+help` librarian.
