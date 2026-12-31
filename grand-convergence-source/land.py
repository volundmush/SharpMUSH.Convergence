"""Grand Convergence: five levels of Plates on one small hex map, 40 places wide and 30 high. Columns are x; r is the drawn row from the south, y = r - x // 2.
Writes land.json: each level's terrain, the regions, the named places and where one plate lies right over another."""
import numpy as np, json, heapq, math
def canvas(w, h):
    global W, H, R_, X, PX, PY
    W, H = w, h; R_, X = np.mgrid[0:H, 0:W]; PX, PY = X * .875, R_ + (X % 2) * .5      # where a place's middle is, in heights of a place
SIZE = 40, 30
canvas(*SIZE)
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
    def __init__(self, z): self.z = z; self.g = np.full((H, W), '', object); self.names = {}; self.sites = {}; self.region = np.full((H, W), '', object); self.kept = np.zeros((H, W), bool); self.rng = np.random.default_rng(z + 70); self.plates = []; self.open = set()
    def plate(self, x, r, rx, ry, t, seed, wild=.30):
        """A plate made of hexagon sections about three places wide: a section is there or broken off."""
        out = np.zeros((H, W), bool); S = 1.5; rng = np.random.default_rng(seed); ph = rng.random(2) * S; lobe = rng.random(6) * 6.3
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
        """The nearest spot where nothing is built yet."""
        ok = lambda a, b: 0 <= a < W and 0 <= b < H and not self.kept[b, a]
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

# The Spires stand on the same place on every Shell. Bin Agal and Delerath are one Spire.
EVE, BIN, DRA, LOST = SPIRES = (4, 18), (19, 11), (29, 18), (29, 5)
near = lambda pts: np.min([dist(*p) for p in pts], axis=0)
def shell(z, w, c, k, m):
    """A Shell: the Plates of the west, the centre, the north-east and the south-east, and which of them each place is on."""
    l = Level(z); wob = (noise(4, 9) - .5) * 1.6
    for (x, r, rx, ry), i in zip(((6, 17, 7.4, 6.6), (17, 11.5, 8.6, 6.4), (30, 19, 7.4, 6), (30, 6, 7.6, 5.8)), range(4)): l.plate(x, r, rx, ry, (w, c, k, m)[i], 10 + i, .16)
    l.g[(near([(22, 8), (15, 6), (15, 20), (23, 8), (19, 5), (34, 3), (34, 15), (11, 8)]) < 2.3) & (l.g == '')] = c
    d = np.array([dist(6, 17), near([(16, 8), (17, 15)]), dist(30, 19), dist(30, 5)]) + np.array([wob, -wob, wob, -wob]); l.part = d.argmin(0); l.d = np.sort(d, axis=0)
    for i, t in enumerate((w, c, k, m)): l.g[(l.g != '') & (l.part == i)] = t
    l.at = lambda i: (l.part == i); return l
def falls(l, t, end):
    """Liquid at the southern edge of a Plate falls from it."""
    for r, x in zip(*np.nonzero(l.g == t)):
        if r and l.g[r - 1, x] == '' and not l.kept[r, x]: l.g[r, x] = end
def gap():
    l = Level(4); g = l.g; hub = (19, 13)
    for i, s in enumerate((EVE, DRA, LOST)): l.bridge(hub, (s[0], s[1] + 2), 'spireway', gaps=3, seed=i)
    g[dist(*hub) < 1.8] = 'spireway'; l.room(*hub, 'spireways'); g[dist(33, 22) < 1.2] = 'rock'; l.room(33, 22, 'space')
    g[dist(37, 24) < 1.7] = 'forest'; l.room(37, 24, 'vados_garden', 'grass'); return l
