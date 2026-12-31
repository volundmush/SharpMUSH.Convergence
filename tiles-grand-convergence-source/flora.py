"""What grows and lies about in the ages: trees, bushes, flowers and mushrooms in several kinds, small things on the ground, and moss and grass on paving."""
from agekit import *
WOOD = '6e4e38'
def scale(solids_h, h): return h
def feet(a):
    """A picture without the empty rows under it."""
    a = deep5(a); y = np.where((a[..., 3] > 127).any(1))[0]; return a[:y[-1] + 1]
def frames(a, amount=1.4): return [f for f in sway(feet(a), amount)]
def oak(c, i, seed, w=40, h=48, trunk=WOOD, dots=()):
    a = tree(w, h, leaves(c), Mat(trunk), seed + i * 7, crown=(.44 - .05 * (i == 1), .30 + .03 * (i == 2), .50 + .04 * (i == 2)), count=16); return frames(berried(a, dots, seed + i) if dots else a)
def berried(a, colours, seed, n=11):
    """Fruit or blossom among the leaves: small dots with a shade under each."""
    a = deep5(a).copy(); r = np.random.default_rng(seed); h, w = a.shape[:2]; k = 0
    for _ in range(400):
        x, y = r.integers(4, w - 5), r.integers(3, int(h * .66)); 
        if k >= n: break
        if (a[y - 2:y + 3, x - 2:x + 3, 3] < 128).any(): continue
        c = hx(colours[k % len(colours)]); a[y, x, :3] = c; a[y, x + 1, :3] = c; a[y + 1, x, :3] = c; a[y + 1, x + 1, :3] = c * .72; k += 1
    return a
def birch(c, i, seed, w=30, h=50):
    r = np.random.default_rng(seed + i); bark = Mat('dcd8cc', lambda u, v, q, wl: (np.where(np.sin(v * 1.3 + np.floor(u) * 2.1) > .78, -3.2, 0), [])); s = [prism(0, 0, 2.3, 0, h * .72, bark, 8, r1=1.2)]
    if i == 1: s += [prism(5, 2, 1.8, 0, h * .5, bark, 8, r1=1.)]
    for k in range(13): t = k / 13; z = h * (.42 + .44 * t); q = w * .36 * (1 - .62 * t); an = r.uniform(0, 6.28); s.append(Ball((math.cos(an) * q * .62, r.uniform(-2, 3), z), (q * .62 + 1.5, q * .5, 4.6), leaves(c, .12, 2)))
    return frames(draw(w, h, s, seed + i), 1.8)
def poplar(c, i, seed, w=22, h=58):
    r = np.random.default_rng(seed + i); s = [prism(0, 0, 2, 0, h * .3, Mat(WOOD), 8)]
    for k in range(12): t = k / 11; z = h * (.17 + .68 * t); q = w * .36 * math.sin(math.pi * (.16 + .78 * t)) ** .7; s.append(Ball((r.uniform(-1.3, 1.3), r.uniform(-1, 1), z), (q + r.uniform(-.6, .8), q * .7, 5.4), leaves(c, .08, 2)))
    return frames(draw(w, h + 2 * (i == 2), s, seed + i), 1.8)
def fir(c, i, seed, w=30, h=56, trunk='5e4434'): return frames(pine(w - 2 * (i == 1), h - 7 * (i == 1), leaves(c), Mat(trunk), seed + i * 3, tiers=5 - (i == 1), slim=.36 + .05 * (i == 2)), 1.)
def willow(c, i, seed, w=46, h=46):
    r = np.random.default_rng(seed + i); L = leaves(c, .1, 2); s = [prism(0, 0, 3.6, 0, h * .55, Mat(WOOD), 8, r1=2.4), Ball((0, 0, h * .62), (w * .30, 9, h * .2), L), Ball((-w * .16, 2, h * .58), (w * .18, 7, h * .16), L), Ball((w * .17, 2, h * .58), (w * .18, 7, h * .16), L)]
    for k in range(17): x = (k - 8) / 8 * w * .40 + r.uniform(-1, 1); y = r.uniform(3, 7); z1 = h * (.62 + .1 * (1 - abs(k - 8) / 8)); s.append(beam((x * .92, y, z1), (x * 1.06, y + 1, r.uniform(5, 15)), 2.6, Mat(L.ramp, lambda u, v, q, wl: ((v % 4 < 1) * -1., []))))
    return frames(draw(w, h, s, seed + i), 1.6)
