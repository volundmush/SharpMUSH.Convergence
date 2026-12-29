![Building in a zone logo](logo.webp)

# Building in a zone

`+zdig` and `+zopen` work like `@dig` and `@open`. They also put what they make in the zone of the room you are standing in and give it to that zone's owner.

- `+zdig <name>[=<exit to>[,<exit back>]]` digs a room, with exits if you name them.
- `+zopen <name>=<room>` opens an exit from here to a room.

- `+region` lists the zones people build in, and `+region <name>` shows one. Staff make them with `+region/create`, and `/grant` and `/revoke` say who may build there.

A region is a thing with a `REGION` attribute of 1 that is set `wizard`. One region inside another, or in a room of its zone, is part of it.

The builder uses their own rights and quota, and must control the zone or pass its `Chzone` lock. Otherwise, or in a room with no zone, the result is an ordinary `@dig` or `@open`: the builder owns it and it is in no zone.

## Setting up a zone

1. Give the zone to a player set `SHARED`.
2. `@lock/chzone <zone>=<who>` says who may build in it.
3. `@lock/zone *<shared player>=<who>` says who may change what is there. A builder who doesn't pass it can't change a room after digging it.

[`zone-building-help`](../zone-building-help/) adds the `+help` topics.
