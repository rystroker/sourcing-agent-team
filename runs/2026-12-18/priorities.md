# Priorities, 2026-12-18 (Friday; unattended cloud run)

## Blocked / flagged
- **Worker checks (check_run.py, runs/2026-12-18/checks.md):** Builder Prioritization pass; Scoreboard pass; Strategist outputs pass after writing. FAIL, not to be relied on today: One door (6), Ledger table (1), Ledger views (1: Lead gates page not rebuilt, apps not published), One build (1: apps not rebuilt for publish), Priority dates (2). No retry fixed them: they are check/ledger logic for the main trunk thread, not a Worker's output.
- **Apps not published today.** check_run's publish gate blocks on "One door": it looks up each Rough slot in the pool.json of its entry day, and Dec 17's pool.json was rewritten by later same-day refreshes after Adeo, Gracepoint, Marbella, Risewell, Rockhaven (Ben) and Marquis (Mike) were allocated, so their entry-day offer is gone. Check-logic issue for the main trunk thread; check_run.py not edited. Rep pages and call sheets stay at last night's versions (GTM v180 / Reps v231, published Dec 17 ~7:24 pm ET).
- Ledger check: 1 gate result not newest on the Project Ledger (DESIGNER CONSTRUCTION, held: allocated) after funnel.py --sync; main trunk thread.
- Priority loan re-checks due, not run (no publish today): 12 projects in `loan-refresh-queue.csv` (e.g. Four Corners of Charlotte, Scott Lee Homes, Arthur Rutenberg, Hopper Communities). Giddens Homes · Scofield Farms Ph 2 and Evans Coghill · Childers Subdivision have no Priority date.
- Parcel-owner reads (gate 3): 8 of 62 read today; 54 wait. Area reads (gates 4–5) not run.
- Massengill Design-Build: released to Mike on Dec 17, not loaded ("allocated: past (mike)" in the gate engine). Needs Ryan's call or a fix.
- Keenan's sheet last edited 2026-12-14 (snapshot carried forward). 18 Projects-tab builders missing from the Builders tab (Keenan).
- HubSpot: callback_date, call_outcome, cadence_arm not on COMPANY (Ron item 3). companies export last 12-11 (match used cache + today's company-match pull). 4 matches still below 0.8 (Impression, Brandywine, CW Audubon Two, Victory Builders).
- Skip Tracing: on hold (CLAUDE.md). Outreach Prep: paused (rules/workers.json, since 2026-12-10); no briefs, no Gmail drafts.
- Jev doctor: ok. Engagement-rate pulls for today returned 0 rows (no Dec 18 activity yet); goal-comparable rate 20.9% (165 of 788).

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-18; HubSpot rough-activity pull 2026-12-18 ~10:44 UTC, activity through 2026-12-17). A missing log counts as not done. Day 0 = no first attempt logged (not late). 38 builders in the Rough (Ben 20, Mike 19 incl. 1 locked).