def umbrella(c, i, seed, w=46, h=46):
    r = np.random.default_rng(seed + i); x = [-3, 3, 0][i]; L = leaves(c, .1, 2); T = Mat('7a5a40'); s = [beam((0, 0, 0), (x, 0, h * .62), 3.4, T), beam((x * .6, 0, h * .4), (x + 9, 0, h * .66), 2, T), beam((x * .6, 0, h * .42), (x - 9, 0, h * .66), 2, T)]
    for k in range(8): s.append(Ball((x + (k - 3.5) * w * .09, r.uniform(-3, 4), h * .72 + 3 * math.sin(math.pi * k / 7) + r.uniform(-1, 1)), (w * .15, 5.5, 4.6), L))
    return frames(draw(w, h, s, seed + i), 1.2)
def bare(c, i, seed, w=44, h=46):
    r = np.random.default_rng(seed + i * 5); T = Mat(c, boards(3, .7)); s = []
    def go(x, z, a, l, t, k):
        x1, z1 = x + math.sin(a) * l, z + math.cos(a) * l; s.append(beam((x, 0, z), (x1, 0, z1), t, T))
        if k: [go(x1, z1, a + q + r.uniform(-.2, .2), l * r.uniform(.6, .82), max(1.1, t * .62), k - 1) for q in ((-.55, .5) if k < 3 else (-.6, .1, .7))]
    go(0, 0, r.uniform(-.12, .12), h * .32, 4.4, 3); return frames(draw(w, h, s, seed + i, shadow=False), .8)
def topiary(c, i, seed, w=26, h=40):
    L = leaves(c, .05, 2); T = Mat(WOOD); P = [prism(0, 0, 1.6, 0, 14, T, 8)]
    return frames(draw(w, h, P + [[Ball((0, 0, 20), (10, 7.4, 9.6), L)], [prism(0, 0, 9, 7, 36, L, 12, r1=1)], [Ball((0, 0, 14), (9, 7, 7), L), Ball((0, 0, 26), (6.4, 5, 5.6), L), Ball((0, 0, 34), (3.6, 3, 3.4), L)]][i], seed + i), .8)
def palm(c, i, seed, w=48, h=54):
    r = np.random.default_rng(seed + i); L = Mat(c, light=1.3); T = Mat('8a6844', rows(3, 1.)); q = [6, -7, 2][i]; hh = [38, 34, 44][i]; pts = [(q * (k / 5) ** 2, hh * k / 5) for k in range(6)]; s = [beam((a[0], 0, a[1]), (b[0], 0, b[1]), 3.6 - k * .3, T) for k, (a, b) in enumerate(zip(pts, pts[1:]))]; x, z = pts[-1]
    for k in range(9):
        an = 2 * math.pi * k / 9 + r.uniform(-.2, .2); R = r.uniform(15, 19); a = (x, 0, z)
        for f0, f1, d0, d1, t in ((0, .5, 0, 3, 3.2), (.5, .82, 3, -1, 2.8), (.82, 1.05, -1, -8, 2)): s.append(beam((x + math.cos(an) * R * f0, math.sin(an) * R * f0 * .7, z + d0), (x + math.cos(an) * R * f1, math.sin(an) * R * f1 * .7, z + d1), t, L))
    return frames(draw(w, h, s, seed + i), 1.6)
