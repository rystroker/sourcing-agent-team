# Priorities, 2026-12-17 (Thursday; unattended cloud run)

## Blocked / flagged

- **APPS NOT PUBLISHED.** `refresh_today.py` reads NOT READY TO PUBLISH: check_run "Funnel log" FAILS with 8 findings (the Rough view in `rough-state.json` and the funnel log disagree on Massengill Design-Build, Giddens Homes, PRECISION CUSTOM HOMES and DURHAM BUILDING CO LLC). Today's log shows duplicate `rough_record` exits (Level Up, Robuck, Sangster twice each), so `rough.py` likely ran twice in this run. Rules forbid hand edits to `data/events/funnel.csv`, `rough-state.json` or `check_run.py`, so nothing was published; reps' Call Sheets show yesterday's build (GTM v155 / Reps v206). For the Agent Architecture / main trunk thread: first run on the one-door merge (D-052/D-053).
- **Worker checks (`checks.md`):** 3 FAIL, the rest pass. (1) Funnel log, 8 (above; no retry possible without a code or log fix). (2) Strategist note, 1: priorities.md not yet written at check time; written now. (3) Priority dates, 1: Evans Coghill Homes · The Childers Subdivision has no date (Keenan; a flag, does not block). Call List, Scoreboard, The Rough, Ron's list, HubSpot fresh, Elementix, Data health, Pulls, One build, lock step: pass.
- **Ben Conte: 1 Loop overdue 2+ business days:** NEW HOME INC LLC (Day 12, up to 7 bd late; past Day 10). On the Scoreboard flags with Ben's name.
- **Mike Lipman: 6 Loops overdue 2+ business days:** RiverWILD (8 bd), Ascot Homes (5), Caruso Homes (5) all past Day 10; BUILD RALEIGH (4), America Intownhomes (4), South Creek Construction (3). On the Scoreboard flags with Mike's name.
- **17 of 50 Rough slots open (Mike 7, Ben 10), 0 refills:** the Pool offers 0; 9 projects (402 lots) wait in "Ready for your approval" on the Signal Radar.
- `rough.py` printed "no ranked candidates (call-list.csv missing or empty)": under one-door the refill reads `pool.json` (offer 0); the message is stale wording, not a missing Call List (call-list.csv is built). For the main trunk.
- `rough-lifecycle.csv` missing: no lifecycle check today. Callbacks not measurable (callback property absent on COMPANY; Ron item 3).
- **Keenan's sheet not re-pulled:** Drive shows it unchanged since 2026-12-14 20:54 UTC; `data/sheet-2026-12-17/` carries the snapshot forward.
- Elementix: 5 lead re-checks done (`lead-loan-checks-2026-12-17.csv`); 1 Priority re-check due and not run (Giddens Homes, last checked 2026-12-09; non-blocking). Web lookup queues empty; unlock queue 0; no paid unlock.
- HubSpot creates planned, not written (`hubspot-creates.json`): ready 10 contacts, 21 Leads, 5 owner sets, 4 Lead owner sets; held 1 company, 2 contacts; blocked 1 company, 3 Leads. This unattended run never writes to HubSpot.
- Scoreboard: HDI_VCI_KNX moved back from Capital Review (12-11) to New Submission (12-16); WickendenPartners the same (Ron item 29). Scoreboard deals rest on yesterday's submitted cohort plus today's modified deals (matched), not a full re-pull.
- Gate engine: 13 diff rows (`gates-diff.csv`). Jev doctor ok (jev-1.14.0).
- Outreach Prep paused (`rules/workers.json`): no briefs, no Gmail drafts. Skip Tracing on hold.
- Connectors: HubSpot yes, Google Drive yes (sheet metadata), Gmail yes (list_drafts only), Elementix yes, app databases yes (read). Google Sheets tool not called (sheet unchanged per Drive).
- Hard rules kept: nobody contacted; nothing sent; no HubSpot or Google write; nothing in `rules/`, `scripts/` or CLAUDE.md changed.

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-17; HubSpot rough-activity pull 2026-12-17 10:36 UTC, activity through 2026-12-16). A missing log counts as not done. "Due today" is not yet logged because today's activity is not in.

