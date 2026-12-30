# The +finger card

Lays out `+finger` the way Convergence's players know it.

- The heading holds the name and the alias, as in `Wren (w)`.
- Gender and species are at the left. Job, origin and online time are at the right. They keep their places on every card.
- Factions have a section of their own, one faction to a line. Each name is a link to that faction.
  On the website's profile page the factions and the origin link to their wiki pages.

**Gender** is the `SEX` attribute. `+finger/set gender=<text>` sets it, and so do `+finger/set sex=<text>` and
`@sex me=<text>`.

**Online** shows how long a connected character has been on and idle. For the rest it shows when they were last on, in the
reader's time zone.

A hidden faction shows only to its own members, those invited to it, and staff. One that keeps its member list private
shows only to its members and staff.

Needs `groups`, `finger`, `finger-profile` and `themes`. For the factions and the longer texts to have sections, in the order Factions, Quote, Profile
and Skills, set:

```
+config finger/sections=FACTIONS QUOTE PROFILE SKILLS RPPREFS
+config finger/fields/skills/order=80
```