def crystal_tree(c, i, seed, w=36, h=50):
    r = np.random.default_rng(seed + i); m = Mat(c, light=1.4); s = [prism(0, 0, 2.4, 0, h * .5, Mat('d8d0e8'), 7, r1=1.6)]
    for k in range(9): an = r.uniform(0, 6.28); d = r.uniform(4, 13); z = h * r.uniform(.42, .8); s.append(rock(math.cos(an) * d, math.sin(an) * 3, 5.4, 9, m, seed + k + i * 11, 7, z0=z - 4))
    return frames(draw(w, h, s, seed + i), .6)
def round_cap(c, i, seed, w=36, h=46, spots_='f4ecf4'):
    """A mushroom as tall as a tree."""
    W = Mat('e8dcc8'); m = Mat(c, lambda u, v, q, wl: (np.zeros(u.shape), [(np.sin(u * .9 + i) * np.sin(v * 1.1 + i) > .74, Mat(spots_))]), light=1.25); z = [30, 24, 34][i]; s = [prism(0, 0, 3.6, 0, z, W, 9, r1=2.4), Above(Ball((0, 0, z), (14 - i, 10, 9), m))] + ([prism(9, 4, 2, 0, 12, W, 8), Ball((9, 4, 13), (6, 4.4, 4.4), m)] if i != 1 else [])
    return frames(draw(w, h, s, seed + i), .6)
TREES = dict(oak=oak, birch=birch, poplar=poplar, fir=fir, willow=willow, umbrella=umbrella, bare=bare, topiary=topiary, palm=palm, crystal=crystal_tree, cap=round_cap)

# ---- bushes: kinds of two looks each
def shrub(c, i, seed, w=24, h=20, dots=()):
    L = leaves(c); P = [[(-5, -4, 6, 6), (0, -4, 7, 6.4), (6, -4, 5.4, 5.4)], [(-3, -4, 6, 7), (4, -3, 5, 5.6)]][i]; a = draw(w, h, [Ball((x, y, z), (r, r * .7, r * .84), L) for x, y, z, r in P] + [Ball((0, -5, 10 - 2 * i), (5.6, 4, 4), L)], seed + i); return feet(berried(a, dots, seed + i, 9) if dots else a)
def berried_low(a, *k): return berried(a, *k)
def juniper(c, i, seed): L = leaves(c, .1, 2); return feet(draw(30, 14, [Ball((x, -4, 3 + q), (5.4, 4, 3.6), L) for x, q in ([(-10, 0), (-4, 1.4), (2, 1), (9, 0)] if i == 0 else [(-7, 0), (0, 2), (7, .4)])], seed + i))
def grasses(c, i, seed, w=24, h=24, heads=None):
    r = np.random.default_rng(seed + i); L = Mat(c, lambda u, v, q, wl: ((v < 5) * -1.2 + (v > 11) * .5, []), light=1.3); s = []; n = 21 - 5 * i
    for k in range(n): x = (k - n / 2) / n * 11 + r.uniform(-.6, .6); q = x * 1.75 + r.uniform(-1.5, 1.5); z = r.uniform(11, 17) - abs(q) * .45; y = r.uniform(-6, 0); s.append(beam((x, y, 0), (q, y, z), 1.7, L)); s += [beam((q, y, z - 1), (q * 1.08, y, z + 4), 2.2, Mat(heads))] if heads and k % 3 == 0 else []
    return feet(draw(w, h, s, seed + i, shadow=False))
def fern(c, i, seed, w=28, h=16):
    r = np.random.default_rng(seed + i); L = Mat(c, lambda u, v, q, wl: (((u + v) % 3 < 1) * -1.1, []), light=1.3); s = []; n = 11 - 2 * i
    for k in range(n):
        an = 2 * math.pi * (k + .5) / n + r.uniform(-.15, .15); R = r.uniform(9.5, 12.5); p = [(math.cos(an) * R * t, -6 + math.sin(an) * R * t * .6, 1 + z) for t, z in ((0, 0), (.4, 6), (.75, 6.4), (1.05, 2.6))]
        s += [beam(p[j], p[j + 1], (3.6, 3.2, 2)[j], L) for j in range(3)]
    return feet(draw(w, h, s, seed + i, shadow=False))
