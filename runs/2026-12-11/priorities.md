# Priorities, 2026-12-11 (Friday; unattended cloud run)

## Blocked / flagged

- **Worker checks: 29 of 30 pass** (`checks.md`, final run). The one FAIL is a flag that never blocks a publish: "Every Allocation builder has a HubSpot company" (9 builders, listed below). Call List, Scoreboard, briefs, The Rough, Ron's list, note and dashboard, HubSpot fresh, Elementix, Data health, lock step, Funnel log, Pulls, One build, Leads, Loop: all pass. The Funnel log check failed on the first pass (funnel sync had run before the Rough activity pull); it passed after `funnel.py --sync` and `rough_log.py` re-ran.

- Connectors: HubSpot, Google Sheets, Google Drive, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Mike Lipman: 3 Loops have a rep step overdue 2+ business days.** Caruso Homes and RiverWILD: Day 5 call 4 bd late (no call logged on either). Ascot Homes: Day 6 Email 2 3 bd late. All three Day 8 calls were due 2026-12-10. On the Scoreboard's flags with Mike's name.
- **Ben Conte: 1 Loop overdue 2+ business days:** NEW HOME INC LLC (Day 5 call 3 bd, Day 6 Email 2 2 bd). On the Scoreboard's flags with Ben's name.
- Ascot Homes reads differently in two places: the Scoreboard does not count Mike's 2026-12-09 call (no direction set), the Loop engine does. Ron item 21 fixes the record.
- **Apps built, not published from this run.** The hourly Publisher is the only publisher (`reference/app-threads.md`); it picks up `runs/2026-12-11/launch/` once this run is on main. Rep dashboards not updated: no per-rep dashboard is published.
- **Pool suggestions wait for Ryan:** the refill suggests only (Ryan, 2026-12-10, "A: Pool suggests"): Ben 9, Mike 6. This run did not write suggestions into the app's `picks` collection; the board's Pick column carries whatever the trunk thread wrote. No released pick was waiting to load.
- **HubSpot creates not written:** `hubspot_sync.py --plan` has 14 companies and 17 contacts ready from paid Elementix contacts (2 and 8 held). This unattended run never writes to HubSpot. 9 Allocation builders still have no HubSpot company (check_run "pool_hubspot", a flag): Giddens Homes, PHAU - LARIAT 108, Famori family, LEMA Properties, AZ Homes LLC, Cotton Oaks Estates LLC, W & W Builders, Jose Huerta Medina, LKI Realty.
- **Elementix contact file not committed** (Ryan, 2026-12-10: A): `lead-contacts-elementix.csv` (7 contacts, 2 unverified: a realtor and a Michigan wealth manager) stays in the container. KOA Group's paid job was still running.
- Keenan's sheet: Drive shows an edit 2026-12-10 22:14 UTC, but the Projects, Builders and both lead tabs are cell-for-cell unchanged: 0 new filings. `scripts/sheet_json_to_csv.py` expects the old 23-column header and the sheet now has 31; Builder Prioritization converted inline with the same logic (for the build thread; no script edited).
- HubSpot company and builder-deal exports for the Call List are copies of 2026-12-10 (too large per query). Lead, phone, board, history, My Projects, Rough activity, Scoreboard, calendar and engagement-rate pulls were live today.
- Builder Prioritization merged the 2026-12-10 loan decisions into today's `decisions-loan.csv` by hand again (load_approved.py writes it first). Same fault as yesterday; for the build thread.
- `make_launch_sheets.py` needs `dryruns/window-ranking/window-ranking.csv`; the run generated it with `scripts/window_rank.py` before the board would build.
- Verify rule: facts gathered for 6 more leads; 150 have none and 110 parcel owners are unread ("facts not gathered today").
- Elementix Priority re-check: 10 queued, all re-screened. Onyx Land Partners / Fellows Village: unsure → LOAN INTEL (Stellar Bank $2.35M land purchase loan on Fellows Rd, open; not construction; tie by street name only). Others unchanged.
- SSC (Mike, Roberta Road Townhomes) stage date 2026-12-15 is in the future; ranked 9th. For Keenan.
- 6 HubSpot matches still unsure (Onyx, Impression, Skyline, Brandywine, CW Audubon, Victory). 23 project builders missing from Keenan's Builders tab. Eval: 0 labeled rows.
- Engagement checks: 6 docs in `engage_checks`; Ben's slots for Level Up Contracting and Sangster Investments locked today (engaged), JR Homes locked since 2026-12-09 with no saved Quick check.
- Outreach Prep paused (Ryan, 2026-12-10, until the Loop runs as a HubSpot Sequence): no briefs, no Gmail drafts. Skip Tracing on hold.
- No new rule row: no research subagents, no dry run, no `refute.py`.
- Hard rules kept: nobody contacted; nothing sent; no HubSpot or Google write; nothing in `rules/`, `scripts/` or CLAUDE.md changed; app databases read only.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-08 "the Loop starts at the first effort"; 2026-12-10 "A: Pool suggests"; 2026-12-09 "Rule decides, you review exceptions").

