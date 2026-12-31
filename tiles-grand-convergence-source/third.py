"""The Third Shell: Apiaxtlan and its lake, Delerath and the river Sheaf, Charnel and the Skorch."""
from plates import *
OUT = sys.argv[1]; SID = 'third-shell'; s = Set(f'{OUT}/tiles/{SID}', (*GLASS, 'f45cc8', 'ffd4f4')); LEAF = lambda q: leaves(q, .1, 2)
s.add('terrace', flags('c8b48c', 202, cell=16, low=3., wide=1.1, dark=1.2, contrast=(.6, 1.06))); s.add('green', grass('48a08c', 203, low=2.7, tufts=150)); s.add('gloom', cobbles('3c4844', 204)); s.add('iron', deck('5c5054', 105)); s.add('sand', dunes('d8a850', 206)); s.add('sandstone', flags('c08c54', 207, cell=16, low=2.9, wide=1.2, dark=1.)); s.add('deck', deck('767c90', 208))
s.add('lake', water('2c8ca4', 209, glint='c4f4f0', count=90)); s.add('lake-fall', fall('2c8ca4', 210)); s.add('molten', water('f07c28', 109, glint='fff0a0', count=70)); s.add('molten-fall', fall('f07c28', 111)); s.add('sheaf', water('8c5c3c', 113, glint='e0b070', count=60)); s.add('sheaf-fall', fall('8c5c3c', 114))
for n, rk, lp in (('terrace', '6c6458', 'b4a078'), ('green', '4c5c5c', '40907c'), ('gloom', '2c3034', '3c4844'), ('iron', '44383c', '746468'), ('sand', '8c643c', 'c89848'), ('deck', '4c4c60', '8c90a4')): side(s, n, rk, lp, 220 + len(n) * 3 + ord(n[0]))
s.add('rim-green', edge(['7cccb0'], 230)); s.add('rim-deck', edge(['a8b0c4'], ragged=0)); s.add('rim-sand', edge(['f4d080'], 231)); s.add('rim-gloom', edge(['b43c4c'], ragged=0)); s.add('rim-terrace', edge(['ecdcb0'], ragged=0))
road(s, 'path', 'a8987c', '6c6050', 233); road(s, 'track', 'b88848', '8c6434', 234); plank(s, 'jetty', '8c7054', '5c4838', 5); plank(s, 'gantry', '8c8084', '4c4448', 4); plank(s, 'arch', 'a07850', '545c68', 6); plank(s, 'rail', '5c5c6c', 'c4ccd8', 4)
small_things(s, '409480', [('tulip', 'f0a848', None), ('spike', 'e86c84', None)], [('bonnet', '9ce8d8')], stone='8c8478')
s.add('ferns', grove([('palm', '3c9c84'), ('oak', '48a88c')], seed=240)); s.add('dry', sheet([dry(i, 241, 'd8a850', 'b07c48', '7c8c5c', 'e0c878') for i in (2, 5, 6, 7)]))
spires(s, top=False)
for n_, k_ in (('dele', 1), ('ever', 2), ('drasin', 3)): giants(s, 'giant-' + n_, 35, .04, 90, LINE[n_], seed=k_ + 20, cracks=4, fade_=34)
W, IV, GOLD, STONE, BRN, DARK, IRON = Mat('e8ecf0', light=1.06), Mat('dcd0b4'), Mat('e8b048', light=1.35), Mat('8c8494', brick(8, 4, .6)), Mat('74543c', boards(3)), Mat('241c2c'), Mat('646c7c', rows(7, .8, 12)); TERR = Mat('c8b48c', brick(8, 4, .5)); TEAL = Mat('2c98a0', rows(3, .8)); SAND = Mat('c08c54', brick(9, 5, .7)); BLACK = Mat('38343c', brick(8, 4, .7)); RED, CY = ONE('f04848'), ONE('70dcf8')
BLUE = Mat('5c84a8', rows(7, .6, 10))
# Apiaxtlan: stepped terraces, green roofs and water running down them
def stepped(i, w=48, h=46):
    k = [3, 2, 4][i]; a = []; 
    for j in range(k): r = 20 - j * 4.4; z = j * 7; a += [box(0, -13 - j, 2 * r, 1.5 * r, z, z + 7, TERR.with_(lit(6, 7, 2.6, 3.4, z + 2, z + 6, .7, -r + 2, TERR.tex, i))), box(0, -13 - j, 2 * r + 1, 1.5 * r + 1, z + 6.2, z + 7.4, TEAL if (i + j) % 2 else GOLD)]; a += [Ball((s_ * (r - 2), -13 - j + .7 * r, z + 8), (2.6, 2, 2.4), LEAF('409480')) for s_ in (-1, 1)]
    return draw(w, h, a + [box(0, -13 + 1.5 * 10 + 1, 5, 1.4, 0, 6, DARK), box([7, -7, 9][i], -13 + 15.6, 3, 1, 0, 7, ONE('70d4d0'))], i)
s.add('stepped', sheet([stepped(i) for i in range(3)]))
def hive(w=120, h=112):
    a = []
    for j in range(6): r = 47 - j * 7.4; z = j * 12; a += [prism(0, -34, r, z, z + 12, TERR.with_(panes(8, 12, 4.4, 6, z + 3, z + 10, G, None, .75, 0, TERR.tex, None, j)), 6), prism(0, -34, r + 1.4, z + 11, z + 13, GOLD if j % 2 else TEAL, 6)]
    a += [prism(0, -34, 7, 72, 82, GOLD, 6, r1=4), Ball((0, -34, 86), (6, 5, 6), CY)] + [box(x, -34 + (47 - 7.4 * j) * .87, 4, 1.4, j * 12, j * 12 + 12, ONE('70d4d0')) for x in (-15, 15) for j in range(4)] + [box(0, 6, 13, 3, 0, 16, GOLD), box(0, 7, 8, 2, 0, 12, DARK)]; return draw(w, h, a, 1)
