"""Draws the pictures of the Convergence theme into ../theme-convergence/images and its logo.

    python3 draw.py

blocks-*.svg   the page's tile of stacked blocks: hexagons split into three faces
planet-*.svg   Grand Convergence: three shells of hexagonal plates turned on different axes, with five Spires through them
stack-*.svg    a pile of the same blocks, for the foot of the section sidebar
"""
import math
import random
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / 'theme-convergence'
IMAGES = PACKAGE / 'images'

DAY = dict(
    top='#f3e5ca', left='#ebd8b2', right='#f7edd9', seam='#e4cda0', lit='#fffaf0',
    plate=('#7a4a2c', '#f6e7cb'), inner=('#5a1a12', '#d99a62'), core=('#3a0404', '#a8412a'),
    back='#4a0c0a', edge='#2c0202', spire=('#2c0202', '#c98f5c', '#fbeed6'), beam='#ff9fc4')
NIGHT = dict(
    top='#091520', left='#0f2233', right='#132c42', seam='#07111a', lit='#1f4a6c',
    plate=('#0b3a5e', '#a9dbf7'), inner=('#05263f', '#3f93c6'), core=('#041a2c', '#1c608f'),
    back='#04182a', edge='#020c16', spire=('#03101c', '#3b7fae', '#d9f0fd'), beam='#ff8fd0')

W, H = 144, 249          # the tile: two columns by two rows of hexagons of side 83 (144 / sqrt 3)
SIDE = H / 3


def n(value):
    return f'{value:.1f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(value) < 0.05 else f'{value:.1f}'.rstrip('0').rstrip('.')


def path(points):
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in points) + 'Z'


def write(name, width, height, body, folder=IMAGES):
    (folder / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n{body}\n</svg>\n')


def hexagons():
    """The centre of every hexagon that touches the tile, with its place in the pattern (column, row)."""
    for row in range(-1, 4):
        for column in range(-1, 3):
            yield (column * W + (W / 2 if row % 2 else 0), row * SIDE * 1.5, column % 1, row % 2)


def faces(x, y):
    half, s = W / 2, SIDE
    top = [(x, y - s), (x + half, y - s / 2), (x, y), (x - half, y - s / 2)]
    left = [(x - half, y - s / 2), (x, y), (x, y + s), (x - half, y + s / 2)]
    right = [(x + half, y - s / 2), (x, y), (x, y + s), (x + half, y + s / 2)]
    return top, left, right


def shrink(points, by):
    cx, cy = sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)
    return [(cx + (x - cx) * by, cy + (y - cy) * by) for x, y in points]


def blocks(name, c):
    out = [f'<rect width="{W}" height="{H}" fill="{c["seam"]}"/>']
    for x, y, _, _ in hexagons():
        for points, colour in zip(faces(x, y), (c['top'], c['left'], c['right'])):
            out.append(f'<path d="{path(shrink(points, 0.975))}" fill="{colour}"/>')
    write(name, W, H, '\n'.join(out))


# ---- the planet ----

def norm(v):
    length = math.sqrt(sum(a * a for a in v))
    return tuple(a / length for a in v)


def turn(v, ax, ay, az):
    x, y, z = v
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x, y, z


