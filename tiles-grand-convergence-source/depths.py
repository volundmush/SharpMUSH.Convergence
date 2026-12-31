"""Below the Third Shell: haze, the feet of the Spires, old machinery, dead Gobos, Istamnir with its small sun, and the Core."""
from plates import *
OUT = sys.argv[1]; SID = 'depths'; s = Set(f'{OUT}/tiles/{SID}', (*GLASS, 'f45cc8', 'ffd4f4'))
s.add('haze', air(['41356a', '463a70', '4b3f76', '50447c'], 301, far=('584c84', '66598f', '776aa0'), puffs=4, haze=.7))
s.add('plating', deck('4c4c60', 302)); s.add('ash', dirt('544c60', 303, stones=70)); s.add('labfloor', flags('8cacc4', 205, cell=32, low=3.1, wide=1., dark=1.6, contrast=(.6, 1.06))); s.add('street', flags('485868', 304, cell=16, low=2.7, wide=1.2, dark=.8)); s.add('black', water('241c30', 305, glint='d83c4c', count=36))
for n, rk, lp in (('plating', '383848', '5c5c74'), ('ash', '403848', '5c5468'), ('street', '38404c', '546878'), ('labfloor', '4c5c70', '7c9cb4')): side(s, n, rk, lp, 320 + ord(n[0])); s.add('under-' + n, fade(s.pics['under-' + n].astype(float), .5, 1.05))
s.add('rim-labfloor', edge(['b4e8ff'], ragged=0)); s.add('rim-plating', edge(['707890'], ragged=0)); s.add('rim-ash', edge(['706880'], 331)); s.add('rim-street', edge(['68a0a8'], ragged=0)); plank(s, 'cable', '3c3848', 'c84458', 6); s.add('pebbles', pebbles('5c546c'))
W, STONE, DARK, IRON, RUST, RED, HOT, CY, GOLD = Mat('b4b8c8'), Mat('54506a', brick(8, 4, .6)), Mat('1c1828'), Mat('5c6078', rows(7, .8, 12)), Mat('74484c', rows(5, .8, 9)), ONE('e8405c'), ONE('ffb0a8'), ONE('70d8e8'), Mat('b08c54')
DEAD = Mat('445464', rows(9, .7, 12)); COP = Mat('a86c50', rows(4, .7, 6))
def root(f, w=72, h=150):
    """The foot of a Spire: it narrows to a point that hangs over its socket, with the light coming down into it."""
    m = Mat('34313f', rows(9, .8, 14), n=6, dark=.4, light=1.5); b = Mat('6c6a7c', brick(9, 5, .7)); a = [prism(0, -18, 31, 0, 6, b, 8, a=.39), prism(0, -18, 25, 6, 9, IRON, 8, a=.39), prism(0, -18, 15, 9, 10, [PINK, ROSE_, ROSE_, PINK][f], 14), prism(0, -18, 1, 26, 62, m, 8, r1=13, a=.39), prism(0, -18, 14, 62, 66, b, 8, a=.39), prism(0, -18, 13, 66, 118, m, 8, r1=10, a=.39)]
    a += ring(lambda x, y, i: trunkline([(x, y, 6), (x * 1.05, y, 30), (x * .5, -18 + (y + 18) * .5, 52)], 4, IRON) + [Ball((x * 1.05, y, 30), (3.4, 3, 3.4), ROSE_ if (i + f) % 2 else PINK)], 0, -18, 25, 16, 5, .5, .5 + 2 * math.pi) + [box(0, -18 + 12.4 - k * .4, 2.6, 1.6, 68 + k * 12, 78 + k * 12, PALE if (k + f) % 4 == 0 else ROSE_) for k in range(4)] + [prism(0, -18, 1.6, 10, 27, ONE('ffd4f4'), 8)]
    p = deep5(draw(w, h, a, 1)); H, W_ = p.shape[:2]; y = np.arange(H)[:, None]; q = np.tile(BAYER, (H // 4 + 1, W_ // 4 + 1))[:H, :W_]; top = np.where((p[..., 3] > 127).any(1))[0][0]; p[(1 - (y - top) / 34.) > q + .08, 3] = 0; return p
s.add('root', sheet([same([root(f) for f in range(4)])]))
for n_, k_ in (('ever', 2), ('drasin', 3), ('lost', 4)): giants(s, 'giant-' + n_, 94, .018, 370, LINE[n_], seed=k_ + 30, cracks=20 if n_ == 'lost' else 8)
def engine(i, w=50, h=56):
    P = [lambda: [prism(0, -13, 17, 0, 5, IRON, 12), prism(0, -13, 13, 5, 30, RUST, 12), prism(0, -13, 14.4, 28, 32, IRON, 12), Ball((0, -1, 17), (4, 1.6, 6), RED)] + trunkline([(-19, -6, 0), (-19, -6, 24), (-10, -10, 30)], 4, COP), lambda: [box(0, -11, 38, 18, 0, 9, IRON)] + [beam((x, -11, 24), (x, -5, 24), 26 - abs(x), RUST) for x in (0,)] + [prism(x, -11, 5, 9, 34 + x % 3 * 4, IRON, 10) for x in (-14, 14)] + [Ball((0, -2, 22), (7, 2, 7), DARK), Ball((0, -1, 22), (3, 2, 3), RED)], lambda: [box(-6, -12, 22, 16, 0, 22, IRON), box(12, -10, 14, 14, 0, 12, RUST), box(-6, -3.4, 14, 1, 6, 16, DARK)] + [box(-11 + k * 3.4, -2.8, 1.4, 1, 7, 15, RED) for k in range(4)] + trunkline([(12, -8, 12), (12, -8, 32), (-4, -12, 32), (-4, -12, 22)], 4, COP), lambda: [prism(x, y, 6, 0, z, IRON, 10) for x, y, z in ((-12, -14, 38), (0, -11, 28), (12, -14, 44))] + [prism(x, y, 6.6, z, z + 2, RED if x == 0 else RUST, 10) for x, y, z in ((-12, -14, 38), (0, -11, 28), (12, -14, 44))]]
    return draw(w, h, P[i](), i)
s.add('engines', sheet([engine(i) for i in range(4)]))
def cog(f, w=60, h=52):
    a = [prism(0, -15, 8, 0, 8, IRON, 12), prism(0, -15, 20, 8, 14, IRON, 20), prism(0, -15, 6, 14, 24, IRON, 10), prism(0, -15, 3, 24, 25, RED, 10)]
    for k in range(10): t = (k + f / 4) * math.pi / 5; a.append(box(math.cos(t) * 21, -15 + math.sin(t) * 21, 6, 6, 8, 14, IRON, t))
    return draw(w, h, a, 1)
s.add('cog', sheet([same([cog(f) for f in range(4)])]))
def deadtower(i, w=46, h=96):
    z = [64, 46, 78, 32, 56][i]; wd = [20, 26, 17, 32, 22][i]; m = DEAD.with_(panes(6, 9, 4, 3, 4, 99, (DARK, ONE('70d8e8'), DARK), None, .08, -wd / 2 + 1, DEAD.tex, None, i)); a = [box(0, -11, wd, 16, 0, z, m), box(-wd / 4, -12, wd / 2, 13, z, z + 9, m)] + [box(0, -2.8, 7, 1, 0, 9, DARK)]
    a += [lambda: [prism(-wd / 4, -12, 1.4, z + 9, z + 22, IRON, 6)], lambda: [box(0, -11, wd + 6, 19, z * .5, z * .5 + 4, IRON)], lambda: [slab([(-wd / 2 - 6, -14), (-wd / 2, -14), (-wd / 2, -6), (-wd / 2 - 6, -6)], 20, z - 14, IRON)], lambda: [dome(4, -11, z, 9, DEAD), beam((-14, -4, 0), (-20, -2, 22), 2.4, RUST)], lambda: [box(wd / 2, -8, 8, 8, z * .3, z * .36, IRON), box(-wd / 2, -8, 8, 8, z * .6, z * .66, IRON)]][i]()
    return draw(w, h, a + [rock(-10, -1, 4, 4, DEAD, i, 8), rock(9, -1, 5, 5, DEAD, i + 7, 8)], i)
s.add('gobos', sheet([deadtower(i) for i in range(5)]))
def gate(w=116, h=96): return draw(w, h, [prism(0, -32, 48, 0, 5, STONE, 24)] + ring(lambda x, y, i: [box(x, y, 9, 8, 5, 44 + i % 3 * 9, DEAD.with_(panes(5, 9, 3, 3, 8, 99, (DARK, CY, DARK), None, .12, x, DEAD.tex, None, i)))], 0, -36, 40, 24, 10, math.pi + .1, 2 * math.pi - .1) + [prism(0, -32, 18, 5, 12, IRON, 8), prism(0, -32, 13, 12, 13, DARK, 14), prism(0, -32, 8, 13, 13.8, ONE('3c7c8c'), 14)] + [box(x, 2, 8, 8, 0, 30, STONE) for x in (-20, 20)] + [box(0, 2, 48, 9, 30, 37, STONE), box(0, 7, 26, 1, 31, 36, ONE('3c7c8c'))], 1)
s.add('forum', gate())
def coil(f, w=110, h=132):
    a = [prism(0, -32, 42, 0, 6, IRON, 8, a=.39), prism(0, -32, 34, 6, 7, DARK, 16), prism(0, -32, 7, 6, 98, COP, 12), Ball((0, -32, 100), (9, 8, 9), ONE('ffd080'))]
    for k in range(7): a += [prism(0, -32, 24 - k * 1.3, 12 + k * 12, 17 + k * 12, COP if (k + f) % 4 else ONE('ffd080'), 18), prism(0, -32, 21 - k * 1.3, 17 + k * 12, 18 + k * 12, DARK, 18)]
    a += ring(lambda x, y, i: trunkline([(x, y, 0), (x, y, 60 - i % 2 * 14), (x * .3, -32 + (y + 32) * .3, 84)], 4, IRON) + [Ball((x, y, 60 - i % 2 * 14), (3.6, 3.4, 3.6), ONE('ffd080'))], 0, -32, 38, 25, 5, .5, .5 + 2 * math.pi); return draw(w, h, a, 1)
s.add('coil', sheet([same([coil(f) for f in range(4)])]))
def core(f, w=126, h=128):
    r = np.random.default_rng(6); g = [.96, 1., 1.04, 1.][f]; H1, H2, H3 = ONE('b82c50'), ONE('f0586c'), ONE('ffc8c0'); a = [Ball((0, -30, 60), (28 * g, 25 * g, 28 * g), H1), Ball((0, -20, 62), (22 * g, 18 * g, 22 * g), H2), Ball((-2, -10, 65), (13 * g, 11 * g, 13 * g), H3)]
    for i in range(9):
        t = i * 2 * math.pi / 9 + .2; c_, s_ = math.cos(t), math.sin(t); a += trunkline([(c_ * 56, -34 + s_ * 24, 0), (c_ * 58, -34 + s_ * 25, 42), (c_ * 43, -34 + s_ * 20, 84), (c_ * 22, -34 + s_ * 11, 108)], 6.4 if s_ < 0 else 5, IRON); a += [Ball((c_ * 58, -34 + s_ * 25, 42), (4.6, 4, 4.6), RUST)]
        if i % 2: a += trunkline([(c_ * 58, -34 + s_ * 25, 42), (c_ * 27, -30 + s_ * 20, 58)], 3, RUST)
    return draw(w, h, a + [prism(0, -34, 26, 104, 112, IRON, 12, r1=20), prism(0, -34, 9, 112, 122, RUST, 10)], 1)
s.add('core', sheet([same([core(f) for f in range(4)])]))
def shard(i, w=36, h=44): return draw(w, h, [rock(-3, -8, 9, 26 + i * 4, Mat('403c54', facets(6, 2.2)), 70 + i, 8), rock(8, -6, 6, 13, Mat('403c54', facets(6, 2.2)), 74 + i, 7)] + [Ball((-3 + i, -1.4, 9), (1.4, 1, 4), RED)], i)
s.add('shards', sheet([shard(i) for i in range(3)]))
WH_, BLUE = Mat('e8ecf0', light=1.06), Mat('5c84a8', rows(7, .6, 10))
# Istamnir: blue laboratories and the small sun held on its Spire
def lab(i, w=46, h=58):
    a = [lambda: tower(0, -12, 30, 18, 0, 26, BLUE, WH_) + [dome(4, -12, 27, 9, WH_, .9, 1.), box(4, -4, 3, 2, 28, 36, CY)], lambda: [prism(0, -13, 15, 0, 20, BLUE.with_(lit(6, 9, 3.4, 5)), 8), prism(0, -13, 16, 20, 22, WH_, 8), prism(0, -13, 8, 22, 40, BLUE.with_(lit(6, 9, 3.4, 5)), 8), prism(0, -13, 9, 40, 42, WH_, 8), Ball((0, -13, 46), (4.4, 4, 4.4), CY)], lambda: tower(-7, -12, 16, 16, 0, 36, BLUE, WH_) + tower(9, -11, 14, 16, 0, 18, WH_, BLUE) + [beam((9, -11, 18), (9, -11, 34), 1.4, IRON), Hull([((.5, 0, 1), 34), ((-.5, 0, -1), -31), ((1, 0, 0), 18), ((-1, 0, 0), 0), ((0, 1, 0), -5), ((0, -1, 0), 17)], WH_)], lambda: tower(0, -13, 34, 14, 0, 15, WH_, BLUE) + [prism(x, -13, 5, 15, 25, IRON, 10) for x in (-9, 9)] + [prism(x, -13, 4, 25, 26, CY, 10) for x in (-9, 9)]][i]()
    return draw(w, h, a + [box(0, -3, 6, 1.6, 0, 9, CY)], i)
s.add('labs', sheet([lab(i) for i in range(4)]))
SUN = [prism(0, -32, 44, 0, 6, WH_, 8, a=.39), prism(0, -32, 38, 6, 7, Mat('8cacc4', cobbled(8)), 8, a=.39), Ball((0, -32, 92), (23, 20, 23), ONE('8ce8f4')), Ball((0, -26, 94), (18, 17, 18), ONE('f4ffff'))] + [q for k in range(3) for q in ring(lambda x, z, i: [Ball((x * math.cos(k * 1.05), -20 + abs(x) * -.2, 92 + z * (1 if k else .55) + x * math.sin(k * 1.05) * .5), (3, 2, 3), IRON if i % 2 else GOLD)], 0, 0, 29, 25, 22)] + [q for x in (-34, 34) for q in tower(x, -18, 13, 13, 6, 40, BLUE, WH_) + [beam((x, -18, 41), (x * .72, -24, 74), 3, IRON)]] + [box(0, 2, 13, 5, 0, 13, WH_), box(0, 5, 8, 1, 0, 9, CY)]
spires(s, top=False, name='sun', w=108, extra=SUN, y=-32, foot=False)
def sun(f):
    """The Midnight Sun: a ball of blue-white light round the foot of the Spire, with floating panels going round it."""
    y = -92; e = [prism(0, y, 128, 0, 4, Mat('6c7c90', cobbled(9)), 32), prism(0, y, 116, 4, 5, ONE('3c84c0'), 32), prism(0, y, 104, 5, 6, ONE('8ce8f4'), 32)]
    for k, (z0, r_, n) in enumerate(((66, 118, 26), (104, 128, 28), (142, 118, 26))): e += ring(lambda x, yy, i: [box(x, yy, 17 if i % 3 else 11, 5, z0 + x * (.16 if k % 2 else -.16), z0 + 9 + x * (.16 if k % 2 else -.16), IRON if (i + k) % 4 else GOLD, 0)], 0, y, r_, r_ * .8, n, f * .06 + k * .1, 2 * math.pi + f * .06 + k * .1)
    p = giant(f, 88, .018, 370, LINE['dele'], 34, extra=e, y=y, foot=False); H, W_ = p.shape[:2]; Y, X = np.mgrid[0:H, 0:W_]; base = H - 4 + 0; cy = np.where((p[..., 3] > 127).any(1))[0][-1] - 178; d = np.hypot((X - W_ / 2) / 118, (Y - cy) / 118); g_ = noise(W_, H, 14, 5 + f) if False else np.sin(X * .11 + np.sin(Y * .07 + f) * 3) * np.sin(Y * .09 + np.sin(X * .06 - f) * 3); q = np.tile(BAYER, (H // 4 + 1, W_ // 4 + 1))[:H, :W_]
    keep = (p[..., 3] > 127) & (np.abs(X - W_ / 2) < 3) & (d > .5); m = (d < 1) & ~keep & (1.5 - d * .55 > q); col = np.where((d + g_ * .16 < .5)[..., None], hx('f4ffff'), np.where((d + g_ * .2 < .78)[..., None], hx('c0f0f8'), np.where((d + g_ * .12 < .95)[..., None], hx('8ce8f4'), hx('4ca4e8')))); p[m, :3] = col[m]; p[m, 3] = 255; p[m, 4] = 92; return p
s.add('giant-sun', sheet([same([sun(f) for f in range(4)])]))
def cavern(i, w=96, h=96):
    """The walls of Istamnir: dark rock with lit tunnels cut into it, and the walkways that join them."""
    R1 = Mat('4c5c78', facets(9, 1.6)); g = np.random.default_rng(i + 60); a = [rock(-16 + i * 6, -30, 30, 84 - i * 9, R1, 90 + i, 14), rock(22 - i * 5, -22, 24, 58 + i * 8, R1, 95 + i, 13), rock(-26, -12, 18, 32, R1, 99 + i, 11), rock(14, -8, 16, 24, R1, 80 + i, 11)]; p = deep5(draw(w, h, a, i)); H, W_ = p.shape[:2]
    for _ in range(4):
        for _t in range(60):
            x, y = int(g.uniform(14, W_ - 14)), int(g.uniform(H * .3, H - 14))
            if (p[y - 5:y + 5, x - 5:x + 5, 3] > 127).all(): break
        else: continue
        p[y - 4:y + 4, x - 3:x + 3, :3] = hx('d8641c'); p[y - 3:y + 4, x - 2:x + 2, :3] = hx('ffb45c'); p[y - 5, x - 2:x + 2, :3] = hx('1c1828'); p[y + 4, x - 7:x + 7, :3] = hx('8c8078')
    return p
s.add('cavern', sheet([cavern(i) for i in range(3)]))
def fractal(w=44, h=46): return draw(w, h, [box(0, -11, 24, 16, 0, 14, WH_), box(0, -11, 26, 18, 13, 15, BLUE), box(0, -2.6, 7, 1, 0, 10, CY)] + [prism(0, -11, 9 - k * 2.4, 16 + k * 6, 20 + k * 6, CY if k % 2 else WH_, 3, a=k * 1.05, r1=7 - k * 2) for k in range(4)] + [beam((x, -4, 0), (x, -4, 20), 1.2, IRON) for x in (-15, 15)] + [Ball((x, -4, 21), (2, 2, 2), CY) for x in (-15, 15)], 1)
s.add('fractal', fractal())
def research(f, w=120, h=86):
    """The High-Energy Research Centre: halls in the ring of an accelerator, with a beam going round it."""
    a = [prism(0, -32, 55, 0, 3, Mat('6c7c90', cobbled(9)), 28)] + ring(lambda x, y, i: [box(x, y, 3, 3, 3, 9, IRON), Ball((x, y, 12), (6.6, 5, 5), WH_ if i % 4 else BLUE)] + ([Ball((x, y + 3.4, 12), (3, 2.4, 2.6), CY)] if (i - f * 2) % 8 < 2 else []), 0, -32, 48, 26, 32, .1, .1 + 2 * math.pi)
    a += tower(0, -36, 34, 20, 3, 32, BLUE, WH_) + tower(-19, -31, 16, 15, 3, 20, WH_, BLUE) + tower(19, -31, 16, 15, 3, 24, BLUE, WH_) + [dome(0, -36, 33, 10, WH_, .9, 1.), box(0, -25, 9, 1, 3, 15, CY)] + trunkline([(26, -24, 6), (26, -24, 34), (8, -34, 38)], 3, IRON); return draw(w, h, a, 1)
s.add('research', sheet([same([research(f) for f in range(4)])]))
def siphon(f, w=122, h=110):
    """The Primary Power Siphon Complex: a ring of great wedges built down from a frame, over the light they take in."""
    a = [prism(0, -34, 54, 0, 5, Mat('6c7c90', rows(3, .8)), 24), prism(0, -34, 26, 5, 6, ONE('70dcf8'), 20), prism(0, -34, 14, 6, 7, ONE('e4fcff'), 18)] + ring(lambda x, y, i: [box(x, y, 9, 8, 5, 64, WH_.with_(rows(9, .7))), box(x, y, 11, 10, 62, 68, IRON), box(x, y + 4.4, 2, 1, 16, 54, CY)], 0, -34, 46, 28, 6, .52, .52 + 2 * math.pi)
    a += ring(lambda x, y, i: [Hull([((0, 0, 1), 64), ((0, 0, -1), -20), ((1, 0, .22), x + 4.6 + 9), ((-1, 0, .22), -x + 4.6 + 9), ((0, 1, .22), y + 4 + 9), ((0, -1, .22), -y + 4 + 9)], Mat('b87c54') if (i + f) % 4 else ONE('70dcf8'))], 0, -36, 28, 18, 7, .3, .3 + 2 * math.pi)
    return draw(w, h, a + [prism(0, -34, 5, 7, 64, ONE('b4f4fc'), 10)] + ring(lambda x, y, i: [Ball((x, y, 67), (5, 4, 3), IRON)], 0, -34, 49, 31, 40, 0, 2 * math.pi), 1)
s.add('siphon', sheet([same([siphon(f) for f in range(4)])]))
s.add('lamp', draw(16, 30, [box(0, -3, 6, 5, 0, 3, IRON), beam((0, -3, 0), (0, -3, 18), 1.7, IRON), Ball((0, -3, 21), (3.4, 3, 3.8), RED)], foot=2)); s.add('spark', sheet([art(r, dict(a='ffb0a8', b='e8405c')) for r in (['.b.', 'bab', '.b.'], ['a', 'b'], ['ab'])]))
s.night('windows', LIT); s.write(118)
YAML = HEAD(SID, 'Under the Third Shell', 'Horror, Science Fiction, Adventure', 28, 0); J = []
YAML += ground('haze', 'haze, sky, air, void, fog', tags='air, danger', bank=None, frames=4, liquid=True) + ground('black', 'black-pool, crimson-pool, water', category='water', tags='danger', frames=4, liquid=True, bank=None).rstrip('}\n ') + ', light: { colour: "#d83c4c", reach: 1.6 } }\n'
def pl(id_, types, **k): t = ground(id_, types, bank='under-' + id_, cliff='under-' + id_, joins=', '.join(J), rim='rim-' + id_, **k); J.append(id_); return t
L = lambda z, r: f'[[0, -{z}, {r}]]'; FL = lambda q='ff4858': f"{{ colour: \"#{q}\", flicker: 40 }}"
YAML += pl('ash', 'dead-sector, wasteland, ground', category='ground', tags='danger', scatter=[sc('pebbles', 4, count=3, chance=.3)], cover=[c('shards', category='rocks', tags='[stone]', variants=3, chance=.16, stray=6, shadow='cast')]) + pl('street', 'dead-street, square, city', straight=True, tags='paved') + pl('labfloor', 'lab-floor', straight=True, tags='metal') + pl('plating', 'plating, floor, platform', straight=True, tags='metal')
YAML += one('engine', 'machinery, factory, works', 'plating', c('engines', variants=4, shadow='cast', light=L(14, 50), flame=FL()), tags='machine') + one('cog', 'great-wheel', 'plating', c('cog', frames=4, shadow='cast', light=L(24, 40), flame=FL()), category='objects', tags='machine') + one('deadtower', 'dead-tower, building, house, houses', 'street', c('gobos', variants=5, shadow='cast', light=L(30, 40)), tags='ruined') + one('forum', 'gobos-forum, hall', 'street', c('forum', landmark=True, shadow='cast', light=L(20, 90)), tags='ruined')
YAML += one('coil', 'siphon-coil', 'plating', c('coil', landmark=True, frames=4, shadow='cast', light=L(60, 96), flame=FL('ffc060')), tags='power') + one('core', 'core', 'plating', c('core', landmark=True, frames=4, shadow='cast', light=L(60, 96), flame=FL('ff5070')), category='monuments', tags='power') + one('root', 'spire-foot, spire, tower', 'plating', c('root', landmark=True, frames=4, shadow='cast', light='[[0, -20, 96], [0, -70, 80]]', flame=FL('f45cc8')), category='monuments', tags='power')
YAML += one('lab', 'laboratory, lab', 'labfloor', c('labs', variants=4, shadow='cast', light=L(8, 50), flame=FL('8cd8f4')), tags='learning') + one('sun', 'small-sun', 'labfloor', c('sun', landmark=True, frames=4, shadow='cast', light='[[0, -92, 96], [0, -40, 96]]', flame=FL('8ce8f4')), category='monuments', tags='power') + one('fractal', 'fractal-foundation', 'labfloor', c('fractal', shadow='cast', light=L(16, 60), flame=FL('70dcf8')), tags='learning') + one('research', 'research-centre', 'labfloor', c('research', landmark=True, frames=4, shadow='cast', light=L(18, 96), flame=FL('70dcf8')), tags='learning') + one('siphon', 'siphon-complex', 'labfloor', c('siphon', landmark=True, frames=4, shadow='cast', light=L(30, 96), flame=FL('70dcf8')), tags='power')
YAML += one('shard', 'shards, rock, cave', 'ash', c('shards', variants=3, shadow='cast', stray=4), category='rocks') + one('lamps', 'lamp', 'plating', c('lamp', shadow='cast', light=L(20, 50), flame=FL()), category='objects')
YAML += giant_grounds('plating', 'ever', 'drasin', 'lost') + one('giant-sun', 'midnight-sun', 'labfloor', c('giant-sun', landmark=True, frames=4, shadow='cast', light='[[0, -92, 96], [0, -128, 96]]', flame=FL('8ce8f4')), category='monuments', tags='power') + ground('cavern', 'cavern-wall', on='labfloor', category='rocks', tags='stone', cover=[c('cavern', variants=3, group=True, shadow='cast', light='[[0, -30, 80]]'), c('cavern', variants=3, between=True, shadow='cast')])
YAML += 'ways:\n' + way('cable', 'catwalk, road, path', 'cable', 10, 'plating, labfloor, root, engine, core, coil, deadtower, sun, research, siphon, lab', turn=True)
YAML += ROOMS('square', 'catwalk', 'haze, dead-sector', 'engine, deadtower', 'gobos', 'lamp') + NIGHT_ + """sky:
  - { id: spark, name: Crimson sparks, file: spark, variants: 3, motion: fall, speed: 0.5, height: 3 }
"""
