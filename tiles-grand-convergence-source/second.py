"""The Second Shell: Bin Agal's upper streets, old Anos, white Everendel, neon Drasin and the Desolation."""
from plates import *
OUT = sys.argv[1]; SID = 'second-shell'; s = Set(f'{OUT}/tiles/{SID}', (*GLASS, 'f45cc8', 'ffd4f4')); LEAF = lambda q: leaves(q, .1, 2)
s.add('brown', cobbles('a47c58', 101)); s.add('white', flags('ece8e4', 102, cell=16, low=3.4, wide=.9, dark=2., contrast=(.66, 1.04))); s.add('green', grass('64ac84', 103, low=2.9, tufts=150)); s.add('neon', flags('4c4878', 104, cell=32, low=2.6, wide=1.4, dark=.6)); s.add('dust', dirt('74787c', 106, stones=100)); s.add('blight', dirt('5c6470', 107, stones=50)); s.add('deck', deck('767c90', 108))
r_ = np.random.default_rng(3); b_ = s.pics['blight'].astype(float); m_ = cloud(128, 128, 77) > .82; b_[m_ & (r_.random((128, 128)) < .8), :3] = hx('3c8cc8'); b_[m_ & (cloud(128, 128, 77) > .94), :3] = hx('8cd8f4'); s.add('blight', b_)
s.add('pool', water('54b8c4', 110, glint='f4ffff', count=60)); s.add('pool-fall', fall('54b8c4', 112))
for n, rk, lp in (('brown', '5c4c48', '94704c'), ('white', '74747c', 'dcd8d4'), ('green', '6c6c74', '5c9c74'), ('neon', '343454', '6c64a4'), ('dust', '54545c', '8c9090'), ('deck', '4c4c60', '8c90a4')): side(s, n, rk, lp, 120 + len(n) * 3 + ord(n[0]))
s.add('rim-green', edge(['9cd4a8'], 130)); s.add('rim-deck', edge(['a8b0c4'], ragged=0)); s.add('rim-neon', edge(['5cd4e8'], ragged=0)); s.add('rim-brown', edge(['d4a874'], 131)); s.add('rim-white', edge(['fffcf4'], ragged=0))
road(s, 'street', 'c89c70', '7c5840', 132); road(s, 'asphalt', '54585c', '888c8c', 133); a_ = s.pics['asphalt'].astype(float); a_[15:17, [x for x in range(32) if x % 16 < 9], :3] = hx('d8c878'); s.add('asphalt', a_); road(s, 'path', 'e4d8c8', 'b0a494', 134)
small_things(s, '5ca47c', [('daisy', 'ffffff', None), ('tulip', 'f48cb0', None), ('spike', '9c84e0', None)], [('bonnet', 'f0e4e0')], stone='90908c')
s.add('trees', grove([('oak', 'f0b4cc'), ('oak', '5cac84'), ('poplar', '4c9c7c')], seed=60)); s.add('deadwood', grove([('bare', '4c4850')], 4, seed=61)); s.add('hedge', draw(34, 26, [box(0, -7, 28, 11, 0, 9, LEAF('4c9c78'))] + [Ball((x, -7, 10), (4, 4, 4), LEAF(q)) for x, q in ((-10, 'f48cb0'), (0, 'fff4f4'), (10, '9c84e0'))], 1))
spires(s, top=False)
for n_, k_ in (('bin', 1), ('ever', 2)): giants(s, 'giant-' + n_, 30, .04, 100, LINE[n_], seed=k_ + 10, cracks=4, fade_=34)
W, IV, GOLD, STONE, BRN, DARK, IRON, RUST, SLATE = Mat('f0ece8', light=1.06), Mat('f4e8cc'), Mat('e8b448', light=1.35), Mat('b8a48c', brick(8, 4, .6)), Mat('8c6040', boards(3)), Mat('2c2838'), Mat('6c7080', rows(7, .8, 12)), Mat('94583c', rows(5, .8, 9)), Mat('4c5478', rows(3, 1)); COPPER = Mat('58a890', rows(4, .7, 6))
NB, NP, NG, NY = 'ONE("40c8f0")', 0, 0, 0; CY, MG, YL, RD, GN = '48d0f0', 'f050b8', 'ffd860', 'f45848', '6ce8a0'
LAMP = lambda x, y, z: [Ball((x, y, z), (2.6, 2.4, 3), G[1])]
# Bin Agal: tall brown houses leaning together, hanging lamps, and the halls of the city on older walls
BA = Style([Mat(q, boards(4, .7)) for q in ('a87850', '8c6448', 'c4986c')], ['7c4c3c', '5c4c54', 'a4643c'], door=('3c2c30',), frame='5c3c30', chimney='7c6458', storey=11, upper='6c4834', pitch=.95, square=True); s.add('agal', sheet(row(BA, 'tall gable tall wing tall corner'.split())))
def lampstreet(i, w=40, h=54): x = [-9, 9][i]; return draw(w, h, [beam((x, -6, 0), (x, -6, 38), 2.2, BRN), beam((x, -6, 37), (-x, -6, 42), 1.8, BRN), beam((-x, -6, 0), (-x, -6, 42), 2.2, BRN)] + [q for k, u in enumerate((-.55, 0, .55)) for q in (beam((u * 9, -6, 40), (u * 9, -6, 31 - k % 2 * 4), .9, BRN), Ball((u * 9, -5, 29 - k % 2 * 4), (3, 2.8, 3.6), G[1]))], i)
s.add('hanglamps', sheet([lampstreet(i) for i in range(2)]))
def hall(i, w=54, h=60):
    if i == 0: a = [box(0, -11, 44, 21, 0, 4, STONE)] + tower(0, -13, 38, 14, 4, 26, STONE) + [box(0, -13, 8, 14, 26, 38, STONE), Ball((0, -5.6, 32), (3.4, 1.2, 3.4), G[2]), box(0, -5, 8, 1.4, 4, 16, DARK)] + [box(x, -5, 3.6, 1, 14, 21, ONE('3c74d8')) for x in (-13, 13)]
    elif i == 1: a = [box(0, -11, 46, 22, 0, 4, STONE), box(0, -14, 40, 14, 4, 25, IV.with_(lit(9, 20, 4, 12, 7, 24))), gable(0, -10, 44, 21, 25, 11, COPPER, IV, 'y')] + [prism(x, -2, 2, 4, 25, W, 10) for x in (-17, -10, -4, 4, 10, 17)] + [box(0, -6, 7, 1, 4, 17, DARK)]
    else: a = [box(0, -11, 40, 20, 0, 4, STONE)] + tower(0, -12, 34, 15, 4, 22, IV) + [box(0, -12, 37, 18, 22, 24, GOLD), prism(0, -12, 9, 24, 36, IV.with_(lit(6, 11, 3, 6, 27, 35)), 14), dome(0, -12, 36, 9, COPPER)] + [box(0, -4, 7, 1, 4, 16, DARK)]
    return draw(w, h, a, i)