def cactus(c, i, seed, w=24, h=30):
    m = Mat(c, boards(3, 1.)); return feet(draw(w, h, [prism(0, -4, 3.4, 0, 22, m, 9, r1=3), Ball((0, -4, 22), (3, 2.6, 2.6), m), beam((3, -4, 9), (8, -4, 10), 3.4, m), beam((8, -4, 9), (8, -4, 17), 3.6, m), beam((-3, -4, 12), (-7, -4, 13), 3.2, m), beam((-7, -4, 12), (-7, -4, 19), 3.4, m)] if i == 0 else [Ball((-3, -4, 6), (5.4, 4.4, 6.4), m), Ball((5, -3, 4), (4, 3.4, 4.4), m), Ball((-3, -4, 12.6), (1.8, 1.4, 1.4), Mat('d8609c'))], seed + i))
def spiky(c, i, seed, w=26, h=20):
    L = Mat(c, light=1.3); return feet(draw(w, h, [beam((0, -4, 0), (math.cos(a) * (11 - 2 * i), -4 + math.sin(a) * 4, 5 + 9 * abs(math.sin(a * 1.5 + i))), 2.3, L) for a in np.linspace(0, 6, 12 - 2 * i)], seed + i))
BUSHES = dict(shrub=shrub, juniper=juniper, grasses=grasses, fern=fern, cactus=cactus, spiky=spiky)

# ---- the floor of a wood: stumps, logs lying each way, saplings, large mushrooms
def bole(a, b, z, r, mat, end):
    """A trunk lying on the ground from a to b."""
    a, b = np.array((*a, z), float), np.array((*b, z), float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1)); p = [(d, d @ b), (-d, -d @ a)]
    for k in range(10): t = 2 * math.pi * k / 10; n = u * math.cos(t) + np.array((0, 0, 1)) * math.sin(t); p.append((n, n @ a + r))
    return [Hull(p, mat, {0: end, 1: end})]
def undergrowth(leaf, trunk='6e4e38', caps=('c04434', 'a8743c'), seed=5):
    T = Mat(trunk, boards(3, .8)); R = Mat('c8a070', lambda u, v, q, wl: (np.where(np.sin(np.hypot(u, v + 8) * 2.2) > .5, -1., 0), [])); M = leaves('6a8a44'); W = Mat('e4d8c0')
    def cap(x, y, z, r, c): return [prism(x, y, r * .34, 0, z, W, 8), Above(Ball((x, y, z), (r, r * .74, r * .66), Mat(c, light=1.25)))]
    stump = [prism(0, -6, 6, 0, 8, T, 11, r1=5, topm=R), beam((4, -4, 1), (9, -2, 0), 2.6, T), beam((-4, -4, 1), (-9, -3, 0), 2.6, T), Ball((-4, -2, 1.6), (3, 2, 1.8), M)]
    def log(a): c, s_ = math.cos(a) * 12, math.sin(a) * 12; return [*bole((-c, -6 - s_ * .8), (c, -6 + s_ * .8), 4, 3.8, T, R), Ball((-c * .3, -6 - s_ * .3, 7.4), (4.4, 3, 1.6), M)] + [beam((c * .4, -6 + s_ * .3, 6), (c * .4 + 3, -6 + s_ * .3, 13), 1.8, T)]
    return [feet(draw(30, 20, stump, seed)), feet(draw(34, 20, log(.12), seed)), feet(draw(30, 24, log(1.0) + cap(8, 2, 4, 3, caps[0]), seed)), feet(draw(30, 24, log(-.8), seed)), fern(leaf, 0, seed), fern(leaf, 1, seed),
        feet(tree(20, 25, leaves(leaf), Mat(trunk), seed, count=9, tw=1.5)), feet(draw(28, 24, cap(-4, -7, 11, 7, caps[0]) + cap(5, -4, 7, 5, caps[1]) + cap(0, -1, 3, 3, caps[0]), seed))]

