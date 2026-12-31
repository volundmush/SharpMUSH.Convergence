"""The buildings and the marsh every age has, each in its own materials: library, barracks, stable, prison, mill, camp, ruins and wet ground."""
from flora import *
from agekit import Above2
G = glass()
class Look:
    """What an age builds with. kind is how its roofs are shaped: gable, hip, dome or flat."""
    def __init__(s, wall, roofs, *, trim, stone, wood, dark, kind='gable', cloth=('e8cc98', 'd87850', '50a09c'), leaf='6cb04c', old='b0a69c', wet=('5c8c4c', '4c7c78'), reed='a4a44c', tip='7a4c34', sail='fbf4e0', fire='f8a040', crops=None, earth='b88a5c', has=()):
        s.wall, s.roofs, s.trim, s.stone, s.wood, s.dark, s.kind, s.cloth, s.leaf, s.old, s.wet, s.reed, s.tip, s.sail, s.fire, s.crops, s.earth, s.has = wall, roofs, trim, stone, wood, dark, kind, cloth, leaf, old, wet, reed, tip, sail, fire, crops, earth, has
    def roof(s, x, y, w, d, z, h, m, along='x'):
        if s.kind == 'dome': return Above2(Ball((x, y, z), (w / 2, d / 2, h * 1.25), m), z)
        if s.kind == 'gable': return gable(x, y, w, d, z, h, m, s.wall, along)
        return hip(x, y, w, d, z, h if s.kind == 'hip' else 2.4, m, run=None if s.kind == 'hip' else 2)
def library(k, w=54, h=66):
    """A reading hall with tall windows and columns, and a round lantern room on its roof."""
    W = k.wall.with_(spots(k.wall.tex, *((x - 1.9, x + 1.9, 6, 17, G[1]) for x in (-17, -10, 10, 17)))); a = [box(0, -11, 46, 21, 0, 3, k.stone), box(0, -12, 42, 16, 3, 22, W), box(0, -12, 45, 19, 21, 23.6, k.trim), k.roof(0, -12, 45, 19, 23, 8, k.roofs[0])]
    a += [prism(0, -12, 7.6, 24, 38, k.wall.with_(panes(6, 11, 3, 7, 28, 38, G, None, .9, -2)), 14), prism(0, -12, 8.6, 37, 39, k.trim, 14), Above2(Ball((0, -12, 39), (8, 8, 8), k.roofs[-1]), 39), prism(0, -12, 1.4, 46, 51, k.trim, 8)]
    return draw(w, h, a + [prism(x, -2.6, 1.5, 3, 19, k.trim, 10) for x in (-6, -2.4, 2.4, 6)] + [box(0, -3, 16, 5, 18.6, 21, k.trim), box(0, -3.6, 5, 1, 3, 13, k.dark), box(0, 1, 12, 3, 0, 1.6, k.stone)], 1)
def barracks(k, w=54, h=52):
    """A long house for a guard: two doors, a row of small windows, shields between them and a flag."""
    W = k.wall.with_(spots(k.wall.tex, *((x - 1.4, x + 1.4, 8, 12, G[1]) for x in (-19, -3.4, 3.4, 19)))); a = [box(0, -10, 46, 14, 0, 15, W), box(0, -10, 47, 15, 0, 3.4, k.stone), k.roof(0, -10, 50, 19, 14, 11, k.roofs[0])]
    a += [box(x, -2.6, 6, 1, 0, 9.6, k.dark) for x in (-11, 11)] + [Ball((x, -2.6, 6.4), (2.2, 1, 2.6), k.roofs[-1]) for x in (-16.4, 0, 16.4)]
    return draw(w, h, a + [beam((-25, -4, 0), (-25, -4, 32), 1.4, k.wood), slab([(-24.5, -4.5), (-13, -4.5), (-13, -3.5), (-24.5, -3.5)], 23, 31, k.roofs[-1])], 2)
def stable(k, w=54, h=46):
    """An open-fronted row of stalls with half doors, and hay in the loft."""
    HAY = Mat('ecc860', speck(.3)); W = k.wall.with_(spots(k.wall.tex, *((x - 4.4, x + 4.4, 0, 12.4, k.dark) for x in (-15, -4.4, 6.2)))); a = [box(-2, -10, 40, 14, 0, 14, W), k.roof(-2, -10, 45, 19, 13, 9, k.roofs[-1 if len(k.roofs) < 3 else 1])]
    a += [box(x, -2.4, 9.4, 1, 0, 5.6, k.wood) for x in (-15, -4.4, 6.2)] + [box(x, -2.4, 1.6, 1.6, 0, 13.6, k.wood) for x in (-20.4, -9.7, .9, 11.6)]
    return draw(w, h, a + [box(14.6, -2.6, 4, 1, 0, 8.6, k.dark)] + [Ball((23, -6, 2), (5.4, 4.4, 5), HAY), Ball((20.4, -3, 1), (3.4, 2.6, 2.6), HAY)], 3)
