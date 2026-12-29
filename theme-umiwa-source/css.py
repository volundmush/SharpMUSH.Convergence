"""Writes the two stylesheets of the Umiwa theme package. Usage: python3 css.py <package folder>"""
import os, sys
D=os.path.join(sys.argv[1], '')
def stars_end(A):
    return f'''
/* After the loops above, whose shorthand would otherwise set them running again. */
{A}deep::before,
{A}deep::after {{
	animation-play-state: var(--ambient-play, running);
}}

@keyframes umiwa-twinkle {{
	from {{ opacity: 0.15; }}
	to {{ opacity: 0.7; }}
}}
'''

BEAT = 0.5  # seconds: 120 beats a minute
def waving():
    """One song section of 64 beats. Beats 0-32: arms sway, one side every second beat. 32-48: arms thrust up on every
    second beat. 48-64: a wide, slow wave, one side every four beats."""
    k=[]
    def add(beat,lean,lift,ease):
        k.append(f"	{beat/64*100:.4g}% {{ transform: skewX(calc(var(--lean) * {lean:g})) scaleY({lift}); animation-timing-function: {ease}; }}")
    away,back='cubic-bezier(0.12, 0, 0.39, 0)','cubic-bezier(0.61, 1, 0.88, 1)'  # leaving a side, and reaching the other
    side=1
    for b in range(0,32,2):
        add(b,side,.93,away); add(b+1,0,1,back); side=-side
    for b in range(32,48,2):
        add(b,.15,.74,'cubic-bezier(0.2, 0.8, 0.3, 1)'); add(b+.8,-.15,1.04,'ease-in-out')
    for b in range(48,64,4):
        add(b,1.35*side,.88,away); add(b+2,0,1,back); side=-side
    add(64,1,.93,away)
    return "\n".join(k)

def concert(A):
    row=lambda sel,img,size,lean,late: f'''
{A}{sel} {{
	--lean: {lean}deg;
	background: url(images/{img}.svg) {size};
	animation-delay: {late}s;
}}
'''
    every=[f'{A}{x}' for x in ('still::before','still::after','deep::before','deep::after','moving','moving::before','moving::after','lit','lit::before','lit::after')]
    J=',\n'.join
    return f'''
/* The concert. Every moving part is one layer that the graphics card leans, stretches or fades; nothing is drawn again
   while it plays. Everything keeps one tempo, 120 beats a minute. From back to front: two sets of stage lights, the far
   seats, a middle row and a near row of people. */
{J([every[0],every[1]])} {{
	content: '';
	position: absolute;
	inset: 0 -8% 25%;
	background: url(images/beams-a.svg) 0 0 / 100% 100% no-repeat;
	transform-origin: 50% 0;
	will-change: transform, opacity;
	animation: umiwa-beams 32s ease-in-out infinite;
}}

{every[1]} {{
	--turn-way: -1;
	background-image: url(images/beams-b.svg);
	animation-delay: -4s;
}}

/* The rows. Each has two groups of arms a little out of step with each other, and the rows behind follow later. */
{J([f'{A}moving',f'{A}lit'])} {{
	inset: auto 0 -10px;
	height: 120px;
	background: url(images/heads-mid.svg) 0 100% / 760px 120px repeat-x;
	mask: none;
	will-change: transform;
	animation: umiwa-bounce 1s ease-in-out infinite;
}}

{A}lit {{
	height: 96px;
	background: url(images/heads-near.svg) 0 100% / 900px 96px repeat-x;
	animation-delay: -0.08s;
}}

{J(every[2:4]+every[5:7]+every[8:10])} {{
	content: '';
	position: absolute;
	inset: auto -90px 0;
	height: 170px;
	transform-origin: 50% 100%;
	will-change: transform;
	animation: umiwa-wave {64*BEAT:g}s ease-in-out infinite;
}}

{J(every[2:4])} {{
	bottom: 84px;
	height: 120px;
}}

{J(every[5:7])} {{
	bottom: 40px;
}}

{J(every[8:10])} {{
	bottom: -14px;
	height: 220px;
}}
{row('deep::before','stands-a','0 100% / 640px 120px repeat-x',7,-31.72)}{row('deep::after','stands-b','210px 100% / 640px 120px repeat-x',9,-31.62)}{row('moving::before','arms-mid-a','0 100% / 760px 170px repeat-x',15,-31.86)}{row('moving::after','arms-mid-b','0 100% / 760px 170px repeat-x',18,-31.76)}{row('lit::before','arms-near-a','0 100% / 900px 220px repeat-x',17,0)}{row('lit::after','arms-near-b','0 100% / 900px 220px repeat-x',14,-31.89)}
/* Still when motion is reduced. After the loops above, whose shorthand would otherwise set them running again. */
{J(every)} {{
	animation-play-state: var(--ambient-play, running);
}}

@keyframes umiwa-wave {{
{waving()}
}}

/* People bounce on every second beat. */
@keyframes umiwa-bounce {{
	0%, 100% {{ transform: translateY(3px); }}
	50% {{ transform: translateY(-2px); }}
}}

/* The lights open and close across the page in time with the arms, and brighten for the thrusts (50% to 75%). */
@keyframes umiwa-beams {{
	0%, 100% {{ transform: skewX(calc(var(--turn-way, 1) * -16deg)); opacity: 0.6; }}
	12.5% {{ transform: skewX(calc(var(--turn-way, 1) * 12deg)); opacity: 0.85; }}
	25% {{ transform: skewX(calc(var(--turn-way, 1) * -8deg)); opacity: 0.6; }}
	37.5% {{ transform: skewX(calc(var(--turn-way, 1) * 20deg)); opacity: 0.85; }}
	50% {{ transform: skewX(0deg); opacity: 0.6; }}
	56.25% {{ transform: skewX(calc(var(--turn-way, 1) * 18deg)); opacity: 1; }}
	62.5% {{ transform: skewX(calc(var(--turn-way, 1) * -18deg)); opacity: 0.7; }}
	68.75% {{ transform: skewX(calc(var(--turn-way, 1) * 18deg)); opacity: 1; }}
	75% {{ transform: skewX(calc(var(--turn-way, 1) * -18deg)); opacity: 0.7; }}
	87.5% {{ transform: skewX(calc(var(--turn-way, 1) * 14deg)); opacity: 0.9; }}
}}
'''

