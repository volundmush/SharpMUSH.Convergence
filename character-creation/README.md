![Character creation logo](logo.webp)

# character-creation

How a new character is approved on Convergence. `+ready` shows a player what their character still needs, and
`+ready/submit` sends it to staff. Staff get a ticket with a checklist, and the same list with links to what there is
to read.

![What a character still needs, with `+ready`](shots/ready.webp)

*What a character still needs, with `+ready`.*

## For players

| Command | Does |
|---|---|
| `+ready` | Shows what the character has, what it still needs, what to write for each, and the command |
| `+ready/submit <note>` | Sends the character to staff, once everything under Needed is done |
| `+app` | Shows where the application stands, and what staff said |

`+request Apps/Approval Request=<note>` does the same as `+ready/submit` for a character who is not approved. When
something is missing, the player is told what, and the ticket stays with staff.

`+welcome` says how many things are left to do.

Once a character is approved, only staff change its species, job, quote, profile and skills. The sheet is already
locked by `sheet-files`.

## For staff

The ticket is in the Apps bucket. Its checklist is what staff check, and a note only staff see says what is filled in,
how many approved characters the player has, and when the last one was approved.

![The ticket of a new character, with its checklist and the note for staff](shots/ticket.webp)

*The ticket of a new character.*

`+ready <name>` shows the list as it is now, with links to the profile, description, theme, sheet and private files.

![A character's list as staff see it, with `+ready <name>`](shots/staff.webp)

*A character's list as staff see it.*

`+app/approve <name>` approves the character and closes the ticket. `+app/return <name>=<text>` sends it back with what
to change. The number of characters and the days between approvals are shown, and staff decide.

## Settings

`+config creation`, with `character-creation-config`:

| Setting | Holds | At first |
|---|---|---|
| `needed` | What a character must have | Species, job, profile, description, theme, abilities, complications, background |
| `steps` | The checklist on the ticket, with a `\|` between the steps | Six steps |
| `cooldown` | Days between a player's approvals | 14 |
| `characters` | Approved characters per player | 8 |

Personality, resources, a short description and NPCs are suggested. Add one to `needed` to require it.

## What it sets up

When it is installed, once:

- The ticket buckets have Convergence's names: Apps, Bugs, Code, Drops, Faction, Grid, Plots, Request and Wiki. Each is
  answered within 14 days. Feedback is turned off, and Staff stays.
- The application form has one field, a note to staff. The rest is read from the character.

Install it before old tickets are moved in, so that they find their buckets. Staff can change all of it afterwards with
`+bucket` and `+apps`, and an update leaves their changes alone.