s.add('hive', hive())
def dockhouse(i, w=46, h=42): z = [6, 8, 7][i]; return draw(w, h, [box(x, y, 2, 2, 0, z, BRN) for x in (-14, 0, 14) for y in (-15, -4)] + [box(0, -10, 34, 18, z, z + 2, BRN), box(-3, -11, 22, 12, z + 2, z + 13, IV.with_(lit(7, 11, 3, 4, z + 5, z + 12, .7, -12))), gable(-3, -11, 27, 17, z + 12, 9, TEAL, IV)] + [box(11 + d, -5, 4, 4, z + 2, z + 6, BRN) for d in (0, 4)] + [beam((16, -3, z), (16, -3, z + 14), 1.4, BRN), Ball((16, -3, z + 15), (2.2, 2, 2.6), G[1])], i)
s.add('dockhouses', sheet([dockhouse(i) for i in range(3)]))
def boat(f, w=40, h=38): d = [0, 1, 0, -1][f]; return feet(draw(w, h, [slab([(-14, -11), (9, -12), (16, -7), (9, -2), (-14, -3)], 0, 5, BRN), beam((-1, -7, 5), (-1 + d * .3, -7, 32), 1.6, BRN), Hull([((0, 1, 0), -4), ((0, -1, 0), 6), ((1, 0, .5), 12 + 9), ((-1, 0, .1), 11), ((0, 0, 1), 29), ((0, 0, -1), -9)], Mat('e8c078', boards(5, .7)))], 1, foot=0))
s.add('boat', sheet([[boat(f) for f in range(4)]]))
def pipeworks(w=100, h=74): return draw(w, h, tower(0, -26, 44, 28, 0, 30, TERR) + [box(0, -26, 48, 32, 30, 33, TEAL)] + [q for x in (-36, 36) for q in (prism(x, -22, 12, 0, 24, IRON, 14), prism(x, -22, 10.6, 24, 25, ONE('70d4d0'), 14))] + trunkline([(-36, -8, 12), (-20, -4, 12), (-20, -4, 24), (0, -8, 24), (20, -4, 24), (20, -4, 12), (36, -8, 12)], 5, TEAL) + [box(0, -10, 10, 3, 0, 13, DARK)], 1)
s.add('pipeworks', pipeworks())
# Charnel: black gothic towers under red neon
def gothic(i, w=44, h=84):
    z = [42, 56, 34, 50, 28][i]; wd = [22, 17, 28, 20, 30][i]; m = BLACK; a = tower(0, -11, wd, 16, 0, z, m, seed=i, h=6, pz=11, share=.35) + [gable(0, -11, wd + 2, 18, z, wd * .75, Mat('2c2834', rows(3, 1)), BLACK, 'y')] + [q for x in (-wd / 2, wd / 2) for q in (box(x, -4, 3.4, 4, 0, z + 2, BLACK), prism(x, -4, 2.4, z + 2, z + 14, BLACK, 4, r1=.3))]
    a += neon([-4, 3, -8, 4, 8][i], -2, z * .45, [4, 3.4, 7, 4, 9][i], z * .33 if i % 3 != 2 else 5, ['f04848', 'e84c9c', 'f04848', '5ce0a0', 'f04848'][i], 'ffd8c8') + [box(0, -2.6, 6, 1, 0, 9, RED if i % 2 else DARK), Ball((0, -2.4, z + 6), (3.4, 1, 3.4), RED)]; return draw(w, h, a, i)
s.add('gothics', sheet([gothic(i) for i in range(5)]))
def cathedral(w=118, h=130):
    RF = Mat('2c2834', rows(3, 1)); a = [box(0, -30, 92, 50, 0, 4, BLACK), box(0, -34, 40, 40, 4, 50, BLACK.with_(lit(9, 20, 4, 13, 12, 48, .4))), gable(0, -34, 44, 44, 50, 26, RF, BLACK, 'y')] + [box(s_ * 28, -34, 18, 36, 4, 28, BLACK.with_(lit(6, 24, 3.4, 10, 9, 27, .4, 1))) for s_ in (-1, 1)] + [hip(s_ * 28, -34, 20, 38, 28, 8, RF) for s_ in (-1, 1)]
    for x in (-23, 23): a += [box(x, -12, 14, 14, 4, 70, BLACK), prism(x, -12, 9.6, 70, 106, RF, 4, r1=.4, a=math.pi / 4), box(x, -4.6, 3.4, 1, 50, 66, RED), box(x, -4.6, 3, 1, 26, 40, RED)]
    a += [Ball((0, -13, 46), (9.4, 2, 9.4), RED), Ball((0, -12.4, 46), (6, 2, 6), ONE('ffd8c8')), Ball((0, -12, 46), (3, 2.4, 3), RED), box(0, -12, 13, 3, 4, 24, DARK), Ball((0, -12, 24), (6.5, 2, 6), DARK), box(-4.4, -10, 1, 1, 4, 22, RED), box(4.4, -10, 1, 1, 4, 22, RED)] + neon(0, -10, 31, 22, 3, 'e84c9c'); return draw(w, h, a, 1)