def outer():
    l = shell(3, 'grass', 'forest', 'rock', 'red-grass'); g = l.g; w, c, k, m = map(l.at, range(4))
    # Drakkenweald: one range of mountains, which also stands between the Red Marsh and everything else
    d0 = dist(30, 5) + (noise(3, 44) - .5) * 1.2; wall = (d0 > 6.0) & (d0 < 8.6) & (PY > 1.5) & (X < 38) | (d0 > 6) & (d0 < 9.8) & (X < 24) & (PY > 1.5) | (g == '') & (PY > 8) & (PY < 15) & (X > 25) & (X < 36); g[wall] = 'mountain-range'
    l.fill(k, 'mountain-range')
    for s, n in ((EVE, 'ever'), (BIN, 'bin'), (DRA, 'drasin'), (LOST, 'lost')): l.big(*s, 'spire-' + n, {'bin': 'grass', 'drasin': 'plaza', 'lost': 'red-grass'}.get(n, 'grass'), 'lost_spire' if n == 'lost' else None, ring=1.7)
    # Aurborea: the settled land about Laketown, the Hotline round it, and the jungle beyond
    l.fill(w & (dist(2, 14.5) < 2.3), 'lake'); l.big(2, 15, 'laketown', 'grass', 'laketown', ring=1.7); hot = (dist(4, 17) > 5.4) & (dist(4, 17) < 7.) & (X < 13); l.fill(hot, 'burnt-ground'); l.fill((w | c) & (dist(4, 17) >= 7.), 'forest')
    l.room(8, 13, 'hotline', 'burnt-ground'); l.big(11, 11, 'snarl', 'grass', 'snarl', ring=1.7); l.big(5, 21, 'dome-farm', 'farm', ring=1.7); l.one(6, 16, 'homestead', ground='farm'); l.some(hot, 'emberpelt-house', .3, 'burnt-ground', 2)
    l.fill(c & (noise(3, 21) > .66), 'grass', 'forest'); l.one(15, 14, 'titanbear', ground='grass'); l.way([(16, 9), (16, 6), (15, 4)], 'spirit-river', wind=1)
    l.way([(5, 18), (4, 15), (8, 13), (11, 12)], 'road', {'lake': 'jetty'}, wind=.5)
    # Enhasa and what is round it
    l.fill(dist(32, 18) < 1.8, 'plaza'); l.room(32, 18, 'enhasa', 'plaza'); l.big(32, 22, 'mint', 'plaza', 'mint', ring=1.5); l.one(27, 15, 'wizard-tower', 'nomanisan_island', 'grass'); l.big(35, 15, 'observatory', 'rock', 'gapspace_observatory', ring=1.5)
    for x, r in ((33, 20), (31, 16), (26, 20)): l.one(x, r, 'gold-hall', ground='plaza')
    l.way([(30, 18), (32, 18), (33, 19), (32, 21)], 'road', wind=.2); l.way([(32, 18), (34, 16)], 'road', wind=.2); l.way([(32, 18), (31, 17), (28, 16)], 'road', wind=.2)
    # the Quiet
    q = m & ~wall; l.fill(q & (noise(3, 41) > .45), 'mire', 'red-grass'); l.fill(q & (noise(3, 42) > .7), 'red-forest', 'red-grass'); l.room(28, 3, 'red_marsh', 'red-grass'); l.big(24, 5, 'tree-of-regrets', 'mire', 'aithreachas', ring=1.6); l.big(26, 8, 'mecha-base', 'red-grass', 'medjai_base', ring=1.6); l.big(32, 1, 'grendith-cross', 'plaza', 'grendith_cross', ring=1.7); l.one(34, 5, 'silver-homestead', ground='red-grass'); l.one(33, 7, 'silver-homestead', ground='red-grass')
    ov = {'mire': 'boardwalk'}; l.way([(25, 5), (28, 3), (32, 2)], 'road', ov, wind=.3); l.way([(28, 3), (27, 7)], 'road', ov, wind=.2); falls(l, 'lake', 'falls'); return l
