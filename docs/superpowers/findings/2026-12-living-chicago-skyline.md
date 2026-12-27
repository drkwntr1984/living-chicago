# Living Chicago, skyline first pass: findings

One section per task that records anything. Plan: `docs/superpowers/plans/2026-12-22-living-chicago-skyline-first-pass.md`.

## Task 2: the height limit and the 255 m question

Baked and checked on 27 December 2026, on `main` after `327867b`. The building height limit in `cities/chicago/bake/bake.py` went from 120 m to 600 m.

**Decision: Task 3 keeps `sections`.** Windows do not run to the top of towers over 255 m.

### Bake

| Measure | Value |
|---|---|
| `ERR` lines | 0 |
| Wall time (`/usr/bin/time -l npm run bake`) | 153 s (2 min 33 s), with the downloads already on disk. The first bake took 31.2 min, downloads included |
| Peak memory (maximum resident set size) | 5,593,235,456 bytes (5.6 GB). The first bake peaked at 4.8 GB |
| Tiles, `web/public/city` | 193 MB, unchanged; 7,404 tile files converted by the codec |
| Tiles that differ from the engine recipe's | 19 `b` and 19 `m`; no `g`, `f` or `t`. `l` was not compared |
| Result | exit 0, city version `079f0a51ca` |

The log also has shapely `oriented_envelope` warnings (invalid value, divide by zero). They were not compared with the Task 1 log.

### Tests

| Check | Result |
|---|---|
| `npm test` before the change | 1 failed, 60 passed: Two Prudential Plaza stood at 120 m, not 303 m |
| `npm test` after the bake | 61 of 61 passed; Two Prudential Plaza stands at its recorded 303 m |
| `npm run typecheck` | passed |

In the source data, 188 buildings are recorded above 120 m and 13 above 255 m. The tallest is 442 m, so none reaches the new limit.

### What the shader reading said

The walls are drawn at full height, but the height the shader reads (`H`) is stored in one byte. `BMesh.add` in `bake.py` writes `min(255, round(top - base))`, so every taller wall reads as 255 m. In `web/src/engine/buildings.ts`:

| Line | Rule | Effect on a wall over 255 m |
|---|---|---|
| 40 | Windows are drawn only below `H - 0.5` | No windows above 254.5 m |
| 62 | On most building styles, the wall above `H - 0.7` is 10% brighter, as a parapet | Everything above 254.3 m is brighter |
| 77 | If `H` is over 120, the wall above `H - 3.5` gets a red beacon at night | Everything above 251.5 m is red |

### What the browser showed

Joseph checked at `http://localhost:5173`. The screenshots in `.geo/chicago/shots/task2/` (git-ignored) agree.

- **By day:** windows stop near 255 m and the wall above is blank. The screenshots show it on the Prudential towers, the Aon Center, Franklin Center North, 311 South Wacker and Willis Tower.
- **At night:** above that height the walls glow solid red. In the screenshots it is most obvious on Willis Tower.
- **Other buildings over 120 m** now have a thin red line at the roof at night (screenshots). This is the engine's normal beacon. The old limit kept it off, because the rule needs `H` over 120.

Willis Tower, the Hancock, One Prudential Plaza and the "Legal Sea Foods" block at Marina City are still plain slabs, as expected until Task 4.

### For Task 3: a red stripe partway up tall towers

Not fixed, and not yet seen in a browser. This comes from reading the shader and the plan.

The shader adds the red beacon to the top 3.5 m of any wall whose stored height is over 120 m. It cannot tell a roof from the top of a lower section. The plan's `sections` ends the lowest section of a tall tower at 237.6 m, stored as 238, so at night a red stripe would show from about 234.5 m to 237.6 m, partway up the tower. The parapet rule on line 62 would also leave a thin brighter line at the same joint, by day too.

`sections` as planned fixes the missing windows and the solid red wall, but not this.
