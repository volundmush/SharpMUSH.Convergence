![Short descriptions logo](logo.webp)

# shortdescs

`+shortdesc`: one line about a character, shown beside their name when somebody looks at the room. It changes with
the outfit they wear.

![A room where each name has a short description beside it](shots/look.webp)

*What `look` shows.*

```
> +shortdesc a tall woman with ink-stained fingers
[SHORTDESC] Done: Your usual short description is now: a tall woman with ink-stained fingers
> +shortdesc greatcoat=a tall woman in a long grey wool greatcoat, collar turned up
[SHORTDESC] Done: While you wear 'greatcoat', your short description is: a tall woman in a long grey wool greatcoat, collar turned up
```

- `+shortdesc <text>` sets your usual one.
- `+shortdesc <name>=<text>` sets one for an outfit or piece saved with `+desc`. People see it while you wear that.
- `+shortdesc` lists yours and marks the one people see.
- `+shortdesc/clear` clears your usual one, and `+shortdesc/clear <name>` the one for an outfit or piece.

![A character's short descriptions, with the one people see marked](shots/list.webp)

*A character's short descriptions, with `+shortdesc`.*

When several things a character wears have a short description, people see the one for what was put on last. An
outfit's is seen while all of its pieces are worn. When nothing worn has one, people see the usual one.

## Outfits

Outfits and pieces come from SharpMUSH's `multidescer` package (`+desc`, `+wear`, `+remove`), version 2.0 or later.
Earlier versions have a `+shortdesc` of their own, and the two can't be installed together.

## How it changes `look`

When the package is installed, it sets a `@conformat` on the Ancestor Room, which every room without a `@conformat` of
its own uses. If the Ancestor Room already has a `@conformat`, the package leaves it alone. To show the short
descriptions there too, use this in it:

```
[u(<Short Descriptions object>/ROOMLIST,%<contents>)]
```

A room where nobody has a short description lists its contents as names only. When the package is removed, the
`@conformat` stays and does the same. Clear it with `&CONFORMAT [config(ancestor_room)]`.

The people list on the portal's Play page doesn't show short descriptions.

## Storage

On the character:

| Attribute | Holds |
|---|---|
| `SHORTDESC` | The usual short description |
| ``SHORTDESC`OUTFIT`<id>`` | The one for an outfit. The id is the outfit's in ``MULTIDESC`OUTFIT`<id>`` |
| ``SHORTDESC`PIECE`<id>`` | The one for a piece. The id is the piece's in ``MULTIDESC`PIECE`<id>`` |

They are plain text. A `SHORTDESC` set on a thing shows beside its name too.

## Settings

Kept on the Short Descriptions object. The `shortdescs-config` bridge registers them with `+config`
(`+config shortdescs`):

| Setting | Type | Default | What it changes |
|---|---|---|---|
| `length` | integer, 20 to 1000 | 350 | The longest short description, in characters |

## Objects

- **Short Descriptions**, in the master room, `WIZARD`: the command, the setting and the list `look` shows.
- **Short Descriptions Help**, inside it: the `+help shortdesc` topic. The `shortdescs-help` bridge registers it with
  the `+help` librarian.
