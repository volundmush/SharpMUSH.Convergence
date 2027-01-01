![The look of out-of-character lines logo](logo.webp)

# The look of out-of-character lines

`ooc` reads the way it always has here, in and out of a scene:

```
-<OOC>- Tilda says, "Back in five."
-<OOC: 12>- Bramwell waves.
```

With `+config colors/ooc=red`, `OOC` is red and the marks around it are grey. The scene's number is green. The name and
the words keep the colour of ordinary text, whatever colours a player chose for names with `+color`. A player can choose
another colour for `OOC` with `+color/ooc <colour>`, or none.

The website's scene page, `+scene/recall` and `+scene/log` write the line the same way.

It sets `` OOC`LINE `` on the Scene Logger, which the scene package reads from version 1.42.0 on.
