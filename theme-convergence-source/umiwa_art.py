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
    for i, c in enumerate((KNIT, SKIN, '#e08fb0')):
        b += f'<linearGradient id="b{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="{.18 if c == SKIN else .28}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
    b += f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>'
    for x, dx, i in ((180, 260, 0), (420, 60, 2), (800, -90, 1), (800, 90, 1), (1180, -60, 2), (1420, -260, 0)):
        b += f'<path d="M{x-14} 0H{x+14}L{x+dx+130} 900H{x+dx-130}Z" fill="url(#b{i})"/>'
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

# the crowd: heads along the foot of the window, each second one holding up a light
def crowd(name, seed, w, h, n, head, light, tall):
    random.seed(seed)
    b, lights = '', ''
    for i in range(n):
        x = (i + .5) * w / n + random.uniform(-6, 6)
        r = random.uniform(.85, 1.15) * w / n * .42
        y = h - r * random.uniform(1.0, 1.5)
        b += f'<path d="M{x-r*1.5:.1f} {h}Q{x-r*1.3:.1f} {y+r*.7:.1f} {x:.1f} {y+r*.6:.1f}Q{x+r*1.3:.1f} {y+r*.7:.1f} {x+r*1.5:.1f} {h}Z"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'
        if i % 2 == 0:
            t = random.uniform(-9, 9); top = y - r - tall * random.uniform(.7, 1)
            sx = x + r * 1.15
            c = light[i // 2 % len(light)]
            lights += (f'<g transform="rotate({t:.0f} {sx:.1f} {h})"><path d="M{sx-3:.1f} {h}L{sx-2:.1f} {top+tall*.55:.1f}H{sx+2:.1f}L{sx+3:.1f} {h}Z" fill="{head}"/>'
                       f'<rect x="{sx-9:.1f}" y="{top-6:.1f}" width="18" height="{tall*.55+12:.1f}" rx="9" fill="{c}" opacity=".16"/><rect x="{sx-5:.1f}" y="{top-2:.1f}" width="10" height="{tall*.55+4:.1f}" rx="5" fill="{c}" opacity=".3"/>'
                       f'<rect x="{sx-2.500:.1f}" y="{top:.1f}" width="5" height="{tall*.55:.1f}" rx="2.500" fill="{c}"/></g>')
    save(name, w, h, lights + f'<g fill="{head}">{b}</g>')
crowd('crowd-far.svg', 5, 720, 150, 18, '#2b1427', (KNIT, KNIT_L, KNIT, STAR), 52)
crowd('crowd-near.svg', 9, 840, 170, 13, '#180b16', (KNIT_L, KNIT, '#f2a9c4', KNIT), 72)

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
