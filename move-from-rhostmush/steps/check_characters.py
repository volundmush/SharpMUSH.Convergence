#!/usr/bin/env python3
"""Compares the characters' data the `list` step wrote with the archive characters.py made. Prints counts only.

    python3 check_characters.py characters.jsonl.gz listing.jsonl
"""
import collections, gzip, json, sys
from rhosttext import plain

lines = [json.loads(line) for line in open(sys.argv[2], encoding="utf-8")]
players = {(int(p["at"].lstrip("#").split(":")[0]), p["made"] // 1000): p for p in lines if p["kind"] == "player"}
named = {(p["made"] // 1000, p["name"].upper()): p for p in players.values()}
watch = next((line["values"] for line in lines if line["kind"] == "watch"), {})
alts = next((line["values"] for line in lines if line["kind"] == "alts"), {})
grouped = collections.defaultdict(list)
same, differ, gone = collections.Counter(), collections.Counter(), collections.Counter()


def find(person):
    number, _, made = person["ref"].lstrip("#").partition(":")
    return players.get((int(number), int(made or 0))) or named.get((int(made or 0), person["name"].upper()))


def objid(person):
    return found["at"] if (found := find(person)) else person["ref"] + "000"


def key(who):
    return who["at"].lstrip("#").replace(":", "_")


def check(what, wanted, has):
    (same if wanted == has else differ)[what] += 1


# What each character should have, however the pieces were numbered.
wanted = collections.defaultdict(lambda: collections.defaultdict(list))
for entry in map(json.loads, gzip.open(sys.argv[1], "rt", encoding="utf-8")):
    who = find(entry["who"])
    if not who:
        gone[entry["kind"]] += 1
        continue
    has = who["values"]
    match entry["kind"]:
        case "file":
            wanted[who["at"]][entry["tree"]].append((plain(entry["name"]), plain(entry["text"]).strip(), str(entry["at"]), objid(entry["by"]),
                objid(entry["locker"]) if entry["locker"] else "", str(entry["locked"] or ""),
                plain(entry["summary"]).strip(), entry["order"], entry["value"]))
        case "piece":
            wanted[who["at"]]["MULTIDESC`PIECE"].append((plain(entry["name"]), "whole", has[f"INFO.DESC.{entry['id']}.BODY"]))
            if entry["worn"]:
                worn = has["MULTIDESC`WORN"]
                check("worn description", plain(entry["name"]), has[f"MULTIDESC`PIECE`{worn}`NAME"])
        case "field":
            check("field", plain(entry["text"]), has.get("PROFILE`" + entry["key"], ""))
        case "short":
            check("short description", plain(entry["text"]), has.get("SHORTDESC", ""))
        case "zone":
            check("time zone", entry["zone"], has.get("TZ") or has.get("ACCOUNT`TZ"))
        case "watch":
            wants = {objid(target) for target in entry["targets"] if find(target)} - {who["at"]}
            check("watch list", wants, set(watch.get(f"WATCH`{who['at'].lstrip('#').replace(':', '_')}`LIST", "").split()))
        case "alt":
            grouped[has["ACCOUNT"].split(":")[1]].append((who, entry["group"]))
        case "accountwatch":
            account = has["ACCOUNT"].split(":")[1]
            wants = {key(found) for target in entry["targets"] if (found := find(target)) and found["values"].get("ACCOUNT") != has["ACCOUNT"]}
            branch = f"ACCOUNT`{account}`WATCH`"
            check("account watch list", wants, {name[len(branch):] for name in watch if name.startswith(branch)})
        case "color":
            place = f"COLORS`PERSON`{key(find(entry['person']))}" if entry["person"] else f"PREF`COLORS`NAMES`{entry['group']}"
            check("colour", entry["tone"], has.get("ACCOUNT`" + place))
        case "names":
            kept = [name for name in has.get("COLORS`NAMES", "").split("|") if name]
            check("no invented names", True, {name.upper() for name in kept} <= {name.upper() for name in entry["names"]})
            taken = {(p["name"].upper()) for p in players.values() if p is not who}
            check("no names of other players", set(), {name.upper() for name in kept} & taken)
for account, members in grouped.items():
    branch = f"ACCOUNT`NODE_ACCOUNTS_{account}"
    public = any(group for _, group in members)
    check("public list", "1" if public else None, alts.get(branch + "`PUBLIC"))
    for who, group in members if public else []:
        check("alt group", (group == 0, str(group) if group > 1 else None), (f"{branch}`HIDDEN`{key(who)}" in alts, alts.get(f"{branch}`GROUP`{key(who)}")))
for at, trees in wanted.items():
    has = next(p for p in players.values() if p["at"] == at)["values"]
    for tree, entries in trees.items():
        leaves = ("NAME", "SLOT", "TEXT") if "PIECE" in tree else ("NAME", "TEXT", "SET", "BY", "LOCKED", "LOCKEDAT", "SUMMARY", "ORDER", "VALUE")
        ids = {name.split("`")[-2] for name in has if name.startswith(tree + "`") and name.endswith("`NAME")}
        found = [tuple(has.get(f"{tree}`{n}`{leaf}", "") for leaf in leaves) for n in ids]
        left = collections.Counter(entries) - collections.Counter(found)
        same[tree] += len(entries) - left.total()
        differ[tree] += left.total() + max(0, len(found) - len(entries))
different = {what: many for what, many in differ.items() if many}
print("same", dict(same), "\nof characters who are gone", dict(gone), "\ndifferent", different)
sys.exit(bool(different))