s.add('halls', sheet([hall(i) for i in range(3)]))
def fallen(i, w=44, h=40): return ruin(i, 'a08c78', 140, '6c9c6c')
s.add('oldwalls', sheet([fallen(i) for i in (0, 2, 5, 7)]))
# Everendel: white buildings with no corners, green roofs and water
def shellhouse(i, w=46, h=50):
    P = [lambda: [Ball((0, -13, 8), (17, 12, 16), W), Ball((-12, -7, 4), (8, 6, 9), W), Ball((3, -13, 21), (9, 7, 5), LEAF('5cac84'))], lambda: [prism(0, -13, 13, 0, 16, W, 18, r1=15), Ball((0, -13, 16), (15, 12, 8), LEAF('5cac84')), prism(8, -15, 6, 10, 33, W, 14, r1=5), Ball((8, -15, 33), (6, 5, 5), LEAF('f0b4cc'))], lambda: [Ball((-7, -12, 7), (12, 9, 14), W), Ball((9, -11, 6), (11, 8, 11), W), Ball((-7, -12, 19), (6, 5, 4), LEAF('f0b4cc')), Ball((10, -11, 15), (6, 5, 4), LEAF('5cac84'))]][i]()
    k = [(0, -1.6), (0, 0), (-7, -3.4)][i]; return draw(w, h, P + [box(k[0], k[1], 5, 2, 0, 9, Mat('88b4bc'))] + [Ball((x, k[1] - 1 - abs(x - k[0]) * .15, 10), (2.6, 1.6, 2.6), G[1]) for x in (k[0] - 7.5, k[0] + 7.5)], i)
s.add('shellhouses', sheet([shellhouse(i) for i in range(3)]))
def hospital(w=116, h=98):
    a = [Ball((-26, -32, 12), (27, 21, 24), W), Ball((26, -32, 12), (27, 21, 24), W), Ball((0, -34, 20), (24, 19, 34), W), Ball((-26, -34, 32), (15, 11, 7), LEAF('5cac84')), Ball((26, -34, 32), (15, 11, 7), LEAF('5cac84')), box(0, -14, 5, 2, 26, 44, ONE('5cc8b4')), box(0, -14, 16, 2, 32.6, 37.6, ONE('5cc8b4')), box(0, -13, 13, 4, 0, 14, Mat('88b4bc'))]
    a += [Ball((x, -12 - abs(abs(x) - 26) * .18, 13), (3.4, 2, 3.6), G[1]) for x in (-42, -34, -26, -18, 18, 26, 34, 42)] + [Ball((x, -6, 3), (6, 4, 5), LEAF(q)) for x, q in ((-46, 'f0b4cc'), (-14, '5cac84'), (14, '5cac84'), (46, 'f0b4cc'))]; return draw(w, h, a, 1)
s.add('hospital', hospital())
def academy(w=118, h=112):
    a = [prism(0, -34, 48, 0, 5, W, 24), prism(0, -36, 34, 5, 24, IV, 20, r1=30), prism(0, -36, 31, 23, 26, GOLD, 20), prism(0, -36, 22, 26, 48, IV, 18, r1=18), prism(0, -36, 19, 47, 50, GOLD, 18), prism(0, -36, 11, 50, 72, IV, 14, r1=7), Ball((0, -36, 77), (8, 7, 9), GOLD), prism(0, -36, 1.4, 84, 94, GOLD, 6, r1=.3)]
    a += ring(lambda x, y, i: [prism(x, y, 5, 5, 30 + (i % 2) * 8, IV, 10, r1=3.4), Ball((x, y, 32 + (i % 2) * 8), (4.4, 4, 5.6), GOLD)], 0, -34, 39, 25, 9, .1, math.pi - .1) + [Ball((x, -36 + 27 * math.sqrt(1 - (x / 34) ** 2), 14), (3, 1.8, 5), G[1]) for x in (-22, -12, 12, 22)] + [Ball((0, -8, 10), (6, 2.4, 11), DARK), Ball((0, -7, 21), (4, 2, 3), GOLD)]
    for t in np.arange(0, 7, .5): a.append(Ball((math.cos(t * 2) * (24 - t * 2.4), -36 + math.sin(t * 2) * (22 - t * 2.2), 26 + t * 7), (2.6, 2.4, 2.4), GOLD))
    return draw(w, h, a, 1)
