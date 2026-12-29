"""Draws the pictures of the Umiwa theme package. Usage: python3 art.py <images folder>"""
import os, random, re, sys
out = sys.argv[1]
INK, HAIR, HAIR_D, HAIR_L = '#2a1322', '#89546b', '#5e2f4a', '#a8728a'
KNIT, KNIT_D, KNIT_L, STAR, SKIN = '#a8cc9e', '#7fae7c', '#c6e0bd', '#fbe235', '#ffe2d0'

def once(tag):
    """Keeps the last of an attribute written twice, so a shape can override the shared outline."""
    seen = dict(re.findall(r' ([\w-]+)="([^"]*)"', tag[0]))
    name = re.match(r'<\w+', tag[0])[0]
    return name + ''.join(f' {k}="{v}"' for k, v in seen.items()) + ('/>' if tag[0].endswith('/>') else '>')

def save(name, w, h, body, extra=''):
    body = re.sub(r'<\w+ [^>]*>', once, body)
    with open(os.path.join(out, name), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{extra}>{body}</svg>\n')

def star(cx, cy, r, k=0.3, fill=STAR, stroke=None, sw=2, op=1):
    """A four-pointed twinkle: tall points, narrow waist."""
    w = r * 0.62
    c = r * 0.13
    d = (f'M{cx:.1f} {cy-r:.1f}Q{cx+c:.1f} {cy-c:.1f} {cx+w:.1f} {cy:.1f}Q{cx+c:.1f} {cy+c:.1f} {cx:.1f} {cy+r:.1f}'
         f'Q{cx-c:.1f} {cy+c:.1f} {cx-w:.1f} {cy:.1f}Q{cx-c:.1f} {cy-c:.1f} {cx:.1f} {cy-r:.1f}Z')
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    o = f' opacity="{op:.2f}"' if op != 1 else ''
    return f'<path d="{d}" fill="{fill}"{s}{o}/>'

# --- small marks
save('star.svg', 40, 40, star(20, 20, 18, stroke=INK, sw=2.4))
save('stars.svg', 72, 56, star(46, 30, 24, stroke=INK, sw=2.4) + star(16, 16, 12, stroke=INK, sw=2) + star(17, 44, 7, fill=KNIT, stroke=INK, sw=1.8))
save('wave.svg', 240, 10, '<path d="M0 5Q6 -3 12 5' + ''.join(f'T{x} 5' for x in range(24, 241, 12)) + f'" fill="none" stroke="{KNIT_D}" stroke-width="3"/>', ' preserveAspectRatio="xMinYMid slice"')
save('wave-live.svg', 240, 10, '<path d="M0 5Q6 -3 12 5' + ''.join(f'T{x} 5' for x in range(24, 241, 12)) + f'" fill="none" stroke="{KNIT}" stroke-width="3"/>', ' preserveAspectRatio="xMinYMid slice"')

# --- stocking stitch: columns of V-shaped loops, seamless in both directions
def stitch(name, base, lit, dark, w=16, h=12):
    b = f'<rect width="{w}" height="{h}" fill="{base}"/>'
    for y in (-h, 0, h):
        for sgn in (-1, 1):
            x = w / 2
            b += (f'<path d="M{x+sgn*0.6:.1f} {y+h+1.5:.1f}C{x+sgn*1:.1f} {y+h-4:.1f} {x+sgn*4:.1f} {y+1:.1f} {x+sgn*7.2:.1f} {y-1.5:.1f}'
                  f'C{x+sgn*8:.1f} {y+4:.1f} {x+sgn*5:.1f} {y+h-1:.1f} {x+sgn*0.6:.1f} {y+h+1.5:.1f}Z" fill="{lit}" stroke="{dark}" stroke-width="0.9"/>')
    save(name, w, h, b)
stitch('knit-day.svg', '#a9cc9f', '#b9d8b0', '#9bc192')
stitch('knit-live.svg', '#35513c', '#3d5b44', '#2e4735')
stitch('knit-plum.svg', '#5a2c46', '#643350', '#50263e')
stitch('knit-night.svg', '#1c0d1a', '#241221', '#170a15')

# --- the singer
def singer():
    L = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
    T = f'fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    b = ''
    # hair behind the head: a full bob with flicked ends
    b += (f'<path {L} fill="{HAIR_D}" d="M206 34C134 28 98 78 92 140C88 182 80 206 52 226C70 236 92 234 104 226C100 242 92 252 80 260'
          f'C108 266 134 254 146 238L262 238C276 256 302 266 330 256C318 250 310 240 308 226C322 234 344 234 360 222C330 204 324 180 320 140C314 74 276 38 206 34Z"/>')
    # raised arm and its lightstick (viewer's right)
    b += f'<g transform="rotate(16 352 96)"><rect x="345" y="22" width="15" height="58" rx="7.5" {L} fill="{KNIT_L}"/><rect x="348.500" y="80" width="8" height="34" rx="3" {L} fill="{HAIR_D}"/></g>'
    b += f'<path {L} fill="{SKIN}" d="M328 128C322 114 332 102 344 104C354 98 364 106 360 118C363 134 356 146 344 148C334 148 328 140 328 128Z"/>'
    b += f'<path {L} fill="{KNIT}" d="M236 296C268 282 300 236 318 146C322 134 352 138 354 152C350 226 312 306 262 334Z"/>'
    b += f'<path {T} stroke-width="2.500" d="M318 160C328 156 342 158 351 164M314 176C324 172 340 174 348 180"/>'
    # legs and boots
    for x in (176, 226):
        b += f'<path {L} fill="{SKIN}" d="M{x} 396L{x+1} 440L{x+23} 440L{x+24} 396Z"/>'
        b += f'<path {L} fill="{HAIR}" d="M{x-3} 430L{x+27} 430L{x+28} 466C{x+36} 470 {x+36} 484 {x+28} 486L{x-6} 486C{x-14} 484 {x-12} 470 {x-4} 466Z"/>'
        b += f'<path {T} stroke-width="2.500" d="M{x-2} 442L{x+27} 442"/>'
    # underskirt, then the knitted dress
    b += f'<path {L} fill="{HAIR}" d="M142 386L128 416C138 424 148 422 154 414C162 424 176 424 182 414C190 424 206 424 212 414C220 424 234 424 242 414C250 424 264 424 270 414C278 422 290 422 298 414L282 384Z"/>'
    b += f'<path {L} fill="{KNIT}" d="M170 262C158 300 144 350 134 392C170 408 256 408 292 392C282 350 266 300 254 262C230 250 194 250 170 262Z"/>'
    b += f'<path fill="{KNIT_D}" opacity=".55" d="M246 262C258 300 272 350 280 395L292 392C282 350 266 300 254 262Z"/>'
    # ribbed hem and a cable down the front
    b += f'<path {T} stroke-width="2.500" d="M138 378C174 392 252 392 288 378"/>'
    b += f'<path {T} stroke-width="2" d="' + ''.join(f'M{x} {383 + 6*(1-((x-213)/75)**2):.0f}L{x + (x-213)*0.03:.0f} {394 + 9*(1-((x-213)/75)**2):.0f}' for x in range(150, 285, 14)) + '"/>'
    for i in range(5):
        y = 290 + i * 18
        b += f'<path {T} stroke-width="2.200" stroke="#5d8a5c" d="M203 {y}C203 {y+9} 221 {y+9} 221 {y+18}M221 {y}C221 {y+4} 217 {y+6} 215 {y+7}M209 {y+11}C205 {y+13} 203 {y+15} 203 {y+18}"/>'
    # neck roll
    b += f'<path {L} fill="{KNIT}" d="M172 244C186 254 238 254 252 244L258 266C236 280 188 280 166 266Z"/>'
    b += f'<path {T} stroke-width="2" d="' + ''.join(f'M{x} {252 + 2*(1-((x-212)/40)**2):.0f}L{x + (x-212)*0.08:.0f} {268 + 4*(1-((x-212)/40)**2):.0f}' for x in range(182, 246, 10)) + '"/>'
    # face
    b += f'<path {L} fill="{SKIN}" d="M124 142C122 208 160 244 212 244C264 244 300 208 298 142C296 96 262 76 212 76C160 76 126 96 124 142Z"/>'
    b += f'<ellipse cx="150" cy="200" rx="13" ry="7" fill="#f7a9a0" opacity=".7"/><ellipse cx="274" cy="200" rx="13" ry="7" fill="#f7a9a0" opacity=".7"/>'
    # singing with closed eyes
    b += f'<path fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" d="M152 180C158 164 178 164 185 178M239 178C246 164 266 164 272 180"/>'
    b += f'<path {T} stroke-width="3.500" d="M152 180L145 184M156 172L148 173M272 180L279 184M268 172L276 173"/>'
    b += f'<path {T} d="M156 146C164 139 174 138 182 141M242 141C250 138 260 139 268 146"/>'
    b += f'<path {L} stroke-width="3.500" fill="#a63d4e" d="M196 200C204 204 222 204 230 200C232 220 224 229 213 229C202 229 194 220 196 200Z"/><path fill="#f08a8c" d="M201 220C206 213 220 213 225 220C222 226 217 227.500 213 227.500C209 227.500 204 226 201 220Z"/>'
    # fringe swept to one side, and side locks
    b += (f'<path {L} fill="{HAIR}" d="M206 40C140 36 106 84 104 146C102 182 100 204 84 220C108 222 126 204 128 176C130 158 134 146 142 136'
          f'C158 134 176 124 186 108C184 122 180 132 172 142C206 138 232 122 244 100C250 124 268 140 288 146C296 160 294 176 298 190C304 208 318 218 336 216C320 200 320 176 316 142C308 80 268 42 206 40Z"/>')
    b += f'<path {T} d="M206 42C196 58 190 82 186 108M222 46C234 62 242 80 244 100M126 92C118 110 114 128 114 150M296 96C304 112 306 130 306 148"/>'
    b += f'<path fill="{HAIR_L}" d="M134 92C152 70 178 60 196 58C188 66 184 74 181 84C164 84 148 88 134 98ZM250 66C268 74 282 88 290 104C278 98 266 92 254 90C254 82 252 74 250 66Z"/>'
    # headset: band end, ear cup and boom
    b += f'<path {L} fill="{STAR}" d="M296 150C312 146 322 156 322 172C322 188 312 198 298 194Z"/><path {T} stroke-width="4" d="M304 194C296 208 278 216 258 215"/><circle cx="252" cy="214" r="6.500" {L} stroke-width="3" fill="{HAIR_D}"/>'
    # the near arm, hand open on the hip side, reaching forward
    b += f'<path {L} fill="{KNIT}" d="M176 270C150 276 112 292 88 276C78 268 66 286 74 298C104 324 150 324 178 308Z"/>'
    b += f'<path {T} stroke-width="2.500" d="M102 283C98 292 98 304 102 313"/>'
    b += f'<path {L} fill="{SKIN}" d="M84 280C74 270 66 258 60 260C54 262 58 272 60 276C50 270 42 270 42 276C42 282 50 284 54 288C46 288 42 294 46 298C54 304 68 304 78 298Z"/>'
    # star clip
    b += star(150, 104, 25, stroke=INK, sw=3.5)
    return b
sing = singer()
save('singer.svg', 400, 500, sing + star(44, 120, 26, stroke=INK, sw=3.5) + star(22, 168, 13, fill=KNIT, stroke=INK, sw=3) + star(384, 250, 14, stroke=INK, sw=3))

# --- page backgrounds
random.seed(39)
def day():
    W, H = 1600, 1000
    b = ('<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9dc"/><stop offset=".6" stop-color="#fdeee2"/><stop offset="1" stop-color="#eef3e2"/></linearGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#s)"/>')
    # a voice as rolling waves, plum far off, knitted green in front
    for y, a, l, c, op in ((800, 46, 620, '#d9a9b8', .5), (850, 40, 480, '#c58ba0', .42), (905, 34, 400, '#a8cc9e', .75), (950, 26, 320, '#8fbb89', .8)):
        d = f'M0 {y}'
        x = -random.randint(0, 200)
        d = f'M{x} {y}'
        while x < W:
            d += f'q{l/4:.0f} {-a} {l/2:.0f} 0t{l/2:.0f} 0'; x += l
        b += f'<path d="{d}V{H}H{-l}Z" fill="{c}" opacity="{op}"/>'
    for _ in range(26):
        x, y, r = random.uniform(20, W-20), random.uniform(20, 760), random.choice((7, 9, 12, 18, 26))
        b += star(x, y, r, fill=random.choice(('#fbe58a', '#f6c9b8', '#cfe2c4')), op=.9)
    return b
save('backdrop-day.svg', 1600, 1000, day(), ' preserveAspectRatio="xMidYMax slice"')

def live():
    W, H = 1600, 1000
    b = ('<defs><radialGradient id="g" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="#6b3553"/><stop offset=".45" stop-color="#351a30"/><stop offset="1" stop-color="#1b0d19"/></radialGradient>')
    b += f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>'
    for x, y, r in ((90, 210, 17), (330, 420, 11), (610, 150, 13), (985, 330, 11), (1270, 180, 18), (1490, 400, 13), (1545, 90, 9), (45, 520, 9)):
        b += star(x, y, r, fill=STAR if r > 12 else '#f2b7c9', op=.5)
    for _ in range(70):
        x, y = random.uniform(0, W), random.uniform(0, 780)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice((1,1.3,2))}" fill="#fdeee6" opacity="{random.uniform(.25,.7):.2f}"/>'
    return b