# ---- what lies on the ground, drawn by hand: P petals, p their shade, c the middle, g stem, d leaf
FLOWERS = dict(
    daisy=(['.PP.', 'PccP', 'Pccp', '.pp.', '..g.', '.dg.'], ['.P..', 'PcP.', '.pPP', '.gcP', 'dg.p', '.gg.'], ['.PP.', 'PcPp', '.pp.', '.g..']),
    poppy=(['.PPP.', 'PPPPp', 'PcPpp', '.ppp.', '..g..', '.dg..'], ['PPP..', 'PcpPP', '.g.Pp', 'dg.g.', '.ggd.'], ['.PP.', 'PPPp', '.cp.', '.g..', '.gd.']),
    tulip=(['P.P', 'PPp', 'PPp', '.g.', 'dgd', '.g.'], ['P.P...', 'PPpP.P', '.g.PPp', 'dg.Ppp', '.gdg..'], ['P.P', 'Ppp', '.gd', '.g.']),
    spike=(['.P.', 'PPp', '.Pp', 'PPp', '.pg', '.gd', '.g.'], ['P....', 'Pp.P.', 'Pp.Pp', '.gPPp', '.g.g.', 'dggg.'], ['P.', 'Pp', 'Pp', 'g.', 'gd']),
    bells=(['.gg..', 'g.PgP', 'Pp.Pp', '..g..', '.dg.d'], ['.g.g.', 'Pg.gP', 'p.g.p', 'dgg..'], ['gg.', 'Pg.', 'pgP', '.gp']),
    carpet=(['P..P..', 'd.PddP', '.Pdp..', 'p.d.p.'], ['.P...P', 'PdPd..', 'd.pdP.', '..P..p'], ['P.P.', 'dpdP', '.P.d']),
    sun=(['.PPP.', 'PPcPP', 'PccpP', '.PPp.', '..g..', 'd.g.d', '.dgd.', '..g..'], ['.PP..', 'PccP.', 'PccpP', '.pPPc', '..gPP', '.dg.g', '..ggd'], ['.PP.', 'PccP', 'pccp', '.pp.', '.g..', 'dgd.', '.g..']))
CAPS = dict(
    toadstool=(['.PPw.', 'PwPPP', 'PPPwp', '..s..', '..s..'], ['.wP...', 'PPwp..', '.s.wP.', '.sPPpp', '...s..'], ['.Pw.', 'PPPp', '.s..']),
    bolete=(['.PPP.', 'PPPPp', 'ppppp', '.ss..', '.ssd.'], ['.PPp..', 'PPPpp.', '.s.PPp', '.s.pss'], ['PPp', 'ppp', '.s.']),
    bonnet=(['.P..', 'PPp.', '.s.P', '.sPp', '.s.s'], ['.P..P.', 'PpP.Pp', 's.Pp.s', 's..s.s'], ['.P.', 'PPp', '.s.', '.s.']))
def small(patterns, petal, centre=None, green='4f7f40'):
    p, q = hx(petal), ramp(green, 6); h2 = lambda c: '%02x%02x%02x' % tuple(int(min(255, max(0, v))) for v in c); key = dict(P=h2(p), p=h2(p * [.74, .70, .80]), c=centre or 'f0c040', g=h2(q[3]), d=h2(q[2]), w='f6f0e6', s='e0d4bc')
    return [art(r, key) for r in patterns]
