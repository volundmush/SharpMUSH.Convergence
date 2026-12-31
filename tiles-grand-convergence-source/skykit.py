"""What the sky sets share: open sky, banks of cloud, and land that hangs in the air."""
from nature import *

def mist(w, h, sx, sy, seed):
    """Smooth noise longer one way than the other, that repeats."""
    r = np.random.default_rng(seed); n = r.random((h // sy, w // sx)); y, x = np.mgrid[0:h, 0:w]; y, x = y / sy, x / sx; fx, fy = x % 1, y % 1; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    i, j = x.astype(int) % n.shape[1], y.astype(int) % n.shape[0]; k, l = (i + 1) % n.shape[1], (j + 1) % n.shape[0]
    return (n[j, i] * (1 - fx) + n[j, k] * fx) * (1 - fy) + (n[l, i] * (1 - fx) + n[l, k] * fx) * fy
def rank(a): return np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size
def soft(n, seed, big=64): return rank(mist(n, n, big, big // 2, seed) + .5 * mist(n, n, big // 2, big // 4, seed + 1) + .25 * mist(n, n, big // 4, big // 8, seed + 2))
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.
def air(cols, seed, n=256, frames=4, far=None, puffs=9, land=None, haze=.62):
    """Open sky seen from above: colours that melt into one another, a haze, and small flat-bottomed clouds far below that breathe over the frames."""
    C = np.array([hx(c) for c in cols]); y, x = np.mgrid[0:n, 0:n]; B = np.tile(BAYER, (n // 4, n // 4)); base = soft(n, seed) * (len(C) - 1); a0 = land.copy() if land is not None else C[np.clip(np.floor(base + B), 0, len(C) - 1).astype(int)]; F = [hx(f) for f in far] if far else None
    if F is None: return np.concatenate([a0] * frames)
    r = np.random.default_rng(seed + 5); hz = soft(n, seed + 9, 32); m = (hz - haze) / (1 - haze) * 1.5 > B + .12; a0[m] = F[0]; out = []
    spots_ = []; tries = 0
    while len(spots_) < puffs and tries < 4000:
        tries += 1; px, py, s = r.integers(n), r.integers(n), r.uniform(.6, 1.35)
        if all(np.hypot((px - q + n / 2) % n - n / 2, ((py - w + n / 2) % n - n / 2) * 1.6) > 46 for q, w, _, _ in spots_): spots_.append((px, py, s, int(r.integers(9999))))
    for f in range(frames):
        t = 2 * np.pi * f / frames; a = a0.copy()
        for px, py, s, sd in spots_:
            g = np.random.default_rng(sd); dx, dy = (x - px + n / 2) % n - n / 2, (y - py + n / 2) % n - n / 2; best = np.full((n, n), -9.)
            for i in range(9):
                u = g.uniform(-1, 1); br = (3 + 6.5 * (1 - abs(u) ** 1.5) * g.uniform(.6, 1)) * s * (1 + .05 * math.sin(t + i)); bx = u * 19 * s; by = -br * g.uniform(.25, .75); d = np.hypot(dx - bx, (dy - by) * 1.15) / br; on = (d < 1) & (dy < 2); v = ((dx - bx) * LUM[0] + (dy - by) * LUM[1]) / br; best = np.where(on & (v > best), v, best)
            on = best > -9; a[on & (best < 0)] = F[1]; a[on & (best >= 0)] = F[2]
        out.append(a)
    return np.concatenate(out)
LUM = np.array([-.55, -.83])
def billow(ramp_, seed, n=128, count=150, r0=7, r1=17, low=1.2, span=5.2):
    """The top of a bank of cloud: puffs one before another, each light above and dim below."""
    r = np.random.default_rng(seed); a = np.full((n, n), 2.6); y, x = np.mgrid[0:n, 0:n]
    for py, px, pr in sorted((r.uniform(0, n), r.uniform(0, n), r.uniform(r0, r1)) for _ in range(count)) * 2:
        dx, dy = (x - px + n / 2) % n - n / 2, (y - py + n / 2) % n - n / 2; d = np.hypot(dx, dy * 1.25) / pr; m = (d < 1) & (dy < pr * .5); up = (dx * LUM[0] + dy * 1.25 * LUM[1]) / pr
        fade = np.clip((dy / pr + .1) * 1.6, 0, 1); v = low + (up * .5 + .5) * span; dith = ((x + y) % 2) * .35; keep = m & (fade + dith * .8 < .75); a[keep] = (v + dith)[keep]
    return shade(np.clip(a, 0, len(ramp_) - 1), ramp_)
def underside(ramp_, seed, wide=128, h=18):
    """The lower edge of a bank of cloud, in lobes."""
    r = np.random.default_rng(seed); a = np.zeros((h, wide, 4)); y, x = np.mgrid[0:h, 0:wide]; best = np.full((h, wide), -1.)
    for i in range(22):
        px, pr = i * wide / 22 + r.uniform(-2, 2), r.uniform(5, h * .62); py = r.uniform(-1, h - pr - 1); dx = (x - px + wide / 2) % wide - wide / 2; d = np.hypot(dx, (y - py) * 1.1) / pr; m = d < 1; v = 2.6 - (y / h) * 2.6 + (dx * LUM[0] + (y - py) * LUM[1]) / pr * 1.1; up = m & (v > best); best[up] = np.maximum(v[up], 0)
    on = best >= 0; on[:3] = True; best[:3] = np.maximum(best[:3], 2.6); a[on, :3] = shade(np.clip(best, 0, len(ramp_) - 1), ramp_)[on]; a[on, 3] = 255; return a
def hanging(rock_, lip, seed, wide=128, h=32, least=13, soil=None, vines=None, dangle=.5):
    """The rock under the edge of land that floats: a lip of turf, soil, then rock that ends in points. Rows run down from the edge."""
    R = ramp(rock_, 7, .30, 1.12); r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:wide]; end = np.full(wide, float(least)); face_ = np.zeros(wide)
    at = 0; k = 0
    while at < wide:
        w = int(r.integers(9, 21)); w = wide - at if wide - at - w < 8 else w; tip = r.uniform(least + 5, h) ; c = at + w * r.uniform(.35, .65); u = np.arange(at, at + w); e = tip - np.abs(u - c) / (w / 2) * r.uniform(9, 14); end[u % wide] = np.maximum(end[u % wide] - 3, e); face_[u % wide] = np.where(u < c, 1.1, -.7) + r.uniform(-.4, .4); at += w
    v = 3.1 + face_[None] - (y / h) * 2.2 + (noise(wide, h, 4, seed + 1) - .5) * 1.9; v[(noise(wide, h, 8, seed + 2) > .74)] -= .9; a = np.dstack([shade(np.clip(v, 0, 6), R), (y < end[None]) * 255.])
    e = (y < end[None]) & (y >= end[None] - 1.2); a[e, :3] = R[0]
    if soil: S_ = ramp(soil, 7, .4, 1.1); d = 6 + noise(wide, 4, 8, seed + 3)[0] * 4; m = y < d[None]; a[m, :3] = shade(np.clip(3.6 + (noise(wide, h, 2, seed + 4) - .5) * 3 - y * .25, 0, 6), S_)[m]
    if lip: L = ramp(lip, 7, .45, 1.2); d = 2 + noise(wide, 4, 4, seed + 5)[0] * 4; m = y < d[None]; a[m, :3] = shade(np.clip(4.6 - y * .9 + r.random((h, wide)), 0, 6), L)[m]
    if vines:
        V = ramp(vines, 7, .4, 1.25)
        for _ in range(int(wide * .16 * dangle * 2)):
            vx, l = r.integers(wide), r.integers(8, h - 2)
            for q in range(l): a[q, (vx + (q // 5 + vx) % 2) % wide] = (*V[3 + (q % 3 == 0) * 2 - (q > l * .7)], 255); 
    return a
def fall(water_, seed, wide=64, h=32):
    """Water that runs over the edge of the land and comes apart in the air."""
    R = ramp(water_, 7, .7, 1.45); r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:wide]; s = noise(wide, 4, 2, seed)[0]; v = 3 + (s[None] - .5) * 4 + (y < 2) * 2 + (((y + (s * 40).astype(int)[None]) % 9) < 2) * 1.2; end = h * (.62 + .38 * noise(wide, 4, 4, seed + 1)[0]); on = (y < end[None]) & ~((y > end[None] * .6) & (r.random((h, wide)) < (y / h - .35) * .9)); return np.dstack([shade(np.clip(v, 0, 6), R), on * 255.])
PUFF = lambda c, **k: Mat(c, None, **{**dict(n=7, dark=.60, light=1.05, shift=.02), **k})
def cumulus(m, i, w=60, h=40, foot=1, amount=1.):
    """A heap of cloud standing by itself."""
    r = np.random.default_rng(i * 7 + 3); s = []
    for k in range(int(13 * amount)):
        t = r.uniform(-1, 1); q = (1 - abs(t) ** 1.6) ; rr = (4 + 8 * q * r.uniform(.6, 1)) * w / 60; z = r.uniform(.0, .62) * q * h * .72 + rr * .55; s.append(Ball((t * w * .36, -8 + r.uniform(-5, 4), z), (rr, rr * .8, rr * .86), m))
    p = draw(w, h, s, i, outline=False, foot=foot, amb=.52)
    for _ in range(3):   # no dark seams where one ball meets the next
        c = p[..., :3].copy(); on = p[..., 3] > 127
        for y, x in zip(*np.where(on)):
            q = [c[y, k] for k in range(max(0, x - 2), min(w, x + 3)) if on[y, k]]; m = np.median(np.array(q), 0)
            if m.sum() - c[y, x].sum() > 24: p[y, x, :3] = m
    return p
def soften(p, ramp_):
    """The lines round a cloud drawn in its own dim shade instead of a dark one."""
    return p
def clouds(s, light, seed, dim=None, bank=.62, puff=None, thin=None):
    R = ramp(light, 7, bank, 1.04, .02) if dim is None else np.array([hx(dim) + (hx(light) - hx(dim)) * t for t in (0, .22, .42, .6, .76, .9, 1.)]); s.add('cloud', billow(R, seed)); s.add('cloud-under', underside(R, seed + 1)); s.add('cloud-rim', edge(['%02x%02x%02x' % tuple(int(min(255, v)) for v in R[6]), '%02x%02x%02x' % tuple(int(min(255, v)) for v in R[5])], seed + 2, ragged=1)); m = Mat(R, None); s.add('puffs', sheet([cumulus(m, i, *( (62, 40), (52, 34), (70, 44))[i]) for i in range(3)])); s.add('wisps', sheet([cumulus(m, 5 + i, 40, 22, amount=.7) for i in range(3)])); return R
def isle(top, lip, rock_, *parts, seed=1, T=50, r=42, parts_small=None):
    """An island in the air for four places together: grass above, rock hanging under it, and pictures stood on it at (x, how far back)."""
    ROCK, LIP, TOP = Mat(rock_, speck(.08)), Mat(lip, speck(.15)), top
    big = draw(2 * r + 10, T + 60, [_collar(0, -.55 * r, r, r * .66, .53, T - 19, T - 4, seed + 8, ROCK), _root(0, -.55 * r, r * .58, .56, -3, T - 16, seed, ROCK, 7), _root(-r * .4, -.52 * r, r * .27, .7, 12, T - 18, seed + 1, ROCK, 8), _root(r * .4, -.52 * r, r * .27, .7, 6, T - 18, seed + 2, ROCK, 8), _turf(0, -.55 * r, r + 1, .52, T - 5, T, seed + 3, LIP, TOP)], 1, foot=2); return _cut(_stand(big, *[(p, x, 2 + b, T) for p, x, b in parts]))
def islet(top, lip, rock_, *parts, seed=2, T=29, r=20):
    ROCK, LIP = Mat(rock_, speck(.08)), Mat(lip, speck(.15)); sm = draw(2 * r + 8, 60, [_collar(0, -.65 * r, r - .5, r * .6, .57, T - 13, T - 3, seed + 2, ROCK, 11), _root(0, -.65 * r, r * .65, .57, 0, T - 11, seed, ROCK, 7), _turf(0, -.65 * r, r, .56, T - 4, T, seed + 6, LIP, top, 12)], 2, foot=2); return _cut(_stand(sm, *[(p, x, 2 + b, T) for p, x, b in parts]))
def _root(cx, cy, r, sq, z0, z1, seed, mat, k=9):
    g = np.random.default_rng(seed); p = [((0, 0, 1), z1)]; h = z1 - z0
    for i in range(k): t = 2 * math.pi * (i + g.uniform(-.3, .3)) / k; w = r * g.uniform(.86, 1.); n = (math.cos(t) * h, math.sin(t) * h / sq, -w * g.uniform(.72, 1.)); p.append((n, w * h + n[2] * z1))
    return Hull(moved(p, cx, cy), mat)
def _turf(cx, cy, r, sq, z0, z1, seed, lip, top, k=15):
    g = np.random.default_rng(seed); p = [((0, 0, 1), z1), ((0, 0, -1), -z0)]
    for i in range(k): t = 2 * math.pi * (i + g.uniform(-.25, .25)) / k; p.append(((math.cos(t), math.sin(t) / sq, 0), r * g.uniform(.93, 1.04)))
    return Hull(moved(p, cx, cy), lip, {0: top})
def _collar(cx, cy, r, r1, sq, z0, z1, seed, mat, k=13):
    g = np.random.default_rng(seed); p = [((0, 0, 1), z1), ((0, 0, -1), -z0)]; h = z1 - z0
    for i in range(k): t = 2 * math.pi * (i + g.uniform(-.25, .25)) / k; w = r * g.uniform(.95, 1.); q = w * r1 / r; n = (math.cos(t) * h, math.sin(t) * h / sq, -(w - q)); p.append((n, w * h + n[2] * z1))
    return Hull(moved(p, cx, cy), mat)
def _stand(big, *parts):
    h = max([big.shape[0]] + [p.shape[0] + b + z for p, x, b, z in parts]); out = np.zeros((h, big.shape[1], 5)); out[h - big.shape[0]:] = big
    for p, x, b, z in sorted(parts, key=lambda q: -q[2]):
        p = deep5(p); p = p[:np.where((p[..., 3] > 127).any(1))[0][-1] + 1]; ph, pw = p.shape[:2]; x0, y0 = int(big.shape[1] // 2 + x - pw // 2), h - b - z - ph; m = p[..., 3] > 127; q = p.copy(); q[..., 4] = b
        for dx in range(-pw // 4, pw // 4 + 1):
            for dy in range(-2, 2):
                if (dx / (pw / 4 + .5)) ** 2 + (dy / 2.2) ** 2 < 1:
                    c = out[min(h - 1, h - b - z - 1 - dy), min(out.shape[1] - 1, max(0, big.shape[1] // 2 + x + dx))]
                    if c[3] > 127: c[:3] *= .72
        a, b_ = max(0, x0), min(out.shape[1], x0 + pw); out[y0:y0 + ph, a:b_][m[:, a - x0:b_ - x0]] = q[:, a - x0:b_ - x0][m[:, a - x0:b_ - x0]]
    return out
def _cut(a): ys = np.where((a[..., 3] > 127).any(1))[0]; xs = np.where((a[..., 3] > 127).any(0))[0]; m = min(xs[0], a.shape[1] - 1 - xs[-1]) // 2 * 2; return a[ys[0]:ys[-1] + 1, m:a.shape[1] - m]
cut = _cut
def trim(cells):
    """Pictures of one size cut to what they hold, foot on the last row; all stay in step."""
    a = np.concatenate([c[..., 3:4] for c in cells], 2).max(-1) > 127; ys = np.where(a.any(1))[0]; xs = np.where(a.any(0))[0]; m = min(xs[0], a.shape[1] - 1 - xs[-1]) // 2 * 2; return [c[ys[0]:ys[-1] + 1, m:a.shape[1] - m] for c in cells]
AIR = 'sky, air, void, water, sea, ocean'
def heavens(cloud='cloud, clouds, fog, mist', puffs=.14, more=''):
    """The two lowest grounds of a sky set."""
    return f"""  - {{ id: sky, types: [{AIR}], category: ground, tags: [air, danger], tiles: sky, texture: true, frames: 4, liquid: true }}
  - id: cloud
    types: [{cloud}]
    category: ground
    tags: [air]
    tiles: cloud
    texture: true
    bank: cloud-under
    rim: cloud-rim
    cover:
      - {{ file: puffs, category: objects, tags: [clouds], variants: 3, chance: {puffs}, stray: 8, soft: 20 }}
      - {{ file: wisps, category: objects, tags: [clouds], variants: 3, chance: 0.2, stray: 10, soft: 20 }}
{more}"""
def ground(id_, types, tiles=None, category='ground', tags='', bank='hang', cliff=None, rim=None, cover='', straight=False, rim_shade=None, on=None, patch=None, frames=None, scatter=(), overlay=None, worn=False, diagonal=False, edges=None, joins=None, liquid=False):
    b = f'types: [{types}], category: {category}' + (f', tags: [{tags}]' if tags else '')
    if on: b += f', on: {on}'
    else: b += f', tiles: {tiles or id_}, texture: true' + (f', frames: {frames}' if frames else '') + (', straight: true' if straight else '') + ''.join(f', {k}: {v}' for k, v in (('bank', bank), ('cliff', cliff), ('rim', rim), ('rim_shade', rim_shade)) if v)
    if patch: b += f', patch: {patch}'
    if liquid: b += ', liquid: true'
    if diagonal: b += ', diagonal: true'
    if worn: b += ', worn: true'
    if joins: b += f', joins: [{joins}]'
    if edges: b += f', edges: {edges}'
    if overlay: b += f', overlay: {overlay}'
    if scatter: b += ', scatter: [ ' + ', '.join(scatter) + ' ]'
    if isinstance(cover, str): cover = [cover] if cover else []
    return f'  - {{ id: {id_}, {b}' + (', cover: [ ' + ', '.join(cover) + ' ]' if cover else '') + ' }\n'
def c(file, **k): return '{ file: ' + file + ''.join(f', {a}: {str(v).lower() if isinstance(v, bool) else v}' for a, v in k.items()) + ' }'
def fade(strip, start=.45, end=1.):
    """A strip that comes apart towards its lower end, as if haze closed over it."""
    h, w = strip.shape[:2]; y = np.arange(h)[:, None] / (h - 1); B = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]; a = strip.copy(); a[(y - start) / (end - start) > B + .04, 3] = 0; return a
def facade(wall, glass_, lip, seed, wide=128, h=32, px=8, pz=8, haze=None):
    """The front of a tall building going down from its roof: a parapet, then rows of windows."""
    R, L = ramp(wall, 7, .4, 1.15), ramp(lip, 7, .5, 1.15); r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:wide]; b = (x // 32) % 4; v = 3.6 + np.array([.5, -.5, .1, -.9])[b] - (x % 32 == 0) * 1.6; a = shade(v, R); lit = r.random((h // pz + 2, wide // px + 1)) < .4
    m = (y > 5) & ((y - 6) % pz < pz - 3) & (x % px > 1) & (x % px < px - 1); q = lit[(y - 6) // pz, x // px]; G0 = [hx(g) for g in glass_]; a[m & ~q] = G0[0]; a[m & q] = G0[1]; a[m & (x % px == 2) & ((y - 6) % pz == 0)] = G0[2]
    a[:4] = shade(np.where(y < 1, 6, 4.2 - y * .5), L)[:4]
    if haze is not None: H = hx(haze); k = np.clip((y / h - .3) * 1.1, 0, .7); k = np.floor(k * 4 + np.tile(BAYER, (h // 4 + 1, wide // 4 + 1))[:h, :wide] * .9) / 4; a = a * (1 - k[..., None]) + H * k[..., None]
    return np.dstack([a, np.full((h, wide), 255.)])
def lean(w, h, parts, seed=1, **k): return cut(draw(w, h, parts, seed, **k))
def standing(p, haze, start=.55):
    """A tall thing whose lower part is lost in cloud."""
    a = deep5(p).copy(); h, w = a.shape[:2]; y = np.arange(h)[:, None] / h; B = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]; k = np.clip((y - start) / (1 - start), 0, 1); a[..., :3] = a[..., :3] * (1 - k[..., None] * .6) + hx(haze) * k[..., None] * .6; a[(k > B + .1), 3] = 0; return a
def column(i, ramp_, w=80, h=104, anvil=True):
    """A cloud that towers: a heap of small puffs, wide at its foot, and spread out where it stops rising."""
    r = np.random.default_rng(i + 40); a = []; m = Mat(ramp_, None); H = h * .74
    for k in range(120):
        t = r.uniform(0, 1); half = (.46 - .24 * math.sin(min(1, t * 1.25) * 1.6)) * w * .8 + (max(0, t - .74) * 1.0 * w * .5 if anvil else 0); u = r.uniform(-1, 1); q = r.uniform(4.5, 8.5) * (1.15 - .3 * t) * (1.3 if abs(u) < .5 else 1); a.append(Ball((u * (half - q * .6) + 3 * math.sin(t * 5 + i), -13 + 8 * math.sqrt(1 - u * u) + r.uniform(-2, 1), q * .6 + t * H), (q, q * .85, q * .82), m))
    p = draw(w, h, a, i, outline=False, amb=.34); return p