| Rep | Builder | Arm | Loop day | Due today | Logged | Overdue (late bd) | Max late |
|---|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | 12 | - | - | Day 5 follow-up call 7 bd; Day 6 Email 2 6 bd; Day 8 follow-up call 4 bd; Day 10 Email 3 2 bd | 7 |
| Ben Conte | TruForge Homes | loop | 9 | - | - | Day 8 follow-up call 1 bd | 1 |
| Ben Conte | Arthur Rutenberg Homes franchise | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Evans Coghill Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | PINNACLE HOMES USA | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Niblock Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | RiverWILD | loop | 13 | - | - | Day 5 follow-up call 8 bd; Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 8 |
| Michael Lipman | Ascot Homes | loop | 13 | - | - | Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 5 |
| Michael Lipman | Caruso Homes | loop | 13 | - | - | Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 5 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 9 | - | - | Day 5 follow-up call 4 bd; Day 6 Email 2 3 bd; Day 8 follow-up call 1 bd | 4 |
| Michael Lipman | America Intownhomes | loop | 9 | - | - | Day 5 follow-up call 4 bd; Day 6 Email 2 3 bd; Day 8 follow-up call 1 bd | 4 |
| Michael Lipman | South Creek Construction | loop | 8 | Day 8 follow-up call | no | Day 5 follow-up call 3 bd | 3 |
| Michael Lipman | Baker Residential | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | WEAVER HOMES | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Four Corners of Charlotte | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Scott Lee Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |

**Pull-backs for Ron (Loop clock passed):** Ascot Homes, Caruso Homes, RiverWILD (Mike, Day 13) and NEW HOME INC LLC (Ben, Day 12): Ron items 36, 37, 38, 42. Control windows closed today: Massengill Design-Build (Mike), PRECISION CUSTOM HOMES (Ben): item 46.

## Strategist pass on today's Call List

- Same sheet as yesterday (unchanged since 2026-12-14): 0 builders new to the ranked list, 0 left it.
- **The constraint is supply into the Rough.** 17 of 50 slots idle; the one door (D-053) now sends every never-allocated project through Radar approval, and 9 are ready for Ryan's click.
- Follow-up calls remain the second constraint: Mike 1 logged call on Dec 15 and 1 on Dec 16 against 6 and 10 emails; Ben 11 and 5.
- No rule change from me today; dashboard rows 2 and 3 are rule proposals for Ryan (D-047: rules, not single-builder calls).

## Ryan's note

**4 Projects to Capital Review in December (unchanged); 5 Project submissions. 17 Rough slots sit empty until you approve the 9 Ready projects on the Radar.**

- **Apps not published today:** the funnel-log check failed on the first one-door run (duplicate Rough events). Reps see yesterday's Call Sheets. Needs the main trunk thread.
- **Mike:** Rough 18 of 25. 6 Loops 3 to 8 bd late; Ascot, Caruso, RiverWILD past Day 10. Rough share 29% vs 55% target.
- **Ben:** Rough 15 of 25. NEW HOME INC past Day 10 (7 bd late). Rough share 58%.
- Engagement rate (both reps): 21.0% (165 of 787), `engagement-rate.json`.

| Rep | Rough | Overdue 2+ bd | Past Day 10 | Not started |
|---|---|---|---|---|
| Ben Conte | 15 of 25 | 1 | 1 | 4 |
| Mike Lipman | 18 of 25 | 6 | 3 | 6 |

Source: `rough-state.json`, `rough-loop-touches.csv` 2026-12-17; Scoreboard queries D1, D3 (`scoreboard.md`).

**Decisions, in order:**
1. **Approve the 9 Ready projects (402 lots).** A: approve and release all 9 today (my pick: 17 idle slots). B: a subset. C: hold. Would change my mind: a Ready project failing its HubSpot create.
2. **Rule: a Loop past Day 10 gives up its slot.** A: slot opens 2 bd after Day 10, builder eligible again after 2 quiet weeks (my pick; frees 4 slots today). B: keep pulling back by hand. Would change my mind: reps say the calls happened unlogged.
3. **Rule: owner follows the rep the builder responded to** (Kinger → Mike, Robuck → Ben today). A: standing yes for blank or stale owners (my pick). B: one yes per builder (D-028).

