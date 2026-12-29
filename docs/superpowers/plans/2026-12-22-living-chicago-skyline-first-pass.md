# Living Chicago, Skyline First Pass: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans, one task per session. Joseph approves every edit individually. Steps use checkbox (`- [ ]`) syntax for tracking. `CLAUDE.md` overrides the skill wherever they differ: work on `main`, no branch, no progress file in the repo.

**Goal:** Chicago's towers stand at their recorded heights and take their shape from their mapped parts, recorded slopes included, built by Chicago's own bake recipe inside `cities/chicago/`.

**Architecture:** `cities/chicago/bake.sh` runs the engine's shared bake steps unchanged and swaps one: the bake script is `cities/chicago/bake/bake.py`, a copy of the engine's with a handful of marked changes. All new logic is in `cities/chicago/bake/skyline.py`, pure functions with their own tests. The tile format does not change. No engine file is edited, except the one line Task 4b names.

**Tech Stack:** Python 3.12 in the bake's own environment (`.geo/venv-world/bin/python`: numpy, shapely, duckdb, rasterio, scipy, pillow), Vitest for the tests `npm test` runs. No new dependencies.

**Spec:** the "Skyline first pass" section of `docs/superpowers/specs/2026-12-11-living-chicago-design.md`. Read it with this plan. Findings that led to it: `docs/superpowers/findings/2026-12-living-chicago-phases-1-3.md`, engine findings 1 and 2.

**Status:** Tasks 1 to 4 and 3b are done. Task 4b, small roof lights, was added on 28 December 2026 and comes before Task 5. Tasks 3 to 6 were revised on 27 December 2026, after Task 2: section joints without a red stripe, sloped parts, landmark finishes as a task of their own (Task 5), and a wider LiDAR test (now Task 6).

**Kick-off prompt for each session:** `Do Skyline Task <N> only, starting with Step 0.`

## Global Constraints

