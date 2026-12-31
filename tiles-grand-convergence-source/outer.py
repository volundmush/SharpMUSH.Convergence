"""The Outer Shell: green plates, the mountains and islands of Drakkenweald, and the Red Marsh."""
from plates import *
OUT = sys.argv[1]; SID = 'outer-shell'; s = Set(f'{OUT}/tiles/{SID}', (*GLASS, 'f45cc8', 'ffd4f4'))
s.add('grass', grass('74b05c', 5, low=2.9, wide=1.5, tufts=170));  s.add('crag', dirt('9c8c84', 8, stones=110)); s.add('red', grass('b04a48', 9, low=2.7, wide=1.5, tufts=190)); s.add('soil', dirt('8c6448', 11, stones=30, contrast=(.62, 1.15)))
s.add('spirit', water('4cb8d0', 12, glint='e4fffc', count=70)); s.add('mire', water('3c3048', 13, glint='b8788c', count=40, deep=.3)); s.add('lake', water('3c8cc0', 14, count=60)); s.add('paving', flags('c8bca4', 15, cell=16, low=3.1, wide=1.1, dark=1.4, contrast=(.6, 1.06))); s.add('kerb', edge(['ece0c4', 'c8a050'], ragged=0)); s.add('deck', deck('767c90', 16))
for n, rk, lip in (('grass', '5c5464', '5c9850'), ('red', '4c3c50', '8c3440'), ('crag', '7c6c70', '8c8078'), ('deck', '4c4c60', '8c90a4')): s.add('under-' + n, under(rk, lip, 20 + len(n))); s.add('low-' + n, edge(['%02x%02x%02x' % tuple(int(v) for v in ramp(rk, 7, .5, 1.2)[k]) for k in (5, 4, 3, 2)], 40 + len(n)))
s.add('pour', fall('4cb8d0', 30)); s.add('rim-grass', edge(['a8d484'], 32)); s.add('rim-red', edge(['d06c5c'], 34)); s.add('rim-deck', edge(['a8b0c4'], ragged=0))
road(s, 'trail', 'c0a47c', '8c7050', 35); plank(s, 'boards', '9c7c5c', '6c5040', 5); road(s, 'causeway', 'd4c4a0', 'a08c68', 36)
small_things(s, '6cac54', [('daisy', 'fff4e4', None), ('poppy', 'e86850', 'f8d060'), ('spike', '9c7cdc', None), ('carpet', 'f4d058', None)], [('toadstool', 'd85c4c'), ('bonnet', 'e8dcc8')], stone='a89c94')
s.add('trees', grove([('oak', '5c9c50'), ('oak', '74ac54'), ('fir', '3c7c5c')])); s.add('redtrees', grove([('oak', '9c3c48'), ('bare', 'b8b4c4'), ('willow', 'a84c50')], seed=41)); s.add('silver', grove([('oak', 'b4c4c8'), ('birch', 'c8d0cc')], seed=43)); s.add('bush', hedgerow([('shrub', '5c9c50', {}), ('fern', '5ca068', {})])); s.add('redbush', hedgerow([('grasses', 'b85450', {}), ('shrub', '8c3848', {})]))
s.add('peaks', peaks('a4948c', 46, w=92, h=100, seed=50)); s.add('crags', crags('a4948c', seed=51)); s.add('hills', hills('7cb464', w=62)); s.add('boulders', boulders('a89c94'))
spires(s)
for n_, k_ in (('bin', 1), ('ever', 2), ('drasin', 3), ('lost', 4), ('dead', 5)): giants(s, 'giant-' + n_, 25, .10, 86, LINE.get(n_), seed=k_, tip=True, cracks=8 if n_ == 'lost' else 4)
s.add('range', peaks('7c7480', 62, w=92, h=84, seed=77))
W, GOLD, STONE, WOOD_, DARK, THATCH, IRON = Mat('f0e4cc'), Mat('e8b048', light=1.35), Mat('c4b498', brick(8, 4, .6)), Mat('80583c', boards(3)), Mat('3c3040'), Mat('c89c54', rows(3, 1)), Mat('6c7488', rows(7, .8, 12))
GL = Mat('9cd4d4', panes(7, 7, 5.4, 5.4, 0, 60, G, None, .7)); TERRA, SLATE = Mat('b8604c', rows(3, 1)), Mat('54607c', rows(3, 1)); LEAF = lambda c: leaves(c, .1, 2)
def domefarm(i, w=46, h=40):
    crop = ['e4c458', '7cb84c', 'c880c0'][i]; r = 17; return draw(w, h, [prism(0, -14, r, 0, 4, IRON, 6), prism(0, -14, r - 2, 4, 5, Mat('8c6448'), 6)] + [Ball((x, -14 + y, 6), (3.2, 2.6, 3), LEAF(crop)) for x in (-9, -3, 3, 9) for y in (-6, 0, 6) if abs(x) + abs(y) < 14] + [beam((math.cos(t) * r, -14 + math.sin(t) * r, 3), (math.cos(t) * r * .5, -14 + math.sin(t) * r * .5, 17), 1.3, W) for t in np.arange(6) * math.pi / 3 + .52] + [prism(0, -14, r * .5, 17, 19, GL, 6), box(0, 1.6, 6, 3, 0, 7, IRON)], i)
