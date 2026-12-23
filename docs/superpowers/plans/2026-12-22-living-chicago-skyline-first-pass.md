# Living Chicago, Skyline First Pass: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans, one task per session. Joseph approves every edit individually. Steps use checkbox (`- [ ]`) syntax for tracking. `CLAUDE.md` overrides the skill wherever they differ: work on `main`, no branch, no progress file in the repo.

**Goal:** Chicago's towers stand at their recorded heights and take their shape from their mapped parts, built by Chicago's own bake recipe inside `cities/chicago/`.

**Architecture:** `cities/chicago/bake.sh` runs the engine's shared bake steps unchanged and swaps one: the bake script is `cities/chicago/bake/bake.py`, a copy of the engine's with a handful of marked changes. All new logic is in `cities/chicago/bake/skyline.py`, pure functions with their own tests. The tile format does not change. No engine file is edited.

**Tech Stack:** Python 3.12 in the bake's own environment (`.geo/venv-world/bin/python`: numpy, shapely, duckdb, rasterio, scipy, pillow), Vitest for the tests `npm test` runs. No new dependencies.

**Spec:** the "Skyline first pass" section of `docs/superpowers/specs/2026-12-11-living-chicago-design.md`. Read it with this plan. Findings that led to it: `docs/superpowers/findings/2026-12-living-chicago-phases-1-3.md`, engine findings 1 and 2.

**Kick-off prompt for each session:** `Do Skyline Task <N> only, starting with Step 0.`

## Global Constraints

- Everything in `CLAUDE.md` applies: one task per session, Step 0 read-only with a clean `git status`, one edit at a time for Joseph's approval, Joseph commits and pushes, no `Co-Authored-By` line, an end-of-task report.
- Create or change files only under `cities/chicago/` and `docs/superpowers/`. Never edit `tools/`, `server/`, `shared/`, `web/`, `cities/boston/`, `cities/seattle/`, `README.md` or `package.json`. Copying a file out of `tools/` is not editing it.
- Where this plan and a file disagree, the file wins. Say so and go on from the file.
- The engine's bake script is copied as it stood at the fork point, `a0ba8ba`. Step 0 of Task 1 runs `git log -1 --format=%h -- tools/bake/bake.py`, which returns the last commit that changed the file, `4c909b4`; the file is the same at both.
- Heights and shapes come from the data. No height, footprint or position is invented or hand-entered.
- The tile format is not changed. `web/src/engine/codec.ts` must decode every tile as it does today.
- A full bake takes up to 35 minutes and about 5 GB of memory (the first took 31 minutes, 16 of them downloads that are now cached). Run it in the background with its log in the scratchpad, and check the log for `ERR` lines: the bake catches a failed tile, prints `ERR` and carries on without it.
- A bake overwrites `web/public/city`. Before the first bake of Task 1, the tiles there are the engine recipe's output of 20 December and are the baseline.
- Scratch files, logs and screenshots go in the session scratchpad or under `.geo/chicago/` (git-ignored), never elsewhere in the repo.
- Stop the dev server at the end of any task that started it, and say so in the report.
- Reference shots. Skyline Task 1 photographed seven fixed views with Playwright into `.geo/chicago/shots/task1/`; `report.json` there lists each view's address and settings (Light at 12:00 PM, Summer preview, one street view also at real time). Tasks 2 and 4 retake the same views into `.geo/chicago/shots/task<N>/` after their bake and show Joseph each pair side by side before his own browser check. Open each address in a new tab and wait for the tiles. Keep the script that takes them at `.geo/chicago/shots/shots.mjs`, and use the Chrome already on the Mac, with no browser download. The shots are a second look, not the gate: Joseph's own check still decides.

## Review Focus

The six inputs most likely to bite, each pinned by a test in the task named.

1. **A part with no height, a zero height, or an absurd one** (`height=4420`). Expected: no height means the part is ignored and its outline covers that ground; an absurd height is limited to 600 m. Task 3, `part_height`.
2. **A part whose inside point falls in two outlines, or in none.** Expected: an outline the data flags as having parts takes it over one that is not flagged, and among equals the smallest; a part in no outline is left out and counted. Task 3, `assign_parts`.
3. **Parts that cover their outline exactly.** Expected: no sliver of the outline is drawn at full height beside them. Task 3, `pieces`.
4. **A wall at, or just over, the section limit.** Expected: no section is shorter than one floor, and no section's lit height passes 255 m. Task 3, `sections`.
5. **A part with broken geometry.** Expected: it is repaired or skipped, the tile is still written, and the bake log has no `ERR` line. Task 4, the bake itself.
6. **A tower mapped twice: as a part of a podium's outline and as an outline of its own.** Expected: it is drawn once, from the part. An outline is only removed when parts at least as tall cover most of it, so a taller or wider building that merely overlaps a part stays. Task 3, `duplicates`.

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
FLOOR = 3.3              # the shader's default floor height
SECTION = 72 * FLOOR     # 237.6 m: the tallest wall drawn as one section
LAP = 3 * FLOOR          # 9.9 m: how far below its geometry an upper section's lit base sits
MAX_H = 600.0