- **96 ranked, 65 screened, master ranking 395 (143 in window).** No new filings; movement came from the Radar loader and the window ranking (36 lead-project changes).
- **Top 10:** Hopper Communities, Caruso Homes, Kinger Homes, Partners in Building, Ben Stout Construction, JR Homes, Giddens Homes, Robuck Homes, SSC, MX4 Real Estate.
- **Rows I expect Ryan to dispute:** SSC (future stage date 2026-12-15); Giddens Homes and MX4 (on the Allocation list with no HubSpot company yet).
- **Supply is not the constraint; calls are.** Mike: 4 calls vs 62 emails this month, Rough share 27% vs 55%. Nothing I would change in the rules today.

## Ryan's note

**Mike's 3 oldest Loops (Caruso, RiverWILD, Ascot) end Monday 2026-12-14. Their missing calls are the one thing to fix today.**

- **Mike:** Caruso and RiverWILD have no call logged (Day 5 call 4 bd late). Ascot's Email 2 is 3 bd late. All three Day 8 calls were due yesterday. 4 calls vs 62 emails this month.
- **Ben:** NEW HOME INC is 2 to 3 bd late (Day 5 call, Email 2). 3 builders engaged and left the Rough for My Projects (Level Up, Concept 8, Sangster). Rough 11 of 25.
- **Scoreboard:** 2 Projects to Capital Review in December (unchanged). Neither is live: NovaCasa is on HOLD, TNG Communities is Lost/Dead. Engagement rate 20.8% (goal 33%).
- **Verify rule:** 41 approved (32 to Allocation, 9 need a contact, 0 stay on the Radar), 14 held, 103 waiting on fixes (`radar-loaded.json`, `verify/verdicts.csv`). Only 6 of the 41 were approved by the rule itself.
- **Flow (Friday):** narrowest stage is still Keenan's sheet → qualifying project (1,493 → 281, 19%). In window 65 (was 27); in a Rough 22.
- **Map taps:** 2 this week (Allocation 1, Ben 1; 2 builders), 0 last week.
- Keenan's sheet: no new filings since 2026-12-05. Owner Keenan; fix: send the new filings.

| Rep | Rough | Overdue 2+ bd | Due today | Not started | Calls / emails MTD |
|---|---|---|---|---|---|
| Ben Conte | 11 of 25 (3 locked) | 1 | 5 | 2 | 17 / 49 |
| Mike Lipman | 14 of 25 | 3 | 2 | 1 | 4 / 62 |

