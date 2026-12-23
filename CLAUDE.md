# Living Chicago

A live 3D miniature of Chicagoland, built as one city folder (`cities/chicago/`) on a fork of Living Boston. The engine is upstream's; this repository adds a city and nothing else.

## Read first

- Design: `docs/superpowers/specs/2026-12-11-living-chicago-design.md`
- Current plan: `docs/superpowers/plans/2026-12-22-living-chicago-skyline-first-pass.md` (the skyline first pass, Skyline Tasks 1 to 5)
- Paused until it is done: `docs/superpowers/plans/2026-12-12-living-chicago-phases-1-3.md`, which resumes at its Task 4
- Findings so far: `docs/superpowers/findings/`
- Engine guides: `docs/NEW_CITY.md`, `docs/ADAPTERS.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`

## Rules

- **One task per session**, from the current plan. Stop when the task is done.
- **Step 0 is read-only.** Run `git status` and stop if the tree is not clean. Read the files the task lists, from disk. Where the plan and a file disagree, the file wins; say so before editing.
- **Paths.** Create or modify files only under `cities/chicago/` and `docs/superpowers/`, plus this file, `.github/workflows/chicago.yml` and the untracked `.env`. Never edit `server/`, `shared/`, `web/`, `tools/`, `registry/`, `cities/boston/`, `cities/seattle/`, `README.md` or `package.json`.
- **Engine gaps.** If something seems to need an engine change, stop, write it in the findings file and tell Joseph. `CONTRIBUTING.md` sets the route: an issue on the engine-gap form, then a fix as one change on a branch made from `upstream/main`, with this city's files left out. That is the only branch this project uses.
- **One edit at a time**, each approved by Joseph. Never ask for blanket approval.
- **Secrets.** Keys live only in `.env` and are read with `ctx.secret()`. Never print one or write one into a file, fixture, log, screenshot, workflow or commit.
- **Truthful data.** No invented endpoints, positions or sample values. A feed that is down throws. Tests run on recorded real responses and never call a provider.
- **Timestamps.** `t` is when the provider observed the thing. A cached or repeated response keeps its original time. Never show scheduled service after its timetable has expired.
- **Tests first.** Write the test, show it failing, then write the code.

## Commands

- Node 22.12 or newer. Install with `npm ci`, never `npm install`, which rewrites `package-lock.json`.
- From Task 2 on, `CITY=chicago` is set in `.env`. Before that the engine runs as Boston, its default.
- `npm test` · `npm run typecheck` · `npm run probe -- '^<feed-id>$'`
- `npm run bake` builds the tiles · `npm run dev` serves `http://localhost:5173`
- `npx tsx cities/chicago/tools/ci-shots.ts <out-dir>` takes the three standard pictures (after plan Task 4)

## Before any commit

1. `npm test` and `npm run typecheck` pass.
2. `npm run probe` output is shown for any new feed.
3. Joseph confirms the browser check at `http://localhost:5173`. Command-line checks and cloud-build screenshots are evidence, not a substitute: the screenshots are software-rendered. The one exception is a commit that changes nothing a browser can show yet (documents, and the city folder before the first bake); say so in the report.
4. Conventional commit message, on `main`, with no `Co-Authored-By` trailer.
5. If your mode blocks `git commit` or writing `.env`, hand Joseph the exact command and wait.
6. Do not push. Joseph pushes.

## End every task with a report

- The commit hash.
- Each check that ran and its result.
- What was measured (counts, minutes, sizes, ages).
- What is still assumed and untested.
- How to undo it: `git revert <hash>`.
