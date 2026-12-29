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

## Task 4: towers from their parts

Baked on 28 December 2026, on `main` after `c4f5225`. Joseph's browser check: done at night on 28 December 2026; nothing seen blocks the commit.

### Bake

| Measure | Value |
|---|---|
| `ERR` lines | 0 |
| Wall time | 144 s (2 min 24 s), with the downloads already on disk. The first bake took 31 min, downloads included |
| Peak memory (maximum resident set size) | 5,762,564,096 bytes (5.8 GB). The first bake peaked at 4.8 GB |
| Tiles, `web/public/city` | 194 MB, against 193 MB; 7,404 tile files converted by the codec |
| Result | exit 0, city version `26cb253adc` |

### Checks

| Check | Result |
|---|---|
| `changed_tiles.py` | exit 0. Against the engine recipe's tiles, 93 `b`, 93 `m` and 30 `l` changed; no `g`, `f` or `t`; none missing or new. Every changed tile holds a building with parts or one above 120 m |
| `npm test` | 74 of 74 passed |
| `npm run typecheck` | passed |

### Parts

| Parts | Count |
|---|---|
| In the map data | 1,934 |
| Ignored: no height | 286 |
| Ignored: top not above base | 9 |
| Usable, but in no outline, so left out | 14 |
| Used | 1,625, on 458 outlines |
| Used, with a sloped roof | 36, on 17 outlines |

### Towers over 255 m without parts

The plan drew every building without parts exactly as before. That left the blank top and the solid red glow from Task 2 on three towers: Two Prudential Plaza (303 m), 400 Lake Shore - North Tower (267 m) and One Bennett Park (257 m). Joseph decided on 28 December that they are stacked in sections too. In `building_tile` the test is `k in HOST or h > skyline.LIT`. Their middle tiles now hold the full outline instead of the engine's simplified box. A test checks that no wall of theirs rises above its stored height in the `b` and `m` tiles. Before the change, walls rose 48, 12 and 2 m above it.

### Outlines not drawn, because they repeat a tower drawn from parts

There are 38, where the design measured about 30. The 13 above 100 m match the design. It is not established exactly how the design reached 30; it used a flat 9 m for outlines with no recorded height, and the bake uses its own height rule. Joseph accepted the 38.

| Outline | Height | Matches one part |
|---|---|---|
| unnamed, inside Lake Point Tower | 191.0 m | yes |
| 30 East Huron Private Residences | 180.4 m | yes |
| Streeter Place | 168.8 m | yes |
| Radisson Blu Aqua Hotel, Chicago | 167.4 m | yes |
| unnamed, at x 1230, north 1644 | 156.4 m | yes |
| Park Tower Condominiums | 156.3 m | yes |
| Legal Sea Foods, at Marina City 1 | 152.4 m | no |
| Park Tower Condominiums, a second outline | 152.3 m | yes |
| NBC Tower | 151.5 m | yes |
| unnamed, at x 1218, north 1684 | 138.1 m | yes |
| McClurg Court Center | 131.0 m | yes |
| McClurg Court Center, a second outline | 131.0 m | yes |
| The Fairbanks at Cityfront Place | 117.9 m | yes |
| The Hermitage on Huron | 84.4 m | yes |
| unnamed, at x 3427, north -8427 | 39.6 m | yes |
| Campus South Parking | 14.0 m | yes |
| Ryan Lerning Center (as spelled in the data) | 9.8 m | no |
| North Meadow | 9.0 m | no |
| 59th Street Station | 4.4 m | no |
| 19 unnamed outlines of 50 m² or so and less | 3.4 to 7.5 m | no |

Of those 19, 14 are under 12 m², which the bake never draws.

15 of the 38 match one part, as designed. 11 of them pass a name on to it, where the design counted 8. The three extra are unnamed in Overture and take their name from OpenStreetMap; it is the name their building already has, so nothing visible changes. Joseph accepted the 11.

### For the landmark review

These buildings stand above 120 m and have more than 500 m² of outline that no part covers. That remainder is drawn at the outline's own recorded or estimated height.

