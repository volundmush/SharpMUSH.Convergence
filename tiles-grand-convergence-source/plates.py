"""What the four sets of Grand Convergence share: plates with their undersides, spires, spans and plain building parts."""
from flora import *
from homes import Style, house, row
from extras import Look, stall, tent, graves, library
import sys
G = glass(); PINK, ROSE_, PALE = ONE('b83c9c'), ONE('f45cc8'), ONE('ffd4f4')
def under(rock, lip, seed, metal='5c6478', wide=128, h=32, least=17, band=9):
    """The side of a plate: a lip of the land on it, a riveted girder, then the dark stone that hangs below and breaks off in points."""
    a = hanging(rock, None, seed, wide, h, least=least); R = ramp(metal, 7, .35, 1.25); L = ramp(lip, 7, .45, 1.15); y, x = np.mgrid[0:h, 0:wide]; dim = np.clip(1.08 - y / h * .8, .25, 1)[..., None]; a[..., :3] *= dim
    m = (y >= 4) & (y < band); v = np.where(y == 4, 5.2, np.where(y == band - 1, 1.2, 3.2)) - (x % 32 == 0) * 1.6 + (x % 32 == 1) * 1. + ((x % 8 == 4) & (y == 6)) * 1.8; a[m, :3] = shade(np.clip(v, 0, 6), R)[m]; a[m, 3] = 255
    d = 4 + (noise(wide, 4, 4, seed + 5)[0] * 2.4).astype(int); m = y < d[None]; a[m, :3] = shade(np.clip(5.2 - y * .8 + (noise(wide, 32, 2, seed)[:h] - .5) * 2, 0, 6), L)[m]; a[m, 3] = 255
    for q in range(12, wide, 32): a[band:band + 2, q:q + 2, :3] = hx('ffe4a0'); a[band + 2, q:q + 2, :3] = hx('d89848'); a[band:band + 3, q:q + 2, 3] = 255        # lamps that light the Shell below
    return a
