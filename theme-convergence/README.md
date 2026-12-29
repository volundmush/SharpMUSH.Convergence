![Convergence logo](logo.webp)

# Convergence

A theme package: two portal themes in the colours of the Convergence MUSH website, one light and one dark.

![Convergence on the portal home page](shots/home.webp)

*Convergence: home.*

![Convergence on Play](shots/play.webp)

*Convergence: Play.*

![Convergence Night on the portal home page](shots/night-home.webp)

*Convergence Night: home.*

![Convergence Night on Play](shots/night-play.webp)

*Convergence Night: Play.*

| Theme | Mode | Look |
|---|---|---|
| Convergence | light | Cream blocks behind the page, dark red banner, pale cards with a dotted edge |
| Convergence Night | dark | Near-black blocks behind the page, deep blue banner, navy cards with a dotted edge |

Both themes use Oswald for titles, square corners, and pictures of Grand Convergence: the planetoid beside page
titles and on the home banner, and a pile of blocks at the foot of the sidebar. The colour of the blocks
slowly shifts, between cream, rose and gold in the light theme and between navy, teal and violet in the dark one.
It stays still when the device or the player asks for less motion.

Umiwa, the game's virtual idol, takes the place of the SharpMUSH logo: in the menu bar, on the home banner, in the
footer, on the sign-in page, and on wiki pages that show the SharpMUSH logo. The sign-in page shows her when the theme
is the game's default. A logo that the game has set for itself is not replaced.

If the game has a home banner picture of its own, the portal shows that picture and not the planetoid.

## Installing

Admin → Packages, find **Convergence**, review and apply. Both themes appear in every character's theme menu
without a reload, and in Admin → Themes with a **Package** tag. To make one the game's default, choose it there.

A new version of the package replaces both themes. Uninstalling removes them; it is refused while either is the
game's default for its mode. Characters who chose a removed theme see the game's default.

Needs SharpMUSH 1.2.4 or later.

## Changing it

The installed themes are read-only. **Duplicate** one in Admin → Themes to make the game's own copy, colours and
stylesheet included, and change that.

The scripts that draw the pictures are in the `theme-convergence-source` folder beside the package. `draw.py` draws
the blocks and the planetoid, with its colours at the top of the file. `umiwa.py` draws Umiwa.

## Licence

MIT, pictures included. All pictures are original; none comes from the website.