save('backdrop-live.svg', 1600, 1000, live(), ' preserveAspectRatio="xMidYMax slice"')

def sky_stars(name, seed, n, fills, sizes):
    random.seed(seed)
    b = ''
    for i in range(n):
        x = (i + random.uniform(.2, .8)) * 900 / n
        b += star(x, random.uniform(40, 560), random.choice(sizes), fill=random.choice(fills))
    save(name, 900, 600, b)
sky_stars('twinkle-a.svg', 3, 7, (STAR, STAR, KNIT_L), (9, 12, 17))
sky_stars('twinkle-b.svg', 8, 7, (STAR, '#f2b7c9', '#fff4ea'), (8, 11, 15))

# --- the concert. Each picture below is one layer of the page background, and the stylesheet moves whole layers, so
# nothing is drawn again while it plays. Rows of people repeat sideways: whatever crosses an edge is drawn on both sides.
GLOW = {'green': ('#eaffdf', '#8fe07f'), 'yellow': ('#fffbd0', '#fbe235'), 'pink': ('#ffeaf3', '#ff8fbd')}

def beams(name, spots):
    """Stage lights in parallel, each leaving a lamp on the top edge. Leaning the layer from its top turns every lamp."""
    b = '<defs>'
    for c in {c for _, c, _ in spots}:
        b += (f'<linearGradient id="{c}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GLOW[c][1]}" stop-opacity=".5"/><stop offset=".05" stop-color="{GLOW[c][1]}" stop-opacity=".2"/>'
              f'<stop offset=".5" stop-color="{GLOW[c][1]}" stop-opacity=".12"/><stop offset="1" stop-color="{GLOW[c][1]}" stop-opacity="0"/></linearGradient>')
    b += '</defs>'
    for x, c, w in spots:
        b += f'<path d="M{x-7} 0H{x+7}L{x+w} 900H{x-w}Z" fill="url(#{c})"/><path d="M{x-3} 0H{x+3}L{x+w*.4:.0f} 800H{x-w*.4:.0f}Z" fill="url(#{c})" opacity=".5"/>'
        b += f'<ellipse cx="{x}" cy="0" rx="26" ry="12" fill="{GLOW[c][1]}" opacity=".35"/><ellipse cx="{x}" cy="0" rx="10" ry="5" fill="{GLOW[c][0]}"/>'
    save(name, 1600, 1000, b, ' preserveAspectRatio="none"')