Rep dashboards not updated: apps not published today.

## What each specialist should do differently tomorrow

- Builder Prioritization: nothing new on the sheet; re-check Giddens Homes' loan screen.
- Scoreboard: re-pull the full submitted cohort, not only modified deals.
- Strategist (this run): `rough.py` must run once per day folder; the fork ran out of turns before priorities.md.

## Script blocks (`scripts/strategist_status.py`)

### What moved since the previous run

Previous run: 2026-12-16.
- Michael Lipman: touches 99 -> 99, replies None -> None, new_builders 15 -> 15, engaged_entered 6 -> 7, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 104 -> 104, replies None -> None, new_builders 12 -> 12, engaged_entered 16 -> 16, submissions 2 -> 2, capital_review 2 -> 2
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-17; Michael Lipman: 66 builders touched, 0 meet 6 touches + 3 calls, 56 with no logged call; Ben Conte: 62 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 109 builders (Michael Lipman: 56; Ben Conte: 53). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 223 days ago; quiet > 14 days, re-queued |
| 2 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 59 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 185 days ago; quiet > 14 days, re-queued |
| 4 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 456 days ago; quiet > 14 days, re-queued |
| 5 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 190 days ago; quiet > 14 days, re-queued |
| 6 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 23 days ago; quiet > 14 days, re-queued |
| 10 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 178 days ago; quiet > 14 days, re-queued |
| 11 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 142 days ago; quiet > 14 days, re-queued |
| 14 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 24 days ago; quiet > 14 days, re-queued |
| 15 | Giddens Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 23 days ago; quiet > 14 days, re-queued |
| 17 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 478 days ago; quiet > 14 days, re-queued |
| 18 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 19 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 175 days ago; quiet > 14 days, re-queued |
| 20 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 31 days ago; quiet > 14 days, re-queued |
| 23 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 24 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 784 days ago; quiet > 14 days, re-queued |
| 25 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 57 days ago; quiet > 14 days, re-queued |
| 27 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 185 days ago; quiet > 14 days, re-queued |
| 28 | Mangum Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 30 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 140 days ago; quiet > 14 days, re-queued |
| 31 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 506 days ago; quiet > 14 days, re-queued |
| 32 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | Veer Homes | Ben Conte | 2026-11-30 | today (next touch of 6; window closes 2026-12-21) | inside a 15-business-day window |
| 34 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 156 days ago; quiet > 14 days, re-queued |
| 36 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 177 days ago; quiet > 14 days, re-queued |
| 38 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 177 days ago; quiet > 14 days, re-queued |
| 39 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 61 days ago; quiet > 14 days, re-queued |
| 40 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 700 days ago; quiet > 14 days, re-queued |
| 41 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 262 days ago; quiet > 14 days, re-queued |
| 42 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 219 days ago; quiet > 14 days, re-queued |
| 43 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 260 days ago; quiet > 14 days, re-queued |
| 46 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 239 days ago; quiet > 14 days, re-queued |
| 48 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 49 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 183 days ago; quiet > 14 days, re-queued |
| 50 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 449 days ago; quiet > 14 days, re-queued |
| 55 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 57 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 177 days ago; quiet > 14 days, re-queued |
| 60 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 157 days ago; quiet > 14 days, re-queued |
| 61 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 260 days ago; quiet > 14 days, re-queued |
| 62 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 171 days ago; quiet > 14 days, re-queued |
| 63 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 64 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 245 days ago; quiet > 14 days, re-queued |
| 66 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 415 days ago; quiet > 14 days, re-queued |
| 67 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 69 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 784 days ago; quiet > 14 days, re-queued |
| 70 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 71 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 507 days ago; quiet > 14 days, re-queued |
| 78 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 157 days ago; quiet > 14 days, re-queued |

