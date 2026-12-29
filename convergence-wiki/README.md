![Convergence wiki logo](logo.webp)

# Convergence wiki

![The wiki's front page](shots/home.webp)

*The wiki's front page.*

![The Spires page](shots/spires.webp)

*The Spires page. Names of places and factions link to their pages.*

The pages of the [Convergence MUSH website](https://convergencemush.org) as wiki pages: 26 pages in five categories.

| Category | Pages |
|---|---|
| Getting Started | FAQ, MUSHing 101, Character Creation, Credits |
| Setting | Grand Convergence, Spires, Gapspace, The Unmade, Society, Core Factions, Metaphysics, Gaptech, Lexicon |
| Boroughs | Boroughs Overview, Bin Agal, Everendel, Drasin, Delerath, The Lost Sectors |
| Policies | Game Rules, Roleplay Rules, Character Rules, Power Rules, Theme Rules |
| Systems | Challenge Resolution System, Combat System |

All five categories are pinned, so they are listed on the wiki's front page. The first time a page names a place, a faction or
a part of the setting that has a page, the name links to it.

The website's lists of characters, themes, factions and logs are not here. The game keeps those itself, and the
`themes` package writes a wiki page for each theme.

## Installing

Admin → Packages, find **Convergence wiki**, review and apply. It also sets the wiki's title and tagline.

The setup wizard offers starter pages, and three of them are the category pages Getting Started, Setting and
Policies. Leave the starter pages out in the wizard. If they are already there, the review shows the three as
conflicts: choose **Take theirs** for each.

A game has one wiki package at a time. Needs SharpMUSH 1.4 or later.

## Changing a page

Whoever may edit the wiki may edit these pages. The Policies pages need the `wiki.admin` permission to edit
or delete. When a later version of the package changes a page that has been edited on the game, the review asks which
text to keep.

## Differences from the website

- Commands are the ones the game has on SharpMUSH, such as `+timezone <zone>` for `+account/op timezone=<zone>`.
- A request for approval is `+request Apps/Approval Request=<text>`, which needs a job bucket called Apps.
- The guides for new players say how to register and play in the browser as well as in a MU\* client.
- The Sex field is set with `@sex me=<text>`, because `+finger` has no field for it.
- The `+scene` lines say what the `scene` package does.
- The game's address is the one on the website's front page.
- Each category opens with a picture from the website, which is also its cover on the wiki's front page.
- The Power Copying section is left out: it only links to a page the website does not have.
- Character Rules gives the spoiler period as two months throughout. The website also says two weeks.
- Apostrophes missing from Game Rules and Roleplay Rules are put back.
- The pictures of a room in MUSHing 101 and of the meters in Challenge Resolution System were taken on SharpMUSH's Play page.

Everything else is worded as on the website, and its pictures are where the website has them.

## Licence

The text belongs to its authors at Convergence MUSH, and the pictures are the ones their website shows. Neither is under the MIT
licence of the other packages here.
