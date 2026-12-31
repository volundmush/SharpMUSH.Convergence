"""Grand Convergence: five levels of Plates on one hex map. Columns are x; r is the drawn row from the south, y = r - x // 2.
Writes land.json: each level's terrain, the regions, the named places and where one plate lies right over another."""
import numpy as np, json, heapq, math
def canvas(w, h):
    global W, H, R_, X, PX, PY
    W, H = w, h; R_, X = np.mgrid[0:H, 0:W]; PX, PY = X * .875, R_ + (X % 2) * .5      # where a place's middle is, in heights of a place
WIDE = 150, 114      # each borough is drawn on this
canvas(*WIDE)
def noise(step, seed):
    r = np.random.default_rng(seed); n = r.random((H // step + 3, W // step + 3)); y, x = R_ / step, X / step; j, i = y.astype(int), x.astype(int); fy, fx = y - j, x - i; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (n[j, i] * (1 - fx) + n[j, i + 1] * fx) * (1 - fy) + (n[j + 1, i] * (1 - fx) + n[j + 1, i + 1] * fx) * fy
dist = lambda x, r: np.hypot(PX - x * .875, PY - r - (.5 if x % 2 == 1 else 0))
ell = lambda x, r, rx, ry: np.hypot((X - x) / rx, (PY - r) / ry)
def around(x, r):
    y = r - x // 2
    for a, b in ((0, 1), (1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1)):
        n = x + a, y + b + (x + a) // 2
        if 0 <= n[0] < W and 0 <= n[1] < H: yield n
trio = lambda x, r: [(x, r), (x, r + 1), (x + 1, r + (x % 2))]
class Level:
    def __init__(self, z): canvas(*WIDE); self.z = z; self.g = np.full((H, W), '', object); self.names = {}; self.sites = {}; self.region = np.full((H, W), '', object); self.kept = np.zeros((H, W), bool); self.rng = np.random.default_rng(z + 70); self.plates = []; self.open = set()
    def plate(self, x, r, rx, ry, t, seed, wild=.30):
        """A plate made of hexagon sections about five places wide: a section is there or broken off."""
        out = np.zeros((H, W), bool); S = 2.6; rng = np.random.default_rng(seed); ph = rng.random(2) * S; lobe = rng.random(6) * 6.3
        q = np.stack([PX + ph[0], PY + ph[1]]); best = np.full((H, W), 1e9); near = np.zeros((H, W, 2))
        for i in range(int(W * .875 / (S * 1.5)) + 3):
            for j in range(int(H / (S * 1.732)) + 3):
                cx, cy = i * S * 1.5, (j + .5 * (i % 2)) * S * 1.732; d = (q[0] - cx) ** 2 + (q[1] - cy) ** 2; m = d < best; best[m] = d[m]; near[m] = (cx - ph[0], cy - ph[1])
        a = np.arctan2((near[..., 1] - r) / ry, (near[..., 0] / .875 - x) / rx); d = np.hypot((near[..., 0] / .875 - x) / rx, (near[..., 1] - r) / ry)
        edge = 1 + wild * (np.sin(2 * a + lobe[0]) * .35 + np.sin(3 * a + lobe[1]) * .4 + np.sin(5 * a + lobe[2]) * .3); out = d < edge
        for _ in range(2):          # wear at the rim
            rim = [(px, pr) for pr, px in zip(*np.nonzero(out)) if sum(out[n[1], n[0]] for n in around(px, pr)) <= 4]
            for px, pr in rim:
                if rng.random() < .3: out[pr, px] = False
        for pr, px in zip(*np.nonzero(out)):
            if sum(out[n[1], n[0]] for n in around(px, pr)) <= 1: out[pr, px] = False
        self.g[out] = t; self.plates.append(out); return out
    def shove(self, *seeds):
        """Moves each borough to its place on the finished map, which the portal can show whole: 128 by 128 places at the most."""
        old = [(int(x), int(r), self.g[r, x], self.region[r, x], self.kept[r, x], [bool(p[r, x]) for p in self.plates]) for r, x in np.argwhere(self.g != '').tolist()]; at = lambda x, r: place(self.z, x, r)
        canvas(*DONE); self.g = np.full((H, W), '', object); self.region = np.full((H, W), '', object); self.kept = np.zeros((H, W), bool); self.plates = [np.zeros((H, W), bool) for _ in self.plates]
        for x, r, t, k, kept, ps in old:
            a, b = at(x, r); assert self.g[b, a] == '', ('two plates meet', self.z, a, b); self.g[b, a] = t; self.region[b, a] = k; self.kept[b, a] = kept
            for p, on in zip(self.plates, ps): p[b, a] = on
        for b, a in np.argwhere(self.g != '').tolist():         # a single place that hangs on nothing is a crumb
            if all(self.g[n[1], n[0]] == '' for n in around(a, b)): self.g[b, a] = ''
        self.sites = {k: at(*c) for k, c in self.sites.items()}; self.names = {at(*c): n for c, n in self.names.items()}; return [(k, *at(x, r)) for k, x, r in seeds]
    def islets(self, n, types, seed, gap=4.5, size=(.8, 2.6)):
        rng = np.random.default_rng(seed); done = 0
        for _ in range(6000):
            if done == n: break
            x, r, s = rng.integers(4, W - 4), rng.integers(4, H - 4), rng.uniform(*size); d = dist(x, r); full = self.g != ''
            if not (LOW + 5 < r - x // 2 < LOW + 123) or (full & (d < s + gap)).any() or not (full & (d < s + gap + 13)).any(): continue
            m = (d + noise(2, seed + done) * 1.4 - .5) < s
            if m.any(): self.g[m] = types[rng.integers(len(types))]; done += 1
    def fill(self, mask, t, only=None):
        m = mask & (self.g != '') & ~self.kept
        if only: m &= np.isin(self.g, only.split())
        self.g[m] = t
    def some(self, mask, t, chance, only=None, apart=0):
        """A type on some of the places of a mask."""
        m = mask & (self.g != '') & ~self.kept
        if only: m &= np.isin(self.g, only.split())
        c = [(x, r) for r, x in zip(*np.nonzero(m))]; self.rng.shuffle(c); took = []
        for x, r in c:
            if (x, r) in self.open or self.rng.random() >= chance or (apart and any(np.hypot((x - a) * .875, r - b) < apart for a, b in took)): continue
            self.g[r, x] = t; took.append((x, r))
        return took
    def big(self, x, r, t, ground, key=None, ring=1.9):
        x, r = self.near(x, r, trio); cells = trio(x, r); mx, my = np.mean([(PX[b, a], PY[b, a]) for a, b in cells], axis=0); d = np.hypot(PX - mx, PY - my)
        self.reach(d < max(ring, 1.7), ground); self.fill(d < ring, ground)
        for a, b in cells: assert not self.kept[b, a], (t, x, r, 'is taken'); self.g[b, a] = t; self.kept[b, a] = True
        self.site(cells, key)
    def near(self, x, r, cells):
        """The nearest spot where all of a building stands on the plate."""
        ok = lambda a, b: 0 <= a < W and 0 <= b < H and self.g[b, a] != '' and not self.kept[b, a]
        c = sorted((dist(x, r)[b, a], a, b) for b, a in np.argwhere(dist(x, r) < 9).tolist() if all(ok(*n) for n in cells(a, b)))
        if c[0][0] > .1: print('moved', self.z, (x, r), 'to', c[0][1:])
        return c[0][1:]
    def reach(self, m, ground):
        """The plate goes on under what stands at its rim."""
        gone = m & (self.g == '')
        if gone.any():
            self.g[gone] = ground
    def one(self, x, r, t, key=None, ground=None):
        x, r = self.near(x, r, lambda a, b: [(a, b)]); self.reach(dist(x, r) < 1.4, ground or t)
        if ground: self.fill(dist(x, r) < 1.4, ground)
        self.g[r, x] = t; self.kept[r, x] = True; self.site([(x, r)], key)
    def site(self, cells, key):
        if key: assert key not in self.sites, key; self.sites[key] = cells[0]
    def at_home(self, x, r, t, key):
        """A room of the game in a building that stands there already."""
        assert self.g[r, x] == t, (key, x, r, self.g[r, x]); self.site([(x, r)], key)
    def room(self, x, r, key, ground=None):
        """A room of the game on open ground: nothing is built on it."""
        x, r = self.near(x, r, lambda a, b: [(a, b)])
        if ground: self.g[r, x] = ground
        self.open.add((x, r)); self.site([(x, r)], key)
    def way(self, pts, t, over=None, dear='', wind=2.5, seed=0):
        """The cheapest way through some points, over the plate only. Where it crosses a type in `over`, it is that type's own way."""
        nz = noise(4, 400 + seed) * wind; over = over or {}; dear = dear.split()
        for a, b in zip(pts, pts[1:]):
            D = {a: 0}; P = {}; q = [(0, a)]
            while q:
                d, p = heapq.heappop(q)
                if p == b: break
                if d > D[p]: continue
                for n in around(*p):
                    t0 = self.g[n[1], n[0]]
                    if t0 == '' or (self.kept[n[1], n[0]] and n != b): continue
                    e = d + (.35 if t0 in (t, *over.values()) else 1 + (4 if t0 in dear else 0)) + nz[n[1], n[0]]
                    if e < D.get(n, 1e9): D[n] = e; P[n] = p; heapq.heappush(q, (e, n))
            if b not in D: b0 = b; b = min(D, key=lambda c: abs(c[0] - b0[0]) + abs(c[1] - b0[1]))      # as near as the plate goes
            c = b
            while True:
                if not self.kept[c[1], c[0]] and self.g[c[1], c[0]] not in over.values(): self.g[c[1], c[0]] = over.get(self.g[c[1], c[0]], t)
                if c == a: break
                c = P[c]
    def bridge(self, a, b, t='span', gaps=.45, seed=0):
        """A broken bridge: a line of span over open air, with parts of it gone."""
        rng = np.random.default_rng(seed + 900); n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]) * 1.1)) * 3; ph = rng.random() * 6
        for i in range(n + 1):
            k = i / n; px = (a[0] + (b[0] - a[0]) * k) * .875; py = a[1] + (b[1] - a[1]) * k; m = np.unravel_index(np.argmin(np.hypot(PX - px, PY - py)), PX.shape); end = min(k, 1 - k)
            if self.g[m] == '' and end + .13 * np.sin(k * 23 + ph) < gaps / 2 + .06: self.g[m] = t
    def regions(self, seeds, rest):
        full = self.g != ''; best = np.full((H, W), 1e9); wob = noise(6, 60 + self.z) * 5
        mark = self.region.copy()
        for k, x, r in seeds: d = dist(x, r) + (wob if ord(k[0]) % 2 else 5 - wob); m = d < best; best[m] = d[m]; self.region[m] = k
        main = np.any(self.plates, axis=0); self.region[~full] = ''; self.region[full & ~main] = rest; self.region[mark != ''] = mark[mark != '']
        for _ in range(4):      # the rim of a Plate belongs to the Plate
            old = self.region.copy()
            for r, x in np.argwhere((old == rest) & (self.g != 'span')):
                y = r - x // 2; near = [old[Y + X // 2, X] for X, Y in ((x, y + 1), (x, y - 1), (x + 1, y), (x - 1, y), (x - 1, y + 1), (x + 1, y - 1)) if 0 <= X < W and 0 <= Y + X // 2 < H]
                near = [n for n in near if n not in ('', rest)]
                if near: self.region[r, x] = max(sorted(set(near)), key=near.count)