def prison(k, w=46, h=58):
    """A square stone block with slits for windows and a barred gate, one corner tower."""
    W = k.stone.with_(spots(k.stone.tex, *((x - .9, x + .9, z, z + 4, k.dark) for x in (-12, -7, 8, 13) for z in (9, 18)))); a = [box(0, -11, 34, 18, 0, 26, W), box(0, -11, 36.6, 20.6, 25, 28, k.stone)] + [box(x, y, 3.4, 3, 28, 31, k.stone) for x in (-16, -9.6, -3.2, 3.2, 9.6, 16) for y in (-20, -2)]
    a += [prism(12, -17, 6.4, 26, 40, k.stone.with_(panes(7, 9, 2, 4, 32, 38, G, None, .9, 1, k.stone.tex)), 12), k.roof(12, -17, 16, 14, 40, 7, k.roofs[0])]
    return draw(w, h, a + [box(0, -1.8, 9, 1.4, 0, 13, k.dark)] + [box(x, -1, .9, .8, 0, 12.4, k.trim) for x in (-3, -1, 1, 3)] + [box(0, -1, 8, .8, 6, 7, k.trim)], 4)
def tent(k, i, w=42, h=36):
    """A ridge tent, a round one, or two small ones by a fire."""
    c = [Mat(q, lambda u, v, r, wl: (((u % 6) < 1) * -.9, [])) for q in k.cloth]; m = c[i % 3]
    if i == 0: a = [gable(0, -9, 24, 19, 0, 18, m, m, 'y'), Hull([((0, 1, 0), 1), ((0, -1, 0), 1), ((3, 0, 1), 11), ((-3, 0, 1), 11), ((0, 0, -1), 0)], k.dark), beam((0, 1, 0), (0, 1, 20), 1.3, k.wood)]
    elif i == 1: a = [prism(0, -9, 12, 0, 8, m, 12, r1=11.4), prism(0, -9, 13, 8, 20, c[2], 12, r1=1.4), beam((0, -9, 18), (0, -9, 25), 1.3, k.wood), box(0, 2.4, 5, 2, 0, 7, k.dark)]
    else: a = [gable(-9, -11, 15, 13, 0, 12, c[2], c[2], 'y'), gable(10, -12, 15, 12, 0, 12, c[1], c[1], 'y'), box(-9, -4.4, 3, .8, 0, 7, k.dark), box(10, -5.8, 3, .8, 0, 7, k.dark), beam((-3, -1, 1), (4, -2, 1), 1.8, k.wood), beam((-2, -3, 1), (3, 0, 1), 1.8, k.wood), Ball((.5, -1.4, 4), (2.2, 2, 4), Mat(k.fire, light=1.4))]
    return draw(w, h, a, i)
def windmill(k, f, w=58, h=74):
    """A round mill whose sails turn a quarter in four frames."""
    C = Mat(k.sail, lambda u, v, r, wl: ((((u + v) % 4) < 1) * -1.2, [])); a = [prism(0, -11, 12, 0, 6, k.stone, 14), prism(0, -11, 11, 6, 36, k.wall.with_(spots(k.wall.tex, (-3, 3, 6, 15, k.dark), (-2, 2, 21, 27, G[1]))), 14, r1=8), prism(0, -11, 10.5, 35, 48, k.roofs[0], 14, r1=.6), prism(0, -11, 12, 14, 15.5, k.wood, 14)]
    for j in range(4):
        t = f * np.pi / 8 + .3 + j * np.pi / 2; dx, dz = math.cos(t), math.sin(t)
        a += [beam((0, 0, 37), (25 * dx, 0, 37 + 25 * dz), 1.7, k.wood), Hull([((dx, 0, dz), 25 + 37 * dz), ((-dx, 0, -dz), -6 - 37 * dz), ((-dz, 0, dx), 6.5 + 37 * dx), ((dz, 0, -dx), -.4 - 37 * dx), ((0, 1, 0), .6), ((0, -1, 0), .4)], C)]
    return draw(w, h, a, 1)