def second():
    l = shell(2, 'park', 'old-street', 'neon-street', 'wasteland'); g = l.g; w, c, k, m = map(l.at, range(4)); l.fill(c & (PY > 13.2), 'old-town')
    for s, n, t, key in ((EVE, 'ever', 'white-court', 'ever_spire'), (BIN, 'bin', 'span', 'bin_spire'), (DRA, 'drasin', 'neon-street', 'grand_market_initiative_hq'), (LOST, 'lost', 'wasteland', 'visitors_center')): l.big(*s, 'spire-' + n, t, key, ring=1.7)
    # Bin Agal, and Anos north of it
    l.room(15, 10, 'upper_district'); l.big(15, 5, 'council', 'old-street', 'council', ring=1.6); l.big(19, 6, 'stage', 'old-street', 'stage', ring=1.6); l.one(10, 9, 'precinct', 'precinct', 'old-street')
    for x, r, key in ((17, 9, 'duchess'), (13, 11, 'vales_cafe'), (12, 7, 'wildrose')): l.one(x, r, 'townhouse', key)
    l.room(15, 14, 'old_town'); l.room(15, 16, 'temple_circle'); l.big(15, 18, 'spire-dead', 'old-town', 'defunct_spire', ring=2); l.one(11, 13, 'lantern-stage', 'lantern', 'old-town'); l.big(11, 15, 'oubliette', 'old-town', 'oubliette', ring=1.5); l.big(18, 17, 'courthouse', 'old-town', 'courthouse', ring=1.5); l.one(17, 13, 'pillar-of-freedom', 'gallows', 'park')
    st = '=road'; l.way([(11, 9), (15, 10), (18, 11)], st, wind=.2); l.way([(15, 7), (15, 10), (15, 14), (15, 17)], st, wind=.2); l.way([(16, 6), (18, 6)], st, wind=.2); l.way([(12, 13), (15, 14), (16, 13)], st, wind=.2)
    l.some(c, 'old-house', .42, 'old-town'); l.some(c, 'townhouse', .42, 'old-street'); g[(g == st) & (PY > 13.2)] = 'old-town'; g[g == st] = 'old-street'
    # Everendel
    l.fill(w & (noise(3, 71) > .55), 'orchard', 'park'); l.room(7, 15, 'recovery', 'white-court'); l.big(10, 18, 'academy', 'park', 'academy', ring=1.6); l.big(1, 15, 'hospital', 'white-court', ring=1.5); l.one(6, 19, 'fountain', ground='white-court'); l.way([(6, 18), (7, 15), (9, 17)], 'path', wind=.2); l.way([(4, 17), (3, 16)], 'path', wind=.2); l.fill(dist(6, 13) < 1.4, 'pool', 'park orchard'); l.some(w, 'white-house', .3, 'park', 1.6); falls(l, 'pool', 'falls')
    # Drasin
    l.room(32, 21, 'grand_bazaar'); l.big(35, 20, 'race-track', 'neon-street', 'golden_road', ring=1.6); l.one(29, 23, 'ballroom', 'interplanetary_ballroom', 'neon-street'); l.way([(31, 18), (32, 21), (34, 21)], 'road', wind=.1); l.way([(32, 21), (30, 23)], 'road', wind=.1)
    for x, r in ((32, 22), (33, 20), (31, 20)): l.one(x, r, 'bazaar')
    l.one(26, 17, 'screen-tower'); l.some(k, 'neon-tower', .30, 'neon-street')
    # the Desolation, right under the Red Marsh
    l.room(33, 6, 'broken_highway'); l.room(33, 1, 'withering'); l.one(36, 4, 'farm-stand', 'cerise', 'wasteland'); l.big(25, 7, 'backrooms', 'wasteland', 'backrooms', ring=1.5); l.fill(m & (dist(33, 1) < 2.4), 'blight', 'wasteland'); l.fill(m & (dist(36, 4) < 2.2) & (dist(36, 4) > 1.4), 'metal-corn', 'wasteland'); l.way([(31, 5), (33, 6), (35, 4)], 'road', wind=.3); l.way([(28, 5), (26, 7)], 'road', wind=.3); l.way([(33, 6), (33, 2)], 'path', wind=.3)
    l.one(35, 5, 'deco-house', ground='wasteland'); l.fill(m & (noise(3, 91) > .62), 'husk', 'wasteland'); return l
