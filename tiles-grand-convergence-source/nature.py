"""Plants, rocks and hills that several sets share, in the colours each asks for."""
from kit import *
def oaks(base, trunk='6e4e38', n=3, w=40, h=48, seed=1, **k): return sheet([sway(tree(w, h, leaves(b), Mat(trunk), seed + i, **k)) for i, b in enumerate((base if isinstance(base, list) else [base] * n))])
def pines(base, trunk='5e4434', n=3, w=32, h=54, seed=1, **k): return sheet([sway(pine(w, h, leaves(base), Mat(trunk), seed + i, **k), 1.) for i in range(n)])
def bush(base, w=24, h=20, seed=1): L = leaves(base, .07, 2); return sheet([draw(w, h, [Ball((x, -4 + y, 5), (r_, 4, 4.6), L) for x, y, r_ in ((-6, -1, 5), (6, 0, 5), (0, 2, 5.4))] + [Ball((x, -5, 10), (r_, 4, 4), L) for x, r_ in ((-3, 5), (3.4, 4.4))], seed)])
def snowy(base, line, snow='eef4fa', dots=.08):
    """Rock with snow above a height, its edge ragged."""
    from finer import facets
    return Mat(base, facets(7, 2.1, line or None, Mat(snow, dark=.55, light=1.06)))
def peaks(base, line=40, w=76, h=78, n=3, seed=1, dots=.08, k=9):
    m = snowy(base, line, dots=dots); return sheet([draw(w, h, [rock(-2, -20, w * .36, h * .74, m, seed + i * 9, k), rock(-w * .26, -12, w * .22, h * .42, m, seed + i * 9 + 1, k), rock(w * .27, -11, w * .20, h * (.36 + .05 * i), m, seed + i * 9 + 2, k)], seed + i) for i in range(n)])
def crags(base, line=99, w=40, h=42, n=3, seed=30, dots=.08):
    m = snowy(base, line, dots=dots); return sheet([draw(w, h, [rock(-2, -9, w * .36, h * .74, m, seed + i * 5, 9), rock(w * .24, -6, w * .2, h * .40, m, seed + i * 5 + 1, 8)], seed + i) for i in range(n)])
def hills(base, w=60, h=30, n=3, seed=1):
    from finer import turf; m = turf(base, light=1.2); return sheet([draw(w, h, [Above(Ball((-7 + 5 * i, -12, -2), (21, 10, 17 - i), m)), Above(Ball((13 - 13 * i, -9, -2), (14, 8, 11), m))], seed + i, amb=.5) for i in range(n)])
def boulders(base, w=28, h=20, n=3, seed=50, dots=.1):
    from finer import facets; m = Mat(base, facets(5, 1.2)); return sheet([draw(w, h, [rock(-3, -6, 9, 12 + i, m, seed + i * 3, 8), rock(7, -4, 5, 6, m, seed + 1 + i * 3, 7)], i) for i in range(n)])
def land(s, water_='356f92', sand='d8c290', grass_='6b9e4c', wood='4f7f40', stone='8f8a80', tree_=None, seed=1, foam_=('cfe6ec', '7fb2c4'), snow=38, bank=None, trunk='6e4e38', kind='oak', hill=None, bushes=None):
    """The ground and plants of open country; common() is its half of the set's description."""
    s.add('water', water(water_, seed)); s.add('deep', water(water_, seed + 1, deep=.9, count=40)); s.add('foam', foam(foam_[0], seed + 2, second=foam_[1])); s.add('sand', dunes(sand, seed + 3, waves=6, size=.3))
    s.add('grass', grass(grass_, seed + 4)); s.add('forest', grass(wood, seed + 5, low=1.9)); s.add('rock', dirt(stone, seed + 6, stones=120, contrast=(.5, 1.2)))
    b = ramp(bank or '8a6e4a', 7, .4, 1.1); q = lambda R, *i: ['%02x%02x%02x' % tuple(int(v) for v in R[k]) for k in i]
    s.add('bank', edge(q(b, 5, 4, 3, 2, 1), seed + 7)); s.add('bank-sand', edge(q(ramp(sand, 7, .5), 4, 3, 2), seed + 8)); s.add('cliff', face(stone, 24, seed + 9))
    s.add('rim-grass', edge(q(ramp(grass_, 7, .5, 1.24), 6), seed + 10)); s.add('rim-forest', edge(q(ramp(wood, 7, .5, 1.24), 1, 2), seed + 11, ragged=2))
    t = tree_ or grass_; t = t if isinstance(t, list) else [t] * 3
    s.add('trees', oaks(t, trunk, seed=seed + 2) if kind == 'oak' else pines(t[0], trunk, seed=seed)); s.add('bush', bush(bushes or t[0])); s.add('hills', hills(hill or grass_)); s.add('peaks', peaks(stone, snow, seed=seed)); s.add('crags', crags(stone, seed=seed + 40)); s.add('boulders', boulders(stone))
