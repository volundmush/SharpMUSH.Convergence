"""Houses that face different ways: gable to the street, side on, turned to either side, with a wing, tall or low. A style gives the walls, roofs and trim."""
from agekit import *
G = glass()
class Plan:
    """Solids set out from the middle of a house, turned about it by an angle."""
    def __init__(s, cx, cy, a, k=1.): s.o, s.a, s.k, s.all = (cx, cy), a, k, []; s.c, s.s = math.cos(a), math.sin(a)
    def at(s, x, y): x, y = x * s.k, y * s.k; return s.o[0] + x * s.c - y * s.s, s.o[1] + x * s.s + y * s.c
    def box(s, x, y, w, d, z0, z1, m, top=None): s.all.append(box(*s.at(x, y), w * s.k, d * s.k, z0 * s.k, z1 * s.k, m, s.a, top)); return s
    def roof(s, x, y, w, d, z, h, m, wall, kind='x'):
        k = s.k; f = (lambda: hip(*s.at(x, y), w * k, d * k, z * k, h * k, m, s.a)) if kind == 'hip' else (lambda: hip(*s.at(x, y), w * k, d * k, z * k, 1.6 * k, m, s.a, run=.5)) if kind == 'flat' else (lambda: gable(*s.at(x, y), w * k, d * k, z * k, h * k, m, wall, kind, s.a)); s.all.append(f()); return s
    def eaves(s, x, y, w, d, z, h, m): k = s.k; s.all += [hip(*s.at(x, y), (w + 8) * k, (d + 7) * k, z * k, 4 * k, m, s.a, run=6 * k), hip(*s.at(x, y), (w + 1) * k, (d + 1) * k, (z + 2.5) * k, h * k, m, s.a)]; return s
    def front(s, x, y, w, z0, z1, m): return s.box(x, y, w, .9, z0, z1, m)     # a panel on a wall that faces the front, its middle at x
    def side(s, x, y, d, z0, z1, m): return s.box(x, y, .9, d, z0, z1, m)      # and on one that faces a side
class Style:
    def __init__(s, walls, roofs, door=('6a4630',), frame=None, chimney=None, storey=12, kinds=None, size=1., tex=None, rtex=rows(3, 1, 5), pitch=.62, eave=2, stone=None, upper=None, lift=0, posts=None, square=False, shutters=None):
        s.walls = [w if isinstance(w, Mat) else Mat(w, tex) for w in walls]; s.roofs = [r if isinstance(r, Mat) else Mat(r, rtex) for r in roofs]; s.doors = [Mat(d) for d in door]; s.frame = frame and Mat(frame); s.chimney = chimney and Mat(chimney, brick(4, 3)); s.storey, s.size, s.pitch, s.eave = storey, size, pitch, eave
        s.kinds, s.stone, s.upper, s.lift, s.posts, s.square, s.shutters = kinds or {}, stone and Mat(stone, brick(5, 3)), upper and Mat(upper, boards(3, .7)), lift, posts and Mat(posts), square, shutters and [Mat(c) for c in shutters]