def third():
    l = shell(1, 'terrace-stone', 'foundry-floor', 'gloom-street', 'desert'); g = l.g; w, c, k, m = map(l.at, range(4))
    for s, n, t, key in ((EVE, 'ever', 'terrace-stone', None), (BIN, 'dele', 'foundry-floor', 'dele_spire'), (DRA, 'drasin', 'gloom-street', 'drasin_spire'), (LOST, 'lost', 'desert', 'oasis')): l.big(*s, 'spire-' + n, t, key, ring=1.7)
    # Apiaxtlan
    l.fill(w & (dist(3, 15.5) < 4) & (dist(*EVE) > 1), 'lake'); l.room(3, 16, 'tears_lake'); l.room(7, 15, 'shore', 'terrace-stone'); l.room(7, 18, 'plaza', 'terrace-stone'); l.big(7, 21, 'city-hive', 'terrace-stone', 'city_hive', ring=1.6); l.big(10, 18, 'corrections', 'terrace-stone', 'corrections', ring=1.6); l.big(10, 14, 'pipeworks', 'terrace-stone', 'pipeworks', ring=1.6)
    ov = {'lake': 'jetty'}; l.way([(4, 17), (3, 16), (7, 15), (7, 18), (7, 20)], 'path', ov, wind=.2); l.way([(7, 18), (9, 18)], 'path', wind=.2); l.way([(7, 15), (9, 14)], 'path', wind=.2); l.way([(10, 17), (10, 16)], 'path', wind=.2); l.one(5, 14, 'dock-house'); l.one(2, 14, 'boat'); l.some(w, 'terrace-house', .34, 'terrace-stone', 1.1); l.fill(w & (noise(3, 101) > .5), 'terrace-garden', 'terrace-stone'); falls(l, 'lake', 'falls')
    # Delerath
    l.big(22, 11, 'forgeworks', 'foundry-floor', 'forgeworks', ring=1.6); l.big(14, 11, 'chemworks', 'foundry-floor', 'chemworks', ring=1.6); l.big(22, 7, 'occupation-zone', 'foundry-floor', 'goz', ring=1.6); l.room(14, 7, 'sheffield'); l.room(22, 14, 'terrace'); l.one(24, 12, 'foundry', 'steelsilk', 'foundry-floor')
    l.fill(c & (np.abs(PY - 9.4 - np.sin(X * .6) * .6) < .6) & (X < 19), 'badwater', 'foundry-floor'); l.fill(c & (np.abs(X - 17 - np.sin(PY)) < .8) & (PY > 12), 'molten', 'foundry-floor'); ov = {'molten': 'gantry', 'badwater': 'arch-bridge'}
    l.way([(20, 12), (22, 11)], 'path', ov, wind=.2); l.way([(18, 11), (15, 11)], 'path', ov, wind=.2); l.way([(14, 11), (14, 7)], 'path', ov, wind=.2); l.way([(22, 13), (22, 14)], 'path', ov, wind=.2); l.way([(22, 11), (22, 9)], 'path', ov, wind=.2)
    for x, r in ((23, 14), (21, 15), (20, 14)): l.one(x, r, 'craft-house', ground=None)
    l.some(c & (PY < 8), 'barracks', .25, 'foundry-floor', 1.2); l.some(c, 'foundry', .3, 'foundry-floor', 1.8)
    # Charnel
    l.room(32, 17, 'nameless_city'); l.big(25, 17, 'neutral-ground', 'gloom-street', 'neutral_ground', ring=1.6); l.big(30, 14, 'hellpit', 'gloom-street', 'hellpit', ring=1.6); l.one(35, 15, 'four-winds', 'four_winds', 'gloom-street'); st = '=road'; l.way([(26, 17), (28, 17), (32, 17), (34, 16)], st, wind=.2); l.way([(32, 17), (31, 16)], st, wind=.2); l.some(k, 'gothic-tower', .34, 'gloom-street'); l.some(k, 'red-lamp', .4, st, 2); g[g == st] = 'gloom-street'
    # the Skorch, behind its own ridge
    l.room(33, 4, 'shifting_sands'); l.room(33, 8, 'great_sandy_waste'); l.one(36, 9, 'nomad-camp', 'chorus', 'desert'); l.big(35, 1, 'godgraves', 'desert', 'godgraves', ring=1.6); l.one(28, 1, 'blank-memorial', 'blank_memorial', 'sandstone'); l.way([(31, 5), (33, 4), (33, 8), (35, 9)], 'track', wind=.2); l.way([(33, 4), (35, 3)], 'track', wind=.2); l.way([(33, 4), (30, 3), (28, 2)], 'track', wind=.2)
    ridge = (l.g != '') & (np.abs(dist(30, 5) - 6.6) < .9) & (X < 29) & (X > 24) & (l.part != 0); l.fill(ridge, 'mountain-range', 'desert foundry-floor foundry barracks gloom-street gothic-tower'); l.fill(m & (noise(3, 111) > .7), 'dune-hills', 'desert'); l.one(36, 6, 'gigapede', ground='desert'); falls(l, 'molten', 'molten-falls'); falls(l, 'badwater', 'badwater-falls'); return l