def bed(kinds, green): return sheet([a for name, petal, centre in kinds for a in small(FLOWERS[name], petal, centre, green)])
def caps(kinds, green): return sheet([a for name, c in kinds for a in small(CAPS[name], c, None, green)])
def tufts(green, dry=None, seed=3):
    R = ramp(green, 7, .5, 1.3); k = lambda R: dict(a='%02x%02x%02x' % tuple(int(v) for v in R[5]), b='%02x%02x%02x' % tuple(int(v) for v in R[3]), c='%02x%02x%02x' % tuple(int(v) for v in R[1])); A = (['a...a..', '.a.b.a.', '.b.b.b.', '..bbc..', '..cc...'], ['..a...', 'a.a.a.', '.bab..', '.bbbc.', '..cc..'], ['.a..a', 'ab.b.', '.bbc.', '..c..'], ['.aa..aa.', 'abba.abb', '.bc.bbc.', '..c..c..'])
    return sheet([art(r, k(R)) for r in A] + ([art(r, k(ramp(dry, 7, .5, 1.3))) for r in A] if dry else []))
def pebbles(stone, seed=3):
    R = ramp(stone, 7, .5, 1.24); k = {c: '%02x%02x%02x' % tuple(int(v) for v in R[i]) for c, i in zip('abcd', (6, 4, 2, 0))}; return sheet([art(r, k) for r in (['.aab.', 'aabbc', 'dcccd'], ['.ab...', 'abbc..', 'dcdab.', '..dbcd'], ['ab.', 'bcd', 'dd.'], ['.aabb..', 'aabbbc.', 'abbbccd', '.dcccd.'])])
def shells(sand='e8d4b0'):
    k = dict(a='f8ece0', b='e8b8a0', c='b87c68', d='e07850', e='a84c34', w='a8845c', v='6e4e38'); return sheet([art(r, k) for r in (['.aab.', 'ababc', '.bcb.', '..c..'], ['..d..', 'ddde.', '.dde.', 'd..e.'], ['.aa.', 'abbc', 'bcc.'], ['w.....w.', '.wwwwww.', '..vvv.v.'])])

# ---- pieces of ruins, and what stands in a desert
def ruin(i, c, seed, green=None):
    """A piece of a ruin that stands free, with no floor of its own, so that pieces beside each other make one place."""
    r = np.random.default_rng(seed + i); m = Mat(c, brick(7, 4, .8)); s_ = Mat(c, boards(2, .8)); p = Mat(c, speck(.1)); block = lambda x, y, w, h, a=0.: box(x, y, w, w * .7, 0, h, p, a)
    col = lambda x, y, h, whole=False: [box(x, y, 8, 7, 0, 2, p), prism(x, y, 2.7, 2, h, s_, 10, r1=2.3)] + ([box(x, y, 8, 7, h, h + 2.4, p)] if whole else [prism(x + .6, y, 2.1, h, h + 1.8, s_, 6, r1=1.)])
    drum = lambda x, y, a, l=7: beam((x - math.cos(a) * l / 2, y - math.sin(a) * l / 2, 2.4), (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2, 2.4), 4.8, s_)
    P = [lambda: col(-7, -9, 25, True) + col(6, -9, 25, True) + [box(-.5, -9, 23, 7, 27.4, 31, p), block(10, -3, 5, 3, .4)],
         lambda: col(-8, -8, 24) + col(2, -10, 14) + [drum(9, -5, .5), drum(-1, -3, -.2, 6)],
         lambda: [box(-5, -10, 20, 4, 0, 12, m), box(-13, -6, 4, 11, 0, 17, m), box(3, -10, 5, 4, 12, 16, m), block(7, -4, 5, 4, .3), block(12, -7, 4, 3, .8)],
         lambda: [drum(-7, -6, .15, 11), drum(4, -9, -.4, 7), drum(10, -4, .9, 5), block(-1, -3, 4, 3, .5)],
         lambda: [box(0, -6, 26, 12, 0, 2, p), box(0, -8, 20, 8, 2, 4, p)] + [q for q in col(-6, -9, 17) + col(5, -9, 9)],
         lambda: [box(-8, -9, 5, 6, 0, 21, m), box(8, -9, 5, 6, 0, 21, m), box(-5.6, -9, 5, 6, 18, 24, m, 0), box(5.6, -9, 5, 6, 18, 24, m), box(0, -9, 9, 6, 22, 26, m), block(2, -3, 5, 4, .4)],
         lambda: [block(-9, -8, 6, 6, .2), block(-2, -4, 5, 3, .7), block(5, -9, 7, 4, -.3), block(11, -4, 4, 3, .1), block(-6, -3, 3, 2, .9)],
         lambda: col(0, -8, 30, True) + [block(-8, -5, 5, 3, .5), drum(8, -4, .3, 6)]][i % 8]()
    if green:
        L = leaves(green, .1, 2); P = P + [Ball((r.uniform(-12, 12), r.uniform(-6, -2), 1.5), (r.uniform(2.5, 4.4), 2.4, r.uniform(2, 3.4)), L) for _ in range(4)] + ([Ball((-7 + r.uniform(-1, 1), -7, 19), (3.4, 3, 2.4), L), beam((-8, -5, 18), (-9, -4.5, 9), 1.6, L)] if i in (0, 2, 5) else [])
    return feet(draw(40, 44, P, seed + i))
