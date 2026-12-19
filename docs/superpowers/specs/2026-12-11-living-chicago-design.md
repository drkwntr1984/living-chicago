# Living Chicago: design

Dec 11, 2026 · @Joseph Sanchez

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
4. **Skyline.** Bring in measured heights for the city. Add materials for named landmarks, the community areas, the loading-screen skyline and the first guided tour. *Done when Willis Tower, the Hancock and the Aon Center stand at their real heights.*
5. **Water and climate.** Add the lake level, river gauges, weather alerts and beach sensors as feeds. Add flood and shoreline overlays, and the first rules that read across them. *Done when the feed says something true about lake, river and weather together.*
6. **Region.** Widen to the region frame, if phase 2 showed it bakes. Add Pace buses and the collar-county areas. *Done when a Metra train can be followed from Union Station to Aurora.*
7. **Go public.** Confirm the commercial-safe feeds are in place, make the poster and link preview, deploy behind Cloudflare, publish the tiles and open the Living World pull request. *Done when the public address loads without an account.*
8. **Depth.** Add building records, the year slider, further tours, buildings to come and maps of the past. This is where it passes Boston rather than matching it.

Upstream fixes are raised as they are found, starting in phase 2, and do not block a phase.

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

Chicago is expected to expose four gaps in the engine, and each becomes an issue and then a small pull request to Living Boston.

| Gap | Why Chicago hits it | Proposed fix |
| --- | --- | --- |
| One airport per city | O'Hare and Midway both need runway tracking | Let the config take a list of airports |
| Water assumed tidal and at sea level | Lake Michigan is fresh, level and about 176 m up | Depends on what the phase 2 bake shows |
| Keyed transit feeds | Metra's feed needs a key, and the public config cannot hold one | Let a transit entry name a server-side secret |
| United States feeds live in Boston's folder | Weather alerts and river gauges work nationwide | Move them into the engine so every US city gets them |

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

Seven decisions in this design were made on Joseph's behalf and are his to overturn, and two questions only he can answer.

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
- [ ] How much memory does the machine that will run the bake have? The city frame needs about 4 GB and the region frame is untested. The cloud build gives a second answer.
