"""Writes the grand-convergence package: the layered map, the game's own rooms on it and the game's own exits between them.
python3 convergence.py <folder with the rooms' yaml files> <folder of the package>"""
import json, sys, re, yaml
from regions import REGION
ROOMS, OUT = sys.argv[1:3]; land = json.load(open('land.json')); W, LOW = 128, land[0]['bottom']
J = lambda **k: json.dumps(k, separators=(',', ':'))
def block(s, n): return '|-\n' + '\n'.join((' ' * n + l) if l else '' for l in s.split('\n'))
class Obj:
    def __init__(s, ref, type_, name, comment=None, **k): s.ref, s.type, s.name, s.k, s.a, s.c = ref, type_, name, k, [], comment
    def set(s, name, v, flags=None, comment=None): s.a.append((name, v, flags, comment)); return s
    def yaml(s):
        o = ''.join(f'  # {l}\n' for l in (s.c or '').split('\n') if l) + f'  - ref: {s.ref}\n    type: {s.type}\n    name: {json.dumps(s.name)}\n' + ''.join(f'    {k}: {v}\n' for k, v in s.k.items())
        if s.a:
            o += '    attributes:\n'
            for n, v, f, c in s.a: o += (f'      # {c}\n' if c else '') + (f'      {n}:\n        value: {block(v, 10)}\n        flags: [{f}]\n' if f else f'      {n}: {block(v, 8)}\n')
        return o
# ---- the game's rooms
room = {}
for f in ('bin-agal', 'drasin', 'delerath', 'everendel', 'lost'):
    for k, v in yaml.safe_load(open(f'{ROOMS}/{f}.yaml')).items(): assert k not in room, k; room[k] = v
room = {k: v for k, v in room.items() if v.get('desc')}
at = {k: (x, y, o['z']) for o in land for x, y, k in o['sites'] if k in room}; assert set(at) == set(room), set(room) ^ set(at)
def plain(s): return re.sub(r'([\\%\[\]{};])', r'\\\1', re.sub(r'[ \t]+', ' ', s.strip())).replace('\n\n', '%r%r').replace('\n', '%r')
short = lambda n: n.split(' - ', 1)[-1]
LEVEL = ['Under the Third Shell', 'Third Shell', 'Second Shell', 'First Shell', 'Gapspace']; SET = ['depths', 'third-shell', 'second-shell', 'outer-shell', 'outer-shell']
world = Obj('world', 'room', 'Grand Convergence', "The map. Nobody enters it: it is a room so that World grid can give it the exits people walk by.", flags='[floating]')
world.set('DESCRIBE', 'A map of Grand Convergence, from the ground under the Third Shell up to Gapspace.').set('MAP`KIND', 'coordinates').set('MAP`TILES', 'tiles-grand-convergence/second-shell').set('MAP`SEED', '17', comment='Where single trees and houses stand. Another number moves them; the land stays.')
world.set('MAP`LEVEL', '2', comment='The level the map opens at, then the name and the tile set of each level.')
for z in range(5): world.set(f'MAP`LEVEL`{z}', LEVEL[z]); world.set(f'MAP`LEVEL`{z}`TILES', 'tiles-grand-convergence/' + SET[z])
E = dict(SKY=J(kind='backdrop', name='Behind the Plates', top='#241c46', bottom='#54458c'),
 SHIPS=J(kind='sky', name='Airships', sprite='ship', count=6, levels='2:3'), DRAKES=J(kind='sky', name='Drakes', sprite='drake', count=4, levels=3), CARS=J(kind='sky', name='Flying cars', sprite='pod', count=9, levels=2), RAVENS=J(kind='sky', name='Ravens', sprite='raven', count=7, levels=1), SPARKS=J(kind='sky', name='Crimson sparks', sprite='spark', count=26, levels=0),
 TEARS=J(kind='rain', name='Rain on Thousand Tears Lake', on=['lake', 'boat', 'jetty', 'dock-house'], strength=55, wind=5, levels=1), STORM=J(kind='sand', name='Sand over the Skorch', on=['desert', 'dune-hills', 'track', 'gigapede'], strength=26, wind=45, levels=1), NIGHT=J(kind='dark', name='Night in Charnel', on=['gloom-street', 'gothic-tower', 'red-lamp'], colour='#1a1030', strength=30, levels=1),
 EMBERS=J(kind='embers', name='Embers over Delerath', on=['molten', 'molten-falls', 'foundry', 'forgeworks'], strength=40, wind=10, levels=1), MIST=J(kind='fog', name='Mist on the Red Marsh', on='mire', colour='#c8b8d0', strength=28, drift=14, levels=3), SMOKE=J(kind='embers', name='Embers on the Hotline', on=['burnt-ground', 'emberpelt-house'], strength=22, wind=15, levels=3), MOTES=J(kind='motes', name='Motes over Everendel', on=['park', 'orchard'], strength=35, levels=2))