s.add('domefarm', sheet([domefarm(i) for i in range(3)]))
def greendome(w=118, h=92):
    m = Mat('a4dcd8', panes(8, 8, 6.4, 6.4, 6, 70, G, None, .75)); return draw(w, h, [prism(0, -34, 46, 0, 6, STONE, 24), prism(0, -34, 42, 6, 9, IRON, 24), dome(0, -34, 8, 40, m, .84, 1.05), prism(0, -34, 9, 47, 52, GOLD, 12), dome(0, -34, 52, 7, GL)] + [box(x, 4, 13, 12, 0, 12, W) for x in (-24, 24)] + [hip(x, 4, 16, 15, 12, 7, TERRA) for x in (-24, 24)] + [box(0, 2, 14, 10, 0, 15, IRON), box(0, 7.4, 9, 1, 0, 11, G[1])] + [Ball((x, 9, 2), (5, 4, 4), LEAF('5c9c50')) for x in (-40, 40, -13, 13)], 2)
s.add('greendome', greendome())
HS = Style(['e8d8b8', 'd8c4a0', 'dcd0bc'], [Mat('c89c54', rows(3, 1, 4)), Mat('9c6c48', rows(3, 1, 4))], frame='6c4c34', chimney='a89c94', pitch=.86, square=True); s.add('farmsteads', sheet(row(HS, 'gable wing left right long'.split())))
RS = Style(['e4e0dc', 'd0ccd0'], [Mat('6c5468', rows(3, 1, 4)), Mat('8c3c48', rows(3, 1, 4))], frame='4c3c44', chimney='8c8490', upper='4c3c44', pitch=.95, square=True); s.add('silverhomes', sheet(row(RS, 'gable tall left wing right'.split(), 3)))
def lodge(w=46, h=44): L = Mat('7c5438', rows(3, 1, 9)); return draw(w, h, [box(-3, -10, 28, 15, 0, 13, L), gable(-3, -10, 34, 21, 12, 14, TERRA, L), box(-3, -2, 6, 1, 0, 9, DARK), box(-12, -2, 4, 1, 5, 9, G[1]), box(6, -2, 4, 1, 5, 9, G[1])] + [beam((x, 0, 0), (x, 0, 15), 1.5, WOOD_) for x in (14, 21)] + [beam((13, 0, 14), (22, 0, 14), 1.5, WOOD_), slab([(15, -.6), (20, -.6), (20, .4), (15, .4)], 5, 13, Mat('b07c54'))], 1)
s.add('lodge', lodge())
def laketown(w=124, h=88):
    """Laketown: a few buildings close together under one geodesic dome."""
    m = Mat('a4dcd8', panes(9, 9, 7.6, 7.6, 6, 70, G, None, .5)); RIB = Mat('e8f0ec'); a = [prism(0, -34, 54, 0, 5, STONE, 28), prism(0, -34, 50, 5, 7, W, 28)] + [q for k, (x, y, wd, z) in enumerate(((-26, -44, 17, 22), (-6, -48, 18, 32), (16, -46, 17, 27), (-17, -30, 16, 17), (3, -29, 17, 21), (24, -31, 16, 18))) for q in (tower(x, y, wd, 12, 6, z, W, seed=k) + [hip(x, y, wd + 3, 15, z, 8, [TERRA, SLATE, THATCH][k % 3])])]
    pt = lambda t, e: (math.cos(t) * math.cos(e) * 48, -34 + math.sin(t) * math.cos(e) * 34, 7 + math.sin(e) * 50); E = (0, .42, .84, 1.25); N = 12
    for j, e in enumerate(E):
        for k in range(N):
            t, q = (k + j * .5) * 2 * math.pi / N, (k + 1 + j * .5) * 2 * math.pi / N; a.append(beam(pt(t, e), pt(q, e), 1.5, RIB))
            if j + 1 < len(E): a += [beam(pt(t, e), pt(t + math.pi / N, E[j + 1]), 1.5, RIB), beam(pt(q, e), pt(q - math.pi / N, E[j + 1]), 1.5, RIB)]
            else: a.append(beam(pt(t, e), (0, -34, 57), 1.5, RIB))
    return draw(w, h, a + [box(0, 2, 16, 9, 0, 15, IRON), box(0, 6.8, 10, 1, 0, 11, G[1])], 1)
s.add('laketown', laketown())
s.add('burnt', dirt('6c4c44', 61, stones=70)); s.add('under-burnt', under('5c4c54', '6c4840', 62)); s.add('low-burnt', edge(['8c7078', '6c545c', '54404c', '3c303c'], 63))
s.add('stumps', sheet([draw(28, 30, [beam((0, -6, 0), ([-2, 2, 0][i], -6, [9, 20, 13][i]), [5, 3.4, 4][i], Mat('3c3034'))] + ([beam((1, -6, 11), (7, -6, 17), 1.6, Mat('3c3034'))] if i == 1 else []) + (flame(1, -4, 8, .8) if i == 2 else []), i) for i in range(3)]))
s.add('weeds', hedgerow([('fern', '5ca048', {}), ('grasses', '7cac4c', {})], seed=64) if 'seed' in hedgerow.__code__.co_varnames else hedgerow([('fern', '5ca048', {}), ('grasses', '7cac4c', {})]))
def emberpelt(i, w=48, h=44):
    """An Emberpelt house: adobe and sheet metal, with a fuel tank against it."""
    AD, MT = Mat(['c07850', 'a8644c'][i]), Mat('6c6470', rows(4, .7)); return draw(w, h, [box(-3, -11, 30, 17, 0, 16, AD), box(-3, -11, 27, 14, 16, 18, MT), box(-9, -12, 13, 11, 17, 26, AD), box(-9, -12, 15, 13, 26, 28, MT), box(-1, -2.4, 6, 1, 0, 9, DARK), box(-11, -2.4, 4, 1, 6, 10, G[1])] + [beam((x, -3, 14), (x, 1, 14), 1.2, WOOD_) for x in (-14, -8, 4, 9)] + [prism(17, -6, 5, 0, 15, Mat('a83c34'), 12), dome(17, -6, 15, 5, MT)] + flame(17, -6, 21, .7), i)