s.add('cathedral', cathedral())
def hellpit(f, w=116, h=84):
    """The Hellpit: a round stadium of stone and steel, open to the sky, with skulls on its towers."""
    SK = Mat('e4dcc8', light=1.08); a = [prism(0, -34, 50, 0, 18, BLACK, 24), prism(0, -34, 46, 18, 20, IRON, 24)] + [prism(0, -34, 42 - k * 4, 19 - k * 2, 20.4 - k * .01, [DARK, IRON][k % 2], 24) for k in range(4)] + [prism(0, -34, 27, 20.4, 20.8, Mat('c89c68'), 24), Ball((6, -30, 20.8), (7, 4, .5), ONE('a83438')), Ball((-9, -38, 20.8), (5, 3, .5), ONE('a83438'))]
    def post(x, y, i): return [box(x, y, 9, 8, 0, 34, BLACK), prism(x, y, 6, 34, 42, IRON, 4, r1=.6, a=math.pi / 4), Ball((x, y + 4.6, 26), (3.8, 1.8, 3.8), SK), box(x, y + 5, 3.4, 1.4, 20, 23, SK), Ball((x - 1.4, y + 6.4, 26), (1, .7, 1.1), DARK), Ball((x + 1.4, y + 6.4, 26), (1, .7, 1.1), DARK)] + flame(x, y, 40, .8 + .2 * ((i + f) % 2))
    return draw(w, h, a + ring(post, 0, -34, 48, 32, 7, .75, .75 + 2 * math.pi) + [box(0, .4, 14, 3, 0, 15, DARK)] + neon(0, 1.8, 16, 20, 4, 'f04848'), 1)
s.add('hellpit', sheet([same([hellpit(f) for f in range(4)])]))
def inn(w=60, h=58):
    """The Four Winds: sheet metal, grates and chrome, blue light in the windows and yellow-green strips along the edges."""
    MT, LG = Mat('747c88', rows(6, .8, 10)), 'c8e84c'; return draw(w, h, [box(0, -13, 50, 24, 0, 3, IRON), box(-6, -14, 34, 18, 3, 24, MT.with_(panes(8, 21, 6, 8, 7, 18, [ONE('4cb4f4')] * 3, None, .9))), box(16, -13, 14, 20, 3, 33, MT), box(-6, -14, 37, 21, 24, 26, IRON), box(16, -13, 16, 22, 33, 35, IRON), prism(-14, -16, 4, 26, 38, IRON, 10), box(16, -2.6, 7, 1, 3, 14, ONE('4cb4f4'))] + neon(-6, -3, 32, 23, 1.6, LG) + neon(16, -1.6, 12, 27, 5, '4cb4f4', 'ffffff') + neon(-6, -3, 32, 4, 1.4, LG), 1)
s.add('inn', inn())
CY_, MG, YL, GN = '48d0f0', 'f050b8', 'ffd860', '6ce8a0'; RUST, COPPER = Mat('94583c', rows(5, .8, 9)), Mat('58a890', rows(4, .7, 6))
# Delerath: foundries, molten channels, the Terrace and the Chemworks dome
def foundry(i, w=58, h=78):
    Z = [30, 24, 36][i]; a = [box(0, -14, 44, 22, 0, Z * .6, RUST), box(-6, -15, 26, 18, Z * .6, Z, RUST)] + [q for k, x in enumerate((-15, 0, 15)[:2 + i % 2]) for q in (prism(x, -20, 4.6, Z * .6, 56 - k * 7, IRON, 12, r1=3.6), prism(x, -20, 5, 54 - k * 7, 57 - k * 7, DARK, 12))]
    a += [box(-9, -2.8, 13, 1.6, 0, 13, DARK), box(-9, -2, 10, 1.2, 0, 10, ONE('ffb448'))] + [box(x, -2.8, 4, 1, 9, 14, ONE('f07c28')) for x in (5, 11, 17)] + [prism(16, -4, 5, 0, 9, IRON, 12), prism(16, -4, 4, 9, 9.8, ONE('ffe08c'), 12)] + trunkline([(-24, -5, 0), (-24, -5, 22), (-12, -12, 22)], 3.4, COPPER); return draw(w, h, a, i)
s.add('foundries', sheet([foundry(i) for i in range(3)]))
def crucible(f, w=108, h=108):
    a = [prism(0, -32, 44, 0, 8, IRON, 8), prism(0, -32, 37, 8, 9.4, ONE('d85c24'), 20)] + ring(lambda x, y, i: [box(x, y, 6, 6, 0, 70, RUST), box(x, y, 9, 9, 68, 72, IRON)], 0, -34, 40, 26, 5, .45, 2.7 + math.pi) + [prism(0, -34, 21, 40, 62, DARK, 16, r1=26), prism(0, -34, 27, 60, 64, IRON, 16), prism(0, -34, 23, 64, 65.4, ONE('ffb448'), 16)]
    a += [box(-8, -10, 7, 4, 9, 50, ONE('ffb448')), box(-8, -8, 3.4, 3, 9, 50, ONE('fff0a0')), box(-8, -10, 12, 7, 48, 55, IRON)] + [Ball((-8 + d, -6, 10 + (f + k) % 4 * 1.6), (3, 2, 2.4), ONE('fff0a0' if (f + k) % 2 else 'ffb448')) for k, d in enumerate((-6, 0, 6))]; return draw(w, h, a, 1)