beams('beams-a.svg', [(150, 'green', 95), (560, 'green', 95), (970, 'green', 95), (1380, 'green', 95)])
beams('beams-b.svg', [(355, 'pink', 80), (765, 'yellow', 70), (1175, 'pink', 80), (1500, 'yellow', 70)])

def wrapped(w, x, reach, draw):
    return ''.join(draw(x + d) for d in (-w, 0, w) if -reach < x + d < w + reach)

def halos():
    return '<defs>' + ''.join(f'<radialGradient id="h{k}"><stop offset="0" stop-color="{v[1]}" stop-opacity=".6"/><stop offset=".45" stop-color="{v[1]}" stop-opacity=".2"/><stop offset="1" stop-color="{v[1]}" stop-opacity="0"/></radialGradient>' for k, v in GLOW.items()) + '</defs>'

def stands(name, seed, n, colours):
    """The far seats: hundreds of small lights and no people to be seen."""
    random.seed(seed); w, h = 640, 120
    b = ''
    for _ in range(n):
        x, d = random.uniform(0, w), random.random()
        y, l, t, c = 30 + d * 74, 7 + d * 7, random.uniform(-14, 14), random.choice(colours)
        b += wrapped(w, x, 12, lambda x: f'<g transform="rotate({t:.0f} {x:.1f} {y+l:.1f})" opacity="{.45+d*.5:.2f}"><rect x="{x-3:.1f}" y="{y-2:.1f}" width="6" height="{l+4:.1f}" rx="3" fill="{GLOW[c][1]}" opacity=".3"/><rect x="{x-1:.1f}" y="{y:.1f}" width="2" height="{l:.1f}" rx="1" fill="{GLOW[c][0] if d > .6 else GLOW[c][1]}"/></g>')
    save(name, w, h, b)