def deck(base, seed, n=128, cell=32, line=None):
    """Metal plating in panels with a seam round each, for spans and platforms."""
    R = ramp(base, 7, .45, 1.2); r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n]; a, b = x % cell, y % (cell // 2); k = r.random((n // (cell // 2), n // cell))[y // (cell // 2), x // cell]
    v = 3. + k * .9 + ((a == 0) | (b == 0)) * 1.2 - ((a == cell - 1) | (b == cell // 2 - 1)) * 1.7 + (((a == 3) | (a == cell - 4)) & ((b == 3) | (b == cell // 2 - 4))) * 1.5 + ((x + y) % 4 == 0) * (k > .55) * .5; o = shade(v, R)
    if line: o[(a >= cell // 2 - 1) & (a <= cell // 2) & (b > 4) & (b < 11)] = hx(line)
    return o
def spire(f, top=True, live=True, w=60, stone='34313f', base='6c6a7c', extra=(), y=-16, foot=True):
    """One storey of a Spire: a dark obelisk with a line of light down its face. The top storey ends in a point; the others end in a collar from which the light goes on up to the next."""
    m = Mat(stone, rows(9, .8, 14), n=6, dark=.4, light=1.5); b = Mat(base, brick(9, 5, .7)); Z = 118 if top else 112; glow = [PINK, ROSE_, PALE] if live else [ONE('4a3c50'), ONE('584a60'), ONE('6c5c74')]; r1 = 6.6 if top else 8
    a = ([prism(0, y, 27, 0, 4, b, 8, a=.39), prism(0, y, 22, 4, 8, b, 8, a=.39)] if foot else []) + [prism(0, y, 14, 8, Z, m, 8, r1=r1, a=.39)] + ([prism(0, y, 6.6, Z, Z + 17, m, 8, r1=.4, a=.39)] if top else [prism(0, y, 8, Z, Z + 7, b, 8, r1=11, a=.39), prism(0, y, 8.6, Z + 7, Z + 8, glow[1], 8, a=.39)])
    for z, r in ((34, 13.8), (66, 12), (98, 10.4)): a.append(prism(0, y, r, z, z + 3, b, 8, a=.39))
    for k in range(8):
        z0 = 12 + k * 12; r = 13.4 - z0 * .063; a.append(box(0, y + r * .95, 2.6 if k % 3 else 4.4, 1.6, z0, z0 + 10, glow[2 if live and (k + f) % 4 == 0 else 1 if live or k % 3 else 0]))
    for s_ in (-1, 1): a.append(box(s_ * 9.6, y + 8.6, 1.6, 1.6, 12, 30, glow[0]))
    p = deep5(draw(w, 160, a + list(extra), 3)); H = p.shape[0]; p = np.pad(p, ((max(0, 160 - H), 0), (0, 0), (0, 0)))[-160:]; H, W = p.shape[:2]
    if not live: return p
    mid = np.arange(W) + .5 - W / 2; tip = np.where((p[:, np.abs(mid) < 2, 3] > 127).any(1))[0][0]; Y, X = np.mgrid[0:H, 0:W]; d = np.abs(X + .5 - W / 2); q = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]; back = -y; thick = 1.6 if top else 2.6
    on = (Y < tip + 4) & (d < thick) & (p[..., 3] < 128) & (Y / max(tip, 1) + .35 > q); p[on] = (*hx('ffd4f4'), 255, back); on = (Y < tip + 2) & (d < thick + 3) & (p[..., 3] < 128) & ((Y + f * 3) % 12 / 12 * .6 + .2 * Y / max(tip, 1) > q); p[on] = (*hx('f45cc8'), 255, back)
    return p
def spires(s, top=True, live=True, name='spire', **k): s.add(name, sheet([[spire(f, top, live, **k) for f in range(4 if live else 1)]]))
def lit(px=6, pz=7, w=3, h=4, z0=4, z1=99, share=.6, x0=1, tex=None, seed=0, glass_=None): return panes(px, pz, w, h, z0, z1, glass_ or G, None, share, x0, tex, None, seed)
def tower(x, y, w, d, z0, z1, wall, roof=None, seed=0, **k): m = wall.with_(lit(seed=seed, x0=x - w / 2 + 1.4, z0=z0 + 3, z1=z1 - 1, tex=wall.tex, **k)); return [box(x, y, w, d, z0, z1, m), box(x, y, w + 1.4, d + 1.4, z1 - .6, z1 + 1.2, roof or wall)]
def dome(x, y, z, r, m, sq=.9, tall=1.): return Above2(Ball((x, y, z), (r, r * sq, r * tall), m), z)
def ring(f, x, y, rx, ry, n, a0=0, a1=2 * math.pi):
    """Something set out along an oval, back to front."""
    out = []
    for i in range(n): t = a0 + (a1 - a0) * i / (n if a1 - a0 > 6.2 else n - 1); out += f(x + math.cos(t) * rx, y + math.sin(t) * ry, i)
    return out
def flame(x, y, z, k=1., cols=('ff8c34', 'ffd878')): return [Ball((x, y, z + 2 * k), (2.4 * k, 2 * k, 3.6 * k), ONE(cols[0])), Ball((x, y + 1.6 * k, z + 1.6 * k), (1.3 * k, 1 * k, 2 * k), ONE(cols[1]))]
def neon(x, y, z, w, h, c1, c2='ffffff'): return [box(x, y, w + 1.6, 1., z - .8, z + h + .8, Mat('241c34')), box(x, y + .6, w, .8, z, z + h, ONE(c1)), box(x, y + 1.1, w * .5, .6, z + h * .35, z + h * .65, ONE(c2))]
def spots_on(a, *lights): return a
def one(id_, types, on, *covers, category='buildings', tags=''): return ground(id_, types, on=on, category=category, tags=tags, cover=list(covers))
HEAD = lambda sid, name, genres, glow=16, clouds=16: f"""
id: {sid}
name: {name}
scale: overworld
genres: [{genres}]
size: 32
light: {{ glow: {glow}, clouds: {clouds}, blur: 32 }}
ground:
"""
ROOMS = lambda room, exit_, around, buildings, houses, lamp: f"""rooms:
  layout: streets
  room: {room}
  exit: {exit_}
  around: [{around}]
  buildings: [{buildings}]
  houses: [{houses}]
  corners: [{lamp}]
"""
NIGHT_ = "palettes:\n  - { id: night, name: Night, colours: windows, night: true, light: { glow: 60, mist: 14, blur: 35 } }\n"
def way(id_, types, tiles, width=12, joins='', over=None, on=None, turn=False, wide=True): return f"  - {{ id: {id_}, types: [{types}], " + (f'over: [{over}], ' if over else '') + (f'on: {on}, ' if on else '') + f"joins: [{joins}], tiles: {tiles}, rim: {tiles}-rim, width: {width}, wide: {str(wide).lower()}" + (', turn: true' if turn else '') + ' }\n'
def ship(hull, bag, f, w=60, h=40):
    """An airship heading right."""
    a = [Ball((0, -8, 27), (22, 8, 8), Mat(bag, boards(9, .8))), Hull([((0, 1, .5), 0), ((0, -1, .5), 16), ((1, 0, -.4), 12), ((-1, 0, -.3), 11), ((0, 0, 1), 14), ((0, 0, -1), -7)], Mat(hull, boards(4, .8))), slab([(-27, -9), (-15, -9), (-15, -7), (-27, -7)], 24, 34, Mat(hull)), box(-15, -8, 2, 3 + (f % 2) * 5, 9, 12, Mat('d8d4c8')), box(4, -1, 12, .8, 10, 12, G[1])]
    return feet(draw(w, h, a, 1, foot=0))
def side(s, name, rock_, lip, seed, **k):
    """The two strips of a ground: what hangs under a plate's edge, and the low bank it has beside water."""
    R = ramp(rock_, 7, .5, 1.2); s.add('under-' + name, under(rock_, lip, seed, **k)); s.add('low-' + name, edge(['%02x%02x%02x' % tuple(int(v) for v in R[q]) for q in (5, 4, 3, 2)], seed + 20))
def plate(id_, types, name=None, joins='', **k): n = name or id_; return ground(id_, types, bank='low-' + n, cliff='under-' + n, joins=joins, **k)
def grave(x, y): return x, y
def hexes(w, h, parts, seed=1, **k): return draw(w, h, parts, seed, **k)
def trunkline(pts, t, m): return [beam(p, q, t, m) for p, q in zip(pts, pts[1:])] + [Ball(p, t * .58, m) for p in pts]
STONE_ = '56566a'
LINE = dict(bin=('3c8cd8', '8cd0ff', 'f0fbff'), drasin=('b83c9c', 'f45cc8', 'ffd4f4'), ever=('38a0a8', '84ecec', 'f0ffff'), dele=('d8641c', 'ff9c3c', 'ffe8b4'), lost=('5c4888', '9470c8', 'd8c4f0'))
def weathered(tex, seed, cracks=9, deep=1.7):
    """A wall's texture with long cracks down it and stains, as on stone that has stood for ages."""
    def t(u, v, r, wall):
        st, ov = tex(u, v, r, wall); g = np.random.default_rng(seed)
        for _ in range(cracks):
            x, z, l, p = g.uniform(u.min(), u.max()), g.uniform(20, max(40, v.max())), g.uniform(30, 110), g.uniform(0, 6); st = st + ((np.abs(u - x - np.sin(v * .09 + p) * 5 - np.sin(v * .31 + p) * 2) < 1.1) & (np.abs(v - z) < l / 2)) * -deep
        return st + np.sin(u * .11 + seed) * np.sin(v * .035 + seed * 2) * .7, ov
    return t
def giant(f, r0, slope, h, line, seed=1, tip=False, extra=(), y=None, foot=True, fade_=110, cracks=9):
    """A Spire as big as a mountain: one long cone with a line of light down its face. With `tip` it ends in a slim collar and a blunt point; else it fades where it goes on up through the next Plate."""
    y = -r0 * .62 if y is None else y; R = lambda z: r0 - slope * z; m = Mat(STONE_, weathered(rows(13, .55, 22), seed, cracks), n=7, dark=.30, light=1.34); b = Mat('6c6c80', brick(11, 6, .7)); a = [prism(0, y, r0, 0, h, m, 20, r1=R(h), a=.157)]
    if foot: a += [prism(0, y, r0 + 5, 0, 6, b, 20, a=.157)]
    if tip: a += [prism(0, y, R(h) + 3, h - 26, h - 20, b, 16), prism(0, y, R(h) + .5, h, h + 4, b, 16), prism(0, y, R(h) * .6, h + 4, h + 12, ONE(line[1]) if line else b, 12, r1=R(h) * .3)]
    if line:
        c = [ONE(v) for v in line]; n = int(h // 14)
        for k in range(n):
            z = 11 + k * 14; w = max(2., 5.4 - z * .004); q = y + R(z + 7) + .4; a += [box(0, q - 1.4, w + 3, 2, z, z + 14, c[0]), box(0, q - .6, w, 2, z, z + 14, c[2 if (k + f) % 4 == 0 else 1])]
    p = deep5(draw(max(60, int(r0 * 2 + 24)), h + 60, a + list(extra), 3, foot=3)); H, W = p.shape[:2]
    if not tip and fade_:
        Y, X = np.mgrid[0:H, 0:W]; q = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]; top = np.where((p[..., 3] > 127).any(1))[0][0]; p[(Y - top) / fade_ < q + .02, 3] = 0
        o = np.where((p[..., 3] > 127).any(1))[0][0]; p = p[o:]
    return p
def giants(s, name, r0, slope, h, line, frames=4, **k): s.add(name, sheet([same([giant(f, r0, slope, h, line, **k) for f in range(frames if line else 1)])]))

def far(s, tone='4c8088', lip='6ca09c', seed=900):
    """Plates so far off that the light of Gapspace has washed them out: flat ground with a few lit windows, and a dead Spire on some."""
    g = dirt(tone, seed, stones=60, contrast=(.86, 1.1)); r = np.random.default_rng(seed)
    for _ in range(46): x, y = r.integers(2, 126, 2); g[y, x, :3] = hx('d8d0a0')
    s.add('farplate', g); a = under(tone, lip, seed + 1, metal=tone); a[..., :3] = a[..., :3] * .45 + np.array(hx('3c7078')) * .55; s.add('under-farplate', a); s.add('low-farplate', edge([lip, tone], seed + 2))
    q = giant(0, 21, .05, 300, None, 5, tip=True, foot=False, cracks=3); m = q[..., 3] > 127; q[m, :3] = q[m, :3] * .3 + np.array(hx('4c8890')) * .7; s.add('farspire', q)
    t = draw(40, 40, [box(x, y, 5, 5, 0, z, Mat(tone)) for x, y, z in ((-13, -14, 12), (-6, -10, 20), (0, -16, 27), (5, -9, 15), (12, -13, 22), (15, -6, 9), (-11, -4, 8))], 2, shadow=False); s.add('fartown', t)
FAR = lambda: plate('farplate', 'far-plate', category='ground') + one('fartown', 'far-town', 'farplate', c('fartown'), category='buildings') + one('farspire', 'far-spire', 'farplate', c('farspire', landmark=True), category='monuments')
def giant_grounds(on, *who): return ''.join(one('giant-' + n, 'spire-' + n, on[n] if isinstance(on, dict) else on, c('giant-' + n, landmark=True, shadow='cast', **({'frames': 4} if n != 'dead' else {}), light='[[0, -60, 96], [0, -128, 96]]' if n != 'dead' else '[[-20, -8, 60], [20, -8, 60]]'), category='monuments', tags='power') for n in who)