# the Spires. Bin Agal and Delerath are one Spire: Delerath and Istamnir are drawn at DEL and stand under Bin Agal on the finished map.
BIN, EVE, DRA, DEL, LOST = SPIRES = (74, 56), (26, 90), (122, 90), (44, 21), (104, 23)
DONE, LOW = (128, 132), -27      # the finished map, and its lowest y
MOVE = [(-8, 6), (-8, 0), (-24, 14), (BIN[0] - 8 - DEL[0], BIN[1] + 6 - DEL[1]), (-4, 25)]
def place(z, x, r):
    """Where a place of the drawing stands on the finished map."""
    if z == 3 and r > 70 and 62 <= x < 92: dx, dr = -12, 10       # the deep wilds, a Plate without a Spire
    elif z == 0 and math.hypot(x - 70, r - 53) < 24: dx, dr = -42, 6       # the Core, west of Istamnir
    elif z == 2 and r > 62 and 46 < x < 84: dx, dr = MOVE[0]       # Anos goes with Bin Agal
    else: dx, dr = (MOVE[1] if x < 62 else MOVE[2]) if z == 3 and r > 70 else MOVE[min(range(5), key=lambda i: math.hypot((x - SPIRES[i][0]) * .875, r - SPIRES[i][1]))]
    return x + dx, r + dr
side = lambda s: lambda k: [(s[0] - 1, s[1]), (s[0] + 2, s[1]), (s[0], s[1] - 1)][k]
BIN_, EVE_, DRA_, DEL_, LOST_ = map(side, (BIN, EVE, DRA, DEL, LOST))
def river(l, pts, t, end):
    """Water from a spring to the edge of the plate, where it falls. It goes round what stands there."""
    l.way(pts, '~river', wind=5, seed=7); l.g[l.g == '~river'] = t; last = pts[-1]
    if end and l.g[last[1], last[0]] == t: l.g[last[1], last[0]] = end
def edge(l, mask, t, end):
    """Liquid at the southern edge of a plate falls from it."""
    for r, x in zip(*np.nonzero(mask & (l.g == t))):
        if r and l.g[r - 1, x] == '': l.g[r, x] = end
def gap():
    """Gapspace: the Spireways as roads of light over everything, and Space above Enhasa."""
    l = Level(4); l.shove(); g = l.g; mid, *ends = [place(4, *s) for s in (BIN, EVE, DRA, LOST)]
    for i, s in enumerate(ends): l.bridge(mid, s, 'spireway', gaps=3, seed=i)
    top = place(4, 130, 100); g[dist(*mid) < 2.2] = 'spireway'; l.room(*mid, 'spireways'); g[dist(*top) < 1.7] = 'rock'; l.room(*top, 'space')
    isle = dist(119, 118); g[isle < 3.1] = 'forest'; g[isle < 1.8] = 'grass'; l.region[isle < 3.1] = 'planetoid'; l.room(119, 118, 'vados_garden')
    l.plates.append(g == 'spireway'); l.regions([('spireway', *mid)], 'space_edge'); return l
