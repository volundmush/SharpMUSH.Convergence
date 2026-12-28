![Grand Convergence logo](logo.webp)

# Grand Convergence

The layered world of Convergence MUSH as one map to walk. Plates of city, forest and desert float one above another, and the Spires join them.

![All five levels, one above another: the Spireways, the First, Second and Third Shell, and the ground under it.](shots/levels.webp)

You get:

- a hex map with **five levels**: Gapspace, the First Shell, the Second Shell, the Third Shell and the ground under the Third Shell
- **70 rooms** of the game, with their own names, descriptions and exits, each on its place on the map
- walkable land between the rooms, in 48 regions with a short description each
- weather and light: rain on Thousand Tears Lake, sand over the Skorch, embers over Delerath, and gloom in Charnel
- a tile set for each level, from [Grand Convergence Tiles](../tiles-grand-convergence/)

The names, descriptions and exits of the 70 rooms belong to Convergence MUSH. The short descriptions of the land between them were written for this map.

## Getting about

Each Spire is one room. Its exits lead to the Shells it serves and to the Spireways:

```
> look
Everendel Spire
The interior of each Spire is strange and somewhat abstract. ...
Obvious exits:
Spireway, Third Shell, Second Shell, and First Shell
```

The compass exits walk the map one place at a time. Where a room has an exit of its own called `North`, that one is used. `+map` draws the land around you.

Up and down work only at the Spires of Everendel, Drasin and the Lost Sectors, between the three Shells. Anywhere else the next Shell is out of reach.

![Bin Agal and its Council Building, with Anos to the north.](shots/bin-agal.webp)

![Thousand Tears Lake in the rain, below the terraces of Apiaxtlan.](shots/apiaxtlan.webp)

![Delerath: foundries, channels of molten metal, and the Grid Occupation Zone.](shots/delerath.webp)

![Drakkenweald's islands round Enhasa.](shots/drakkenweald.webp)

![The Skorch in a sandstorm, with the Oasis and the Godgraves.](shots/skorch.webp)

![The Spireways in Gapspace, over the First Shell.](shots/spireways.webp)

## Where things stand

Rooms follow the directions of the game's exits. Anos is north of Bin Agal, for example, and the Blank Memorial is south-west of the Shifting Sands. The game does not say how far apart the boroughs are, so those distances were chosen for this map.

Exits to other themes are not included.

## Change it

- **Edit map** in the portal paints land, moves names and places rooms.
- To put a room on the map yourself, give its place as column, row and level: `@world/room <map>/10,12,2=<room>`.
- The map has the same light at every hour. To have day and night, remove that setting: ``&MAP`EFFECT`WORLD-MAP <map>=``
- An update of this package leaves the painted land as it is.