| Rep | Builder | Arm | Loop day | Due today | Logged | Overdue (late bd) | Max late |
|---|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | 13 | - | - | Day 5 follow-up call 8 bd; Day 6 Email 2 7 bd; Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 8 |
| Ben Conte | TruForge Homes | loop | 10 | Day 10 Email 3 | no | Day 8 follow-up call 2 bd | 2 |
| Ben Conte | Adeo Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Arthur Rutenberg Homes franchise | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Evans Coghill Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Marbella Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Niblock Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | PINNACLE HOMES USA | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Risewell Homes | control | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Ben Conte | Rockhaven Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | RiverWILD | loop | 14 | - | - | Day 5 follow-up call 9 bd; Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 9 |
| Michael Lipman | Ascot Homes | loop | 14 | - | - | Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 6 |
| Michael Lipman | Caruso Homes | loop | 14 | - | - | Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 6 |
| Michael Lipman | America Intownhomes | loop | 10 | Day 10 Email 3 | no | Day 5 follow-up call 5 bd; Day 6 Email 2 4 bd; Day 8 follow-up call 2 bd | 5 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 10 | Day 10 Email 3 | no | Day 5 follow-up call 5 bd; Day 6 Email 2 4 bd; Day 8 follow-up call 2 bd | 5 |
| Michael Lipman | South Creek Construction | loop | 9 | - | - | Day 5 follow-up call 4 bd; Day 8 follow-up call 1 bd | 4 |
| Michael Lipman | Baker Residential | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | CMC Enterprises | loop | 5 | Day 5 follow-up call | no | - | 0 |
| Michael Lipman | DURHAM BUILDING CO LLC | control | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Four Corners of Charlotte | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Marquis Homes / Snyder Hankins Custom Homes | control | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | SHAIL CONSTRUCTION | control | 5 | Day 5 follow-up call | no | - | 0 |
| Michael Lipman | SSC | control | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Scott Lee Homes | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |
| Michael Lipman | Speight Built | control | 5 | Day 5 follow-up call | no | - | 0 |
| Michael Lipman | WEAVER HOMES | loop | 0 | Day 1 call; Day 1 Email 1 | no | - | 0 |

**Overdue 2+ business days (on the Scoreboard flags):** Ben: NEW HOME INC LLC (8 bd), TruForge Homes (2). Mike: RiverWILD (9), Ascot Homes (6), Caruso Homes (6), BUILD RALEIGH (5), America Intownhomes (5), South Creek Construction (4).

**Pull-backs for Ron (Loop clock passed):** Ascot Homes, Caruso Homes, RiverWILD (Mike, Day 14) and NEW HOME INC LLC (Ben, Day 13): Ron items 36, 37, 38, 42. No Control windows closed today.

## Strategist pass on today's Call List