def stall(k, i, w=36, h=32):
    """A market stall under a striped awning, with fruit or bottles on the counter."""
    C = [Mat(q) for q in (k.cloth[1], k.cloth[2], k.cloth[0])]; q = Mat(k.sail, lambda u, v, r, wl: (np.zeros(u.shape), [(np.floor(u / 4) % 2 == 0, C[i])]))
    return draw(w, h, [box(0, -7, 24, 8, 0, 6, k.wood)] + [Ball((x, -6, 7), (2.6, 2.4, 2.4), C[j % 3]) for j, x in enumerate((-8, -3, 3, 8))] + [beam((x, y, 0), (x, y, 17), 1.5, k.wood) for x in (-12, 12) for y in (-12, -2)] + [slab([(-15, -15), (15, -15), (15, 1), (-15, 1)], 17, 19.4, q)], i)
def graves(k, i, w=40, h=34):
    """A few headstones in two rows, one of them leaning, with grass at their feet."""
    r = np.random.default_rng(i + 60); a = []
    for j, (x, y) in enumerate(((-11, -13), (1, -14), (12, -12), (-6, -4), (8, -4))):
        z = r.uniform(8, 11); b = r.uniform(-.12, .12); m = Mat(k.old, speck(.12))
        a += [box(x, y, 6, 3, 0, 1.6, m), box(x, y, 1.8, 1.6, 1, z + 4, m, b), box(x, y, 6.6, 1.6, z - 1.6, z + .8, m, b)] if (j + i) % 3 == 0 else [box(x, y, 6, 2, 0, z, m, b), Ball((x, y, z), (3, 1, 2.4), m)]
    return draw(w, h, a + [Ball((x, -2, .6), (2.4, 1.8, 1.8), leaves(k.leaf, .1, 2)) for x in (-13, 1, 15)], i)
def cave(k, w=58, h=48):
    """A hump of rock with a way in, propped with timber."""
    m = Mat(k.old, facets(7, 1.6)); return draw(w, h, [rock(-6, -15, 18, 30, m, 3), rock(12, -13, 14, 21, m, 5), rock(-18, -9, 8, 11, m, 8), Ball((0, -3, 3), (7, 4, 12), k.dark), beam((-7, 1, 0), (-6.4, 1, 14), 2, k.wood), beam((7, 1, 0), (6.4, 1, 14), 2, k.wood), beam((-9, 1, 14.6), (9, 1, 14.6), 2.2, k.wood)], 2)
def mire(green, pool, seed, n=128):
    """Wet ground: dark turf with still pools in it, a dark bank on the north side of each pool and a light one on the south."""
    a = grass(green, seed, low=2.5, wide=1.6, tufts=190); c = cloud(n, n, seed + 9, (16, 8), .5); wet = c > .66; W = ramp(pool, 7, .5, 1.3); L = ramp(green, 7, .5, 1.24); a[wet] = W[3]; a[c > .84] = W[2]
    a[wet & ~np.roll(wet, 1, 0)] = W[0]; a[wet & ~np.roll(wet, 1, 0) & np.roll(wet, 2, 1)] = W[1]; a[~wet & np.roll(wet, 1, 0)] = L[5]; r = np.random.default_rng(seed)
    for y, x in np.argwhere(c > .74)[::97]: a[y, (x + np.arange(r.integers(2, 6))) % n] = W[5]
    return a
def extras(s, k):
    """Adds the pictures an age doesn't have yet; `has` names the ones it draws itself."""
    made = dict(library=lambda: library(k), barracks=lambda: barracks(k), stable=lambda: stable(k), prison=lambda: prison(k), windmill=lambda: sheet([same([windmill(k, f) for f in range(4)])]), camp=lambda: sheet([tent(k, i) for i in range(3)] + [flip(tent(k, i)) for i in range(2)]), fallen=lambda: sheet([ruin(i, k.old, 40, k.leaf) for i in range(6)]), marsh=lambda: mire(*k.wet, 77), graves=lambda: sheet([graves(k, i) for i in range(3)]), cave=lambda: cave(k), stalls=lambda: sheet([stall(k, i) for i in range(3)]))
    if k.crops: made.update(crops=lambda: sheet([cropbed(i, colours=k.crops, earth=k.earth, stem=k.leaf) for i in range(4)]), soil=lambda: dirt(k.earth, 614, stones=30))
    for name, pic in made.items():
        if name not in k.has: s.add(name, pic())
    s.add('reeds', sheet([grasses(k.reed, i, 90, 26, 28, k.tip) for i in range(2)] + [grasses(k.leaf, i, 95, 22, 20) for i in range(2)]))