s.add('emberpelts', sheet([emberpelt(i) for i in range(2)]))
def stone_(w=26, h=40): return draw(w, h, [prism(0, -7, 9, 0, 3, STONE, 8), Hull([((0, 0, -1), 0), ((0, 0, 1), 30), ((1, 0, .1), 7), ((-1, 0, .1), 7), ((0, 1, .1), -2), ((0, -1, .1), 12)], Mat('8c98a4', brick(12, 9, .5))), box(0, -2.4, 3, 1, 12, 22, ONE('70dcd0'))], 1)
s.add('borderstone', stone_())
def mechbase(f, w=122, h=108):
    """A mecha base in the marsh: a hangar with an open bay, a walking machine on its pad, a command tower and a dish."""
    AR, PL, RED, HO = Mat('8c94ac', rows(9, 1, 15)), Mat('c4c8d8', rows(8, .8, 13)), Mat('a83c44'), Mat('241c30'); CY = ONE(['70dcd0', '9cf4ec', '70dcd0', '4cb8b8'][f]); YE = Mat('e8b048'); OL, TN = Mat('4c7468'), Mat('b8a474')
    a = [prism(0, -32, 53, 0, 4, IRON, 8, a=.39), prism(0, -32, 49, 4, 5.4, Mat('5c6478', cobbled(9)), 6)]
    a += [box(-15, -42, 48, 26, 5, 30, AR), box(-15, -42, 51, 29, 29, 32, PL), box(-15, -42, 38, 22, 32, 38, AR), box(-15, -42, 40, 24, 37, 39, PL), box(-15, -28.6, 34, 1, 5, 25, HO), box(-15, -28, 38, 2, 25, 28, YE)] + [box(-15 + x, -28, 3, 2.4, 5, 26, PL) for x in (-19, 19)] + [box(-15, -28, 2, .8, 7 + k * 6, 8.4 + k * 6, CY) for k in range(3)] + [box(-15 + x, -27.4, 1.4, 1, 9, 21, CY) for x in (-19, 19)] + [box(-15 + x, -29, 7, 1, 40, 42, CY) for x in (-11, 0, 11)]
    a += tower(27, -46, 17, 15, 5, 56, AR) + [box(27, -46, 25, 21, 56, 65, PL), box(27, -35.2, 21, 1, 58.5, 62.5, CY), box(27, -46, 21, 17, 65, 67, IRON), prism(21, -46, 1, 67, 80, IRON, 6), Ball((21, -46, 81), (2, 2, 2), ROSE_ if f % 2 else RED), box(27, -38, 2, 1, 12, 50, CY)]
    a += [beam((-31, -44, 38), (-31, -44, 47), 2, IRON), beam((-31, -43, 47), (-34, -36, 53), 12, PL, ), beam((-34, -36, 53), (-36, -32, 57), 1.2, YE)]
    x, y = 20, -14; a += [box(x, y, 26, 14, 5, 6.6, YE), box(x, y, 23, 12, 6.4, 7.4, IRON)]
    for k in (-1, 1): a += [box(x + k * 5, y + 1, 6.4, 9, 7, 10, OL), beam((x + k * 5, y, 9), (x + k * 5, y - 1.6, 17), 4, TN), beam((x + k * 5, y - 1.6, 17), (x + k * 3.4, y, 25), 4.6, AR), box(x + k * 11.4, y, 7, 8, 33, 40, OL), beam((x + k * 11.8, y, 34), (x + k * 13, y + 1, 26), 3.6, AR), beam((x + k * 13, y + 1, 26), (x + k * 12, y + 5, 19), 4.4, TN)]
    a += [box(x, y, 9, 7, 23, 28, AR), box(x, y, 15, 9, 27, 38, TN), box(x, y + 4.8, 6, 1, 31, 35, CY), box(x, y, 7, 7, 38, 44, TN), box(x, y + 3.8, 5, 1, 40.4, 42.2, CY), box(x, y - 1, 2, 5, 44, 48, OL), beam((x + 9, y - 3, 41), (x + 12, y + 6, 46), 3.4, IRON), beam((x - 14, y + 5, 20), (x - 12, y + 9, 6), 1.8, IRON)]
    a += [q for i, t in enumerate(np.arange(6) * math.pi / 3) for q in (prism(math.cos(t) * 51, -32 + math.sin(t) * 28, 2, 4, 13, IRON, 6), Ball((math.cos(t) * 51, -32 + math.sin(t) * 28, 14.4), (2.2, 2, 2.2), CY))]
    return draw(w, h, a, 1)
