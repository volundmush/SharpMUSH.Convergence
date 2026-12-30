![Character sheet files logo](logo.webp)

# sheet-files

Convergence's character sheets. A sheet is made of files, as `+info` is: abilities, resources, NPCs, complications
and more, each with a command of its own. `+sheet` lists them all.

![A character's sheet, with `+sheet`](shots/sheet.webp)

*A character's sheet, with `+sheet`.*

## The kinds of file

| Command | Also | Holds | Once a character is approved |
|---|---|---|---|
| `+abi` | `+ability`, `+abilities` | Abilities, each with a modifier that staff set | Staff change them |
| `+cop` | `+copy` | Copied powers | The player changes them |
| `+res` | `+resource`, `+resources` | Resources | Staff change them |
| `+npc` | `+npcs` | The people in the character's story | Staff change them |
| `+ext` | `+extra` | Anything else | The `approval-lock` setting of `+info` decides |
| `+com` | `+complication`, `+complications` | Complications | Staff change them |
| `+application` | | The character's application | Staff change them |

Each takes every switch `+info` does:

```
> +res Boat=A twelve foot skiff with one oar.
[INFO] Done: Your resource Boat is saved.
> +res/summary Boat=Small, and hers
[INFO] Done: The summary of your resource Boat is saved.
```

Staff set an ability's modifier with `+abi/value <player>/<name>=<number>`, and keep files from being changed with
`/lock` and `/lockall`.

## Reading a sheet

- `+sheet` shows your own sheet, and `+sheet <player>` someone else's. A name is a link that reads the file.
- `+sheet <player>/<category>` shows one category. `/all` adds the place of each file in its list.
- Under each category are the command that reads one file and the command that reads them all. A click runs them.
- `+list <player>` shows each file's summary, or its text when it has none.
- `+list <player>/<category>` shows one category, and `/full` shows the summary and the text.

![The abilities of a character, with `+list`](shots/list.webp)

*The abilities of a character, with `+list`.*

Kinds that staff or another package add to `info` are on the sheet too.

## Storage

The `info` package keeps the files on the character, the way it keeps `+info` files: abilities under `ABIFILE`,
resources under `RESFILE`, and so on. Its `API` attributes are how `+sheet` and `+list` read them.

## Objects

- **Character Sheets**, in the master room: `+sheet` and `+list`.
- **Character Sheets Help**, inside it: the `+help` topics. The `sheet-files-help` bridge registers them with the
  `+help` librarian.
- The kinds and their commands are added to the `info` package's object.
