![Challenges and meters logo](logo.webp)

# challenges

Convergence's dice. `+challenge` rolls with one of a character's abilities, `+meter` keeps the progress of a scene, and
`+tchallenge` puts a roll on a job.

![The meters of a scene, with `+meter`](shots/meters.webp)

*The meters of a scene, with `+meter`.*

## Rolling

A roll is `[<tries>x ]<ability>[/<modifier>]`. It throws 2d10 and adds the modifier of the character's `+abi` file, then
the modifier in the roll. With several tries, the best one counts. A number in place of the ability is added as it is.

| Typed | Rolls |
|---|---|
| `+challenge Archery` | 2d10, plus the character's Archery |
| `+challenge 3x Archery/+2` | the best of three throws of 2d10, plus Archery, plus 2 |
| `+challenge 5/-1` | 2d10, plus 5, minus 1 |
| `+tchallenge 12=Archery` | the same dice, as a reply on job 12 |

The room sees every die, what was added and the total, as in `Marisol rolls 2d10 (best of 5 6, 1 7, 9 6 = 15) + Archery(4)
+ 2: 21`, with the ability's number in a colour of its own and the try that counts highlighted. While a scene is running in the room, the scene keeps the line. The total
is a link to the game's own record of the roll, so nobody has to take a player's word for it.

![Rolls against the meters of a scene](shots/rolls.webp)

*Rolls against the meters of a scene.*

## Meters

A meter belongs to the scene running in the room, or to the room itself while no scene is running. It has a target number, a size and a kind:

- **Fill** starts empty, and filling it is the goal.
- **Drain** starts full, and emptying it is the goal.
- **Balance** starts in the middle, for two sides who each want one end, or for players who want to keep it in the middle. Its size must be odd. `/roll` and `/against`
  ask which way, so use `/raise` or `/lower`.

A Fill bar runs from red through yellow to green as it fills. A Drain bar is green at its empty end and red when it is full. A Balance bar is blue for one
side and pink for the other. The colours are the theme's own.

A roll that reaches the target number is worth one point, and one more for every five over it. The room sees the roll
and the meter's bar. The points it just gained are hatched, and those it just lost are grey.

| Command | What it does | Who |
|---|---|---|
| `+meter` | The meters of the scene running in the room, or of the room | Everyone |
| `+meter here` | The room's own meters, also while a scene is running | Everyone |
| `+meter/info <meter>` | One meter, its history, and links to change it | Everyone |
| `+meter <scene>` | Another scene's meters | Whoever may see the scene |
| `+meter <scene>=<date and time>` | The meters as they were then | Whoever may see the scene |
| `+meter/roll <meter>=<roll>` | Rolls toward the meter's goal | Whoever may pose in scenes |
| `+meter/against <meter>=<roll>` | Rolls away from it | Whoever may pose in scenes |
| `+meter/raise <meter>=<roll>` | Rolls to add points | Whoever may pose in scenes |
| `+meter/lower <meter>=<roll>` | Rolls to take points away | Whoever may pose in scenes |
| `+meter/new <name>` | Makes a Fill meter of the usual size and target number | Whoever runs the scene |
| `+meter/new <name>=<target number>/<kind>/<size>` | Makes a meter. Any part may be left out | Whoever runs the scene |
| `+meter/set <meter>=<points>` | Sets the points. `+2` and `-1` count from where it stands | Whoever runs the scene |
| `+meter/set <meter>/<what>=<value>` | Changes its name, target, kind, size or value | Whoever runs the scene |
| `+meter/set <meter>/open=<yes or no>` | Opens or closes it. `active` is another name for `open` | Whoever runs the scene |
| `+meter/close <meter>`, `+meter/open <meter>` | Stops rolls against it, and allows them again | Whoever runs the scene |

`<meter>` is a number, a name or the start of a word in the name. Left out, it is the scene's only open meter. `+meter/roll <meter>`
with no roll lists the player's abilities as links, and `+meter/new` alone opens a form.

`/quiet` after `/new`, `/set`, `/close` or `/open` leaves the room out. The scene's log still keeps the change.

Without a scene, anybody who may pose in scenes makes a meter. Whoever made it, whoever controls the room, and staff who
manage scenes change it. The room hears the rolls and `+meter/info` keeps the history, but no scene log does.

A scene is run by its owner, its GMs, and staff who manage scenes. The scene keeps every roll and every change, and
`+scene <id>` shows its meters.

### Switch names

The start of a switch is enough when it can mean only one thing. `/c`, `/d`, `/r` and `/s` are `/create`, `/delete`,
`/remove` and `/set`. Singular and plural both work, for the switches and the commands: `+meters/raises` is
`+meter/raise`, and `+challenges` is `+challenge`.

| Switch | Other names |
|---|---|
| `/roll` | `/try` |
| `/raise` | `/gain`, `/add`, `/up` |
| `/lower` | `/remove`, `/reduce`, `/down` |
| `/info` | `/show`, `/view`, `/history` |
| `/new` | `/create`, `/make` |
| `/set` | `/edit`, `/change` |
| `/close` | `/resolve`, `/end`, `/finish`, `/delete` |
| `/open` | `/reopen` |
| `/quiet` | `/silent` |
| `/set/quiet` | `/setsilent` |

Each name is an attribute, ``DATA`SWITCH`<NAME>``, on the **Meters** object, whose value is the switch it stands for.

## Settings

With `challenges-config`, staff change these in `+config challenges`:

| Setting | At first | What it does |
|---|---|---|
| `dice` | `2d10` | The dice of one try |
| `point-step` | 5 | How far over the target number earns another point |
| `max-tries` | 10 | The most tries in one roll |
| `target` | 15 | The target number of a new meter when none is given |
| `size` | 8 | The points of a new meter when none are given. A Balance meter gets one more when this is even |
| `max-size` | 100 | The most points a meter may have |

## Storage

The **Challenge Meters** object, inside **Meters**, holds every meter. A change writes the whole meter again as a new
record, ``METER`<scene>`<meter>`<n>``, and leaves the earlier ones. That is how `+meter` can show an earlier time.

## Objects

- **Challenges**, in the master room: `+challenge`, `+tchallenge`, the dice and the settings.
- **Meters**, in the master room: `+meter`.
- **Challenge Meters**, inside **Meters**: the meters themselves.
- **Challenges Help**, inside **Challenges**: the `+help` topics. The `challenges-help` bridge registers them with the `+help`
  librarian.
- On the Scene Logger: the pose types `challenge` and `meter`, and the meters on a scene's card.
- `css/meters.css`: how the bars look in the portal. The colours come from the portal theme.