s.add('crucible', sheet([same([crucible(f) for f in range(4)])]))
def chemdome(w=112, h=92): m = Mat('8cc8a0', panes(9, 9, 7, 7, 6, 80, G, None, .6)); return draw(w, h, [prism(0, -34, 44, 0, 10, IRON, 24), dome(0, -34, 9, 40, m, .86, 1.), prism(0, -34, 8, 46, 54, RUST, 12), box(0, -1, 15, 8, 0, 16, RUST), box(0, 3.4, 10, 1, 0, 12, ONE('6ce8a0'))] + trunkline([(-48, -14, 0), (-48, -14, 26), (-34, -24, 26)], 4.6, COPPER) + trunkline([(48, -14, 0), (48, -14, 34), (30, -24, 34)], 4.6, RUST), 1)
s.add('chemdome', chemdome())
TE = Style([Mat(q, brick(6, 3)) for q in ('a86c50', '8c5c50', 'b88460')], ['54505c', '6c4840'], frame='d8b890', chimney='6c5450', storey=11, kinds=dict(roof='flat'), square=True); s.add('crafthouses', sheet(row(TE, 'tall gable long tall wing'.split(), 1)))
def tanks(w=50, h=50): return draw(w, h, [q for x, y, z in ((-12, -14, 28), (10, -15, 22), (0, -5, 15)) for q in (prism(x, y, 8.4, 0, z, IRON, 14), dome(x, y, z, 8.4, RUST, .9, .5))] + trunkline([(-12, -4, 6), (12, -4, 6), (18, -8, 18)], 2.6, COPPER), 1)
s.add('tanks', tanks())
def pylon(f, w=44, h=76): L = Mat('8c8084', lambda u, v, r, wl: ((((u + v) % 6) < 1) * -1.8 - (((u - v) % 6) < 1) * 1.8, [])); return draw(w, h, [box(0, -11, 24, 16, 0, 5, IRON), box(0, -11, 9, 8, 5, 56, L), box(0, -11, 32, 3, 44, 47, IRON), box(0, -11, 24, 3, 54, 57, IRON)] + [Ball((x, -10, z), (2.8, 2.6, 2.8), ONE('8cd8f4' if (f + k) % 4 else 'ffffff')) for k, (x, z) in enumerate(((-15, 42), (15, 42), (-11, 60), (11, 60)))], 1)
s.add('pylon', sheet([same([pylon(f) for f in range(4)])]))
def sheaf_house(i, w=50, h=44):
    """The Iron Teeth's barracks: long, close and plain, with a stovepipe."""
    WL = Mat(['5c7488', '6c7c84', '546878'][i], rows(5, .7, 10)); RF = Mat(['4c545c', '5c4c4c', '44505c'][i], boards(4, .7)); z = [15, 22, 13][i]; a = [box(0, -11, 40, 17, 0, z, WL.with_(lit(8, 9, 3.4, 4, 5, z - 1, .7, -18, WL.tex, i)))]
    a += [gable(0, -11, 44, 21, z, 8, RF, WL)] if i != 1 else [box(0, -11, 43, 20, z, z + 2.4, RF), box(-9, -12, 13, 11, z + 2, z + 9, WL)]
    return draw(w, h, a + [beam((13, -13, z), (13, -13, z + 17), 3, IRON), prism(13, -13, 2.6, z + 16, z + 18, DARK, 8), box(-4, -2.4, 6, 1, 0, 10, DARK), box(6, -2.2, 5, 4, 0, 5, RUST), box(12, -1.6, 4, 3, 0, 4, BRN)], i)
s.add('barracks', sheet([sheaf_house(i) for i in range(3)]))
def waterwheel(f, w=48, h=50):
    """A massive wheel on two trestles, turned by the Sheaf."""
    a = [beam((x, -13, 0), (x * .5, -13, 24), 2.4, BRN) for x in (-20, 20)] + [beam((x, -3, 0), (x * .5, -3, 24), 2.4, BRN) for x in (-20, 20)]
    for k in range(10):
        t = (k + f / 4) * math.pi / 5; q = t + math.pi / 5; x, z = math.cos(t) * 18, 24 + math.sin(t) * 18; a += [beam((x, y, z), (math.cos(q) * 18, y, 24 + math.sin(q) * 18), 2.2, BRN) for y in (-11, -5)] + [beam((0, -5, 24), (x, -5, z), 1.3, BRN), box(x, -8, 4.4, 7, z - 2, z + 2, Mat('9c7850'))]
    return draw(w, h, a + [Ball((0, -4, 24), (3.6, 2, 3.6), IRON)], 1)