s.add('mechbase', sheet([same([mechbase(f) for f in range(4)])]))
def snarl(f, w=104, h=112):
    r = np.random.default_rng(8); BARK = Mat('5c4c44', boards(3, .8)); GLOW = [ONE('5cd8a0'), ONE('d8ffb8')]; a = [prism(0, -34, 30, 0, 4, STONE, 11), prism(0, -34, 25, 3, 4.6, GLOW[0], 16)]
    for i in range(13):
        t = i * 2 * math.pi / 13 + .2; x, y = math.cos(t) * 32, -34 + math.sin(t) * 24; q = t + 1.3; z = r.uniform(34, 62); pts = [(x, y, 0), (math.cos(t + .25) * 29, -34 + math.sin(t + .25) * 22, z * .45), (math.cos(t + .7) * 19, -34 + math.sin(t + .7) * 15, z * .85), (math.cos(q) * 6, -34 + math.sin(q) * 5, z)]; a += [beam(p, o, 5.4 - k * 1.3, BARK) for k, (p, o) in enumerate(zip(pts, pts[1:]))]; a += [Ball((pts[2][0], pts[2][1], pts[2][2]), (7, 6, 5), LEAF(['4c9468', '6cb45c', '3c8478'][i % 3]))] if i % 2 else []
    for k in range(16): t = k * 2.4; z = (k * 6 + f * 6) % 96 + 6; q = 7 * (1 - z / 130); a.append(Ball((math.cos(t + z * .06) * q, -34 + math.sin(t + z * .06) * q, z), (2.6, 2.4, 3.6), GLOW[k % 2]))
    return draw(w, h, a, 1)
s.add('snarl', sheet([same([snarl(f) for f in range(4)])]))
def goldhall(i, w=52, h=66):
    a = [box(0, -14, 38, 22, 0, 5, STONE)]
    if i == 0: a += tower(0, -15, 28, 15, 5, 26, W) + [dome(0, -15, 27, 11, GOLD, .7, 1.1), prism(0, -15, 1.4, 38, 46, GOLD, 6, r1=.3)] + [q for x in (-15, 15) for q in (prism(x, -9, 4.6, 5, 24, W.with_(lit(5, 9, 2.4, 5)), 10), dome(x, -9, 24, 5.6, GOLD, .9, 1.3), prism(x, -9, .8, 30, 35, GOLD, 6))]
    elif i == 1: a += tower(-6, -15, 18, 14, 5, 34, W) + [dome(-6, -15, 35, 8.4, GOLD, .8, 1.3)] + tower(11, -12, 15, 14, 5, 20, W) + [hip(11, -12, 18, 17, 20, 8, SLATE)]
    else: a += tower(0, -16, 34, 13, 5, 18, W) + [hip(0, -16, 38, 18, 18, 10, SLATE)] + tower(0, -13, 10, 14, 5, 36, W) + [dome(0, -13, 37, 6, GOLD, .9, 1.5)]
    return draw(w, h, a + [box(0, -4, 6, 4, 0, 11, DARK), box(0, -2, 9, 1.4, 10, 12, GOLD)], i)
s.add('goldhalls', sheet([goldhall(i) for i in range(3)]))
def spiregate(f, w=112, h=104):
    a = [prism(0, -32, 44, 0, 7, STONE, 8, a=.39), prism(0, -32, 40, 7, 8.4, Mat('d8ccb4', cobbled(7)), 8, a=.39)]
    for t in (-2.6, -.54): x, y = math.cos(t) * 30, -32 + math.sin(t) * 18; a += tower(x, y, 15, 12, 8, 46, W) + [dome(x, y, 47, 8.6, GOLD, .9, 1.35), prism(x, y, 1, 58, 68, GOLD, 6, r1=.3)]
    n = 13
    for k in range(n): t = math.pi * k / (n - 1); x, z = math.cos(t) * 27, 40 + math.sin(t) * 34; a.append(Ball((x, -40, z), (5, 4, 5), GOLD if k % 2 else STONE)); a.append(Ball((x * .84, -39, 40 + math.sin(t) * 28), (2.2, 2, 2.2), [PINK, ROSE_, PALE][(k + f) % 3]))
    a += [box(-20, -8, 26, 6, 8, 14, WOOD_), box(20, -8, 26, 6, 8, 14, WOOD_)] + [beam((x, -6, 8), (x, -6, 27), 1.6, IRON) for x in (-32, 32)] + [Ball((x, -6, 29), (2.6, 2.4, 2.8), G[1]) for x in (-32, 32)]; return draw(w, h, a, 2)
s.add('spiregate', sheet([same([spiregate(f) for f in range(4)])]))
def mint(w=112, h=92):
    M = Mat('7c8494', rows(9, 1, 16)); a = [prism(0, -32, 44, 0, 10, M, 6), prism(0, -32, 37, 10, 28, M, 6, r1=33), prism(0, -32, 24, 28, 44, M, 6, r1=21), prism(0, -32, 25, 43, 46, GOLD, 6), prism(0, -32, 12, 46, 58, M, 6, r1=8), prism(0, -32, 3, 58, 66, GOLD, 8, r1=.6)]
    for t in np.arange(6) * math.pi / 3 + .52: x, y = math.cos(t) * 39, -32 + math.sin(t) * 33; a += [prism(x, y, 5, 8, 24, M, 8), prism(x, y, 5.8, 24, 27, GOLD, 8), beam((x, y, 26), (x * 1.18, y + (y + 32) * .2, 30), 2.4, DARK)]
    return draw(w, h, a + [box(0, -3, 16, 5, 8, 24, DARK), Ball((0, 0, 16), (6, 1.6, 6), GOLD), Ball((0, 1.4, 16), (3, 1.2, 3), M)], 1)
