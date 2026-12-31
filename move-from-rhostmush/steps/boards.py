#!/usr/bin/env python3
"""Reads Convergence's bulletin boards and tickets out of the RhostMUSH flatfile, one JSON object per line.

    python3 boards.py netrhost.db.flat boards.jsonl.gz

A person is written "#number:seconds" (when they were made), with their name beside it. Prints counts only.
"""
import collections, gzip, json, re, sys
from flatfile import DESCRIPTION, objects, person, text, world

BOARDS, TICKETS, BUCKETS, ACCOUNTS = 43, 229, 228, 105


world.update(objects(sys.argv[1]))
count = collections.Counter()


def people(value):
    return [person(ref) for ref in value.split()]


tickets = [o for o in world.values() if "BUCKET" in o["a"] and "STATUS" in o["a"]]
if damaged := [o["n"] for o in tickets if not o["name"].isdigit()]:
    sys.exit("The database is damaged: a ticket's values are on " + ", ".join(f"#{n}" for n in damaged) + ". RhostMUSH does this when it "
             "loads a flatfile. Use a flatfile from before that.")

out = gzip.open(sys.argv[2], "wt", encoding="utf-8")


def put(kind, **fields):
    count[kind] += 1
    out.write(json.dumps({"kind": kind, **fields}, ensure_ascii=False) + "\n")


def order(post):
    return [int(part) for part in post.split(".")]


kept = []
for board in sorted((o for o in world.values() if "ORDER" in o["a"] and "NEXTID" in o["a"] and not o["gone"]),
                    key=lambda o: (o["loc"] != BOARDS, o["loc"], int(o["a"]["ORDER"]))):
    a = board["a"]
    kept.append(board["n"])
    put("board", number=board["n"], name=board["name"], order=int(a["ORDER"]), category=a.get("CATEGORY", ""),
        faction=None if board["loc"] == BOARDS else world[board["loc"]]["name"],
        about=text(a.get(DESCRIPTION, "")), postLock=a.get("POSTLOCK", ""))
    posts = sorted(a.get("POSTS", "").split(), key=order)
    head = {}
    for post in posts:
        fields, _, subject = a.get(f"P_{post}_HDR", "").partition("^")
        head[post] = dict(part.split("~", 1) for part in fields.split("|") if "~" in part), subject
    last = 0
    for post in posts:
        fields, subject = head[post]
        parent = post.split(".")[0]
        lost = not fields
        # Some headers are lost in the flatfile too (see flatfile.py): who and when are gone, and the title is known only
        # when somebody replied. The date of the post before it on the board stands in.
        when = int(fields.get("PostDate", last))
        last = max(last, when) if "." not in post else last
        if not subject:
            subject = next((head[r][1][4:] for r in posts if r.startswith(post + ".") and head[r][1].startswith("RE: ")), "")
        if "." in post and head[parent][1] and subject and subject != "RE: " + head[parent][1]:
            count["replies whose title was their own"] += 1
            body = subject + "\n\n" + a[f"P_{post}_BDY"]
        else:
            body = a[f"P_{post}_BDY"]
        if lost:
            count["posts and replies with no author or date"] += 1
            if not subject:
                count["of them with no title"] += 1
        put("reply" if "." in post else "post", board=board["n"], id=post, title=subject, at=when,
            edited=int(fields.get("Modified", when)), by=person(fields["Author"]) if "Author" in fields else None, name=fields.get("AuthorName", ""),
            text=text(body))

for holder in world.values():
    marks = collections.defaultdict(set)
    left = set()
    for name, value in holder["a"].items():
        if not (mark := re.fullmatch(r"BBS[._]#(\d+)_\d+[._](READ|OPTIONS)", name)):
            continue
        board = int(mark[1])
        if board not in kept:
            continue
        if mark[2] == "OPTIONS":
            if "Subscribed~0" in value:
                left.add(board)
        else:
            marks[board] |= set(value.split()) & set(world[board]["a"].get("POSTS", "").split())
    if marks or left:
        put("reader", holder=person(f"#{holder['n']}"), account=holder["parent"] == ACCOUNTS,
            read={str(b): sorted(ids, key=order) for b, ids in marks.items() if ids}, left=sorted(left))

for bucket in sorted((o for o in world.values() if o["parent"] == BUCKETS and not o["gone"]), key=lambda o: o["n"]):
    put("bucket", number=bucket["n"], name=bucket["name"], about=text(bucket["a"].get(DESCRIPTION, "")))

for ticket in sorted(tickets, key=lambda o: int(o["name"])):
    a = ticket["a"]
    events = []
    for name in sorted((n for n in a if n.startswith("EV.")), key=lambda n: int(n[3:])):
        kind, who, called, when, words = a[name].split("|", 4)
        events.append({"kind": kind, "by": person(who), "name": called, "at": int(when), "text": text(words),
                       "tag": a.get("TAGS." + name[3:], "")})
    count["events"] += len(events)
    read = {n[9:]: int(v) for n, v in a.items() if n.startswith("CHECKED_#") and v.isdigit()}
    count["ticket read marks"] += len(read)
    put("ticket", id=int(ticket["name"]),
        bucket=int(re.match(r"#(\d+)", a["BUCKET"])[1]), title=a["TITLE"], owner=person(a["OWNER"]), status=a["STATUS"],
        due=int(a["DUE"]), at=int(a["LAST_CREATE"]), text=text(a[DESCRIPTION]), handlers=people(a.get("HANDLERS", "")),
        helpers=people(a.get("HELPERS", "")), events=events,
        read=[{**person(f"#{n}"), "at": when} for n, when in read.items() if int(n) in world])

out.close()
print(", ".join(f"{name}: {number}" for name, number in count.items()))
