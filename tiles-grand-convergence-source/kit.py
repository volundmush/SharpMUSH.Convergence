"""Draws pixel art for tile sets from simple solids: a small ray caster, materials with few shades, and textures that repeat.
Everything is seen from the south at a slant: x goes right, y towards the viewer, z up, one pixel a step for each."""
import colorsys, math, os
import numpy as np
from PIL import Image
S = 32
LIGHT = np.array([-.50, .42, .76]); LIGHT /= np.linalg.norm(LIGHT)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

def ramp(base, n=6, dark=.36, light=1.32, shift=.045):
    """Shades of a colour, dark to light: shadows lean to blue, lights to yellow."""
    c = hx(base) / 255; h, s, v = colorsys.rgb_to_hsv(*c); out = []
    for i in range(n):
        t = i / (n - 1); k = dark + (1 - dark) * t / .72 if t < .72 else 1 + (light - 1) * (t - .72) / .28
        to = .69 if t < .72 else .14; w = shift * abs(t - .72) / .72 * 2.4
        d = ((to - h + .5) % 1) - .5; r, g, b = colorsys.hsv_to_rgb((h + d * w) % 1, min(1, s * (1.12 - .3 * t) + .05 * (1 - t)), min(1, v * k))
        out.append((r * 255, g * 255, b * 255))
    return np.array(out)

UNLIT = 'foam', 'cars', 'flowers', 'void', 'cloud', 'sky', 'bridge', 'nest'  # Never as bright as a window at night, whatever colours they share with one.

class Mat:
    """A ramp, and a texture that moves the shade or paints another material: tex(u, v, r) gives (steps, mask -> Mat pairs)."""
    def __init__(self, base, tex=None, n=6, flat=None, **k):
        self.ramp = ramp(base, n, **k) if isinstance(base, str) else np.array(base, float); self.tex = tex; self.flat = flat
    def with_(self, tex): m = Mat(self.ramp, tex, flat=self.flat); return m
ONE = lambda h: Mat(np.array([hx(h)]), flat=0)   # one colour, whatever the light

# ---- solids: each gives, for rays at screen x, y, the height it is met at and the side's normal
class Hull:
    def __init__(s, planes, mat, faces=None): s.p = [(np.array(n, float) / np.linalg.norm(n), d / np.linalg.norm(n)) for n, d in planes]; s.mat = mat; s.faces = faces or {}
    def span(s, ox, oy, oz, dx, dy, dz):
        """Where a ray enters and leaves it: from point o along d."""
        lo, hi = np.full(np.shape(ox), -1e9), np.full(np.shape(ox), 1e9); at = np.full(np.shape(ox), -1)
        for i, (n, d) in enumerate(s.p):
            k = n[0] * dx + n[1] * dy + n[2] * dz; r = d - n[0] * ox - n[1] * oy - n[2] * oz
            if abs(k) < 1e-9: hi = np.where(r < 0, -1e9, hi); continue
            t = r / k
            if k > 0: m = t < hi; hi = np.where(m, t, hi); at = np.where(m, i, at)
            else: lo = np.maximum(lo, t)
        return lo, hi, at
    def hit(s, sx, sy):
        lo, hi, at = s.span(sx, sy, np.zeros_like(sx), 0, 1, 1); ok = (hi > lo + 1e-6) & (hi < 1e8)
        n = np.array([p[0] for p in s.p])[at]; return np.where(ok, hi, -1e9), n, at
    def shades(s, x, y, z):
        lo, hi, _ = s.span(x, y, z, *LIGHT); return (hi > np.maximum(lo, 0) + .8) & (hi < 1e8)
class Ball:
    def __init__(s, c, r, mat): s.c = np.array(c, float); s.r = np.array(r if np.ndim(r) else (r, r * .74, r * .74), float); s.mat = mat; s.faces = {}
    def solve(s, ox, oy, oz, d):
        o = [(ox - s.c[0]) / s.r[0], (oy - s.c[1]) / s.r[1], (oz - s.c[2]) / s.r[2]]; d = np.array(d) / s.r
        a, b, c = d @ d, sum(o[i] * d[i] for i in range(3)), sum(q * q for q in o) - 1; q = b * b - a * c
        return q >= 0, (-b + np.sqrt(np.maximum(q, 0))) / a
    def hit(s, sx, sy):
        ok, t = s.solve(sx, sy, np.zeros_like(sx), (0, 1, 1)); p = [sx, sy + t, t]
        n = np.stack([(p[i] - s.c[i]) / s.r[i] ** 2 for i in range(3)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        return np.where(ok, t, -1e9), n, np.zeros(sx.shape, int)
    def shades(s, x, y, z): ok, t = s.solve(x, y, z, LIGHT); return ok & (t > 1.5)

class Above:
    """The part of a solid that stands over the ground."""
    def __init__(s, of): s.of, s.mat, s.faces = of, of.mat, of.faces
    def hit(s, sx, sy): z, n, at = s.of.hit(sx, sy); return np.where(z >= 0, z, -1e9), n, at
    def shades(s, x, y, z): return s.of.shades(x, y, z)

def turned(planes, a, cx, cy):
    c, s = math.cos(a), math.sin(a); return [((n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2]), d - 0 + 0) for n, d in planes], (cx, cy)
def moved(planes, cx, cy, a=0):
    out = []; c, s = math.cos(a), math.sin(a)
    for n, d in planes: m = (n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2]); out.append((m, d + m[0] * cx + m[1] * cy))
    return out