s.add('academy', academy())
def basin(f, w=40, h=34): return draw(w, h, [prism(0, -11, 16, 0, 4, W, 18), prism(0, -11, 13, 3, 4.6, ONE('54b8c4'), 18), prism(0, -11, 3, 4, 12, W, 10), prism(0, -11, 6, 12, 14, W, 14)] + [Ball((9 * math.cos(t) * q, -11 + 6 * math.sin(t) * q, 14 + 10 * (1 - (2 * q - .8) ** 2) * (.7 if q > .5 else 1)), (1.2, 1.2, 1.5), ONE('f4ffff')) for t in np.arange(6) * math.pi / 3 for q in ((f / 4 + .1) % 1, (f / 4 + .6) % 1)], 1)
s.add('basin', sheet([same([basin(f) for f in range(4)])]))
# Drasin: dark towers hung with signs, the Bazaar, and the glass ring of the GMI round its Spire
def sign(i, w=42, h=72):
    B = Mat(['4c4878', '3c4470', '5c4474'][i % 3], rows(9, .6, 14)); z = [40, 54, 32, 47, 60, 26][i]; wd = [26, 20, 32, 24, 18, 34][i]; a = tower(0, -11, wd, 16, 0, z, B, seed=i, share=.75); c1, c2 = [(CY, 'ffffff'), (MG, YL), (YL, RD), (GN, CY), (MG, 'ffffff'), (RD, YL)][i]
    a += neon(-wd / 2 + 4, -2, z - 20, 4, 17, c1, c2) + neon(3, -2, 12, wd * .5, 4, c2 if i % 2 else c1, 'ffffff') + [box(3, -2.4, 6, 1, 0, 9, ONE('8cd8f0')), box(3, 0, wd * .66, 4, 9.4, 11, Mat(['c84878', '3c98c8', 'e8a040'][i % 3]))]
    if i % 2: a += [prism(wd / 4, -12, 1, z, z + 12, IRON, 6), Ball((wd / 4, -12, z + 12), (1.6, 1.6, 1.6), ONE(RD))]
    else: a += [box(-2, -12, 9, 7, z, z + 5, IRON)]
    return draw(w, h, a, i)