stands('stands-a.svg', 21, 84, ('green',))
stands('stands-b.svg', 22, 60, ('green', 'pink', 'yellow'))

def arms(name, seed, w, h, n, shift, size, body, rim, colours, fan=()):
    """Every other person's raised arm, fist and light stick, seen from behind. A few hold up a round paper fan instead."""
    random.seed(seed); b = halos(); k = size
    for i in range(n):
        x = (i + shift) * w / n + random.uniform(-.12, .12) * w / n
        t, up, c = random.uniform(-8, 8), random.uniform(.86, 1.08), colours[i % len(colours)]
        fist = h - 104 * k * up
        def draw(x):
            g = f'<g transform="rotate({t:.1f} {x:.1f} {h})">'
            if i in fan:
                g += (f'<path d="M{x-2*k:.1f} {fist:.1f}V{fist-30*k:.1f}H{x+2*k:.1f}V{fist:.1f}Z" fill="#c98aa5"/><ellipse cx="{x:.1f}" cy="{fist-50*k:.1f}" rx="{31*k:.1f}" ry="{27*k:.1f}" fill="#4d2340" stroke="#c98aa5" stroke-width="{2*k:.1f}"/>'
                      + star(x, fist - 50 * k, 19 * k, fill=STAR))
            else:
                g += (f'<ellipse cx="{x:.1f}" cy="{fist-32*k:.1f}" rx="{23*k:.1f}" ry="{44*k:.1f}" fill="url(#h{c})"/>'
                      f'<rect x="{x-4.2*k:.1f}" y="{fist-62*k:.1f}" width="{8.4*k:.1f}" height="{56*k:.1f}" rx="{4.2*k:.1f}" fill="{GLOW[c][1]}"/>'
                      f'<rect x="{x-2.1*k:.1f}" y="{fist-59*k:.1f}" width="{4.2*k:.1f}" height="{50*k:.1f}" rx="{2.1*k:.1f}" fill="{GLOW[c][0]}"/>')
            g += (f'<path d="M{x-12*k:.1f} {h+6}L{x-6.5*k:.1f} {fist+12*k:.1f}H{x+6.5*k:.1f}L{x+12*k:.1f} {h+6}Z" fill="{body}"/>'
                  f'<path d="M{x-7.5*k:.1f} {fist+3*k:.1f}Q{x-8*k:.1f} {fist-8*k:.1f} {x:.1f} {fist-8*k:.1f}Q{x+8*k:.1f} {fist-8*k:.1f} {x+7.5*k:.1f} {fist+3*k:.1f}Q{x+8*k:.1f} {fist+14*k:.1f} {x:.1f} {fist+14*k:.1f}Q{x-8*k:.1f} {fist+14*k:.1f} {x-7.5*k:.1f} {fist+3*k:.1f}Z" fill="{body}" stroke="{rim}" stroke-width="{1.4*k:.1f}"/></g>')
            return g
        b += wrapped(w, x, 70 * k, draw)
    save(name, w, h, b)

