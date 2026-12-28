"""The skyline rules: how a building's mapped parts become the shapes the bake draws.

Pure functions, used by bake.py and tested by test_skyline.py. Heights are metres above the building's ground;
geometry is shapely, in the bake's local metres (x east, y north). Nothing here is guessed: a part or a slope
without its measurements is left out or drawn flat.
"""
import math, re
import numpy as np, shapely, mapbox_earcut as earcut
from shapely import STRtree
from shapely.geometry.polygon import orient

FLOORS = (2.9, 3.2, 3.4, 3.6, 3.5, 3.9, 4.6, 3.9, 3.3, 3.4)  # the shader's floor heights, in the bake's style order
MAX_H = 600.0
LIT = 255.0              # the most the tile's one height byte holds
TALL = 121.0            # a stored height from here up gets office lighting and the red roof light
SECTION = 236.0          # the longest section: with the floors added below it, its lit height stays under LIT


# ---- what the map data says about a part
def _number(text):
    m = re.search(r'\d*\.?\d+', str(text or ''))
    return float(m.group(0)) if m else None

def part_height(tags):
    h = _number(tags.get('height'))
    if h is None:
        levels = _number(tags.get('building:levels'))
        if levels is None: return None
        h = levels * 3.2 + 1.2  # the engine's own rule
    return min(h, MAX_H) if h > 0 else None

def part_base(tags):
    b = _number(tags.get('min_height'))
    if b is None: b = (_number(tags.get('building:min_level')) or 0.0) * 3.2
    return b

def part_roof(tags, base, top):
    """(kind, rise, direction), or None for a flat top. direction: the bearing a skillion falls toward; 1.0 for a gable whose ridge runs across."""
    kind, rise = tags.get('roof:shape'), _number(tags.get('roof:height'))
    if kind not in ('skillion', 'gabled', 'pyramidal') or rise is None: return None
    direction = None
    if kind == 'skillion':
        direction = _number(tags.get('roof:direction'))
        if direction is None: return None
    elif kind == 'gabled': direction = 1.0 if tags.get('roof:orientation') == 'across' else 0.0
    return kind, min(rise, top - base), direction


# ---- which outline a part belongs to, and which outlines repeat one
def _clean(g): return g if g.is_valid else g.buffer(0)
def _polygons(g): return [p for p in shapely.get_parts(_clean(g)) if p.geom_type == 'Polygon' and p.area > 0]

def assign_parts(outlines, flagged, parts):
    """Outline index to the indices of its parts. A part in no outline is left out."""
    points = np.array([p.representative_point() for p in parts], dtype=object)
    best = {}
    for p, o in zip(*STRtree(outlines).query(points, predicate='within')):
        rank = (not flagged[o], outlines[o].area, int(o))
        if p not in best or rank < best[p]: best[p] = rank
    hosts = {}
    for p in sorted(best): hosts.setdefault(best[p][2], []).append(int(p))
    return hosts

def duplicates(outlines, tops, hosts, parts):
    """The outlines that only repeat a tower drawn from parts, each with the part it matches almost exactly, or None."""
    hosted = sorted(p for ps in hosts.values() for p in ps)
    shapes = [_clean(parts[p][0]) for p in hosted]
    over = {}
    for o, s in zip(*STRtree(shapes).query(outlines, predicate='intersects')):
        _, base, top = parts[hosted[s]][:3]
        if o not in hosts and base < tops[o] and top >= tops[o] - 1.0: over.setdefault(int(o), []).append(s)
    out = {}
    for o, near in over.items():
        g = _clean(outlines[o])
        if g.intersection(shapely.union_all([shapes[s] for s in near])).area <= g.area / 2: continue
        match, score = None, 0.9
        for s in near:
            shared = g.intersection(shapes[s]).area; same = shared / (g.area + shapes[s].area - shared)
            if same >= score: match, score = hosted[s], same
        out[o] = match
    return out

def pieces(outline, outline_h, parts):
    """(polygon, base, top, roof) for every part, then for what the parts leave of the outline."""
    out = [(p, base, top, roof) for g, base, top, roof in parts for p in _polygons(g)]
    if not parts: return [(p, 0.0, outline_h, None) for p in _polygons(outline)]
    rest = _clean(outline).difference(shapely.union_all([_clean(g) for g, *_ in parts]))
    return out + [(p, 0.0, outline_h, None) for p in _polygons(rest) if p.area >= 4]


# ---- tall walls, in sections the height byte can hold
def floor_height(style, tint): return 3.8 if tint == 2 else FLOORS[style]

def sections(base, top, floor):
    """(geom_base, geom_top, lit_base, lit_top) for each stacked section: where the wall is drawn, and what the tile stores for the shader."""
    longest = math.floor(SECTION / floor) * floor
    starts = [base]
    while top - (base + len(starts) * longest) >= floor: starts.append(base + len(starts) * longest)
    out = []
    for g, t in zip(starts, starts[1:] + [top]):
        down = min(math.ceil((TALL - (t - g)) / floor), math.floor(g / floor))  # floors that make a short section count as part of a tall building
        lit = 0.0 if g <= 0 else g - max(3, down) * floor  # at least three, so a joint is not lit as street level
        out.append((g, t, lit, top if t == top else lit + LIT))  # the roof edge and beacon of a lower section fall above its joint
    return out


