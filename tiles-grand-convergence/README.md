![Grand Convergence Tiles logo](logo.webp)

# Grand Convergence Tiles

Four pixel tile sets for a world of floating Plates, one for each level. They are hex sets for a map seen from far away, where one building stands for a district.

| Set | What it draws |
|---|---|
| **First Shell** | Farm domes, jungle, burnt ground, red marsh, gold halls on floating islands, and a glowing road through Gapspace |
| **Second Shell** | Brown and grey old towns, white hospitals among blossom, neon streets, and a wasteland of ruins and metal corn |
| **Third Shell** | A rainy harbour and its terraces, black iron towers, foundries over molten metal, a range of sandstone peaks, and a desert of relics |
| **Under the Third Shell** | The Midnight Sun, white laboratories in a cavern, dead towers, black pools, old machines, and haze |

![The Red Marsh on the First Shell.](shots/first-shell.webp)

![Drasin and its bazaar on the Second Shell.](shots/second-shell.webp)

![Charnel on the Third Shell.](shots/third-shell.webp)

![Istamnir, under the Third Shell.](shots/depths.webp)

## Use it

In the portal, open a hex World map, pick **Edit map**, and choose a set on the **Map** tab. Each level can have a set of its own:

```
&MAP`LEVEL`2`TILES Skyworld=tiles-grand-convergence/second-shell
```

The set names are `outer-shell` (First Shell), `second-shell`, `third-shell` and `depths`.

Every Plate has a rim of steel and hanging rock wherever the land stops, so leave open places between Plates.

A Spire is a landmark: paint three places that meet with one of the `spire-` types, such as `spire-ever`. It is about 15 rows high, so it hides the land north of it. Leave no room there.

`far-plate`, `far-town` and `far-spire` are Plates so far away that only their shapes show. They belong outside the rest of the land. [Grand Convergence](../grand-convergence/) is a finished map that uses all four sets.
