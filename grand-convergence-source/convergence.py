"""Writes two packages: grand-convergence, the layered map that puts the game's rooms on their places by name, and
grand-convergence-rooms, copies of those rooms and the exits between them for a server that isn't the game.
python3 convergence.py <folder with the rooms' yaml files> <folder of the map> <folder of the rooms>"""
import json, sys, re, yaml
ROOMS, OUT, COPIES = sys.argv[1:4]; land = json.load(open('land.json')); LOW = land[0]['bottom']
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
world = Obj('map', 'thing', 'Grand Convergence', "The map. It has no exits and is not a room, so nobody can walk on the painted land: people go from room to room by the rooms' own exits. No painted place has a name, because the portal makes a button of every named place. It needs staff reach to put the game's rooms on itself.", flags='[no_command]', privilege='admin')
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
SHUT = 'You cannot walk across this map. The rooms on it have exits of their own.'
for i, t in enumerate(types):
    tone, ch = look.get(t, ('orange', '#' if len({k for o in land for *_, k in o['sites']}) and t in ('spire', 'dormant-spire', 'ring-spire', 'spire-foot') else 'h')); u = f'MAP`LEGEND`{t.upper()}`'
    world.set(u + 'LABEL', LABEL.get(t) or t.replace('-', ' ').capitalize(), comment='The legend: what each kind of land is called, its colour and letter for text clients, and why nobody can enter it. CLOSED also keeps the portal from offering staff a Go there button.' if not i else None); world.set(u + 'TONE', tone); world.set(u + 'CHAR', ch); world.set(u + 'CLOSED', SHUT)
world.set('LAND', 'The land as it was drawn, one leaf per level, as @world/paint/rows takes it.')
for o in land: world.set(f'LAND`{o["z"]}', o['rows'])
assert not [v['name'] for v in room.values() if re.search(r'[|=,\[\]{};%\\]', v['name'])]
world.set('ROOMS', '|'.join(f'{x},{y},{z}={room[k]["name"]}' for k, (x, y, z) in at.items()), comment="Where the game's rooms stand: <x>,<y>,<level>=<name of the room>, with | between.")
world.set('ROOMS`FIND', '[setq(gc_found,matchall(%q<gc_names>,%0,|))][if(eq(words(%q<gc_found>),1),elements(%q<gc_refs>,%q<gc_found>))]', comment='%0 a name: the one room called that, or nothing when no room or more than one is.')
world.set('ROOMS`PLACE', 'think setqm(gc_missing,,gc_refs,squish(iter(lsearch(all,type,room),if(strmatch(worldplace(%i0,permanent),0),,num(%i0))))); think setq(gc_names,iter(%q<gc_refs>,name(%i0),,|)); @dolist/inline/delimit | [v(ROOMS)]=@include me/ROOMS`PUT=##; @pemit %#=if(strlen(%q<gc_missing>),notice(MAP,These are not on the map%, because no room or more than one has the name: [edit(%q<gc_missing>,|,%,%b)]. Place them with @world/room.,warn),notice(MAP,Every room of the game is on the map.,ok))', 'cmdsyntax', "Puts each room on its place, and tells you which it could not. Run it again for rooms made or renamed later: @trigger/inline <map>/ROOMS`PLACE")
world.set('ROOMS`PUT', "think setqm(gc_at,first(%0,=),gc_room,u(me/ROOMS`FIND,rest(%0,=))); think setq(gc_zones,lzone(%q<gc_room>)); @if strlen(%q<gc_room>)={@world/room me/%q<gc_at>=%q<gc_room>; @dolist/inline remove(%q<gc_zones>,num(me))=@chzone/add/preserve %q<gc_room>=##},{think setq(gc_missing,trim(%q<gc_missing>|[rest(%0,=)],|))}", 'cmdsyntax', "%0 one entry of ROOMS. The map becomes the room's first zone, and the zones it was in follow.")
world.set('AINSTALL', f"@world/create me=hex; @dolist/inline lnum(0,4)=@world/paint/rows me/0,{LOW + 127},##=v(LAND`##); @include me/ROOMS`PLACE", 'cmdsyntax', 'Once, after the install. An update leaves the land alone, because a game may have painted over it.')
rooms, exits = [], []; byname = {v['name']: k for k, v in room.items()}; left = []
for k, v in room.items():
    rooms.append(Obj(k, 'room', v['name']).set('DESCRIBE', plain(v['desc'])))
    for i, (alias, n, to) in enumerate(v['exits']):
        if to not in byname: left.append((v['name'], n, to)); continue
        ref = f'{k}_{re.sub("[^a-z0-9]", "", n.lower())}'; exits.append(Obj(ref + ('_' + alias.lower() if any(e.ref == ref for e in exits) else ''), 'exit', ';'.join(dict.fromkeys([n] + ([alias] if alias.lower() != n.lower() else []))), location=f'"{{{{{k}}}}}"', destination=f'"{{{{{byname[to]}}}}}"'))
seen = [e.ref for e in exits]; assert len(seen) == len(set(seen)), [s for s in seen if seen.count(s) > 1]
def write(head, folder, objects): s = open(head).read() + 'objects:\n' + '\n'.join(o.yaml() for o in objects); open(f'{folder}/package.yaml', 'w').write(s); yaml.safe_load(s); return s
s = write('head.yaml', OUT, [world]); write('rooms-head.yaml', COPIES, [*rooms, *exits])
print(len(rooms), 'rooms', len(exits), 'exits', len(s), 'bytes; types', len(types)); print('left out:', *(' > '.join(l) for l in left if not re.search(' - |Bleach|Shattered', l[2]) or l[2].startswith(('Anos', 'Bin', 'Istamnir'))), sep='\n  ')
print('largest', sorted(((len(v), n) for n, v, *_ in world.a), reverse=True)[:4])
