# Living Chicago, phases 1 to 3: findings

One section per task that records anything. Plan: `docs/superpowers/plans/2026-12-12-living-chicago-phases-1-3.md`.

## Task 3: first light

Baked and checked on 20 December 2026, on `main` after `4c73eb3`, with the city frame (41.62, -87.98, 42.08, -87.525).

### Bake

| Measure | Value |
|---|---|
| Wall time (`/usr/bin/time -l npm run bake`) | 1869 s (31.2 min), above the 5 to 15 min the recipe estimates |
| Peak memory (maximum resident set size) | 4,822,433,792 bytes (4.8 GB) |
| Tiles, `web/public/city` | 193 MB; 7,404 tile files converted by the codec |
| Downloads, `.geo/chicago` | 960 MB |
| Overture buildings in the download / in the frame | 1,545,857 / 1,484,256 |
| Transit shapes | 0 rail and 0 bus routes, as expected: `bake.json` lists no GTFS yet |
| Result | exit 0, city version `ee1ad4af4d` |

### Machine

- Memory: 51,539,607,552 bytes (48 GiB), from `sysctl hw.memsize`. The bake's peak was 4.8 GB, about a tenth of it.
- On 20 December at 8:44 PM, Claude Code stopped the dev server because system memory was low while other large apps were open. The Mac was restarted before the views were re-checked.
- Task 5 (region bake trial) should run with those apps closed, so its time and memory numbers are clean.

### Browser check (Joseph, `http://localhost:5173`, 12:20 to 12:40 PM)

| Check | Result |
|---|---|
| Streets and buildings around the Loop | Yes |
| Lake Michigan drawn as water, level with the shore at Navy Pier and Montrose Harbor | Yes. The Step 4 gate was not triggered |
| Chicago River through downtown, main stem and branches | Yes |
| Aircraft near O'Hare | Yes |
| Aircraft near Midway | No parked aircraft seen; one plane drawn on Midway's runways at 12:37 PM |
| Sky and weather match real conditions | Yes. 42° and cloudy at 12:20 PM, 43° and clear at 12:37 PM |
| Ships on the lake | None seen. The cause is below, in engine finding 4 |
| Opening view and "The Loop" | Frame well, unchanged |
| "Whole city" | Was centred on the Loop: half lake, O'Hare cut off. Now `x -10500, z 3000, dist 52000, az 0, tilt 50` |
| "Chicagoland" (new) | `x -10500, z 5000, dist 86000, az 0, tilt 40` |

Both new poses were re-checked from the places menu on 21 December at 11:39 PM and committed in `4863638`. No screenshot was kept from Joseph's check. Claude's preliminary screenshot of the opening view was not kept in the repository.

The browser console showed five 404s, all for optional layers the worldwide recipe does not build: `city/future/meta.json`, `city/tours/tours.json`, `city/past/maps.json`, `city/o/meta.json`, `city/years/meta.json`.

### How the bake treats Lake Michigan

- Overture has Lake Michigan as subtype `lake`, not `ocean`. `bake.py` takes only `ocean` into its sea list, so that list is empty (`water 0 2247` in the bake log).
- OSM gives the whole lake as one 59,842 km² multipolygon named "Lake Michigan", class `lake`. It goes in the inland list and counts as fresh water through the "Lake" name rule.
- Which branch it took, verified by running `bake.py` lines 68 to 87 read-only with the bake's venv on the baked height grid (`HG` is not changed after line 65, so the shipped `height.bin` is the grid the bake used): the lake is one part, 59,841.66 km². Its 8th and 60th percentile shoreline heights are both 176.56 m (difference 0.00), so it took the flat branch: level `max(0.6, 176.56 - 0.5)` = **176.06 m**.
- That flat level comes from the grid edge, not the real shore: only 3,236 of the lake's 52,525 shoreline points (6.16%) lie inside the height grid. The rest are clamped to the nearest edge cell by `bil()`. The ground under the lake is drawn at 175.2 m (three offshore points); the land in the frame runs from 128.2 to 241.8 m.

### Engine findings (files read, nothing edited)

