![Themes logo](logo.webp)

# themes

Convergence's themes: the worlds its characters come from. `+theme` shows a theme's description, its files and its cast,
and `+theme` alone lists them all with the size of each cast. `+census theme` counts them too.

![The list of themes, with `+theme`](shots/list.webp)

*The list of themes, with `+theme`.*

## Reading themes

| Command | Shows |
|---|---|
| `+theme` | Every approved theme, with how many characters come from it. A name is a link to `+theme <name>` |
| `+theme <name>` | Its description, files, cast, holder, Spireway link and kind. Part of the name is enough when only one theme has it |
| `+theme/cast <name>` | The same without the page |
| `+cast <words>` | The characters from every theme with those words in its name |
| `+theme/categories`, `+theme/links` | The themes by kind, and by Spireway link |
| `+theme/retired` | The themes that take no new characters |
| `+theme/get <name>` | The description as it was written, to copy |
| `+tinfo <name>/<file>` | A file about the theme |

`+world` and `+origin` do the same as `+theme`. A character's `+finger` shows their theme under Origin.

![A theme, with `+theme glass`](shots/page.webp)

*A theme, with `+theme glass`: its description, its files and its cast.*

`+census theme` counts the characters of each approved theme that somebody comes from.

## Making a theme

A character who is not approved yet can make the theme they come from. They hold it, and it waits for staff. Until
staff approve it, only its cast, its holder, those the holder let in, and staff see it.

```
> +theme/create Glass Harbour=A harbour town of blown glass.
[THEME] Done: Glass Harbour is made and waits for staff.
```

| Command | Who | Does |
|---|---|---|
| `+theme/describe <name>=<text>` | Holder | Writes the wiki page again |
| `+theme/rename <name>=<new name>` | Holder | Renames it. The wiki page keeps its title until staff change that on the web |
| `+theme/spireway <name>=<place>` | Holder | Says which Spire reaches it |
| `+theme/grant`, `/revoke <name>=<character>` | Holder | Lets a character help, or ends that |
| `+theme/transfer <name>=<character>` | Holder | Gives the theme to somebody else |
| `+tinfo <name>/<file>=<text>` | Holder | Writes a file. It takes every switch `+info` does |
| `+theme/approve`, `/unapprove <name>` | Staff | Lists the theme and makes its page public, or takes that back |
| `+theme/unapproved` | Staff | The themes that wait |
| `+theme/lock`, `/unlock <name>` | Staff | Keeps the holder from changing the theme, or lets them again |
| `+theme/retire`, `/unretire <name>` | Staff | Takes the theme off the list, or puts it back. Its cast keeps it |
| `+theme/add`, `/remove <name>=<character>` | Staff | Changes the cast |
| `+theme/category <name>=<kind>` | Staff | Says what kind of theme it is |
| `+theme/delete <name>=<name>` | Staff | Deletes the theme, its page and its files for good |

Characters the holder let in may do what the holder does, except for `/grant`, `/revoke` and `/transfer`. Staff may do
all of it. Staff are the characters with the permission `softcode.themes.staff`, which wizards have.

## The wiki page

A theme's description is its page on the wiki, in the category staff choose, so it can use Markdown and pictures. Its
holder edits it in the game or on the web once they are approved and staff have not locked it. Deleting a page takes the
wiki's own `wiki.admin` permission.

Each page has facts a reader can filter the category by: the kind of theme, the Spireway link, the holder, and whether
the theme is approved or retired.

## Settings

The `themes-config` package puts these into `+config themes`.

| Setting | Default | What it changes |
|---|---|---|
| `wiki-category` | `Themes` | The category the pages are in. Changing it moves them |
| `lock-approved` | on | Whether approving a theme locks it, so only staff change it |
| `categories` | `Original\|What If\|Canon` | The kinds `+theme/category` takes |
| `name-length` | 60 | The longest name of a theme |
| `log-channel` | empty | The channel told when a theme is made, or a listed one is changed |

## For other packages

- ``u({{themes/themes}}/API`FIND,<name>,<character>)`` is the id of the theme with that name, when the character may
  know of it. With no name it is the character's own.
- ``u({{themes/themes}}/API`OF,<character>)`` is the id of a character's theme.
- ``u({{themes/themes}}/API`LEAF,<id>,<leaf>)`` is its `NAME`, `STATUS`, `CATEGORY`, `SPIREWAY`, `HOLDER` or `PAGE`, the
  title of its wiki page.

## Objects

- **Themes**, in the master room: the commands and the settings.
- **Theme Store**, inside it: a branch ``THEME`<id>`` for each theme, with its files.
- A character's theme is its id, in ``THEMES`MEMBER`` on the character.
- The package adds the `+tinfo` kind of file to `info`, and the dimensions `theme`, `category` and `spireway` to
  `census`.