s.add('wheel', sheet([same([waterwheel(f) for f in range(4)])]))
def goz(f, w=120, h=104):
    """The Grid Occupation Zone: arcades, booths and screens stacked round a gate, all of it lit and none of it matching."""
    CO = ['f050b8', '48d0f0', 'ffd860', '6ce8a0', 'f45848']; H_ = [Mat(q, rows(7, .5, 10)) for q in ('ecdcf4', 'f4b4d4', 'a4dcec', 'f4e4a4')]; pk = lambda k: CO[(k + f) % 5]
    a = [slab([(-56, -8), (-48, 0), (48, 0), (56, -8), (56, -54), (48, -62), (-48, -62), (-56, -54)], 0, 4, Mat('54486c')), slab([(-53, -9), (-46, -3), (46, -3), (53, -9), (53, -53), (46, -59), (-46, -59), (-53, -53)], 4, 4.6, Mat('f4ecfc', cobbled(9)))]
    for k, (x, y, wd, z) in enumerate(((-40, -48, 24, 34), (-14, -52, 26, 50), (15, -52, 24, 40), (41, -48, 22, 58), (-44, -26, 18, 22), (45, -26, 18, 26))): a += tower(x, y, wd, 14, 4.6, z, H_[k % 4], seed=k, share=.8) + neon(x, y + 8, wd - 6, z - 15, 10, pk(k), 'ffffff') + [box(x, y + 7.6, wd - 6, 1, 5, 11, ONE(pk(k + 2))), box(x, y + 9, wd, 5, 12, 13.6, Mat(CO[(k + 1) % 5]))]
    a += [beam((x, -30, 4), (x, -30, 34), 4, H_[0]) for x in (-17, 17)] + neon(0, -30, 40, 34, 12, pk(0), 'ffffff') + [box(x, -29, 4, 1, 40 - 1, 41, ONE('241c34')) for x in (-6, 6)] + [box(0, -28.6, 12, 1, 36, 37.4, ONE('241c34'))]
    a += [q for k, x in enumerate((-32, -22, 22, 32)) for q in (box(x, -11, 7, 6, 4, 17, H_[(k + 1) % 4]), box(x, -7.6, 5, .8, 9, 15.6, ONE(pk(k))), box(x, -7.4, 1.2, .6, 11, 13, DARK))] + [Ball((x, -5, 7), (1.6, 1.4, 1.6), ONE(pk(k + 1))) for k, x in enumerate((-12, -4, 4, 12))]
    return draw(w, h, a, 1)
s.add('goz', sheet([same([goz(f) for f in range(4)])]))
# Apiaxtlan's works: the long factories of General Corrections, the settling ponds, the ball courts and the Folktails' homes
def corrections(w=116, h=66):
    a = [box(0, -28, 104, 50, 0, 2, TERR)]
    for y, z in ((-42, 17), (-20, 17)): a += [box(-6, y, 82, 15, 2, z, TERR.with_(lit(9, 14, 4, 5, 8, 15, .8, -44, TERR.tex)))] + [gable(-6, y, 86, 19, z, 15, TEAL, TERR)] + [box(x, y, 7, 6, z + 11, z + 17, IRON) for x in (-34, -6, 22)]
    a += tower(46, -30, 11, 11, 2, 36, TERR) + [prism(46, -30, 9, 37, 45, TEAL, 4, r1=.6, a=math.pi / 4)] + [box(x, -4, 1.4, 1.4, 2, 9, GOLD) for x in range(-50, 51, 10) if x] + [box(0, -4, 102, 1, 7, 8.4, GOLD), box(-6, -12, 12, 1.4, 2, 13, DARK)]; return draw(w, h, a, 1)
s.add('corrections', corrections())
def pond(f, w=48, h=36): g = [.0, .8, 1.6, .8][f]; return draw(w, h, [prism(0, -13, 21, 0, 4, TERR, 20), prism(0, -13, 18, 3, 4.4, ONE('48a4a0'), 20), prism(0, -13, 3, 4, 9, IRON, 10), beam((0, -13, 9), (math.cos(g) * 17, -13 + math.sin(g) * 10, 7), 2, IRON), beam((0, -13, 9), (-math.cos(g) * 17, -13 - math.sin(g) * 10, 7), 2, IRON), box(0, 2, 6, 3, 0, 5, TEAL)], 1)
s.add('pond', sheet([same([pond(f) for f in range(4)])]))
def ballcourt(w=54, h=40): return draw(w, h, [box(0, -13, 48, 24, 0, 2, Mat('d87c54')), box(0, -13, 44, 1, 2, 2.4, W), box(0, -24, 48, 5, 2, 12, TERR), box(0, -21.6, 48, 1, 9, 11, TEAL), box(-22, -13, 5, 20, 2, 9, TERR), box(22, -13, 5, 20, 2, 9, TERR), Ball((-19, -12, 11), (1.6, 4, 4), GOLD), Ball((19, -12, 11), (1.6, 4, 4), GOLD), Ball((5, -9, 5), (2.6, 2.4, 2.6), ONE('f0e8d0')), Ball((-20, -2.6, 11), (3, 2.4, 3), LEAF('409480')), Ball((20, -2.6, 11), (3, 2.4, 3), LEAF('409480'))], 1)
s.add('ballcourt', ballcourt())
def folktail(f, w=50, h=64):
    """A Folktail home: earth and logs, with a creaking windmill on it."""
    LOG = Mat('a87848', rows(3, 1)); a = [Ball((-5, -11, 5), (18, 11, 14), LOG), Ball((-5, -11, 14), (13, 8, 8), LEAF('68a04c')), box(-8, -.6, 7, 1.4, 0, 9, DARK), Ball((3, -.4, 8), (2.6, 1, 2.6), G[1]), prism(13, -12, 6, 0, 36, LOG, 10, r1=4), prism(13, -12, 7, 36, 44, Mat('c8a45c', rows(3, 1)), 10, r1=.6)]
    for k in range(4): t = k * math.pi / 2 + f * math.pi / 8; a += [beam((13, -6, 34), (13 + math.cos(t) * 17, -6, 34 + math.sin(t) * 17), 1.4, BRN), beam((13 + math.cos(t + .16) * 7, -6.2, 34 + math.sin(t + .16) * 7), (13 + math.cos(t + .1) * 17, -6.2, 34 + math.sin(t + .1) * 17), 4, Mat('e8dcb8'))]
    return draw(w, h, a, 1)