Each is a candidate for an upstream engine-gap issue, unless Joseph decides otherwise.

1. **Building height cap.** `tools/bake/bake.py:541` limits every building to 2.6–120 m.
   - In the frame, 188 buildings have a recorded height over 120 m, and 3 more have only a floor count that works out to more than 120 m: 191 in all.
   - Recorded against drawn heights:

     | Building | Overture height | Drawn |
     |---|---|---|
     | Willis Tower | 442.0 m | 120.0 m |
     | 875 N Michigan (the Hancock) | 343.0 m | 120.0 m |
     | Aon Center | 340.0 m | 120.0 m |

   - The drawn heights follow from the code path. They were not read by clicking in the browser.
2. **Building parts are not used.**
   - `tools/bake/fetch_overture.py` downloads only `type=building`, so there are no Overture building parts.
   - `bake.py:513` reads `has_parts` and never uses it. 512 buildings in the frame have parts.
   - `osm_extract.py` saves 1,934 OSM `building:part` shapes, and `bake.py` never reads them.
   - So Marina City is drawn as one 45.0 m drum, its Overture height. The two towers exist only as OSM parts: 179.2 m, 169 m, and 167.5 m starting 55 m up.
3. **Ground aircraft at a second airport.**
   - `server/src/adapters/air/aircraft.ts:68` gives a ground aircraft a height only within 4 km of the one configured airport, KORD. Midway is about 24.5 km from it.
   - The client still draws a ground aircraft at ground level from `onGround` (`web/src/live/fleet.ts:52`), so the missing height does not by itself hide planes at Midway.
   - Runway tagging covers only 20 km around KORD, so Midway's movements are not tagged.
   - Why no parked aircraft were seen at Midway is not established.
4. **Vessels and the lake surface.**
   - Vessels are in the live data. An `/api/snapshot` at 12:43 PM on 20 December held 19 vessels from `openwaters`, 18 inside the frame: at Navy Pier, on the river and on the Calumet, reported 1 to 4 minutes earlier.
   - `web/src/live/fleet.ts:85` places vessels at the tide height (`U.uTide`). Chicago has no tide value, so that is 0 m, 176.06 m below the drawn lake, and no vessel can be seen.
5. **Non-tidal lake gap.**
   - `web/src/engine/tiles.ts:62` builds a 260 km open-water sheet, and `tiles.ts:165` sets its height from `U.uTide`, which is 0 m here: 176.06 m below the drawn lake.
   - Joseph saw it as a seam in the lake at the east edge of the frame and as blank ground past the west edge.
   - Vessels ride on this sheet (finding 4). One fix, a water level for lakes with no tide, would cover both.
6. **Camera clamp.** `web/src/engine/camera.ts:70` limits the camera target to fixed numbers, x −26000..29000 and z −27000..25000, not to the city's bounds.

   | Frame | x | z | Against the clamp |
   |---|---|---|---|
   | City | −29070..8699 | −22425..28667 | Cannot centre on the westernmost 3.1 km or the southernmost 3.7 km |
   | Region | −63933..8699 | −60189..47549 | Past the clamp on every side but the east |

   The clamp blocks the region frame (Task 5 and design phase 6) unless it is lifted.
7. **Overcast cloud.** Joseph saw overcast cloud hide most of the map in the widest views. The code was not traced.
8. **Positions pasted into the address bar.**
   - `web/src/main.ts:42` reads the camera position from the address bar once, at page load, and nothing listens for later changes.
   - `main.ts:83` rewrites the address bar every 1.5 seconds.
   - So a pasted position works only in a new tab. Whoever checks views next should open each position in a fresh tab.

### Assumed and untested

- The cause of finding 7.
- Whether parked aircraft at Midway are in the feed at all.
- How the bake time and memory compare on the cloud build machine (Task 4).

## Skyline Task 1: picture check

Checked on 23 December 2026, 12:53 to 12:56 AM, with Playwright driving Chrome on an Apple M4 Pro at high quality. The tiles are the Skyline Task 1 bake, city version `ab8f784ca0`. Its 7,268 `b`, `m`, `g`, `f` and `t` tiles are byte-identical to the 20 December bake, so none of this comes from Chicago's recipe.

