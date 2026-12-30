![Short descriptions logo](logo.webp)

# shortdescs

Shows each character's short description and idle time beside their name when somebody looks at the room. Players set it with
`+shortdesc`, from SharpMUSH's `multidescer` package. This package adds `+outfitdesc`, which gives an outfit a short
description of its own.

![A room where each name has a short description beside it](shots/look.webp)

*What `look` shows. The line with the regions and the table of exits come from [`room-look`](../room-look/).*

```
> +shortdesc a tall woman with ink-stained fingers
[DESC] Your short description is now: a tall woman with ink-stained fingers
> +outfitdesc workday=a dockhand with rolled sleeves
[OUTFITDESC] Done: While you wear 'workday', your short description is: a dockhand with rolled sleeves
```

- `+outfitdesc <name>=<text>` sets one for an outfit or piece saved with `+desc`. People see it while you wear that.
- `+outfitdesc <name>=` with nothing after the `=` clears it.
- `+outfitdesc` lists yours and marks the one people see.

![A character's short descriptions, with the one people see marked](shots/list.webp)

*A character's short descriptions, with `+outfitdesc`.*

When several things a character wears have a short description, people see the one for what was put on last. An
outfit's is seen while all of its pieces are worn. When nothing worn has one, people see the one from `+shortdesc`.

The longest short description is `multidescer`'s setting, 100 characters unless staff change it, and 400 at most:
`+config multidescer/short-length=350`.

## How it changes `look`

When the package is installed, it sets a `@conformat` on the Ancestor Room, which every room without a `@conformat` of
its own uses. If the Ancestor Room already has a `@conformat`, the package leaves it alone. To show the short
descriptions there too, use this in it:

```
[u(<Short Descriptions object>/ROOMLIST,%<contents>)]
```

The list also shows how long each player has been idle, and `off` for one who is not connected. Contents with no player
and no short description among them are listed as names only. When the package is removed, the `@conformat` stays and
lists the names. Clear it with `&CONFORMAT [config(ancestor_room)]`.

The people list on the portal's Play page doesn't show short descriptions.

## Storage

On the character:

| Attribute | Holds |
|---|---|
| `SHORTDESC` | The usual short description, which `+shortdesc` sets |
| ``SHORTDESC`OUTFIT`<id>`` | The one for an outfit. The id is the outfit's in ``MULTIDESC`OUTFIT`<id>`` |
| ``SHORTDESC`PIECE`<id>`` | The one for a piece. The id is the piece's in ``MULTIDESC`PIECE`<id>`` |

They are plain text. A `SHORTDESC` set on a thing shows beside its name too.

## Objects

- **Short Descriptions**, in the master room, `WIZARD`: the command and the list `look` shows.
- **Short Descriptions Help**, inside it: the `+help outfitdesc` topic. The `shortdescs-help` bridge registers it with
  the `+help` librarian.