def box(cx, cy, w, d, z0, z1, mat, a=0, top=None):
    """w across, d deep, about its middle; top is another material for its upper side."""
    return Hull(moved([((1, 0, 0), w / 2), ((-1, 0, 0), w / 2), ((0, 1, 0), d / 2), ((0, -1, 0), d / 2), ((0, 0, 1), z1), ((0, 0, -1), -z0)], cx, cy, a), mat, {4: top} if top else None)
def gable(cx, cy, w, d, z0, h, mat, wall, along='x', a=0, eave=0):
    """A pitched roof whose ridge runs along x or y, its ends in the wall's material."""
    if along == 'x': p = [((1, 0, 0), w / 2), ((-1, 0, 0), w / 2), ((0, h, d / 2 + eave), (d / 2 + eave) * (h + z0)), ((0, -h, d / 2 + eave), (d / 2 + eave) * (h + z0)), ((0, 0, -1), -z0)]; f = {0: wall, 1: wall}
    else: p = [((0, 1, 0), d / 2), ((0, -1, 0), d / 2), ((h, 0, w / 2 + eave), (w / 2 + eave) * (h + z0)), ((-h, 0, w / 2 + eave), (w / 2 + eave) * (h + z0)), ((0, 0, -1), -z0)]; f = {0: wall, 1: wall}
    return Hull(moved(p, cx, cy, a), mat, f)
def hip(cx, cy, w, d, z0, h, mat, a=0, run=None):
    """A roof that slopes on all four sides; run is how far each side slopes in (half the depth: a ridge)."""
    r = run or min(w, d) / 2
    return Hull(moved([((h, 0, r), r * z0 + h * w / 2), ((-h, 0, r), r * z0 + h * w / 2), ((0, h, r), r * z0 + h * d / 2), ((0, -h, r), r * z0 + h * d / 2), ((0, 0, -1), -z0), ((0, 0, 1), z0 + h)], cx, cy, a), mat)
def prism(cx, cy, r, z0, z1, mat, k=14, top=None, r1=None, sq=1., a=0, topm=None):
    """A round tower, cone or drum: r at its foot, r1 at its top."""
    r1 = r if r1 is None else r1; h = z1 - z0; p = []
    for i in range(k):
        t = 2 * math.pi * (i + .5) / k + a; p.append(((math.cos(t) * h, math.sin(t) * h, r - r1), r * h + (r - r1) * z0))
    p += [((0, 0, 1), z1), ((0, 0, -1), -z0)]; return Hull(moved(p, cx, cy), mat, {k: topm} if topm else None)
def rock(cx, cy, r, h, mat, seed, k=13, z0=0, flat=.0, deep=.8):
    """A boulder or peak: a heap of planes about a point."""
    g = np.random.default_rng(seed); p = [((0, 0, -1), -z0)]
    for i in range(k):
        t = 2 * math.pi * (i + g.uniform(-.35, .35)) / k; up = g.uniform(.45, 1.15); n = np.array([math.cos(t) / r, math.sin(t) / (r * deep), up / h]); n /= np.linalg.norm(n)
        q = np.array([r * .5 * math.cos(t), r * deep * .5 * math.sin(t), z0 + h * .5]) * g.uniform(.86, 1.08); p.append((n, n @ q + 0))
    if flat: p.append(((g.uniform(-.1, .1), g.uniform(-.1, .1), 1), z0 + h * flat))
    return Hull(moved(p, cx, cy), mat)
def slab(pts, z0, z1, mat, top=None):
    """A flat shape cut from a convex outline (x, y), clockwise as seen on screen."""
    p = [((0, 0, 1), z1), ((0, 0, -1), -z0)]
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]; n = (y1 - y0, -(x1 - x0), 0); p.append((n, n[0] * x0 + n[1] * y0))
    cx, cy = np.mean(pts, 0)
    p = [q if i < 2 or q[0][0] * cx + q[0][1] * cy <= q[1] else (tuple(-v for v in q[0]), -q[1]) for i, q in enumerate(p)]
    return Hull(p, mat, {0: top} if top else None)