E['GLOOM'] = J(kind='night', name='Little light below', strength=45, levels=0); E['WORLD-MAP'] = 'none'
for i, (n, v) in enumerate(E.items()): world.set(f'MAP`EFFECT`{n}', v, comment='What lies past the edge, flies, drifts and glows.' if not i else None)
types = sorted({t for o in land for r in o['grid'] for t in r} - {'none'})
LABEL = {'=': 0, 'anos': '', 'badwater': 'The Sheaf', 'badwater-falls': 'Falls of badwater', 'falls': 'Falls', 'blight': 'Withered ground', 'boat': 'Boat', 'burnt-ground': 'Burnt ground', 'chemworks': 'Chemworks', 'city-hive': 'City-Hive', 'core': 'The Core', 'command': 'Spireguard command', 'craft-house': 'Workshop', 'dead-sector': 'Dead Sector ground', 'deco-house': 'House of glass and scrap', 'dormant-spire': 'The dark Spire', 'farm-stand': "Farmer's Market", 'folktail-home': 'Folktail home', 'emberpelt-house': 'Emberpelt house', 'gantry': 'Iron gantry', 'gloom-street': 'Black stone street', 'gmi-ring': 'The Grand Market Initiative', 'gobos-forum': 'Forum of Gobos', 'gothic-tower': 'Black iron tower', 'grendith-cross': 'Grendith Cross', 'haze': 'Haze', 'homestead': 'Homestead', 'laketown': 'Laketown', 'lab-floor': 'Istamnir floor', 'mast': 'Airship mast', 'midnight-sun': 'The Midnight Sun', 'mint': 'The Mint', 'neon-street': 'Street', 'neon-tower': 'Tower', 'neutral-ground': 'Neutral Ground', 'four-winds': 'Four Winds', 'hellpit': 'The Hellpit', 'occupation-zone': 'Grid Occupation Zone', 'old-street': 'Street', 'old-town': 'Old street', 'pillar-of-freedom': 'Pillar of Freedom', 'rail': 'Railway', 'ring-spire': 'The sandstone ring', 'snarl': 'The Snarl', 'span': 'Steel deck', 'spire': 'Spire', 'spire-foot': 'Foot of the Spire', 'spireway': 'Spireway', 'tree-of-regrets': 'Aithreachas', 'visitors-center': "Visitor's Center", 'wasteland': 'Broken ground', 'white-court': 'White paving', 'wizard-tower': "Wizard's tower", 'shards': 'Spikes of rock', 'research-centre': 'Research Centre', 'siphon-complex': 'Siphon Complex', 'godgraves': 'The Godgraves', 'blank-memorial': 'The Blank Memorial', 'academy': 'Academy of Domestic Arts', 'track': 'Track', 'council': 'Council Building', 'race-track': 'The Golden Road', 'plating': 'Metal plating', 'plaza': 'Paving', 'oubliette': 'The Oubliette', 'courthouse': 'Grand Courthouse', 'lantern-stage': 'The Lantern Stage', 'stage': 'Grand Stage', 'metal-corn': 'Metal stalks', 'mecha-base': 'Mecha base', 'mire': 'Red mire', 'grass': 'Grass'}
KIND = [('blue', '~', 'lake pool spirit-river falls boat dock-house jetty boardwalk'), ('brown', '~', 'badwater badwater-falls waterwheel'), ('red', '~', 'molten molten-falls'), ('violet', "'", 'haze black-pool spireway'), ('green', 'f', 'forest jungle orchard'), ('red', 'f', 'red-forest'), ('grey', 'f', 'silverwood metal-corn'), ('green', ',', 'grass meadow park terrace-garden hills'), ('red', ',', 'red-grass mire'), ('yellow', '=', 'farm'), ('yellow', '.', 'desert godgrave-field track sandstone'), ('yellow', 'n', 'dune-hills'), ('grey', '^', 'mountain rock shards'), ('brown', '.', 'burnt-ground blight wasteland husk'),
 ('grey', '+', 'road path rail span gantry arch-bridge catwalk'), ('grey', '_', 'plaza white-court old-street old-town neon-street gloom-street terrace-stone foundry-floor lab-floor plating dead-street dead-sector'), ('grey', '!', 'lamp lamp-street red-lamp borderstone')]