def heads(name, seed, w, h, n, body, rim, floor=0):
    """The backs of the audience: heads and shoulders with bobs, bunches, ponytails, buns and caps."""
    random.seed(seed); b = ''
    for i in range(n):
        x = (i + .5) * w / n + random.uniform(-.1, .1) * w / n
        r = w / n * .27 * random.uniform(.92, 1.08); y = h - r * random.uniform(1.7, 2.3); kind = (i * 3 + seed) % 5
        def draw(x):
            f = lambda a, c: (x + a * r, y + c * r)
            P = lambda d: re.sub(r'(-?[\d.]+),(-?[\d.]+)', lambda m: '%.1f %.1f' % f(float(m[1]), float(m[2])), d)
            g = f'<path d="{P("M-2,3Q-1.9,1.35 -.5,1.2L.5,1.2Q1.9,1.35 2,3Z")}"/>'
            extra = {0: "M-1.05,-.1Q-1.3,1.2 -.95,1.35L.95,1.35Q1.3,1.2 1.05,-.1Z", 1: "M-.9,-.3Q-1.9,-.5 -1.75,1.3Q-1.2,.9 -.8,.3ZM.9,-.3Q1.9,-.5 1.75,1.3Q1.2,.9 .8,.3Z",
                     2: "M-.3,-.7Q.9,-1.1 .55,1.7Q0,2 -.35,1.5Z", 3: "M-.5,-.8Q-.5,-1.7 0,-1.7Q.5,-1.7 .5,-.8Z", 4: "M-1.02,-.1L1.02,-.1L1.02,-.35Q.9,-1.12 0,-1.12Q-.9,-1.12 -1.02,-.35Z"}[kind]
            return g + f'<path d="{P(extra)}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'
        b += wrapped(w, x, 2 * r, draw)
    b = f'<g fill="{body}" stroke="{rim}" stroke-width="1.6" stroke-linejoin="round" paint-order="stroke">{b}</g>'
    save(name, w, h + floor, b + f'<rect y="{h-6}" width="{w}" height="{floor+6}" fill="{body}"/>')
