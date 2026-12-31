"""Finer brushes for the ages: ground drawn as marks in drifts rather than as noise, and textures made of leaves, chips and facets."""
from kit import *
import kit

def cells(w, h, n, seed, squash=1., wrap=True):
    """For each pixel the nearest of n points, how far that and the next are, and where the pixel lies from its own; it repeats."""
    r = np.random.default_rng(seed); px, py = r.random(n) * w, r.random(n) * h; y, x = np.mgrid[0:h, 0:w] + .5
    best, two, who, lx, ly = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int), np.zeros((h, w)), np.zeros((h, w))
    for q in range(n):
        dx, dy = (x - px[q] + w / 2) % w - w / 2, (y - py[q] + h / 2) % h - h / 2
        if not wrap: dx, dy = x - px[q], y - py[q]
        d = np.hypot(dx, dy * squash); m = d < best; two = np.where(m, best, np.minimum(two, d)); best = np.where(m, d, best); who = np.where(m, q, who); lx = np.where(m, dx, lx); ly = np.where(m, dy, ly)
    return who, best, two, lx, ly
def put(a, m, x, y, R):
    h, w = a.shape[:2]
    for j, row in enumerate(m):
        for i, c in enumerate(row):
            if c != '.': a[(y + j) % h, (x + i) % w] = R[int(c)]