| Building | Top | Remainder | Remainder's height |
|---|---|---|---|
| Aon Center | 346.0 m | 2,345 m² | 340.0 m |
| 900 North Michigan | 265.4 m | 9,811 m² | 65.2 m |
| Graphic Arts Building | 240.0 m | 767 m² | 31.5 m |
| Lake Point Tower | 197.5 m | 8,358 m² | 12.0 m |
| 353 North Clark | 190.0 m | 1,425 m² | 182.0 m |
| unnamed | 180.4 m | 1,507 m² | 9.8 m |
| Optima Signature | 179.0 m | 1,268 m² | 179.0 m |
| Mid-Continental Plaza | 178.0 m | 1,320 m² | 10.8 m |
| unnamed | 168.8 m | 1,065 m² | 27.2 m |
| Elysées Condominiums | 161.0 m | 1,382 m² | 9.8 m |
| unnamed | 157.0 m | 2,978 m² | 9.8 m |
| The Streeter | 156.7 m | 1,492 m² | 24.7 m |
| 600 Lake Shore Drive | 156.4 m | 1,267 m² | 9.8 m |
| Park Tower Condominiums | 156.3 m | 4,226 m² | 16.2 m |
| The Coast at Lakeshore East | 156.2 m | 1,236 m² | 156.2 m |
| unnamed | 154.0 m | 1,252 m² | 9.5 m |
| konsolosluk | 151.5 m | 2,976 m² | 17.9 m |
| The Row | 151.0 m | 1,659 m² | 8.3 m |
| Wolf Point West | 150.0 m | 973 m² | 150.0 m |
| Civic Opera House | 145.2 m | 643 m² | 118.9 m |
| Moment | 145.0 m | 2,889 m² | 135.6 m |
| 2650 North Lakeview | 142.0 m | 2,073 m² | 21.3 m |
| Tribune Tower | 141.0 m | 4,891 m² | 127.1 m |
| 200 N Dearborn | 141.0 m | 701 m² | 141.0 m |
| Presidential Towers | 140.0 m | 8,245 m² | 12.3 m |
| East Point | 138.8 m | 756 m² | 15.6 m |
| unnamed | 138.0 m | 3,469 m² | 9.8 m |
| Lake & Wells Apartments | 137.0 m | 1,157 m² | 137.0 m |
| 444 North Michigan | 135.6 m | 1,345 m² | 128.0 m |
| Malibu East | 132.5 m | 1,815 m² | 132.5 m |
| 1130 South Michigan | 131.0 m | 2,971 m² | 124.0 m |
| unnamed | 131.0 m | 7,413 m² | 16.2 m |
| Chicago Mercantile Exchange Center | 129.2 m | 2,504 m² | 19.5 m |
| Alta at K Station | 127.0 m | 2,482 m² | 24.8 m |
| Outer Drive East | 124.7 m | 563 m² | 124.7 m |
| Time-Life Building | 123.1 m | 1,904 m² | 123.1 m |
| Edgewater Plaza | 122.8 m | 2,514 m² | 107.2 m |
| Edgewater Plaza | 122.8 m | 1,748 m² | 16.7 m |
| unnamed | 122.0 m | 1,076 m² | 9.8 m |
| The Buckingham | 122.0 m | 927 m² | 119.0 m |

Tribune Tower is the known limit: 4,891 m² of its outline has no part and stands at 127.1 m.

Joseph's browser check added three items:

- **Soldier Field:** the stands look like office blocks.
- **Speckled windows:** probably at Lake & Wells and River City, where outlines overlap. Neither the places nor the cause is confirmed.
- **Red dashes on a roof by East Kinzie Street:** cause unknown.

### What the screenshots show

Reference shots are in `.geo/chicago/shots/task4/`, with each view beside its Task 1 and Task 2 shots in `pairs/` (git-ignored). They are a second look, not the browser check.

- Willis Tower, the Hancock and Marina City have their mapped shapes; the "Legal Sea Foods" block is gone.
- The solid red walls of Task 2 are gone at night. The three towers without parts show a thin red line at the roof only.
- Soldier Field changed most outside the towers: its stands are now separate curved blocks with flat tops and office-style windows.

### What Joseph saw

On 28 December 2026, in the browser at night: Soldier Field, the Loop, Willis Tower, Marina City and a block of West Side houses. Nothing there blocks the commit. The three things to look at again are under "For the landmark review".

Daytime and the Hancock were checked only in the screenshots, not in the browser.

## Task 4b: small roof lights in place of the red bands

Changed and checked on 28 December 2026, on `main` after `e601d7f`. No bake: the tiles did not change.

**This is an engine edit.** It replaces one line in `web/src/engine/buildings.ts`, under "aviation beacons on the tallest roofs". Joseph approved it as an exception to the rule in `CLAUDE.md`. It is a commit of its own, so that it can be offered to Living Boston.

### The change

The engine painted the top 3.5 m of every wall over 120 m red at night. It now draws lights about 1 m across, every 16 m along the wall, 1 m below the top. The 120 m threshold and the slow pulse are as before. A narrow wall can have no light of its own; that is expected.

### Checks

| Check | Result |
|---|---|
| `npm test` | 74 of 74 passed. No test covers the shader's colours |
| `npm run typecheck` | passed |
| `npm run build` | passed |
| Browser console, eight scripted views | no page or shader errors; 404s for five optional city data files this change does not touch |
| Frame rate | 60 fps in those eight views. Two later close views read 14 fps; cause not looked into |

### What the screenshots show

The shots are in `.geo/chicago/shots/task4b/` (git-ignored). They are a second look, not the browser check.

Red pixels in the same view at night, before and after. The counts include car tail lights.

| View | Task 4 | Task 4b |
|---|---|---|
| Loop | 46,156 | 8,762 |
| Willis Tower | 74,467 | 3,760 |
| Hancock | 49,390 | 3,883 |
| Lake Shore | 110,076 | 6,676 |
| Three towers without parts | 89,925 | 14,694 |

- **Night:** the red bands are gone, and small red points sit along the tall roofs.
- **Day:** compared at Willis Tower only. Nothing changed along the rooflines.
- **Turning the view:** in still shots about 1° apart near Marina City, the lights stay in place. A few show as slivers, and one corner light on a stepped tower is fuller in one shot than in the other. Continuous movement was not tested, so shimmer is not ruled out.
- **Red dashes by East Kinzie Street:** a roof near the street label shows round lights and no dashes. It is not confirmed to be the roof Joseph meant.

### What Joseph saw

On 29 December 2026, in the browser at night: looks better than the red bands. Two requests go to Task 5: better lighting on the tower antennas, and the same beige on both Marina City towers. Shimmer while moving, daytime and the red dashes by East Kinzie Street were not checked.
