#!/usr/bin/env python3
"""Writes convergence-help/package.yaml: the shared +help topics with Convergence's own command names under them.

	python3 tools/convergence-help/build.py <SharpMUSH checkout> <SharpMUSH.Packages checkout>

A shared topic is copied from its package as it is now, then names.yaml adds to it. Run it again when a shared
package's help changes, and raise VERSION when the output did.
"""
import pathlib
import sys

import yaml

VERSION = "1.0.0"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent.parent / "convergence-help" / "package.yaml"

HEAD = f'''# Written by tools/convergence-help/build.py from names.yaml. Edit names.yaml, not this file.
format: "1.28"
package: convergence-help
title: "Convergence help"
version: {VERSION}
authors: [SharpMUSH]
description: "The +help topics of the shared commands, each with the names Convergence used before SharpMUSH, and topics on channels and accounts."
license: MIT
homepage: https://github.com/volundmush/SharpMUSH.Convergence
keywords: [help, alias, move]
category: Administration
requires_server: ">=1.2.0"
verified_server: "1.3.1"

depends:
  - package: plus-help
    version: ">=1.10"
    source:
      repo: https://github.com/SharpMUSH/SharpMUSH
      path: examples/packages/plus-help/
      branch: main

objects:
  # The game's own help. A topic here is read before a package's topic of the same name, and staff change one with
  # +help/write. Without this package the shared topics are read again.
  - ref: game_help
    target: "{{{{plus-help/game_help}}}}"
    attributes:
'''


def text_of(value):
	return value["value"] if isinstance(value, dict) else value


def shared(roots, package, topic):
	"""The text and the SEE line of a topic in a package's manifest."""
	path = next(p for r in roots if (p := r / package / "package.yaml").exists())
	for item in yaml.safe_load(path.read_text(encoding="utf-8"))["objects"]:
		attributes = item.get("attributes") or {}
		if f"HELP`{topic}" in attributes:
			if f"LOCK`{topic}" in attributes:
				raise SystemExit(f"{package}: {topic} has a lock, which a copy would lose.")
			return text_of(attributes[f"HELP`{topic}"]), text_of(attributes.get(f"SEE`{topic}", ""))
	raise SystemExit(f"{package} has no topic {topic}.")


def leaf(name, value):
	lines = [f"      {name}: |-"] + [f"        {line}" if line.strip() else "" for line in value.strip("\n").split("\n")]
	return "\n".join(lines) + "\n"


def main():
	if len(sys.argv) != 3:
		raise SystemExit(__doc__)
	roots = [pathlib.Path(sys.argv[1]) / "examples" / "packages", pathlib.Path(sys.argv[2])]
	names = yaml.safe_load((HERE / "names.yaml").read_text(encoding="utf-8"))
	out = HEAD
	for item in names["shared"]:
		body, see = shared(roots, item["package"], item["topic"])
		if see:
			out += leaf(f"SEE`{item['topic']}", see)
		out += leaf(f"HELP`{item['topic']}", body.rstrip("\n") + "\n\n" + item["text"])
	for item in names["own"]:
		for topic in [item["topic"], *item.get("also", [])]:
			out += leaf(f"HELP`{topic}", item["text"])
	OUT.write_text(out, encoding="utf-8", newline="\n")
	print(f"{OUT.name}: {len(names['shared'])} shared topics, {len(names['own'])} of its own.")


if __name__ == "__main__":
	main()