s.add('folktail', sheet([same([folktail(f) for f in range(4)])]))
# The Skorch: a sandstone ring about the Spire, bones of titans and the wells of the nomads
RINGS = ring(lambda x, y, i: [box(x, y, 15, 9, 0, 22, SAND, math.atan2(x * .4, (y + 34) * 1.6) * -.6)] + ([box(x, y, 17, 10, 21, 25, SAND)] if i % 3 else [rock(x, y, 6, 8, SAND, i, z0=20)]), 0, -34, 46, 29, 13, .25, .25 + 2 * math.pi)
spires(s, top=False, name='ringspire', w=120, extra=RINGS + [prism(0, -34, 52, 0, 3, SAND, 28), prism(0, -34, 24, 3, 7, SAND, 20), box(0, 0, 11, 9, 0, 18, DARK)], y=-34, foot=False)
BIGR = ring(lambda x, y, i: [box(x, y, 21, 11, 0, 26, SAND, math.atan2(x * .4, (y + 84) * 1.6) * -.6)] + ([box(x, y, 23, 12, 25, 30, SAND)] if i % 3 else [rock(x, y, 8, 10, SAND, i, z0=24)]), 0, -84, 100, 76, 22, .25, .25 + 2 * math.pi)
giants(s, 'giant-lost', 31, .04, 84, LINE['lost'], seed=24, extra=RINGS + [prism(0, -34, 52, 0, 3, SAND, 28)], y=-34, foot=False, cracks=8, fade_=30)
s.add('range', peaks('b8845c', 999, w=92, h=84, seed=77))
BONE = Mat('ece0c4', speck(.08)); STEEL = Mat('8c94a0', rows(9, .5, 12))
def godgraves(f, w=122, h=128):
    """The Godgraves: one great carved stone, pictures alight on it, and the storm rising from its heart."""
    CO = ['f45cc8', '70dcf8', 'e8b048', '6ce8a0', 'f04848']; r = np.random.default_rng(3); a = [rock(0, -36, 54, 12, SAND, 71, k=16, flat=.4)]
    def slabs(x, y, i):
        z = [44, 62, 52, 70, 48, 58, 40][i % 7]; q = [box(x, y, 15, 9, 0, z, SAND), box(x, y, 17, 11, z, z + 4, Mat('e0b47c'))]
        for n in range(4): u = r.uniform(-5, 5); v = 10 + n * (z - 16) / 4; c_ = CO[(i + n) % 5]; q += [box(x + u, y + 4.8, [2, 6, 3, 5][(n + i) % 4], .8, v, v + [7, 2.4, 5, 2][(n + i) % 4], ONE('ffffff' if (i * 3 + n + f * 2) % 8 == 0 else c_))]
        return q
    a += ring(slabs, 0, -40, 44, 24, 9, math.pi - .35, 2 * math.pi + .35) + [q for x, n in ((-30, 1), (30, 4)) for q in slabs(x, -14, n)] + [prism(0, -34, 20, 8, 11, Mat('e0b47c'), 16), prism(0, -34, 15, 11, 12, ONE('fff4c0'), 16)]
    for n in range(22): t = n * .8 + f * math.pi / 2 * .5; z = 12 + n * 3.7; q = 5 + n * .72; a.append(Ball((math.cos(t) * q, -34 + math.sin(t) * q * .7, z), (3.6, 3, 2.8), ONE(['fff4c0', 'ffd878', '70dcf8'][n % 3])))
    return draw(w, h, a, 1)
s.add('godgraves', sheet([same([godgraves(f) for f in range(4)])]))
def relic(i, w=40, h=46): return draw(w, h, [lambda: trunkline([(-10, -10, 0), (-13, -12, 20), (-4, -11, 32), (7, -8, 30)], 4.4, BONE) + trunkline([(6, -12, 0), (9, -13, 12), (14, -11, 18)], 3.4, BONE), lambda: [beam((-5, -8, 0), (4, -12, 34), 5, STEEL), box(3, -12, 14, 3, 30, 33, GOLD), rock(-5, -6, 8, 8, SAND, 5)], lambda: [Ball((0, -9, 9), (12, 9, 11), STEEL), box(0, -1, 14, 1.4, 6, 9, DARK), beam((0, -9, 18), (0, -11, 28), 3, Mat('a84440')), rock(9, -4, 6, 5, SAND, 8)]][i](), i)
s.add('relics', sheet([relic(i) for i in range(3)]))
def memorial(w=62, h=74):
    """The Blank Memorial: an obelisk of scrap that has flowed together, before a carved wall of sandstone, with a pitchfork in the soil."""
    r = np.random.default_rng(5); a = [box(0, -19, 58, 8, 0, 34, SAND), box(-17, -19, 20, 9, 34, 42, SAND), box(18, -19, 18, 9, 34, 38, SAND)] + [box(x + r.uniform(-1, 1), -14.8, r.uniform(1, 3), .8, z, z + 2.4, Mat('8c5c38')) for z in range(8, 32, 5) for x in range(-26, 27, 5) if abs(x) > 8]
    a += [Hull([((0, 0, -1), 0), ((0, 0, 1), 60), ((1, 0, .06), 8.6), ((-1, 0, .06), 8.6), ((0, 1, .06), -2), ((0, -1, .06), 16)], Mat('4c505c', brick(7, 5, .9)))] + [box(r.uniform(-4, 4), -2.2 - z * .06, r.uniform(3, 6), 1, z, z + 3, Mat(['8c5c48', '6c7480', '7c6458'][k % 3])) for k, z in enumerate(range(4, 54, 7))]
    return draw(w, h, a + [box(1, -3.6, 8, 1.2, 24, 30, ONE('3c74e8')), box(1, -3, 5, 1, 26, 27.4, ONE('ffffff')), beam((21, -3, 0), (21, -3, 13), 1.2, BRN), box(21, -3, 6, 1, 12, 13.4, STEEL)] + [beam((x, -3, 13), (x, -3, 18), .9, STEEL) for x in (18.4, 21, 23.6)], 1)