def dry(i, seed, sand, stone, green, straw, bone='e8e0cc'):
    """What stands in a desert: cactuses, dry grass, a spire of rock, bones and the crest of a dune."""
    st = Mat(stone, speck(.1)); b = Mat(bone)
    if i in (0, 1): return cactus(green, i, seed)
    if i == 2:
        m = Mat(green, boards(3, 1.)); return feet(draw(26, 34, [prism(0, -4, 3, 0, 26, m, 9, r1=2.6), Ball((0, -4, 26), (2.6, 2.4, 2.4), m), beam((3, -4, 13), (7, -4, 14), 3, m), beam((7, -4, 13), (7, -4, 21), 3.2, m)], seed))
    if i in (3, 4): return grasses(straw, i - 3, seed)
    if i == 5: return feet(draw(30, 30, [rock(-2, -7, 8, 25, st, seed, 8), rock(7, -5, 6, 10, st, seed + 1, 7), rock(-9, -4, 4, 5, st, seed + 2, 7)], seed))
    if i == 6: return feet(draw(28, 18, [q for k in range(4) for q in (beam((-8 + k * 4.4, -8, 0), (-7 + k * 4.4, -7, 7 - k), 1.5, b), beam((-7 + k * 4.4, -7, 7 - k), (-6 + k * 4.4, -3, 5 - k), 1.5, b))] + [Ball((10, -4, 2.6), (3.6, 2.8, 2.6), b), beam((-9, -6, .8), (9, -6, .8), 1.5, b)], seed))
    return feet(draw(30, 14, [rock(-6, -5, 7, 7, st, seed + 5, 8), rock(5, -4, 5, 5, st, seed + 6, 7), rock(11, -6, 3, 3, st, seed + 7, 7)], seed))