def part_height(tags: dict) -> float | None: ...
def part_base(tags: dict) -> float: ...
def assign_parts(outlines, flagged, parts) -> dict[int, list[int]]: ...
def duplicates(outlines, tops, hosts, parts) -> dict[int, int | None]: ...
def pieces(outline, outline_h: float, parts: list[tuple]) -> list[tuple]: ...
def sections(base: float, top: float) -> list[tuple[float, float, float]]: ...
```

- `part_height`: the first number in `height`; else `building:levels` × 3.2 + 1.2, the engine's own rule; else `None`. A result of 0 or less is `None`. A result above `MAX_H` is `MAX_H`.
- `part_base`: the first number in `min_height`; else `building:min_level` × 3.2; else `0.0`.
- `assign_parts`: a part belongs to the outline that contains its `representative_point()`. `flagged[i]` is true when the data says outline `i` has parts (Overture's `has_parts`). Where several outlines contain the point, the flagged ones come first, and the one of smallest area among those takes it; with none flagged, the smallest of all. A part in no outline is absent from the result. Returns outline index to part indices.
- `duplicates`: finds outlines that only repeat a tower already drawn from parts. `tops[i]` is the height the bake gives outline `i`; `hosts` is the result of `assign_parts`, already cut down to parts with a usable height; `parts` holds `(geometry, base, top)` for every part, indexed as `hosts` indexes them. An outline that is not a key of `hosts` is a duplicate when more than half of its area lies under the union of hosted parts with `base < tops[i]` and `top >= tops[i] - 1.0`. Returns each duplicate's index mapped to the index of the part it matches almost exactly (intersection area over union area of 0.9 or more; the best one), or to `None` when no single part matches. An outline that is not in the result is drawn as today.
- `pieces`: `parts` holds `(geometry, base, top)` for parts with a usable height. Returns `(polygon, base, top)` for every polygon of every part, then every polygon of `outline` minus the union of the parts, at `(0.0, outline_h)`. A remainder polygon under 4 m² is dropped. With no parts it returns the outline's polygons at `(0.0, outline_h)`. Invalid geometry is repaired with `buffer(0)`; anything still empty is skipped.
- `sections`: `(geom_base, geom_top, lit_base)` per stacked section. One section `(base, top, base)` when `top - base <= SECTION`. Otherwise section `k` runs from `base + k * SECTION` to the next boundary or `top`, with `lit_base = geom_base - LAP` for `k >= 1`. A last section shorter than `FLOOR` is folded into the one below.

- [ ] **Step 0 (read-only).** `git status` clean. Read Task 2's findings. If windows ran to the top above 255 m, leave `sections` out of this task and tell Joseph. Read `tools/bake/osm_extract.py` lines 60 to 90 for the shape of `L['part']` (a geometry and a dict of tags), and print five real parts from `.geo/chicago/osm/layers.pkl`.
- [ ] **Step 1: Write the failing tests** in `cities/chicago/bake/test_skyline.py`: plain `assert`s in functions, run by `if __name__ == '__main__'`, printing one line per test and exiting non-zero on the first failure. Shapes are `shapely.geometry.box` squares. The assertions:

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
# pieces: a 20 m podium outline with one 100 m tower on a quarter of it
ps = pieces(box(0,0,40,40), 20.0, [(box(0,0,20,20), 0.0, 100.0)])
assert [(round(p.area), b, t) for p, b, t in ps] == [(400, 0.0, 100.0), (1200, 0.0, 20.0)]
# pieces: parts cover the outline exactly, so nothing is left at outline height
ps = pieces(box(0,0,40,40), 442.0, [(box(0,0,40,20), 0.0, 442.0), (box(0,20,40,40), 0.0, 355.0)])
assert [(round(p.area), t) for p, b, t in ps] == [(800, 442.0), (800, 355.0)]
# pieces: no parts
assert [(round(p.area), b, t) for p, b, t in pieces(box(0,0,10,10), 30.0, [])] == [(100, 0.0, 30.0)]
# pieces: a bow-tie part does not raise
pieces(box(0,0,40,40), 20.0, [(Polygon([(0,0),(10,10),(10,0),(0,10)]), 0.0, 50.0)])
# sections
assert sections(0.0, 100.0) == [(0.0, 100.0, 0.0)]
assert sections(55.0, 167.5) == [(55.0, 167.5, 55.0)]
s = sections(0.0, 442.0)
assert len(s) == 2 and abs(s[0][1] - 237.6) < 1e-6 and abs(s[1][2] - 227.7) < 1e-6 and s[1][1] == 442.0
assert len(sections(0.0, 238.0)) == 1
assert all(top - lit <= 255.0 for b in (0.0, 55.0) for _, top, lit in sections(b, b + 527.0))
```

