![Grand Convergence logo](logo.webp)

# Grand Convergence

The layered world of Convergence MUSH as one map, with the game's own rooms on it. Plates of city, forest and desert float one above another, and the Spires join them.

![All five levels, one above another: the Spireways, the First, Second and Third Shell, and the ground under it.](shots/levels.webp)

You get:

- a hex map with **five levels**: Gapspace, the First Shell, the Second Shell, the Third Shell and the ground under the Third Shell
- **70 of the game's rooms**, each on its place. They keep their numbers, descriptions, exits and zones
- painted land around the rooms: each Shell is a wide field of six-sided Plates, with more Plates far off
- **Spires that tower over the land** and run on up through the next Shell
- weather and light: rain on Thousand Tears Lake, sand over the Skorch, embers over Delerath, and gloom in Charnel
- a tile set for each level, from [Grand Convergence Tiles](../tiles-grand-convergence/)

## Getting about

People go from room to room by the exits the rooms have, as they do without the map. The painted land is only a picture. Nobody can walk on it:

- The map adds no exits, and `look` lists only a room's own.
- On the portal's flat map, only the 70 rooms have names and can be clicked. In 3D, a click on painted land shows what it is and says that you cannot go there.
- Staff get no **Go there** button on painted land either.

`+map` draws the land around your room, with `@` where you stand.

![Bin Agal round its Spire, with Anos to the north and the Third Shell below.](shots/bin-agal.webp)

![Thousand Tears Lake in the rain, round the foot of the Everendel Spire, with Charnel to the east.](shots/apiaxtlan.webp)

![Delerath: foundries and channels of molten metal, with the mountains that part it from the Skorch.](shots/delerath.webp)

![Istamnir in its cavern, under the Midnight Sun.](shots/istamnir.webp)

![Drakkenweald round the Drasin Spire, with the lights of Drasin below.](shots/drakkenweald.webp)

![The Skorch, with the Oasis, the Godgraves and the Lost Spire.](shots/skorch.webp)

![The Spireways in Gapspace, over the jungle of the First Shell.](shots/spireways.webp)

In 3D, the levels above the one you chose are partly see-through. If they are still in the way, move **Transparency of other levels** to the right.

## Where things stand

Boroughs that share a Spire stand one above another:

| | Everendel Spire | Bin Agal and Delerath Spire | Drasin Spire | Lost Spire |
|---|---|---|---|---|
| **First Shell** | Aurborea | more of Aurborea's jungle | Drakkenweald | The Quiet, with the Red Marsh |
| **Second Shell** | Everendel | Bin Agal and Anos | Drasin | The Desolation |
| **Third Shell** | Apiaxtlan | Delerath | Charnel | The Skorch |
| **Under the Third Shell** | | Istamnir | | |

The Bin Agal Spire and the Delerath Spire are one Spire. Its name depends on the Shell you are on, and each name has its own room.

The dark Spire of Anos is dead. It stands on the Second Shell and ends above the jungle of the First. The Spires far off are painted land: they lead nowhere.

Rooms follow the directions of the game's exits. Anos is north of Bin Agal, for example, and the Blank Memorial is south-west of the Shifting Sands. The game does not say how far apart the boroughs are, so those distances were chosen for this map.

Rooms of other themes are not on the map. The exits to them still work.

## Install it

The map finds the 70 rooms by their names, so import the game first. The package makes no rooms.

Then check that every room is on the map:

```
@trigger/inline <map>/ROOMS`PLACE
```

It says that every room is on the map, or lists the names it could not place because no room, or more than one, has that name. Rename the rooms and run it again, or place them yourself with `@world/room`.

The map becomes the first zone of each room. The zones a room was in come after it, in the same order.

## Change it

- **Edit map** in the portal paints land and places rooms. A name given to painted land makes a button of it, which says that nobody can go there.
- To put a room on the map, give its place as column, row and level: `@world/room <map>/10,12,2=<room>`. This makes the map the room's only zone. Put the others back with `@chzone/add <room>=<zone>`.
- A new kind of land needs ``&MAP`LEGEND`<type>`CLOSED <map>=<reason>``. Without it, the portal offers staff a **Go there** button on that land.
- The map has the same light at every hour. To have day and night, remove that setting: ``&MAP`EFFECT`WORLD-MAP <map>=``
- An update of this package leaves the painted land and the placed rooms as they are. To get the land of a newer version, uninstall the package and install it again. Then type `@purge` twice: it removes the old map, which is still a zone of the rooms until then.
