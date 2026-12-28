"""Which tiles differ from the engine recipe's, and does each have a reason to?
Run after a bake: .geo/venv-world/bin/python cities/chicago/bake/changed_tiles.py
Compares with the baseline Skyline Task 1 kept in .geo/chicago. Exits non-zero if a ground, far-ground or tree tile changed, if a
tile is missing or new, or if a building tile changed that holds neither a building with parts nor one above 120 m.
After a test bake, set the same BAKE_ONLY=core (and TILES_DIR) as for the bake: only tiles that bake finishes are compared.
"""
import contextlib, gzip, hashlib, io, json, os, struct, sys
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
GEO = ROOT + '/.geo/chicago'; OLD = GEO + '/tiles-engine-recipe'
NEW = os.path.join(ROOT, os.environ.get('TILES_DIR') or 'web/public', 'city')
CORE = os.environ.get('BAKE_ONLY') == 'core'

def sections(path):
    """The arrays of a tile: the inverse of tools/bake/codec.py."""
    b = gzip.open(path).read(); assert b[:4] == b'LBT2', path
    n = struct.unpack_from('<I', b, 4)[0]; out = {}
    for name, (at, size, kind, cols) in json.loads(b[8:8 + n])['s'].items():
        w = int(kind[1]); rows = size // cols; planes = np.frombuffer(b, 'u1', size * w, 8 + n + at)
        if kind == 'u1': out[name] = np.cumsum(planes.reshape(cols, rows), axis=1, dtype='u1').T; continue
        z = sum(planes.reshape(cols, w, rows)[:, k].astype('i8') << (8 * k) for k in range(w))
        out[name] = np.cumsum((z >> 1) ^ -(z & 1), axis=1).astype(kind).T
    return out

def triangles(path):
    """Every triangle of a building tile as one row of bytes, sorted: the bake writes far tiles in arrival order."""
    s = sections(path); p = np.ascontiguousarray(s['p'], '<i2'); v = np.concatenate([p.view('u1'), s['a']], axis=1)
    t = np.ascontiguousarray(v[s['i'].reshape(-1, 3).astype('i8')].reshape(-1, 3 * v.shape[1]))
    return np.sort(t.view(f'V{t.shape[1]}').ravel())

def sha(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()

def far_differs(name):
    a, b = f'{OLD}/{name}', f'{NEW}/{name}'
    return name, sha(a) != sha(b) and not np.array_equal(triangles(a), triangles(b))

def place(name): return tuple(int(v) for v in name.split('/')[1].split('.')[0].split('_'))
def compared(name):
    """After a core bake: the tiles it bakes, and the far-building tiles all of whose 16 tiles it bakes."""
    if not CORE: return True
    x, y = place(name)
    if name[0] == 'f': return os.path.exists(f'{NEW}/{name}')
    return (-3 <= x <= 2 and -3 <= y <= 2) if name[0] == 'l' else (-14 <= x <= 14 and -12 <= y <= 12)

def bake_state():
    """bake.py's own tables, so that a building with parts and a height mean here what they mean there. Bakes nothing."""
    os.environ['CITY'] = 'chicago'; sys.path[:0] = [HERE, ROOT + '/tools/bake']; sys.argv = ['bake.py', GEO, NEW]
    with contextlib.redirect_stdout(io.StringIO()): import bake
    return bake

if __name__ == '__main__':
    old = {n: h for h, n in (line.split() for line in open(OLD + '.sha256')) if n[:2] in ('b/', 'm/', 'g/', 'f/', 't/') and compared(n)}
    old.update({n: None for f in os.listdir(OLD + '/l') if compared(n := 'l/' + f)})
    new = {n for d in 'bmgftl' for f in os.listdir(f'{NEW}/{d}') if compared(n := f'{d}/{f}')}
    both = sorted(old.keys() & new); lost = sorted(old.keys() - new); added = sorted(new - old.keys())
    with Pool(min(8, os.cpu_count() or 4)) as p:
        changed = [n for n, differs in p.imap_unordered(far_differs, [n for n in both if n[0] == 'l']) if differs]
    changed = sorted(changed + [n for n in both if n[0] != 'l' and sha(f'{NEW}/{n}') != old[n]])
    print('tiles compared', {d: sum(n[0] == d for n in both) for d in 'bmlgft'}, '(core only)' if CORE else '')
    print('tiles changed ', {d: sum(n[0] == d for n in changed) for d in 'bmlgft'})
    print('missing', lost, 'new', added)

    bake = bake_state()
    def has_reason(name):
        x, y = place(name); tiles = [(x, y)] if name[0] != 'l' else [(4 * x + i, 4 * y + j) for i in range(4) for j in range(4)]
        ks = [k for t in tiles for k in bake.BYT.get(t, []) if bake.BAREA[k] >= 12]
        return any(k in bake.HOST for k in ks) or any(bake.described(k)[3] > 120 for k in ks)
    odd = [n for n in changed if n[0] in 'bml' and not has_reason(n)]
    print('changed with neither parts nor a building above 120 m:', odd)
    sys.exit(bool(odd or lost or added or any(n[0] in 'gft' for n in changed)))
