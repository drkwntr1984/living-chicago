# Living Chicago: design

Dec 27, 2026 · @Joseph Sanchez

## Intent

Living Chicago is a public, open-source, live 3D miniature of Chicagoland that runs in a browser on the region's real data. Buildings, terrain and the lake are baked once from open data. L trains, buses, Metra, aircraft, ships and weather are polled from public feeds and move where they actually are.

It is built on the [Living Boston](https://github.com/RealMithrandir/living-boston) engine (MIT licence) and will be the first Chicago entry on [Living World](https://world.pja.fyi).

It exists for three reasons:

- **A portfolio piece.** A shipped, public, technical build under Joseph's name.
- **A base both ventures can draw from.** Demos and footage for darkwinter.ai and greyswan now, and a source of feature ideas for greyswan later.
- **A city nobody has built yet.** Chicago is not on the Living World list as live, in progress or wanted.

Two things set it apart from the other Living cities: it covers the region rather than one city, and it leads with water and climate.

## Goals, non-goals and anti-goals

Success is a public site where someone can watch Chicagoland run for an hour and trust what they see.

**Goals**

- A live public site showing L trains, CTA buses, Metra, aircraft, lake traffic and weather in their real positions.
- Region scale: roughly Waukegan to Joliet, and the Fox Valley to the lake.
- A skyline with measured building heights inside the city.
- A water and climate layer: lake level, river gauges, weather alerts, flood and heat overlays, and rules that connect them.
- A fork that stays mergeable with Living Boston, with engine gaps fixed upstream.
- Data terms that allow commercial use from day one, so both ventures can use demos and footage.
- A listing on Living World, first as in progress and then as live.

**Non-goals for the first public release**

- Custom panels or pages. The engine does not let a city add them.
- Any greyswan product integration.
- The Indiana shore (Hammond, Gary).
- Boston's deeper layers: building records, the year slider, guided tours, buildings to come, maps of the past. These follow in a later phase.

**Anti-goals**

- An engine fork that can no longer pull updates.
- Anything simulated or scheduled shown as if it were observed.
- A feed used against its terms.
- Any hint of affiliation with CTA, Metra, the City or another data provider.
- Personal data: no 311 text or photos, and crime or fire records only delayed and generalized.

## Constraints

Four things bound the design: what a city folder can hold, the terms on each feed, a small budget, and Joseph's own way of working.

**The engine**

- A city is one folder, `cities/chicago/`. It holds the place (`city.json`), the bake settings, feeds, source records, rules, words, pictures and tests.
- A city cannot add its own server routes or panels.
- The config takes one airport. Chicago has two.
- The water code was written for a tidal sea. Lake Michigan is fresh, has no tide and sits about 176 m above sea level.
- The no-code transit path reads GTFS-realtime vehicle positions from an address in `city.json`. That file is public, so a keyed feed cannot use it.
- It needs Node 22.12 or newer, and [uv](https://docs.astral.sh/uv/) for the bake.

**Data terms**

| Feed | Default terms | Call for Living Chicago |
| --- | --- | --- |
| Aircraft (adsb.fi) | Personal, non-commercial | Set `AIRCRAFT_PROVIDER=adsb.lol`, which is open (ODbL) data |
| Weather (Open-Meteo free tier) | Non-commercial | Replace with National Weather Service observations at O'Hare and Midway, as Boston does at Logan |
| Ships (Open Waters AIS) | Personal use; commercial by arrangement | Keep for the public site, ask about terms before any venture use |
| CTA trains and buses | [CTA developer licence](https://www.transitchicago.com/developers/terms) | Read before building; no CTA marks, no implied endorsement |
| Metra | Metra licence agreement | Read before building |
| OpenStreetMap, Overture | Attribution required | Attribution stays visible |

**Cost and keys**

- Hosting is one small server behind Cloudflare, about $5 a month, plus a domain.
- Three free keys are needed: CTA Train Tracker, CTA Bus Tracker and Metra. Keys live only in the server's `.env`.

**How the work runs**

- Plan here, then one scoped Claude Code prompt per step. Every prompt opens with a Step 0 that reads the actual files.
- Every edit is approved individually.
- Nothing is committed until it passes a browser check, not only command-line checks.
- Conventional commits, straight to main, pushed by hand. Upstream fixes are the one exception: the engine's contributing guide asks for each on its own branch.

## Approaches

Living Chicago is built as a city folder on a fork of Living Boston, with engine gaps fixed as small pull requests upstream. Joseph chose this on 11 December 2026 over two alternatives.

| Approach | What it gives | What it costs |
| --- | --- | --- |
| 1. Clean city folder, engine untouched | Fastest route to a working city; every engine update arrives with one pull | The airport and lake gaps wait on someone else |
| **2. City folder plus upstream fixes (chosen)** | Stays mergeable; fixes return to Chicago and every other city; merged engine contributions are portfolio material | Depends on the maintainer's pace, so a small local patch may be carried for a while |
| 3. Own engine fork | Freedom to add climate panels and custom interface | No more engine updates; a renderer to maintain |

Approach 3 is where [Living Vancouver](https://github.com/mattsname/living-vancouver) ended up. It forked before 5 December 2026, when Boston was still written into the engine, and changed 83 files in place. The engine has since moved every city into its own folder, and it is changing quickly.

The water and climate layer fits inside approach 2. Feeds, overlay layers and rules are all things a city folder can hold. Anything that needs a new panel becomes an upstream proposal or a greyswan feature later.

## The frame

The target frame is Chicagoland inside Illinois, about 108 km north to south and 72 km east to west, centred on the Loop. It is reached in two steps, because a frame this size has not been baked with this engine before.

| Frame | Covers | Bounds (south, west, north, east) | Size |
| --- | --- | --- | --- |
| City | Chicago, both airports, Evanston, Oak Park and the inner suburbs | 41.62, -87.98, 42.08, -87.525 | About 51 by 38 km |
| Region | Waukegan, Elgin, Aurora, Joliet and Chicago Heights | 41.45, -88.40, 42.42, -87.525 | About 108 by 72 km |

- The centre is the Loop (41.8781 N, 87.6298 W) in both frames. Widening only adds tiles, so saved views stay valid.
- The city frame is close to the size of the engine's Seattle example (35 by 38 km, 590,000 buildings), which baked in about ten minutes.
- The region frame is about six times Seattle's area. Whether it bakes on the build machine is the second risk to test.
- The east edge stops at the Indiana line, longitude -87.525. Crossing it needs a second OpenStreetMap extract, and the bake settings take one.
- Building heights are measured inside the city first. Suburbs start with estimated heights and are measured county by county later.
- Named areas come from Chicago's 77 community areas, plus suburban municipalities in the region frame.

## Build phases

The build runs in eight phases, and each one ends with something to look at in a browser.

1. **Setup.** Fork Living Boston into a public `living-chicago` repository. Run Boston locally from its downloaded tiles to prove the toolchain. Apply for the CTA and Metra keys now, since approval takes time. *Done when Boston runs at localhost.*
2. **First light.** Run `npm run new-city`, set the city frame, bake from worldwide data and start the dev server. Aircraft, ships, weather and sky need no code. Check the lake and the airports here, add a cloud build that bakes the city on GitHub and saves screenshots, then try the region bake. *Done when Chicago's streets show live aircraft and real weather.*
3. **Transit.** Write the CTA train and bus feeds and a small keyed Metra feed. Adapt Boston's bike feed for Divvy. Add static GTFS to the bake so trains follow their lines. Then sample every feed for a day and record how old its data really is. *Done when L trains move on the Loop and say "observed".*
4. **Skyline.** A first pass comes ahead of transit: Chicago’s own bake recipe lifts the 120 m height cap and builds towers from their mapped parts, as set out under Skyline first pass. The rest follows in its place here: measured heights where none is recorded, materials for named landmarks, the community areas, the loading-screen skyline and the first guided tour. *Done when Willis Tower, the Hancock and the Aon Center stand at their real heights.*
5. **Water and climate.** Add the lake level, river gauges, weather alerts and beach sensors as feeds. Add flood and shoreline overlays, and the first rules that read across them. *Done when the feed says something true about lake, river and weather together.*
6. **Region.** Widen to the region frame, if phase 2 showed it bakes. Add Pace buses and the collar-county areas. *Done when a Metra train can be followed from Union Station to Aurora.*
7. **Go public.** Confirm the commercial-safe feeds are in place, make the poster and link preview, deploy behind Cloudflare, publish the tiles and open the Living World pull request. *Done when the public address loads without an account.*
8. **Depth.** Add building records, the year slider, further tours, buildings to come and maps of the past. This is where it passes Boston rather than matching it.

**Order of work, set on 21 December 2026.** Phases 1 and 2 ran first, up to the first bake and browser check on 20 December. The skyline’s first pass is built next, because the skyline is what the city is known by and the first bake drew every tower as a block. The rest of phase 2 (the cloud build and the region bake trial) and phase 3 follow it. Phase numbers stay as listed.

Upstream fixes are raised as they are found, starting in phase 2, and do not block a phase.

## Skyline first pass

Chicago gets its own bake recipe inside its city folder, as Boston has, so that towers stand at their recorded heights and take their shape from their mapped parts. The first bake drew every tower as one block no taller than 120 m.

**What the first bake and the data show**

Measured on 20 to 22 December 2026 from the baked city and the files it was built from.

| Fact | Number |
| --- | --- |
| Buildings in the frame recorded above 120 m | 188, all drawn at 120 m |
| Of those, with mapped parts / without | 87 / 101 |
| Mapped building parts in the map extract | 1,934, none read by the bake |
| Parts with a usable height (a height, or a story count) | 1,648 |
| Outlines that parts are assigned to | 552 |
| Outlines lower than their own tallest part | 77 |
| Height a building tile can light with windows | 255 m |

Three of these shape the design.

- **Lifting the cap alone would make things worse.** Willis Tower’s outline is its whole 10,544 m² block. At 442 m it would be a slab. Its stepped tubes exist only as parts.
- **Some towers have their true height only on their parts.** The St. Regis outline says 34 m and its tallest part 349 m. Water Tower Place says 13 m against 261 m, and Marina City 45 m against 179 m.
- **The engine holds each building’s height in one byte.** A wall above 255 m loses its windows and glows solid red at night. Thirteen outlines and 27 sizeable parts are taller. Skyline Task 2 confirmed this in the browser on 27 December 2026.

**Found during Skyline Task 1, on 23 December 2026: some towers are mapped twice.** A tower on a podium is often in the data both as a part of the podium’s outline and as an outline of its own, the same shape. NBC Tower, Streeter Place, Aqua and Lake Point Tower are mapped this way. Marina City 1 shares its ground with a wrong outline, named “Legal Sea Foods” and recorded at 152.4 m. 49 parts fall inside more than one outline. 30 outlines without parts lie mostly under parts of another building that are at least as tall, 13 of them above 100 m. The rules below give each part one owner and draw each tower once.

**Found on 27 December 2026, after Skyline Task 2: the map data records sloped shapes too.** The Hancock is mapped as four parts that lean inward for almost their whole height, Chase Tower as parts that sweep in from a wide base, and the Crain Communications Building with its slanted top. 37 usable parts give a roof shape together with the height of its slope, which is enough to build it. 36 of them have an outline, on 17 buildings. Drawn with flat tops, the Hancock would be a straight-sided block.

**Goals**

- Willis Tower, 875 N Michigan (the Hancock) and the Aon Center stand at the roof heights their parts record: 442 m, 343.7 m and 346 m.
- Towers with mapped parts show their setbacks: Willis’s stepped tubes, Marina City’s two towers, the three steps of the St. Regis, Lake Point Tower on its podium.
- Towers whose parts record a slope show it: the Hancock tapers from its base to its roof, and Chase Tower sweeps in from a wide base.
- The best-known towers have a finish close to their real one. Willis Tower and the Hancock are dark, and the Aon Center is white.
- Windows run to the top of every tower, with no line or red stripe partway up.
- The skyline holds from far away as well as close, so the middle and far versions of each tile use the same shapes.
- Every building without parts and under 120 m is drawn exactly as before.

**Non-goals in this pass**

- Measured heights for buildings that have none recorded.
- Roof shapes the data names without enough to build them. Domes, cones and hipped roofs stay flat, and so does any slope with no recorded height. 60 usable parts are in this group.
- Hand corrections to the shape of single buildings, and finishes the engine does not already have.
- Any change to an engine file.

**Anti-goals**

- A tower drawn taller or wider than the data says.
- A building that was right before and is wrong after.
- A copy of the bake that falls behind the engine without anyone noticing.

**Approaches**

| Approach | What it is | Trade-off |
| --- | --- | --- |
| 1. Chicago’s own recipe (taken) | A `bake.sh` and bake script in `cities/chicago/`, the route the engine’s guide names and Boston uses | Carries a copy of the 676-line bake script, which does not pick up engine improvements by itself |
| 2. A patch at bake time | The same changes kept as a small patch, applied to a temporary copy of the engine’s bake | Smallest footprint and fails loudly when the engine changes, but no city does it this way |
| 3. Upstream only | Ask Living Boston to take the changes | Cleanest result; the timing is the maintainer’s |

Approach 1 is taken because Joseph asked on 22 December 2026 that Chicago follow Boston’s recipe. The same changes are offered upstream once they are proven here.

**How it works**

1. `cities/chicago/bake.sh` runs the engine’s shared steps unchanged (downloads, map extract, elevation, shoreline, transit shapes, tile encoding) and swaps one step: the bake itself runs `cities/chicago/bake/bake.py`. The engine picks up a city’s `bake.sh` by itself.
2. That script is a copy of the engine’s `tools/bake/bake.py` at commit `a0ba8ba`. It changes as few lines as possible, each marked, and names its source commit at the top, so the two can be compared.
3. The new logic sits in one separate file, `cities/chicago/bake/skyline.py`, with its own tests.
4. The tile format does not change, so the engine reads Chicago’s tiles as it reads Boston’s.

**Rules**

| Rule | Detail |
| --- | --- |
| Height limit | 600 m in place of 120 m. The tallest part is 527 m, an antenna on Willis Tower |
| Which outline a part belongs to | The one its inside point falls in. Where it falls in several, an outline the data flags as having parts comes first, and the smallest of those takes it. 1,898 of 1,934 parts have an outline; the other 36 are skipped and listed. 49 fall in more than one |
| An outline that repeats a tower | An outline with no parts of its own is not drawn when more than half of its area lies under parts of other buildings that start below its top and rise at least as high, within 1 m. 30 outlines meet this. The test is clear-cut in the data: 28 of them are covered above 90% and two between 50% and 90%, and every other outline is covered under 30% |
| A part’s height | Its recorded height, else stories × 3.2 m + 1.2 m, the engine’s own rule. A part with neither is ignored, and so are the nine parts whose top is not above their base |
| Raised parts | A part with a minimum height starts there, with a closed underside. 116 parts give one and 59 more give a minimum story |
| Sloped parts | A single slope, a ridge or a pyramid is built when the part records how high the slope is. A single slope also needs the compass direction it falls toward. 16, 18 and 3 parts qualify. Any other roof is flat |
| A building with parts | Drawn as its parts. What they leave uncovered of the outline is drawn at the outline’s own height |
| Middle and far versions | A building with parts uses the same shapes at every distance, in place of the engine’s simplified box |
| Walls above 240 m | Drawn as stacked sections, split on a floor line of the building’s own style, so the one-byte height never runs out. Only the top section is marked as reaching a roof, so the engine draws its roof edge and red beacon there and nowhere else |
| The building’s record | Each drawn part keeps the building’s name and its own height, so clicking any part of Willis Tower names the tower. A part that matches a removed outline almost exactly takes that outline’s name when it has one. Eight outlines pass their names on this way, among them NBC Tower, whose podium outline carries another name |
| Landmark finishes | A short list of exact names in the city’s bake.json, the setting the engine already offers. It is added after the shapes are right, in a step of its own |

**Known limits of this pass**

- Where an outline carries the full height and its parts cover only the tower, the rest of the outline is drawn too tall. Sixteen buildings above 120 m leave more than 500 m² uncovered, and some of those are drawn too tall. Tribune Tower is the likeliest: its one part covers 16% of the outline and the other 84% stands at 127 m. All sixteen are listed for the landmark review in phase 4.
- Two Prudential Plaza keeps a flat top. It has no mapped parts, so its pointed crown has no source yet. The LiDAR test looks at it.
- No finish in the engine is black. Its darkest is a dark blue mirrored glass, which Willis Tower and the Hancock use. A true black, the Daley Center’s rust brown and 333 South Wabash’s red would each need a small engine change, offered upstream.
- The 101 towers above 120 m without parts become plain blocks at full height. The widest is Accenture Tower, 7,245 m² at 150 m.
- Tile size and bake time change. Both are measured against the first bake’s 193 MB and 31 minutes.
- A name can land on the wrong shape. Aqua’s tower is recorded as Radisson Blu Aqua Hotel, the name on the outline that matches it. Where two outlines flagged as having parts share a part, the smaller takes it: a 135 m² overhang of 1000M is recorded under the Graphic Arts Building next door.
- A tower mapped only as its own outline on a podium outline, with no parts, is drawn as before, tower through podium. Eleven such pairs stand above 120 m.

**Checks**

- A test reads the baked tile and finds a Willis Tower record 442 m tall. It fails today at 120 m.
- A test measures the Hancock’s width in the baked tile near its base and near its roof, and finds it narrower at the top.
- Each rule has its own test in `skyline.py`’s test file.
- Seven fixed views are photographed by a script at midday light before and after each bake that changes buildings, and put side by side. The first set was taken on 23 December 2026 and is kept on Joseph’s Mac.
- Joseph checks in the browser: Willis Tower, the Hancock, Marina City, the Aon Center, the St. Regis and Lake Point Tower close up; windows to the top of Willis, by day and at night; the Hancock’s taper and Chase Tower’s sweep; the skyline from the Whole city view; one block of ordinary houses unchanged.

**Left to the builder**

- How parts are matched to outlines quickly across 1.5 million buildings.
- The internals of `skyline.py` and the shape of its test data.
- The order of the marked changes in the copied script.

*Done when Willis Tower, the Hancock and the Aon Center stand at their real heights, Willis shows its setbacks and the Hancock its taper, and Joseph confirms the skyline in the browser.*

**After the first pass: shapes measured by LiDAR**

Decided on 22 December 2026: the first pass is built as designed, and a small LiDAR test follows it before any larger commitment.

| Source | What it is | Terms |
| --- | --- | --- |
| [USGS 3DEP survey of Cook County, 2017](https://www.usgs.gov/media/images/geiger-mode-lidar-over-chicago-il) | A public point cloud and a 2 m grid of height above ground. Boston’s recipe reads the same product from Microsoft’s Planetary Computer, which lists Cook County tiles | Public domain |
| [Cook County survey, 2022](https://data.isgs.illinois.edu/arcgis/rest/services/Elevation/IL_Cook_DSM_2022/ImageServer/info/metadata) | A denser survey, 20 points per square meter, held by the state geological survey | The state’s metadata says no restrictions apply. [The county’s own page](https://gis.cookcountyil.gov/imagery/rest/services/DEM2022/ImageServer/info/iteminfo?f=pjson) describes its data as for personal use. To confirm by email before any public use |
| An official city 3D model | None found for Chicago. Boston’s recipe is built on its city’s model |  |

Leads still to confirm come from [Blackshark’s Chicago page](https://www.blackshark.ai/sources#lod0). It credits the 2022 Cook County survey for roof steps on 467 downtown buildings and heights for 657 skyline buildings. It also names FEMA building footprints, a 25 cm NOAA aerial mosaic from 3 October 2022, 60 cm NAIP aerial images from 3 August 2025, and Census TIGER/Line water outlines. The page gives no overall license, and its own models and detections are not used.

LiDAR sees the city from above: heights, setbacks, tapers, crowns, spires and stadium bowls. It does not see facades. The 2017 survey also predates towers finished since, such as the St. Regis, so mapped parts stay the source for those.

| Level | What it adds | Status |
| --- | --- | --- |
| 1 | No cap, towers built from mapped parts with their recorded slopes, and landmark finishes | This design |
| 2 | A measured height for every building, by Boston’s method | After the test |
| 3 | Roofs shaped by the LiDAR surface downtown and at the stadiums: tapers, crowns, bowls | After the test. New work that neither the engine nor Boston’s recipe does |

**The LiDAR test.** Pull the 2017 grid for downtown and draw the Hancock, Willis Tower, Two Prudential Plaza and Soldier Field from it alone, as pictures and numbers, without changing the bake. Where the 2022 survey can be read, compare the same buildings in it. It settles four things: whether Planetary Computer’s tiles cover downtown, whether a 2 m grid gives clean shapes or lumpy ones, how its heights compare with the recorded ones, and whether either survey shows Two Prudential’s crown. Levels 2 and 3 get their own design from its result.

## Feeds

Six feeds run with no code, three transit feeds need keys and custom code, and the water and climate feeds are what make the city Chicago's own. Rows marked "to confirm" have not been tested against the live source.

| Feed | Source | Key | Work |
| --- | --- | --- | --- |
| Aircraft, with runway use | Engine, adsb.lol | None | Built in |
| Ships on the lake | Engine, Open Waters AIS | None | Built in; lake coverage to confirm |
| Sky, earthquakes, wildlife | Engine | None | Built in |
| Weather | National Weather Service, O'Hare and Midway | None | Copy Boston's airport weather feed |
| L trains | [CTA Train Tracker](https://www.transitchicago.com/developers/traintracker/) locations | Free, by application | Custom feed; positions are observed |
| CTA buses | [CTA Bus Tracker](https://transitchicago.com/developers/bustracker) | Free, by application | Custom feed; request budget needed |
| Metra | [Metra GTFS-realtime](https://metra.com/developers) | Free, with licence agreement | Small custom feed, so the key stays out of public config |
| Pace buses | To confirm | To confirm | Phase 6 |
| Divvy | Divvy station feed | None | Adapt Boston's bike feed; to confirm |
| Lake level | NOAA Great Lakes gauge | None | Adapt Seattle's 25-line tide feed; station to confirm |
| Chicago and Des Plaines rivers | USGS gauges | None | Adapt Boston's river feed |
| Weather alerts | National Weather Service | None | Copy from Boston |
| Beach and water sensors | Chicago Data Portal | None | To confirm |
| Sewer overflow notices | Water reclamation district | To confirm | To research in phase 5 |
| Road congestion | Chicago Data Portal | None | To confirm; the engine already draws road speeds |
| 311 and permits | Chicago Data Portal | None | Later; privacy rules apply |

- CTA does not appear to publish GTFS-realtime vehicle positions, which is why its feeds are custom. Confirm this in phase 3 before writing code.
- Every feed needs a source record stating publisher, terms and what was seen when tested. The engine's tests fail without one.
- Every feed labels its data as observed, estimated, scheduled, historical or simulated. A feed that is down throws an error and never invents data.

## Engine gaps to fix upstream

Chicago was expected to expose four gaps in the engine, and first light on 20 December 2026 found four more. Each becomes an issue and then a small pull request to Living Boston.

| Gap | Why Chicago hits it | Proposed fix |
| --- | --- | --- |
| One airport per city | O'Hare and Midway both need runway tracking | Let the config take a list of airports |
| Water assumed tidal and at sea level | Lake Michigan is fresh, level and about 176 m up | Let a city set the level of its open water. At first light the engine’s open water and every vessel sat at 0 m, 176.06 m below the baked lake |
| Keyed transit feeds | Metra's feed needs a key, and the public config cannot hold one | Let a transit entry name a server-side secret |
| United States feeds live in Boston's folder | Weather alerts and river gauges work nationwide | Move them into the engine so every US city gets them |
| Building heights capped at 120 m | 188 buildings in the frame are recorded taller, and Willis Tower is 442 m | Make the cap a bake setting. Until then Chicago’s own recipe lifts it |
| Building parts not used by the bake | Towers get their setbacks, and 77 their true height, only from mapped parts | Use parts in the worldwide recipe. Until then Chicago’s own recipe does |
| Building height held in one byte | Walls above 255 m lose their windows and glow red at night, as seen in the browser; 13 outlines are taller | Raise the limit in the tile format. Until then tall walls are stacked in sections |
| Camera target limited to fixed numbers | The city frame’s west 3.1 km and south 3.7 km cannot be centered, and the region frame falls outside on three sides | Take the limits from the city’s bounds |

- The engine's contributing guide sets the route: an issue on its engine-gap form, then one change on a branch made from upstream's main. The form itself lists a second airport as an example.
- Until a fix is merged, Chicago carries the smallest possible local patch and lists it in the repository's README.
- If the fork only adds `cities/chicago/`, pulling from upstream never conflicts. Local patches are the only thing that can.

## Risks to test first

Six unknowns could change the plan, and the first two are settled by the phase 2 bake.

| Risk | How it is tested | Fallback |
| --- | --- | --- |
| The lake is drawn wrong: missing, or far below the land | Look at the lakefront after the first bake | The bake's `fresh` setting, then an upstream fix |
| The region frame is too big to bake on the build machine | Try the region bake in phase 2 and note time and memory | Launch with the city frame; bake the region on a rented machine |
| CTA bus requests run out | Count a day's polls, at 10 routes per request, against the 100,000 cap | Ask CTA to raise the cap; poll buses less often |
| CTA or Metra terms do not allow public display or 48 hours of stored positions | Read both agreements before phase 3 | Shorten or switch off history for those feeds |
| Measured heights are too large or too restricted to use | Check terms on Cook County's 2022 LiDAR and whether the state's elevation services supply heights without the bulk download | The 2017 federal LiDAR, then story counts from city building records |
| Upstream fixes are not merged | Raise the first issue early and see the response | Carry small local patches |

- A Bus Tracker key allows 100,000 requests a day by default and at most 10 routes per request, per CTA's April 2025 developer guide. A Train Tracker key allows 100,000 a day.
- Cook County's 2022 point cloud is listed at 131 to 147 GB on the [Illinois clearinghouse](https://clearinghouse.isgs.illinois.edu/data/elevation/illinois-height-modernization-ilhmp). Vancouver's builder downloaded about 110 GB over 12 hours for the same purpose.
- The county's 2008 LiDAR could not be redistributed without its consent. The 2022 terms are unread.

## Methods taken from Living Islamabad

Four working methods from [Living Islamabad](https://github.com/Maryam-amjad4/living-islamabad) are adopted, and three of its features are declined. That city went from fork to public in two days, 13 and 14 December 2026.

| Method or feature | Decision | Why |
| --- | --- | --- |
| Cloud build: each change is baked on a free GitHub runner, every tile checked, screenshots saved | Adopt | Bakes without the Mac, and picture evidence on each change. The pictures are software-rendered and do not replace the browser check |
| One-day feed audit: sample each feed on a schedule and record the age of its data | Adopt | Gives "observed" a measured latency |
| Agent rules: keep original timestamps, hide expired schedules, end each task with results, assumptions and a way back | Adopt | Small rules that prevent quiet errors |
| Guided tours and riding a vehicle | Adopt sooner | The engine already reads tours from a city folder and can follow any moving vehicle, so a ride on the L needs no new code |
| Driving a car, hand-built landmark models, a touch camera pad | Decline | About 930 lines across 19 engine files, with the city's name inside the engine |
| Static hosting with no server | Decline | Free, but it cannot hold keys, and Chicago depends on keyed CTA and Metra feeds |
| Scheduled buses and simulated traffic | Decline | Needed where no live feed exists. Chicago has observed positions |

## Left to the builder

This design fixes the shape and order of the work, and leaves the details below to whoever builds each phase.

- Final bounds, once the first bake shows where the frame should end.
- The inside of each feed, following the engine's adapter guide and its model feeds: Boston's transit feed for a full example, Seattle's tide feed for the smallest.
- Poll intervals, within each provider's limits.
- Wording of rules, labels, saved views and the About text.
- The list of landmarks and their materials.

**Checks every step passes before a commit**

- `npm run probe` for any new feed, against the real endpoint.
- `npm test` and `npm run typecheck`.
- A look in the browser at `localhost:5173`.

**Where this document lives**

It moves into the repository under `docs/` once the fork exists, so Claude Code sessions can read it.

## Calls made and open questions

Seven decisions in this design were made on Joseph's behalf and are his to overturn, and one question only he can answer.

**Calls made**

- Commercial-safe feeds are the default: adsb.lol for aircraft and National Weather Service observations for weather.
- The region frame comes before the public launch, as long as it bakes. If it does not, the city frame launches first.
- Illinois only. The Indiana shore waits.
- Measured heights cover the city first. Suburbs start estimated.
- The repository is public, MIT-licensed, named `living-chicago`, and keeps the "Built on Living Boston" credit.
- Boston's deeper layers wait for phase 8.
- No email signup form at launch. The engine supports one and it can be switched on later.

**Questions for Joseph**

- [ ] Which name, link and domain should the site carry: a personal by-line, darkwinter.ai, or both?

Answered on 22 December 2026: the Mac that runs the bake has 48 GB of memory, and the city bake peaked at 4.8 GB. The region frame is still untested.
