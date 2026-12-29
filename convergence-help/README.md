# Convergence help

The `+help` topics of the shared commands, with the names Convergence used before SharpMUSH under each, and two topics no shared package has: channels and accounts.

| Topic | Adds |
|---|---|
| `+help desc` | `+mdesc` |
| `+help finger` | `finger`, `profile`, `ofinger` |
| `+help info` | `+inf`, `+pinf`, `pinfo` |
| `+help scene` | `+log`, `+event`, `+calendar`, and three switches |
| `+help groups` | `+faction` and its switches |
| `+help bboards`, `staff`, `timezone`, `alts`, `where`, `radio`, `travel` | the other short names |
| `+help channels` | what `+channel` takes |
| `+help account` | where accounts are now |

The topics go in the game's own help, which `+help` reads before a package's. Staff change one with `+help/write`. Without this package, the shared topics are read again.

## Changing it

The text is in [`tools/convergence-help/names.yaml`](../tools/convergence-help/names.yaml). Change it there and run:

```
python3 tools/convergence-help/build.py <SharpMUSH checkout> <SharpMUSH.Packages checkout>
```

It copies each shared topic as it is now and puts Convergence's part under it. Run it again when a shared package's help changes.
