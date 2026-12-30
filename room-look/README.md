![The look of a room logo](logo.webp)

# The look of a room

Adds two things to what `look` shows in a room:

- a line under the room's name with the regions it is in, the largest first, such as `Location: Old Town > The Docks`
- where each exit leads, beside its name and its short name

![A room with its regions under the name, who is there, and where each exit leads](shots/look.webp)

Installing it sets a `@nameformat` and an `@exitformat` on the Ancestor Room, which every room without its own uses. One that
staff wrote there is kept, and staff can add the package's lines to it with `u(<object>/NAMELINES,%!)` and
`u(<object>/EXITLIST,%0)`, where `<object>` is the dbref of Room Look. When the package is removed, both formats stay
and show the name and the exits alone.

Regions come from [`zone-building`](../zone-building/). The list of who is in the room, with short descriptions and idle
times, comes from [`shortdescs`](../shortdescs/).
