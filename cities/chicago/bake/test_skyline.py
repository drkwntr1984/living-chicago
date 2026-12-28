"""Tests for skyline.py. Run: .geo/venv-world/bin/python cities/chicago/bake/test_skyline.py
Prints one line per test and exits non-zero on the first failure. `npm test` runs it too."""
import numpy as np
from shapely.geometry import Polygon, box
from skyline import assign_parts, cut, duplicates, floor_height, part_base, part_height, part_roof, pieces, sections, solid


def test_part_height():
    assert part_height({'height': '442'}) == 442.0
    assert part_height({'height': '156 m'}) == 156.0
    assert abs(part_height({'building:levels': '10'}) - 33.2) < 1e-9
    assert part_height({'building:part': 'yes'}) is None
    assert part_height({'height': '0'}) is None
    assert part_height({'height': '4420'}) == 600.0


def test_part_base():
    assert part_base({'min_height': '55'}) == 55.0
    assert abs(part_base({'building:min_level': '5'}) - 16.0) < 1e-9
    assert part_base({}) == 0.0


def test_assign_parts():
    o0, o1 = box(0, 0, 100, 100), box(10, 10, 30, 30)  # outline 1 stands inside outline 0
    assert assign_parts([o0, o1], [False, False], [box(12, 12, 20, 20), box(60, 60, 70, 70), box(500, 500, 510, 510)]) == {1: [0], 0: [1]}
    # the data's flag beats size: a flagged podium takes the part over the unflagged outline inside it
    assert assign_parts([o0, o1], [True, False], [box(12, 12, 20, 20)]) == {0: [0]}
    # two flagged outlines: the smaller takes it
    assert assign_parts([o0, o1], [True, True], [box(12, 12, 20, 20)]) == {1: [0]}


def test_duplicates():
    # a podium hosting four parts, and five outlines without parts
    outs = [box(0, 0, 100, 100), box(10, 10, 30, 30), box(58, 58, 82, 78), box(0, 60, 40, 100), box(200, 200, 210, 210), box(40, 10, 50, 20)]
    tops = [12.0, 150.0, 152.4, 74.6, 20.0, 30.0]
    prts = [(box(10, 10, 30, 30), 0.0, 150.0), (box(60, 60, 80, 80), 0.0, 167.5), (box(0, 60, 30, 100), 0.0, 46.0), (box(40, 10, 50, 20), 38.0, 240.0)]
    d = duplicates(outs, tops, {0: [0, 1, 2, 3]}, prts)
    # 1: the same shape as part 0 and no taller, so it is that part.  2: three quarters under a taller part, matching none.
    # 3: three quarters under a part, but the part is lower, so it stays.  4: under no part.  5: the part above it starts over its roof.
    assert d == {1: 0, 2: None}


def test_part_roof():
    # only what the data measures: (kind, rise, direction)
    assert part_roof({'roof:shape': 'skillion', 'roof:height': '343', 'roof:direction': '179'}, 0.0, 337.0) == ('skillion', 337.0, 179.0)
    assert part_roof({'roof:shape': 'skillion', 'roof:height': '20', 'roof:direction': 'NW'}, 0.0, 50.0) is None
    assert part_roof({'roof:shape': 'gabled', 'roof:height': '225'}, 0.0, 230.0) == ('gabled', 225.0, 0.0)
    assert part_roof({'roof:shape': 'gabled', 'roof:height': '5', 'roof:orientation': 'across'}, 0.0, 30.0) == ('gabled', 5.0, 1.0)
    assert part_roof({'roof:shape': 'pyramidal'}, 0.0, 50.0) is None
    assert part_roof({'roof:shape': 'dome', 'roof:height': '10'}, 0.0, 50.0) is None


def test_pieces():
    # a 20 m podium outline with one 100 m tower on a quarter of it
    ps = pieces(box(0, 0, 40, 40), 20.0, [(box(0, 0, 20, 20), 0.0, 100.0, None)])
    assert [(round(p.area), b, t) for p, b, t, _ in ps] == [(400, 0.0, 100.0), (1200, 0.0, 20.0)]
    # parts cover the outline exactly, so nothing is left at outline height
    ps = pieces(box(0, 0, 40, 40), 442.0, [(box(0, 0, 40, 20), 0.0, 442.0, None), (box(0, 20, 40, 40), 0.0, 355.0, None)])
    assert [(round(p.area), t) for p, b, t, _ in ps] == [(800, 442.0), (800, 355.0)]
    # a part keeps its roof, and what is left of the outline is flat
    ps = pieces(box(0, 0, 40, 40), 20.0, [(box(0, 0, 20, 20), 0.0, 100.0, ('pyramidal', 30.0, None))])
    assert [r for *_, r in ps] == [('pyramidal', 30.0, None), None]
    # no parts
    assert [(round(p.area), b, t, r) for p, b, t, r in pieces(box(0, 0, 10, 10), 30.0, [])] == [(100, 0.0, 30.0, None)]
    # a bow-tie part does not raise
    pieces(box(0, 0, 40, 40), 20.0, [(Polygon([(0, 0), (10, 10), (10, 0), (0, 10)]), 0.0, 50.0, None)])