**Decisions, in order:**
1. **Mike's 3 Loops.** A: talk to Mike today; calls on Caruso, RiverWILD and Ascot before Monday (my pick: without them all three return to the Pool unworked). B: let the clocks run out. Would change my mind: Mike says the calls happened and weren't logged (then it's Ron item 6).
2. **Release the Pool suggestions?** A: release Ben's 9 today, hold Mike's 6 until his overdue calls are logged (my pick: Ben is working his Loops). B: release all 15. C: release none.
3. **31 HubSpot creates.** A: have the trunk thread run `release_creates` today, once Ron makes the owner optional (item 17) (my pick: paid contacts sit outside HubSpot until then). B: wait for Monday.

## Touches due and overdue

From `rough-loop-touches.csv` (rough-state.json + HubSpot Rough activity pulled 2026-12-11; `rough_kpi.loop_status`). A missing log counts as not done. The Day 3 CEO reply is off (live=false) and never due.

| Rep | Builder | Arm | Day 1 | Overdue | Due today |
|---|---|---|---|---|---|
| Mike Lipman | Caruso Homes | loop | 2026-12-01 | Day 5 call (due 12-07, 4 bd); Day 8 call (due 12-10, 1 bd) | — |
| Mike Lipman | RiverWILD | loop | 2026-12-01 | Day 5 call (due 12-07, 4 bd); Day 8 call (due 12-10, 1 bd) | — |
| Mike Lipman | Ascot Homes | loop | 2026-12-01 | Day 6 Email 2 (due 12-08, 3 bd); Day 8 call (due 12-10, 1 bd) | — |
| Ben Conte | NEW HOME INC LLC | loop | 2026-12-02 | Day 5 call (due 12-08, 3 bd); Day 6 Email 2 (due 12-09, 2 bd) | Day 8 call |
| Ben Conte | TRIPLE A HOMES INC | loop | 2026-12-04 | Day 5 call (due 12-10, 1 bd) | Day 6 Email 2 |
| Ben Conte | TruForge Homes | loop | 2026-12-07 | — | Day 5 call |
| Ben Conte | Hopper Communities | loop | not started | — | Day 1 call + Email 1 |
| Ben Conte | Niblock Homes | loop | not started | — | Day 1 call + Email 1 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | 2026-12-07 | — | Day 5 call |
| Mike Lipman | America Intownhomes | loop | 2026-12-07 | — | Day 5 call |

Control-arm builders (own cadence, never late): Ben: Impression Homes (not started), Partners in Building, Precision Custom Homes. Mike: Weaver, Durham Building Co, Massengill, Baker Residential, Newmark, SSC (not started), TL Hardin. Locked on the Quick check (Ben): Level Up Contracting, Sangster Investments, JR Homes.

**Pull-backs for Ron's list: none.** No Loop has passed its 10-business-day clock; the earliest (Ascot, Caruso, RiverWILD) end 2026-12-14.

## For each specialist tomorrow

- **Builder Prioritization:** keep gathering Verify facts (150 waiting); use the full 25 unlocks if the queue allows; re-read KOA Group's job free. Skip Cabletex-type non-builders.
- **Scoreboard:** read today's `rough-state.json` (it ran before it existed today); keep Ascot's directionless call noted until Ron fixes it.
- **Outreach Prep:** paused. **Skip Tracing:** on hold.

## Script blocks (`strategist_status.py`)

### What moved since the previous run

Previous run: 2026-12-10.
- Michael Lipman: touches 61 -> 66, replies None -> None, new_builders 8 -> 8, engaged_entered 2 -> 3, submissions 0 -> 0, capital_review 0 -> 0
- Ben Conte: touches 47 -> 66, replies None -> None, new_builders 6 -> 9, engaged_entered 10 -> 13, submissions 1 -> 1, capital_review 2 -> 2
- Call List: 11 builders new to the ranked list (AZ Homes LLC, Cotton Oaks Estates LLC, Famori family, Giddens Homes, Jose Huerta Medina, LEMA Properties, LKI Realty, Marbella Homes, Onyx Land Partners / BB Residential Group, PHAU - LARIAT 108, W & W Builders); 1 left it (Heaven Dream Homes).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-23 to 2026-12-11; Michael Lipman: 53 builders touched, 0 meet 6 touches + 3 calls, 49 with no logged call; Ben Conte: 53 builders touched, 0 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-15).
Due now (touches short, inside the window): 90 builders (Michael Lipman: 44; Ben Conte: 46). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 217 days ago; quiet > 14 days, re-queued |
| 2 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 53 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 179 days ago; quiet > 14 days, re-queued |
| 4 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 450 days ago; quiet > 14 days, re-queued |
| 5 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Giddens Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 184 days ago; quiet > 14 days, re-queued |
| 9 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | MX4 Real Estate & Investments Group / MX4 Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | CMC Enterprises | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | PHAU - LARIAT 108 | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | Riverway Homes | Ben Conte | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 16 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 172 days ago; quiet > 14 days, re-queued |
| 17 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 18 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | Famori family | unassigned | none | today (touch 1 of 6) | no touch logged |
| 20 | Phil Stone Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | LAMCO CUSTOM BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 136 days ago; quiet > 14 days, re-queued |
| 23 | SKYLINE HOME BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | LEMA Properties | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | AZ Homes LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | Cotton Oaks Estates LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 28 | W & W Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 472 days ago; quiet > 14 days, re-queued |
| 30 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 169 days ago; quiet > 14 days, re-queued |
| 31 | Jose Huerta Medina | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 33 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 177 days ago; quiet > 14 days, re-queued |
| 35 | Onyx Land Partners / BB Residential Group | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 25 days ago; quiet > 14 days, re-queued |
| 38 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 39 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 778 days ago; quiet > 14 days, re-queued |
| 40 | Evans Coghill Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 42 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 51 days ago; quiet > 14 days, re-queued |
| 43 | CLEAR CONSTRUCTION GROUP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 179 days ago; quiet > 14 days, re-queued |
| 45 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 46 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 134 days ago; quiet > 14 days, re-queued |
| 47 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 500 days ago; quiet > 14 days, re-queued |
| 50 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 150 days ago; quiet > 14 days, re-queued |
| 51 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 171 days ago; quiet > 14 days, re-queued |
| 53 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 171 days ago; quiet > 14 days, re-queued |
| 54 | Tiara Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Better Path Homes | Ben Conte | 2026-09-28 | today (touch 1 of a new loop) | last touch 2026-09-28, 74 days ago; quiet > 14 days, re-queued |
| 56 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 694 days ago; quiet > 14 days, re-queued |
| 57 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 55 days ago; quiet > 14 days, re-queued |
| 59 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 256 days ago; quiet > 14 days, re-queued |
| 60 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 213 days ago; quiet > 14 days, re-queued |
| 61 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 254 days ago; quiet > 14 days, re-queued |
| 64 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 233 days ago; quiet > 14 days, re-queued |
| 65 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 66 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 70 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 443 days ago; quiet > 14 days, re-queued |
| 71 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 73 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Olympia & Wright Homes | Ben Conte | 2026-02-23 | today (touch 1 of a new loop) | last touch 2026-02-23, 291 days ago; quiet > 14 days, re-queued |
| 75 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 171 days ago; quiet > 14 days, re-queued |
| 77 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 151 days ago; quiet > 14 days, re-queued |
| 78 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 254 days ago; quiet > 14 days, re-queued |
| 79 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 165 days ago; quiet > 14 days, re-queued |
| 80 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 81 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 82 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 239 days ago; quiet > 14 days, re-queued |
| 84 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 409 days ago; quiet > 14 days, re-queued |
| 85 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 86 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 87 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 778 days ago; quiet > 14 days, re-queued |
| 88 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 89 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 90 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 91 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 92 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 93 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 94 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 501 days ago; quiet > 14 days, re-queued |
| 95 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 96 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 151 days ago; quiet > 14 days, re-queued |