def beam(a, b, t, mat):
    """A bar from a to b, t thick."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); t /= 2
    return Hull([(d, d @ b), (-d, -d @ a), (u, u @ a + t), (-u, -(u @ a) + t), (w, w @ a + t), (-w, -(w @ a) + t)], mat)

def room(w, h, solids, foot, most=40):
    """The size that holds all of them, and the foot in it: a picture grows rather than cut anything off."""
    sx, sy = np.meshgrid(np.arange(w + 2 * most) + .5 - w / 2 - most + 1e-4, np.arange(h + 2 * most) + .5 - (h + most - foot)); on = np.zeros(sx.shape, bool)
    for s in solids: on |= s.hit(sx, sy)[0] > -1e8
    ys, xs = np.where(on)
    if not len(ys): return w, h, foot
    side = max(0, most - xs.min(), xs.max() + 1 - most - w); below = max(0, ys.max() + 1 - most - h); return int(w + 2 * side), int(h + max(0, most - ys.min()) + below), int(foot + below)
def draw(w, h, solids, seed=0, outline=True, foot=3, shadow=True, amb=.40, glow=()):
    """A picture of solids standing with their ground origin at its bottom middle, foot pixels up: w by h, or as much more as they need."""
    w, h, foot = room(w, h, solids, foot)
    sx, sy = np.meshgrid(np.arange(w) + .5 - w / 2, np.arange(h) + .5 - (h - foot)); sx = sx + 1e-4; Z = np.full((h, w), -1e9); N = np.zeros((h, w, 3)); M = np.full((h, w), -1); W = np.full((h, w), -1); mats = []; r = np.random.default_rng(seed)
    def key(m):
        if m not in mats: mats.append(m)
        return mats.index(m)
    for i, s in enumerate(solids):
        z, n, at = s.hit(sx, sy); m = z > Z
        if not m.any(): continue
        Z = np.where(m, z, Z); N[m] = n[m]; W[m] = i; M[m] = key(s.mat)
        for f, other in s.faces.items():
            if other is not None: M[m & (at == f)] = key(other)
    on = M >= 0; X, Y = sx, sy + Z; lit = np.clip(N @ LIGHT, 0, 1)
    if shadow:
        dark = np.zeros((h, w), bool)
        for i, s in enumerate(solids): dark |= s.shades(X + N[..., 0] * .3, Y + N[..., 1] * .3, Z + N[..., 2] * .3) & on
        lit = np.where(dark, lit * .15, lit)
    val = amb + (1.12 - amb) * lit; rgb = np.zeros((h, w, 3)); out = np.zeros((h, w), bool); lev = np.zeros((h, w), int)
    wall = np.abs(N[..., 2]) < .35; side = np.abs(N[..., 0]) > np.abs(N[..., 1])
    U = np.where(wall & side, Y, X); V = np.where(wall, Z, np.where(np.abs(N[..., 2]) > .9, Y, Z * 1.0 + 0)); 
    for k, m in enumerate(list(mats)):
        q = M == k
        if not q.any(): continue
        paint(m, q, U, V, val, r, rgb, lev, wall)
    # lines: where one thing stands before another, and round the outside
    pad = np.pad(Z, 1, constant_values=-1e9); far = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = pad[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]; far |= on & (q > Z + 5)
    rgb[far] = rgb[far] * .74
    if outline:
        a = np.pad(on, 1); rim = on & ~(a[:-2, 1:-1] & a[2:, 1:-1] & a[1:-1, :-2] & a[1:-1, 2:]); base = np.array([(m.ramp[0] * .62 + np.array([10, 8, 22]) * .38) for m in mats]); rgb[rim] = base[M[rim]]
    return np.dstack([rgb, on * 255., np.where(on, np.maximum(0, foot - Y), 0)])
def paint(m, q, U, V, val, r, rgb, lev, wall):
    n = len(m.ramp); step = np.zeros(q.shape); over = []
    if m.tex: step, over = m.tex(U, V, r, wall)
    l = np.clip(np.floor(val * n * .86 + step + .02), 0, n - 1).astype(int) if m.flat is None else np.full(q.shape, m.flat); rgb[q] = m.ramp[l][q]
    for mask, other in over:
        if (mask & q).any(): paint(other, mask & q, U, V, val, r, rgb, lev, wall)

# ---- textures
no = lambda: []
def speck(amount=.12, one=1, runs=1):
    def t(u, v, r, wall): a = r.random(u.shape); return (a < amount) * -1. * one + (a > 1 - amount) * one, []
    return t
def brick(w=6, h=3, line=1.): 
    def t(u, v, r, wall): j = np.floor(v / h); return (((v % h) < 1) | (((u + (j % 2) * w / 2) % w) < 1)) * -line + ((np.sin(np.floor((u + (j % 2) * w / 2) / w) * 91.7 + j * 37.3) > .7) * .8), []
    return t
def boards(w=4, line=1.):
    def t(u, v, r, wall): return ((u % w) < 1) * -line + (np.sin(np.floor(u / w) * 71.3) > .4) * .7, []
    return t
def rows(h=3, line=1., w=0):
    """Courses of tiles or slates down a roof."""
    def t(u, v, r, wall): j = np.floor(v / h); return ((v % h) < 1) * -line - (((u + (j % 2) * w / 2) % w < 1) * line * .7 if w else 0), []
    return t
def panes(px, pz, w, h, z0=3, z1=99, glass=None, frame=None, lit=.45, x0=0, inner=None, door=None, seed=0, sill=None):
    """Rows of windows px and pz apart, each w by h, over another texture; lit is the share that light up at night."""
    def t(u, v, r, wall):
        a, b = (u - x0) % px, (v - z0) % pz; i, j = np.floor((u - x0) / px), np.floor((v - z0) / pz); on = wall & (v >= z0) & (v < z1) & (a < w) & (b < h)
        pick = np.abs(np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453) % 1; st, over = inner(u, v, r, wall) if inner else (np.zeros(u.shape), [])
        over = list(over)
        if frame: over.append((wall & (v >= z0 - 1) & (v < z1 + 1) & (((a < w + 1) | (a >= px - 1)) & ((b < h + 1) | (b >= pz - 1))), frame))
        if sill: over.append((wall & (v >= z0 - 1) & (v < z1) & (a < w) & (b >= pz - 1), sill))
        g, l, hi = glass; over += [(on & (pick >= lit), g), (on & (pick < lit), l), (on & (a < 1) & (b >= h - 1), hi)]
        if door: over.append((wall & (np.abs(u - door[0]) < door[1]) & (v < door[2]), door[3]))
        return st, over
    return t
def bands(*zs, inner=None):
    """Stripes: (from, to, material) by height."""
    def t(u, v, r, wall):
        st, over = inner(u, v, r, wall) if inner else (np.zeros(u.shape), []); return st, list(over) + [((v >= a) & (v < b), m) for a, b, m in zs]
    return t
def spots(inner=None, *at):
    """Rectangles on a wall: (u0, u1, v0, v1, material)."""
    def t(u, v, r, wall):
        st, over = inner(u, v, r, wall) if inner else (np.zeros(u.shape), []); return st, list(over) + [((u >= a) & (u < b) & (v >= c) & (v < d), m) for a, b, c, d, m in at]
    return t

# ---- grounds
def noise(w, h, step, seed):
    """Smooth noise that repeats after w by h."""
    r = np.random.default_rng(seed); n = r.random((max(1, h // step), max(1, w // step))); y, x = np.mgrid[0:h, 0:w] / step; fx, fy = x % 1, y % 1; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    i, j = x.astype(int) % n.shape[1], y.astype(int) % n.shape[0]; k, l = (i + 1) % n.shape[1], (j + 1) % n.shape[0]
    return (n[j, i] * (1 - fx) + n[j, k] * fx) * (1 - fy) + (n[l, i] * (1 - fx) + n[l, k] * fx) * fy
def cloud(w, h, seed, steps=(32, 16, 8, 4), fall=.55):
    a = sum(noise(w, h, s, seed + i) * fall ** i for i, s in enumerate(steps)); a = np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size; return a
def shade(level, ramp_): return ramp_[np.clip(np.floor(level), 0, len(ramp_) - 1).astype(int)]
def stamp(a, marks, seed, count, ramp_, room=None):
    """Small marks of a few pixels, scattered with wrap: each mark is rows of digits (shades) and dots."""
    r = np.random.default_rng(seed); h, w = a.shape[:2]
    for _ in range(count):
        m = marks[r.integers(len(marks))]; x, y = r.integers(w), r.integers(h)
        if room is not None and not room[y, x]: continue
        for j, row in enumerate(m):
            for i, c in enumerate(row):
                if c != '.': a[(y + j) % h, (x + i) % w] = ramp_[int(c)] if c.isdigit() else ramp_['abcdefgh'.index(c) + 10]
    return a
TUFT = [['5.5', '.4.'], ['.5', '54', '.3'], ['5.', '45', '3.'], ['5..5', '.45.']]
PEBBLE = [['45', '23'], ['454', '232'], ['5', '2']]
def grass(base, seed, n=128, tufts=150, low=2.3, wide=1.7, flowers=None):
    R = ramp(base, 7, .5, 1.24); a = shade(low + cloud(n, n, seed) * wide + (np.random.default_rng(seed).random((n, n)) < .07) * .9, R); stamp(a, TUFT, seed + 1, tufts, R)
    if flowers:
        for i, f in enumerate(flowers): stamp(a, [['5'], ['55'], ['5', '3']], seed + 5 + i, 26, ramp(f))
    return a
def dirt(base, seed, n=128, stones=60, low=2.2, wide=1.9, contrast=(.55, 1.2)):
    R = ramp(base, 7, *contrast); a = shade(low + cloud(n, n, seed) * wide + (np.random.default_rng(seed).random((n, n)) < .05) * -.8, R); return stamp(a, PEBBLE, seed + 1, stones, R)
def dunes(base, seed, n=128, waves=8, lean=2, size=.55):
    R = ramp(base, 7, .62, 1.16); y, x = np.mgrid[0:n, 0:n]; w = np.sin(2 * np.pi * (y * waves / n + x * lean / n) + noise(n, n, 32, seed) * 7 + noise(n, n, 16, seed + 1) * 2)
    return shade(3 + w * 1.1 * size + cloud(n, n, seed + 3) * 1.1, R)
def flags(base, seed, n=128, cell=16, gap=1, bevel=True, grime=.8, dark=0, offset=True, contrast=(.5, 1.2), low=2.6, wide=1.3):
    """Square stones in rows, each its own shade."""
    R = ramp(base, 7, *contrast); r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n]; j = y // cell; u = (x + (j % 2) * (cell // 2 if offset else 0)) % n; i = u // cell; k = r.random((n // cell, n // cell))[j, i]
    a, b = u % cell, y % cell; v = low + k * wide + (cloud(n, n, seed + 1) - .5) * grime
    if bevel: v += ((a == 0) | (b == 0)) * .9 - ((a == cell - 1 - gap) | (b == cell - 1 - gap)) * .9
    v = np.where((a >= cell - gap) | (b >= cell - gap), dark, v); return shade(v, R)
def cobbles(base, seed, n=128, cell=8):
    R = ramp(base, 7, .42, 1.2); r = np.random.default_rng(seed); g = n // cell; px, py = (np.arange(g)[None] + r.uniform(.2, .8, (g, g))) * cell, (np.arange(g)[:, None] + r.uniform(.2, .8, (g, g))) * cell
    y, x = np.mgrid[0:n, 0:n] + .5; best, two, who = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int); lx = np.zeros((n, n))
    for q in range(g * g):
        dx, dy = (x - px.flat[q] + n / 2) % n - n / 2, (y - py.flat[q] + n / 2) % n - n / 2; d = np.hypot(dx, dy * 1.15); m = d < best; two = np.where(m, best, np.minimum(two, d)); lx = np.where(m, -(dx + dy), lx); who = np.where(m, q, who); best = np.minimum(best, d)
    return shade(np.where(two - best < 1.0, .4, 3 + r.random(g * g)[who] * 1.2 + lx * .14), R)
def planks(base, seed, n=128, wide=8, long=48, gap=.6):
    R = ramp(base, 7, .5, 1.2); r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n]; j = y // wide; off = r.integers(0, n, n // wide)[j]; long = n // max(1, round(n / long)); i = ((x + off) % n) // long
    k = r.random((n // wide, n // long + 1))[j, i]; grain = noise(n, n, 2, seed)[:, np.arange(n) // 6 * 6 % n]; v = 2.8 + k * 1.5 + (grain - .5) * 1.2
    return shade(np.where((y % wide == wide - 1) | ((x + off) % long == 0), gap, v), R)
def water(base, seed, n=128, frames=4, glint=None, deep=0, count=70, still=False):
    """Water in frames that lead back to the first: slow broad shades, and short bright lines that come and go."""
    R = ramp(base, 7, .62, 1.3); out = []; r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] * 2 * np.pi / n; c = cloud(n, n, seed); ks = [(r.integers(-4, 5), r.integers(2, 6), r.uniform(0, 7), r.choice([-1, 1])) for _ in range(6)]
    at = [(r.integers(n), r.integers(n), r.integers(3, 8), r.integers(4)) for _ in range(count)]
    for f in range(frames):
        t = 2 * np.pi * f / frames; v = sum(np.sin(a * x + b * y + p + s * t) for a, b, p, s in ks) / 6 ** .5; g = shade(2.4 - deep + c * 1.2 + v * .42, R).copy()
        for px, py, l, ph in at:
            q = (f + ph) % 4; k = l if q == 1 else l - 2 if q in (0, 2) else 0
            for i in range(k): g[py, (px + i + (l - k) // 2) % n] = R[5 if q == 1 else 4] if glint is None else hx(glint)
            for i in range(max(0, k - 2)): g[(py + 1) % n, (px + 1 + i) % n] = R[max(0, int(1 - deep))]
        out.append(g)
    return np.concatenate(out)

# ---- edges: strips repeated along an edge, one row for each step from it
def edge(colours, seed=0, wide=64, ragged=1, solid=1):
    """Rows of colours from the edge out; each column stops a little sooner or later."""
    r = np.random.default_rng(seed); n = len(colours); a = np.zeros((n, wide, 4)); end = n - np.round(noise(wide, 4, 4, seed)[0] * ragged + r.random(wide) * ragged * .5)
    for y, c in enumerate(colours): a[y, :, :3] = hx(c); a[y, :, 3] = (y < end) * 255
    a[:solid, :, 3] = 255; return a
def face(base, h, seed, kind='rock', wide=64, top=1.):
    """The side of a cliff, a wall or a quay, seen under its edge."""
    R = ramp(base, 7, .32, 1.2); y, x = np.mgrid[0:h, 0:wide]
    if kind == 'brick': j = y // 4; v = 3.4 - ((y % 4 == 3) | ((x + (j % 2) * 4) % 8 == 7)) * 1.6 + (np.sin((x + (j % 2) * 4) // 8 * 91.7 + j * 37.3) > .5) * .7
    elif kind == 'block': j = y // 8; v = 3.4 - ((y % 8 == 7) | ((x + (j % 2) * 8) % 16 == 15)) * 1.8 + ((y % 8 == 0)) * .8 + (np.sin((x + (j % 2) * 8) // 16 * 91.7 + j * 37.3) > .3) * .6
    elif kind == 'metal': v = 3.2 + (y % 10 == 0) * 1.4 - (y % 10 == 9) * 1.6 - (x % 16 == 0) * 1.4 + (x % 16 == 1) * .6
    else: c = noise(wide, 4, 4, seed)[0] * 1.6 + noise(wide, 4, 8, seed + 2)[0] * 1.6; v = 1.6 + c[None] + (noise(wide, max(h, 4), 4, seed + 1)[:h] - .5) * 1.8
    v = v - (y / h) ** 2 * 1.8; v[0] = 5.4 * top; a = shade(v, R); return np.dstack([a, np.full((h, wide), 255.)])
def foam(colour, seed, wide=64, rows_=5, frames=4, second=None):
    out = []; c = hx(colour); d = hx(second or colour)
    for f in range(frames):
        t = 2 * np.pi * f / frames; a = np.zeros((rows_, wide, 4)); n1, n2 = noise(wide, 4, 8, seed)[0], noise(wide, 4, 4, seed + 1 + f)[0]; e = 1.2 + n1 * 1.6 + math.sin(t) * .6
        for y in range(rows_): m = y < e; a[y, m, :3] = c; a[y, m, 3] = 255; l = (np.abs(y - e - 1.8 - .5 * math.sin(t + 1)) < .55) & (n2 > .45); a[y, l, :3] = d; a[y, l, 3] = 255
        out.append(a)
    return np.concatenate(out)

# ---- plants
def tree(w, h, leaf, trunk, seed, crown=(.44, .30, .50), count=16, tw=2.6, sway=0, dots=.16, extra=()):
    """A broad tree: a short trunk under a heap of balls of leaves."""
    r = np.random.default_rng(seed); s = [prism(0, 0, tw * 1.25, 0, h * .5, trunk, 8, r1=tw * .8)]; rx, rz, cz = w * crown[0], h * crown[1], h * crown[2]
    for i in range(count):
        t = r.uniform(0, 2 * np.pi); q = r.uniform(.2, 1) ** .6; rr = r.uniform(.30, .46) * rx; x, z = math.cos(t) * q * (rx - rr * .8), math.sin(t) * q * (rz - rr * .7); s.append(Ball((x, r.uniform(-3, 5), cz + z), (rr, rr * .75, rr * .72), leaf))
    s.append(Ball((0, 0, cz), (rx * .7, rx * .5, rz * .62), leaf)); return draw(w, h, s + list(extra), seed)
def tier(a, inner):
    def t(u, v, r, wall): st, ov = inner(u, v, r, wall) if inner else (np.zeros(u.shape), []); return st + np.where(v < a + 1.5, -1.8, np.where(v < a + 3.5, -.6, np.where(v > a + 8, .5, 0))), ov
    return t
def pine(w, h, leaf, trunk, seed, tiers=4, bare=.12, slim=.42):
    r = np.random.default_rng(seed); s = [prism(0, 0, 2, 0, h * .4, trunk, 8)]; z0 = h * bare
    for i in range(tiers): t = i / tiers; a = z0 + (h * .9 - z0) * t * .86; rr = w * slim * (1 - t * .78); s.append(prism(r.uniform(-.6, .6), 0, rr, a, a + rr * 1.35 + 5, leaf.with_(tier(a, leaf.tex)), 9, r1=.4, a=r.uniform(0, 1)))
    return draw(w, h, s, seed)
def leaves(base, dots=.07, clump=3, **k):
    def t(u, v, r, wall):
        a = r.random((u.shape[0] // clump + 2, u.shape[1] // clump + 2)); a = np.kron(a, np.ones((clump, clump)))[1:u.shape[0] + 1, 2:u.shape[1] + 2]; b = r.random(u.shape); return (a < .16) * -.8 + (a > .84) * .8 + (b < dots) * -1. + (b > 1 - dots) * 1., []
    return Mat(base, t, **k)
def sway(a, amount=1.4, frames=4):
    """Frames in which a picture leans a little to one side and back, more the higher up."""
    h, w = a.shape[:2]; out = []
    for f in range(frames):
        b = np.zeros_like(a); k = math.sin(2 * math.pi * f / frames) * amount
        for y in range(h): d = int(round(k * ((h - y) / h) ** 1.4)); b[y] = np.roll(a[y], d, 0)
        out.append(b)
    return out
def same(pics):
    """Pictures brought to one size, each still standing at its bottom middle."""
    h, w = max(p.shape[0] for p in pics), max(p.shape[1] for p in pics); return [np.pad(p, ((h - p.shape[0], 0), ((w - p.shape[1]) // 2, (w - p.shape[1] + 1) // 2), (0, 0))) for p in pics]
def sheet(cells):
    """cells[variant][frame], or cells[variant] for one frame."""
    if not isinstance(cells[0], list): cells = [[c] for c in cells]
    n = len(cells[0]); flat = same([c for v in cells for c in v]); cells = [flat[i * n:i * n + n] for i in range(len(cells))]
    return np.concatenate([np.concatenate([v[f] for v in cells], 1) for f in range(len(cells[0]))])
flip = lambda a: a[:, ::-1]
def art(rows_, key, scale=1):
    """A picture from rows of letters."""
    a = np.zeros((len(rows_), max(map(len, rows_)), 4))
    for y, row in enumerate(rows_):
        for x, c in enumerate(row):
            if c in key: a[y, x] = (*hx(key[c]), 255)
    return a
def deep5(a, back=0):
    """A picture with how far back each pixel is; one that has none is flat."""
    return a if a.shape[-1] == 5 else np.dstack([a[..., :4], np.full(a.shape[:2], float(back))])
def over(*layers):
    """Pictures of one size laid over each other."""
    layers = same([deep5(l) for l in layers]); out = layers[0].copy()
    for l in layers[1:]: m = l[..., 3] > 127; out[m] = l[m]
    return out
def place(w, h, *parts, foot=3):
    """Small pictures set out on a larger one, back to front: (picture, x of its middle, y of its foot from the bottom)."""
    h = max(h, *(int(math.ceil(y + p.shape[0])) for p, x, y in parts)); w += 2 * max(0, *(int(math.ceil(abs(x) + p.shape[1] / 2 - w / 2)) for p, x, y in parts))
    out = np.zeros((h, w, 5)); parts = [(deep5(p), x, y) for p, x, y in parts]
    for p, x, y in sorted(parts, key=lambda q: -q[2]):
        ph, pw = p.shape[:2]; x0, y0 = int(round(w / 2 + x - pw / 2)), int(round(h - y - ph))
        a, b, c, d = max(0, x0), max(0, y0), min(w, x0 + pw), min(h, y0 + ph); q = p[b - y0:d - y0, a - x0:c - x0]; m = q[..., 3] > 127; q = q.copy(); q[..., 4] += y; out[b:d, a:c][m] = q[m]
    return out

LEAST_DEEP = 7  # Shallower than this and a picture may as well be flat.
class Set:
    """Gathers a set's pictures, brings them to one palette of at most 126 colours, and writes them."""
    def __init__(s, out, keep=()): s.back = {}; s.heavy = {}; s.out, s.pics, s.keep = out, {}, [tuple(int(v) for v in hx(k)) for k in keep]
    def weigh(s, name, by): s.heavy[name] = by   # small pictures would lose their colours to large ones
    def add(s, name, a):
        if a.shape[-1] == 3: a = np.dstack([a, np.full(a.shape[:2], 255.)])
        if a.shape[-1] == 5: d = np.where(a[..., 3] >= 128, np.clip(np.round(a[..., 4]), 0, 255), 0).astype(np.uint8); s.back[name] = d; a = a[..., :4]
        a = np.clip(np.round(a), 0, 255).astype(np.uint8); a[a[..., 3] < 128] = 0; a[a[..., 3] >= 128, 3] = 255; s.pics[name] = a
    def write(s, most=120):
        os.makedirs(s.out, exist_ok=True)
        for f in os.listdir(s.out):
            if f.endswith('-depth.png'): os.remove(f'{s.out}/{f}')  # one from an earlier drawing would no longer fit its picture
        for name, d in s.back.items():
            if d.max() >= LEAST_DEEP: Image.fromarray(d, 'L').save(f'{s.out}/{name}-depth.png')
        al = [(p[p[..., 3] > 0][:, :3], s.heavy.get(name, 1)) for name, p in s.pics.items()]; c, at_ = np.unique(np.concatenate([p for p, _ in al]), axis=0, return_inverse=True); n = np.bincount(at_.ravel(), np.concatenate([np.full(len(p), float(w_)) for p, w_ in al])); c = c.astype(float); n = n.astype(float); keep = np.array([tuple(int(v) for v in q) in s.keep for q in c]); to = np.arange(len(c)); w = np.array([.8, 1.15, .7]); live = np.ones(len(c), bool); first = len(c)
        cur = c.copy(); D = (((cur[:, None] - cur[None]) * w) ** 2).sum(-1) if len(c) < 3000 else None; cost = D * (np.minimum(n[:, None], n[None]) ** .35); cost[np.arange(len(c)), np.arange(len(c))] = 1e18; cost[keep[:, None] & keep[None]] = 1e18
        while live.sum() > most:
            i, j = np.unravel_index(np.argmin(cost), cost.shape)
            if keep[j] or n[j] > n[i] and not keep[i]: i, j = j, i
            if not keep[i]: cur[i] = (cur[i] * n[i] + cur[j] * n[j]) / (n[i] + n[j])
            n[i] += n[j]; live[j] = False; to[to == j] = i; cost[j] = cost[:, j] = 1e18
            d = (((cur - cur[i]) * w) ** 2).sum(-1) * np.minimum(n, n[i]) ** .35; d[~live] = 1e18; d[i] = 1e18
            if keep[i]: d[keep] = 1e18
            cost[i] = cost[:, i] = d
        look = {tuple(int(v) for v in q): np.clip(np.round(cur[to[k]]), 0, 255).astype(np.uint8) for k, q in enumerate(c)}; os.makedirs(s.out, exist_ok=True); size = 0
        for name, p in s.pics.items():
            q = p.reshape(-1, 4).copy(); u, back = np.unique(q[:, :3], axis=0, return_inverse=True); m = np.array([look.get(tuple(int(v) for v in e), e) for e in u]); q[:, :3] = np.where(q[:, 3:] > 0, m[back.ravel()], 0)
            for c in getattr(s, "lit", []):   # only what was drawn as a window lights up, not another shade that ended on its colour
                far = (np.abs(p.reshape(-1, 4)[:, :3].astype(int) - c).sum(1) > 24) | (name.split('-')[0] in UNLIT); q[(q[:, 3] > 0) & (q[:, :3] == c).all(1) & far, 2] ^= 1
            im = Image.fromarray(q.reshape(p.shape), 'RGBA'); f = f'{s.out}/{name}.png'; im.save(f); size += os.path.getsize(f)
        print(s.out, first, 'colours to', int(live.sum()), len(s.pics), 'pictures', size // 1024, 'KB')
    def night(s, name, lit):
        """The picture that says which colours light up: pairs of (day, night)."""
        a = np.zeros((2, len(lit), 4)); s.lit = [hx(d) for d, _ in lit]
        for i, (d, n) in enumerate(lit): a[0, i] = (*hx(d), 255); a[1, i] = (*hx(n), 255)
        os.makedirs(s.out, exist_ok=True); Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{s.out}/{name}.png')

GLASS = ('4a6478', '5d7c92', 'a8c8d8')   # panes that stay dark, panes that light up, and a glint
def glass(): return tuple(ONE(g) for g in GLASS)
LIT = [(GLASS[1], 'ffd27a'), (GLASS[2], 'fff0c0')]
def oval(a, cx, cy, rx, ry, colour, seed=0, rough=.12):
    """A flat round patch on a picture; colour is a material's shade or a hex."""
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w] + .5; t = np.arctan2(y - cy, x - cx); r = 1 + rough * (np.sin(t * 3 + seed) * .6 + np.sin(t * 5 + seed * 2.1) * .4); m = np.hypot((x - cx) / rx, (y - cy) / ry) < r
    a[m, :4] = (*(hx(colour) if isinstance(colour, str) else colour), 255); return a