heads('heads-mid.svg', 5, 760, 80, 14, '#2a1326', '#5d2f4b', 40)
heads('heads-near.svg', 9, 900, 96, 11, '#160a14', '#4a2540')
arms('arms-mid-a.svg', 31, 760, 170, 7, .3, .78, '#2a1326', '#5d2f4b', ('green', 'green', 'green', 'yellow'))
arms('arms-mid-b.svg', 32, 760, 170, 7, .8, .78, '#2a1326', '#5d2f4b', ('green', 'pink', 'green'), (4,))
arms('arms-near-a.svg', 33, 900, 220, 5, .28, 1.12, '#160a14', '#4a2540', ('green', 'green', 'yellow'))
arms('arms-near-b.svg', 34, 900, 220, 5, .8, 1.12, '#160a14', '#4a2540', ('green', 'pink', 'green'), (3,))

# --- the logo: Umiwa's head and shoulders in a green disc, drawn with heavy lines so it reads at 22px
def logo():
    L = f'stroke="{INK}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"'
    b = '<defs><clipPath id="d"><circle cx="210" cy="164" r="186"/></clipPath></defs>'
    b += f'<circle cx="210" cy="164" r="190" fill="#d5ebcc"/><g clip-path="url(#d)">'
    b += (f'<path {L} fill="{HAIR_D}" d="M206 30C134 26 96 78 90 140C87 182 78 206 48 226C68 238 90 238 104 230C100 246 92 256 80 264'
          f'C108 270 134 258 146 242L266 242C278 258 304 270 334 260C320 254 312 244 308 230C324 238 348 236 366 222C334 204 326 180 322 140C316 74 278 34 206 30Z"/>')
    b += f'<path {L} fill="{KNIT}" d="M64 380C70 306 124 272 168 262L256 262C300 272 350 306 356 380Z"/>'
    b += f'<path {L} fill="{KNIT}" d="M160 240L156 284C180 304 244 304 268 284L264 240Z"/>'
    b += f'<path {L} fill="{SKIN}" d="M124 142C122 212 160 250 212 250C264 250 300 212 298 142C296 96 262 76 212 76C160 76 126 96 124 142Z"/>'
    b += '<ellipse cx="150" cy="206" rx="16" ry="9" fill="#f7a9a0"/><ellipse cx="274" cy="206" rx="16" ry="9" fill="#f7a9a0"/>'
    b += f'<path fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round" d="M148 182C156 160 180 160 188 180M236 180C244 160 268 160 276 182"/>'
    b += f'<path {L} stroke-width="7" fill="#a63d4e" d="M190 200C202 206 224 206 236 200C238 224 228 235 213 235C198 235 188 224 190 200Z"/>'
    b += (f'<path {L} fill="{HAIR}" d="M206 36C140 32 104 82 102 146C100 182 98 204 80 222C108 226 128 206 130 178C132 160 136 146 142 136'
          f'C158 134 176 124 186 108C184 122 180 132 172 142C206 138 232 122 244 100C250 124 268 140 288 146C296 160 294 176 298 190C304 210 320 220 340 218C322 200 322 176 318 142C310 80 268 38 206 36Z"/>')
    b += f'<path fill="{HAIR_L}" d="M206 54C178 56 150 70 132 94C152 84 172 80 190 80C194 70 199 62 206 54Z"/>'
    b += f'<path {L} fill="{STAR}" d="M294 148C318 142 330 154 330 173C330 192 318 204 296 198Z"/><path fill="none" {L} stroke-width="8" d="M306 200C298 220 280 228 262 226"/>'
    b += star(146, 104, 40, stroke=INK, sw=8) + '</g>'
    b += f'<circle cx="210" cy="164" r="186" fill="none" stroke="{INK}" stroke-width="10"/>'
    return b
body = re.sub(r'<\w+ [^>]*>', once, logo())
with open(os.path.join(out, 'umiwa-logo.svg'), 'w') as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="14 -32 392 392" width="512" height="512">{body}</svg>\n')
