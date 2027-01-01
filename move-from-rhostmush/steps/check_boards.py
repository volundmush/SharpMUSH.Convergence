"""Compares every post, reply and ticket of boards.jsonl.gz with what the world holds. Prints counts, never text.

    python3 check_boards.py <boards.jsonl.gz> <listing>
The listing comes from: ConvergenceMove list <world> <listing>. It holds private text, so delete it afterwards."""
import collections, gzip, html, json, re, sys
src = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]
got = [json.loads(l) for l in open(sys.argv[2])]
CODE = re.compile(r'%+[cCxX](?:<[^>]*>|0[xX][0-9a-fA-F]{1,2}|[a-np-zA-Z])|%[fF](?:<[^>]*>|.)')
CHAR = re.compile(r'%<u?([0-9a-fA-F]+)>')
def char(m):
    w = m.group(0); return chr(int(m.group(1), 16)) if w[2] == 'u' else chr(int(m.group(1)))
def plain(s): return ' '.join(CODE.sub('', CHAR.sub(char, s)).split())
def same(a, b): return plain(a) == ' '.join(b.split())
wrong = collections.Counter(); seen = collections.Counter(); where = []
def check(what, ok, key):
    seen[what] += 1
    if not ok: wrong[what] += 1; where.append((what, key))
posts = collections.defaultdict(list)
boards = {g['at'].split(':')[0]: g for g in got if g['kind'] == 'board' and 'KEY' in g['values']}
for g in got:
    v = g['values']
    if g['kind'] == 'board' and 'SEQ' in v: posts[(g['place'].split(':')[0], v['AT'], v['TITLE'])].append(g)
bysrc = {d['number']: d for d in src if d['kind'] == 'board'}
# The boards step makes them in the order of the source. Three factions have a board with the same name.
made = sorted(boards, key=lambda k: int(boards[k]['values']['KEY']))
at = dict(zip(bysrc, made))
check('boards', [boards[k]['name'] for k in made] == [d['name'] for d in bysrc.values()], len(made))
check('boards at the top', all(boards[k]['values']['UP'].split(':')[0] not in boards for k in made), len(made))
own = {}
for d in src:
    if d['kind'] == 'post':
        t = ' '.join(plain(d['title']).split()) or 'Untitled post'
        m = [g for (b, a, ti), held in posts.items() if b == at[d['board']] and a == str(d['at']) and ' '.join(ti.split()) == t for g in held]
        if len(m) > 1: m = [g for g in m if same(d['text'], g['values'].get('TEXT', ''))]
        check('post found', len(m) == 1, d['id'])
        if len(m) != 1: continue
        g = own[(d['board'], d['id'])] = m[0]; v = g['values']
        check('post text', same(d['text'], v.get('TEXT', '')), (d['board'], d['id']))
        check('post author', v['NAME'] == (d['name'] if d['by'] else 'Unknown'), (d['board'], d['id']))
        check('post made', g['made'] // 1000 == d['at'], (d['board'], d['id']))
    elif d['kind'] == 'reply':
        v = own[(d['board'], d['id'].split('.')[0])]['values']
        m = [c for c in v['THREAD'].split() if v[f'C`{c}'] == str(d['at']) and same(d['text'], v.get(f'C`{c}`TEXT', '')) and v[f'C`{c}`NAME'] == (d['name'] if d['by'] else 'Unknown')]
        check('reply', len(m) == 1, (d['board'], d['id']))
total = sum(map(len, posts.values())); check('no extra posts', total == len(own) == len({g['at'] for g in own.values()}), (total, len(own)))
jobs = {g['values']['JOB`NUM']: g['values'] for g in got if g['kind'] == 'job' and 'JOB`NUM' in g['values']}
for d in src:
    if d['kind'] != 'ticket': continue
    v = jobs.get(str(d['id'])); check('ticket found', v is not None, d['id'])
    if not v: continue
    check('ticket title', same(d['title'], v['JOB`TITLE']), d['id'])
    check('ticket date', v['JOB`FILED`AT'] == str(d['at']), d['id'])
    check('ticket text', same(d['text'], v.get('JOB`ENTRY`1`TEXT', '')), d['id'])
    check('ticket status', v.get('JOB`OUTCOME', 'pending') == d['status'].lower(), d['id'])
    check('ticket filer', v['JOB`FILED`BY'].split(':')[-1].startswith(d['owner']['ref'].split(':')[-1]), d['id'])
    check('event count', int(v['JOB`ENTRIES']) == len(d['events']) + 1, d['id'])
    for i, e in enumerate(d['events'], 2):
        words = e['text'] + (f"\n\nTag: {e['tag']}" if e['tag'] else '')
        p = f'JOB`ENTRY`{i}`'
        check('event text', same(words, v.get(p + 'TEXT', '')), (d['id'], i))
        check('event author and date', v[p + 'AT'] == str(e['at']) and v[p + 'BY'].split(':')[-1].startswith(e['by']['ref'].split(':')[-1]), (d['id'], i))
left = sum(bool(re.search(r'%[cCxX<]', t)) for g in got if 'SEQ' in g['values'] and 'KEY' not in g['values'] or 'JOB`NUM' in g['values'] for t in g['values'].values())
print('same', {what: many - wrong[what] for what, many in seen.items()})
print('different', dict(wrong), where[:12] or '')
sys.exit(bool(wrong))
