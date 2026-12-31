#!/usr/bin/env python3
"""One-off: turns Convergence's scene database (a mysqldump file) into the archive the scenes step reads.

    python3 scenes.py dump.sql scenes.jsonl.gz
"""
import collections
import gzip
import json
import re
import sys

from rhosttext import plain

ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "0": "\0", "Z": "\x1a", "b": "\b"}
TOKEN = re.compile(r"'((?:[^'\\]|\\.|'')*)'|([^,()';\s][^,()';]*)|([,();])", re.S)
STATUS = {0: "scheduled", 1: "active", 2: "paused", 3: "finished", -1: "cancelled"}
ROLE = {0: "participant", 1: "tagged", 2: "owner"}
ACTION, OOC, SYSTEM, CHANNEL, RADIO = range(5)
TYPE = {ACTION: "ic", OOC: "ooc", SYSTEM: "system", CHANNEL: "channel", RADIO: "radio"}


def rows(sql, table):
    """The rows of one table, each a dict by column name."""
    create = re.search(r"CREATE TABLE `%s` \((.*?)\n\)" % table, sql, re.S)
    columns = re.findall(r"^  `(\w+)`", create.group(1), re.M)
    found = []
    for insert in re.finditer(r"INSERT INTO `%s` VALUES" % table, sql):
        at, row = insert.end(), None
        while True:
            while sql[at].isspace():
                at += 1
            token = TOKEN.match(sql, at)
            at = token.end()
            text, bare, mark = token.groups()
            if mark == ";":
                break
            if mark == "(":
                row = []
            elif mark == ")":
                if len(row) != len(columns):
                    raise SystemExit(f"{table}: a row has {len(row)} values for {len(columns)} columns")
                found.append(dict(zip(columns, row)))
                row = None
            elif text is not None:
                row.append(re.sub(r"\\(.)|''", lambda m: ESCAPES.get(m[1], m[1]) if m[1] else "'", text, flags=re.S))
            elif bare is not None:
                bare = bare.strip()
                row.append(None if bare == "NULL" else int(bare))
    return found


def utc(date):
    """The database keeps its dates in UTC, without saying so."""
    return date.replace(" ", "T") + "Z" if date else None


def person(entity):
    objid = entity["entity_objid"]
    return {"name": entity["entity_name"], "objid": objid if re.fullmatch(r"#\d+:\d+", objid) else None}


def main(source, target):
    with open(source, encoding="utf-8") as dump:
        sql = dump.read()
    entities = {e["entity_id"]: e for e in rows(sql, "entity")}
    actors = {a["actor_id"]: a for a in rows(sql, "actor")}
    roles = {r["actrole_id"]: r for r in rows(sql, "actrole")}
    channels = {c["channel_id"]: c for c in rows(sql, "channel")}
    cast, poses, plots = (collections.defaultdict(list) for _ in range(3))
    for actor in actors.values():
        cast[actor["scene_id"]].append(actor)
    for pose in rows(sql, "pose"):
        poses[channels[pose["channel_id"]]["scene_id"]].append(pose)
    for link in rows(sql, "scene_plot"):
        plots[link["scene_id"]].append(str(link["plot_id"]))

    counts = collections.Counter()
    with gzip.open(target, "wt", encoding="utf-8") as archive:
        def write(line):
            archive.write(json.dumps(line, ensure_ascii=False) + "\n")

        write({"format": "sharpmush-scenes", "version": 1, "source": "convergence", "colour": "rhostmush"})
        for plot in rows(sql, "plot"):
            write({"plot": {"id": str(plot["plot_id"]), "title": plot["plot_title"] or "",
                            "description": "\n\n".join(filter(None, [plot["plot_pitch"], plot["plot_outcome"]])),
                            "created": utc(plot["plot_date_start"]), "updated": utc(plot["plot_date_end"])}})
            counts["plots"] += 1
        for scene in sorted(rows(sql, "scene"), key=lambda s: s["scene_id"]):
            number = scene["scene_id"]
            members = [{**person(entities[a["entity_id"]]), "role": ROLE[a["actor_type"]], "joined": utc(a["actor_date_created"])}
                       for a in sorted(cast[number], key=lambda a: -a["actor_type"])]
            lines = sorted(poses[number], key=lambda p: p["pose_id"])
            created = scene["scene_date_created"] or (lines and lines[0]["pose_date_created"])
            details = {"outcome": plain(scene["scene_outcome"] or ""), "playercap": str(scene["scene_capacity"] or "")}
            write({"scene": {"id": str(number), "title": plain(scene["scene_title"]), "summary": plain(scene["scene_pitch"] or ""),
                             "status": STATUS[scene["scene_status"]], "public": scene["scene_status"] != -1,
                             "created": utc(created), "scheduled": utc(scene["scene_date_scheduled"]),
                             "lastActivity": utc(scene["scene_date_activity"]),
                             "owner": next(({"name": m["name"], "objid": m["objid"]} for m in members if m["role"] == "owner"), None),
                             "members": members, "plots": plots[number],
                             "details": {key: value for key, value in details.items() if value}}})
            counts["scenes"] += 1
            counts["members"] += len(members)
            for pose in lines:
                channel = channels[pose["channel_id"]]
                role = roles.get(pose["actrole_id"])
                author = entities[actors[role["actor_id"]]["entity_id"]] if role else None
                category = channel["channel_category"]
                shown = plain(role["actrole_name"]) if role and role["actrole_name"] != author["entity_name"] else ""
                write({"pose": {"author": person(author) if author else {"name": channel["channel_name"]}, "showAs": shown,
                                "type": TYPE[category], "created": utc(pose["pose_date_created"]),
                                "deleted": bool(pose["pose_is_deleted"]), "text": pose["pose_text"] or "",
                                "details": {} if category in (ACTION, OOC) else {"channel": channel["channel_name"]}}})
                counts["poses"] += 1
                counts["type " + TYPE[category]] += 1
                counts["deleted"] += bool(pose["pose_is_deleted"])
    print(", ".join(f"{name}: {count}" for name, count in counts.items()))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