- [ ] **Step 2: Hook it into `npm test`.** In `cities/chicago/tests/skyline.test.ts`, a block skipped unless `.geo/venv-world/bin/python` exists, with one test that runs `test_skyline.py` through `execFileSync` and fails on a non-zero exit.
- [ ] **Step 3: Run.** `npm test`. Expected: the new test fails, because `skyline.py` does not exist.
- [ ] **Step 4: Write `skyline.py`** to the interfaces above. `assign_parts` uses one `shapely.STRtree` over the outlines and a `within` query for the parts' points; it has to be quick over 1.5 million outlines.
- [ ] **Step 5: Run.** `.geo/venv-world/bin/python cities/chicago/bake/test_skyline.py` prints every test passed. `npm test` and `npm run typecheck` pass.
- [ ] **Step 6: Check against the real data (read-only script in the scratchpad).** Run `assign_parts` over the real outlines and all 1,934 parts and print: parts assigned, parts left out, outlines hosting parts, and time taken. The design measured 1,898 assigned, 36 left out, 552 outlines. Then cut the result down to the 1,648 parts with a usable height (measured: 1,634 assigned to 459 outlines, 14 left out) and run `duplicates`, with `tops` from the bake's own height rule. Print how many duplicates there are, how many stand above 100 m, and every one with a name. The design measured about 30, 13 of them above 100 m, 15 matching one part, 8 of those named; its figure used a flat 9 m for outlines with no recorded height, so a small difference is expected. These must be in the list: "Legal Sea Foods" (152.4 m, at Marina City 1), NBC Tower, Streeter Place, and the unnamed 191 m outline inside Lake Point Tower. This one must not be: Joan and Paul Rubschlager Tower (74.6 m), which is two thirds under a part only 46 m tall. Report any difference; the file wins.
- [ ] **Step 7: Commit (Joseph).** Nothing here changes what a browser shows, so the browser check does not apply.

```bash
git add cities/chicago/bake/skyline.py cities/chicago/bake/test_skyline.py cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): add the skyline rules and their tests"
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
- Produces: tiles in which a building with usable parts is drawn as `pieces(...)`, each piece as `sections(...)`.

**What changes in the copy, each marked `# CHICAGO:` and listed in its header:**

