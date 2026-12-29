![Old command names logo](logo.webp)

# Old command names

The command names Convergence used before SharpMUSH. Each runs the command that does that work now, with the switches and the text typed after it: `+mdesc Coat` runs `+desc Coat`, and `+faction/kick Guards=Ann` runs `+group/remove Guards=Ann`.

`+account` runs nothing. It says that accounts are on the website.

- What a name runs is a line under ``DATA`WORD`` on the package's object. A new name also goes in the pattern in ``CMD`WORD``.
- An old switch with a new name is a line under ``DATA`SWITCH`<COMMAND>``. `none` leaves the switch out.
- What the game says for an old command or switch that nothing replaces is a line under ``DATA`NOTE``.
- ``DATA`DO`` names the routine for an old switch whose text has to change, such as `+channel/lock`.

[`old-commands-radio`](../old-commands-radio/) adds two switches to `+radio`, and [`convergence-help`](../convergence-help/) puts the old names in `+help`.

The server log keeps the text of a command run this way. Don't add a name for a command that takes a password.