# ---- meshes: vertices (n, 3) and triangles (m, 3), facing outward
def _clip(v, t, d):
    """The part of a mesh where d, a number for each vertex, is not negative."""
    d = np.where(np.abs(d) < 1e-9, 0.0, d); points, made, out = list(v), {}, []
    for tri in t:
        if not (d[tri] < 0).any(): out.append(tri); continue
        if not (d[tri] > 0).any(): continue
        ring = []
        for a, b in zip(tri, np.roll(tri, -1)):
            if d[a] >= 0: ring.append(a)
            if d[a] * d[b] < 0:
                a, b = min(a, b), max(a, b)
                if (a, b) not in made: made[a, b] = len(points); points.append(v[a] + (v[b] - v[a]) * (d[a] / (d[a] - d[b])))
                ring.append(made[a, b])
        out += [(ring[0], ring[k], ring[k + 1]) for k in range(1, len(ring) - 1)]
    used, t = np.unique(np.array(out, 'i8').reshape(-1, 3), return_inverse=True)
    return np.array(points).reshape(-1, 3)[used], t.reshape(-1, 3)

def cut(vertices, triangles, lo, hi):
    """The part of a mesh between two heights, left open at the cuts."""
    v, t = _clip(vertices, triangles, vertices[:, 2] - lo); v, t = _clip(v, t, hi - v[:, 2])
    for z in (lo, hi): v[np.abs(v[:, 2] - z) < 1e-9, 2] = z
    return v, t

def _across(polygon, direction):
    """For a gable: how far a point is from the ridge, -1 to 1 at the edges of the smallest enclosing rectangle. None if it has no width."""
    with np.errstate(divide='ignore', invalid='ignore'): r = shapely.minimum_rotated_rectangle(polygon)  # shapely warns on upright rectangles
    if r.geom_type != 'Polygon': return None
    c = shapely.get_coordinates(r)[:4]; side = [c[1] - c[0], c[2] - c[1]]
    side.sort(key=lambda s: np.hypot(*s)); w = side[1 if direction == 1.0 else 0]; half = np.hypot(*w) / 2
    if half < 1e-6: return None
    mid = c.mean(0); w = w / (2 * half)
    def s(xy): d = (xy - mid) @ w / half; return np.where(np.abs(d) < 1e-9, 0.0, np.clip(d, -1, 1))
    return s

def _apex(polygon, ext):
    """A pyramid's centre, if it sees every corner."""
    c = shapely.get_coordinates(polygon.centroid)[0]; a, b = ext - c, np.roll(ext, -1, axis=0) - c
    return c if not polygon.interiors and (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] > 0).all() else None

def solid(polygon, base, top, roof=None, below=0.0, underside=False):
    """One mesh for a piece: walls, top and, when asked, underside."""
    polygon = orient(polygon); rings = [np.asarray(r.coords)[:-1, :2] for r in (polygon.exterior, *polygon.interiors)]
    kind, rise, direction = roof or (None, 0.0, None)
    ridge = _across(polygon, direction) if kind == 'gabled' else None
    apex = _apex(polygon, rings[0]) if kind == 'pyramidal' else None
    if kind == 'skillion':
        fall = np.array([math.sin(math.radians(direction)), math.cos(math.radians(direction))])
        d = rings[0] @ fall; high, run = d.min(), np.ptp(d)
        def z(xy): return top - rise * np.clip((xy @ fall - high) / run, 0, 1)
    elif ridge:
        def z(xy): return top - rise * np.abs(ridge(xy))
    else:
        def z(xy): return np.full(len(xy), top if apex is None else top - rise)

    flat = np.concatenate(rings); tris = earcut.triangulate_float64(flat, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3).astype('i8')
    A = flat[tris]; e, f = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; tris = np.where((e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0] < 0)[:, None], tris[:, ::-1], tris)
    V, T, n = [], [], 0
    def add(v, t):
        nonlocal n
        V.append(v); T.append(t + n); n += len(v)
    for r in rings:
        if ridge:  # a corner where the ridge meets the wall
            s = ridge(r); q = np.roll(r, -1, axis=0); sq = np.roll(s, -1); k = np.flatnonzero(s * sq < 0)
            r = np.insert(r, k + 1, r[k] + (q[k] - r[k]) * (s[k] / (s[k] - sq[k]))[:, None], axis=0)
        k = len(r); a = np.arange(k); j = (a + 1) % k
        add(np.concatenate([np.column_stack([r, np.full(k, base - below)]), np.column_stack([r, z(r)])]), np.concatenate([np.column_stack([a, j, k + a]), np.column_stack([j, k + j, k + a])]))
    level = np.column_stack([flat, np.zeros(len(flat))])
    faces = [_clip(level, tris, ridge(flat)), _clip(level, tris, -ridge(flat))] if ridge else [(level, tris)]  # a gable's halves, so the fold is real
    if apex is not None:
        k = len(flat); a = np.arange(k); add(np.vstack([np.column_stack([flat, z(flat)]), [*apex, top]]), np.column_stack([a, (a + 1) % k, np.full(k, k)]))
    else:
        for v, t in faces: add(np.column_stack([v[:, :2], z(v[:, :2])]), t)
    if underside:
        for v, t in faces: add(v + [0, 0, base - below], t[:, ::-1])
    return np.concatenate(V), np.concatenate(T)