1. `import skyline` beside the other imports.
2. After the Overture rows are loaded: read `L.get('part', [])` once into `(geometry, part_base, part_height)` and build `HOST = skyline.assign_parts(bg, flagged, part_geometries)`, with `flagged` from the `has_parts` column the copy already reads. Drop parts without a usable height from `HOST`, then build `DUP = skyline.duplicates(bg, tops, HOST, parts)`. `tops` comes from the same height rule `building_tile` uses, moved into one function so both call it.
3. The limit line reads `skyline.MAX_H`.
4. In `building_tile`, a building whose index is in `DUP` is not drawn and gets no record. A building whose index is in `HOST` is drawn from `skyline.pieces(g, h, parts)`. Any other building is drawn exactly as today.
5. Each piece is drawn per `skyline.sections(base, top)`: geometry from `z0 + geom_base` to `z0 + geom_top`; `B.add` and the middle-detail mesh get `z0 + lit_base` as the base. Only a section starting at the ground keeps the 4 m skirt below it.
6. A piece whose base is above the ground gets a closed underside.
7. Each piece gets its own `rec(...)`, from `z0 + base` to `z0 + top`. Its name is the building's, unless a duplicate outline with a name matches that part in `DUP`: then it is that outline's name.
8. Pieces are never given pitched roofs.
9. `emit_mid` takes the same base and lit base, so the middle and far tiles show the same shapes.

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
```

The plan expects NBC Tower and the "Legal Sea Foods" outline in `b/0_1`; Step 0 confirms it.

A stacked section must not split a record: `rec` is called once per piece, not once per section.
- [ ] **Step 2: Run.** `npm test`. Expected: the first three fail, Two Prudential passes, and the last fails because "Legal Sea Foods" still has a record.
- [ ] **Step 3: Make the marked changes,** one edit at a time. While iterating, `BAKE_ONLY=core npm run bake` bakes the central tiles only.
- [ ] **Step 4: Write `cities/chicago/bake/changed_tiles.py`.** Run with the bake's Python. It hashes `b`, `m`, `g`, `f` and `t` tiles, compares them with the Task 1 baseline, and prints: tiles changed per folder; and every changed `b` or `m` tile that holds neither a building with parts nor one recorded above 120 m. It exits non-zero if `g`, `f` or `t` changed at all, or if that last list is not empty.
- [ ] **Step 5: Full bake** (log to `bake-task4.log`, `0` ERR lines), then:

```bash
.geo/venv-world/bin/python cities/chicago/bake/changed_tiles.py
npm test && npm run typecheck
```

Expected: `changed_tiles.py` exits 0, and every test passes.
- [ ] **Step 6: Reference shots, then the browser check with Joseph.** Retake the reference shots into `.geo/chicago/shots/task4/` and show each beside its Task 1 and Task 2 pair. Then, close up: Willis Tower, the Hancock, Marina City (two round towers, no square block), the Aon Center, the St. Regis, Lake Point Tower. Windows to the top of Willis. A raised part seen from below shows a closed underside. The skyline from the Whole city view, where the far tiles are used. One block of ordinary houses, unchanged. Tribune Tower, to see the known limit. Open each position in a fresh tab.
- [ ] **Step 7: Record** in the findings file, "Task 4": bake time, peak memory and tile size against the first bake's 31 minutes, 4.8 GB and 193 MB; tiles changed; parts used, ignored and left out; the outlines not drawn as duplicates, by name and height; the buildings above 120 m whose outline remainder is over 500 m², by name, for the landmark review; what Joseph saw.
- [ ] **Step 8: Commit (Joseph).**

```bash
git add cities/chicago/bake cities/chicago/tests/skyline.test.ts && git commit -m "feat(chicago): build towers from their mapped parts"
git add docs/superpowers/findings && git commit -m "docs(chicago): record skyline first-pass findings"
```

---

### Task 5: The LiDAR test

A look, not a build. No code from this task is committed; its pictures and numbers are.

**Files:**
- Create (scratch, git-ignored): `.geo/chicago/lidar-test/`
- Create: `docs/superpowers/findings/img/lidar-test-*.png` (six at most)
- Modify: `docs/superpowers/findings/2026-12-living-chicago-skyline.md`

- [ ] **Step 0 (read-only).** `git status` clean. Read `cities/boston/bake/fetch_hag.py` and `cities/boston/bake/rasters.py`: Boston reads the USGS 3DEP height-above-ground grid (2 m) from Microsoft's Planetary Computer.
- [ ] **Step 1: Coverage.** Search the same catalog (`3dep-lidar-hag`) for a box around downtown and Soldier Field, about `[-87.66, 41.85, -87.60, 41.91]`. Print each item's id and bounds. Expected: items from `USGS_LPC_IL_4County_Cook_2017_LAS_2019`. If the box returns nothing, widen it to `[-87.70, 41.80, -87.55, 41.95]` before concluding: one narrow search during planning came back empty and a wider one did not. If no item covers the three buildings, record that and stop.
- [ ] **Step 2: Fetch** only the items that cover 875 N Michigan, Willis Tower and Soldier Field, into the scratch folder. Say how many and how large before downloading.
- [ ] **Step 3: Numbers.** For each building, inside its Overture outline: the grid's 50th, 95th and highest value, beside the recorded and part heights. For the Hancock, the width of the roofline at 100 m, 200 m and 300 m, which shows whether the taper is in the data.
- [ ] **Step 4: Pictures.** For each building, a shaded top view and an oblique view drawn from the grid alone, as PNGs. Use what the bake's environment has; add nothing to the engine's requirements.
- [ ] **Step 5: Record** a "Task 5: LiDAR test" section: coverage, the numbers, the pictures, the survey's date against each building's, and a plain answer to three questions: do the tiles cover downtown, does a 2 m grid give clean shapes or lumpy ones, and how far are its heights from the recorded ones.
- [ ] **Step 6: Commit (Joseph).**

```bash
git add docs/superpowers/findings && git commit -m "docs(chicago): record the LiDAR test"
```

## After this plan

- Levels 2 and 3 in the spec (measured heights for every building; roofs shaped by the LiDAR surface) get their own design, written from Task 5.
- The height limit, the unused parts and the one-byte height are offered to Living Boston as an issue each, then small pull requests, on a branch from `upstream/main` as its `CONTRIBUTING.md` asks.
- `docs/superpowers/plans/2026-12-12-living-chicago-phases-1-3.md` resumes at its Task 4.
