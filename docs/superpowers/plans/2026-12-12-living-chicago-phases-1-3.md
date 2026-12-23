# Living Chicago, Phases 1 to 3: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans, one task per session. Joseph approves every edit individually. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A local Living Chicago that shows the city frame with live aircraft, weather, L trains, CTA buses, Metra trains and Divvy docks, with every finding the later phases depend on written down.

**Architecture:** One city folder, `cities/chicago/`, on a fork of Living Boston. The engine is not edited. Each feed is a thin adapter file plus a pure parser in a `_` helper file, tested against a recorded real response.

**Tech Stack:** Node 22.12+, TypeScript run by tsx, Vitest, Playwright (already a dev dependency), Python 3.12 through uv for the bake. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-11-living-chicago-design.md`. Read it with this plan.

**Covers:** design phases 1 (Setup), 2 (First light) and 3 (Transit). Phases 4 to 8 get their own plans, written from the findings this plan produces (see "After this plan").

**Order of work, set on 21 December 2026.** Tasks 1 to 3 are done; their findings are in `docs/superpowers/findings/2026-12-living-chicago-phases-1-3.md`. The skyline first pass runs next, ahead of Task 4, under its own plan. Its design is the "Skyline first pass" section of the spec. Tasks 4 to 11 resume after it, unchanged.

## Before Task 1 (Joseph, by hand)

- [ ] Fork `RealMithrandir/living-boston` on GitHub as a public repository named `living-chicago`. Enable Actions on the fork.
- [ ] Clone it, then `git remote add upstream https://github.com/RealMithrandir/living-boston`.
- [ ] Copy the design file to `docs/superpowers/specs/`, this file to `docs/superpowers/plans/`, and `CLAUDE.md` to the repository root. Leave them uncommitted; Task 2 commits them.
- [ ] Apply for three keys: [CTA Train Tracker](https://www.transitchicago.com/developers/traintracker/), [CTA Bus Tracker](https://transitchicago.com/developers/bustracker), [Metra GTFS API](https://metra.com/developers).
- [ ] Install Node 22.12+ and [uv](https://docs.astral.sh/uv/).
- [ ] If the fork was made before 13 December 2026, bring it up to date first: `git pull upstream main`, then push. The engine gained a contributing guide and a smarter `new-city` command that week.

## Global Constraints

- **Paths.** Create or modify files only under `cities/chicago/` and `docs/superpowers/`, plus the root `CLAUDE.md`, `.github/workflows/chicago.yml` and the untracked `.env`. Never edit `server/`, `shared/`, `web/`, `tools/`, `registry/`, `cities/boston/`, `cities/seattle/`, `README.md` or `package.json`.
- **Engine gaps.** If a step seems to need an engine change, stop. Write what is missing in the findings file and tell Joseph. Upstream's `CONTRIBUTING.md` sets the route: an issue on the "Something my city needed from the engine" form, then a fix as one change on a branch made from `upstream/main`, with the city's files left out. That branch is the only one this project uses.
- **Step 0 of every task.** Run `git status` and stop if the tree is not clean (untracked `.env`, and `CLAUDE.md` and the two docs files before Task 2, are expected). Read the listed files from disk. Where this plan and a file disagree, the file wins; say so before editing.
- **API shapes.** Field names for CTA come from CTA's published guides, not from a live call. A recorded real response wins over this plan. Change the field names in the code and tests, never the behavior the tests pin.
- **Secrets.** Keys live only in `.env` (git-ignored) and are read with `ctx.secret()`. No key in `city.json`, a registry record, a fixture, a log line, a commit or the findings file.
- **Truthful data.** No invented endpoints, positions, times or sample values. A feed that is down throws. `basis` is `observed` only for positions the provider measured.
- **Timestamps.** `t` is when the provider observed the thing. A cached or repeated response keeps its original time. Fetch time stands in only when the provider gives none, and the source record says so.
- **Fixtures.** Tests run on recorded real responses saved under `cities/chicago/tests/fixtures/`, trimmed in size, with any key removed. Tests never call a provider.
- **Every feed has a source record** in `cities/chicago/registry/transit.json` (a JSON array of `SourceRecord`, type in `shared/model.ts`). A feed with `requires` has `"status": "needs-key"`; a feed with none has `"status": "integrated"`. `tested` holds the date and what `npm run probe` printed.
- **Engine rules for feeds** (from `docs/ADAPTERS.md`): ids are `${sourceId}:${nativeId}` and stable; `t` is the provider's timestamp; clip to bounds with `inBounds`; poll no faster than every 4 seconds; `props` small and display-ready.
- **Run everything with `CITY=chicago`** in `.env`. Tests: `npm test`. Types: `npm run typecheck`. Task 1 runs before `.env` exists, so it runs as Boston, the engine's default.
- **Installing.** `npm ci`, never `npm install`, which rewrites the lock file.
- **Verification gate before every commit:** `npm test`, `npm run typecheck`, `npm run probe` for a new feed, then a browser check at `http://localhost:5173` that Joseph confirms. Command-line checks alone are not enough. The one exception is a commit that changes nothing a browser can show yet: documents, and the city folder before the first bake in Task 3. Its report says so in place of a browser check.
- **Git.** Conventional commits, straight to `main`, no `Co-Authored-By` trailer. Commit only after the verification gate. Where Claude Code's mode blocks `git commit` or writing `.env`, it hands Joseph the exact command and waits. Never push; Joseph pushes.
- **Claude Code approvals.** One edit at a time. Never "allow all", never "don't ask again".
- **Cloud build.** The workflow from Task 4 uses no secrets and runs with every feed off. Its screenshots are software-rendered: they show that the city loads, not how it performs or exactly how it looks. They add to Joseph's browser check and never replace it.
- **End-of-task report.** Finish every task with: the commit hash, each check and its result, what was measured, what is still assumed and untested, and how to undo it (`git revert <hash>`).
- **Findings file:** `docs/superpowers/findings/2026-12-living-chicago-phases-1-3.md`, one `##` section per task that records anything.

## Review Focus

These are the inputs most likely to break a feed that the happy-path tests would miss. Each is pinned by a test in the task named.

1. An L line with exactly one train in service returns `train` as an object, not a list. The train is still drawn. (Task 6)
2. An L line with no trains in service has no `train` key. The feed draws nothing for it and does not throw. (Task 6)
3. CTA answers HTTP 200 with an error inside the body (bad key, daily limit). The feed throws CTA's message, and the message holds no key. (Tasks 6 and 7)
4. A bus request where some routes have no buses returns vehicles and "No data found" errors together. The vehicles are kept. (Task 7)
5. A vehicle outside the frame, or with a report more than 10 minutes old, is dropped. (Tasks 6, 7 and 8)

---

### Task 1: Prove the toolchain on Boston

**Files:** none created. This is a read-only session apart from installs and downloads into git-ignored folders.

- [ ] **Step 0:** `git status` clean. Read `README.md` ("Run it"), `tools/get-city.sh`, `tools/city.sh`.
- [ ] **Step 1:** Run `node --version` (expect 22.12+) and `uv --version`.
- [ ] **Step 2:** Run `npm ci`, then `sh tools/get-city.sh`. Use `npm ci`, not `npm install`: upstream's `package-lock.json` is out of step with `package.json`, so `npm install` rewrites it. If it has been rewritten, put it back with `git restore package-lock.json`. Expected last line: `city ... installed`. If `sha256sum` is missing on macOS, stop and tell Joseph (`brew install coreutils` provides it).
- [ ] **Step 3:** Run `npm test`. Expected: all pass.
- [ ] **Step 4:** Run `npm run build && npm start`. Browser check at `http://localhost:8787`: downtown Boston renders and MBTA vehicles move. Stop the server.
- [ ] **Step 5:** Move Boston's state out of the repository so Chicago can bake: `mv web/public/city ../living-boston-tiles` and `mv data ../living-boston-data`.
- [ ] **Step 6:** `git status`. Expected: clean. No commit.

### Task 2: Create the city folder

**Files:**
- Create: `cities/chicago/city.json`, `cities/chicago/bake.json`, `cities/chicago/tests/chicago.test.ts`
- Create: `.env` (untracked)
- Commit as they are: `CLAUDE.md` and the two files under `docs/superpowers/`

**Interfaces:**
- Produces: the city id `chicago`; bounds `{ south: 41.62, west: -87.98, north: 42.08, east: -87.525 }`; centre `{ lat: 41.8781, lon: -87.6298 }`. The east edge is the Indiana state line, so the frame stays inside the Illinois map extract.

- [ ] **Step 0:** `git status`. Read `docs/NEW_CITY.md`, `shared/city.ts`, `tools/new-city.mjs`, `cities/seattle/city.json`, `cities/boston/tests/boston.test.ts`.
- [ ] **Step 1:** Commit the docs: `git add CLAUDE.md docs/superpowers && git commit -m "docs: add Living Chicago design, plan and Claude Code rules"`.
- [ ] **Step 2:** Write `.env` with one line, `CITY=chicago`.
- [ ] **Step 3: Write the failing test** in `cities/chicago/tests/chicago.test.ts`:

```ts
import { describe, expect, it } from 'vitest';
import { localTime } from '../../../server/src/core/adapter.ts';
import { BOUNDS, CENTER, inBounds } from '../../../shared/model.ts';
import { CITY } from '../../../shared/city.ts';

// What is true of Chicago in particular. The tests every city must pass are in tests/.
describe('the place', () => {
  it('keeps Chicago time across DST', () => {
    expect(localTime('2026-12-12 12:15')).toBe(Date.parse('2026-12-12T12:15:00-06:00'));
    expect(localTime('2026-07-04T21:30:00')).toBe(Date.parse('2026-07-04T21:30:00-05:00'));
  });
  it('is the city frame, centred on the Loop', () => {
    expect(CITY.id).toBe('chicago');
    expect(CITY.tz).toBe('America/Chicago');
    expect(CENTER).toEqual({ lat: 41.8781, lon: -87.6298 });
    expect(BOUNDS).toEqual({ south: 41.62, west: -87.98, north: 42.08, east: -87.525 });
  });
  it('holds both airports, Evanston and Oak Park', () => {
    for (const [lat, lon] of [[41.9742, -87.9073], [41.7868, -87.7522], [42.0451, -87.6877], [41.885, -87.7845]]) expect(inBounds(lat, lon)).toBe(true);
  });
  it('tracks runways at O\'Hare', () => {
    expect(CITY.airport?.icao).toBe('KORD');
    expect(CITY.airport?.runways?.length).toBeGreaterThanOrEqual(6);
  });
});
```

- [ ] **Step 4:** Run `npm test`. Expected: FAIL with `No city "chicago"`.
- [ ] **Step 5:** Run `npm run new-city -- chicago "Chicago" 41.8781 -87.6298 20`.
- [ ] **Step 6:** Edit `cities/chicago/city.json`:
  - `bounds`: the values in Interfaces above. The command's own note that the bounds reach past Illinois is about the square it generated, which runs well into Indiana; it no longer applies once these bounds are set.
  - `region`: `"Chicagoland"`.
  - `description`: `"Chicagoland in miniature, running on the region's real data: the L, the lake and the weather."`
  - `airport`: the tool picks the nearest large airport, which is Midway. Replace the block with O'Hare (`KORD`, `ORD`, name `O'Hare`), built from the same two OurAirports files the tool reads, with every open runway. Set `geoidM` to `-34`. NOAA's GEOID18 model gives -33.632 m at O'Hare's coordinates (checked 19 December 2026).
  - `air`: `{ "lat": 41.9, "lon": -87.8, "nm": 40 }`, so both airports are covered.
  - `sea`: `[41.6, -87.7, 42.45, -87.0]`.
  - `by`: `{ "name": "Joseph Sanchez" }` (no `url` until Joseph picks one).
  - `repo`: the fork's https address.
- [ ] **Step 7:** Check `cities/chicago/bake.json`. The command now looks up the OpenStreetMap extract itself; confirm `"osm"` is Geofabrik's Illinois extract (`https://download.geofabrik.de/north-america/us/illinois/illinois-latest.osm.pbf`) and set it if not. The command already writes `"gtfs": []`; leave it.
- [ ] **Step 8:** Run `npm test` and `npm run typecheck`. Expected: PASS, including the engine's "gives every city its own words" test.
- [ ] **Step 9:** Commit: `git add cities/chicago && git commit -m "feat(chicago): add city folder for the city frame"`.

### Task 3: First bake, first light, and the lake

**Files:**
- Create: `docs/superpowers/findings/2026-12-living-chicago-phases-1-3.md`
- Modify, only if the views need it: `cities/chicago/city.json` (`view` and `places`)

- [ ] **Step 0:** `git status`. Read `tools/bake.sh`, `tools/bake/world.sh`, and lines 36 to 90 of `tools/bake/bake.py` (how ocean and inland water are told apart).
- [ ] **Step 1:** Run `/usr/bin/time -l npm run bake`. Record wall time, peak memory ("maximum resident set size") and the size of `web/public/city`.
- [ ] **Step 2:** Run `npm run dev`. Browser check at `http://localhost:5173`, with Joseph. Record a yes or no, and a screenshot path, for each:
  - Streets and buildings render around the Loop.
  - Lake Michigan is drawn as water, level with the shore at Navy Pier and at Montrose Harbor.
  - The Chicago River is drawn through downtown.
  - Aircraft appear near O'Hare and near Midway.
  - Sky and weather match the real conditions.
  - Ships appear on the lake (may be none in winter; record what is seen).
  - The opening view and the two saved places, "The Loop" and "Whole city", frame the city well. They were sized for the setup command's 20 km square, not this frame. If they do not, adjust `view` and `places` in `city.json`, check again, and record the poses that work.
- [ ] **Step 3:** Write the findings section `## Task 3: first light` with those answers, the bake numbers, and the heights of Willis Tower, the Hancock and the Aon Center as drawn (click each building).
- [ ] **Step 4: Decision gate.** If the lake is missing, or sits far below the land, do not edit the bake. Record the exact symptom, what `bake.py` did with Lake Michigan (ocean list, inland list, or neither) and stop for Joseph. This becomes the first upstream issue.
- [ ] **Step 5:** If `city.json` changed, commit it first: `git add cities/chicago/city.json && git commit -m "fix(chicago): frame the opening view and places"`. Then commit the findings: `git add docs/superpowers/findings && git commit -m "docs(chicago): record first-light findings"`.

### Task 4: Cloud build with screenshots

The method comes from Living Islamabad, which bakes and photographs its city on a free GitHub runner on every change. Chicago gets bakes that do not need the Mac, and picture evidence on each change to the place.

**Files:**
- Create: `.github/workflows/chicago.yml`, `cities/chicago/tools/ci-shots.ts`
- Modify: the findings file

**Interfaces:**
- `npx tsx cities/chicago/tools/ci-shots.ts <out-dir> [url]`, default url `http://localhost:8787/`. Writes `loop.png`, `lakefront.png` and `ohare.png`. Exits non-zero when the city never loads or the page throws.
- A workflow named `Chicago build` that uploads an artifact named `chicago-shots` holding the three pictures and `bake.log`.

- [ ] **Step 0:** `git status`. Read `.github/workflows/check.yml` (action versions, `DISABLE_ADAPTERS=.`), `tools/dev/shot.mjs` (how a pose is set and how it waits for tiles), `tools/dev/browser.mjs`, `tools/pack-city.sh` (tile file names), and Living Islamabad's [build workflow](https://github.com/Maryam-amjad4/living-islamabad/blob/main/.github/workflows/islamabad.yml) for the pattern. Copy none of its engine edits.
- [ ] **Step 1:** Write `ci-shots.ts`. Launch Playwright Chromium headless with `--enable-unsafe-swiftshader --use-angle=swiftshader`, viewport 1280 by 720. Wait for the city and for tiles exactly as `shot.mjs` does. Take three poses with `dist: 2200, az: 0, tilt: 50`, placed with `toX` and `toZ` from `shared/geo.ts`: the Loop (41.8789, -87.6359), Navy Pier (41.8917, -87.6043) and O'Hare (41.9742, -87.9073).
- [ ] **Step 2:** Try it locally: `npm run build`, then `DISABLE_ADAPTERS=. npm start`, then `npx tsx cities/chicago/tools/ci-shots.ts .geo/shots`. Expected: three pictures of the city. Joseph compares them with the real browser, so the difference software rendering makes is known.
- [ ] **Step 3:** Write `.github/workflows/chicago.yml`:
  - `name: Chicago build`. Runs on `workflow_dispatch`, and on pushes to `main` that touch `cities/chicago/city.json`, `cities/chicago/bake.json`, `cities/chicago/bake/**`, `cities/chicago/tools/ci-shots.ts` or the workflow itself.
  - One job on `ubuntu-24.04`, `timeout-minutes: 55`, `permissions: contents: read`, `env: CITY: chicago`, guarded by `if: github.repository == '<owner>/living-chicago'` with the owner read from `git remote get-url origin`.
  - No `secrets.` reference anywhere in the file.
  - Steps, with the action versions `check.yml` uses: checkout with `persist-credentials: false`; Node 22; uv; `npm ci`; a cache of `.geo/chicago/osm/region.osm.pbf` keyed by ISO week; `npm run bake` with output also written to `bake.log`; `npm run build`; a check that `web/public/city/meta.json` names `chicago` and that every tile it lists exists and is not empty; `npx playwright install --with-deps chromium`; start the server with `DISABLE_ADAPTERS=.` and wait for `/api/health`; run `ci-shots.ts` into `shots/`; upload `shots/` and `bake.log` as `chicago-shots` with `if: always()` and 14 days' retention.
- [ ] **Step 4:** Run `npm test` and `npm run typecheck`. Expected: PASS.
- [ ] **Step 5:** Commit: `git add .github/workflows/chicago.yml cities/chicago/tools && git commit -m "ci(chicago): add cloud build with screenshots"`. This is the one task where the commit comes before the full check, because the check is the run. Joseph pushes.
- [ ] **Step 6:** Joseph starts the workflow from the Actions tab. Record in findings under `## Task 4: cloud build`: the run's address, minutes for the bake and for the whole run, artifact size, and whether each of the three pictures shows the city and not an error page.
- [ ] **Step 7: Decision gate.** If the run fails on time, memory or disk, record the failing step and its last 30 log lines and stop. Local bakes stay the route, and the workflow is switched to manual start only.
- [ ] **Step 8:** Commit: `git add docs/superpowers/findings && git commit -m "docs(chicago): record cloud build results"`.

### Task 5: Region bake trial

**Files:**
- Modify: the findings file
- Temporary and never committed: `cities/chicago-region-trial/`

The bake caches by file existence, not by bounds, so the trial uses its own city id and its own tiles folder.

- [ ] **Step 0:** `git status`. Read `tools/city.sh` and `tools/bake.sh` (how `CITY`, `TILES_DIR` and `.geo/<city>` are chosen).
- [ ] **Step 1:** Copy `cities/chicago/city.json` and `bake.json` into `cities/chicago-region-trial/`. In the copy set `id` to `chicago-region-trial`, `name` to `Chicagoland trial`, `description` to `A bake trial of the wider region.`, and `bounds` to `{ "south": 41.45, "west": -88.4, "north": 42.42, "east": -87.525 }`.
- [ ] **Step 2:** Reuse the download: `mkdir -p .geo/chicago-region-trial/osm && cp .geo/chicago/osm/region.osm.pbf .geo/chicago-region-trial/osm/`.
- [ ] **Step 3:** Run `CITY=chicago-region-trial TILES_DIR=.geo/region-trial-tiles /usr/bin/time -l npm run bake`. Record wall time, peak memory, tile folder size and building count from the bake log. If it fails, record the last 30 lines of output.
- [ ] **Step 4:** If it baked, run `CITY=chicago-region-trial TILES_DIR=.geo/region-trial-tiles DATA_DIR=.geo/region-trial-data npm run dev` (history belongs to one city, so the trial keeps its own) and check with Joseph that Waukegan, Aurora and Joliet render. Record frame rate from the Settings panel.
- [ ] **Step 5:** Delete `cities/chicago-region-trial/` (untracked, created in Step 1). Write `## Task 5: region bake trial` in findings with the numbers and a one-line verdict: region frame is practical on this machine, or not.
- [ ] **Step 6:** `git status` shows only the findings file. Commit: `git commit -am "docs(chicago): record region bake trial"`.

### Task 6: CTA train positions

Needs `CTA_TRAIN_API_KEY` in `.env`.

**Files:**
- Create: `cities/chicago/adapters/transit/_cta-trains.ts`, `cities/chicago/adapters/transit/cta-trains.ts`
- Create: `cities/chicago/registry/transit.json`, `cities/chicago/tests/fixtures/cta-ttpositions.json`
- Modify: `cities/chicago/tests/chicago.test.ts`, `cities/chicago/bake.json`, `cities/chicago/city.json` (`text.credits`)

**Interfaces:**
- Produces: `L_LINES: Record<string, { name: string; color: string }>` and `parseTrainPositions(body: unknown, now: number): Entity[]`, both exported from `_cta-trains.ts`.
- Adapter id `cta-trains`. Entities: `kind: 'subway'`, `source: 'cta-trains'`, id `cta-trains:${rn}`, `props.route` equal to the GTFS `route_id`, so trains follow the baked lines.

- [ ] **Step 0:** `git status`. Read `docs/ADAPTERS.md`, `server/src/core/adapter.ts`, `cities/boston/adapters/transit/mbta-vehicles.ts`, `tools/bake/shapes.py` (rail is keyed by `route_id`), and CTA's [Train Tracker guide](https://www.transitchicago.com/developers/ttdocs/) (Locations API, Appendix A route codes, error codes).
- [ ] **Step 1: Terms gate.** Read the [CTA developer licence](https://www.transitchicago.com/developers/terms). Record in findings: is public display allowed, is storing 48 hours of positions allowed, what attribution is required. If a term forbids the use, mark the record `"status": "restricted"` and stop for Joseph.
- [ ] **Step 2:** Record one real response to `cities/chicago/tests/fixtures/cta-ttpositions.json` from `https://lapi.transitchicago.com/api/1.0/ttpositions.aspx?key=<key>&rt=Red,Blue,Brn,G,Org,P,Pink,Y&outputType=JSON`. Confirm the file holds no key. Record it on a weekday daytime so every line has trains.
- [ ] **Step 3:** Add CTA's static GTFS zip address (from CTA's developer page) to `bake.json` `"gtfs"`. Run `npm run bake`. Confirm from `routes.txt` inside `.geo/chicago/misc/gtfs_0.zip` that the rail `route_id` values are `Red, Blue, Brn, G, Org, P, Pink, Y`; if not, `L_LINES` uses the GTFS ids and maps from the API's codes.
- [ ] **Step 4: Write the failing tests** (append to `chicago.test.ts`; add the imports):

```ts
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT } from '../../../server/src/core/load.ts';
import { gtfsRoutes } from '../../../server/src/adapters/transit/_gtfs.ts';
import { L_LINES, parseTrainPositions } from '../adapters/transit/_cta-trains.ts';

const fx = (f: string) => join(ROOT, 'cities/chicago/tests/fixtures', f);

describe('L trains', () => {
  const body = JSON.parse(readFileSync(fx('cta-ttpositions.json'), 'utf8')), now = localTime(body.ctatt.tmst)!;
  const routes: any[] = [body.ctatt.route].flat();
  it('draws every train in the recording on its own line', () => {
    const out = parseTrainPositions(body, now);
    expect(out.length).toBeGreaterThan(20);
    expect(new Set(out.map((e) => e.id)).size).toBe(out.length);
    for (const e of out) {
      expect(e.id).toMatch(/^cta-trains:\d+$/);
      expect([e.kind, e.source, e.basis]).toEqual(['subway', 'cta-trains', 'observed']);
      expect(Object.keys(L_LINES)).toContain(e.props.route);
      expect(e.props.color).toMatch(/^#[0-9a-f]{6}$/i);
      expect(inBounds(e.lat, e.lon, 0.05)).toBe(true);
      expect(now - e.t).toBeLessThan(10 * 60e3);
    }
  });
  it('draws a line that has a single train, sent as an object', () => {
    const r = routes.find((x) => Array.isArray(x.train) && x.train.length > 1);
    const one = { ctatt: { ...body.ctatt, route: [{ ...r, train: r.train[0] }] } };
    expect(parseTrainPositions(one, now)).toHaveLength(1);
  });
  it('draws nothing for a line with no trains, without failing', () => {
    const none = { ctatt: { ...body.ctatt, route: [{ '@name': 'y' }] } };
    expect(parseTrainPositions(none, now)).toEqual([]);
  });
  it('throws the error CTA sends inside a 200 response', () => {
    expect(() => parseTrainPositions({ ctatt: { tmst: body.ctatt.tmst, errCd: '101', errNm: 'Invalid API key' } }, now)).toThrow('Invalid API key');
  });
  it('drops trains whose report is more than 10 minutes old', () => {
    expect(parseTrainPositions(body, now + 11 * 60e3)).toEqual([]);
  });
  const zip = join(ROOT, '.geo/chicago/misc/gtfs_0.zip');
  it.skipIf(!existsSync(zip))('names every line by its GTFS route_id', () => {
    const r = gtfsRoutes(readFileSync(zip));
    for (const id of Object.keys(L_LINES)) expect(r[id]?.type).toBe(1);
  });
});
```

- [ ] **Step 5:** Run `npm test`. Expected: FAIL, cannot find `_cta-trains.ts`.
- [ ] **Step 6:** Implement `_cta-trains.ts`.
  - `L_LINES`: keys `Red, Blue, Brn, G, Org, P, Pink, Y`; names `Red, Blue, Brown, Green, Orange, Purple, Pink, Yellow`; colors taken from `route_color` in CTA's GTFS `routes.txt`.
  - `parseTrainPositions`: throw `Error(errNm)` when `errCd` is not `'0'`. Match each route's `@name` to an `L_LINES` key without regard to case. Accept `train` as a list, an object or absent. `t = localTime(prdt)`, falling back to `localTime(tmst)`. Label `${name} Line`. `props`: `route`, `color`, `to: destNm`, `stop: nextStaNm`, `train: rn`, `status: 'Approaching'` when `isApp` is `'1'`, else `'Delayed'` when `isDly` is `'1'`. `expires = now + 120e3`.
- [ ] **Step 7:** Implement `cta-trains.ts`: `defineAdapter({ id: 'cta-trains', intervalMs: 15_000, staleAfterMs: 90_000, requires: ['CTA_TRAIN_API_KEY'], poll })`. `poll` fetches the Step 2 address with `ctx.json`, calls `parseTrainPositions(body, Date.now())` and `ctx.setEntities`. At 15 seconds this is 5,760 requests a day against CTA's 100,000 default.
- [ ] **Step 8:** Add the source record with id `cta-trains` to `cities/chicago/registry/transit.json` (`"status": "needs-key"`, `"class": "live"`, endpoint without the key). Add the attribution the licence requires to `text.credits` in `city.json`.
- [ ] **Step 9:** Run `npm test`, `npm run typecheck`, then `npm run probe -- '^cta-trains$'`. Expected probe output: `subway:<n>` with n above 20 on a weekday. Put that line in the record's `tested.result`.
- [ ] **Step 10:** Browser check with Joseph: L trains move around the Loop on their lines, in their colors, and a clicked train says "observed" with its source and age. Ride one: the engine's ride control follows a selected train, and a Brown Line lap of the Loop is the first thing worth showing people.
- [ ] **Step 11:** Commit: `git add cities/chicago && git commit -m "feat(chicago): add CTA train positions feed"`.

### Task 7: CTA bus positions

Needs `CTA_BUS_API_KEY` in `.env`.

**Files:**
- Create: `cities/chicago/adapters/transit/_cta-buses.ts`, `cities/chicago/adapters/transit/cta-buses.ts`
- Create: fixtures `cta-getroutes.json`, `cta-getvehicles.json`
- Modify: `chicago.test.ts`, `cities/chicago/registry/transit.json`

**Interfaces (all exported from `_cta-buses.ts`):**
- `ROUTES_PER_REQUEST = 10`, `POLL_MS = 30_000`, `DAILY_CAP = 100_000`
- `interface BusRoute { name: string; color?: string }`
- `chunkRoutes(routes: string[], size?: number): string[][]`
- `requestsPerDay(routeCount: number): number`, which is `Math.ceil(routeCount / ROUTES_PER_REQUEST) * (86_400_000 / POLL_MS) + 1`
- `busTime(s: string): number | undefined`, for `YYYYMMDD HH:MM` and `YYYYMMDD HH:MM:SS` in Chicago time
- `parseBusRoutes(body: unknown): Record<string, BusRoute>`
- `fatalBusError(body: unknown): string | undefined`, the first `error[].msg` that is not a "No data found" message
- `parseBusVehicles(body: unknown, routes: Record<string, BusRoute>, now: number): Entity[]`

- [ ] **Step 0:** `git status`. Read `_cta-trains.ts` and `cta-trains.ts` from Task 6, and CTA's [Bus Tracker guide](https://www.transitchicago.com/assets/1/6/cta_Bus_Tracker_API_Developer_Guide_and_Documentation_2025-04-21.pdf) (`getroutes`, `getvehicles`, error messages). The terms gate from Task 6 covers this feed.
- [ ] **Step 1:** Record `https://www.ctabustracker.com/bustime/api/v3/getroutes?key=<key>&format=json` to `cta-getroutes.json`, and one `getvehicles?key=<key>&rt=<ten busy routes>&tmres=s&format=json` response to `cta-getvehicles.json`. Confirm neither holds a key.
- [ ] **Step 2: Write the failing tests** (append to `chicago.test.ts`; add the import of the names above):

```ts
describe('CTA buses', () => {
  const routes = parseBusRoutes(JSON.parse(readFileSync(fx('cta-getroutes.json'), 'utf8')));
  const body = JSON.parse(readFileSync(fx('cta-getvehicles.json'), 'utf8'));
  const vs: any[] = body['bustime-response'].vehicle, now = Math.max(...vs.map((v) => busTime(v.tmstmp)!));
  it('reads CTA timestamps as Chicago time', () => {
    expect(busTime('20261212 12:15')).toBe(Date.parse('2026-12-12T12:15:00-06:00'));
    expect(busTime('20260704 21:30:05')).toBe(Date.parse('2026-07-04T21:30:05-05:00'));
  });
  it('asks for ten routes at a time and stays inside the daily cap', () => {
    expect(chunkRoutes(Array.from({ length: 25 }, (_, i) => String(i))).map((c) => c.length)).toEqual([10, 10, 5]);
    expect(requestsPerDay(Object.keys(routes).length)).toBeLessThanOrEqual(0.8 * DAILY_CAP);
  });
  it('draws the buses in the recording on known routes', () => {
    const out = parseBusVehicles(body, routes, now);
    expect(out.length).toBeGreaterThan(0);
    expect(new Set(out.map((e) => e.id)).size).toBe(out.length);
    for (const e of out) {
      expect(e.id).toMatch(/^cta-buses:/);
      expect([e.kind, e.source, e.basis]).toEqual(['bus', 'cta-buses', 'observed']);
      expect(Object.keys(routes)).toContain(e.props.route);
      expect(e.label).toBe(`Route ${e.props.route}`);
      expect(inBounds(e.lat, e.lon, 0.05)).toBe(true);
    }
  });
  it('keeps the buses when some routes in the request had none', () => {
    const mixed = { 'bustime-response': { vehicle: vs, error: [{ rt: 'X98', msg: 'No data found for parameter' }] } };
    expect(fatalBusError(mixed)).toBeUndefined();
    expect(parseBusVehicles(mixed, routes, now).length).toBe(parseBusVehicles(body, routes, now).length);
  });
  it('treats a bad key or a spent daily limit as a failure', () => {
    for (const msg of ['Invalid API access key supplied', 'Transaction limit for current day has been exceeded.']) expect(fatalBusError({ 'bustime-response': { error: [{ msg }] } })).toBe(msg);
  });
  it('drops buses whose report is more than 10 minutes old', () => {
    expect(parseBusVehicles(body, routes, now + 11 * 60e3)).toEqual([]);
  });
});
```

- [ ] **Step 3:** Run `npm test`. Expected: FAIL, cannot find `_cta-buses.ts`.
- [ ] **Step 4:** Implement `_cta-buses.ts` to the Interfaces above. Entity: id `cta-buses:${vid}`, `heading: hdg`, `t: busTime(tmstmp)`, `expires: now + 5 * 60e3`, `props`: `route: rt`, `routeName`, `color: rtclr`, `to: des`, `vehicle: vid`, `status: 'Delayed'` when `dly` is true.
- [ ] **Step 5:** Implement `cta-buses.ts`: `defineAdapter({ id: 'cta-buses', intervalMs: POLL_MS, staleAfterMs: 180_000, requires: ['CTA_BUS_API_KEY'], poll })`. `poll` reads routes from `ctx.cacheGet('routes')`, refetching with `getroutes` when absent and caching for 24 hours. It requests each chunk in turn, throws `Error(fatalBusError(body))` when that is set, and makes one `ctx.setEntities` call with every bus.
- [ ] **Step 6:** Add the source record with id `cta-buses` (`"status": "needs-key"`, `rateLimit` stating 100,000 a day and 10 routes a request).
- [ ] **Step 7:** Run `npm test`, `npm run typecheck`, `npm run probe -- '^cta-buses$' 60`. Expected: `bus:<n>`, several hundred on a weekday. Record it in `tested.result`.
- [ ] **Step 8:** Browser check with Joseph: buses move on streets across the city and say "observed".
- [ ] **Step 9:** Commit: `git add cities/chicago && git commit -m "feat(chicago): add CTA bus positions feed"`.

### Task 8: Metra train positions

Needs `METRA_API_TOKEN` in `.env`.

**Files:**
- Create: `cities/chicago/adapters/transit/_metra.ts`, `cities/chicago/adapters/transit/metra-vehicles.ts`, fixture `metra-positions.pb`
- Modify: `chicago.test.ts`, `cities/chicago/registry/transit.json`, `cities/chicago/bake.json`, `city.json` (`text.credits`)

**Interfaces:**
- Consumes from the engine: `vehiclePositions(buf)`, `gtfsRoutes(zip)`, `RtVehicle`, `GtfsRoute` in `server/src/adapters/transit/_gtfs.ts`.
- Produces: `metraEntities(feed: { t?: number; vehicles: RtVehicle[] }, routes: Record<string, GtfsRoute>, now: number): Entity[]` from `_metra.ts`.

- [ ] **Step 0:** `git status`. Read `server/src/adapters/transit/gtfs-rt.ts` and `_gtfs.ts`. Read Metra's API page (linked from [metra.com/developers](https://metra.com/developers)) for three facts: the positions feed address in protobuf form, the static GTFS zip address, and where the token goes (query parameter, header or basic auth). Record all three in findings.
- [ ] **Step 1: Terms gate.** Read Metra's licence agreement. Same three questions and the same stop rule as Task 6, Step 1.
- [ ] **Step 2:** Record one positions response to `metra-positions.pb`, on a weekday daytime so trains are inside the frame. Add Metra's static GTFS address to `bake.json` `"gtfs"` and run `npm run bake`.
- [ ] **Step 3: Write the failing tests** (append; import `vehiclePositions` and `metraEntities`):

```ts
describe('Metra', () => {
  const feed = vehiclePositions(readFileSync(fx('metra-positions.pb'))), now = feed.t ?? Math.max(...feed.vehicles.map((v) => v.t ?? 0));
  it('draws the trains in the recording that are inside the frame', () => {
    const out = metraEntities(feed, {}, now);
    expect(out.length).toBeGreaterThan(0);
    expect(new Set(out.map((e) => e.id)).size).toBe(out.length);
    for (const e of out) {
      expect(e.id).toMatch(/^metra-vehicles:/);
      expect([e.kind, e.source, e.basis]).toEqual(['commuter', 'metra-vehicles', 'observed']);
      expect(e.props.route).toBeTruthy();
      expect(inBounds(e.lat, e.lon, 0.05)).toBe(true);
    }
    expect(out.length).toBeLessThanOrEqual(feed.vehicles.length);
  });
  it('drops trains whose report is more than 10 minutes old', () => {
    expect(metraEntities(feed, {}, now + 11 * 60e3)).toEqual([]);
  });
});
```

- [ ] **Step 4:** Run `npm test`. Expected: FAIL, cannot find `_metra.ts`.
- [ ] **Step 5:** Implement `_metra.ts`. Id `metra-vehicles:${v.id}`, label is the route's name or the `route_id`, `props`: `route: v.route`, `routeName`, `color`, `vehicle: v.label`, `trip: v.trip`. `expires = now + 120e3`.
- [ ] **Step 6:** Implement `metra-vehicles.ts`: `defineAdapter({ id: 'metra-vehicles', intervalMs: 30_000, staleAfterMs: 180_000, requires: ['METRA_API_TOKEN'], poll })`, with the token placed as Step 0 found. Static routes are refetched once a day, as `gtfs-rt.ts` does.
- [ ] **Step 7:** Add the source record with id `metra-vehicles` (`"status": "needs-key"`) and Metra's required attribution in `text.credits`.
- [ ] **Step 8:** Run `npm test`, `npm run typecheck`, `npm run probe -- '^metra-vehicles$'`. Expected: `commuter:<n>`. Record it.
- [ ] **Step 9:** Browser check with Joseph: Metra trains move on their lines out of Union Station, Ogilvie and Millennium Station.
- [ ] **Step 10:** In findings, note that this feed duplicates the engine's GTFS-realtime feed only because the token cannot live in `city.json`. This is the evidence for the "keyed transit feeds" upstream issue.
- [ ] **Step 11:** Commit: `git add cities/chicago && git commit -m "feat(chicago): add Metra train positions feed"`.

### Task 9: Divvy docks

No key. This task can run while the keys for Tasks 6 to 8 are pending.

**Files:**
- Create: `cities/chicago/adapters/transit/_divvy.ts`, `cities/chicago/adapters/transit/divvy.ts`, fixtures `divvy-station-information.json`, `divvy-station-status.json`
- Modify: `chicago.test.ts`, `cities/chicago/registry/transit.json` (create it if Task 6 has not), `city.json` (`text.bikeshare`)

**Interfaces:**
- Produces: `divvyStations(info: unknown, status: unknown, now: number): Entity[]` from `_divvy.ts`.

- [ ] **Step 0:** `git status`. Read `cities/boston/adapters/transit/bluebikes.ts`. Fetch `https://gbfs.divvybikes.com/gbfs/gbfs.json` and note the `station_information` and `station_status` addresses it lists for English.
- [ ] **Step 1:** Record both feeds to the fixtures, trimmed to the same 12 stations, one of them with `is_installed` false if the live feed has one.
- [ ] **Step 2: Write the failing tests** (append; import `divvyStations`, and `ts` from `server/src/core/adapter.ts`):

```ts
describe('Divvy', () => {
  const info = JSON.parse(readFileSync(fx('divvy-station-information.json'), 'utf8')), status = JSON.parse(readFileSync(fx('divvy-station-status.json'), 'utf8'));
  const now = ts(status.last_updated)!, out = divvyStations(info, status, now);
  it('draws installed docks with bikes, e-bikes and free docks', () => {
    expect(out.length).toBeGreaterThan(0);
    for (const e of out) {
      expect(e.id).toMatch(/^divvy:/);
      expect([e.kind, e.source, e.basis]).toEqual(['bikeshare', 'divvy', 'observed']);
      for (const k of ['bikes', 'ebikes', 'docks', 'capacity']) expect(typeof e.props[k]).toBe('number');
      expect(inBounds(e.lat, e.lon)).toBe(true);
    }
  });
  it('leaves out docks that are not installed', () => {
    const off = new Set(status.data.stations.filter((s: any) => !s.is_installed).map((s: any) => 'divvy:' + s.station_id));
    expect(out.some((e) => off.has(e.id))).toBe(false);
  });
});
```

- [ ] **Step 3:** Run `npm test`. Expected: FAIL, cannot find `_divvy.ts`.
- [ ] **Step 4:** Implement `_divvy.ts`, following `bluebikes.ts`. E-bike count: `num_ebikes_available` when present, otherwise the electric entries of `vehicle_types_available`. Record in findings which one Divvy fills.
- [ ] **Step 5:** Implement `divvy.ts`: `defineAdapter({ id: 'divvy', intervalMs: 60_000, poll })`, station information refetched every 6 hours. Throw when the feed lists no stations in the frame.
- [ ] **Step 6:** Add the source record with id `divvy` (`"status": "integrated"`, `"auth": "none"`, licence as Divvy's data licence states). Set `text.bikeshare` to `"Divvy"`.
- [ ] **Step 7:** Run `npm test`, `npm run typecheck`, `npm run probe -- '^divvy$'`. Expected: `bikeshare:<n>`. Record it.
- [ ] **Step 8:** Browser check with Joseph: docks appear across the city and a clicked dock shows bikes and free docks.
- [ ] **Step 9:** Commit: `git add cities/chicago && git commit -m "feat(chicago): add Divvy dock feed"`.

### Task 10: One-day feed audit

Also from Living Islamabad: measure how old each feed's data really is before calling it live.

**Files:**
- Create: `cities/chicago/tools/ages.ts`, `cities/chicago/tools/feed-audit.ts`
- Modify: `chicago.test.ts`, `cities/chicago/registry/transit.json` (`observedLatency`), the findings file

**Interfaces:**
- `ageStats(entities: { source: string; t: number }[], now: number): Record<string, { n: number; p50s: number; p90s: number }>` from `ages.ts`. Ages are whole seconds; percentiles are nearest-rank.
- `npx tsx cities/chicago/tools/feed-audit.ts <hours> [url]`, default url `http://localhost:8787/`. Every 10 minutes it reads the running server's current entities, appends one JSON line per sample to `.geo/chicago/feed-audit.jsonl`, and prints a per-feed summary at the end.

- [ ] **Step 0:** `git status`. Read the server's routes (start at `server/src/index.ts`) to find the endpoint that returns current entities, and `shared/model.ts` for `Entity`.
- [ ] **Step 1: Write the failing test** (append; import `ageStats`):

```ts
describe('feed audit', () => {
  it('reports how old each feed\'s positions are', () => {
    const now = 1_000_000_000_000, e = (source: string, ageS: number) => ({ source, t: now - ageS * 1000 });
    const s = ageStats([e('a', 10), e('a', 20), e('a', 30), e('a', 40), e('a', 300), e('b', 5)], now);
    expect(s.a).toEqual({ n: 5, p50s: 30, p90s: 300 });
    expect(s.b).toEqual({ n: 1, p50s: 5, p90s: 5 });
    expect(ageStats([], now)).toEqual({});
  });
});
```

- [ ] **Step 2:** Run `npm test`. Expected: FAIL, cannot find `ages.ts`.
- [ ] **Step 3:** Implement `ages.ts`, then `feed-audit.ts`. A sample that fails is written as a line with its error and counted as missed, never skipped silently.
- [ ] **Step 4:** Run `npm test` and `npm run typecheck`. Expected: PASS.
- [ ] **Step 5:** With `npm run build && npm start` running and all keys set, run `npx tsx cities/chicago/tools/feed-audit.ts 24`. Six hours spanning a weekday rush is the minimum if the Mac cannot stay awake for a day.
- [ ] **Step 6:** Write `## Task 10: feed audit` in findings: a table of feed, samples taken, samples missed, median age and 90th-percentile age. Set each record's `observedLatency` to those two figures and the dates sampled.
- [ ] **Step 7:** Commit: `git add cities/chicago docs/superpowers/findings && git commit -m "feat(chicago): add feed audit and record measured latency"`.

### Task 11: Close out phases 1 to 3

**Files:**
- Create: `cities/chicago/README.md`, `cities/chicago/DATA_SOURCES.md` (generated)
- Modify: the findings file

- [ ] **Step 0:** `git status`. Read `tools/registry-report.ts` and the "Add a city" section of the Living World README.
- [ ] **Step 1:** With `npm run dev` running, run `npm run registry`. Confirm it wrote `cities/chicago/DATA_SOURCES.md` and nothing outside `cities/chicago/`. If it writes elsewhere, restore that file and record it.
- [ ] **Step 2:** Write `cities/chicago/README.md`: what Living Chicago is (the `description` from `city.json`), how to run it (`CITY=chicago`, bake, dev), which keys unlock which feeds, the data credits, and "Built on Living Boston".
- [ ] **Step 3:** Run the whole city with no keys in `.env`: `npm run dev`. Expected: the city runs, and the three keyed feeds show as dormant in source health. Record it.
- [ ] **Step 4:** Add `## Summary for the next plans` to findings: the lake verdict, the region verdict with numbers, the three licence answers, tower heights as drawn, the cloud build and feed audit numbers, and a draft of each upstream issue (second airport, lake water if needed, keyed transit feeds). Draft each in the three fields of upstream's engine-gap form: your city, what the city needed, what you changed.
- [ ] **Step 5:** Add `## Living World entry (draft)` to findings: the JSON for `cities/chicago.json` in the Living World repository, with `"status": "building"`. Do not open the pull request; Joseph does.
- [ ] **Step 6:** Run `npm test` and `npm run typecheck`. Commit: `git add cities/chicago docs/superpowers && git commit -m "docs(chicago): add city README, source report and findings summary"`.

---

## After this plan

Each later phase gets its own plan, written from the findings file.

| Phase | Needs from the findings | First step of its plan |
| --- | --- | --- |
| 4. Skyline | Tower heights as drawn; region verdict | Read the terms on Cook County's 2022 LiDAR and test the state's elevation image services for heights. Also the first guided tour: the engine reads `tours/tours.json` from a city's bake, so start by finding tour text whose terms allow reuse |
| 5. Water and climate | Lake verdict | Replace the weather feed with National Weather Service observations; add lake level, river gauges and alerts |
| 6. Region | Region bake numbers, local and cloud | Widen `bounds`, clear `.geo/chicago` caches, rebake |
| 7. Go public | Licence answers | Set `AIRCRAFT_PROVIDER=adsb.lol`, deploy per `docs/DEPLOY.md` |
| 8. Depth | None | Building records from the county assessor |

One question from the design is still open for Joseph: which link and domain the by-line carries. Nothing in this plan depends on it. The branch question is settled by upstream's contributing guide, which requires one for each pull request. The bake machine's memory is answered by Tasks 3, 4 and 5.
