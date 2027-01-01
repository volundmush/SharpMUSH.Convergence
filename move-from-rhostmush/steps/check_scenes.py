#!/usr/bin/env python3
"""Compares the poses, titles, pitches and outcomes `check <world> poses.txt` wrote with the source dump, line by line. Prints counts only.

    python3 check_scenes.py <backup.sql> <poses.txt>
"""
import collections, datetime, json, re, sys
from scenes import rows, TYPE
from rhosttext import plain

sql = open(sys.argv[1], encoding="utf-8").read()
scenes = rows(sql, "scene")
status = {s["scene_id"]: s["scene_status"] for s in scenes}
channels = {c["channel_id"]: c for c in rows(sql, "channel")}
entities = {e["entity_id"]: e["entity_name"] for e in rows(sql, "entity")}
actors = {a["actor_id"]: a for a in rows(sql, "actor")}
roles = {r["actrole_id"]: r for r in rows(sql, "actrole")}
want = collections.defaultdict(list)
for p in sorted(rows(sql, "pose"), key=lambda p: p["pose_id"]):
    c = channels[p["channel_id"]]
    if p["pose_is_deleted"] or status[c["scene_id"]] == -1:
        continue
    r = roles.get(p["actrole_id"])
    who = entities[actors[r["actor_id"]]["entity_id"]] if r else c["channel_name"]
    shown = plain(r["actrole_name"]) if r and r["actrole_name"] != who else ""
    at = datetime.datetime.fromisoformat(p["pose_date_created"] + "+00:00").timestamp() * 1000
    want[str(c["scene_id"])].append([int(at), TYPE[c["channel_category"]], who, shown, plain(p["pose_text"])])
have, about = collections.defaultdict(list), {}
for line in open(sys.argv[2], encoding="utf-8"):
    scene, *rest = json.loads(line)
    if len(rest) == 3:  # title, pitch, outcome
        about[scene] = tuple(rest)
    elif len(rest) == 6:
        at, kind, who, _, shown, text = rest
        have[scene].append([at, kind, who, shown, text])
differ = collections.Counter()
same = right = 0
for scene in want.keys() | have.keys():
    if len(want[scene]) != len(have[scene]):
        differ["scenes with another number of poses"] += 1
    for w, h in zip(want[scene], have[scene]):
        for name, a, b in zip(("date", "type", "author", "shown name", "text"), w, h):
            if a != b:
                differ[name] += 1
        same += w == h
for s in scenes:
    if s["scene_status"] == -1:
        continue
    texts = tuple(plain(s[f"scene_{name}"] or "").strip() for name in ("title", "pitch", "outcome"))
    found = tuple((text or "").strip() for text in about.get(str(s["scene_id"]), ("no such scene",) * 3))
    for name, a, b in zip(("title", "pitch", "outcome"), texts, found):
        differ[name] += a != b
    right += texts == found
differ += collections.Counter()  # leaves out the zeros
print("same", {"poses": same, "titles, pitches and outcomes": right}, "\ndifferent", dict(differ))
sys.exit(bool(differ))