s.add('signs', sheet([sign(i) for i in range(6)]))
LK = Look(W, [SLATE], trim=GOLD, stone=STONE, wood=BRN, dark=DARK, cloth=('f0e4d0', 'e84c88', '40a8d8'), sail='fff4e4')
def awnings(i, w=44, h=40): q = [stall(LK, (i + k) % 3) for k in range(2)]; return place(w, h, (q[0], -7, 11), (q[1], 7, 1))
s.add('bazaar', sheet([awnings(i) for i in range(3)]))
def gmi(big=0):
    BL = Mat('4c84b8', rows(7, .6, 9)); B2 = Mat('5c9cc8', rows(7, .6, 9)); a = [prism(0, -38 - big, 56 + big * 1.4, 0, 5, Mat('5c5c80', cobbled(8)), 28)]
    def part(x, y, i): z = 30 + (i * 7 % 4) * 6; m = (BL if i % 2 else B2).with_(panes(5, 8, 3.6, 5.6, 8, z - 2, G, None, .5, x - 6)); return [prism(x, y, 10.4, 5, z, m, 10), prism(x, y, 11, z, z + 2, W, 10)]
    a += ring(part, 0, -38 - big, 42 + big * 1.5, 27 + big * 1.6, 14 + big // 5, .2, 2 * math.pi + .2) + [box(0, -5, 20, 9, 5, 26, W), box(0, 0, 11, 1.6, 5, 18, G[1])] + neon(0, .6, 20, 14, 4, CY); return a
spires(s, top=False, name='gmi', w=124, extra=gmi(), y=-38, foot=False)
giants(s, 'giant-drasin', 27, .04, 78, LINE['drasin'], seed=6, extra=gmi(), y=-38, foot=False, cracks=4, fade_=30)
def screen(w=52, h=92): return draw(w, h, tower(0, -12, 26, 16, 0, 72, Mat('4c4878', rows(9, .6, 14)), share=.6) + neon(0, -3, 40, 18, 24, CY, 'ffffff') + neon(0, -3, 26, 18, 6, MG, YL) + [prism(0, -12, 2, 72, 86, IRON, 8, r1=.4)], 1)
s.add('screen', screen())
# The Desolation: a dead city, Cerise with its lights on, and metal corn
CON = Mat('8c908c', brick(9, 9, .5)); CON2 = Mat('9c948c', brick(9, 9, .5))
def husk(i, w=44, h=74):
    r = np.random.default_rng(i + 5); z = [52, 34, 44, 22, 60][i]; wd = [24, 30, 20, 34, 18][i]; H = (CON if i % 2 else CON2).with_(panes(6, 8, 3.6, 5, 3, 99, (DARK, DARK, DARK), None, 0, -wd / 2 + 1)); a = [box(-wd / 4, -12, wd / 2, 16, 0, z, H), box(wd / 4, -12, wd / 2, 16, 0, z * r.uniform(.5, .75), H), rock(wd / 4, -12, wd / 3, 9, CON, i + 3, z0=z * .5)]
    return draw(w, h, a + [rock(r.uniform(-14, 14), -2, 5, 5, CON, i + k * 5, 8) for k in range(3)] + [beam((wd / 4 + d, -12, z * .5), (wd / 4 + d + 2, -11, z * .5 + 14), 1., RUST) for d in (-3, 3)], i)
s.add('husks', sheet([husk(i) for i in range(5)]))
def deco(i, w=46, h=62):
    m = Mat(['a89c98', '94a09c', 'b0a898', '9c9ca8'][i]); z = [30, 24, 38, 27][i]; a = tower(0, -11, 30, 16, 0, z, m, W, i, share=.8) + tower(0, -12, 14, 14, z, z + 10, m, W, i, share=.8) + [box(0, -3, 5, 3, 0, z + 14, W), prism(0, -12, 1, z + 10, z + 20, IRON, 6)] + [box(x, -2.6, 9, 1, 0, 9, G[1]) for x in (-9, 9)] + [box(0, -1, 30, 4, 10, 12, ONE('d83c3c'))] + neon(-12, -2, z - 9, 4, 8, RD); return draw(w, h, a, i)
s.add('deco', sheet([deco(i) for i in range(4)]))
def wreck(big=0):
    """The Visitor's Center: beast shells, factory ribs and barricades heaped about the Spire."""
    SH = Mat('b4a48c', rows(6, 1)); a = [prism(0, -30 - big, 47 + big * 1.4, 0, 4, CON, 20)]
    def part(x, y, i):
        k = i % 4
        if k == 0: return [Ball((x, y, 5), (13, 9, 17), SH), Ball((x, y + 7.4, 7), (4, 2.4, 6), DARK)]
        if k == 1: return [box(x, y, 17, 12, 4, 22 + i % 3 * 5, CON2.with_(panes(5, 8, 3, 4, 7, 40, (DARK, DARK, DARK), None, 0, x - 7)))] + [beam((x + d, y, 20), (x + d + 2, y, 36 + d), 1.4, RUST) for d in (-5, 0, 5)]
        if k == 2: return [box(x, y, 19, 9, 4, 13, IRON), box(x + 1, y + 1, 17, 8, 13, 21, Mat('a4584c', rows(4, .8))), box(x + 2, y + 5.4, 9, .8, 14, 19, ONE('e0c048'))]
        return [q for d in (-7, 0, 7) for q in (beam((x + d - 3, y, 3), (x + d + 3, y, 26), 2, RUST), beam((x + d + 3, y, 3), (x + d - 3, y, 24), 2, IRON))] + [box(x, y + 1, 18, 2, 8, 12, BRN)]
    a += ring(part, 0, -30 - big, 36 + big * 1.6, 25 + big * 1.7, 12 + big // 5, .55, .55 + 2 * math.pi); return a + [box(0, 3, 13, 8, 0, 14, CON), box(0, 7.4, 8, 1, 0, 11, DARK), box(0, 7.8, 22, .8, 14, 18, ONE('e0c048')), box(4, 8.4, 7, .6, 14.8, 17, DARK)]
spires(s, top=False, name='visitors', w=110, extra=wreck(), y=-30, foot=False)
giants(s, 'giant-lost', 27, .04, 92, LINE['lost'], seed=7, extra=wreck(), y=-30, foot=False, cracks=8, fade_=30)
def corn(i, w=32, h=34):
    r = np.random.default_rng(i); M = Mat('98a4b0', light=1.4); a = []
    for k in range(7): x, y = -12 + k * 4 + r.uniform(-1, 1), -4 - (k % 3) * 5; z = r.uniform(17, 24); a += [beam((x, y, 0), (x, y, z), 1.6, M), beam((x, y, z * .5), (x + 4, y, z * .75), 1.2, M), beam((x, y, z * .4), (x - 4, y, z * .62), 1.2, M), Ball((x + 1, y + .6, z * .72), (1.6, 1.4, 3), Mat('e0b850'))]
    return draw(w, h, a, i)
s.add('corn', sheet([corn(i) for i in range(3)]))
def car(i, w=32, h=18): m = [Mat('a85c50'), Mat('6c8c94'), Mat('b0a484')][i]; return feet(draw(w, h, [box(0, -5, 24, 9, 2, 7, m, [.1, -.3, .5][i]), box(-1, -5, 13, 8, 7, 11, G[0], [.1, -.3, .5][i]), box(-1, -5, 11, 7.4, 11, 12, m, [.1, -.3, .5][i])] + [prism(x, -.4, 2.2, 0, 3, DARK, 8) for x in (-7, 7)], i))
s.add('cars', sheet([car(i) for i in range(3)]))
def mall(w=108, h=60): return draw(w, h, [box(0, -26, 92, 40, 0, 20, CON2), box(0, -26, 94, 42, 19, 21, CON), box(0, -5, 34, 8, 0, 28, W), box(0, -.8, 22, 1.4, 0, 14, DARK), box(-32, -6, 20, 2, 4, 13, DARK), box(32, -6, 20, 2, 4, 13, DARK), box(-26, -30, 20, 14, 21, 26, IRON), box(24, -30, 14, 12, 21, 25, IRON), box(0, -.4, 24, 1, 18, 25, ONE('e0d070')), box(5, .2, 10, .8, 19.6, 23.4, DARK)], 1)
s.add('mall', mall())
def lamp(q, post): return draw(16, 34, [beam((0, -3, 0), (0, -3, 20), 1.7, post), Ball((0, -3, 24), (4, 3.6, 4.6), q), prism(0, -3, 2.6, 27, 29, post, 8, r1=.4)], foot=2)
s.add('lamp', lamp(G[1], IRON)); s.add('ship', sheet([[ship('4c4878', 'c8b490', f) for f in range(4)]])); s.add('pod', sheet([[feet(draw(26, 14, [Ball((0, -5, 6), (10, 4, 4), Mat('88b4bc')), Ball((3, -4, 8), (4, 3, 2.4), G[1]), Ball((-10, -5, 6), (2, 1.4, 1.4), ONE(CY if f % 2 else 'ffffff'))], 1, foot=0)) for f in range(4)]]))
# Anos, the old north of the borough: gothic houses, and the temples in a bowl about a Spire that is dead
STONE, IV, SL = Mat('8c8494', brick(8, 4, .6)), Mat('dcd0b4'), Mat('4c4458', rows(3, 1)); s.add('old', cobbles('7c7484', 201)); side(s, 'old', '484454', '6c6474', 240); s.add('rim-old', edge(['a49cb0'], 232))
def temples(big=0):
    RF = [Mat(q, rows(3, 1)) for q in ('8c4c54', '4c6c8c', '6c8c5c')] + [GOLD]; BN = ['f0a848', 'e8586c', '58b4e0', '8cd07c', 'c07ce0']
    a = [prism(0, -34 - big, 54 + big * 1.5, 0, 4, STONE, 28), prism(0, -34 - big, 47 + big * 1.5, 4, 5, Mat('a49cb0', cobbled(7)), 28)]
    a += ring(lambda x, y, i: [box(x, y, 11, 9, 5, 14, IV), hip(x, y, 14, 12, 14, 6, RF[(i + 1) % 4])], 0, -34 - big, 27 + big * 1.5, 18 + big * 1.5, 7 + big // 5, .6, .6 + 2 * math.pi)
    return a + ring(lambda x, y, i: [box(x, y, 14, 11, 5, 24, IV), box(x, y + 5.7, 4, 1, 5, 14, DARK), box(x + 5, y + 6, 3, .8, 10, 23, ONE(BN[i % 5])), hip(x, y, 18, 15, 24, 11, RF[i % 4])], 0, -34 - big, 44 + big * 1.6, 28 + big * 1.7, 9 + big // 4, .35, .35 + 2 * math.pi) + [q for x in (-9, 9) for q in flame(x, -2, 5, .8)]
spires(s, top=False, live=False, name='dormant', w=116, extra=temples(), y=-34, foot=False)
giants(s, 'giant-dead', 23, .04, 88, None, seed=8, extra=temples(), y=-34, foot=False, cracks=7, fade_=30)
OT = Style([Mat(q, boards(4, .7)) for q in ('8c8090', '746c7c', '9c8c84')], ['4c4458', '5c4c50', '3c4c5c'], door=('2c2430',), frame='4c4048', chimney='6c6470', upper='544854', pitch=1.05, square=True); s.add('oldtown', sheet(row(OT, 'tall gable wing tall left'.split(), 2)))
def pillar(w=54, h=80):
    """The Pillar of Freedom: a round column of polished granite cut with names, and torches about it."""
    GR = Mat('5c6070', light=1.25); r = np.random.default_rng(2); a = [prism(0, -14, 22, 0, 3, STONE, 20), prism(0, -14, 16, 3, 6, STONE, 20), prism(0, -14, 11, 6, 9, STONE, 20), prism(0, -14, 7.4, 9, 62, GR, 16), prism(0, -14, 8.4, 61, 64, GOLD, 16)]
    a += [box(x, -6.9 - abs(x) * .22, r.uniform(1.2, 2.4), .8, z, z + 1, Mat('c8ccd8')) for z in range(13, 59, 3) for x in (-4, -1, 2, 4.6) if r.random() < .8]
    return draw(w, h, a + [q for x, y in ((-20, -8), (20, -8), (-10, -.5), (10, -.5)) for q in [beam((x, y, 0), (x, y, 9), 1.6, IRON)] + flame(x, y, 9, .7)], 1)
s.add('pillar', pillar())
def court(w=116, h=112):
    """The Grand Courthouse: bare dark stone, gothic towers, a scale over the door."""
    a = [box(0, -28, 96, 48, 0, 5, STONE), box(0, -34, 40, 34, 5, 50, STONE.with_(lit(9, 22, 4, 14, 12, 46))), gable(0, -34, 44, 38, 50, 24, SL, STONE, 'y')]
    for x in (-32, 32): a += [box(x, -34, 26, 30, 5, 32, STONE.with_(lit(8, 14, 3.4, 9, 10, 30))), gable(x, -34, 30, 34, 32, 13, SL, STONE, 'y')]
    for x in (-21, 21): a += [box(x, -14, 10, 10, 5, 62, STONE), prism(x, -14, 7.4, 62, 92, SL, 4, r1=.4, a=math.pi / 4), box(x, -8.6, 3, 1, 40, 56, G[1])]
    return draw(w, h, a + [box(0, -15.6, 10, 2, 5, 24, DARK), Ball((0, -15.4, 24), (5, 1.4, 5), DARK), box(0, -15, 1.6, 1, 34, 48, GOLD), box(0, -15, 16, 1, 45, 46.4, GOLD), Ball((-8, -14.6, 40), (3, 1, 2), GOLD), Ball((8, -14.6, 40), (3, 1, 2), GOLD)] + [box(0, -4 + k * 2.4, 24 - k * 2, 2.6, 0, 5 - k * 1.5, STONE) for k in range(3)], 1)
s.add('court', court())
def stage(w=112, h=70):
    """The Grand Stage: an open amphitheatre in an old ruin, its steps round a lit stage."""
    a = [prism(0, -32, 50, 0, 5, STONE, 28)] + [q for k in range(5) for q in ring(lambda x, y, i: [box(x, y, 14 - k * .8, 7, 5, 26 - k * 4.6, [IV, STONE][k % 2])], 0, -34, 46 - k * 6, 29 - k * 4, 13, math.pi * .98, math.pi * 2.02)]
    a += [prism(0, -22, 19, 5, 9, BRN, 20), box(0, -31, 30, 2, 9, 22, Mat('8c3444', boards(4, .9)))] + [prism(x, -30, 2.4, 9, 30, IV, 10) for x in (-19, 19)] + [box(0, -30, 44, 4, 30, 34, GOLD)] + [prism(x, -6 + abs(x) * -.12, 3, 0, z, IV, 10) for x, z in ((-44, 26), (-34, 15), (34, 22), (44, 12))] + [Ball((x, -5 - abs(x) * .3, 10), (2, 1.6, 2), G[1]) for x in (-14, -7, 0, 7, 14)]
    return draw(w, h, a, 1)
s.add('stage', stage())
def oubliette(w=112, h=66):
    """The Oubliette: a low bunker behind iron fences and hard white lamps."""
    CO, WH = Mat('787c88', rows(9, .6, 16)), ONE('f4fcff'); a = [box(0, -28, 98, 48, 0, 2, Mat('54545c'))] + [box(0, -30, 70, 30, 2, 18, CO), box(-20, -32, 22, 20, 18, 27, CO), box(18, -32, 28, 18, 18, 24, CO), box(0, -14.6, 8, 1.4, 2, 13, IRON), box(0, -14.4, 60, 1, 14.4, 15.8, ONE('f04848'))]
    a += [box(x, -4, 1, 1, 2, 12, IRON) for x in range(-47, 48, 5) if abs(x) > 6] + [box(x, -28, 1, 48, 10, 11, IRON) for x in (-48, 48)] + [box(x, -4, 41, .8, 10, 11, IRON) for x in (-27, 27)] + [q for x in (-47, -8, 8, 47) for q in (box(x, -4, 2, 2, 2, 28, IRON), box(x, -3.4, 6, 3, 28, 31, WH))]
    return draw(w, h, a, 1)
s.add('oubliette', oubliette())
def lantern(w=52, h=54): return draw(w, h, [box(0, -12, 42, 22, 0, 3, STONE), box(0, -13, 36, 16, 3, 28, Mat('74543c', boards(4, .7))), gable(0, -13, 40, 20, 28, 13, SL, BRN, 'y'), box(0, -4, 26, 5, 14, 17, Mat('8c3444')), box(0, -4.4, 9, 1, 3, 13, G[1])] + [q for x in (-15, -9, 9, 15) for q in (Ball((x, -3, 20), (2.4, 2, 3), G[1]), Ball((x, -2, 9), (2, 1.8, 2.6), G[1]))], 1)
s.add('lantern', lantern())
# Drasin's race track and its ballroom
def track(w=126, h=80):
    """The Golden Road: a loop of black road with gold edges, stands and big screens."""
    GD, RO, ST = ONE('f0b848'), Mat('34343c'), Mat('5c5888', rows(5, .7)); pts = [(-44, -10), (-20, -6), (0, -14), (20, -5), (45, -10), (50, -26), (36, -36), (20, -30), (6, -42), (-14, -50), (-40, -46), (-52, -30), (-44, -10)]
    a = [slab([(-58, -4), (58, -4), (60, -30), (46, -54), (-46, -56), (-60, -34)], 0, 3, Mat('54507c'))]; seg = list(zip(pts, pts[1:]))
    a += [beam((*p, 2.0), (*q, 2.0), 11.5, GD) for p, q in seg] + [Ball((*p, 2.0), (5.8, 5.8, 2.6), GD) for p in pts] + [beam((*p, 3.4), (*q, 3.4), 9, RO) for p, q in seg] + [Ball((*p, 3.4), (4.6, 4.6, 5), RO) for p in pts]
    for x, y, n in ((-22, -27, 26), (16, -51, 26)): a += [box(x, y + k * 2.4, n, 2.6, 3, 19 - k * 4, ST) for k in range(4)] + [box(x, y - 2, n + 2, 2, 19, 21, IRON)]
    return draw(w, h, a + neon(-22, -28, 24, 26, 9, CY, 'ffffff') + neon(17, -52, 24, 26, 9, MG, YL) + [box(33, -20, 9, 7, 3, 26, ST)] + neon(33, -16, 12, 24, 7, YL, 'ffffff'), 1)
s.add('track', track())
def ballroom(w=62, h=64): return draw(w, h, [prism(0, -15, 27, 0, 4, Mat('4c4878'), 20), prism(0, -15, 22, 4, 22, Mat('5c4878', panes(6, 14, 3.4, 11, 6, 20, G, None, .8)), 18), prism(0, -15, 24, 22, 25, ONE(MG), 20), dome(0, -15, 25, 21, Mat('b4c4e0', panes(6, 6, 4.8, 4.8, 24, 50, G, None, .55)), .9, .95), Ball((0, -15, 49), (4, 4, 4), ONE('ffffff')), box(0, 5.6, 9, 3, 0, 14, ONE(MG)), box(0, 7, 6, 1.4, 0, 12, DARK)], 1)
s.add('ballroom', ballroom())
def precinct(w=54, h=46): return draw(w, h, [box(0, -12, 48, 23, 0, 3, STONE), box(0, -13, 42, 17, 3, 24, Mat('a49c94', brick(8, 4, .5)).with_(lit(7, 9, 3.6, 5, 6, 23))), box(0, -13, 45, 20, 24, 27, IV), box(0, -4, 8, 1.4, 3, 14, DARK), box(0, -3.6, 14, 1.2, 15, 19, ONE('3c74d8')), box(-12, -14, 9, 7, 27, 32, IRON)], 1)
s.add('precinct', precinct())
def council(w=126, h=124):
    """The Council Building: towers of glass and steel, and two arms that sweep out to the road."""
    GL = Mat('7cb4cc', panes(7, 8, 5.4, 6.2, 5, 96, G, None, .45)); ST = Mat('c8ccd4', rows(8, .5)); a = [prism(0, -38, 54, 0, 4, ST, 28)]
    a += [q for sg in (-1, 1) for k in range(5) for x, y in [(sg * (18 + k * 7), -46 + k * k * 1.75 + k * 3)] for q in (box(x, y, 11, 13, 4, 32 - k * 3.4, GL), box(x, y, 12.4, 14.4, 32 - k * 3.4, 34 - k * 3.4, ST))]
    a += [prism(0, -46, 15, 4, 68, GL, 18), prism(0, -46, 16.4, 67, 70, GOLD, 18), prism(0, -46, 9, 70, 78, GL, 14), prism(0, -46, 1.2, 78, 92, ST, 6), box(-15, -42, 12, 14, 4, 48, GL), box(15, -42, 12, 14, 4, 56, GL), box(-15, -42, 13.4, 15.4, 48, 50, ST), box(15, -42, 13.4, 15.4, 56, 58, ST), box(0, -29, 24, 6, 4, 14, ST), box(0, -25.6, 10, 1.4, 4, 12, G[1])]
    return draw(w, h, a, 1)
s.add('council', council())
s.weigh('deco', 5); s.weigh('awnings', 2); s.night('windows', LIT); s.write(118)
YAML = HEAD(SID, 'Second Shell', 'Science Fiction, Cyberpunk, Fantasy, Adventure')
YAML += ground('pool', 'pool, water, river, lake', category='water', frames=4, liquid=True, bank=None) + ground('falls', 'falls, waterfall', tiles='pool', category='water', cliff='pool-fall', bank=None, frames=4)
J = []
def pl(id_, types, *a, **k): t = plate(id_, types, *a, joins=', '.join(J), **k); J.append(id_); return t
YAML += pl('blight', 'blight, withering', 'dust', category='ground', tags='danger', scatter=[sc('pebbles', 4, count=3, chance=.3)], cover=[c('corn', category='plants', variants=3, chance=.34, stray=4, shadow='cast')]).rstrip('}\n ') + ', light: { colour: "#4aa8e8", reach: 1.4 } }\n'
YAML += pl('dust', 'wasteland, dust, ground, rubble', rim=None, scatter=[sc('pebbles', 4, count=3, chance=.35)], cover=[c('deadwood', category='plants', tags='[trees]', variants=4, frames=4, chance=.07, stray=6, shadow='cast'), c('cars', category='vehicles', variants=3, chance=.05, stray=6, shadow='cast')])
YAML += pl('green', 'park, grass, garden, plains', rim='rim-green', scatter=meadow(3, 1), cover=[c('trees', category='plants', tags='[trees]', variants=9, kinds=3, frames=4, chance=.24, shadow='cast', stray=5), c('hedge', category='plants', variants=1, chance=.1, shadow='cast', stray=3)]) + ground('grove', 'orchard, forest, wood', on='green', category='plants', tags='trees', cover=[c('trees', variants=9, kinds=3, frames=4, chance=.9, shadow='cast', stray=4, between=True)])
YAML += pl('brown', 'old-street, square, plaza, city', rim='rim-brown', tags='paved') + pl('old', 'old-town', rim='rim-old', tags='paved') + pl('white', 'white-court, court', rim='rim-white', straight=True, tags='paved') + pl('neon', 'neon-street, promenade', rim='rim-neon', straight=True, tags='paved') + pl('deck', 'span, platform', rim='rim-deck', straight=True, tags='metal, bridge')
L = lambda z, r: f'[[0, -{z}, {r}]]'
YAML += one('agal', 'townhouse, houses, house, home', 'brown', c('agal', variants=6, shadow='cast', light=L(10, 50)), category='homes') + one('lampstreet', 'lamp-street', 'brown', c('hanglamps', variants=2, shadow='cast', light=L(28, 64)), category='objects', tags='light') + one('council', 'council, government, palace', 'brown', c('council', landmark=True, shadow='cast', light=L(34, 96))) + one('hall', 'hall, library, museum', 'brown', c('halls', variants=3, shadow='cast', light=L(14, 56))) + one('oldwalls', 'ruins, old-walls', 'brown', c('oldwalls', variants=4, shadow='cast'), category='monuments', tags='ruined')
YAML += one('lantern', 'lantern-stage', 'old', c('lantern', shadow='cast', light=L(14, 60)), category='buildings') + one('track', 'race-track', 'neon', c('track', landmark=True, shadow='cast', light=L(22, 96))) + one('ballroom', 'ballroom, nightclub', 'neon', c('ballroom', shadow='cast', light=L(26, 80)))
YAML += one('precinct', 'precinct', 'brown', c('precinct', shadow='cast', light=L(10, 60))) + one('stage', 'stage, theatre', 'brown', c('stage', landmark=True, shadow='cast', light=L(18, 90))) + one('oldhouse', 'old-house', 'old', c('oldtown', variants=5, shadow='cast', light=L(10, 46)), category='homes') + one('dormant', 'dormant-spire, temple-circle, temple', 'old', c('dormant', landmark=True, shadow='cast', light='[[-9, -8, 60], [9, -8, 60]]'), category='monuments', tags='sacred')
YAML += one('courthouse', 'courthouse', 'old', c('court', landmark=True, shadow='cast', light=L(24, 90))) + one('pillar', 'pillar-of-freedom, monument', 'green', c('pillar', shadow='cast', light='[[0, -12, 70]]'), category='monuments') + one('oubliette', 'oubliette, prison', 'old', c('oubliette', landmark=True, shadow='cast', light=L(24, 96)))
YAML += one('shellhouse', 'white-house, clinic', 'white', c('shellhouses', variants=3, shadow='cast', stray=2, light=L(10, 46)), category='homes') + one('hospital', 'hospital', 'white', c('hospital', landmark=True, shadow='cast', light=L(24, 90))) + one('academy', 'academy, school', 'green', c('academy', landmark=True, shadow='cast', light=L(24, 90)), tags='learning') + one('basin', 'fountain', 'white', c('basin', frames=4, shadow='cast'), category='monuments')
YAML += one('sign', 'neon-tower, shops, shop, building', 'neon', c('signs', variants=6, shadow='cast', light=L(18, 66)), tags='shop') + one('bazaar', 'bazaar, market, stalls', 'neon', c('bazaar', variants=3, shadow='cast', light=L(12, 46)), tags='shop') + one('gmi', 'gmi-ring', 'neon', c('gmi', landmark=True, frames=4, shadow='cast', light=L(24, 96))) + one('screen', 'screen-tower', 'neon', c('screen', shadow='cast', light=L(50, 90)))
YAML += one('husk', 'husk, dead-city', 'dust', c('husks', variants=5, shadow='cast', stray=2), tags='ruined') + one('deco', 'deco-house, town, village', 'dust', c('deco', variants=4, shadow='cast', light=L(12, 60)), category='homes') + one('visitors', 'visitors-center', 'dust', c('visitors', landmark=True, frames=4, shadow='cast', light=L(12, 90))) + one('mall', 'mall, backrooms', 'dust', c('mall', landmark=True, shadow='cast')) + one('stand', 'farm-stand', 'dust', c('bazaar', variants=3, shadow='cast', light=L(12, 40)), tags='shop') + one('corn', 'metal-corn, corn, farmland', 'blight', c('corn', variants=3, shadow='cast', between=True), category='plants')
YAML += one('lamps', 'lamp', 'brown', c('lamp', shadow='cast', light=L(22, 50)), category='objects') + one('spire', 'spire, tower', 'deck', c('spire', landmark=True, frames=4, shadow='cast', light='[[0, -60, 96], [0, -20, 90]]'), category='monuments', tags='power')
jn = 'agal, lampstreet, spire, council, hall, neon, white, deck'
YAML += giant_grounds(dict(bin='deck', ever='white', drasin='neon', lost='dust', dead='old'), 'bin', 'ever', 'drasin', 'lost', 'dead')
YAML += 'ways:\n' + way('street', 'road, street', 'asphalt', 14, 'deco, visitors, spire, mall, stand') + way('path', 'path, trail', 'path', 11, 'shellhouse, hospital, academy, basin, spire, street')
YAML += ROOMS('square', 'path', 'park, orchard', 'agal, hall', 'agal', 'lamp') + NIGHT_ + """sky:
  - { id: ship, name: Airships, file: ship, frames: 4, speed: 0.6, height: 3 }
  - { id: pod, name: Flying cars, file: pod, frames: 4, speed: 1.6, height: 2 }
"""