def sheet(live):
    v=dict(
      head='/* Umiwa Live: a concert at night. The cards have knitted green headings, stage lights sweep across the page,\n   and the audience waves light sticks along the bottom of the window. All pictures are this package\'s own. */' if live else
           '/* Umiwa: a light theme in peach, plum and sage green. The rail and the card headings are knitted, stars twinkle\n   behind the page, and rolling waves run along the bottom. All pictures are this package\'s own. */',
      back='url(images/backdrop-live.svg) center bottom / cover no-repeat fixed' if live else 'url(images/backdrop-day.svg) center bottom / cover no-repeat fixed',
      knit='knit-live' if live else 'knit-day', rail='knit-night' if live else 'knit-plum', wave='wave-live' if live else 'wave',
      cuff='#35513c' if live else '#a9cc9f', cuffd='#4c7055' if live else '#7fae7c',
      ink='#0f060d' if live else '#2a1322', line='#7d4c68' if live else '#4a2239',
      btn='#fbe235' if live else '#863a62', btnink='#2a1322' if live else '#fff6ef', lip='#a88f00' if live else '#4a2239',
      shadow='0 10px 26px -12px rgba(0, 0, 0, 0.75)' if live else '4px 5px 0 rgba(74, 34, 57, 0.16)',
      side='rgba(37, 19, 33, 0.86)' if live else 'rgba(250, 228, 216, 0.88)')
    s='''%(head)s

:root {
	--page-backdrop: %(back)s;
	/* The rail is knitted, with a ribbed green cuff down its right edge. */
	--rail-fill:
		repeating-linear-gradient(180deg, %(cuff)s 0 5px, %(cuffd)s 5px 7px) right top / 7px 100%% no-repeat,
		url(images/%(rail)s.svg) 0 0 / 16px 12px repeat;
	--sidebar-fill: linear-gradient(%(side)s, %(side)s);
	/* Cards: a dark outline, round corners, and a knitted heading that starts with a star. */
	--card-border-width: 2px;
	--radius-card: 18px;
	--card-shadow: %(shadow)s;
	--card-head-bg:
		url(images/star.svg) 13px 50%% / 22px no-repeat,
		url(images/%(knit)s.svg) 0 0 / 16px 12px repeat;
	--card-head-inset: 18px;
	--card-head-radius: 16px 16px 0 0;
	--card-head-rule: 2px solid %(line)s;
	--card-head-bleed: 12px;
	/* The main button has a thick lower edge and flattens when pressed. */
	--button-fill: %(btn)s;
	--button-ink: %(btnink)s;
	--button-shadow: 0 0 0 2px %(ink)s, 0 5px 0 0 %(lip)s, 0 5px 0 2px %(ink)s;
	/* Page titles have a wavy line under them and a group of stars at the right. */
	--page-emblem: url(images/stars.svg) right 4px center / 68px auto no-repeat;
	--page-emblem-room: calc(76px + var(--space-4));
	--title-underline: url(images/%(wave)s.svg);
	--title-underline-height: 10px;
	--title-underline-pad: 8px;
	--kicker-ink: var(--accent);
	--divider: url(images/%(wave)s.svg) 100%% 0 0 round;
	--divider-width: 10px;
	/* The current line in a menu: a green knitted-look pill with a star for its mark. */
	--select-fill: color-mix(in srgb, var(--card-head) %(sel)s, var(--surface));
	--select-radius: 999px;
}

.kit-card.kit-card,
.game-hero.game-hero {
	border-color: %(line)s;
}

/* An aside card has less padding, so its star sits closer in. */
.kit-card--aside.kit-card--aside {
	--card-head-inset: 22px;
}

.kit-card--aside.kit-card--aside > .kit-card-head {
	background-position: 10px 50%%, 0 0;
	border-bottom: var(--card-head-rule);
}

/* The banner on Home. When the game has no picture of its own beside its name, the singer stands there. */
.game-hero-art.game-hero-art:not(.game-hero-art--own) {
	content: url(images/singer.svg);
	width: 11rem;
	filter: %(glow)s;
}

.game-hero.game-hero:not(.game-hero--image):not(:has(.game-hero-art)) .game-hero-body::after {
	content: '';
	order: 1;
	flex: none;
	align-self: center;
	margin-inline-start: auto;
	width: 9.5rem;
	height: 11.5rem;
	background: url(images/singer.svg) center / contain no-repeat;
	filter: %(glow)s;
}

@container page (max-width: 30rem) {
	.game-hero.game-hero:not(.game-hero--image):not(:has(.game-hero-art)) .game-hero-body::after {
		width: 6rem;
		height: 7.5rem;
	}
}

/* Umiwa in place of the SharpMUSH logo: the mark in the menu bar, the Home banner, the footer and the sign-in page,
   and the logo picture wherever a page shows it, such as the top of the starter Home page. A logo the game sets for
   itself stays. */
svg:has(> path[fill="var(--accent)"] + g[fill="var(--logo-inner)"]) {
	background: url(images/umiwa-logo.svg) center / contain no-repeat;
}

svg:has(> path[fill="var(--accent)"] + g[fill="var(--logo-inner)"]) > * {
	display: none;
}

img[src$="/assets/Logo.svg"] {
	content: url(images/umiwa-logo.svg);
}

/* A wide banner would cut the logo down to a strip of the face, so it shows the theme's background. */
.kit-banner-img.kit-banner-img[src$="/assets/Logo.svg"] {
	content: url(images/%(bd)s.svg);
	object-position: 50%% 100%%;
}

.game-hero-name.game-hero-name {
	color: var(--accent);
}
%(atmos)s'''
    v['bd']='backdrop-live' if live else 'backdrop-day'
    v['sel']='85%' if live else '70%'
    v['glow']='drop-shadow(0 0 1.5px #fdeee6) drop-shadow(0 0 14px rgba(181, 219, 169, 0.45))' if live else 'none'
    A='.theme-atmosphere:not(.theme-atmosphere--contained) .theme-atmosphere-'
    tw=f'''
/* Two sets of stars that brighten and fade in turn. They stop when motion is reduced (--ambient-play). */
{A}deep::before,
{A}deep::after {{
	content: '';
	position: absolute;
	inset: 0;
	background: url(images/twinkle-a.svg) 0 0 / 900px 600px repeat;
	opacity: 0.55;
	animation: umiwa-twinkle 7s ease-in-out infinite alternate;
}}

{A}deep::after {{
	background: url(images/twinkle-b.svg) 340px 180px / 900px 600px repeat;
	animation-duration: 9s;
	animation-direction: alternate-reverse;
}}
'''
    v['atmos']=concert(A) if live else tw+stars_end(A)
    return s%v
open(D+'umiwa.css','w').write(sheet(False));open(D+'umiwa-live.css','w').write(sheet(True))