s.add('memorial', memorial())
KT = Look(IV, [GOLD], trim=GOLD, stone=SAND, wood=BRN, dark=DARK, cloth=('e0c490', 'b85c40', '3c8c94')); s.add('dunehills', hills('d8a850', w=62)); s.add('tents', sheet([tent(KT, i) for i in range(3)]))
def worm(f, w=60, h=40):
    M = Mat('a84c3c', rows(3, .6)); return feet(draw(w, h, [Ball((-22 + k * 7, -8, 5 + 9 * math.sin(k * .9 + f * math.pi / 2) * (.4 + k * .1)), (5.4, 5, 5), M) for k in range(7)] + [Ball((26, -6, 14 + 4 * math.sin(f * math.pi / 2)), (6, 5, 5), Mat('7c3438')), beam((30, -5, 14), (35, -3, 10), 1.6, BONE), beam((30, -5, 14), (36, -5, 14), 1.6, BONE)] + [beam((-22 + k * 7, -3, 4), (-24 + k * 7 + (f + k) % 2 * 3, 0, 0), 1.4, DARK) for k in range(7)], 1, foot=1))
s.add('gigapede', sheet([same([worm(f) for f in range(4)])]))
def lamp(q, post): return draw(16, 34, [beam((0, -3, 0), (0, -3, 20), 1.7, post), Ball((0, -3, 24), (4, 3.6, 4.6), q), prism(0, -3, 2.6, 27, 29, post, 8, r1=.4)], foot=2)
s.add('lamp', lamp(G[1], IRON)); s.add('redlamp', lamp(RED, BLACK))
s.add('raven', sheet([[art(r, dict(o='1c1824', d='38343c')) for r in (['o.........o', 'oo.......oo', '.ooo...ooo.', '..oodddoo..', '....ooooo..', '...oo......'], ['...........', '..ooooooo..', '.oodddddoo.', 'oo.ddddd.oo', '....ooooo..', '...oo......'])]]))
s.night('windows', LIT); s.write(118)
YAML = HEAD(SID, 'Third Shell', 'Horror, Cyberpunk, Fantasy, Adventure', 24, 10)
YAML += ground('lake', 'lake, water, river', category='water', frames=4, liquid=True, bank=None) + ground('falls', 'falls, waterfall', tiles='lake', category='water', cliff='lake-fall', bank=None, frames=4); J = []
YAML += ground('molten', 'molten, lava', category='water', tags='danger', frames=4, liquid=True, bank=None).rstrip('}\n ') + ', light: { colour: "#ff8a3a", reach: 2 } }\n' + ground('molten-falls', 'molten-falls', tiles='molten', category='water', cliff='molten-fall', bank=None, frames=4) + ground('sheaf', 'badwater, sewer', category='water', tags='danger', frames=4, liquid=True, bank=None) + ground('sheaf-falls', 'badwater-falls', tiles='sheaf', category='water', cliff='sheaf-fall', bank=None, frames=4)
def pl(id_, types, *a, **k): t = plate(id_, types, *a, joins=', '.join(J), **k); J.append(id_); return t
L = lambda z, r: f'[[0, -{z}, {r}]]'; FL = lambda q='ff7a48': f"{{ colour: \"#{q}\", flicker: 40 }}"
YAML += pl('sand', 'desert, sand, dunes', rim='rim-sand', scatter=[sc('pebbles', 4, count=2, chance=.1)], cover=[c('dry', category='plants', variants=4, chance=.1, stray=6, shadow='cast')]) + one('dunehills', 'dune-hills, hills', 'sand', c('dunehills', variants=3, chance=.85, stray=5, soft=30), category='rocks') + ground('relics', 'godgrave-field, bones', on='sand', category='monuments', tags='ruined', cover=[c('relics', variants=3, chance=.8, stray=5, shadow='cast')])
YAML += pl('green', 'terrace-garden, grass, garden, plains', rim='rim-green', scatter=meadow(2, 1), cover=[c('ferns', category='plants', tags='[trees]', variants=6, kinds=2, frames=4, chance=.24, shadow='cast', stray=5)]) + ground('jungle', 'jungle, forest', on='green', category='plants', tags='trees', cover=[c('ferns', variants=6, kinds=2, frames=4, chance=.9, shadow='cast', stray=4, between=True)])
YAML += pl('terrace', 'terrace-stone, square, plaza, city, court', rim='rim-terrace', straight=True, tags='paved') + pl('gloom', 'gloom-street, night-street', rim='rim-gloom', tags='paved') + pl('iron', 'foundry-floor, floor', straight=True, tags='metal') + pl('sandstone', 'sandstone, causeway', 'sand', tiles='sandstone', straight=True, tags='paved') + pl('deck', 'span, platform', rim='rim-deck', straight=True, tags='metal, bridge')
YAML += one('stepped', 'terrace-house, village, house, houses, home', 'terrace', c('stepped', variants=3, shadow='cast', light=L(10, 50)), category='homes') + one('hive', 'city-hive, palace', 'terrace', c('hive', landmark=True, shadow='cast', light=L(30, 96))) + one('dockhouse', 'dock-house, dock, docks, harbour', 'lake', c('dockhouses', variants=3, light=L(20, 50)), category='homes', tags='water') + one('boat', 'boat, ship', 'lake', c('boat', frames=4), category='vehicles', tags='water') + one('pipeworks', 'pipeworks, waterworks', 'terrace', c('pipeworks', landmark=True, shadow='cast', light=L(12, 70)))
YAML += one('gothic', 'gothic-tower, building, shops', 'gloom', c('gothics', variants=5, shadow='cast', light=L(22, 60), flame=FL('ff4858'))) + one('cathedral', 'neutral-ground, cathedral, church', 'gloom', c('cathedral', landmark=True, shadow='cast', light=L(40, 96), flame=FL('ff4858'))) + one('hellpit', 'hellpit, arena', 'gloom', c('hellpit', landmark=True, frames=4, shadow='cast', light=L(20, 96), flame=FL())) + one('inn', 'four-winds, inn, tavern', 'gloom', c('inn', shadow='cast', light=L(12, 70), flame=FL('4cb4f4')))
SM = '{ at: [[-15, -62]], colour: "#8c7c74", strength: 45, size: 0.7, rise: 1.6 }'
YAML += one('foundry', 'foundry, works, factory, forge', 'iron', c('foundries', variants=3, shadow='cast', light=L(8, 60), smoke=SM)) + one('crucible', 'crucible, forgeworks', 'iron', c('crucible', landmark=True, frames=4, shadow='cast', light=L(24, 96))) + one('chemdome', 'chemworks', 'iron', c('chemdome', landmark=True, shadow='cast', light=L(20, 90))) + one('terraces', 'craft-house, workshop', 'iron', c('crafthouses', variants=5, shadow='cast', light=L(10, 48)), category='homes') + one('tanks', 'tanks', 'iron', c('tanks', shadow='cast'), category='objects') + one('pylon', 'pylon, power-hub', 'iron', c('pylon', frames=4, shadow='cast', light=L(50, 70)), category='buildings', tags='power')
YAML += one('barracks', 'barracks', 'iron', c('barracks', variants=3, shadow='cast', light=L(8, 46)), category='homes') + one('wheel', 'waterwheel, mill', 'sheaf', c('wheel', frames=4), category='buildings', tags='water') + one('goz', 'occupation-zone, arcade, mall', 'iron', c('goz', landmark=True, frames=4, shadow='cast', light=L(34, 96)), tags='shop')
YAML += one('corrections', 'corrections, prison', 'terrace', c('corrections', landmark=True, shadow='cast', light=L(12, 80))) + one('pond', 'settling-pond, pond', 'terrace', c('pond', frames=4, shadow='cast'), category='objects', tags='water') + one('ballcourt', 'ball-court', 'terrace', c('ballcourt', shadow='cast'), category='objects') + one('folktail', 'folktail-home, windmill', 'terrace', c('folktail', frames=4, shadow='cast', light=L(8, 46)), category='homes')
YAML += one('ringspire', 'ring-spire', 'sand', c('ringspire', landmark=True, frames=4, shadow='cast', light='[[0, -50, 90]]'), category='monuments', tags='power') + one('godgrave', 'godgraves', 'sand', c('godgraves', landmark=True, frames=4, shadow='cast', light='[[0, -30, 96], [0, -90, 90]]'), category='monuments', tags='ruined') + one('memorial', 'blank-memorial', 'sandstone', c('memorial', shadow='cast'), category='monuments') + one('tents', 'nomad-camp, camp', 'sand', c('tents', variants=3, shadow='cast', light=L(6, 46)), category='homes') + one('gigapede', 'gigapede', 'sand', c('gigapede', frames=4, shadow='cast'), category='objects')
YAML += one('lamps', 'lamp', 'terrace', c('lamp', shadow='cast', light=L(22, 50)), category='objects') + one('redlamps', 'red-lamp', 'gloom', c('redlamp', shadow='cast', light=L(22, 60), flame=FL('ff4858')), category='objects') + one('spire', 'spire, tower', 'deck', c('spire', landmark=True, frames=4, shadow='cast', light='[[0, -60, 96], [0, -20, 90]]'), category='monuments', tags='power')
YAML += giant_grounds(dict(dele='iron', ever='terrace', drasin='gloom', lost='sand'), 'dele', 'ever', 'drasin', 'lost') + ground('range', 'mountain-range, mountain, mountains', on='sandstone', category='rocks', tags='stone', cover=[c('range', variants=3, group=True, shadow='cast', soft=25), c('range', variants=3, between=True, shadow='cast', soft=25)])
YAML += 'ways:\n' + way('path', 'path, road, street, trail', 'path', 12, 'stepped, hive, spire, pipeworks, deck') + way('track', 'track', 'track', 12, 'ringspire, memorial, tents, sandstone, deck') + way('jetty', 'jetty, boardwalk', 'jetty', 12, 'dockhouse, path, stepped', on='lake', turn=True) + way('gantry', 'gantry, walkway', 'gantry', 10, 'foundry, crucible, spire, terraces, iron, goz', on='molten', turn=True) + way('arch', 'arch-bridge', 'arch', 12, 'path, barracks, iron, gantry', on='sheaf', turn=True) + way('rail', 'rail, railway', 'rail', 9, 'deck, spire', on='deck')
YAML += ROOMS('terrace-stone', 'path', 'terrace-garden, jungle', 'stepped', 'stepped', 'lamp') + NIGHT_ + """sky:
  - { id: raven, name: Ravens, file: raven, frames: 2, speed: 1.4, height: 2 }
"""