def outer():
    l = Level(3); g = l.g
    a = l.plate(34, 92, 20, 13, 'grass', 11); w = l.plate(77, 91, 9, 7, 'grass', 14); c = l.plate(76, 57, 15, 10, 'grass', 10); k = l.plate(122, 91, 10, 7.5, 'rock', 13, .2); m = l.plate(101, 19, 17, 11, 'red-grass', 12)
    for s, n in ((EVE, 'ever'), (DRA, 'drasin'), (LOST, 'lost'), (BIN, 'bin')): l.big(*s, 'spire-' + n, 'grass' if s == BIN else 'plaza', 'lost_spire' if s == LOST else None, ring=2.6)
    # Aurborea: Laketown by its lake, the Hotline round the settled land, the jungle past it and the Snarl deep inside
    n = noise(5, 21); f = noise(4, 22); far = dist(23, 91)
    l.fill(c & (n > .22), 'forest')
    for p in (a, w, c): l.fill(p & (n > .62), 'forest'); l.fill(p & (f > .74), 'hills', 'grass'); l.fill(p & (n < .24), 'meadow', 'grass')
    l.fill(a & (far < 11.4), 'grass', 'forest hills'); l.fill(a & (far > 15.4), 'forest'); l.fill(a & (far > 11.4) & (far <= 15.4), 'burnt-ground')
    l.fill(a & (ell(17, 89, 5.2, 5.6) < 1 + (noise(3, 25) - .5) * .5), 'lake'); l.big(21, 95, 'laketown', 'grass', 'laketown', ring=2.4)
    for x, r in ((30, 97), (32, 86), (24, 82), (30, 80)): l.big(x, r, 'dome-farm', 'farm', ring=1.9); l.fill(a & (dist(x, r) < 3) & (far < 11.2), 'farm', 'grass meadow')
    l.one(33, 93, 'homestead', ground='farm'); l.one(22, 101, 'homestead', ground='farm'); l.one(20, 81, 'hunting-post', ground='grass')
    river(l, [(28, 103), (20, 100), (15, 92)], 'lake', None); river(l, [(27, 80), (21, 85), (18, 88)], 'lake', None); river(l, [(14, 88), (13, 83)], 'lake', 'falls'); edge(l, a, 'lake', 'falls')
    hot = a & (far > 11.4) & (far <= 15.4); l.room(39, 91, 'hotline'); l.some(hot, 'emberpelt-house', .16, 'burnt-ground', 3.4); l.some(a & (far > 10.2) & (far <= 11.4), 'borderstone', .9, 'grass meadow farm', 2.6)
    l.big(48, 91, 'snarl', 'grass', 'snarl', ring=2); l.way([EVE_(1), (33, 91), (39, 91), (47, 91)], 'road', wind=1); l.way([EVE_(0), (22, 94)], 'road', wind=1); l.way([(31, 90), (31, 96)], 'road', wind=1); l.way([(29, 89), (32, 87)], 'road', wind=1); l.way([(25, 89), (24, 84), (20, 82)], 'road', {'lake': 'jetty'}, wind=1)
    l.fill(w, 'forest', 'grass hills meadow'); l.fill(w & (n < .3), 'grass', 'forest'); l.one(76, 91, 'titanbear', ground='grass'); l.one(81, 94, 'hunting-post', ground='grass')
    river(l, [(75, 65), (79, 59), (77, 51)], 'spirit-river', 'falls')
    # Drakkenweald: Enhasa on the greatest of its islands, and the others round it
    n = noise(4, 31); l.fill(k & (n > .60), 'mountain'); l.fill(k & (ell(122, 90, 7, 5.4) < 1), 'plaza', 'rock mountain'); l.room(126, 89, 'enhasa'); l.one(116, 94, 'bank', ground='rock'); l.one(129, 95, 'bank', ground='rock')
    isle = [(122, 106, 3.0), (105, 81, 2.5), (136, 81, 4.4), (108, 100, 2.4), (138, 99, 2.7), (112, 74, 2.0), (143, 89, 2.0), (103, 91, 1.7), (131, 107, 1.8), (124, 77, 2.2)]
    for x, r, s in isle: g[(dist(x, r) + noise(2, x) * .8 < s) & (g == '')] = 'rock'
    g[dist(122, 106.4) < 2.6] = 'plaza'; l.big(121, 105, 'mint', 'plaza', 'mint', ring=2.4); g[dist(105, 81) < 2.6] = 'grass'; l.one(105, 81, 'wizard-tower', 'nomanisan_island', 'grass')
    l.fill(dist(136, 81) < 5, 'mountain'); l.big(134, 82, 'observatory', 'rock', 'gapspace_observatory', ring=1.6); l.big(138, 80, 'command', 'plaza', ring=2)
    for x, r, s in isle[3:]: l.some(dist(x, r) < s, 'gold-hall', .7, 'rock', 1.7)
    l.one(143, 89, 'mast', ground='span'); l.big(128, 85, 'spire-gate', 'plaza', ring=2); l.some(k & (ell(122, 90, 8, 6) < 1), 'gold-hall', .5, 'plaza', 1.9); l.way([(126, 89), DRA_(2), (116, 93)], 'road', dear='mountain'); l.way([(126, 89), (129, 94)], 'road', dear='mountain'); l.some(k, 'lamp', .4, 'plaza', 3)
    for x, r, s in isle: l.region[(dist(x, r) < max(s, 2.6) + 1.2) & (g != '') & ~k] = 'islands'
    # the Quiet
    n = noise(5, 41); f = noise(4, 42); l.fill(m & (n > .47), 'mire'); l.fill(m & (f > .68), 'red-forest', 'red-grass'); l.fill(m & (f < .22), 'silverwood', 'red-grass')
    l.big(90, 20, 'tree-of-regrets', 'mire', 'aithreachas', ring=2.6); l.room(100, 22, 'red_marsh', 'red-grass')
    l.fill(m & (ell(112, 13, 6.4, 4.8) < 1), 'plaza'); ring = m & (ell(112, 13, 5.2, 3.7) < 1) & (ell(112, 13, 3.7, 2.6) >= 1); l.fill(ring, 'lake'); l.big(111, 13, 'grendith-cross', 'plaza', 'grendith_cross', ring=1.8); l.some(m & (ell(112, 13, 6.6, 5) < 1), 'silver-homestead', .9, 'plaza', 1.2)
    for x, r in ((97, 27), (94, 13), (103, 12), (110, 24), (87, 15)): l.one(x, r, 'silver-homestead', ground='red-grass')
    ov = {'mire': 'boardwalk', 'lake': 'boardwalk'}; l.way([(90, 19), (100, 22), LOST_(0), (112, 14)], 'road', ov); l.way([(94, 13), (103, 13), (100, 22)], 'road', ov, seed=3); l.way([(97, 27), (100, 22)], 'road', ov); l.way([(110, 24), LOST_(1)], 'road', ov); edge(l, m, 'lake', 'falls'); l.region[hot & (g != '')] = 'hotline_'
    seeds = l.shove(*[('aurborea', 22, 91), ('aurborea', 30, 90), ('jungle', 47, 92), ('wilds', 77, 91), ('crown', 78, 58), ('drakken', 122, 91), ('islands', 121, 105), ('islands', 105, 82), ('islands', 136, 81), ('marsh', 101, 20), ('marsh', 90, 19), ('grendith', 112, 13)]); g = l.g; at = lambda x, r: place(l.z, x, r)
    l.bridge(at(54, 91), at(68, 91), seed=1); l.bridge(at(86, 91), at(111, 91), seed=2, gaps=.3); l.bridge(at(86, 53), at(93, 29), seed=3, gaps=.3)
    x, r = 91, 41; assert set(g[dist(x, r) < 2.5]) <= {'mire', 'red-grass', 'red-forest'}; l.big(x, r, 'mecha-base', 'red-grass', 'medjai_base', ring=1.9); l.way([(93, 45), (92, 43)], 'boardwalk', wind=.5)
    l.regions(seeds, 'shards_3')
    def jungle(l, m, s): wash(l, m, 'forest', s, ('grass', .2, 5), ('meadow', .07, 4), ('hills', .07, 3), ('lake', .035, 4)); sprinkle(l, m, 'titanbear', .004, s, 'grass', 12)
    def marsh(l, m, s): wash(l, m, 'red-grass', s, ('mire', .42, 5), ('red-forest', .16, 4), ('silverwood', .08, 3))
    def rocks(l, m, s): wash(l, m, 'rock', s, ('grass', .26, 4), ('mountain', .3, 4)); sprinkle(l, m, 'gold-hall', .16, s, 'rock', 2.6)
    here = at(76, 57); broad(l, 71, [(*at(24, 91), jungle), (*at(76, 57), jungle), (*at(50, 60), jungle), (70, 104, jungle), (*at(101, 20), marsh), (*at(116, 40), marsh), (*at(122, 91), rocks), (*at(122, 106), rocks), (84, 88, jungle)], gone=.24, hollow=[(*at(122, 91), 24, .45)], keep=[(*BIN, 9), (*at(76, 57), 12), (*at(103, 20), 14)], solid=[(dist(x, r) + noise(2, x) < 3.8) for x, r in ((74, 54), (49, 75), (104, 111), (110, 109), (90, 112), (118, 52))])
    x, r = place(2, 66, 76)           # the dark Spire of Anos comes up here too
    for a, b in [(a, b) for b, a in np.argwhere(dist(x, r) < 3.4).tolist()]: g[b, a] = 'grass'
    for a, b in trio(x, r): g[b, a] = 'spire-dead'
    yonder(l, (9, 98, 3.6, False), (13, 29, 4.4, True), (118, 113, 4.6, True), (42, 8, 3.4, False), (74, 125, 3., False)); skirts(l); crumbs(l); return l