look = {t: (tone, ch) for tone, ch, ts in KIND for t in ts.split()}
SHUT = {'lake': 'The water is too deep to wade.', 'boat': 'The water is too deep to wade.', 'pool': 'The water is too deep to wade.', 'spirit-river': 'The river is too strong to cross here.', 'badwater': 'You would not want that on your skin.', 'molten': 'The metal there is white hot.', 'black-pool': 'The black water eats whatever touches it.', 'haze': 'There is nothing there to stand on.', 'mountain': 'The rock is too steep to climb.', 'falls': 'The water goes over the edge there.', 'molten-falls': 'The metal goes over the edge there.', 'badwater-falls': 'The river goes over the edge there.'}
for i, t in enumerate(types):
    tone, ch = look.get(t, ('orange', '#' if len({k for o in land for *_, k in o['sites']}) and t in ('spire', 'dormant-spire', 'ring-spire', 'spire-foot') else 'h')); u = f'MAP`LEGEND`{t.upper()}`'
    world.set(u + 'LABEL', LABEL.get(t) or t.replace('-', ' ').capitalize(), comment='The legend: what each kind of land is called, its colour and letter for text clients, and what stops a walker.' if not i else None); world.set(u + 'TONE', tone); world.set(u + 'CHAR', ch)
    if t in SHUT: world.set(u + 'LOCK', '#FALSE'); world.set(u + 'FAILURE', SHUT[t])