def common(grass_=('grass', 'plains', 'plain', 'field', 'grassland', 'meadow'), wood=('forest', 'wood', 'woods'), sand=('sand', 'beach', 'shore', 'desert'), water_=('water', 'river', 'lake', 'sea', 'ocean', 'stream'), extra='', between='true', trees=.05, wet=True, stones=.02):
    j = lambda t: '[' + ', '.join(t) + ']'
    return f"""  - {{ id: water, types: {j(water_)}, tiles: water, texture: true, frames: 4, liquid: true, deep: deep, foam: foam }}
  - {{ id: sand, types: {j(sand)}, tiles: sand, texture: true, bank: bank-sand }}
  - id: grass
    types: {j(grass_)}
    tiles: grass
    texture: true
    bank: bank
    rim: rim-grass
    cover:
      - {{ file: bush, chance: 0.05, stray: 8 }}
      - {{ file: trees, variants: 3, frames: 4, chance: {trees}, shadow: 11, stray: 6 }}
      - {{ file: boulders, variants: 3, chance: {stones}, shadow: 8, stray: 6 }}
  - {{ id: hills, types: [hill, hills, highland], on: grass, cover: [ {{ file: hills, variants: 3, chance: 0.8, stray: 6, soft: 30 }} ] }}
  - id: forest
    types: {j(wood)}
    tiles: forest
    texture: true
    bank: bank
    rim: rim-forest
    cover: [ {{ file: trees, variants: 3, frames: 4, shadow: 11, between: {between}, stray: 3 }} ]
{extra}  - id: rock
    types: [mountain, mountains, rock, peak]
    tiles: rock
    texture: true
    cliff: cliff
    cover:
      - {{ file: peaks, variants: 3, shadow: 26, group: true, soft: 25 }}
      - {{ file: crags, variants: 3, shadow: 12, between: true, soft: 25 }}
"""
def one(id_, types, on, file, **k):
    """A ground that is another's with one picture on each place."""
    b = ', '.join(f'{a}: {v}' for a, v in k.items()); return f"  - {{ id: {id_}, types: [{types}], on: {on}, cover: [ {{ file: {file}{', ' + b if b else ''} }} ] }}\n"
OTHER = "  - { id: otherworld, name: Otherworld, grade: { saturation: -62, brightness: -30, hue: 24, contrast: 12 }, light: { mist: 25, blur: 30 } }\n"
NIGHT = "  - { id: night, name: Night, colours: windows, night: true, light: { glow: 55, mist: 10, blur: 35 } }\n"
def windowed(base, tex, px, pz, w, h, z0, z1, x0, door=None, lit=.5, frame=None, seed=0, sill=None): return Mat(base, panes(px, pz, w, h, z0, z1, glass(), frame, lit, x0, tex, door, seed, sill))

def town(id_, types, file, small=None, on='grass', **k):
    """A landmark: large over two by two places, and smaller on one."""
    b = ', '.join(f'{a}: {v}' for a, v in k.items()); one_ = f"  - {{ id: {id_}, types: [{types}], on: {on}, cover: [ {{ file: {file}, landmark: true, shadow: 40{', ' + b if b else ''} }}, {{ file: {small or file}, shadow: 18{', ' + b if b else ''} }} ] }}\n"; return one_