def second():
    l = Level(2); g = l.g
    b = l.plate(75, 52, 14, 9, 'old-street', 20, .2); q = l.plate(66, 73, 14, 8, 'old-town', 27, .2); e = l.plate(27, 90, 15, 10, 'park', 22); d = l.plate(123, 93, 15, 11, 'neon-street', 23, .2); o = l.plate(108, 22, 19, 12, 'wasteland', 25)
    l.big(*BIN, 'spire-bin', 'span', 'bin_spire', ring=2.6); l.big(*EVE, 'spire-ever', 'white-court', 'ever_spire', ring=2.6); l.big(*DRA, 'spire-drasin', 'neon-street', 'grand_market_initiative_hq', ring=3); l.big(*LOST, 'spire-lost', 'wasteland', 'visitors_center', ring=3)
    # Bin Agal, and Anos to the north of it
    g[(np.abs(X - 69) < 2.5) & (PY > 56) & (PY < 69) & (g == '')] = 'old-street'; l.room(70, 57, 'upper_district'); l.big(71, 47, 'council', 'old-street', 'council', ring=2.6); l.big(82, 48, 'stage', 'old-street', 'stage', ring=2.2); l.one(64, 56, 'precinct', 'precinct', 'old-street')
    n = noise(4, 61); l.fill(b & (n > .82), 'ruins', 'old-street'); l.way([(65, 56), (70, 57), (71, 49)], '=road', wind=.6); l.way([(73, 48), (81, 48)], '=road', wind=.6); l.way([(70, 57), (69, 61), (66, 68)], '=road', wind=.4); l.some(b & (noise(3, 62) < .78), 'townhouse', .8, 'old-street'); l.some(g == '=road', 'lamp-street', .22, '=road', 3)
    l.room(65, 69, 'old_town'); l.big(65, 76, 'spire-dead', 'old-town', 'defunct_spire', ring=3.4); l.room(65, 73, 'temple_circle'); l.one(57, 69, 'lantern-stage', 'lantern', 'old-town'); l.big(56, 74, 'oubliette', 'old-town', 'oubliette', ring=2.2); l.big(75, 74, 'courthouse', 'old-town', 'courthouse', ring=2.4); l.fill(q & (ell(70, 69, 2.6, 1.7) < 1), 'park'); l.one(70, 69, 'pillar-of-freedom', 'gallows', 'park')
    l.way([(58, 69), (65, 69), (69, 71), (75, 73)], '=road', wind=1); l.way([(65, 69), (65, 73)], '=road', wind=1); l.way([(65, 69), (57, 73)], '=road', wind=1); l.some(q & (noise(3, 103) < .78), 'old-house', .8, 'old-town'); g[(g == '=road') & q] = 'old-town'; g[g == '=road'] = 'old-street'
    # Everendel: the Roads of Recovery, and the Academy to the east
    n = noise(4, 71); f2 = noise(3, 72); l.fill(e & (n > .60), 'orchard'); l.fill(e & (f2 > .82), 'pool', 'park'); l.fill(e & (np.abs(PY - 90) < 1.7) & (X > 13) & (X < 35), 'white-court'); l.fill(e & (np.abs(X - 22) < 1.5) & (PY > 83) & (PY < 98), 'white-court')
    l.room(31, 90, 'recovery'); l.big(17, 91, 'hospital', 'white-court', ring=2.2); l.big(20, 97, 'hospital', 'white-court', ring=2.2); l.big(38, 90, 'academy', 'park', 'academy', ring=2.6); l.one(22, 90, 'fountain'); l.one(34, 91, 'fountain'); l.some(e & (np.abs(PY - 90) < 3.6), 'white-house', .5, 'white-court park orchard', 1.9); l.some(e & (np.abs(X - 22) < 3.5), 'white-house', .4, 'white-court park orchard', 1.9)
    l.way([(17, 90), EVE_(0)], 'path', wind=.6); l.way([EVE_(1), (31, 90), (37, 90)], 'path', wind=.6); l.way([(22, 90), (20, 96)], 'path', wind=1); l.way([(22, 89), (22, 84)], 'path', wind=1); river(l, [(33, 98), (34, 86), (31, 81)], 'pool', 'falls'); edge(l, e, 'pool', 'falls')
    # Drasin: the Bazaar runs north from the ring to the edge of the plate
    seam = d & (np.abs(PX - 128 * .875) < 1.7) & (PY > 90); l.room(128, 97, 'grand_bazaar'); l.way([(128, 91), (128, 97), (128, 103)], 'road', wind=0); l.some(seam, 'bazaar', 1, 'neon-street'); l.big(134, 95, 'race-track', 'neon-street', 'golden_road', ring=2.3); l.one(114, 98, 'ballroom', 'interplanetary_ballroom', 'neon-street')
    l.way([(114, 97), (118, 98), (128, 97), (133, 96)], 'road', wind=.4); l.way([DRA_(0), (113, 91)], 'road', wind=1); l.way([DRA_(1), (134, 91)], 'road', wind=1); l.way([DRA_(2), (120, 84)], 'road', wind=1)
    for x, r in ((113, 94), (133, 90), (118, 84)): l.one(x, r, 'screen-tower')
    l.some(d, 'neon-tower', .42, 'neon-street', 1.3); l.some(d, 'bazaar', .08, 'neon-street')
    # the Desolation: the highway from the Visitor's Center to Cerise, and the Withering beside it
    n = noise(4, 91); f3 = noise(4, 92); C = (122, 27); l.fill(o & (f3 > .66) & (dist(*LOST) < 12), 'husk', 'wasteland'); l.fill(o & (n > .58), 'blight', 'wasteland'); l.fill(o & (dist(112, 15) < 3.4), 'blight'); l.fill(o & (dist(*C) < 3.8), 'wasteland')
    l.room(113, 24, 'broken_highway'); l.room(112, 16, 'withering'); l.one(122, 27, 'farm-stand', 'cerise', 'wasteland'); l.big(94, 28, 'backrooms', 'wasteland', 'backrooms'); l.fill(o & (dist(*C) >= 3.0) & (dist(*C) < 4.4), 'metal-corn', 'wasteland blight')
    l.way([LOST_(1), (113, 24), (121, 27)], 'road', wind=1.5); l.way([LOST_(0), (95, 27)], 'road'); l.some(o & (dist(*C) < 3), 'deco-house', .9, 'wasteland', .9); l.some(o, 'husk', .05, 'wasteland')
    seeds = l.shove(*[('binagal', 74, 54), ('council_', 73, 46), ('anos', 76, 73), ('recovery_', 24, 91), ('gardens', 34, 88), ('drasin', 124, 88), ('bazaar', 122, 99), ('desolation', 102, 23), ('withering_', 112, 14), ('withering_', 118, 20), ('cerise_', 122, 27)]); g = l.g; at = lambda x, r: place(l.z, x, r)
    l.bridge(at(80, 74), at(108, 88), seed=12, gaps=.42); l.bridge(at(86, 48), at(94, 31), seed=13, gaps=.3)
    for x, r, key in ((61, 65, 'duchess'), (61, 60, 'vales_cafe'), (59, 63, 'wildrose')): home(l, x, r, 'townhouse', key)
    l.regions(seeds, 'shards_2')
    def old(l, m, s): wash(l, m, 'old-town', s, ('park', .2, 5), ('ruins', .06, 3)); sprinkle(l, m, 'old-house', .5, s, 'old-town')
    def town(l, m, s): wash(l, m, 'old-street', s, ('park', .22, 5), ('ruins', .05, 3)); sprinkle(l, m, 'townhouse', .5, s, 'old-street')
    def gardens(l, m, s): wash(l, m, 'park', s, ('orchard', .34, 5), ('pool', .06, 3), ('white-court', .1, 3)); sprinkle(l, m, 'white-house', .5, s, 'white-court', 1.6)
    def neon(l, m, s): wash(l, m, 'neon-street', s, ('wasteland', .1, 4)); sprinkle(l, m, 'neon-tower', .34, s, 'neon-street', 1.3); sprinkle(l, m, 'screen-tower', .01, s, 'neon-street', 9)
    def waste(l, m, s): wash(l, m, 'wasteland', s, ('husk', .24, 4), ('blight', .2, 4)); sprinkle(l, m, 'metal-corn', .3, s, 'blight')
    broad(l, 72, [(*at(27, 90), gardens), (30, 60, gardens), (*at(66, 73), old), (*at(75, 52), town), (46, 40, town), (*at(123, 93), neon), (90, 82, neon), (*at(108, 22), waste), (76, 34, waste), (112, 74, waste)], gone=.14, keep=[(51, 24, 12), (110, 20, 10), (120, 90, 9)], solid=[(dist(x, r) + noise(2, x) < 3.8) for x, r in ((24, 100), (98, 95), (107, 98))])
    yonder(l, (9, 98, 3.4, False), (13, 29, 4.2, True), (118, 113, 4.4, True), (42, 8, 3.2, False)); skirts(l); crumbs(l); return l