- 79 ranked, 42 next up, 0 need a person; 1 builder new since Dec 17. No new filings: Keenan's sheet unchanged since Dec 14, so the list mostly re-orders.
- The top 12 ranked builders are all allocated now or before (pool.json: Hopper Communities #1 is Ben's, allocated current; Kinger and Robuck allocated past). The Call List is not the bottleneck.
- The Pool offers 0 projects (894 on the ledger: 401 held not timely, 127 homebuilder, 58 entity named, 31 address). Supply, not ranking, is the limit: 11 slots open.
- No allocation made by the Strategist: allocation goes only through Ryan's Radar approval and Release (rough-approved.json standing; refill had nothing to fill).

## Ryan's note

**Decided / Open:** Rough stays 25 per rep; apps not republished today (check-logic block, see Blocked).

1. **Supply (D1).** 11 open slots (Mike 6, Ben 5); Pool offers 0. 2 projects wait at your approval (GFO Home · Lariat Secs; Garman Homes · Tupelo Junction South Ph3). **Pick A:** approve both and ask Keenan for a fresh sheet (last edit Dec 14).
2. **Day 10 rule (D2).** 4 Loops past the clock still hold slots: Mike's Ascot, Caruso, RiverWILD (Day 14); Ben's NEW HOME INC (Day 13). **Pick A:** slot opens by itself after Day 10 with steps unlogged.
3. **Owner rule (D3, D-028).** Kinger (company Ben, deal Mike) and Robuck (owner blank, engaged with Ben). **Pick A:** owner = the rep the builder answered (Robuck → Ben; Kinger company → Mike).

- Late touches: Mike has 6 Loops 4–9 business days late; Ben 2. Chasing the reps is yours.
- Massengill (released to Mike Dec 17) did not load; tell the main trunk thread whether it should.
- Scoreboard: Capital Review this month **6** (last month 2); Project submissions 7 (Mike 3, Ben 4); 1 Deal (NovaCasa, now HOLD).

- [ ] Ryan: decisions 1–3 (today)
- [ ] Main trunk thread: one-door check reads an overwritten entry-day pool.json; fix, then a Data refresh publishes
- [ ] Ron: Friday list, `ron-hubspot.md` (47 items; 4 pull-backs)

## What each specialist should do differently tomorrow

- Builder Prioritization: seed decisions-loan.csv from the previous run before load_approved writes it (today 140 keys had to be merged by hand); read more parcel owners (54 waiting).
- Scoreboard: compute Loop lateness after rough.py, not from yesterday's file.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-18T10:34:15; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 7 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-17.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Loop follow-up calls and status fields remain the gaps (HubSpot pulls 2026-12-18 morning; Loop lateness recomputed from rough-state 2026-12-18). Three biggest logging gaps: (1) Calls vs emails this month: Michael 11 
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-17.
- Michael Lipman: touches 106 -> 106, replies None -> None, new_builders 15 -> 15, engaged_entered 7 -> 7, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 108 -> 108, replies None -> None, new_builders 12 -> 12, engaged_entered 18 -> 18, submissions 4 -> 4, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 3 left it (Giddens Homes, Mangum Design-Build, Veer Homes).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-18; Michael Lipman: 68 builders touched, 0 meet 6 touches + 3 calls, 58 with no logged call; Ben Conte: 63 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 112 builders (Michael Lipman: 58; Ben Conte: 54). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 224 days ago; quiet > 14 days, re-queued |
| 2 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 60 days ago; quiet > 14 days, re-queued |
| 3 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 154 days ago; quiet > 14 days, re-queued |
| 4 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 186 days ago; quiet > 14 days, re-queued |
| 5 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 457 days ago; quiet > 14 days, re-queued |
| 6 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 191 days ago; quiet > 14 days, re-queued |
| 7 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 24 days ago; quiet > 14 days, re-queued |
| 11 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 172 days ago; quiet > 14 days, re-queued |
| 12 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 179 days ago; quiet > 14 days, re-queued |
| 13 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 143 days ago; quiet > 14 days, re-queued |
| 17 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 25 days ago; quiet > 14 days, re-queued |
| 18 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 261 days ago; quiet > 14 days, re-queued |
| 19 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 24 days ago; quiet > 14 days, re-queued |
| 20 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 21 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 479 days ago; quiet > 14 days, re-queued |
| 22 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 176 days ago; quiet > 14 days, re-queued |
| 23 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 27 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 32 days ago; quiet > 14 days, re-queued |
| 28 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 785 days ago; quiet > 14 days, re-queued |
| 29 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 58 days ago; quiet > 14 days, re-queued |
| 31 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 186 days ago; quiet > 14 days, re-queued |
| 32 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 33 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 141 days ago; quiet > 14 days, re-queued |
| 34 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 507 days ago; quiet > 14 days, re-queued |
| 38 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 157 days ago; quiet > 14 days, re-queued |
| 39 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 178 days ago; quiet > 14 days, re-queued |
| 41 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 178 days ago; quiet > 14 days, re-queued |
| 42 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 701 days ago; quiet > 14 days, re-queued |
| 43 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 62 days ago; quiet > 14 days, re-queued |
| 44 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 263 days ago; quiet > 14 days, re-queued |
| 45 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 220 days ago; quiet > 14 days, re-queued |
| 46 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 240 days ago; quiet > 14 days, re-queued |
| 50 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 51 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 184 days ago; quiet > 14 days, re-queued |
| 52 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 450 days ago; quiet > 14 days, re-queued |
| 57 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 59 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 178 days ago; quiet > 14 days, re-queued |
| 62 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 158 days ago; quiet > 14 days, re-queued |
| 63 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 261 days ago; quiet > 14 days, re-queued |
| 64 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 65 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 246 days ago; quiet > 14 days, re-queued |
| 67 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 416 days ago; quiet > 14 days, re-queued |
| 68 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 70 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 785 days ago; quiet > 14 days, re-queued |
| 71 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 508 days ago; quiet > 14 days, re-queued |
| 78 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 158 days ago; quiet > 14 days, re-queued |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-18, no earlier run to compare; rep feedback rows: 0 |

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


