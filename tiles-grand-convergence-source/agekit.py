"""What the five ages share: the Gnomon, the great sundial that stands in every one of them, and the parts of a set's description."""
from finer import *   # first, so that the brushes below are the finer ones
from skykit import *
from finer import *
import yaml
from ground import grounded

def gnomon(stone='c8bca8', face='e4dac4', glyph='d8a848', dial='b4a894', *, big=True, worn=0, extra=(), ivy=None, broken=0, seed=1, ring=True, light=1.15):
    """A blade of stone on a round dial: the low end to the west, the high edge to the east."""
    k = 1. if big else .46; r = 43 * k; cy = -r * .70; D, B, F = Mat(dial, speck(.06)), Mat(stone, brick(9 * k + 3, 7 * k + 2, .5), light=light), Mat(face, speck(.05), light=light); GL = Mat(glyph, light=1.35); a = []
    a += [prism(0, cy, r, 0, 4 * k + 1, D, 26), prism(0, cy, r * .86, 4 * k + 1, 7 * k + 1.5, F, 26, topm=F.with_(cobbled(4.6 if big else 3))), prism(0, cy, r * .70, 7 * k + 1.5, 9 * k + 2, D, 26, topm=D.with_(dialface(0, cy, r * .70, GL, 12 if big else 6)))]
    z = 9 * k + 2
    if ring:
        for i in range(12):
            t = i * np.pi / 6 + .001; x, y = r * .78 * math.cos(t), cy + r * .78 * math.sin(t); a.append(prism(x, y, 2.6 * k + .5, 7 * k + 1.5, 7 * k + 3 + (5 * k if i % 3 == 0 else 1.5 * k), GL if i % 3 == 0 else B, 7))
    L, H, T = 62 * k, 88 * k, 9 * k; x0, x1 = -L * .52, L * .48
    def blade(cx, t, top, mat, faces=None, z0=z, lift=0):   # a right triangle standing along x
        n = (-(top), 0, (x1 - x0)); return Hull([((1, 0, 0), x1 + cx), ((0, 1, 0), cy + t / 2), ((0, -1, 0), -cy + t / 2), ((0, 0, -1), -z0), (n, -top * (x0 + cx) + (x1 - x0) * (z0))], mat, faces)
    if broken:
        b = blade(0, T, H, B, {4: F}); b.p.append((np.array([.30, 0, .954]), broken * H)); a.append(b)
    else: a.append(blade(0, T, H, B, {4: F}))
    a.append(blade(-.5, T + 2.4 * k, H * .30, F))
    # the bright edge the shadow is read from, and marks up the south face
    e = (H / (x1 - x0)); top_ = lambda x: z + (x - x0) * e
    hi = x1 if not broken else x0 + (x1 - x0) * min(1, broken * .80)
    a.append(beam((x0 + 3 * k, cy + T / 2 + .2, top_(x0 + 3 * k) - 2 * k), (hi - 1, cy + T / 2 + .2, top_(hi - 1) - 2 * k), 2.2 * k + .5, GL))
    for i, x in enumerate(np.linspace(x0 + L * .42, x1 - 7 * k, 4)):
        if x < hi - 3: zz = z + (x - x0) * e * .62; a.append(prism(x, cy + T / 2 - 1.2, 1.9 * k + .7, zz, zz + 4 * k + 1, GL, 8)) if big else None
    if ivy:
        g = np.random.default_rng(seed)
        for i in range(int(34 * k)):
            x = g.uniform(x0 + 6, x1 - 1); zz = z + g.random() ** 1.8 * (x - x0) * e * .75; a.append(Ball((x, cy + T / 2 + .5, zz), (g.uniform(2, 5) * k + .8, 1.8, g.uniform(2, 4.4) * k + .8), ivy))
    a += list(extra)
    return cut5(draw(int(2 * r) + 8, int(H + 40 * k), a, seed))