Shots are in `.geo/chicago/shots/task1/`, which is git-ignored, so they exist only on Joseph's Mac. In those named `diag-`, traffic density was raised to 0.9 and time was frozen, in the browser only.

### Engine findings, continued (nothing edited)

9. **Ground covers parts of the roads.**
   - Measured: about 6,000 random road points in each of four `g` tiles, comparing the ground mesh with the road surface.

     | Tile | Ground more than 2 cm above the road | Highest |
     |---|---|---|
     | `0_0` | 28% | 0.59 m |
     | `0_1` | 14% | 0.29 m |
     | `1_-2` | 30% | 1.00 m |
     | `-10_5` | 15% | 0.13 m |

   - `web/src/engine/ground.ts:95-97` hides the difference with a polygon offset. It hides less the more steeply the camera looks down.
   - Shots: `diag-michigan-top-dense-midday-t100.png` and `diag-monroe-top-dense-night-t100.png`; smaller patches in `street-michigan-ave-midday-summer.png`.
   - Not verified: the offset as the reason it is worst from above (from reading the code), other tiles, and whether Boston shows it.
10. **Road end caps cover the next segment.**
    - `ribbon()` in `tools/bake/bake.py:219` ends each surface road segment in a rounded cap. The cap has one fixed distance along the road, so lane marks and lamp light do not continue across it, and it cuts through cars.
    - Measured: 81,213 of 83,252 road segments in the map extract are surface roads, which get caps.
    - Shots: `street-michigan-ave-realtime-actual.png` (dark scalloped shapes), `diag-michigan-street-dense-midday-t100.png` (a red car cut in half).
    - Not verified: how many caps are visible in practice.
11. **The middle lane drives on the wrong side of the yellow line.**
    - On two-way roads with 3 or 5 lanes, `ground.ts:46` draws the yellow line at `floor(n/2)`, but `ground.ts:70` splits the directions at `n/2`. The middle lane falls between the two.
    - Measured: 298 km of the frame's 10,932 km of two-way road, in 6,066 segments.
    - Shots: `diag-monroe-top-dense-night-t100.png` and `-t100.5.png`. Half a second apart, the car just south of the yellow line moves west.
    - Not verified: any other road in the browser. Many of these middle lanes are probably turn lanes; the tags were not checked.
12. **Headlights draw as white slabs.**
    - `ground.ts:79` works out the light inside one lane only and starts it at the car's nose, so it has hard edges at the lane lines and outshines the car.
    - Shots: `street-michigan-ave-realtime-actual.png`, `diag-michigan-street-dense-night-t100.png`.
    - Not measured: this is a judgement by eye. Wet roads, which also turn headlights on, were not checked.
13. **Car colors repeat from street to street.**
    - `ground.ts:76` picks a color from the car's slot number along its segment alone, not from the lane or the road. Short segments share the same few slot numbers.
    - Measured: the median avenue segment is 51 m, and 82% of avenue segments hold five slots or fewer per lane.
    - Shot: `street-michigan-ave-midday-summer.png`, where every car that could be made out is white.
    - Not verified: how it looks at daytime traffic levels.

Traffic volume follows the real clock, not the Light slider (`web/src/main.ts:81`). A midday preview at 1 AM shows 1 AM traffic. This looks intended: the Light panel says "lighting only".

### Data note: a restaurant outline inside Marina City 1

- Overture, from OpenStreetMap, has an outline named "Legal Sea Foods" with a height of 152.4 m, one floor and no parts. It covers 980 m², of which 785 m² (80%) lies inside the round Marina City 1 outline (45.0 m).
- It is drawn as a square tower through the drum, at the 120 m cap. When Skyline Task 2 lifts the cap it will be drawn at 152.4 m.
- Shot: `marina-city-midday-summer.png`.
- Corrects finding 2: the tiles hold two 45.0 m drums, Marina City 1 and Marina City 2, not one.
- Not verified: where 152.4 m comes from, whether OpenStreetMap has since fixed it, and whether other outlines have the same fault.