def plates(levels):
    """The faces of a ball of hexagons (with the twelve pentagons no such ball can do without)."""
    g = (1 + math.sqrt(5)) / 2
    points = [norm(p) for p in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g),
                                (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    tri = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
           (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(levels):
        middle, new = {}, []

        def between(a, b):
            key = (min(a, b), max(a, b))
            if key not in middle:
                points.append(norm(tuple((p + q) / 2 for p, q in zip(points[a], points[b]))))
                middle[key] = len(points) - 1
            return middle[key]

        for a, b, c in tri:
            ab, bc, ca = between(a, b), between(b, c), between(c, a)
            new += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        tri = new
    around = {i: [] for i in range(len(points))}
    for t in tri:
        centre = norm(tuple(sum(points[i][k] for i in t) / 3 for k in range(3)))
        for i in t:
            around[i].append(centre)
    for i, corners in around.items():
        c = points[i]
        u = norm(tuple(a - b * sum(p * q for p, q in zip(corners[0], c)) for a, b in zip(corners[0], c)))
        v = (c[1] * u[2] - c[2] * u[1], c[2] * u[0] - c[0] * u[2], c[0] * u[1] - c[1] * u[0])
        corners.sort(key=lambda p: math.atan2(sum(a * b for a, b in zip(p, v)), sum(a * b for a, b in zip(p, u))))
        yield c, corners


def mix(a, b, t):
    t = max(0, min(1, t))
    a, b = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return '#' + ''.join(f'{round(p + (q - p) * t):02x}' for p, q in zip(a, b))


LIGHT = norm((-0.55, -0.65, 0.6))
CENTRE, RADIUS = 200, 122
SPIRES = [norm(v) for v in [(-0.38, -0.88, 0.30), (0.62, -0.70, 0.12), (0.93, 0.16, 0.25), (-0.86, 0.10, 0.45), (0.18, 0.93, 0.30)]]


def at(v, r=1.0):
    return CENTRE + v[0] * r * RADIUS, CENTRE + v[1] * r * RADIUS


def shell(levels, radius, tilt, gone, seed, colours, thick, front=True, back=None):
    rng, out = random.Random(seed), []
    for centre, corners in plates(levels):
        missing = rng.random() < gone
        c = turn(centre, *tilt)
        near_spire = any(abs(sum(a * b for a, b in zip(c, s))) > 0.965 for s in SPIRES)
        if missing and not near_spire:
            continue
        if (c[2] > 0.02) != front:
            continue
        ring = [turn(p, *tilt) for p in corners]
        outer = [at(tuple(m + (p - m) * 0.9 for p, m in zip(q, c)), radius) for q in ring]
        if not front:
            out.append(f'<path d="{path(outer)}" fill="{back}"/>')
            continue
        light = 0.5 + 0.5 * sum(a * b for a, b in zip(c, LIGHT))
        under = [at(tuple(m + (p - m) * 0.9 for p, m in zip(q, c)), radius - thick) for q in ring]
        out.append((c[2], f'<path d="{path(under)}" fill="{mix(colours[0], colours[1], light * 0.35)}"/>'
                          f'<path d="{path(outer)}" fill="{mix(colours[0], colours[1], light ** 1.5 * 1.15)}"/>'))
    return out if not front else [o for _, o in sorted(out)]


def spire(direction, start, end, base, c, tip=True):
    (x0, y0), (x1, y1) = at(direction, start), at(direction, end)
    length = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / length, (x1 - x0) / length
    if px * LIGHT[0] + py * LIGHT[1] < 0:
        px, py = -px, -py
    w = base
    t = 0.18
    lit = [(x0, y0), (x0 + px * w, y0 + py * w), (x1 + px * w * t, y1 + py * w * t), (x1, y1)]
    dark = [(x0, y0), (x0 - px * w, y0 - py * w), (x1 - px * w * t, y1 - py * w * t), (x1, y1)]
    out = [f'<path d="{path(dark)}" fill="{c["spire"][1]}"/><path d="{path(lit)}" fill="{c["spire"][2]}"/>']
    if tip:
        for k in (0.3, 0.55, 0.78):
            cx, cy, r = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, w * (1 - k * (1 - t)) * 1.7
            band = [(cx + px * r, cy + py * r), (cx - px * r, cy - py * r)]
            out.append(f'<path d="M{n(band[0][0])} {n(band[0][1])}L{n(band[1][0])} {n(band[1][1])}" stroke="{c["spire"][0]}" stroke-width="2.2"/>')
        fx, fy = at(direction, end + 0.34)
        out.append(f'<path d="M{n(x1)} {n(y1)}L{n(fx)} {n(fy)}" stroke="{c["beam"]}" stroke-width="2" stroke-linecap="round" opacity=".85"/>'
                   f'<circle cx="{n(x1)}" cy="{n(y1)}" r="3.4" fill="{c["beam"]}"/>')
    return ''.join(out)


def planet(name, c):
    out = [f'<defs><radialGradient id="g"><stop offset=".35" stop-color="{c["beam"]}" stop-opacity=".55"/>'
           f'<stop offset="1" stop-color="{c["beam"]}" stop-opacity="0"/></radialGradient></defs>']
    # The far ends, seen through the gaps.
    out += [spire(tuple(-a for a in s), 0.9, 1.22, 5, c, tip=False) for s in SPIRES]
    out += [f'<circle cx="{CENTRE}" cy="{CENTRE}" r="{RADIUS * 0.985:.0f}" fill="{c["edge"]}" opacity=".82"/>']
    out += shell(2, 1.0, (0.3, 0.5, 0.1), 0.34, 7, None, 0, front=False, back=c['back'])
    out.append(f'<circle cx="{CENTRE}" cy="{CENTRE}" r="{RADIUS * 0.8:.0f}" fill="url(#g)"/>')
    out += shell(1, 0.58, (0.9, 0.2, 0.6), 0.2, 11, c['core'], 0.05)
    out += shell(2, 0.8, (-0.4, 0.9, 0.3), 0.38, 5, c['inner'], 0.04)
    out += [spire(s, 0.55, 1.0, 7, c, tip=False) for s in SPIRES]
    out += shell(2, 1.0, (0.3, 0.5, 0.1), 0.34, 7, c['plate'], 0.05)
    out += [spire(s, 0.99, 1.34, 7.5, c) for s in SPIRES]
    write(name, 400, 400, '\n'.join(out))


def stack(name, c):
    """Blocks of the page's pattern, half its size, piled at the bottom of the sidebar."""
    out = []
    s, half = SIDE / 2.4, W / 4.8
    first = s + 1
    for y, xs in ((first, (-1, 1)), (first + s * 1.5, (-1.5, -0.5, 0.5, 1.5)), (first + s * 3, (-2, -1, 0, 1, 2))):
        for k in xs:
            x = 120 + k * half * 2
            top = [(x, y - s), (x + half, y - s / 2), (x, y), (x - half, y - s / 2)]
            left = [(x - half, y - s / 2), (x, y), (x, y + s), (x - half, y + s / 2)]
            right = [(x + half, y - s / 2), (x, y), (x, y + s), (x + half, y + s / 2)]
            for points, colour in ((top, c['lit']), (left, c['left']), (right, c['right'])):
                out.append(f'<path d="{path(shrink(points, 0.96))}" fill="{colour}"/>')
    write(name, 240, n(first + s * 3.5), '\n'.join(out))


def logo():
    planet('_logo.svg', DAY)
    body = (IMAGES / '_logo.svg').read_text().split('\n', 1)[1].rsplit('</svg>', 1)[0]
    (IMAGES / '_logo.svg').unlink()
    (PACKAGE / 'logo.svg').write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112" role="img" aria-label="Grand Convergence">\n'
        '<title>Grand Convergence</title>\n'
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#400101"/><stop offset="1" stop-color="#023059"/></linearGradient></defs>\n'
        '<rect x="2" y="2" width="108" height="108" rx="26" fill="url(#bg)"/>\n'
        f'<g transform="translate(5 5) scale(.255)">\n{body}</g>\n</svg>\n')


if __name__ == '__main__':
    IMAGES.mkdir(parents=True, exist_ok=True)
    for suffix, colours in (('day', DAY), ('night', NIGHT)):
        blocks(f'blocks-{suffix}.svg', colours)
        planet(f'planet-{suffix}.svg', colours)
        stack(f'stack-{suffix}.svg', colours)
    logo()