- Everything in `CLAUDE.md` applies: one task per session, Step 0 read-only with a clean `git status`, one edit at a time for Joseph's approval, Joseph commits and pushes, no `Co-Authored-By` line, an end-of-task report.
- Create or change files only under `cities/chicago/` and `docs/superpowers/`. Never edit `tools/`, `server/`, `shared/`, `web/` (Task 4b is the one exception), `cities/boston/`, `cities/seattle/`, `README.md` or `package.json`. Copying a file out of `tools/` is not editing it.
- Where this plan and a file disagree, the file wins. Say so and go on from the file.
- The engine's bake script is copied as it stood at the fork point, `a0ba8ba`. Step 0 of Task 1 runs `git log -1 --format=%h -- tools/bake/bake.py`, which returns the last commit that changed the file, `4c909b4`; the file is the same at both.
- Heights and shapes come from the data. No height, footprint or position is invented or hand-entered.
- The tile format is not changed. `web/src/engine/codec.ts` must decode every tile as it does today.
- A full bake takes a few minutes and about 6 GB of memory now that its downloads are cached (Task 4's took 2 min 24 s and 5.8 GB; the first took 31 minutes). Run it in the background with its log in the scratchpad, and check the log for `ERR` lines: the bake catches a failed tile, prints `ERR` and carries on without it.
- A bake overwrites `web/public/city`. Before the first bake of Task 1, the tiles there are the engine recipe's output of 20 December and are the baseline.
- Scratch files, logs and screenshots go in the session scratchpad or under `.geo/chicago/` (git-ignored), never elsewhere in the repo.
- Stop the dev server at the end of any task that started it, and say so in the report.
- Reference shots. Skyline Task 1 photographed seven fixed views with Playwright into `.geo/chicago/shots/task1/`; `report.json` there lists each view's address and settings (Light at 12:00 PM, Summer preview, one street view also at real time). Tasks 2, 4 and 5 retake the same views into `.geo/chicago/shots/task<N>/` after their bake and show Joseph each pair side by side before his own browser check. Open each address in a new tab and wait for the tiles. Keep the script that takes them at `.geo/chicago/shots/shots.mjs`, and use the Chrome already on the Mac, with no browser download. The shots are a second look, not the gate: Joseph's own check still decides.
- Before judging any view, read the status line at the bottom left. If it says "Reconnecting…", the dev server is off and the page may show only its far tiles, which leave out most houses. Start the server and reload first. Houses also drop out at a distance when the page lowers its own quality: set Rendering to High.

## Review Focus

The eight inputs most likely to bite, each pinned by a test in the task named.

1. **A part with no height, a zero height, or an absurd one** (`height=4420`). Expected: no height means the part is ignored and its outline covers that ground; an absurd height is limited to 600 m. Task 3, `part_height`.
2. **A part whose inside point falls in two outlines, or in none.** Expected: an outline the data flags as having parts takes it over one that is not flagged, and among equals the smallest; a part in no outline is left out and counted. Task 3, `assign_parts`.
3. **Parts that cover their outline exactly.** Expected: no sliver of the outline is drawn at full height beside them. Task 3, `pieces`.
4. **A wall at, or just over, the section limit.** Expected: no section is shorter than one floor unless the whole wall is, no section's lit height passes 255 m, and no joint falls in the top 3.5 m of a lit height, where the shader draws its red beacon. Task 3, `sections`.
5. **A part with broken geometry.** Expected: it is repaired or skipped, the tile is still written, and the bake log has no `ERR` line. Task 4, the bake itself.
6. **A tower mapped twice: as a part of a podium's outline and as an outline of its own.** Expected: it is drawn once, from the part. An outline is only removed when parts at least as tall cover most of it, so a taller or wider building that merely overlaps a part stays. Task 3, `duplicates`.
7. **A roof shape without its measurements** (no `roof:height`, or a slope with no numeric direction). Expected: the part is drawn flat, and nothing is guessed. Task 3, `part_roof`.
8. **A sloped part tall enough to need two sections**, such as the Hancock's. Expected: the slope runs straight through the joint, with no gap or step. Task 3, `cut`.

---

### Task 1: Chicago's own recipe, output unchanged

Prove the copy is faithful before anything is changed in it.

**Files:**
- Create: `cities/chicago/bake.sh`
- Create: `cities/chicago/bake/bake.py` (a byte-for-byte copy of `tools/bake/bake.py`, plus a header comment)

**Interfaces:**
- Consumes: `tools/bake.sh` runs `cities/<CITY>/bake.sh` when it exists, with `CITY`, `ROOT`, `G`, `OUT` and `PYTHONPATH=tools/bake` set.
- Produces: `npm run bake` builds Chicago through `cities/chicago/bake.sh`. `BAKE_ONLY=core npm run bake` bakes only the central tiles (the engine script's own `core` option), for quick looks in later tasks.

- [ ] **Step 0 (read-only).** `git status` must be clean. Read `tools/bake.sh`, `tools/bake/world.sh`, `cities/boston/bake.sh`, and the first 30 lines of `tools/bake/bake.py`. Record the source commit: `git log -1 --format=%h -- tools/bake/bake.py`. Confirm `web/public/city/meta.json` says `"city":"chicago"` and version `ee1ad4af4d`.
- [ ] **Step 1: Record the baseline.** Hash every tile the engine recipe made, except the far-building tiles (`l/`), which the bake assembles in arrival order:

```bash
(cd web/public/city && find b m g f t -name '*.bin.gz' | sort | xargs shasum -a 256) > .geo/chicago/tiles-engine-recipe.sha256
wc -l .geo/chicago/tiles-engine-recipe.sha256
ls web/public/city/l | wc -l
```

- [ ] **Step 2: Create `cities/chicago/bake.sh`.** It is `tools/bake/world.sh` with two changes and a new header comment: the bake step runs `"$PY" $C/bake/bake.py "$G" "$OUT" ${BAKE_ONLY:-}`, and every other step keeps calling `tools/bake/`. Same environment (`.geo/venv-world`), same requirements file.
- [ ] **Step 3: Create `cities/chicago/bake/bake.py`.** Copy `tools/bake/bake.py` unchanged, then add one comment block above its docstring: where it was copied from, the source commit from Step 0, and "Chicago's changes are marked `# CHICAGO:` and listed here" with an empty list.
- [ ] **Step 4: Bake and compare.**

```bash
/usr/bin/time -l npm run bake > <scratchpad>/bake-task1.log 2>&1
grep -c ERR <scratchpad>/bake-task1.log
(cd web/public/city && find b m g f t -name '*.bin.gz' | sort | xargs shasum -a 256) | diff - .geo/chicago/tiles-engine-recipe.sha256 | wc -l
```

Expected: the log shows `cities/chicago/bake.sh` ran, `0` ERR lines, and `0` differing lines. If tiles differ, do not go on: count how many, and decode one differing tile both ways to see whether the bake is simply not byte-stable. Record what you find and stop for Joseph.
- [ ] **Step 5: Checks.** `npm test` and `npm run typecheck` pass. Browser check with Joseph at `http://localhost:5173`: the Loop looks as it did.
- [ ] **Step 6: Commit (Joseph).**

```bash
git add cities/chicago/bake.sh cities/chicago/bake && git commit -m "feat(chicago): give Chicago its own bake recipe, output unchanged"
```

---

### Task 2: Lift the height limit and settle the 255 m question

**Files:**
- Create: `cities/chicago/tests/skyline.test.ts`
- Modify: `cities/chicago/bake/bake.py` (one marked line)
- Create: `docs/superpowers/findings/2026-12-living-chicago-skyline.md`

**Interfaces:**
- Produces: `heights(tx, ty, name): number[]` in the test file, used again in Task 4. It reads `b/<tx>_<ty>.bin.gz` with `decodeTile`, finds `name` in `head.names`, and returns `(top - base) / 4` for every 7-value `info` record carrying that name. It returns `[]` when the tile does not hold the name.

- [ ] **Step 0 (read-only).** `git status` clean. Read `cities/chicago/bake/bake.py` around the line `h = float(np.clip(h, 2.6, 120))`, `tests/city.test.ts` lines 110 to 116, and `web/src/engine/buildings.ts` for how the fragment shader uses the height in `attr` (`H`) against `vH`. Confirm from `.geo/chicago/overture/building.parquet` that Two Prudential Plaza is recorded at 303 m with no parts, and which tile holds its centroid (the plan expects `b/0_0`).
- [ ] **Step 1: Write the failing test.** In `cities/chicago/tests/skyline.test.ts`, a `describe` skipped unless Chicago's tiles are installed (same condition as the engine's `baked city` block), with `heights()` and:

```ts
it('stands Two Prudential Plaza at its recorded 303 m', () => {
  const h = heights(0, 0, 'Two Prudential Plaza');
  expect(h.length).toBeGreaterThan(0);
  expect(Math.max(...h)).toBeCloseTo(303, 0);
});
```

- [ ] **Step 2: Run it.** `npm test`. Expected: this test fails with 120.
- [ ] **Step 3: Change the limit.** In the copy, the marked line becomes `h = float(np.clip(h, 2.6, 600))  # CHICAGO: limit was 120`. Add it to the header list.
- [ ] **Step 4: Bake** (full, as in Task 1 Step 4, log to `bake-task2.log`, `0` ERR lines). `npm test` passes.
- [ ] **Step 5: Browser check with Joseph, and the 255 m question.** Look at Two Prudential Plaza (303 m), Franklin Center North Tower (307 m) and the Aon Center (340 m). In this bake each is one plain block, so the only question is whether their windows stop partway up, near 255 m. Willis Tower will be a slab in this bake; that is expected and is fixed in Task 4. So is a square block named "Legal Sea Foods" rising to 152 m through Marina City 1: the data holds a wrong outline there, and Task 4 stops drawing it. Before Joseph looks, retake the reference shots into `.geo/chicago/shots/task2/` and show each beside its Task 1 pair.
- [ ] **Step 6: Record.** Start the findings file with a "Task 2" section: bake time and peak memory, tile size, what the shader reading said, and what the browser showed about windows above 255 m. If windows run to the top, say so plainly: Task 3 then drops `sections` and Task 4 draws every wall in one piece.
- [ ] **Step 7: Commit (Joseph).** Code first, then the findings:

```bash
git add cities/chicago/bake/bake.py cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): lift the building height limit to 600 m"
git add docs/superpowers/findings && git commit -m "docs(chicago): record the height limit and the 255 m check"
```

---

### Task 3: The skyline rules

Pure functions and their tests. No bake in this task.

**Files:**
- Create: `cities/chicago/bake/skyline.py`
- Create: `cities/chicago/bake/test_skyline.py`
- Modify: `cities/chicago/tests/skyline.test.ts`

**Interfaces (produces, used by Task 4).** Heights are metres above the building's ground. Geometry is shapely, in the bake's local metres.

```python
FLOORS = (2.9, 3.2, 3.4, 3.6, 3.5, 3.9, 4.6, 3.9, 3.3, 3.4)  # the shader's floor heights, in the bake's style order
MAX_H = 600.0
LIT = 255.0              # the most the tile's one height byte holds

def part_height(tags: dict) -> float | None: ...
def part_base(tags: dict) -> float: ...
def part_roof(tags: dict, base: float, top: float) -> tuple | None: ...
def assign_parts(outlines, flagged, parts) -> dict[int, list[int]]: ...
def duplicates(outlines, tops, hosts, parts) -> dict[int, int | None]: ...
def pieces(outline, outline_h: float, parts: list[tuple]) -> list[tuple]: ...
def floor_height(style: int, tint: int) -> float: ...
def sections(base: float, top: float, floor: float) -> list[tuple[float, float, float, float]]: ...
def solid(polygon, base, top, roof=None, below=0.0, underside=False) -> tuple[np.ndarray, np.ndarray]: ...
def cut(vertices, triangles, lo: float, hi: float) -> tuple[np.ndarray, np.ndarray]: ...
```

A part is **usable** when `part_height` gives a number and that number is above its `part_base`. Nine parts in the data have a height at or below their base; they are ignored like a part with no height.

- `part_height`: the first number in `height`; else `building:levels` × 3.2 + 1.2, the engine's own rule; else `None`. A result of 0 or less is `None`. A result above `MAX_H` is `MAX_H`.
- `part_base`: the first number in `min_height`; else `building:min_level` × 3.2; else `0.0`.
- `assign_parts`: a part belongs to the outline that contains its `representative_point()`. `flagged[i]` is true when the data says outline `i` has parts (Overture's `has_parts`). Where several outlines contain the point, the flagged ones come first, and the one of smallest area among those takes it; with none flagged, the smallest of all. A part in no outline is absent from the result. Returns outline index to part indices.
- `duplicates`: finds outlines that only repeat a tower already drawn from parts. `tops[i]` is the height the bake gives outline `i`; `hosts` is the result of `assign_parts`, already cut down to parts with a usable height; `parts` holds `(geometry, base, top)` for every part, indexed as `hosts` indexes them. An outline that is not a key of `hosts` is a duplicate when more than half of its area lies under the union of hosted parts with `base < tops[i]` and `top >= tops[i] - 1.0`. Returns each duplicate's index mapped to the index of the part it matches almost exactly (intersection area over union area of 0.9 or more; the best one), or to `None` when no single part matches. An outline that is not in the result is drawn as today. It reads only the first three items of each part, so parts that also carry a roof can be passed as they are.
- `part_roof`: `(kind, rise, direction)`, or `None` for a flat top. `kind` is `roof:shape` when it is `skillion` (one slope), `gabled` (a ridge) or `pyramidal`; any other shape is `None`. `rise` is the first number in `roof:height`, at most `top - base`; without one the result is `None`. For a skillion, `direction` is the number in `roof:direction`, the compass bearing the slope falls toward; without a number the result is `None`. For a gable it is `1.0` when `roof:orientation` is `across`, else `0.0`. For a pyramid it is `None`.
- `pieces`: `parts` holds `(geometry, base, top, roof)` for usable parts. Returns `(polygon, base, top, roof)` for every polygon of every part, then every polygon of `outline` minus the union of the parts, at `(0.0, outline_h, None)`. A remainder polygon under 4 m² is dropped. With no parts it returns the outline's polygons at `(0.0, outline_h, None)`. Invalid geometry is repaired with `buffer(0)`; anything still empty is skipped.
- `floor_height`: 3.8 when `tint` is 2, else `FLOORS[style]`. These are the `fh` values in `web/src/engine/buildings.ts`.
- `sections`: `(geom_base, geom_top, lit_base, lit_top)` per stacked section. The first two say where the wall is drawn. The last two are what the tile stores, so they decide where the shader puts windows, the roof edge and the red beacon.
  - The longest section is `floor(236 / floor) * floor`, a whole number of floors. A wall no taller than that is one section.
  - Section `k` starts at `base + k * longest`. A last section shorter than one floor is folded into the one below.
  - `lit_base` is three floors below `geom_base` (more for a short top section, see Task 3b), so the shader does not treat a joint, or the underside of a raised part, as street level. A first section that starts at the ground has `lit_base = 0`.
  - `lit_top` is `top` for the topmost section, and `lit_base + LIT` for every section below it. That puts the shader's roof edge and beacon above the joint, where nothing is drawn. Storing the joint itself would leave the red stripe that Task 2's findings describe.
- `solid`: one mesh for a piece: its walls, its top, and its underside when `underside` is true. Walls start at `base - below`. A flat top is at `top`. A skillion is at `top` on its uphill edge and falls evenly to `top - rise` on its downhill edge, measured across the polygon along the bearing. A gable has its ridge at `top` through the middle of the polygon's smallest enclosing rectangle, along the long side unless the direction is `1.0`, and falls evenly to `top - rise` at the rectangle's edges; the polygon is split along the ridge so the fold is real. A pyramid rises from `top - rise` at the edges to `top` at the centroid; if the centroid does not see every corner, or the polygon has holes, it is drawn flat at `top`. Triangles face outward.
- `cut`: the part of a mesh between two heights, as new triangles, split exactly at `lo` and `hi`. The cuts are left open, because the next section continues there.

- [ ] **Step 0 (read-only).** `git status` clean. Read Task 2's findings: `sections` stays. Read `extrude` in `cities/chicago/bake/bake.py` for the vertex and triangle layout, and confirm the ten `fh` values and tint 2's in `web/src/engine/buildings.ts`. Read `tools/bake/osm_extract.py` lines 60 to 90 for the shape of `L['part']` (a geometry and a dict of tags), and print from `.geo/chicago/osm/layers.pkl` five real parts and the Hancock's four skillions.
- [ ] **Step 1: Write the failing tests** in `cities/chicago/bake/test_skyline.py`: plain `assert`s in functions, run by `if __name__ == '__main__'`, printing one line per test and exiting non-zero on the first failure. Shapes are `shapely.geometry.box` squares; the last block also needs `numpy as np` and `Polygon`. The assertions:

```python
# part_height
assert part_height({'height': '442'}) == 442.0
assert part_height({'height': '156 m'}) == 156.0
assert abs(part_height({'building:levels': '10'}) - 33.2) < 1e-9
assert part_height({'building:part': 'yes'}) is None
assert part_height({'height': '0'}) is None
assert part_height({'height': '4420'}) == 600.0
# part_base
assert part_base({'min_height': '55'}) == 55.0
assert abs(part_base({'building:min_level': '5'}) - 16.0) < 1e-9
assert part_base({}) == 0.0
# assign_parts: outline 0 is box(0,0,100,100); outline 1 is box(10,10,30,30), inside it
assert assign_parts([o0, o1], [False, False], [box(12,12,20,20), box(60,60,70,70), box(500,500,510,510)]) == {1: [0], 0: [1]}
# the data's flag beats size: a flagged podium takes the part over the unflagged outline inside it
assert assign_parts([o0, o1], [True, False], [box(12,12,20,20)]) == {0: [0]}
# two flagged outlines: the smaller takes it
assert assign_parts([o0, o1], [True, True], [box(12,12,20,20)]) == {1: [0]}
# duplicates: a podium hosting four parts, and five outlines without parts
outs = [box(0,0,100,100), box(10,10,30,30), box(58,58,82,78), box(0,60,40,100), box(200,200,210,210), box(40,10,50,20)]
tops = [12.0, 150.0, 152.4, 74.6, 20.0, 30.0]
prts = [(box(10,10,30,30), 0.0, 150.0), (box(60,60,80,80), 0.0, 167.5), (box(0,60,30,100), 0.0, 46.0), (box(40,10,50,20), 38.0, 240.0)]
d = duplicates(outs, tops, {0: [0, 1, 2, 3]}, prts)
assert d == {1: 0, 2: None}
# 1: the same shape as part 0 and no taller, so it is that part.  2: three quarters under a taller part, matching none.
# 3: three quarters under a part, but the part is lower, so it stays.  4: under no part.  5: the part above it starts over its roof.
# part_roof: only what the data measures. Returns (kind, rise, direction)
assert part_roof({'roof:shape': 'skillion', 'roof:height': '343', 'roof:direction': '179'}, 0.0, 337.0) == ('skillion', 337.0, 179.0)
assert part_roof({'roof:shape': 'skillion', 'roof:height': '20', 'roof:direction': 'NW'}, 0.0, 50.0) is None
assert part_roof({'roof:shape': 'gabled', 'roof:height': '225'}, 0.0, 230.0) == ('gabled', 225.0, 0.0)
assert part_roof({'roof:shape': 'gabled', 'roof:height': '5', 'roof:orientation': 'across'}, 0.0, 30.0) == ('gabled', 5.0, 1.0)
assert part_roof({'roof:shape': 'pyramidal'}, 0.0, 50.0) is None
assert part_roof({'roof:shape': 'dome', 'roof:height': '10'}, 0.0, 50.0) is None
# pieces: a 20 m podium outline with one 100 m tower on a quarter of it
ps = pieces(box(0,0,40,40), 20.0, [(box(0,0,20,20), 0.0, 100.0, None)])
assert [(round(p.area), b, t) for p, b, t, _ in ps] == [(400, 0.0, 100.0), (1200, 0.0, 20.0)]
# pieces: parts cover the outline exactly, so nothing is left at outline height
ps = pieces(box(0,0,40,40), 442.0, [(box(0,0,40,20), 0.0, 442.0, None), (box(0,20,40,40), 0.0, 355.0, None)])
assert [(round(p.area), t) for p, b, t, _ in ps] == [(800, 442.0), (800, 355.0)]
# pieces: a part keeps its roof, and what is left of the outline is flat
ps = pieces(box(0,0,40,40), 20.0, [(box(0,0,20,20), 0.0, 100.0, ('pyramidal', 30.0, None))])
assert [r for *_, r in ps] == [('pyramidal', 30.0, None), None]
# pieces: no parts
assert [(round(p.area), b, t, r) for p, b, t, r in pieces(box(0,0,10,10), 30.0, [])] == [(100, 0.0, 30.0, None)]
# pieces: a bow-tie part does not raise
pieces(box(0,0,40,40), 20.0, [(Polygon([(0,0),(10,10),(10,0),(0,10)]), 0.0, 50.0, None)])
# floor_height: the shader's own numbers; tint 2 wins over the style
assert [floor_height(s, 0) for s in range(10)] == [2.9, 3.2, 3.4, 3.6, 3.5, 3.9, 4.6, 3.9, 3.3, 3.4]
assert floor_height(4, 2) == 3.8
# sections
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
# solid and cut
def area(v, t): return float(np.linalg.norm(np.cross(v[t][:,1] - v[t][:,0], v[t][:,2] - v[t][:,0]), axis=1).sum() / 2)
def width(v, t, z, axis): a, _ = cut(v, t, z, z + 0.01); return float(np.ptp(a[:, axis]))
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
```

- [ ] **Step 2: Hook it into `npm test`.** In `cities/chicago/tests/skyline.test.ts`, a block skipped unless `.geo/venv-world/bin/python` exists, with one test that runs `test_skyline.py` through `execFileSync` and fails on a non-zero exit.
- [ ] **Step 3: Run.** `npm test`. Expected: the new test fails, because `skyline.py` does not exist.
- [ ] **Step 4: Write `skyline.py`** to the interfaces above, with only what the bake already imports: numpy, shapely and `mapbox_earcut`. `assign_parts` uses one `shapely.STRtree` over the outlines and a `within` query for the parts' points; it has to be quick over 1.5 million outlines.
- [ ] **Step 5: Run.** `.geo/venv-world/bin/python cities/chicago/bake/test_skyline.py` prints every test passed. `npm test` and `npm run typecheck` pass.
- [ ] **Step 6: Check against the real data (read-only script in the scratchpad).** Run `assign_parts` over the real outlines and all 1,934 parts and print: parts assigned, parts left out, outlines hosting parts, and time taken. The design measured 1,898 assigned, 36 left out, 552 outlines. Then cut the result down to the usable parts. Measured: 1,648 parts have a height, 1,639 of them are above their base, and those are assigned to 458 outlines (1,625 assigned, 14 left out). Count the usable parts for which `part_roof` is not `None` (measured: 37, being 16 skillions, 18 gables and 3 pyramids; 36 assigned, on 17 outlines). Build every assigned part with `solid` and confirm that none raises, none is empty and none reaches above its `top`. Print the Hancock's east-west width at 10, 100, 200, 300 and 330 m (measured: 82, 73, 63, 53 and 50 m). Then use the usable parts to run `duplicates`, with `tops` from the bake's own height rule. Print how many duplicates there are, how many stand above 100 m, and every one with a name. The design measured about 30, 13 of them above 100 m, 15 matching one part, 8 of those named; its figure used a flat 9 m for outlines with no recorded height, so a small difference is expected. These must be in the list: "Legal Sea Foods" (152.4 m, at Marina City 1), NBC Tower, Streeter Place, and the unnamed 191 m outline inside Lake Point Tower. This one must not be: Joan and Paul Rubschlager Tower (74.6 m), which is two thirds under a part only 46 m tall. Report any difference; the file wins.
- [ ] **Step 7: Commit (Joseph).** Nothing here changes what a browser shows, so the browser check does not apply.

```bash
git add cities/chicago/bake/skyline.py cities/chicago/bake/test_skyline.py cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): add the skyline rules and their tests"
```

---

### Task 3b: Light short top sections like the tower they belong to

Added 28 December 2026, after a test render of six downtown towers with Task 3's rules in a separate copy.

**Why.** The engine reads a stored height above 42 m as an office and draws the red roof light only above 120 m. A short section on top of a tall tower stores only its own few metres. Willis Tower's 260 m corners store 37 m, so at night they get warm, brighter home windows and no roof light. Counted at a 3.4 m floor, 49 parts get home lighting this way and 51 whose top is above 120 m lose the roof light.

**Decision: Task 3's `sections` stays, and no engine file changes.** The same test tried the one-line shader fix from Living SF Bay Area (`if(H>254.5) H=4095.;`). It also runs windows to the top, but it removes the red roof light from everything over 255 m. The stacked sections showed no visible joint by day and keep the light. The line is still worth offering to Living Boston as a small pull request later, for cities that do not stack sections.

**Files:** modify `cities/chicago/bake/skyline.py` and `cities/chicago/bake/test_skyline.py`. Nothing else.

- [ ] **Step 0 (read-only).** `git status`: only this plan may be modified.
- [ ] **Step 1: Write the failing test.** Add before `test_solid_and_cut`:

```python
def test_short_sections():
    # a short top section still counts as part of a tall building: its stored height passes 120 when its top does
    s = sections(0.0, 260.0, 3.6)
    assert len(s) == 2 and s[1][:2] == (234.0, 260.0) and 121.0 <= s[1][3] - s[1][2] <= 255.0
    s = sections(200.0, 230.0, 3.4)
    assert len(s) == 1 and s[0][:2] == (200.0, 230.0) and 121.0 <= s[0][3] - s[0][2] <= 255.0
    # and one on a low building does not
    s = sections(30.0, 45.0, 3.4)
    assert s[0][2] >= 0.0 and s[0][3] - s[0][2] <= 45.0
```

Run `.geo/venv-world/bin/python cities/chicago/bake/test_skyline.py`. It must fail in `short_sections`.
- [ ] **Step 2: The rule.** In `skyline.py`, add above `SECTION`:

```python
TALL = 121.0            # a stored height from here up gets office lighting and the red roof light
```

and in `sections`, replace the line that starts `lit = 0.0 if g <= 0` with:

```python
        down = min(math.ceil((TALL - (t - g)) / floor), math.floor(g / floor))  # floors that make a short section count as part of a tall building
        lit = 0.0 if g <= 0 else g - max(3, down) * floor  # at least three, so a joint is not lit as street level
```

No existing assertion changes.
- [ ] **Step 3: Run.** All 10 Python tests, `npm test` and `npm run typecheck` pass.
- [ ] **Step 4: Commit (Joseph).** Nothing in a browser changes until Task 4's bake.

```bash
git add cities/chicago/bake/skyline.py cities/chicago/bake/test_skyline.py && git commit -m "fix(chicago): light short top sections like their tower"
```

---

### Task 4: Build towers from their parts

**Files:**
- Modify: `cities/chicago/bake/bake.py` (marked changes)
- Create: `cities/chicago/bake/changed_tiles.py`
- Modify: `cities/chicago/tests/skyline.test.ts`
- Modify: `docs/superpowers/findings/2026-12-living-chicago-skyline.md`

**Interfaces:**
- Consumes: everything Task 3 produced; `heights()` from Task 2; the baseline `.geo/chicago/tiles-engine-recipe.sha256` from Task 1.
- Produces: tiles in which a building with usable parts is drawn as `pieces(...)`, each piece as one `solid(...)` cut into `sections(...)`.

**What changes in the copy, each marked `# CHICAGO:` and listed in its header:**

1. `import skyline` beside the other imports.
2. After the Overture rows are loaded: read `L.get('part', [])` once into `(geometry, part_base, part_height, part_roof)` and build `HOST = skyline.assign_parts(bg, flagged, part_geometries)`, with `flagged` from the `has_parts` column the copy already reads. Drop parts that are not usable from `HOST`, then build `DUP = skyline.duplicates(bg, tops, HOST, parts)`. `tops` comes from the same height rule `building_tile` uses, moved into one function so both call it.
3. The limit line reads `skyline.MAX_H`.
4. In `building_tile`, a building whose index is in `DUP` is not drawn and gets no record. A building whose index is in `HOST` is drawn from `skyline.pieces(g, h, parts)`. All its pieces share one ground height `z0`, the lowest under the outline, and one style, chosen from the outline's area and its tallest piece's top. Any other building over 255 m (`skyline.LIT`) is drawn as its plain outline cut into `sections`, so its windows reach the top; three are: Two Prudential Plaza, 400 Lake Shore North Tower and One Bennett Park. Every other building is drawn exactly as today.
5. Each piece becomes one mesh, `skyline.solid(...)`, and one `skyline.cut(...)` of it per entry in `skyline.sections(base, top, skyline.floor_height(style, tint))`. `B.add` gets the cut mesh, `z0 + lit_base` as its base and `z0 + lit_top` as its top. A piece in a single section is not cut.
6. A piece that starts at the ground keeps the 4 m skirt (`below=4.0`), and its first section includes it. A piece whose base is above the ground gets no skirt and a closed underside.
7. Each piece gets its own `rec(...)`, from `z0 + base` to `z0 + top`. Its name is the building's, unless a duplicate outline with a name matches that part in `DUP`: then it is that outline's name.
8. A piece's top comes only from its part's roof. The engine's guessed pitched roofs for small houses are never put on a piece.
9. The middle and far tiles get the same cut meshes, with the same lit base and lit top, in place of `emit_mid`'s simplified box, which would turn Marina City's round towers square and the Hancock's slopes upright. `emit_mid` still serves every building without parts. The far tiles matter up close as well: they go on casting shadows where nearer tiles are drawn, so an old block left in one puts the new tower in its shade (seen in the test render of 28 December).

- [ ] **Step 0 (read-only).** `git status` clean. Read `building_tile` in the copy from its start to where it writes the `b` and `m` tiles, plus `extrude`, `emit_mid`, `rec` and `BMesh.add`, and how the copy works out a building's height when none is recorded. From the data, confirm the tile and the part heights for each test building below, and the tile that holds NBC Tower and the "Legal Sea Foods" outline; where the file differs from the plan, the file wins and the test takes the file's numbers.
- [ ] **Step 1: Write the failing tests** in the baked block of `cities/chicago/tests/skyline.test.ts`. `near(h, x)` is true when some record is within 1 m of `x`.

```ts
it('gives Willis Tower its 442 m tube and its setbacks', () => {
  const h = heights(-1, 0, 'Willis Tower');
  for (const x of [442, 355, 260, 200]) expect(near(h, x)).toBe(true);
  expect(Math.max(...h)).toBeLessThanOrEqual(528);
});
it('stands the Hancock and the Aon Center at their part heights', () => {
  expect(near(heights(0, 2, '875 N Michigan'), 343.7)).toBe(true);
  expect(near(heights(0, 0, 'Aon Center'), 346)).toBe(true);
});
it('raises towers whose outline is only a podium', () => {
  expect(near(heights(0, 1, 'Marina City 1'), 179.2)).toBe(true);
  expect(near(heights(1, 1, 'St. Regis Chicago'), 349)).toBe(true);
  expect(near(heights(1, 1, 'Lake Point Tower'), 197.5)).toBe(true);
  expect(near(heights(1, 1, 'Lake Point Tower'), 12)).toBe(true);
});
it('still stands Two Prudential Plaza at 303 m', () => expect(Math.max(...heights(0, 0, 'Two Prudential Plaza'))).toBeCloseTo(303, 0));
it('draws a tower that is mapped twice only once, under the right name', () => {
  expect(heights(0, 1, 'Legal Sea Foods')).toEqual([]);
  expect(heights(0, 1, 'NBC Tower')).toHaveLength(1);
  expect(near(heights(0, 1, 'NBC Tower'), 151.5)).toBe(true);
});
it.each(['b', 'm'])('narrows the Hancock toward its roof in the %s tile', (kind) => {
  expect(widthBetween(kind, 0, 2, '875 N Michigan', -5, 5)).toBeGreaterThan(78);
  const top = widthBetween(kind, 0, 2, '875 N Michigan', 325, 345);
  expect(top).toBeGreaterThan(45);
  expect(top).toBeLessThan(55);
});
```

`widthBetween(kind, tx, ty, name, lo, hi)` is a new helper beside `heights()`. It takes the box around the records that carry the name, from the `b` tile, and returns the east-west spread in metres of the `kind` tile's vertices that lie inside that box and between `lo` and `hi` metres above the lowest record's base. Positions in `s.p` are sixteenths of a metre: east, up, south, then a fourth value that is not used here. Measured from the data: 83 m at the base and 49.5 m near the roof.

The plan expects NBC Tower and the "Legal Sea Foods" outline in `b/0_1`; Step 0 confirms it.

A stacked section must not split a record: `rec` is called once per piece, not once per section.
- [ ] **Step 2: Run.** `npm test`. Expected: Two Prudential passes and every other new test fails.
- [ ] **Step 3: Make the marked changes,** one edit at a time. While iterating, `BAKE_ONLY=core npm run bake` bakes the central tiles only.
- [ ] **Step 4: Write `cities/chicago/bake/changed_tiles.py`.** Run with the bake's Python. It hashes `b`, `m`, `g`, `f` and `t` tiles and compares them with the Task 1 baseline. It also compares the far-building tiles (`l`) with the copies in `.geo/chicago/tiles-engine-recipe/l/`, by their triangles in any order, because the bake writes them in arrival order. It prints: tiles changed per folder; and every changed `b`, `m` or `l` tile that holds neither a building with parts nor one recorded above 120 m. It exits non-zero if `g`, `f` or `t` changed at all, or if that last list is not empty.
- [ ] **Step 5: Full bake** (log to `bake-task4.log`, `0` ERR lines), then:

```bash
.geo/venv-world/bin/python cities/chicago/bake/changed_tiles.py
npm test && npm run typecheck
```

Expected: `changed_tiles.py` exits 0, and every test passes.
- [ ] **Step 6: Reference shots, then the browser check with Joseph.** Retake the reference shots into `.geo/chicago/shots/task4/` and show each beside its Task 1 and Task 2 pair. Then, close up: Willis Tower, the Hancock, Marina City (two round towers, no square block), the Aon Center, the St. Regis, Lake Point Tower. The Hancock's taper and Chase Tower's sweep, with no step partway up. Windows to the top of Willis by day, and at night a red light only at the roof. A raised part seen from below shows a closed underside. The skyline from the Whole city view, where the far tiles are used. One block of ordinary houses, unchanged. Tribune Tower, to see the known limit. Open each position in a fresh tab.
- [ ] **Step 7: Record** in the findings file, "Task 4": bake time, peak memory and tile size against the first bake's 31 minutes, 4.8 GB and 193 MB; tiles changed; parts used, sloped, ignored and left out; the outlines not drawn as duplicates, by name and height; the buildings above 120 m whose outline remainder is over 500 m², by name, for the landmark review; what Joseph saw.
- [ ] **Step 8: Commit (Joseph).**

```bash
git add cities/chicago/bake cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): build towers from their mapped parts"
git add docs/superpowers/findings && git commit -m "docs(chicago): record skyline first-pass findings"
```

---

### Task 4b: Small roof lights in place of the red bands

Added 28 December 2026. Joseph asked why every tall building has red lights at the top, and picked small lights over none and over the bands from test pictures of the same view.

**Why.** The engine paints the top 3.5 m of every wall over 120 m solid red at night, as an aircraft warning light. Boston has few walls that tall. Chicago has many, and since Task 4 each setback has a top of its own, so the skyline is outlined in red. Real warning lights are small points.

**One engine file, by Joseph's choice.** The colour is drawn in the shader, so no city file can change it. This is the only engine edit in this plan. It is a commit of its own, holding nothing else, so that it can be offered to Living Boston by cherry-pick as `CONTRIBUTING.md` describes. The rule in `CLAUDE.md` stands for everything else.

**Files:** modify `web/src/engine/buildings.ts` (one line) and `docs/superpowers/findings/2026-12-living-chicago-skyline.md`. No bake: the tiles do not change.

- [ ] **Step 0 (read-only).** `git status`: only this plan may be modified. Find the line under "aviation beacons on the tallest roofs" in `web/src/engine/buildings.ts`. It must be exactly:

```glsl
  if(H>120.&&vH>H-3.5&&up<.5) c+=vec3(1.,.05,.02)*uLamps*.22*(.35+.65*smoothstep(-.2,.8,sin(uTime*1.6+r*20.)));
```

- [ ] **Step 1: Replace that line** with:

```glsl
  if(H>120.&&vH>H-3.5&&up<.5){ float bt=floor(atan(N.x,-N.z)*162.97466+.5)/162.97466; float bu=(fract(dot(vP.xz,vec2(cos(bt),sin(bt)))/16.)-.5)*16.;
    float bd=length(vec2(bu,vH-H+1.)); c+=vec3(1.,.05,.02)*uLamps*.9*(1.-smoothstep(.5+px*.3,.6+px*1.2,bd))/max(1.,px)*(.35+.65*smoothstep(-.2,.8,sin(uTime*1.6+r*20.))); }
```

A light is about 1 m across, every 16 m along the wall, 1 m below the top. It keeps the old pulse and the old 120 m threshold. `th` and `u` are worked out again because they are local to the block above. Far away, `px` keeps a light at least about a pixel wide and dims it to match.
- [ ] **Step 2: Run** `npm test`, `npm run typecheck` and `npm run build`. All pass. No test covers the shader's colours, so the browser check is the test.
- [ ] **Step 3: Browser check with Joseph.** Start the dev server. At night: Willis Tower, Marina City and the lakefront skyline, close and far. No red bands, small red lights along the tall roofs, no shimmer as the view moves, no error in the browser console. By day: nothing changed. A narrow wall can have no light of its own; that is expected. If the red dashes by East Kinzie Street are gone, say so.
- [ ] **Step 4: Record** in the findings file, "Task 4b": the change, that it is an engine edit, and what Joseph saw. Stop the dev server.
- [ ] **Step 5: Commit (Joseph).**

```bash
git add web/src/engine/buildings.ts && git commit -m "fix(engine): draw roof warning lights as points, not bands"
git add docs/superpowers && git commit -m "docs(chicago): add and record the roof light task"
```

---

### Task 5: Landmark finishes

The shapes are right after Task 4. This task gives the best-known towers a finish close to their real one, through the setting the engine already offers. No code changes.

**Files:**
- Modify: `cities/chicago/bake.json` (one new key)
- Modify: `cities/chicago/tests/skyline.test.ts`
- Modify: `docs/superpowers/findings/2026-12-living-chicago-skyline.md`

**Interfaces:**
- Consumes: `landmarks` in `bake.json`, a list of `[pattern, style, tint]`. The bake tries the patterns in order against the building's name, ignoring case, and the first match wins.

- [ ] **Step 0 (read-only).** `git status` clean. Read `LANDMARKS` and `landmark()` in `cities/chicago/bake/bake.py`, and the `tint` rules in `web/src/engine/buildings.ts`. Run each pattern below against the names in `.geo/chicago/overture/building.parquet` and print every match with its area. Each name must match exactly one building in the frame; a second match is a different building with the same name, so stop and say so.
- [ ] **Step 1: Write the failing test.** In the baked block, decode `b/-1_0`, `b/0_2` and `b/0_0`, and check that the vertices inside the records of Willis Tower and of 875 N Michigan carry style 5 and tint 2 in `s.a` (style, random, height, tint), and the Aon Center's carry style 3 and tint 9. Use only vertices more than 100 m above the record's base, so a neighbour inside the same box does not count.
- [ ] **Step 2: Run it.** `npm test`. Expected: it fails, because the styles are picked at random today.
- [ ] **Step 3: Add the list** to `cities/chicago/bake.json`:

```json
"landmarks": [
  ["^(Willis Tower|875 N Michigan|330 North Wabash|Kluczynski Federal Building|Dirksen Federal Building and US Courthouse|Lake Point Tower)$", "glass", 2],
  ["^(Aon Center|Wrigley Building)$", "stone", 9],
  ["^(Trump International Hotel & Tower Chicago|St\\. Regis Chicago)$", "glass", 0],
  ["^(Chase Tower|One Prudential Plaza|Tribune Tower|Merchandise Mart|Chicago Board of Trade Building|311 South Wacker Drive)$", "stone", 0],
  ["^Marina City [12]$", "concrete", 0],
  ["^Pendry Chicago$", "stone", 5]
]
```

| Finish | What it looks like | Why these |
| --- | --- | --- |
| `glass`, 2 | Dark blue mirrored glass, the darkest the engine has | Black or dark bronze towers |
| `stone`, 9 | White | White granite and white terra cotta |
| `glass`, 0 | Plain glass | Glass towers |
| `stone`, 0 | Pale stone | Granite and limestone |
| `concrete`, 0 | Concrete | Marina City |
| `stone`, 5 | Dark green | The Carbide and Carbon Building, now the Pendry |

The Daley Center (rust brown) and 333 South Wabash (red) are left out: the engine has no finish near either. The list is a first choice for Joseph to judge against photographs.
- [ ] **Step 4: Bake** (log to `bake-task5.log`, `0` ERR lines). `npm test` and `npm run typecheck` pass, and `changed_tiles.py` exits 0.
- [ ] **Step 5: Reference shots, then the browser check with Joseph.** Retake the shots into `.geo/chicago/shots/task5/`, each beside its Task 4 pair. Joseph looks at each named building by day and at night, and at the skyline from the lake. A finish that looks wrong is changed or removed from the list.
- [ ] **Step 6: Record** in the findings file, "Task 5": the final list, what Joseph changed, and which buildings need a finish the engine lacks.
- [ ] **Step 7: Commit (Joseph).**

```bash
git add cities/chicago/bake.json cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): give the landmark towers their own finishes"
git add docs/superpowers/findings && git commit -m "docs(chicago): record the landmark finishes"
```

---

### Task 6: The LiDAR test

A look, not a build. No code from this task is committed; its pictures and numbers are.

**Files:**
- Create (scratch, git-ignored): `.geo/chicago/lidar-test/`
- Create: `docs/superpowers/findings/img/lidar-test-*.png` (six at most)
- Modify: `docs/superpowers/findings/2026-12-living-chicago-skyline.md`

- [ ] **Step 0 (read-only).** `git status` clean. Read `cities/boston/bake/fetch_hag.py` and `cities/boston/bake/rasters.py`: Boston reads the USGS 3DEP height-above-ground grid (2 m) from Microsoft's Planetary Computer.
- [ ] **Step 1: Coverage.** Search the same catalog (`3dep-lidar-hag`) for a box around downtown and Soldier Field, about `[-87.66, 41.85, -87.60, 41.91]`. Print each item's id and bounds. Expected: items from `USGS_LPC_IL_4County_Cook_2017_LAS_2019`. If the box returns nothing, widen it to `[-87.70, 41.80, -87.55, 41.95]` before concluding: one narrow search during planning came back empty and a wider one did not. If no item covers the four buildings, record that and stop.
- [ ] **Step 2: Fetch** only the items that cover 875 N Michigan, Willis Tower, Two Prudential Plaza and Soldier Field, into the scratch folder. Say how many and how large before downloading.
- [ ] **Step 3: Numbers.** For each building, inside its Overture outline: the grid's 50th, 95th and highest value, beside the recorded and part heights. For the Hancock, the width of the roofline at 100 m, 200 m and 300 m, which shows whether the taper is in the data, beside the widths its mapped parts give (73, 63 and 53 m). For Two Prudential Plaza, the area above 200, 230, 260 and 290 m, which shows whether its stepped, pointed crown is there.
- [ ] **Step 4: The 2022 survey.** Check whether the 2022 Cook County surface model on the Illinois State Geological Survey's server, linked in the spec, answers for a small box around each building. If it does, take the same numbers and set them beside 2017's. Stay in the scratch folder and publish nothing drawn from it: its terms are not confirmed, so its pictures stay out of the repository and only the comparison is recorded. If it does not answer, say so and go on.
- [ ] **Step 5: Pictures.** For each building, from the 2017 grid, a shaded top view and an oblique view drawn from the grid alone, as PNGs. Use what the bake's environment has; add nothing to the engine's requirements.
- [ ] **Step 6: Record** a "Task 6: LiDAR test" section: coverage, the numbers, the pictures, the survey's date against each building's, and a plain answer to four questions: do the tiles cover downtown, does a 2 m grid give clean shapes or lumpy ones, how far are its heights from the recorded ones, and does either survey show Two Prudential's crown.
- [ ] **Step 7: Commit (Joseph).**

```bash
git add docs/superpowers/findings && git commit -m "docs(chicago): record the LiDAR test"
```

## After this plan

- Levels 2 and 3 in the spec (measured heights for every building; roofs shaped by the LiDAR surface) get their own design, written from Task 6.
- For the landmark review, from Task 4: Soldier Field's stands, drawn from rough mapped heights (60, 50, 30 and 20 m) with no slope; speckled windows where two source outlines overlap (probably Lake & Wells and River City); and the list in the findings file.
- The roof lights, the height limit, the unused parts, the one-byte height and the missing finishes (a true black, a rust brown, a red) are offered to Living Boston as an issue each, then small pull requests, on a branch from `upstream/main` as its `CONTRIBUTING.md` asks.
- `docs/superpowers/plans/2026-12-12-living-chicago-phases-1-3.md` resumes at its Task 4.
