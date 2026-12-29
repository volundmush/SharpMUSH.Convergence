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

The room sees what each try came to, the total and the roll's number. While a scene is running in the room, the scene
keeps the line. `rollinfo(<number>)` shows a roll again, so nobody has to take a player's word for it.

![Rolls against the meters of a scene](shots/rolls.webp)

*Rolls against the meters of a scene.*

## Meters

A meter belongs to a scene and has a target number, a size and a type:

- **Positive** starts empty, and filling it is the goal.
- **Negative** starts full, and emptying it is the goal.
- **Balance** starts in the middle, for two sides who each want one end. Its size must be odd.

A roll that reaches the target number is worth one point, and one more for every five over it.

| Command | What it does | Who |
|---|---|---|
| `+meter` | The meters of the scene running in the room | Everyone |
| `+meter <scene>` | Another scene's meters | Whoever may see the scene |
| `+meter <scene>=<date and time>` | The meters as they were then | Whoever may see the scene |
| `+meter/gain <meter>=<roll>` | Rolls to add points | Whoever may pose in scenes |
| `+meter/remove <meter>=<roll>` | Rolls to take points away | Whoever may pose in scenes |
| `+meter/create <name>=<target number>/<type>/<size>` | Makes a meter | Whoever runs the scene |
| `+meter/set <meter>/<what>=<value>` | Changes its name, tn, type, size, value or active | Whoever runs the scene |
| `+meter/setsilent <meter>/<what>=<value>` | The same, without telling the room | Whoever runs the scene |
| `+meter/resolve <meter>` | Closes it, so rolls against it stop | Whoever runs the scene |

A scene is run by its owner, its GMs, and staff who manage scenes. `/delete` does the same as `/resolve`: a meter is
never lost, and `+meter/set <meter>/active=yes` opens it again.

The scene keeps every roll and every change, quiet ones too, and `+scene <id>` shows its meters.

## Settings

With `challenges-config`, staff change these in `+config challenges`:

| Setting | At first | What it does |
|---|---|---|
| `dice` | `2d10` | The dice of one try |
| `point-step` | 5 | How far over the target number earns another point |
| `max-tries` | 10 | The most tries in one roll |
| `max-size` | 100 | The most points a meter may have |

## Storage

The **Challenge Meters** object, inside **Challenges**, holds every meter. A change writes the whole meter again as a new
record, ``METER`<scene>`<meter>`<n>``, and leaves the earlier ones. That is how `+meter` can show an earlier time.

## Objects

- **Challenges**, in the master room: the three commands.
- **Challenge Meters**, inside it: the meters.
- **Challenges Help**, inside it: the `+help` topics. The `challenges-help` bridge registers them with the `+help`
  librarian.
- On the Scene Logger: the pose types `challenge` and `meter`, and the meters on a scene's card.