s.add('mint', mint())
def bank(w=88, h=76): R = Mat('a4948c', facets(8, 2.1)); return draw(w, h, [rock(-4, -26, 34, 62, R, 3), rock(24, -20, 19, 40, R, 5), rock(-26, -18, 16, 32, R, 8), box(0, -8, 34, 10, 0, 6, STONE), box(0, -9, 30, 8, 6, 26, W), gable(0, -9, 35, 12, 26, 9, GOLD, W, 'y'), box(0, -4.6, 11, 1, 6, 20, DARK), Ball((0, -4, 13), (5, 1.4, 5.6), GOLD)] + [prism(x, -3, 2, 6, 26, W, 10) for x in (-13, -8, 8, 13)], 2)
s.add('bank', bank())
def observatory(w=100, h=128): R = Mat('a4948c', facets(8, 2.1, 40, Mat('f4f4f8', dark=.6, light=1.05))); return draw(w, h, [rock(0, -28, 42, 86, R, 11, k=12, flat=.62), rock(-28, -20, 18, 38, R, 13), rock(27, -18, 19, 34, R, 14), prism(0, -28, 17, 50, 66, W.with_(lit(8, 12, 4, 6, 53, 64)), 16), prism(0, -28, 18, 65, 68, GOLD, 16), dome(0, -28, 68, 16.6, Mat('8ca4bc', rows(5, .7, 9)), .9, 1.02), box(0, -15, 6, 9, 68, 82, DARK), beam((0, -20, 76), (10, 2, 104), 5.4, GOLD), beam((10, 2, 104), (12, 6, 109), 7, W)], 1)
def beamroad(f, n=128):
    """The Spireways: a dark road with threads of gold, rose and blue light running along it."""
    y, x = np.mgrid[0:n, 0:n]; a = np.zeros((n, n, 3)); a[:] = hx('2c1c48'); a[cloud(n, n, 401) > .6] = hx('3c2460'); v = (y + 5 * np.sin(x * 2 * math.pi / n) + 3 * np.sin(x * 4 * math.pi / n + 1)) % 16
    for lo, wd, c_, sp in ((1, 1.2, 'b83c9c', 0), (4, 1, '58b4e0', 40), (7, 1.6, 'e8b048', 80), (8, .8, 'fff0a8', 80), (11, 1.2, 'f45cc8', 20), (14, 1, '7c5cd8', 100)): a[(v >= lo) & (v < lo + wd) & ((x + sp - f * 8 + (y // 16) * 37) % 32 < 25)] = hx(c_)
    return a
s.add('beam', np.concatenate([beamroad(f) for f in range(4)]))
def grendith(w=122, h=96):
    """The inner ward of Grendith Cross: a scuffed dome over a silver tree, inside a tall wall of blue-grey steel."""
    WL = Mat('6c7c94', rows(9, 1, 14)); S_ = Mat('d4d8e4', boards(3, .7), light=1.1); RIB = Mat('8c98a4'); a = [prism(0, -34, 56, 0, 4, STONE, 24)] + ring(lambda x, y, i: [box(x, y, 15, 7, 0, 21, WL), box(x, y, 16, 8, 20, 23, IRON)] + ([box(x, y, 9, 9, 0, 32, WL), hip(x, y, 13, 13, 32, 9, SLATE)] if i % 4 == 0 else []), 0, -34, 49, 29, 20, .26, .26 + math.pi * 2)
    a += [prism(0, -34, 5, 4, 34, S_, 8, r1=3)] + [beam((0, -34, 28), (math.cos(t) * 19, -34 + math.sin(t) * 13, 46 + (i % 3) * 5), 2.4, S_) for i, t in enumerate(np.arange(0, 6.28, .7))] + [beam((math.cos(t) * 12, -34 + math.sin(t) * 8, 40), (math.cos(t + .3) * 22, -34 + math.sin(t + .3) * 15, 42), 1.4, S_) for t in np.arange(0, 6.28, .7)]
    pt = lambda t, e: (math.cos(t) * math.cos(e) * 33, -34 + math.sin(t) * math.cos(e) * 23, 8 + math.sin(e) * 52); E = (0, .5, 1.0)
    for j, e in enumerate(E):
        for k in range(10):
            t, q = k * math.pi / 5, (k + 1) * math.pi / 5; a.append(beam(pt(t, e), pt(q, e), 1.4, RIB)); a.append(beam(pt(t, e), pt(t, E[j + 1]) if j < 2 else (0, -34, 60), 1.4, RIB))
    return draw(w, h, a + [box(0, -4, 13, 5, 0, 19, WL), box(0, -1, 8, 1, 0, 13, DARK), Ball((-7, -.6, 15), (1.8, 1.6, 2.2), G[1]), Ball((7, -.6, 15), (1.8, 1.6, 2.2), G[1])], 1)
s.add('grendith', grendith())
def wizard(w=64, h=92):
    """A wizard's tower like a squat lighthouse in an odd small garden."""
    WP = Mat('ece8dc', brick(9, 6, .5)); a = [prism(0, -15, 28, 0, 3, Mat('b4a88c', brick(6, 3, .7)), 20), prism(0, -15, 25.5, 3, 4, Mat('5ca84c'), 20), Ball((14, -5, 4), (7, 4, .6), ONE('4cb4e0')), prism(-3, -18, 11, 4, 44, WP, 16, r1=8), prism(-3, -18, 11, 44, 47, GOLD, 16), prism(-3, -18, 6.5, 47, 58, ONE('fff0a8'), 12), prism(-3, -18, 10, 58, 71, Mat('4c5c9c', rows(3, 1)), 14, r1=.6), box(-3, -7.4, 5, 1, 4, 13, Mat('74543c')), Ball((-8, -6, 12), (1.6, 1.4, 2), ONE('ffd870')), Ball((2, -6, 12), (1.6, 1.4, 2), ONE('ffd870'))]
    HG = Mat('3c8c44'); return draw(w, h, a + [box(-19 + k * 3, -6 + (k % 2) * 3, 2, 5, 4, 7, HG) for k in range(3)] + [Ball((16, -18, 9), (3.4, 3, 5), HG), Ball((17, -17, 15), (2.4, 2.2, 2.6), HG), Ball((20, -13, 7), (2.4, 2, 3.4), HG), Ball((13, -4, 6), (1.8, 1.2, 1.2), ONE('ffffff')), Ball((14.4, -3.6, 7.6), (.8, .8, 1), ONE('ffffff'))], 1)
s.add('wizard', wizard())
s.add('observatory', observatory())
def command(w=112, h=104): V = Mat('8c90a8', brick(8, 5, .7)); B = Mat('3c4878', rows(3, 1)); return draw(w, h, [box(0, -30, 88, 44, 0, 14, V), box(0, -30, 90, 46, 13, 16, GOLD)] + tower(0, -36, 48, 26, 16, 44, V) + [hip(0, -36, 52, 30, 45, 12, B)] + tower(0, -36, 13, 13, 45, 74, V) + [hip(0, -36, 17, 17, 75, 15, B), prism(0, -36, 1, 88, 96, GOLD, 6)] + [q for x in (-38, 38) for q in tower(x, -14, 16, 15, 0, 34, V) + [hip(x, -14, 20, 19, 35, 13, B)]] + [box(0, -8, 16, 5, 0, 18, DARK), box(0, -5, 20, 2, 17, 20, GOLD), Ball((0, -21, 32), (6, 1.6, 6), GOLD), Ball((0, -20, 32), (3.4, 1.4, 3.4), ROSE_)], 1)
s.add('command', command())
def regrets(w=122, h=122):
    S_ = Mat('d4d8e4', boards(3, .7), light=1.1); r = np.random.default_rng(4); a = [prism(0, -34, 9, 14, 62, S_, 9, r1=6)]
    for i in range(11): t = i * 2 * math.pi / 11; a += [beam((math.cos(t) * 28, -34 + math.sin(t) * 22, 0), (math.cos(t) * 12, -34 + math.sin(t) * 9, 17), 3.2, S_), beam((math.cos(t) * 13, -34 + math.sin(t) * 10, 16), (0, -34, 27), 4, S_)]
    for i in range(12): t = i * 2.4; q = r.uniform(24, 44); z = r.uniform(74, 100) - q * .4; x, y = math.cos(t) * q, -34 + math.sin(t) * q * .7; a += [beam((0, -34, 56), (x * .8, -34 + (y + 34) * .8, z - 4), 3.2, S_), Ball((x, y, z), (15, 11, 9), LEAF(['b8c8d8', 'd0dce4', 'a0b4c8'][i % 3]))]; a += [beam((x + d, y + 7, z - 5), (x + d, y + 7, z - 17 - r.integers(8)), 1.3, [ONE('c84858'), ONE('e8c468'), W][(i + d) % 3]) for d in (-6, 1, 7)]
    a.append(Ball((0, -34, 97), (20, 15, 13), LEAF('d0dce4'))); return draw(w, h, a, 1)
s.add('regrets', regrets())
def cross(w=40, h=60): return draw(w, h, [prism(0, -11, 13, 0, 4, STONE, 8), prism(0, -11, 9, 4, 8, STONE, 8), box(0, -11, 5, 4, 8, 46, STONE), box(0, -11, 21, 4, 31, 36, STONE), Ball((0, -9, 33.5), (6.4, 1.4, 6.4), GOLD), Ball((0, -8, 33.5), (3, 1.4, 3), ROSE_)], 1)
s.add('cross', cross())
def mast(w=48, h=72): return draw(w, h, [box(0, -10, 28, 14, 0, 7, IRON), box(0, -10, 9, 9, 7, 44, Mat('7c8494', lambda u, v, r, wl: ((((u + v) % 7) < 1) * -1.6 - (((u - v) % 7) < 1) * 1.6, []))), box(0, -8, 32, 12, 42, 45, WOOD_), prism(0, -10, 2, 45, 62, IRON, 8), Ball((0, -10, 63), (3, 3, 3), ROSE_), box(-14, -3, 2, 2, 45, 51, IRON), box(14, -3, 2, 2, 45, 51, IRON)], 1)
s.add('mast', mast()); s.add('lamp', draw(16, 34, [beam((0, -3, 0), (0, -3, 20), 1.7, IRON), Ball((0, -3, 24), (4, 3.6, 4.6), G[1]), prism(0, -3, 3, 27, 30, GOLD, 8, r1=.4)], foot=2))
def bear(f, w=34, h=26): F = Mat('8c7468', speck(.2)); d = [0, 1.4, 0, -1.4][f]; return feet(draw(w, h, [Ball((-2, -7, 9), (10, 5, 7), F), Ball((-5, -6, 13), (6, 4, 5), F), Ball((10, -5, 11), (4.6, 3.6, 4), F), Ball((8, -5, 15), (1.5, 1, 1.5), F), Ball((13.6, -4, 10), (2, 1.6, 1.6), DARK)] + [box(x + d * k, y, 3.4, 3, 0, 6, F) for x, y, k in ((-9, -9, 1), (-7, -4, -1), (4, -9, -1), (6, -4, 1))], 1))
s.add('bear', sheet([[bear(f) for f in range(4)]]))
KE = dict(h='6c5040', b='c86c4c', w='f0e4cc'); s.add('ship', sheet([[ship('80583c', 'd8785c', f) for f in range(4)]])); s.add('drake', sheet([[art(r, dict(o='4c3c50', r='b04a48', d='7c3444')) for r in (['oo........oo.', 'oro......oro.', '.orro..orro..', '..orrrrrro...', '...odrrrrroo.', 'ooood.....o..'], ['.............', '..oooooooo...', '.orrrrrrrro..', 'orrdrrrrdrro.', 'oo.odrrrrroo.', 'ooood.....o..'])]]))
s.add('crops', sheet([cropbed(k, colours=('ecc454', '78b84c', 'b080d8', '9cc04c'), earth='8c6448') for k in range(4)]))
s.night('windows', LIT); s.write(118)
YAML = HEAD(SID, 'First Shell', 'Fantasy, High Fantasy, Science Fiction, Adventure') + ground('spirit', 'spirit-river, water, stream', category='water', frames=4, liquid=True, bank=None) + ground('falls', 'falls, waterfall', tiles='spirit', category='water', cliff='pour', bank=None, frames=4) + ground('lake', 'lake, river, pond', category='water', frames=4, liquid=True, bank=None) + ground('mire', 'mire, swamp, marsh, bog', category='water', tags='danger', frames=4, liquid=True, bank=None)
YAML += ground('crag', 'rock, stone, crags', bank='low-crag', cliff='under-crag', category='rocks', scatter=[sc('pebbles', 4, count=3, chance=.35)], cover=[c('crags', variants=3, chance=.22, shadow='cast', stray=5), c('boulders', variants=3, chance=.16, shadow='cast', stray=6)])
YAML += ground('energy', 'spireway, light', tiles='beam', category='water', tags='power', frames=4, liquid=True, bank=None).rstrip('}\n ') + ', light: { colour: "#f45cc8", reach: 2 } }\n'
YAML += ground('burnt', 'burnt-ground, scorched, ash', bank='low-burnt', cliff='under-burnt', joins='crag', scatter=[sc('pebbles', 4, count=3, chance=.3)], cover=[c('stumps', category='plants', variants=3, chance=.16, stray=6, shadow='cast'), c('weeds', category='plants', variants=4, kinds=2, chance=.14, stray=7, shadow='cast')])
YAML += ground('red', 'red-grass, marshland, heath', bank='low-red', cliff='under-red', rim='rim-red', joins='crag, burnt', scatter=[sc('pebbles', 4, count=2, chance=.08)], cover=[c('redbush', category='plants', variants=4, kinds=2, chance=.3, stray=7, shadow='cast'), c('redtrees', category='plants', tags='[trees]', variants=9, kinds=3, frames=4, chance=.06, stray=5, shadow='cast')])
YAML += ground('redwood', 'red-forest', on='red', category='plants', tags='trees', cover=[c('redtrees', variants=9, kinds=3, frames=4, chance=.9, stray=4, shadow='cast', between=True)])
YAML += ground('silverwood', 'silverwood', category='plants', tags='trees', on='red', cover=[c('silver', variants=6, kinds=2, frames=4, chance=.9, stray=4, shadow='cast', between=True)])
YAML += ground('grass', 'grass, plains, plain, field, grassland', bank='low-grass', cliff='under-grass', rim='rim-grass', joins='crag, burnt, red', scatter=meadow(4, 2), cover=[c('trees', category='plants', tags='[trees]', variants=9, kinds=3, frames=4, chance=.5, clump=clump(5, .1), shadow='cast', stray=5), c('bush', category='plants', variants=4, kinds=2, chance=.08, stray=7, shadow='cast'), c('boulders', category='rocks', variants=3, chance=.02, stray=6, shadow='cast')])
YAML += ground('meadow', 'meadow, flowers', category='plants', on='grass', scatter=[sc('blooms', 12, 4, count=6, clump=clump(3, .6))]) + ground('farm', 'farm, farmland, crops', tiles='soil', category='plants', tags='farm, crops', straight=True, bank='low-grass', cliff='under-grass', joins='crag, burnt, red, grass', cover=[c('crops', variants=4, chance=1)])
YAML += ground('wood', 'forest, wood, woods', category='plants', tags='trees', on='grass', scatter=floor(2), cover=[c('trees', variants=9, kinds=3, frames=4, chance=.94, shadow='cast', stray=4, between=True), c('bush', variants=4, kinds=2, chance=.5, stray=6, shadow='cast')])
YAML += one('hills', 'hills, hill, highland', 'grass', c('hills', variants=3, chance=.85, stray=5, soft=30), category='rocks') + ground('peak', 'mountain, mountains, peak', on='crag', category='rocks', tags='stone', cover=[c('peaks', variants=3, group=True, shadow='cast', soft=25), c('crags', variants=3, between=True, shadow='cast', soft=25)])
YAML += ground('paving', 'plaza, paving, square, city, floor', tags='paved', straight=True, bank='low-deck', cliff='under-deck', rim='kerb', joins='crag, burnt, red, grass, farm') + ground('span', 'span, platform', tiles='deck', tags='metal, bridge', straight=True, bank='low-deck', cliff='under-deck', rim='rim-deck', joins='crag, burnt, red, grass, farm, paving')
YAML += one('domefarm', 'dome-farm, greenhouse', 'grass', c('greendome', landmark=True, shadow='cast', light='[[0, -26, 90]]'), c('domefarm', variants=3, shadow='cast', light='[[0, -10, 40]]'), tags='farm') + one('homestead', 'homestead, village, house, home, houses', 'grass', c('farmsteads', variants=5, shadow='cast', stray=2, light='[[0, -8, 44]]'), category='homes') + one('lodge', 'lodge, hunting-post, camp, cabin', 'grass', c('lodge', shadow='cast', light='[[0, -7, 46]]'), category='homes')
YAML += one('grendith', 'grendith-cross', 'red', c('grendith', landmark=True, shadow='cast', light='[[0, -40, 80]]'))
YAML += one('laketown', 'laketown', 'grass', c('laketown', landmark=True, shadow='cast', light='[[0, -26, 96]]')) + one('emberpelt', 'emberpelt-house', 'burnt', c('emberpelts', variants=2, shadow='cast', light='[[-11, -8, 44]]'), category='homes') + one('borderstone', 'borderstone', 'grass', c('borderstone', shadow='cast', light='[[0, -16, 44]]'), category='monuments')
YAML += one('snarl', 'snarl, ley-fount', 'grass', c('snarl', landmark=True, frames=4, shadow='cast', light='[[0, -30, 96], [0, -60, 80]]'), category='monuments', tags='magic')
YAML += one('goldhall', 'gold-hall, town, palace, hall', 'paving', c('goldhalls', variants=3, shadow='cast', light='[[0, -14, 50]]')) + one('spire-gate', 'spire-gate, harbour', 'paving', c('spiregate', landmark=True, frames=4, shadow='cast', light='[[0, -56, 96]]')) + one('mint', 'mint, vault', 'paving', c('mint', landmark=True, shadow='cast', light='[[0, -20, 60]]')) + one('bank', 'bank', 'crag', c('bank', shadow='cast', light='[[0, -16, 60]]')) + one('observatory', 'observatory', 'crag', c('observatory', landmark=True, shadow='cast', light='[[0, -70, 80]]')) + one('wizard', 'wizard-tower', 'grass', c('wizard', shadow='cast', light='[[-3, -54, 90]]'), category='buildings', tags='magic') + one('command', 'command, fort, fortress, keep', 'paving', c('command', landmark=True, shadow='cast', light='[[0, -30, 90]]'), tags='military')
YAML += one('silverhome', 'silver-homestead, cottage', 'red', c('silverhomes', variants=5, shadow='cast', stray=2, light='[[0, -8, 44]]'), category='homes') + one('regrets', 'tree-of-regrets', 'red', c('regrets', landmark=True, shadow='cast', light='[[0, -40, 70]]'), category='plants', tags='trees') + one('cross', 'cross, crossroads', 'red', c('cross', shadow='cast', light='[[0, -36, 44]]'), category='monuments')
YAML += giant_grounds(dict(bin='grass', ever='paving', drasin='paving', lost='paving', dead='grass'), 'bin', 'ever', 'drasin', 'lost', 'dead') + ground('range', 'mountain-range', on='crag', category='rocks', tags='stone', cover=[c('range', variants=3, group=True, shadow='cast', soft=25), c('range', variants=3, between=True, shadow='cast', soft=25)])
YAML += one('mast', 'mast, dock, docks, pier', 'span', c('mast', shadow='cast', light='[[0, -60, 50]]'), category='buildings', tags='air') + one('lamps', 'lamp', 'paving', c('lamp', shadow='cast', light='[[0, -22, 50]]'), category='objects') + one('titanbear', 'titanbear, bear', 'grass', c('bear', frames=4, shadow='cast'), category='objects') + one('spire', 'spire, tower', 'paving', c('spire', landmark=True, frames=4, shadow='cast', light='[[0, -60, 96], [0, -20, 90]]'), category='monuments', tags='power')
YAML += one('mechbase', 'mecha-base, hangar', 'span', c('mechbase', landmark=True, frames=4, shadow='cast', light='[[-15, -34, 80], [27, -78, 70]]'), category='buildings', tags='military, technology')
YAML += 'ways:\n' + way('road', 'road, path, trail', 'trail', 12, 'homestead, spire, paving, lodge, snarl, domefarm, goldhall, span, causeway, boardwalk') + way('causeway', 'road, path, trail', 'causeway', 12, 'spire, road, goldhall', over='paving') + way('boardwalk', 'boardwalk, jetty', 'boards', 13, 'road, spire, paving, silverhome, cross, regrets', on='mire', turn=True) + way('jetty', 'jetty', 'boards', 13, 'road, spire, paving', on='lake', turn=True)
YAML += ROOMS('plaza', 'road', 'grass, forest', 'homestead, lodge', 'farmsteads', 'lamp') + NIGHT_ + """sky:
  - { id: ship, name: Airships, file: ship, frames: 4, speed: 0.6, height: 3 }
  - { id: drake, name: Drakes, file: drake, frames: 2, speed: 1.5, height: 3 }
"""