# ---- moss and grass (or dust) over paving, each picture as large as the paving's own
def roll(m, r=1): return [np.roll(m, (y, x), (0, 1)) for y in range(-r, r + 1) for x in range(-r, r + 1)]
def repeats(n, cell, rng):
    g = rng.random((n // cell, n // cell)); y, x = np.mgrid[0:n, 0:n] / cell; i, j = y.astype(int), x.astype(int); f, e = [(t := v % 1) * t * (3 - 2 * t) for v in (y, x)]; G = lambda a, b: g[a % g.shape[0], b % g.shape[1]]
    return (G(i, j) * (1 - e) + G(i, j + 1) * e) * (1 - f) + (G(i + 1, j) * (1 - e) + G(i + 1, j + 1) * e) * f
def overgrown(s, green, moss, seed=7, paving='paving'):
    """Two pictures over the paving: `-moss`, which spreads out from the joints, and `-grass`, which stands in them."""
    a = s.pics[paving][..., :3].astype(float); n = a.shape[0]; l = a @ (.3, .59, .11); rng = np.random.default_rng(seed); q = np.unique(l); share = np.array([(l <= v).mean() for v in q]); dark = l <= q[min(np.searchsorted(share, .14), len(q) - 1)]
    inner = np.all(roll(dark), 0); joint = dark & ~np.any(roll(inner), 0); near = np.any(roll(joint), 0) & ~joint; far = np.any(roll(near), 0); G, M = ramp(green, 7, .55, 1.2), ramp(moss, 7, .55, 1.15); r = rng.random((n, n)); clear = lambda: np.zeros((n, n, 4))
    def lay(o, m, c): o[m] = (*c, 255)
    o = clear(); lay(o, joint, G[2]); lay(o, joint & (r < .45), G[3]); t = np.roll(joint, -1, 0) & ~joint & (repeats(n, 4, rng) > .52); lay(o, t & (r < .6), G[4]); lay(o, t & (r < .15), G[6]); s.add(paving + '-grass', o)
    o = clear(); away = np.where(joint, 0, np.where(near, 1, np.where(far, 2, 3))); m = joint | (repeats(n, 8, rng) + .35 * repeats(n, 4, rng) > .55 + .11 * away); lay(o, m, M[3]); lay(o, m & (r < .3), M[2]); lay(o, m & (away > 0) & (r > .8), M[5]); s.add(paving + '-moss', o); print(paving, 'joints %.2f' % joint.mean())
OVER = lambda paving='paving', moss=.10: f'[ {{ tiles: {paving}-moss, size: 2, chance: {moss} }}, {{ tiles: {paving}-grass, size: 1, chance: 0.9, edge: 1 }} ]'

# ---- one call for all a set grows
def small_things(s, green, flowers=(), caps_=(), dry=None, stone=None, shells_=False):
    s.add('tufts', tufts(green, dry)); s.weigh('tufts', 6)
    if flowers: s.add('blooms', bed(flowers, green)); s.weigh('blooms', 14)
    if caps_: s.add('caps', caps(caps_, green)); s.weigh('caps', 14)
    if stone: s.add('pebbles', pebbles(stone)); s.weigh('pebbles', 6)
    if shells_: s.add('shells', shells()); s.weigh('shells', 10)
def grove(kinds, looks=3, seed=11):
    """Trees: each kind is (name, colour) or (name, colour, fruit)."""
    return sheet([(oak(k[1], i, seed + 13 * j, dots=k[2]) if len(k) > 2 else TREES[k[0]](k[1], i, seed + 13 * j)) for j, k in enumerate(kinds) for i in range(looks)])
def hedgerow(kinds, seed=5): return sheet([BUSHES[n](q, i, seed + j, **k) for j, (n, q, k) in enumerate(kinds) for i in range(2)])
def sc(file, n, kinds=1, **k): return c(file, variants=n, **({'kinds': kinds} if kinds > 1 else {}), **k)
def clump(size, chance): return f'{{ size: {size}, chance: {chance} }}'
def meadow(flowers=5, caps_=0, dry=False, much=.4):
    """What lies on open ground: tufts everywhere, flowers in beds of one kind, now and then a ring of mushrooms."""
    n = 3 * flowers; o = [sc('tufts', 8 if dry else 4, count=2, chance=much)]
    if flowers: o += [sc('blooms', n, flowers, count=5, clump=clump(3, .16)), sc('blooms', n, flowers, count=2, chance=.06)]
    if caps_: o.append(sc('caps', 3 * caps_, caps_, count=6, chance=.012, spread=90, ring=True))
    return o
def floor(caps_): return [sc('caps', 3 * caps_, caps_, count=3, chance=.5, clump=clump(3, .2), spread=60), sc('caps', 3 * caps_, caps_, count=6, chance=.04, spread=90, ring=True)]
