"""Sets every cover picture's foot on its lowest line, which is where a map stands it and its shadow lies."""
import re, yaml
from PIL import Image
HANG = {'far-shores': {'island', 'islet'}, 'station': {'shuttle', 'pod'}, 'manor-house': {'great-stairs'}}
COVER = r'\{ ?file: (tiles/[\w/-]+\.\w+)(?:[^{}]|\{[^{}]*\})*\}'

def grounded(text, out, sid):
    if sid == 'star-map': return text
    cut = {}
    for g in yaml.safe_load('x:\n' + text)['x'][0]['ground']:
        for c in g.get('cover', []):
            f = c['file']
            if f in cut or f.split('/')[-1].split('.')[0] in HANG.get(sid, ()): continue
            im = Image.open(f'{out}/{f}'); im = im if im.mode == 'P' else im.convert('RGBA'); a = im.convert('RGBA').getchannel('A').point(lambda v: 255 * (v > 40)); n, k = c.get('variants', 1), c.get('frames', 1); w, h = im.width // n, im.height // k
            free = min(h - (a.crop((v * w, r * h, v * w + w, r * h + h)).getbbox() or (0, 0, 0, h))[3] for v in range(n) for r in range(k)) // 2 * 2; cut[f] = free
            if not free: continue
            new = im.convert('RGBA').crop((0, 0, im.width, (h - free) * k))
            for r in range(k): new.paste(im.convert('RGBA').crop((0, r * h, im.width, r * h + h - free)), (0, r * (h - free)))
            new.save(f'{out}/{f}', **({'lossless': True} if f.endswith('.webp') else {}))
    def move(m):
        d = cut.get(m[1], 0); down = lambda k: re.sub(r'\[(-?\d+), (-?\d+)', lambda p: f'[{p[1]}, {min(0, int(p[2]) + d)}', k[0])
        return re.sub(r'at: \[.*?\]\]|at: \[(?:null|\[[^]]*\]|, )*\]|light: \[\[.*?\]\]', down, m[0])
    return re.sub(COVER, move, text)
