# Priorities, 2026-12-22 (Tuesday; unattended cloud run)

## Blocked / flagged
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only) and Jev all answered.
- **APPS PUBLISHED: Reps v261 / GTM v211; Lead gates v62.** refresh_today READY on its third build (first build: One build "gtm-app differs"; second: Rough older than today's history, fixed by re-running the Rough block). Live checks PASS on both apps.
- **Worker checks (check_run.py, runs/2026-12-22/checks.md):** Builder Prioritization pass; Scoreboard pass; The Rough pass; Ron's list pass. Still FAIL, flags only: Priority dates (1: Giddens Homes · Scofield Farms Phase 2, no date on record); One build (gtm-app differs on re-check, the same flake as Dec 18, 20, 21; refresh_today passed and both apps were published from one build).
- 16 Elementix re-checks due (held, not blocking): not run in this unattended run.
- Loan decisions were not seeded this morning (load_approved.py wrote decisions-loan.csv first); Builder Prioritization merged Dec 21's rows. 18 builders were briefly held, none after the merge.
- HubSpot match uses `data/hubspot/companies-2026-12-11.csv` (11 days old); weak matches left flagged.
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)").
- Coverage: 871 in = 26 ready + 818 held + 14 waiting + 13 with a check not run (12 "HubSpot read-back", owner: the Radar release run; 1 web/builder check: Shaw Ridge III). The Dec 20 load: all 36 gated.
- Contact unlocks: 0 queued after the second gate run (4 at the first; First Texas Homes' 3 projects and DESIGNER CONSTRUCTION re-gated with a contact on file). No paid lookup made.
- No new filings: Market Data wrote 0 change rows (no scraper feed yet; owners Matt, Keenan, Trevor).
- Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts). Rep dashboards not pushed: no per-rep copy is live.
- `rough-loop-touches.csv` has no script; the Strategist wrote it from rough-state.json (loop.py plays). Main trunk: give it a writer.

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-22, loop.py; HubSpot rough-activity pull 2026-12-22 ~10:41 UTC: 135 activities on 45 Rough builders since 2026-12-01, calls out 45, emails out 69). A missing log counts as not done. 33 builders in the Rough (Ben 17, Mike 16 incl. Giddens Homes locked for Mike's engagement check).

**Overdue (2+ business days = Scoreboard flag, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Michael Lipman | RiverWILD | loop | 16 | Day 5 call 11; Day 8 call 8; Day 10 Email 3 6 | 11 | 2/6 |
| Ben Conte | NEW HOME INC LLC | loop | 15 | Day 5 call 10; Day 6 Email 2 9; Day 8 call 7; Day 10 Email 3 5 | 10 | 2/6 |
| Michael Lipman | Ascot Homes | loop | 16 | Day 8 call 8; Day 10 Email 3 6 | 8 | 3/6 |
| Michael Lipman | Caruso Homes | loop | 16 | Day 8 call 8; Day 10 Email 3 6 | 8 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 12 | Day 5 call 7; Day 6 Email 2 6; Day 8 call 4; Day 10 Email 3 2 | 7 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 12 | Day 5 call 7; Day 6 Email 2 6; Day 8 call 4; Day 10 Email 3 2 | 7 | 1/6 |
| Michael Lipman | South Creek Construction | loop | 11 | Day 5 call 6; Day 8 call 3; Day 10 Email 3 1 | 6 | 2/6 |
| Ben Conte | TruForge Homes | loop | 12 | Day 8 call 4; Day 10 Email 3 2 | 4 | 4/6 |
| Michael Lipman | CMC Enterprises | loop | 7 | Day 5 call 2; Day 6 Email 2 1 | 2 | 1/6 |

**Due today or 1 bd late:** Ben Conte: Mangum Design-Build (Day 5 follow-up call, due today); Hopper Communities (Day 5 follow-up call, 1 bd late).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 9. Ben: Niblock Homes, Adeo Homes, Marbella Homes, Rockhaven Homes, Risewell Homes (control). Mike: Baker Residential, WEAVER HOMES, Four Corners of Charlotte, Scott Lee Homes.

**Pull-backs (Loop clock passed; Ron's list items 36–38, 42, 48–51):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 16), BUILD RALEIGH, LLC and America Intownhomes (Day 12), South Creek Construction (Day 11, new); Ben: NEW HOME INC LLC (Day 15), TruForge Homes (Day 12). All still hold their slots pending Ryan's Day 10 rule (D2). Control exits today: Newmark Homes, TL Hardin Group (Mike; item 52).

## Strategist pass on today's Call List
- 86 ranked (49 in a call window), 54 next up; 6 new to the ranked list (Astoria, Biltmore, Brock Built, David Lindsey Homes, Impression Homes NC, KM Homes), 7 left (moved to the Radar's own path: AZ Homes, BP Acquisition, Bridgeport, JSII, LKI Realty, R & A, Rea Farms). Loan drops: Kinger Development, BHD Homes.
- No allocation today: 0 slots filled (rough.py); 4 removed by Bad lead reports, 2 Control exits. Nothing loads without Ryan's Release (D-033).
- The Pool now offers **10 projects from 8 builders**: First Texas Homes (3), Brock Built, KM Homes, GFO Home, Astoria, Biltmore, MTY Builders, Stonemanor. 17 slots are open. Supply is no longer the constraint; the release is.

## Ryan's note
**Decided:** Rough 25 per rep; allocation only through your Radar approval + Release; every new lead processed before approvals (D-091). **Open:** D1 release, D2 Day 10 rule, D3 owner rule.

- **Apps refreshed this morning:** Reps v261, GTM v211, Lead gates v62.
- **All 36 leads of the Dec 20 load are gated** (coverage Dec 22: 36 gated, 0 dropped, 0 with no row).
- **Open slots: 17 of 50** (Mike 9, Ben 8). Pool offers 10 projects / 8 builders.
- **Late Loops (9 builders 2+ bd late):** Mike: RiverWILD 11 bd, Ascot 8, Caruso 8, BUILD RALEIGH 7, America Intownhomes 7, South Creek 6, CMC 2. Ben: NEW HOME INC LLC 10, TruForge 4.
- **4 Bad leads wait for your review** (SSC, Pinnacle, Evans Coghill, Arthur Rutenberg; GTM tab).
- **Scoreboard:** Capital Review this month **6** (last month 2); submissions 8; Deals 1. Engagement rate 21.0% (goal 33%).

Decisions, in order:
1. **D1 Release — pick A:** release the 8 offered builders today (Mike 4, Ben 4). Evidence: pool.json Dec 22 (offer 10), rough-state.json (17 open). Changes my mind: a rep says the list is wrong.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 8 Loops past the clock hold slots (rough-loop-touches.csv Dec 22). Changes my mind: reps log the missing steps today.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: board owners + My Projects pulls Dec 22.

Rep dashboards not updated: no per-rep copy is live. Usage: see usage.md.

- [ ] Ryan: release the 8 Pool builders on the Allocation board (owner: Ryan, Tue 2026-12-22)

## What each specialist should do differently tomorrow
- Builder Prioritization: seed decisions-loan.csv from the previous run before load_approved.py writes it; refresh the HubSpot company dump (11 days old).
- Scoreboard: run the Deals pull for the page (scoreboard-deals.json) so it does not fall back.
- Outreach Prep: call-sheet drafts only; nothing to rewrite until reference/rep-email-examples/ has the reps' emails.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-22T10:34:11; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 7 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-21.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Tuesday 2026-12-22, pulled about 05:45 ET. Capital Review this month 6 (last month 2). Three biggest logging gaps: (1) Calls vs emails this month: Michael 11 outbound calls against 103 emails, Ben 37 against 77 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Mi
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-21.
- Michael Lipman: touches 113 -> 114, replies None -> None, new_builders 17 -> 17, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 114 -> 114, replies None -> None, new_builders 12 -> 12, engaged_entered 19 -> 19, submissions 5 -> 5, capital_review 4 -> 4
- Call List: 6 builders new to the ranked list (ASTORIA HOMES, BILTMORE HOMES, BROCK BUILT HOMES LLC, DAVID LINDSEY HOMES INC, Impression Homes LLC (NC; Stephen Terpak), KM Homes); 7 left it (AZ Homes, BP Acquisition Co, Bridgeport Homes, JSII Builders, LKI Realty, R & A Custom Builders, Rea Farms Construction).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-22; Michael Lipman: 71 builders touched, 0 meet 6 touches + 3 calls, 61 with no logged call; Ben Conte: 63 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 113 builders (Ben Conte: 53; Michael Lipman: 60). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 64 days ago; quiet > 14 days, re-queued |
| 2 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 228 days ago; quiet > 14 days, re-queued |
| 3 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 158 days ago; quiet > 14 days, re-queued |
| 4 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 190 days ago; quiet > 14 days, re-queued |
| 5 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 183 days ago; quiet > 14 days, re-queued |
| 6 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 461 days ago; quiet > 14 days, re-queued |
| 7 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 195 days ago; quiet > 14 days, re-queued |
| 8 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Impression Homes | Ben Conte | none | today (touch 1 of 6) | no touch logged |
| 11 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 28 days ago; quiet > 14 days, re-queued |
| 12 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 176 days ago; quiet > 14 days, re-queued |
| 13 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 147 days ago; quiet > 14 days, re-queued |
| 17 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 265 days ago; quiet > 14 days, re-queued |
| 18 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 29 days ago; quiet > 14 days, re-queued |
| 19 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 28 days ago; quiet > 14 days, re-queued |
| 20 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 21 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 483 days ago; quiet > 14 days, re-queued |
| 23 | MTY Builders | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 28 days ago; quiet > 14 days, re-queued |
| 24 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 180 days ago; quiet > 14 days, re-queued |
| 25 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 28 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 36 days ago; quiet > 14 days, re-queued |
| 29 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 789 days ago; quiet > 14 days, re-queued |
| 30 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 62 days ago; quiet > 14 days, re-queued |
| 32 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 190 days ago; quiet > 14 days, re-queued |
| 33 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 35 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 145 days ago; quiet > 14 days, re-queued |
| 36 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 511 days ago; quiet > 14 days, re-queued |
| 37 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 161 days ago; quiet > 14 days, re-queued |
| 40 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 182 days ago; quiet > 14 days, re-queued |
| 42 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 182 days ago; quiet > 14 days, re-queued |
| 43 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 705 days ago; quiet > 14 days, re-queued |
| 44 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 66 days ago; quiet > 14 days, re-queued |
| 45 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 267 days ago; quiet > 14 days, re-queued |
| 46 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 224 days ago; quiet > 14 days, re-queued |
| 48 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 244 days ago; quiet > 14 days, re-queued |
| 51 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 52 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 188 days ago; quiet > 14 days, re-queued |
| 53 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 454 days ago; quiet > 14 days, re-queued |
| 57 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 59 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | DAVID LINDSEY HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | KM Homes | 488628763 | 2026-09-10 | today (touch 1 of a new loop) | last touch 2026-09-10, 103 days ago; quiet > 14 days, re-queued |
| 63 | Impression Homes LLC (NC; Stephen Terpak) | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 224 days ago; quiet > 14 days, re-queued |
| 64 | BILTMORE HOMES | Ben Conte | 2026-06-12 | today (touch 1 of a new loop) | last touch 2026-06-12, 193 days ago; quiet > 14 days, re-queued |
| 65 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 182 days ago; quiet > 14 days, re-queued |
| 66 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 162 days ago; quiet > 14 days, re-queued |
| 67 | BROCK BUILT HOMES LLC | 488628763 | 2026-11-19 | today (touch 1 of a new loop) | last touch 2026-11-19, 33 days ago; quiet > 14 days, re-queued |
| 68 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 265 days ago; quiet > 14 days, re-queued |
| 69 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 70 | ASTORIA HOMES | Ben Conte | 2026-04-23 | today (touch 1 of a new loop) | last touch 2026-04-23, 243 days ago; quiet > 14 days, re-queued |
| 71 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 250 days ago; quiet > 14 days, re-queued |
| 74 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 420 days ago; quiet > 14 days, re-queued |
| 75 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 77 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 789 days ago; quiet > 14 days, re-queued |
| 78 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 81 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 82 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 84 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 85 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 512 days ago; quiet > 14 days, re-queued |
| 86 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 162 days ago; quiet > 14 days, re-queued |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-22, no earlier run to compare; rep feedback rows: 0 |

### Ranking logic in force (rules/prioritization.json 2026-12-10.2)

`rules/priority-framework.md` in two lines: a builder needs outside capital at two county filings, the plan (A&D money soon) and the plat (construction loan now, our product), so recency and stage need carry 0.65 of one urgency-first score (recency 0.40, stage_need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05). `p_financed` is the graded chance the lead project already has its loan, from the three-part Elementix screen; only a site-tied loan at or above 0.85 drops a row, and every other doubt is a flag plus a Clean-up line.

**stage_need** (how soon the loan is needed; 1.0 = finished lots, construction loan now)

| Stage key | Score | Evidence |
|---|---|---|
| plan_review | 0.9 | least likely financed, loan 12-18 months out |
| plan_sitework | 0.7 | A&D money already placed, construction loan 8-12 months out |
| plan_bonding | 0.9 | plat follows the bond by about 3 weeks |
| plat | 1.0 | loan 3-7 months after the plat; our product |
| plat_started | 0.8 | financed at the same rate as untouched plats (21% vs 18%), a lender visible on some lots |
| building | 0.25 | Ryan: started homes don't likely flag capital needed (research had 0.4) |
| plan | 0.7 | generic plan score when the sub-stage is not on the sheet |

Source line: Researched 2026-11-27 (research/stage-timing/findings.md; Mecklenburg records 390 plats, 31 artifacts, 79-project Elementix sample): plat 1.0 (loan 3-7 months after the plat, our product); plan_bonding 0.9 (plat follows the bond by ~3 weeks); plat_started 0.8 (financed at the same rate as untouched plats, 21% vs 18%, but a lender is visible on some lots); plan_sitework 0.7 (A&D money already placed, construction loan 8-12 months out); plan_review 0.5 (least likely financed, loan 12-18 months out); building 0.25 (Ryan: started homes don't likely flag capital needed; research had 0.4). These are

**p_financed priors** (probability the lead project already has its loan, before the age term and the screen evidence)

| Stage key | Prior | Age weight (added over the horizon) | Horizon days |
|---|---|---|---|
| plan | 0.1 | +0.3 | 730 |
| plat | 0.15 | +0.5 | 365 |
| building | 0.4 | +0.4 | 365 |
| plat_started | 0.25 | +0.45 | 365 |
| plan_review | 0.05 | +0.25 | 730 |
| plan_sitework | 0.2 | +0.35 | 730 |
| plan_bonding | 0.15 | +0.4 | 730 |

Other terms: site-tied loan 0.95 (drop at 0.85); not screened / entity not found 0.5; no site check 0.35; unsure evidence 0.6; ceiling without a site tie 0.85; per-lot loans 0.3 + 0.5 x share of lots financed; bank facility: no floor (flag only).
Evidence lines: A plan-filed project has not started the work that needs capital, so it starts low and ages slowly. A recorded plat means horizontal is paid for and the construction loan is next; those are typically recorded within months, so age counts faster. A Building-homes project already has permits, so it starts high. Without a site-level check, nothing above 0.85 can be claimed either way; a drop needs a  Age horizon: Ryan 2026-11-27 (in the stage-research session): permit hazard on 72 Mecklenburg plats of 10-70 lots: 32% get a first permit within 6 months, 10% in months 6-12, 0 of 37 after month 18, so a plat's financing age-curve is a year, not two; plan stages keep 730 days (the construction loan is further out).

Recency window: 24 months on tiers [1, 3, 4]; older filings go to the bottom flagged "stale filing" (Ryan 2026-11-27: stays until outreach on 12-to-24-month rows says otherwise).

### Closed loop (standing section; locked by Ryan 2026-11-27)

The capture is Keenan's to build, in Avenue OS or HubSpot (`research/stage-timing/build-plan.md`): before the call the money picture, after the call one outcome tick (needed capital / had a lender / timing off / wrong person / dead) plus stage at first touch, filing date and a required lost reason. Agents build no interim columns.

| Measure | Value | Source |
|---|---|---|
| Rows called this week, per rep | not available | Keenan's after-call fields, not shipped |
| Rows with an outcome, per rep (closed-loop rate) | not available | same |
| Days from call to outcome, per rep | not available | same |
| Outcomes by stage (needed capital / had a lender / timing off / wrong person / dead) | not available | same |
| Rep feedback rows in evals/rep-feedback.csv (field shape only) | 0 | evals/rep-feedback.csv |
| Score proposals learned from calls | none yet: no outcome has been captured | this section, once fields ship |