def depths():
    l = Level(0); g = l.g; l.plate(18.5, 10.5, 7.4, 5, 'lab-floor', 3, .1)
    l.big(*BIN, 'midnight-sun', 'lab-floor', 'midnight_sun', ring=2.2); l.big(23, 8, 'siphon-complex', 'lab-floor', 'siphon_complex', ring=1.6); l.big(14, 8, 'research-centre', 'lab-floor', 'research_centre', ring=1.6); l.one(13, 11, 'fractal-foundation', 'fractal', 'lab-floor'); l.big(23, 12, 'siphon-coil', 'plating', ring=1.6)
    l.way([(20, 11), (22, 9)], 'catwalk', wind=.2); l.way([(22, 8), (18, 7), (15, 8)], 'catwalk', wind=.2); l.way([(14, 10), (13, 11)], 'catwalk', wind=.2); l.some(g == 'lab-floor', 'laboratory', .3, 'lab-floor', 1.8)
    ground = g != ''; near_ = np.min([dist(x, r) for r, x in np.argwhere(ground).tolist()], axis=0); g[~ground & (near_ < 1.9) & (PY > 7) & (shell(1, *'abcd').g != '')] = 'cavern-wall'; return l
def rle(row):
    out = ''; i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        out += (str(j - i) if j - i > 1 else '') + row[i]; i = j
    return out
LET = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def build():
    ls = [depths(), third(), second(), outer(), gap()]; ys_ = [b - a // 2 for l in ls for b, a in np.argwhere(l.g != '').tolist()]; low, top = min(ys_), max(ys_); out = []
    for lo, l, ts in zip(ls[1:], ls[2:4], (('park', 'old-street', 'neon-street', 'wasteland'), ('grass', 'forest', 'rock', 'red-grass'))):         # a Shell covers the one below it
        for b, a in np.argwhere((lo.g != '') & (l.g == '')).tolist(): l.g[b, a] = ts[l.part[b, a]]
    for l in ls:
        for b, a in np.argwhere(l.g != '').tolist():         # a single place that hangs on nothing is a crumb
            if not l.kept[b, a] and all(l.g[n[1], n[0]] == '' for n in around(a, b)): l.g[b, a] = ''
        types = sorted(set(l.g[l.g != ''])); key = dict(zip(types, LET)); rows = [rle(''.join(key.get(l.g[y + x // 2, x], '.') if 0 <= y + x // 2 < H else '.' for x in range(W))) for y in range(top, low - 1, -1)]
        out.append(dict(z=l.z, rows=' '.join(f'{v}:{k}' for k, v in key.items()) + '|' + '/'.join(rows), top=top, grid=[[str(t) or 'none' for t in r] for r in l.g], sites=[[c[0], c[1] - c[0] // 2, k] for k, c in l.sites.items()]))
    return out
if __name__ == '__main__':
    out = build(); json.dump(out, open('land.json', 'w')); keys = [k for o in out for *_, k in o['sites']]; assert len(keys) == len(set(keys)), 'twice'
    for o in out: print(o['z'], 'painted', sum(t != 'none' for r in o['grid'] for t in r))
    for o, up in zip(out[1:], out[2:-1]):         # every room of the lower Shells has a Plate overhead
        for x, y, k in o['sites']:
            if up['grid'][y + x // 2][x] == 'none': print('no Plate over', k)