for k, (x, y, z) in at.items(): t = land[z]['grid'][y + x // 2][x]; assert t not in SHUT, (k, t)
world.set('LORE', "What the land between the game's rooms is like: one branch per level, one letter per region, as REGION spells them.")
for o in land:
    keys = sorted({t for r in o['region'] for t in r if t}); let = dict(zip(keys, 'abcdefghijklmnopqrstuvwxyz')); world.set(f'LORE`{o["z"]}', LEVEL[o['z']])
    for k in keys: world.set(f'LORE`{o["z"]}`{let[k].upper()}', '\n\n'.join(REGION[k][1:]))
    g = o['region']; o['letters'] = ''.join(let.get(g[y + x // 2][x], '.') if 0 <= y + x // 2 < len(g) else '.' for y in range(LOW, LOW + 128) for x in range(W))
world.set('REGION', 'Which region each place is in: a letter for each, from the south-west corner, row by row.')
for o in land: world.set(f'REGION`{o["z"]}', o['letters'])
lift = [f'{x}_{y}_{z}' for k in ('ever_spire', 'drasin_spire', 'lost_spire') for x, y, _ in [at[k]] for z in (1, 2, 3) if (x, y, z) not in at.values()]
world.set('LIFT', ' '.join(lift), comment="Where people ride a Spire but the Spire's own room is on another level.")
world.set('LIFT`TEXT', room['ever_spire']['desc'].strip() + '\n\nUp and down lead along the Spire to the other Shells.')
world.set('LAND', 'The land as it was drawn, one leaf per level, as @world/paint/rows takes it.')
for o in land: world.set(f'LAND`{o["z"]}', o['rows'])
name = {}
for (x, y), n in {(at[k][0], at[k][1]): room[k]['name'] for k in ('bin_spire', 'ever_spire', 'drasin_spire', 'dele_spire', 'lost_spire')}.items():
    for z in range(4): name.setdefault((x, y, z), n if z else 'Foot of the ' + n)
for o in land:
    for x, y, n in o['names']: name.setdefault((x, y, o['z']), n)
dx, dy, _ = at['dele_spire']; name[(dx, dy, 0)] = 'Midnight Sun'
world.set('NAMES', '|'.join(f'{x},{y},{z}={n}' for (x, y, z), n in name.items() if (x, y, z) not in at.values()), comment='Named places: <x>,<y>,<level>=<name>, with | between.')
world.set('PLACED', '|'.join(f'{x},{y},{z}={{{{{k}}}}}' for k, (x, y, z) in at.items()), comment="Where the game's rooms stand: <x>,<y>,<level>=<room>, with | between.")
wall = {o['z']: o['over'] for o in land if o['over']}
world.set('OVER', 'Places with a Shell right over them, one leaf per level: nobody climbs from one to the next without a Spire.')
for z, runs in wall.items():
    out = []
    for r in runs: a, b = r.split(':'); out.append(f'{a},{z}:{b}')
    world.set(f'OVER`{z}', ' '.join(out))
world.set('AINSTALL', f"@world/create me=hex; &MAP`CELLPARENT me={{{{ground}}}}; @dolist/inline lnum(0,4)=@world/paint/rows me/0,{LOW + 127},##=v(LAND`##); @dolist/inline [v(OVER`0)] [v(OVER`1)] [v(OVER`2)] [v(OVER`3)]=@world/wall me/##/u=wall,Only the Spires lead from one Shell to the next.; @dolist/inline/delimit | [v(NAMES)]=@world/place me/[first(##,=)]=[rest(##,=)]; @dolist/inline/delimit | [u(PLACED)]=@world/room me/[first(##,=)]=[rest(##,=)]; @force me=+map/exits [num(me)]", 'cmdsyntax', 'Once, after the install. An update leaves the land alone, because a game may have painted over it.')
ground = Obj('ground', 'thing', 'Grand Convergence Ground', "The parent of every room the map lends: World grid's, with a description for the region and the land.", parent='"{{world-grid/cell_parent}}"', location='"{{world}}"', flags='[no_command]')
ground.set('DESCRIBE', '[setq(map,zone(me),x,worldplace(me,x),y,worldplace(me,y),z,worldplace(me,z))][if(member(get(%q<map>/LIFT),%q<x>_%q<y>_%q<z>),get(%q<map>/LIFT`TEXT),u(me/LORE)%r%r[worldcell(%q<map>,%q<x>,%q<y>,%q<z>,label)].)]')
ground.set('LORE', f'[setq(at,add(mul(sub(%q<y>,{LOW}),128),%q<x>))][get(%q<map>/LORE`%q<z>`[mid(get(%q<map>/REGION`%q<z>),%q<at>,1)])]', comment='The words for the region this place is in.')
rooms, exits = [], []; byname = {v['name']: k for k, v in room.items()}; left = []
for k, v in room.items():
    rooms.append(Obj(k, 'room', v['name'], parent='"{{home}}"').set('DESCRIBE', plain(v['desc'])))
    for i, (alias, n, to) in enumerate(v['exits']):
        if to not in byname: left.append((v['name'], n, to)); continue
        ref = f'{k}_{re.sub("[^a-z0-9]", "", n.lower())}'; exits.append(Obj(ref + ('_' + alias.lower() if any(e.ref == ref for e in exits) else ''), 'exit', ';'.join(dict.fromkeys([n] + ([alias] if alias.lower() != n.lower() else []))), location=f'"{{{{{k}}}}}"', destination=f'"{{{{{byname[to]}}}}}"'))
home = Obj('home', 'thing', 'Grand Convergence Room', "The parent of the game's own rooms. They are city streets to a tile set.", location='"{{world}}"', flags='[no_command]').set('ENVIRONMENT', 'city')
seen = [e.ref for e in exits]; assert len(seen) == len(set(seen)), [s for s in seen if seen.count(s) > 1]
s = open('head.yaml').read() + 'objects:\n' + '\n'.join(o.yaml() for o in [world, ground, home, *rooms, *exits]); open(f'{OUT}/package.yaml', 'w').write(s); yaml.safe_load(s)
print(len(rooms), 'rooms', len(exits), 'exits', len(s), 'bytes; types', len(types)); print('left out:', *(' > '.join(l) for l in left if not re.search(' - |Bleach|Shattered', l[2]) or l[2].startswith(('Anos', 'Bin', 'Istamnir'))), sep='\n  ')
print('largest', sorted(((len(v), n) for n, v, *_ in world.a), reverse=True)[:4])