def windows(p, st, x0, x1, y, z, side=False, n=None, seed=0, w=3.4, h=5):
    """Windows evenly along a wall."""
    n = n or max(1, int((x1 - x0) // 7.5)); r = np.random.default_rng(seed)
    for i in range(n):
        c = x0 + (x1 - x0) * (i + .5) / n; f = (lambda c_, w_, a, b, m, o=0: p.side(y + (o if y > 0 else -o), c_, w_, a, b, m)) if side else (lambda c_, w_, a, b, m, o=0: p.front(c_, y + o, w_, a, b, m))
        if st.shutters: f(c, w + 3, z, z + h, st.shutters[seed % len(st.shutters)])
        elif st.frame: f(c, w + 1.8, z - .8, z + h + .8, st.frame)
        f(c, w, z, z + h, G[0] if r.random() < .3 else G[1], .3)
def block(p, st, w, d, z, wall, roof, kind, seed, x=0, y=0, door=0., storeys=1, z0=0, doorm=None, front=True):
    """A box of rooms with its roof, its front wall at y + d / 2; the ridge runs along x or y."""
    H = z0 + st.storey * storeys + 1; p.box(x, y, w, d, z0, H, wall)
    if st.stone and z0 == 0: p.box(x, y, w + .6, d + .6, 0, 3.4, st.stone)
    if st.upper and storeys > 1: p.box(x, y, w + 1.4, d + 1.4, z0 + st.storey, H, st.upper)
    over = .7 if st.upper and storeys > 1 else 0; f = y + d / 2
    if front:
        if door is not None: dm = doorm or st.doors[seed % len(st.doors)]; p.front(x + door, f, 5, z0, z0 + 8.6, dm)
        for k in range(storeys):
            zz = z0 + 4 + k * st.storey; ff = f + (over if k else 0)
            if k == 0 and door is not None:
                l, r_ = (x - w / 2 + 1, x + door - 3.4), (x + door + 3.4, x + w / 2 - 1)
                for a, b in (l, r_):
                    if b - a > 6: windows(p, st, a, b, ff, zz, n=max(1, int((b - a) // 9)), seed=seed + k)
            else: windows(p, st, x - w / 2 + 1, x + w / 2 - 1, ff, zz, seed=seed + 3 + k)
    for sg in (-1, 1):
        for k in range(storeys): windows(p, st, y - d / 2 + 2, y + d / 2 - 2, x + sg * (w / 2 + (over if k else 0)), z0 + 4 + k * st.storey, True, max(1, int(d // 11)), seed + 5 + sg + k)
    e = st.eave; span = (d if kind == 'x' else w) + 2 * e; h = span * st.pitch
    if roof == 'none': return H, h
    if kind == 'eaves': p.eaves(x, y, w, d, H - 1, d * .62, roof); return H, d * .62
    if kind == 'flat': p.box(x, y, w + 2, d + 2, H, H + 1.8, roof); return H, 2
    p.roof(x, y, w + 2 * e, d + 2 * e, H - 1, h * (.86 if kind == 'hip' else 1), roof, wall, kind)
    if kind == 'y' and h > 9 and front: windows(p, st, x - 2.6, x + 2.6, f + (over if storeys > 1 else 0), H + 1.2, n=1, seed=seed + 9, h=4)
    return H, h
FORMS = 'gable', 'left', 'right', 'wing', 'long', 'tall', 'corner', 'low'
def house(st, form, i, pad=(0, 0)):
    """One house. Forms: gable to the front; turned to the left or right; a wing to the front; long and low; tall and narrow; turned with a wing; low with a lean-to."""
    W, R = st.walls[i % len(st.walls)], st.roofs[(i * 2 + i // 3) % len(st.roofs)]; X, Y = ('eaves', 'eaves') if st.kinds.get('roof') == 'eaves' else ('flat', 'flat') if st.kinds.get('roof') == 'flat' else ('x', 'y'); hp = X if X != 'x' else ('hip' if st.kinds.get('hip') and i % 2 else 'x')
    a = dict(left=-.55, right=.55, corner=-.62 if i % 2 else .62).get(form, 0.) if not st.square else 0.; p = Plan(0, -10 * st.size, a, st.size); L = st.lift
    if form == 'gable': H, h = block(p, st, 19, 20, 0, W, R, Y, i, door=(-3, 3, 0)[i % 3], z0=L); ch = (6, -5)
    elif form in ('left', 'right'): H, h = block(p, st, 25, 14, 0, W, R, hp, i, door=(4, -4, 0)[i % 3], z0=L); ch = (-8 if form == 'left' else 8, -3)
    elif form == 'wing':
        sg = 1 if i % 2 else -1; H, h = block(p, st, 27, 13, 0, W, R, X, i, door=-sg * 4, y=-2, z0=L); block(p, st, 11, 11, 0, W, R, Y, i + 1, x=sg * 7, y=5, door=None, z0=L); ch = (-sg * 9, -4)
    elif form == 'long': H, h = block(p, st, 33, 12, 0, W, R, hp, i, door=(-8, 8, 0)[i % 3], z0=L); ch = (10, -2)
    elif form == 'tall': H, h = block(p, st, 16, 16, 0, W, R, Y if i % 2 == 0 else hp, i, door=(3, -3)[i % 2], storeys=2, z0=L); ch = (5, -4)
    elif form == 'corner':
        H, h = block(p, st, 23, 13, 0, W, R, X, i, door=-3, y=-2, z0=L); block(p, st, 10, 9, 0, W, R, Y, i + 2, x=6, y=6, door=None, z0=L); ch = (-7, -3)
    else:
        H, h = block(p, st, 21, 14, 0, W, R, Y if i % 2 else hp, i, x=-3, door=0, z0=L); q = 11; p.box(11, 0, 9, 11, L, L + 7, st.upper or W); p.roof(11, 0, 10, 13, L + 6.5, 3, R, W, 'hip') if X == 'x' else p.box(11, 0, 10, 12, L + 7, L + 8.4, R); p.front(11, 5.5, 5, L, L + 6, st.doors[-1]); ch = (-9, -3)
    if L:
        for x in (-10, 0, 10):
            for y in (-6, 6): p.box(x, y, 1.8, 1.8, 0, L, st.posts)
        p.box(0, 0, 29, 19, L - 1.6, L, st.posts); p.box(9, 11, 3, 6, 0, L * .55, st.posts)
    if st.chimney: p.box(ch[0], ch[1], 4, 4, H - 2, H + h * (.95 if form != 'low' else 1.1) + 3, st.chimney)
    return draw(int(36 * st.size), int(40 * st.size), p.all, i, foot=2)
def row(st, forms, start=0): return [house(st, f, start + k) for k, f in enumerate(forms)]
TURN = dict(north=math.pi, east=-math.pi / 2, west=math.pi / 2)
def turned_homes(age, forms, way):
    """Houses seen from behind, or with their front to the east or the west, for the other sides of a street. All four walls have windows."""
    global Plan, block; plain, one = Plan, block
    class Turned(plain):
        def __init__(s, cx, cy, a, k=1.): super().__init__(cx, cy, TURN[way], k)
    def all_round(p, st, w, d, z, wall, roof, kind, seed, x=0, y=0, door=0., storeys=1, z0=0, doorm=None, front=True):
        out = one(p, st, w, d, z, wall, roof, kind, seed, x, y, door, storeys, z0, doorm, front)
        for k in range(storeys): windows(p, st, x - w / 2 + 1, x + w / 2 - 1, y - d / 2 - (.7 if st.upper and k else 0), z0 + 4 + k * st.storey, n=max(1, int(w // 10)), seed=seed + 7 + k)
        return out
    try: Plan, block = Turned, all_round; return row(AGES[age], forms.split(), 20)
    finally: Plan, block = plain, one
AGES = dict(
    orchard=Style(['fbf0d8', 'f8e4c4', 'f4e8d8'], ['e8704c', 'f0a03c', '2f9c94', 'd85870'], frame='8a5c40', door=('7a4c3c',), chimney='d4c8b4', upper='8a5c40', pitch=.78, square=True),
    brass=Style([Mat(c, brick(6, 3)) for c in ('b4684c', '9c5c48', 'c08860', '8c6c60')], ['5c6470', '4c8478', '70504c'], frame='d8c8b0', door=('4a3c38', '5c3430'), chimney='9c5c48', storey=11, pitch=.55, square=True),
    salt=Style([Mat(c, boards(3, .9)) for c in ('a86c44', '8c7058', '7c8480')], [Mat('90989c', boards(3, .8)), Mat('b05c3c', boards(3, .9)), Mat('4c908c', boards(3, .8))], door=('4a3430',), pitch=.3, storey=11, square=True),
    gardens=Style(['f8f0f4', 'ece0f0'], ['8c74c8', '6c80d0', 'b87cc0'], door=('8a6a80',), chimney='c8bcdc', frame='d8cce4', pitch=.72, square=True))
def rows_of_homes(age, forms, start=0): return row(AGES[age], forms.split(), start)