def cut5(a):
    ys = np.where((a[..., 3] > 127).any(1))[0]; xs = np.where((a[..., 3] > 127).any(0))[0]; m = min(xs[0], a.shape[1] - 1 - xs[-1]) // 2 * 2; return a[ys[0]:ys[-1] + 1, m:a.shape[1] - m]

def lone(id_, types, big, small=None, on='grass', category='buildings', tags='', light=None, more='', small_light=None, both=''):
    """A landmark: one large picture over four places in a square, and a small one on a single place."""
    b = c(big, landmark=True, shadow='cast', **({'light': light} if light else {}), **({'x': 0} if 0 else {}))
    cov = [b] + ([c(small, shadow='cast', **({'light': small_light or light} if light else {}))] if small else [])
    if more: cov[0] = cov[0].rstrip()[:-1].rstrip() + ', ' + more + ' }'
    return ground(id_, types, on=on, category=category, tags=tags, cover=cov)
def road(s, name, colour, rim, seed, w=32): s.add(name, dirt(colour, seed, w, 22, contrast=(.66, 1.1))); s.add(name + '-rim', edge([rim], seed + 1))
def lane(s, made, base, rim, seed):
    """The way over paving: smaller, lighter stones of the same kind."""
    s.add('lane', made(base, seed, 32, cell=8)); s.add('lane-rim', edge([rim], ragged=0))
def plank(s, name, colour, rim, every=5, lo=0, hi=3):
    b = np.zeros((32, 32, 3)); R = ramp(colour, 6)
    for x in range(32): b[:, x] = R[lo if x % every == 0 else hi + (x // every) % 2]
    s.add(name, b); s.add(name + '-rim', edge([rim], ragged=0))

NAMES = r'(file|tiles|deep|bank|cliff|rim|rim_shade|foam|colours): ([a-z][\w-]*)(?=[,\s}])'
def described(out, sid, text):
    """A set's part of package.yaml: whole paths, feet on the lowest line, and the depth pictures that are used."""
    import re, os
    text = re.sub(NAMES, lambda k: f'{k[1]}: tiles/{sid}/{k[2]}.png', '\n'.join(('  - ' if i == 0 else '    ') + l if l else l for i, l in enumerate(text.strip('\n').split('\n'))))
    text = grounded(text, out, sid); d = f'{out}/tiles/{sid}'
    for f in sorted(os.listdir(d)):
        if not f.endswith('-depth.png'): continue
        b = f[:-10]; head, _, tail = text.partition('\n    sky:'); used = f'file: tiles/{sid}/{b}.png' in head
        if not used or not os.path.exists(f'{d}/{b}.png') or re.search(rf'file: tiles/{sid}/{b}\.png[^\n]*?float:', head): os.remove(f'{d}/{f}'); continue
        p, q = Image.open(f'{d}/{b}.png'), Image.open(f'{d}/{f}')
        if p.size != q.size:
            m = re.search(rf'\{{ file: tiles/{sid}/{b}\.png[^\n]*?\}}', head)[0]; k = int(re.search(r'frames: (\d+)', m)[1]) if 'frames' in m else 1; h, H = p.height // k, q.height // k; n = Image.new('L', p.size)
            for r in range(k): n.paste(q.crop((0, r * H, q.width, r * H + h)), (0, r * h))
            n.save(f'{d}/{f}')
        text = head.replace(f'file: tiles/{sid}/{b}.png', f'file: tiles/{sid}/{b}.png, depth: tiles/{sid}/{f}') + ('\n    sky:' + tail if tail else '')
    return text.rstrip() + '\n'
class Above2:
    """The part of a ball over a height."""
    def __init__(s, of, z): s.of, s.z, s.mat, s.faces = of, z, of.mat, {}
    def hit(s, sx, sy): z, n, at = s.of.hit(sx, sy); return np.where(z >= s.z, z, -1e9), n, at
    def shades(s, x, y, z): return s.of.shades(x, y, z)
