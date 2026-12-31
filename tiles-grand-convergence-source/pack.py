"""Draws the four sets into one package folder: python3 pack.py <out> [set names]. A set not named keeps what was drawn before."""
import sys, importlib, os, json
OUT = sys.argv[1]; SETS = ['outer', 'second', 'third', 'depths']
def made(n):
    sys.argv = [n, OUT]; m = importlib.import_module(n); from agekit import described; open(f'.{n}.yaml', 'w').write(described(OUT, m.SID, m.YAML)); return n
if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    with Pool(4, maxtasksperchild=1) as p: print(p.map(made, sys.argv[2:] or SETS, 1))
    open(f'{OUT}/package.yaml', 'w').write(open('head.yaml').read() + 'tile_maps:\n' + ''.join(open(f'.{n}.yaml').read() for n in SETS if os.path.exists(f'.{n}.yaml')))
