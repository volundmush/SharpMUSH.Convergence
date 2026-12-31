![The look of a room logo](logo.webp)

# The look of a room

`look` draws the whole room as one box:

- the room's name at the left of the top edge, and at the right the regions it is in, the largest first, such as `Old Town > The Docks`
- the description. When it is one saved with [`roomdesc`](../roomdesc/), its name is on a line above it, such as `Storm`
- who is there, you among them: name, short description and idle time, green while somebody is active and yellow after ten minutes. Staff see dbrefs too
- objects in the room
- the exits: what to type, the name, and where each leads

Click a name to look at somebody, and an exit to go through it. A section with nothing in it is left out.

![A room in one box, with its region, who is there, and where each exit leads](shots/look.webp)

## Formats of your own

Installing it sets `@nameformat`, `@descformat`, `@conformat` and `@exitformat` on the Ancestor Room, which every room without its
own uses. One that staff wrote there is kept. The box needs all four, so a room with one of its own shows each part by itself:
the name with its regions, the description, the contents, the exits. Your own format can call those parts, where `<object>`
is the dbref of Room Look:

- `u(<object>/NAMELINES,%!)` is a line with the regions
- `u(<object>/EXITLIST,%0)` is the table of exits

When the package is removed, the formats stay and show a room as a new game does.

With `roomdesc`, keep `+config roomdesc/show-name=no`: the box names the description already.

Regions come from [`zone-building`](../zone-building/), and short descriptions and idle times from [`shortdescs`](../shortdescs/).