def drifts(a, marks, seed, groups, each, R, spread=9, where=None):
    """Marks in loose groups, with bare ground between."""
    r = np.random.default_rng(seed); h, w = a.shape[:2]
    for _ in range(groups):
        cx, cy = r.integers(w), r.integers(h)
        for _ in range(r.integers(max(1, each // 2), each + 1)):
            x, y = int(cx + r.normal() * spread) % w, int(cy + r.normal() * spread * .6) % h
            if where is None or where[y, x]: put(a, marks[r.integers(len(marks))], x, y, R)
    return a
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.   # one shade gives way to the next through a pattern of dots, as sixteen-bit consoles did it
def patches(n, seed, cuts, steps=(32, 16)):
    """Calm broad shades: 0 where the smooth noise is lowest, one more past each cut."""
    c = cloud(n, n, seed, steps, .4); b = (np.tile(BAYER4, (n // 4, n // 4)) - .5) * .085; return sum((c + b > q).astype(int) for q in cuts), c
BLADES = [['5..', '45.', '.4.'], ['..5', '.54', '.4.'], ['5.5', '454', '.4.'], ['.5..', '.45.', '..4.'], ['5...5', '.4.4.', '..4..'], ['5', '4']]
SEDGE = [['1.1', '.1.'], ['11', '.1'], ['1..1', '.11.']]
DAISY = [['.5.', '565', '.5.'], ['5.', '.5'], ['55', '55'], ['.5.', '5.5', '.5.']]
def grass(base, seed, n=128, tufts=150, low=2.3, wide=1.7, flowers=None):
    """Turf: three close greens, blades where one meets the next, tufts in drifts, flowers in clumps."""
    R = ramp(base, 7, .5, 1.24); k = low + wide * .5; R = np.array([R[0], R[1], *(shade_at(ramp(base, 40, .5, 1.24), k + d) for d in (-.42, 0, .40, 1.15, 1.9))]); p, c = patches(n, seed, (.30, .74)); a = R[p + 2].copy(); p = sum((c > q).astype(int) for q in (.30, .74))
    r = np.random.default_rng(seed + 3); edge_ = np.roll(p, -1, 0) != p   # the lower side of a patch is fringed with blades
    for y, x in np.argwhere(edge_):
        if r.random() < .55:
            up = r.integers(1, 4); q = max(p[y, x], p[(y + 1) % n, x])
            for i in range(up): a[(y + (1 if p[y, x] > p[(y + 1) % n, x] else 0) + (i if p[y, x] > p[(y + 1) % n, x] else -i)) % n, x] = R[q + 2]
    drifts(a, BLADES, seed + 1, tufts // 8, 9, R, 8); drifts(a, SEDGE, seed + 2, tufts // 12, 6, [None, R[2] * .5 + R[1] * .5], 7)
    if flowers:
        for i, f in enumerate(flowers):
            F = ramp(f, 7); F[6] = hx('f8d860') if i % 2 == 0 else F[6]; drifts(a, DAISY, seed + 5 + i, 7, 6, F, 5)
    return a
def shade_at(R, level): return R[int(np.clip(level / 7 * len(R), 0, len(R) - 1))]
STONES = [['.55.', '4553', '3432', '.11.'], ['55.', '432', '11.'], ['.5', '43', '11'], ['.555.', '45543', '34432', '.111.']]
GRIT = [['5'], ['4', '1'], ['54', '11'], ['3'], ['1']]
def dirt(base, seed, n=128, stones=60, low=2.2, wide=1.9, contrast=(.55, 1.2)):
    """Bare earth; with many stones, bed rock: plates that lie one over another."""
    if stones >= 100: return bedrock(base, seed, n, contrast)
    F = ramp(base, 40, *contrast); k = low + wide * .5; R = np.array([shade_at(F, k - 1.9), shade_at(F, k - 1.0), shade_at(F, k - .38), shade_at(F, k), shade_at(F, k + .45), shade_at(F, k + 1.5)]); p, _ = patches(n, seed, (.34, .72), (32, 16) if n >= 64 else (16, 8)); a = R[p + 2].copy()
    big = n * n / 128 ** 2; m = p == 0; a[m & ~np.roll(m, 1, 0)] = R[1]   # a worn hollow is darkest under its upper edge
    drifts(a, GRIT, seed + 1, max(3, int(stones * .28 * big)), 6, R, 7); drifts(a, STONES[1:3], seed + 2, max(2, int(stones * .2 * big)), 3, R, 6); return a
def bedrock(base, seed, n=128, contrast=(.55, 1.2)):
    F = ramp(base, 40, *contrast); who, d, two, lx, ly = cells(n, n, 62, seed, 1.5); r = np.random.default_rng(seed); k = r.random(62)[who]; v = 2.7 + k * .9; gap = two - d
    lit = (gap < 3.0) & (lx + ly * 1.4 < 0); dim = (gap < 3.0) & (lx + ly * 1.4 > 0); v = np.where(lit, v + .75, np.where(dim, v - .45, v)); v = np.where(gap < 1.1, 1.0, v)
    a = F[np.clip((np.round(v * 2) / 2 / 7 * 40).astype(int), 0, 39)]; R = np.array([shade_at(F, q) for q in (.8, 1.4, 2.2, 3.0, 4.0, 5.2)]); drifts(a, GRIT, seed + 1, 14, 5, R, 6); return drifts(a, STONES[:3], seed + 2, 9, 2, R, 5)
def dunes(base, seed, n=128, waves=8, lean=2, size=.55):
    """Sand combed by the wind: thin crests with a shade under each, that begin and end."""
    F = ramp(base, 40, .62, 1.16); k = 3.55; y, x = np.mgrid[0:n, 0:n]; bend = noise(n, n, 32, seed) * 14 + noise(n, n, 16, seed + 1) * 4; w = round(n / 128 * max(5, waves) * 2); f = ((y + bend) * w / n + x * lean / n) % 1; there = noise(n, n, 32, seed + 5) + .5 * noise(n, n, 16, seed + 6)
    p, _ = patches(n, seed + 3, (.36, .78)); v = k + (p - 1) * .32; m = there > .98 - size * .5; pix = w / n
    v = np.where(m & (f < pix * 1.05), v + .95, v); v = np.where(m & (f >= pix * 1.05) & (f < pix * 2.6), v - .55, v); a = F[np.clip((v / 7 * 40).astype(int), 0, 39)]; R = np.array([shade_at(F, k + d) for d in (-1.8, -1.2, -.6, 0, .5, 1.3)]); return drifts(a, GRIT, seed + 7, 9, 5, R, 6)
WAVE = [['.555.', '5...5'], ['..5555..', '.5....5.', '5......4'], ['.55.', '5..4'], ['...55555...', '.55.....55.', '4.........4']]
def water(base, seed, n=128, frames=4, glint=None, deep=0, count=70, still=False):
    """Water in frames that lead back to the first: broad calm shades that drift, and small crests in flocks that rise and sink."""
    F = ramp(base, 40, .62, 1.3); k = 3.0 - deep; r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] * 2 * np.pi / n; c = cloud(n, n, seed, (32, 16), .4); ks = [(r.integers(-2, 3), r.integers(1, 4), r.uniform(0, 7), r.choice([-1, 1])) for _ in range(5)]; out = []; R = [None, shade_at(F, k - 1.0), None, None, shade_at(F, k + 1.0), shade_at(F, k + 1.7)]; bright = hx(glint) if glint else shade_at(F, k + 2.4); at = []
    for _ in range(max(6, count // 3)):
        cx, cy, ph = r.integers(n), r.integers(n), r.integers(4)
        for _ in range(r.integers(2, 6)): at.append((int(cx + r.normal() * 11), int(cy + r.normal() * 8), r.integers(len(WAVE)), (ph + r.integers(2)) % 4))
    for f in range(frames):
        t = 2 * np.pi * f / frames; v = c + sum(np.sin(a * x + b * y + p + s * t) for a, b, p, s in ks) * .035; g = np.stack([shade_at(F, k - .5), shade_at(F, k), shade_at(F, k + .45)])[(v > .27).astype(int) + (v > .76)].copy()
        for px, py, i, ph in at:
            q = (f + ph) % 4
            if q == 3: continue
            m = WAVE[i if q == 1 else (0 if i in (1, 3) else 2)]; up = {5: R[5], 4: R[4]} if q != 1 else {5: R[5], 4: R[4]}
            put(g, m, px + (0 if q == 1 else 2), py + (q == 2), up)
            for u, ch in enumerate(m[0]):
                if ch != '.' and q == 1 and i in (1, 3): g[py % n, (px + u) % n] = bright
                if ch != '.': g[(py + len(m)) % n, (px + u) % n] = R[1]
        out.append(g)
    return np.concatenate(out)
def flags(base, seed, n=128, cell=16, gap=1, bevel=True, grime=.8, dark=0, offset=True, contrast=(.5, 1.2), low=2.6, wide=1.3):
    """Square stones in rows: each its own shade, lit along two sides, with here and there a crack, a chip or moss in the joint."""
    F = ramp(base, 40, *contrast); r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n]; j = y // cell; g = n // cell; u = (x + (j % 2) * (cell // 2 if offset else 0)) % n; i = u // cell; a, b = u % cell, y % cell; k = r.random((g, g))[j, i]; split = (r.random((g, g)) < .3)[j, i]   # some are laid as two
    v = low + .25 + np.round(k * 3) / 3 * wide * .75; joint = (a >= cell - gap) | (b >= cell - gap) | (split & (a == cell // 2 - 1) & (cell >= 12))
    if bevel: e = (a == 0) | (b == 0) | (split & (a == cell // 2)); s = (a == cell - 1 - gap) | (b == cell - 1 - gap) | (split & (a == cell // 2 - 2)); v = v + e * .8 - (s & ~e) * .55
    corner = ((a == 0) | (a == cell - 1 - gap)) & ((b == 0) | (b == cell - 1 - gap)); v = np.where(corner, v - .7, v); v = np.where(joint, max(dark, .9), v); out = F[np.clip((v / 7 * 40).astype(int), 0, 39)]
    R = np.array([shade_at(F, low + d) for d in (-1.6, -.9, -.2, .5, 1.3, 2.2)])
    for _ in range(int(g * g * .22)):   # cracks, from a corner in
        px, py = r.integers(n), r.integers(n)
        for q in range(r.integers(3, 7)): out[py % n, px % n] = R[1]; out[(py + 1) % n, px % n] = R[4]; px += r.integers(0, 2); py += 1 - r.integers(0, 2) * (q % 2)
    return drifts(out, [['4'], ['1'], ['4', '1']], seed + 3, 8, 4, R, 6)
def cobbles(base, seed, n=128, cell=8):
    """Round stones: each with a lit cap and a dim foot."""
    F = ramp(base, 40, .42, 1.2); r = np.random.default_rng(seed); g = n // cell; q = g * g; px, py = ((np.arange(g)[None] + (np.arange(g)[:, None] % 2) * .5 + r.uniform(.3, .7, (g, g))) * cell).ravel(), ((np.arange(g)[:, None] + r.uniform(.3, .7, (g, g))) * cell).ravel(); y, x = np.mgrid[0:n, 0:n] + .5; best, two, who, lx, ly = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int), np.zeros((n, n)), np.zeros((n, n))
    for i in range(q):
        dx, dy = (x - px[i] + n / 2) % n - n / 2, (y - py[i] + n / 2) % n - n / 2; d = np.hypot(dx, dy * 1.2); m = d < best; two = np.where(m, best, np.minimum(two, d)); lx = np.where(m, dx, lx); ly = np.where(m, dy, ly); who = np.where(m, i, who); best = np.minimum(best, d)
    v = 3.3 + np.round(r.random(q) * 2)[who] * .42; up = (lx * .6 + ly) / cell; v = np.where(up < -.20, v + .8, np.where(up > .24, v - .7, v)); v = np.where(two - best < 1.35, 1.35, v); return F[np.clip((v / 7 * 40).astype(int), 0, 39)]

# ---- textures on solids; each is drawn on the screen's own pixels, so its marks stay whole
def grid(u): return np.indices(u.shape)
def speck(amount=.12, one=1, runs=1):
    """A few chips: a short dim stroke with a light one under it."""
    def t(u, v, r, wall):
        h, w = u.shape; st = np.zeros((h + 6, w + 6))
        for _ in range(int(h * w * min(amount, .2) * .13) + 1): y, x, l = r.integers(h), r.integers(w), r.integers(1, 4); st[y, x:x + l] = -one * .9; st[y + 1, x + 1:x + 1 + l] = one * .7
        return st[:h, :w], []
    return t
def scales(size, tall=.8, deep=1.):
    """Scallops that overlap downwards: light on the upper left of each, dim where it tucks under the next."""
    def t(u, v, r, wall):
        h, w = u.shape; n = max(6, int(h * w / size ** 2 * 1.5)); px, py = r.random(n) * (w + size) - size / 2, r.random(n) * (h + size) - size / 2; o = np.argsort(py); y, x = grid(u) + .5; st = np.zeros((h, w))
        for i in o:
            q = size * r.uniform(.6, .95); dx, dy = (x - px[i]) / q, (y - py[i]) / (q * tall); d = dx * dx + dy * dy; m = d < 1; l = -(dx * .6 + dy * .8); st = np.where(m, np.where(l > .42, .85, np.where(l < -.38, -.8, 0)) * deep, st)
        return st, []
    return t
def leaves(base, dots=.07, clump=3, **k):
    size = {2: 4.2, 3: 5.4}.get(clump, clump * 1.8); return Mat(base, scales(size), **k)
def turf(base, dots=0, clump=2, **k):
    """Grass on a slope: blades in drifts, a mown band or two, and a few pale tips."""
    def t(u, v, r, wall):
        h, w = u.shape; st = np.zeros((h + 6, w + 6)); st[:h, :w] += np.where(np.sin(v * .85 + np.sin(u * .22) * 1.6) > .55, .45, 0) - np.where(np.sin(v * .85 + 2.4 + np.sin(u * .22) * 1.6) > .8, .4, 0)
        for _ in range(int(h * w * .011) + 1):
            cy, cx = r.integers(h), r.integers(w)
            for _ in range(3): y, x = min(h, max(1, cy + r.integers(-2, 3))), min(w, max(0, cx + r.integers(-4, 5))); st[y, x] = 1.2; st[y - 1, x + r.integers(0, 2)] = 1.2; st[y + 1, x] = -.9; st[y + 1, x + 1] = -.9
        return st[:h, :w], []
    return Mat(base, t, **k)
def facets(size=7, tall=2.1, line=None, white=None, depth=.75):
    """Rock broken along its slope: long plates, each a shade of its own with one bright edge; snow above a line lies on some and slides off others."""
    def t(u, v, r, wall):
        h, w = u.shape; n = max(5, int(h * w / (size * size * tall))); px, py = r.random(n) * w, r.random(n) * h; y, x = grid(u) + .5; best, two, who, lx = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int), np.zeros((h, w))
        for i in range(n): dx, dy = x - px[i] + (y - py[i]) * .28 * np.sign(px[i] - w / 2) * -1, y - py[i]; d = np.hypot(dx, dy / tall); m = d < best; two = np.where(m, best, np.minimum(two, d)); lx = np.where(m, dx, lx); who = np.where(m, i, who); best = np.minimum(best, d)
        k = np.round(r.random(n) * 2 - 1)[who] * depth * .62; e = two - best < 1.; st = np.where(e & (lx < 0), k + depth * .95, np.where(e, k - depth * .95, k))
        if line is None: return st, []
        edge_ = line + 5 * np.sin(who * 2.4) + 2 * np.sin(u * .9); return st, [(v > edge_, white), ((v > edge_) & e & (lx > 0), Mat('b8c8dc'))]
    return t
def rows(h=3, line=1., w=0):
    """Courses of tiles down a roof: each tile a shade of its own, every course dim along its foot and light at its head."""
    w = w or 5
    def t(u, v, r, wall):
        j = np.floor(v / h); i = np.floor((u + (j % 2) * w / 2) / w); k = np.sin(i * 91.7 + j * 37.3 + i * j * 5.1); return ((v % h) < 1) * -line + (((v % h) >= h - 1) & (h > 2)) * .35 * line - ((((u + (j % 2) * w / 2) % w) < 1) & ((v % h) >= 1)) * line * .55 + (k > .72) * .65 - (k < -.80) * .6, []
    return t
def dialface(cx, cy, r, gold, marks=12):
    """The top of a sundial: rings cut in it, a line for every hour, and a lighter field between."""
    def t(u, v, q, wall):
        dx, dy = u - cx, v - cy; d = np.hypot(dx, dy) / r; a = (np.degrees(np.arctan2(dy, dx)) + 360) % 360; step = 360 / marks; off = np.abs((a + step / 2) % step - step / 2) * np.pi / 180 * d * r; top = ~wall
        ring = (np.abs(d - .93) * r < .6) | (np.abs(d - .50) * r < .6); hour = (off < .6) & (d > .55) & (d < .90); half = (np.abs((a + step) % step - step / 2) * np.pi / 180 * d * r < .55) & (d > .78) & (d < .90)
        return np.where(top & (half | ring), -1.3, np.where(top & (np.roll(ring, 1, 0)), .5, 0)), [(top & hour, gold)]
    return t
def cobbled(size=4.6, gold=None):
    """Set stones on a flat top, each with its own shade."""
    def t(u, v, r, wall):
        j = np.floor(v / size); i = np.floor((u + (j % 2) * size * .6) / (size * 1.2)); k = np.sin(i * 12.9 + j * 78.2 + i * j * 3.7); a, b = (u + (j % 2) * size * .6) % (size * 1.2), v % size; return np.where((a < 1) | (b < 1), -1.1, np.where(b < 2, .4, 0) + (k > .5) * .5 - (k < -.6) * .5), []
    return t
def cropbed(kind, w=30, h=26, colours=('f0cc58', '78b84c', 'b080d8', '88bc48'), earth='a87848', stem='5c9c48'):
    """A bed of one plant in rows: wheat, cabbages, lavender or maize."""
    a = np.zeros((h, w, 5)); r = np.random.default_rng(kind); soil_ = ramp(earth, 7, .55, 1.15); C = [ramp(c, 7) for c in colours][kind]; G = ramp(stem, 7)
    PL = [[['.6.', '.56', '65.', '.4.', '.3.', '.3.'], ['6..', '56.', '.56', '.4.', '.3.', '.3.']], [['..66..', '.5655.', '556545', '454434', '.3333.']], [['.6.', '6.5', '.5.', '4.4', '.3.'], ['6..', '.56', '5.4', '.4.', '.3.']], [['..6..', '6.5.6', '.555.', '5.4.5', '.444.', '..3..', '..2..']]][kind]; gapx, gapy = [(3, 6), (7, 6), (3, 6), (5, 7)][kind]
    for y0 in range(gapy, h + 1, gapy):
        for x in range(1, w - 1): a[min(h - 1, y0 - 1), x] = (*soil_[1], 255, 25 - y0); a[max(0, y0 - 2), x] = (*soil_[3], 255, 25 - y0 + 1); a[max(0, y0 - 3), x] = (*soil_[4], 255, 25 - y0 + 2)
        for x0 in range(1, w - len(PL[0][0]), gapx):
            m = PL[r.integers(len(PL))]; dy = int(r.integers(0, 2))
            for j, row in enumerate(m):
                for i, c in enumerate(row):
                    y = y0 - 1 - len(m) + j - dy + 1
                    if c != '.' and 0 <= y < h: a[y, x0 + i] = (*(G if kind == 2 and c in '34' else C)[int(c)], 255, 25 - y0 + 2)
    return a

def toned(m, k):
    """The same material in more or less light: its shades moved along their own ramp, so shadows keep their hue."""
    n = len(m.ramp); at = np.clip(np.arange(n) + k, 0, n - 1); lo = np.floor(at).astype(int); hi = np.minimum(lo + 1, n - 1); f = (at - lo)[:, None]; q = m.with_(m.tex); q.ramp = m.ramp[lo] * (1 - f) + m.ramp[hi] * f; return q
def bluff(rock, lawn, h, seed, n=128, lip=4):
    """The face of high ground: grass hanging over the edge, then columns of rock with a lit side and a dark side, broken by ledges, darker towards the foot."""
    r = np.random.default_rng(seed); R = ramp(rock, 8, .30, 1.2); L = ramp(lawn, 7, .5, 1.2); v = np.zeros((h, n)); x = 0; edges = []
    while x < n: edges.append(x); x += int(r.integers(6, 12))
    if n - edges[-1] < 5: edges.pop()
    for i, x0 in enumerate(edges):
        x1 = edges[i + 1] if i + 1 < len(edges) else n; w = x1 - x0; tone = r.uniform(-.5, .5); step = int(r.integers(h // 3, h * 3 // 4))
        for j in range(w): v[:, x0 + j] = 5.6 + tone - 2.0 * (j / (w - 1)) - (j == w - 1) * 1.1 + (j == 0) * .5
        v[step, x0:x1] += 1.6; v[step + 1:min(h, step + 3), x0:x1] -= 1.1
    y = np.arange(h)[:, None] / h; b = np.tile(BAYER4, (h // 4 + 1, n // 4 + 1))[:h, :n]; v = v - y * 1.4 + (b - .5) * .8; v[lip:lip + 3] -= 1.3; a = R[np.clip(np.round(v), 0, 7).astype(int)]
    hang = lip + np.array([r.integers(-1, 4) if (q // 2) % 2 else 0 for q in range(n)])
    for q in range(n):
        for j in range(int(hang[q])): a[j, q] = L[5 if j < 2 else 4 if j < hang[q] - 1 else 2]
    return np.dstack([a, np.full((h, n), 255.)])
def tree(w, h, leaf, trunk, seed, crown=(.44, .30, .50), count=16, tw=2.6, sway=0, dots=.16, extra=()):
    """A broad tree: a trunk that spreads at the root and forks, under boughs that stand one before another."""
    r = np.random.default_rng(seed); rx, rz, cz = w * crown[0], h * crown[1] * .84, h * (crown[2] + .10); bark = trunk if trunk.tex else trunk.with_(lambda u, v, q, wall: (((np.floor(u) % 3) == 0) * -.8, []))
    s = [prism(0, 0, tw * 1.7, 0, 3, bark, 8, r1=tw * 1.05), prism(0, 0, tw * 1.1, 2, h * .5, bark, 8, r1=tw * .75)] + [beam((0, 1, h * .24), (d * rx * .55, 2, cz - rz * .55), tw * .75, bark) for d in (-1, 1)]
    s.append(Ball((0, -1, cz), (rx * .74, rx * .5, rz * .74), toned(leaf, -.9))); n = max(6, round(count * .55))
    for i in range(n):   # a ring of boughs, the lower ones further forward
        t = 2 * np.pi * (i + r.uniform(-.25, .25)) / n + .4; rr = r.uniform(.36, .50) * rx; x, z = math.cos(t) * (rx - rr * .92), math.sin(t) * (rz - rr * .62); s.append(Ball((x, 1.5 - math.sin(t) * 2, cz + z), (rr, rr * .7, rr * .72), toned(leaf, -1.25 * math.sin(t) ** 2 if math.sin(t) < 0 else .35 * math.sin(t))))
    for i in range(3): rr = r.uniform(.30, .40) * rx; s.append(Ball((r.uniform(-.42, .30) * rx, 3 + i, cz + rz * (.34 - .30 * i)), (rr, rr * .7, rr * .7), toned(leaf, .55 - .35 * i)))
    return draw(w, h, s + list(extra), seed)
kit.tree = tree

for f in (bluff, toned, rows, grass, dirt, dunes, water, flags, cobbles, speck, leaves): setattr(kit, f.__name__, f)