def third():
    l = Level(1); g = l.g
    p = l.plate(29, 92, 16, 14, 'terrace-stone', 32, .2); c = l.plate(121, 88, 14, 11, 'gloom-street', 33); i = l.plate(43, 21, 16, 12, 'foundry-floor', 34, .2); s = l.plate(109, 21, 19, 13, 'desert', 35)
    l.big(*EVE, 'spire-ever', 'terrace-stone', ring=2); l.big(*DRA, 'spire-drasin', 'gloom-street', 'drasin_spire', ring=3); l.big(*DEL, 'spire-dele', 'foundry-floor', 'dele_spire', ring=3); l.big(*LOST, 'spire-lost', 'desert', 'oasis', ring=3.4)
    # Apiaxtlan: the lake about the Spire, the port north of it, and the city going up to the Hive
    n = noise(5, 101); lake = p & (ell(24, 87, 14, 8.6) < 1.05 + (n - .5) * .3) & (dist(*EVE) > 1.5); l.fill(lake, 'lake'); up = p & ~lake; f = noise(3, 102); l.room(21, 89, 'tears_lake'); l.names[(21, 89)] = 'Thousand Tears Lake'
    l.big(32, 104, 'city-hive', 'terrace-stone', 'city_hive', ring=2.4); l.room(32, 100, 'plaza'); l.room(32, 96, 'shore'); l.big(39, 100, 'corrections', 'terrace-stone', 'corrections', ring=2); l.big(39, 93, 'pipeworks', 'terrace-stone', 'pipeworks', ring=2)
    l.fill(up & (f > .70) & (PY > 97), 'terrace-garden')
    for t in np.arange(0, 6.3, .52):
        x, r = int(round(24 + math.cos(t) * 12)), int(round(87 + math.sin(t) * 7.4))
        if 0 <= x < W and g[r, x] == 'lake' and not l.kept[r, x]: l.one(x, r, 'dock-house')
    l.way([EVE_(1), (31, 93), (32, 96)], 'path', {'lake': 'jetty'}, wind=.3); l.way([EVE_(0), (21, 89)], 'path', {'lake': 'jetty'}, wind=.3); l.way([(32, 96), (32, 100), (32, 103)], 'path', wind=.6); l.way([(32, 100), (38, 100)], 'path', wind=.6); l.way([(32, 96), (38, 94)], 'path', {'lake': 'jetty'}, wind=.6); l.way([(39, 99), (39, 95)], 'path', wind=.6)
    l.some(lake & (g == 'lake'), 'boat', .16, 'lake', 2.4); l.some(up & (dist(39, 97) < 5), 'settling-pond', .4, 'terrace-stone', 1.7); l.some(up & (dist(39, 93) < 5.4), 'folktail-home', .5, 'terrace-stone', 1.5); l.some(up & (dist(29, 100) < 6), 'ball-court', .2, 'terrace-stone', 2.6); l.some(up, 'terrace-house', .5, 'terrace-stone', 1.2); edge(l, p, 'lake', 'falls')
    # Delerath: the works on iron between channels of molten metal, the Terrace above them, the Chemworks to the west and Sheffield on its river
    l.big(51, 24, 'forgeworks', 'foundry-floor', 'forgeworks', ring=2.2); l.big(33, 24, 'chemworks', 'foundry-floor', 'chemworks', ring=2.2); l.big(55, 16, 'occupation-zone', 'foundry-floor', 'goz', ring=2.1); l.room(33, 14, 'sheffield')
    l.fill(i & (np.abs(PY - 16.5 - np.sin(X * .42) * 1.3) < 1.0) & (X < 45), 'badwater'); l.fill(i & (np.abs(X - 44 - np.sin(PY * .7)) < 1.2) & (PY < 17), 'badwater'); n = noise(4, 81); l.fill(i & (np.abs(n - .50) < .07) & (dist(*DEL) > 3) & (PY > 19) & (PY < 29), 'molten', 'foundry-floor')
    t = i & (PY > 28.2); l.room(51, 30, 'terrace'); l.fill(t, 'foundry-floor'); ov = {'molten': 'gantry', 'badwater': 'arch-bridge'}; l.way([DEL_(1), (51, 23)], 'path', ov, wind=.6); l.way([(51, 26), (51, 30)], 'path', ov, wind=.6); l.way([DEL_(0), (34, 24)], 'path', ov, wind=.6); l.way([(33, 23), (33, 14)], 'path', ov, wind=.6); l.way([DEL_(1), (55, 17)], 'path', ov, wind=.6); l.way([(33, 14), (40, 12)], 'path', ov, wind=.6)
    l.some(t, 'craft-house', .62, 'foundry-floor', 1.1); l.some(i & (g == 'badwater'), 'waterwheel', .25, 'badwater', 3.4); l.some(i & (PY < 19) & (X < 48), 'barracks', .6, 'foundry-floor', 1.3); l.one(37, 29, 'pylon'); l.some(i & (PY > 18), 'foundry', .34, 'foundry-floor', 1.8); l.some(i, 'tanks', .08, 'foundry-floor'); edge(l, i, 'molten', 'molten-falls'); edge(l, i, 'badwater', 'badwater-falls')
    # Charnel
    l.room(127, 88, 'nameless_city'); l.big(111, 90, 'neutral-ground', 'gloom-street', 'neutral_ground', ring=2.4); l.big(122, 81, 'hellpit', 'gloom-street', 'hellpit', ring=2.2); l.one(131, 84, 'four-winds', 'four_winds', 'gloom-street'); l.fill(dist(131, 83) < 1.6, '=road', 'gloom-street')
    l.way([(112, 90), DRA_(0), (127, 88), (130, 85)], '=road', wind=2); l.way([(127, 88), (123, 83)], '=road', wind=2); l.way([(127, 88), (127, 96)], '=road'); l.some(c & (noise(3, 104) < .74), 'gothic-tower', .66, 'gloom-street'); l.some(g == '=road', 'red-lamp', .3, '=road', 2.4); g[g == '=road'] = 'gloom-street'
    # the Skorch: the Oasis on its mesa, the Godgraves at the centre, the Waste to the north, the Memorial in the wall to the south-west
    n = noise(4, 111); D = dist(116, 17); l.big(116, 17, 'godgraves', 'desert', 'godgraves', ring=2.2); l.fill(s & (D < 5) & (D > 2.4) & (noise(2, 113) > .4), 'godgrave-field'); l.room(111, 23, 'shifting_sands'); l.room(111, 30, 'great_sandy_waste'); l.one(119, 31, 'nomad-camp', 'chorus', 'desert'); l.one(121, 31, 'nomad-camp', ground='desert')
    l.fill(s & (PY > 27.5) & (n > .55), 'dune-hills', 'desert'); l.fill(s & (PY > 27.5) & (n < .2), 'jungle', 'desert'); l.one(96, 12, 'blank-memorial', 'blank_memorial', 'sandstone'); l.fill(s & (dist(94, 13) < 4.4) & (noise(2, 114) > .45), 'sandstone', 'desert')
    for x, r in ((124, 20), (103, 12), (120, 26)): l.one(x, r, 'gigapede', ground='desert')
    l.way([LOST_(1), (111, 23), (115, 18)], 'track'); l.way([(111, 23), (111, 30), (118, 31)], 'track'); l.way([(111, 23), (104, 17), (97, 12)], 'track'); l.way([(96, 12), (91, 14)], 'track')
    seeds = l.shove(*[('upper', 29, 102), ('docks', 28, 95), ('lake', 24, 85), ('pipes', 40, 95), ('delerath', 45, 23), ('terrace_', 45, 31), ('sheffield_', 35, 13), ('charnel', 120, 90), ('charnel', 124, 82), ('skorch', 109, 22), ('waste', 112, 31), ('eye', 114, 17), ('wall', 95, 12)]); g = l.g; at = lambda x, r: place(l.z, x, r)
    l.bridge(at(36, 82), at(41, 31), 'rail', gaps=3, seed=4)       # the railway from the port to Delerath
    home(l, 73, 61, 'foundry', 'steelsilk'); l.regions(seeds, 'shards_1'); l.region[g == 'rail'] = 'railway'
    def terraces(l, m, s): wash(l, m, 'terrace-stone', s, ('terrace-garden', .22, 4), ('jungle', .22, 5)); sprinkle(l, m, 'terrace-house', .4, s, 'terrace-stone', 1.2); sprinkle(l, m, 'settling-pond', .06, s, 'terrace-stone', 3)
    def works(l, m, s): wash(l, m, 'foundry-floor', s, ('molten', .06, 3), ('badwater', .06, 3)); sprinkle(l, m, 'foundry', .24, s, 'foundry-floor', 1.8); sprinkle(l, m, 'barracks', .3, s, 'foundry-floor', 1.3); sprinkle(l, m, 'tanks', .07, s, 'foundry-floor')
    def gloom(l, m, s): wash(l, m, 'gloom-street', s); sprinkle(l, m, 'gothic-tower', .5, s, 'gloom-street'); sprinkle(l, m, 'red-lamp', .05, s, 'gloom-street', 3)
    def sands(l, m, s): wash(l, m, 'desert', s, ('dune-hills', .3, 5), ('sandstone', .08, 4))
    # the range between Delerath and the Skorch, with a pass at the Blank Memorial
    mem = l.sites['blank_memorial']; full = g != ''; big = X.astype(float); line = 85 + (PY - 50) * -.16 + np.sin(PY * .23) * 1.6; wall = (np.abs(big - line) < .6 + noise(5, 119) * 5.2 * np.clip(1.15 - np.abs(PY - 48) / 30, .3, 1)) & (PY > 22) & (PY < 72); chain = (big > 72) & (big < 99) & (PY > 30) & (PY < 68)
    broad(l, 73, [(*at(29, 92), terraces), (28, 60, terraces), (*at(43, 21), works), (52, 38, works), (*at(121, 88), gloom), (72, 100, gloom), (*at(109, 21), sands), (114, 72, sands)], gone=.05, solid=[wall | chain & (np.abs(big - line) < 11)])
    new = l.land; l.g[wall & new & (noise(3, 131) > .33)] = 'mountain-range'; l.g[wall & new & (g != 'mountain-range')] = 'sandstone'; l.g[wall & ~new & np.isin(g, ['desert', 'dune-hills', 'foundry-floor'])] = 'mountain-range'
    for key, (x, r) in l.sites.items():
        if g[r, x] == 'mountain-range': g[r, x] = 'desert'
    l.way([(mem[0] - 1, mem[1]), (80, 44), (74, 52)], 'track', dear='mountain-range molten badwater foundry barracks', wind=.6)
    for r_, x_ in np.argwhere(g == 'track').tolist():
        if 74 < x_ < 92:
            for n in around(x_, r_):
                if g[n[1], n[0]] == 'mountain-range' and n[1] <= r_: g[n[1], n[0]] = 'sandstone'
    yonder(l, (9, 98, 3.2, False), (13, 29, 4., True), (118, 113, 4.2, True), (42, 8, 3., False)); skirts(l); crumbs(l); return l
