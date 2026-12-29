![Old command names logo](logo.webp)

# Old command names

The command names Convergence used before SharpMUSH. Each runs the command that does that work now, with the switches and the text typed after it: `+mdesc Coat` runs `+desc Coat`, and `+faction/kick Guards=Ann` runs `+group/remove Guards=Ann`.

`+help old commands` lists them, with [`old-commands-help`](../old-commands-help/) installed. `+account` runs nothing. It says that accounts are on the website.

- What a name runs is a line under ``DATA`WORD`` on the package's object. A new name also goes in the pattern in ``CMD`WORD``.
- An old switch with a new name is a line under ``DATA`SWITCH`<COMMAND>``. `none` leaves the switch out.

The server log keeps the text of a command run this way. Don't add a name for a command that takes a password.
