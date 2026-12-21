# Priorities, 2026-12-20 (Sunday; manual fire of the daily routine, unattended cloud run)

## Second run, 2026-12-21 ~05:15 UTC (after main fixes c677960, 5528dae)
- **APPS NOT PUBLISHED again.** standards: the 94 name-key events are already in the append-only ledger (written 03:20 UTC, before 5528dae); tonight's 20 new events carry real ids. lead_door: 59 NL- leads failed because this run skipped the Radar loader step (`load_approved.py`; radar-loaded.json missing), not because of b91fc73 (Friday passed the same check with the same leads; the Blocked line below says otherwise and is wrong). The main trunk handles both on Monday. Full audit: run-status.md.
- Fresh HubSpot pulls 7 of 8 (board missing 2 queries). Scoreboard unchanged: Capital Review 6, submissions 7, Deals 1. Overdue touches unchanged (no weekend activity).

## Blocked / flagged
- **APPS NOT PUBLISHED.** check_run publish gate BLOCKS on "standards": 94 new funnel events (from tonight's b91fc73 patch: Keenan's new-tab projects joining the ranking and gate engine) carry fallback builder ids such as `n:hat group`, `n:shaddock homes`, `n:william ryan homes texas`, `n:grand homes` that are not in `rules/lifecycle.json`. Fix is the main trunk's (registry ids or the writer); this run may not edit rules/. "One build" also flags gtm-app.html. Reps and GTM apps, rep pages, Lead gates page and the rep dashboard push are not updated today.
- **Worker checks (check_run.py, runs/2026-12-20/checks.md):** Builder Prioritization pass; Scoreboard pass; The Rough pass; Strategist outputs (Ron's list, note) written after the first check. FAIL, not to be relied on today: Standards (94), One door / lead door (59 NL- leads on the list without the Signal Radar: tonight's b91fc73 lets them reach the ranking; check logic and Ryan's 12-20 "yes" disagree, main trunk), Priority dates (2: Giddens Homes · Scofield Farms Ph 2, Evans Coghill · Childers Subdivision), Ledger views (Lead gates page not rebuilt), One build (1).
- 12 Priority loan re-checks due (none blocking), not run: `loan-refresh-queue.csv` (e.g. Four Corners of Charlotte, Scott Lee Homes, Arthur Rutenberg, Marbella Homes). Run with the next publishing run.
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)" in the gate engine).
- HubSpot match used `data/hubspot/companies-2026-12-11.csv`; 8 matches below the floor (Impression Homes, Cardel FL, Dunhill, William Ryan, Rockwell, Brandywine, CW Audubon, Victory Builders).
- Held research: 36 projects read in Elementix (10 found), merged; 2 Grand Homes / Shaddock rows not reached. Verify facts for 2 leads not gathered.
- No contact unlocks (unattended run; none were queued). Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts).
- HubSpot: callback_date, call_outcome, cadence arm not on COMPANY (Ron item 3). Jev doctor ok.
- Calendar and engagement-rate: no weekend activity; goal-comparable engagement rate 21.0% (166 of 789; engagement-rate pull tonight).

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-20 from loop.py; HubSpot rough-activity pull 2026-12-21 03:20 UTC: 131 activities on 45 Rough builders since 2026-12-01, calls out 45, emails out 67). Saturday and Sunday are not business days: next due day is Monday 2026-12-21. A missing log counts as not done. 38 builders in the Rough (Ben 20, Mike 19 incl. Giddens Homes locked for Mike's engagement check).

**Overdue (2+ business days = Scoreboard flag, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | 13 | Day 5 follow-up call 8 bd; Day 6 Email 2 7 bd; Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 8 | 2/6 |
| Ben Conte | TruForge Homes | loop | 10 | Day 8 follow-up call 2 bd; Day 10 Email 3 0 bd | 2 | 4/6 |
| Michael Lipman | Ascot Homes | loop | 14 | Day 5 follow-up call 9 bd; Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 9 | 2/6 |
| Michael Lipman | RiverWILD | loop | 14 | Day 5 follow-up call 9 bd; Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 9 | 2/6 |
| Michael Lipman | Caruso Homes | loop | 14 | Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 6 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 10 | Day 5 follow-up call 5 bd; Day 6 Email 2 4 bd; Day 8 follow-up call 2 bd; Day 10 Email 3 0 bd | 5 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 10 | Day 5 follow-up call 5 bd; Day 6 Email 2 4 bd; Day 8 follow-up call 2 bd; Day 10 Email 3 0 bd | 5 | 1/6 |

**Due Monday 2026-12-21 or due now (0–1 bd):** Ben Conte: Hopper Communities (Day 5 follow-up call); Michael Lipman: CMC Enterprises (Day 5 follow-up call); Day 10 Email 3 also due for TruForge Homes (Ben), BUILD RALEIGH, LLC and America Intownhomes (Mike).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 13 — Ben: Arthur Rutenberg Homes franchise, Evans Coghill Homes, PINNACLE HOMES USA, Niblock Homes, Adeo Homes, Marbella Homes, Risewell Homes, Rockhaven Homes. Mike: Baker Residential, WEAVER HOMES, SSC, Four Corners of Charlotte, Scott Lee Homes.

**Pull-backs (Loop clock passed, for Ron's list items 36–38, 42):** Mike: Ascot Homes (Day 14), RiverWILD (Day 14), Caruso Homes (Day 14); Ben: NEW HOME INC LLC (Day 13). All still hold their slots pending Ryan's Day 10 rule (D2). BUILD RALEIGH, LLC and America Intownhomes (Mike, Day 10, 1 of 6 steps) join Monday if nothing is logged.

## Strategist pass on today's Call List
- 79 ranked, 60 next up; no market list any more (fdd9cac): Houston, Charlotte, Raleigh, Austin, Atlanta, Dallas, Tampa all in scope. 59 Market Data leads (NL-) reached the list tonight; they have not passed the Signal Radar, so none is dealt.
- No allocation today: 0 slots filled, 0 left (rough.py). Pool offers 1 project; 2 wait at "your approval" on the Radar. Nothing loads without Ryan's Release (D-033).
- 0 Needs-a-person rows; loan decisions cached from 2026-12-18; 2 dropped by a recorded loan.

## Ryan's note
**Decided:** Rough 25 per rep; allocation only through your Radar approval + Release; no market list (Dec 20). **Open:** D1 supply, D2 Day 10 rule, D3 owner rule.

- **Apps not refreshed tonight.** The new-tab leads from tonight's patch write funnel events with no registry id; check_run blocks the publish. Main trunk fix, then a Data refresh can publish.
- **Supply:** 11 of 50 slots open (Mike 6, Ben 5); Pool offers 1; 2 projects wait for your approval.
- **Late Loops (7 builders, 19 steps 2+ bd late):** Mike: Ascot Homes 9 bd, RiverWILD 9, Caruso 6, BUILD RALEIGH 5, America Intownhomes 5. Ben: NEW HOME INC LLC 8, TruForge 2.
- **13 Rough builders have no first attempt yet** (Ben 8, Mike 5), several since Dec 11–17.
- **Scoreboard:** Capital Review this month **6** (last month 2); submissions 7; Deals 1.

Decisions, in order:
1. **D1 Supply — pick A:** approve the 2 waiting projects. Evidence: pool.json Dec 20 (offer 1), rough-state Dec 20. Changes my mind: Pool offers 5+.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 4 Loops past the clock still hold slots (rough-loop-touches.csv). Changes my mind: reps log the missing steps Monday.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: HubSpot deals + board pulls Dec 20.

Rep dashboards not updated: apps not published today. 0 bad leads waiting for review. Usage: see usage.md.

- [ ] Main trunk: give the new-tab builders registry ids (or fix the writer) so check_run "standards" passes; then run a Data refresh (owner: main trunk, Mon 2026-12-21)

## What each specialist should do differently tomorrow
- Builder Prioritization: run every pull group it owns or say plainly it left them; drop "(Houston,Charlotte)" and "Keenan's sheet snapshot" from the call-list header.
- Scoreboard: read the same day's rough-state (wait for the Strategist's rough.py) before writing overdue flags; stay within 40 turns.
- Outreach Prep: call-sheet drafts only; nothing to rewrite until reference/rep-email-examples/ has the reps' emails.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-21T03:18:25; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 11 line(s)
  - Pulls NOT run this session (left to the Strategist): rough-activity, board, my-projects, engagement-rate, scoreboard-deals, history. check_run lists them as BLOCKS.
  - check_run lead_door: 59 NL- lead rows in projects.csv (from the Market Data emit) are on the list without passing the Signal Radar; needs a Strategist decision (commit b91fc73 vs D-082 emit).
  - HubSpot match used data/hubspot/companies-2026-12-11.csv (no newer export); 8 below-floor matches left unsure (Impression Homes adjudication failed: merged id 62362748263 not in that export).
  - Verify facts for 2 leads on verify/todo.csv and held research (2 projects for Elementix) not gathered; contact unlocks not run (no submit_contact_enrichment).
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
- Scoreboard (scoreboard.md): 4 line(s)
  - Sunday 2026-12-20 manual run; no run on 12-19. Nothing changed in the Loop since Friday 12-18: Saturday and Sunday are not business days, so the Loop clocks did not advance, and HubSpot shows no touch since Friday evening on any of the 8 builders with a late step (K1/K2 tails re-pulled live from 12-
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-18.
- Michael Lipman: touches 108 -> 108, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 109 -> 110, replies None -> None, new_builders 12 -> 12, engaged_entered 18 -> 18, submissions 4 -> 4, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-20; Michael Lipman: 69 builders touched, 0 meet 6 touches + 3 calls, 59 with no logged call; Ben Conte: 63 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 112 builders (Michael Lipman: 59; Ben Conte: 53). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 62 days ago; quiet > 14 days, re-queued |
| 2 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 226 days ago; quiet > 14 days, re-queued |
| 3 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 156 days ago; quiet > 14 days, re-queued |
| 4 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 188 days ago; quiet > 14 days, re-queued |
| 5 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 181 days ago; quiet > 14 days, re-queued |
| 6 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 459 days ago; quiet > 14 days, re-queued |
| 7 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 193 days ago; quiet > 14 days, re-queued |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 26 days ago; quiet > 14 days, re-queued |
| 11 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 174 days ago; quiet > 14 days, re-queued |
| 12 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 145 days ago; quiet > 14 days, re-queued |
| 16 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 263 days ago; quiet > 14 days, re-queued |
| 17 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 27 days ago; quiet > 14 days, re-queued |
| 18 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 26 days ago; quiet > 14 days, re-queued |
| 19 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 20 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 481 days ago; quiet > 14 days, re-queued |
| 21 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 178 days ago; quiet > 14 days, re-queued |
| 23 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 26 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 34 days ago; quiet > 14 days, re-queued |
| 27 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 787 days ago; quiet > 14 days, re-queued |
| 29 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 60 days ago; quiet > 14 days, re-queued |
| 31 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 188 days ago; quiet > 14 days, re-queued |
| 32 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 33 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 143 days ago; quiet > 14 days, re-queued |
| 35 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 509 days ago; quiet > 14 days, re-queued |
| 36 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 159 days ago; quiet > 14 days, re-queued |
| 39 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 41 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 42 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 64 days ago; quiet > 14 days, re-queued |
| 43 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 703 days ago; quiet > 14 days, re-queued |
| 44 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 265 days ago; quiet > 14 days, re-queued |
| 45 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 222 days ago; quiet > 14 days, re-queued |
| 46 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 242 days ago; quiet > 14 days, re-queued |
| 50 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 51 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 186 days ago; quiet > 14 days, re-queued |
| 52 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 452 days ago; quiet > 14 days, re-queued |
| 56 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 59 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 61 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 160 days ago; quiet > 14 days, re-queued |
| 62 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 263 days ago; quiet > 14 days, re-queued |
| 63 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 64 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 248 days ago; quiet > 14 days, re-queued |
| 67 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 418 days ago; quiet > 14 days, re-queued |
| 68 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 70 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 787 days ago; quiet > 14 days, re-queued |
| 71 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 510 days ago; quiet > 14 days, re-queued |
| 79 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 160 days ago; quiet > 14 days, re-queued |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |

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