def depths():
    l = Level(0); g = l.g
    a = l.plate(70, 53, 13, 9, 'dead-sector', 40); e = l.plate(30, 92, 9, 7, 'dead-sector', 42); d = l.plate(125, 91, 10, 7, 'plating', 43); f = l.plate(43, 20, 16, 10, 'lab-floor', 44, .2); o = l.plate(112, 20, 15, 10, 'dead-street', 45)
    for s, n in ((EVE, 'ever'), (DRA, 'drasin'), (LOST, 'lost')): l.big(*s, 'spire-' + n, 'plating', ring=3.4)
    l.fill(a & (dist(64, 50) < 5.4), 'black-pool'); l.fill(a & (dist(64.5, 50.5) < 3.2), 'plating'); l.big(64, 50, 'core', 'plating', ring=2.2); l.names[(64, 50)] = 'The Core'; n = noise(3, 121); l.fill(a & (n > .66) & (dist(64, 50) > 5.4), 'shards', 'dead-sector'); l.way([(65, 50), (74, 55)], 'catwalk', wind=1)
    l.fill(e & (n > .6), 'black-pool', 'dead-sector'); l.some(e, 'shards', .3, 'dead-sector'); l.some(d, 'machinery', .4, 'plating', 1.8); l.some(d, 'great-wheel', .12, 'plating', 3)
    # Istamnir: the Siphon Complex under the Grid Occupation Zone, the Midnight Sun on the Spire's foot
    l.big(*DEL, 'midnight-sun', 'lab-floor', 'midnight_sun', ring=4.4); l.big(54, 18, 'siphon-complex', 'lab-floor', 'siphon_complex', ring=2.4); l.big(33, 18, 'research-centre', 'lab-floor', 'research_centre', ring=2.4); l.one(31, 24, 'fractal-foundation', 'fractal', 'lab-floor'); l.way([(53, 18), (49, 19)], 'catwalk', wind=.5); l.way([(53, 17), (43, 15), (34, 17)], 'catwalk', wind=.5); l.way([(33, 20), (31, 23)], 'catwalk', wind=.5)
    l.big(36, 27, 'siphon-coil', 'plating', ring=2); l.big(50, 11, 'siphon-coil', 'plating', ring=2); l.some(f & (dist(*DEL) > 8), 'laboratory', .3, 'lab-floor', 1.9); l.some(f, 'machinery', .2, 'plating', 1.6)
    l.big(114, 18, 'gobos-forum', 'dead-street', ring=3); l.names[(114, 18)] = 'Gobos'; l.way([(114, 16), LOST_(2), (99, 19)], '=road', wind=1); l.way([(115, 18), (122, 21)], '=road', wind=1); l.some(o & (noise(3, 123) < .72), 'dead-tower', .6, 'dead-street'); l.fill(o & (noise(3, 122) > .8), 'dead-sector'); g[g == '=road'] = 'dead-street'
    seeds = l.shove(*[('core_', 64, 50), ('deadsector', 78, 55), ('underlake', 30, 92), ('undercharnel', 125, 91), ('istamnir', 43, 20), ('gobos', 112, 20)]); g = l.g; at = lambda x, r: place(l.z, x, r)
    # Istamnir lies in a basin cut into the rock; the south side is left open, so that one can see in
    ist = np.isin(l.g, ['lab-floor']) & (dist(*at(43, 20)) < 24); mid = at(43, 20); near = np.min(np.hypot(PX[..., None] - PX[ist], PY[..., None] - PY[ist]), axis=-1); rim = (near > 0) & (near < 5.4 + noise(4, 130) * 2) & (PY > mid[1] - 7)
    l.islets(12, ['dead-sector', 'plating', 'shards', 'dead-sector', 'machinery'], 54, gap=8); m = rim & (g == ''); g[m] = 'cavern-wall'
    l.regions(seeds, 'shards_0'); skirts(l); crumbs(l); return l