def test_floor_height():
    # the shader's own numbers; tint 2 wins over the style
    assert [floor_height(s, 0) for s in range(10)] == [2.9, 3.2, 3.4, 3.6, 3.5, 3.9, 4.6, 3.9, 3.3, 3.4]
    assert floor_height(4, 2) == 3.8


def test_sections():
    assert sections(0.0, 100.0, 3.4) == [(0.0, 100.0, 0.0, 100.0)]
    s = sections(55.0, 167.5, 3.4)
    assert len(s) == 1 and s[0][:2] == (55.0, 167.5) and abs(s[0][2] - 44.8) < 1e-6 and s[0][3] == 167.5
    s = sections(0.0, 442.0, 3.4)
    assert len(s) == 2 and abs(s[0][1] - 234.6) < 1e-6 and s[0][3] == 255.0 and abs(s[1][2] - 224.4) < 1e-6 and s[1][1] == s[1][3] == 442.0
    for f in (2.9, 3.2, 3.3, 3.4, 3.5, 3.6, 3.8, 3.9, 4.6):
        for b in (0.0, 55.0):
            for h in range(3, 600):
                s = sections(b, b + h, f)
                assert s[0][0] == b and s[-1][1] == s[-1][3] == b + h
                assert all(lt - lb <= 255.0 + 1e-9 for _, _, lb, lt in s)          # fits the byte
                assert all(t - g >= min(f, h) - 1e-9 for g, t, _, _ in s)          # no sliver
                for (g, t, lb, lt), nxt in zip(s, s[1:]):
                    assert t == nxt[0] and lt - t > 3.5                           # the joint is below the beacon and the parapet
                    assert abs((t - b) / f - round((t - b) / f)) < 1e-6           # and on a floor line


def area(v, t): return float(np.linalg.norm(np.cross(v[t][:, 1] - v[t][:, 0], v[t][:, 2] - v[t][:, 0]), axis=1).sum() / 2)
def width(v, t, z, axis): a, _ = cut(v, t, z, z + 0.01); return float(np.ptp(a[:, axis]))


def test_short_sections():
    # a short top section still counts as part of a tall building: its stored height passes 120 when its top does
    s = sections(0.0, 260.0, 3.6)
    assert len(s) == 2 and s[1][:2] == (234.0, 260.0) and 121.0 <= s[1][3] - s[1][2] <= 255.0
    s = sections(200.0, 230.0, 3.4)
    assert len(s) == 1 and s[0][:2] == (200.0, 230.0) and 121.0 <= s[0][3] - s[0][2] <= 255.0
    # and one on a low building does not
    s = sections(30.0, 45.0, 3.4)
    assert s[0][2] >= 0.0 and s[0][3] - s[0][2] <= 45.0


def test_solid_and_cut():
    sq = box(0, 0, 40, 20)
    assert abs(area(*solid(sq, 0.0, 100.0)) - (800 + 120 * 100)) < 1e-6                    # walls and a top
    assert abs(area(*solid(sq, 50.0, 100.0, underside=True)) - (1600 + 120 * 50)) < 1e-6   # closed below
    assert solid(sq, 0.0, 100.0, below=4.0)[0][:, 2].min() == -4.0
    v, t = solid(sq, 0.0, 100.0, ('skillion', 80.0, 90.0))    # falls toward the east
    assert {round(z) for x, _, z in v if x == 40} == {0, 20} and {round(z) for x, _, z in v if x == 0} == {0, 100}
    v, t = solid(sq, 0.0, 100.0, ('gabled', 60.0, 0.0))       # the ridge runs along the long side
    assert v[:, 2].max() == 100.0 and abs(width(v, t, 70.0, 1) - 10) < 0.05 and abs(width(v, t, 70.0, 0) - 40) < 0.05
    v, t = solid(sq, 0.0, 100.0, ('pyramidal', 30.0, None))
    assert v[:, 2].max() == 100.0 and abs(width(v, t, 85.0, 0) - 20) < 0.05
    v, t = solid(sq, 0.0, 300.0, ('skillion', 300.0, 90.0))
    assert abs(area(*cut(v, t, -10.0, 235.0)) + area(*cut(v, t, 235.0, 310.0)) - area(v, t)) < 1e-3   # cutting loses nothing


if __name__ == '__main__':
    for name, test in list(globals().items()):
        if name.startswith('test_'): test(); print('ok', name[5:], flush=True)