BALL = (64, 67, 62, 52)      # the Shell on the finished map: its middle and how far it goes each way
BROAD = 9.5
def broad(l, seed, kinds, gone=.08, hollow=(), solid=(), keep=()):
    """The rest of the Shell: great six-sided Plates with narrow gaps between them, on the finished map. Each has the land of the nearest borough.
    kinds: (x, r, painter) for each borough; hollow: (x, r, how far, chance that a Plate is missing there); solid: masks filled without gaps, such as over the rooms of the Shell below."""
    rng = np.random.default_rng(seed); old = l.g != ''; ph = rng.random(2) * 6; q = np.stack([PX + ph[0], PY + ph[1]]); c = []; S = BROAD
    for i in range(-1, int(W * .875 / (S * 1.5)) + 3):
        for j in range(-1, int(H / (S * 1.732)) + 3): c.append((i * S * 1.5, (j + .5 * (i % 2)) * S * 1.732))
    c = np.array(c); wob = np.stack([noise(3, seed + 1), noise(3, seed + 2)]) - .5; d = np.hypot(q[0][None] + wob[0] * 1.3 - c[:, 0, None, None], q[1][None] + wob[1] * 1.3 - c[:, 1, None, None]); o = np.sort(d, axis=0); who = d.argmin(0)
    luck = rng.random(len(c)); lost = luck < gone
    for x, r, far, chance in hollow: lost |= (np.hypot(c[:, 0] - ph[0] - x * .875, c[:, 1] - ph[1] - r) < far) & (luck < chance)
    for x, r, far in keep: lost &= np.hypot(c[:, 0] - ph[0] - x * .875, c[:, 1] - ph[1] - r) > far
    land = (o[1] - o[0] > 1.8) & ~lost[who] & (ell(*BALL[:2], BALL[2], BALL[3]) < 1 + (noise(5, seed + 3) - .5) * .06)
    at = np.argwhere(old); near = np.min(np.hypot(PX[..., None] - PX[old], PY[..., None] - PY[old]), axis=-1); land &= near > 1.6 + (noise(6, seed + 4) < .3) * -1.
    for m in solid: land |= m
    land &= ~old; y = R_ - X // 2; land &= (y >= LOW) & (y < LOW + 128)
    b = np.argmin([dist(x, r) + noise(7, seed + 5 + k) * 7 for k, (x, r, _) in enumerate(kinds)], axis=0)
    for k, (x, r, paint) in enumerate(kinds): m = land & (b == k); paint(l, m, seed + 20 * k)
    l.land = land; l.far = l.far if hasattr(l, 'far') else None; return land
def wash(l, m, base, seed, *more):
    """Land of one type, with others in patches: (type, how much of it, how large the patches are)."""
    l.g[m] = base
    for k, (t, share, step) in enumerate(more): n = noise(step, seed + k); l.g[m & (n > np.quantile(n[m], 1 - share) if m.any() else m)] = t
def sprinkle(l, m, t, chance, seed, only=None, apart=0):
    keep = l.rng; l.rng = np.random.default_rng(seed); l.some(m, t, chance, only, apart); l.rng = keep
def crumbs(l):
    for b, a in np.argwhere(l.g != '').tolist():
        if all(l.g[n[1], n[0]] == '' for n in around(a, b)): l.g[b, a] = ''
def yonder(l, *at):
    """Plates so far off that they are only shapes in the light: past the rim of the Shell."""
    for x, r, s, spire in at:
        m = (dist(x, r) + noise(2, x) * 1.6 < s) & (l.g == ''); l.g[m] = 'far-plate'; sprinkle(l, m, 'far-town', .5, x, apart=1.4)
        if spire:
            for a, b in trio(x, r): l.g[b, a] = 'far-spire'
            for a, b in {n for q in trio(x, r) for n in around(*q)} - set(trio(x, r)): l.g[b, a] = 'far-plate'
GIANT = {'spire-bin': 46, 'spire-ever': 46, 'spire-drasin': 46, 'spire-lost': 46, 'spire-dead': 46}       # half the width of a Spire's foot in pixels on the First Shell; a place is 28 by 32
FOOT = {4: {}, 3: GIANT, 2: {'spire-bin': 67, 'spire-ever': 67, 'spire-drasin': 98, 'spire-lost': 94, 'spire-dead': 86}, 1: {'spire-dele': 83, 'spire-ever': 83, 'spire-drasin': 83, 'spire-lost': 110}, 0: {'spire-ever': 98, 'spire-drasin': 98, 'spire-lost': 98, 'midnight-sun': 134}}
SHAFT = {3: 46, 2: 62, 1: 78, 0: 94}
def skirts(l):
    """Clears the ground a Spire's foot covers, and says which rooms its shaft would hide."""
    for t, wide in FOOT[l.z].items():
        for b, a in np.argwhere(l.g == t).tolist():
            if not all(0 <= x < W and 0 <= r < H and l.g[r, x] == t for x, r in trio(a, b)): continue
            cells = trio(a, b); mx, my = np.mean([(PX[r, x], PY[r, x]) for x, r in cells], axis=0); mid = my - 1 + wide / 32; under = (np.hypot(PX - mx, PY - mid) < wide / 32 + .35) & (l.g != t)
            ground = {'spire-bin': {3: 'grass', 2: 'span'}, 'spire-ever': {3: 'plaza', 2: 'white-court', 1: 'terrace-stone'}, 'spire-drasin': {3: 'plaza', 2: 'neon-street', 1: 'gloom-street'}, 'spire-lost': {3: 'plaza', 2: 'wasteland', 1: 'desert'}, 'spire-dead': {3: 'grass', 2: 'old-town'}, 'spire-dele': {1: 'foundry-floor'}, 'midnight-sun': {0: 'lab-floor'}}[t].get(l.z, 'plating')
            keep = {c for c in l.sites.values()}
            for r, x in np.argwhere(under & (l.g != '')).tolist(): assert (x, r) not in keep, ('under a Spire', l.z, t, [k for k, c in l.sites.items() if c == (x, r)]); l.g[r, x] = 'lake' if l.z == 1 and t == 'spire-ever' and l.g[r, x] in ('lake', 'jetty', 'boat', 'dock-house') else ground
            for k, (x, r) in l.sites.items():
                if (x, r) not in cells and abs(PX[r, x] - mx) * 32 < SHAFT[l.z] + 4 and mid < PY[r, x] < my + 14: print('HIDDEN', l.z, t, k, (x, r))
def home(l, x, r, t, key):
    """A room of the game in the nearest building of a kind."""
    c = sorted((float(dist(x, r)[b, a]), a, b) for b, a in np.argwhere(l.g == t).tolist() if (a, b) not in l.sites.values()); assert c[0][0] < 5, (key, c[0]); l.sites[key] = c[0][1:]
def rle(row):
    out = ''; i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        out += (str(j - i) if j - i > 1 else '') + row[i]; i = j
    return out
LET = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
LIFT = {z: [place(4, *s) for s in ss] for z, ss in {0: [DEL], 1: [EVE, DRA, LOST], 2: [EVE, DRA, LOST]}.items()}       # where the way up from a level is open
def build():
    ls = [depths(), third(), second(), outer(), gap()]; out = []
    ext = [b - a // 2 for l in ls for b, a in np.argwhere(l.g != '').tolist()]; print('y', min(ext), max(ext), 'x', min(a for l in ls for b, a in np.argwhere(l.g != '').tolist()), max(a for l in ls for b, a in np.argwhere(l.g != '').tolist()))
    for l in ls:
        types = sorted(set(l.g[l.g != ''])); key = dict(zip(types, LET)); rows = []; ys = range(LOW + 127, LOW - 1, -1)
        for y in ys: rows.append(rle(''.join(key.get(l.g[y + x // 2, x], '.') if 0 <= y + x // 2 < H else '.' for x in range(W))))
        over = []
        if l.z < 4:           # places with ground right above them, but for the Spires people ride
            up = ls[l.z + 1].g; m = (l.g != '') & (l.g != 'haze') & (up != '')
            for a, b in LIFT.get(l.z, []): m[b, a] = False
            for x in range(W):
                y = -99
                for yy in range(-(W // 2), H + 1):
                    r = yy + x // 2; ok = 0 <= r < H and m[r, x]
                    if ok and y == -99: y = yy
                    if not ok and y != -99: over.append(f'{x},{y}:{x},{yy - 1}'); y = -99
        ax = lambda c: (c[0], c[1] - c[0] // 2)
        out.append(dict(z=l.z, rows=' '.join(f'{v}:{k}' for k, v in key.items()) + '|' + '/'.join(rows), bottom=LOW, grid=[[str(t) or 'none' for t in r] for r in l.g], region=[[str(t) for t in r] for r in l.region], names=[[*ax(c), n] for c, n in l.names.items() if n and l.g[c[1], c[0]]], sites=[[*ax(c), k] for k, c in l.sites.items()], over=over))
    ext = [b - a // 2 for l in ls for b, a in np.argwhere(l.g != '').tolist()]; print('y', min(ext), max(ext), 'x', min(a for l in ls for b, a in np.argwhere(l.g != '').tolist()), max(a for l in ls for b, a in np.argwhere(l.g != '').tolist()))
    for l in ls:
        for b, a in np.argwhere(l.g != '').tolist(): assert LOW <= b - a // 2 < LOW + 128, (l.z, a, b, l.g[b, a])
    return out
if __name__ == '__main__':
    out = build(); json.dump(out, open('land.json', 'w'))
    keys = [k for o in out for *_, k in o['sites']]; assert len(keys) == len(set(keys)), 'twice'
    for o in out: print(o['z'], len(o['rows']), len(o['names']), len(o['over']), 'painted', sum(t not in ('none', 'haze') for r in o['grid'] for t in r))
