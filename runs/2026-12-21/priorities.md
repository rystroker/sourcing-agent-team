# Priorities, 2026-12-21 (Monday; unattended cloud run)

## Blocked / flagged
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only) and Jev all answered.
- **APPS PUBLISHED: Reps v248 / GTM v198; Lead gates v49.** check_run publish gate: no new BLOCKS (yesterday's "standards" block cleared by main 5528dae).
- **Worker checks (check_run.py, runs/2026-12-21/checks.md):** Builder Prioritization pass; Scoreboard pass; The Rough pass. Still FAIL, flags only (not blocking, carried from the baseline): Priority dates (2: Giddens Homes · Scofield Farms Ph 2, Evans Coghill Homes · Childers Subdivision), Lead door (59 NL- Market Data leads on the Call List without the Signal Radar; same 59 as Dec 20, main trunk to settle the check vs D-087).
- 19 Elementix re-checks due (held, not blocking), not run this morning.
- `make_launch_sheets.py` needed `dryruns/window-ranking/` first: ran `scripts/window_rank.py --date 2026-12-21 --out 2026-12-21 --today 2026-12-21`; the runbook does not list this step (main trunk: add it or make the build call it).
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)" in the gate engine).
- HubSpot match used `data/hubspot/companies-2026-12-11.csv` (10 days old); 8 matches below the floor left unsure (Impression Homes, Cardel FL, Dunhill, William Ryan Homes Texas, Rockwell TX, Brandywine, CW Audubon Two, Victory Builders).
- Verify facts for 2 leads (CLEAR CONSTRUCTION GROUP, LAMCO CUSTOM BUILDERS) and 65 parcel-owner rows not gathered. Held research: 4 projects read in Elementix (2 found: Triangle Wholesale Buyer = investor, Santa Rita KC = developer), merged; gates re-run.
- No new filings: Market Data wrote 0 change rows (no scraper feed yet; owners Matt, Keenan, Trevor).
- No contact unlocks (none queued). Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts).
- HubSpot: callback_date, call_outcome, cadence arm not on COMPANY (Ron item 3). Jev doctor ok.
- Rep dashboards not pushed: no per-rep dashboard copy is live (surfaces.md).

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-21 from loop.py; HubSpot rough-activity pull 2026-12-21 10:40 UTC: 131 activities on 45 Rough builders since 2026-12-01, calls out 45, emails out 67, no new activity since Friday 2026-12-18). Today, Monday 2026-12-21, counts as a business day, so every clock moved one day. A missing log counts as not done. 39 builders in the Rough (Ben 20, Mike 19 incl. Giddens Homes locked for Mike's engagement check).

**Overdue (2+ business days = Scoreboard flag, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Michael Lipman | RiverWILD | loop | 15 | Day 5 call 10 bd; Day 8 call 7 bd; Day 10 Email 3 5 bd | 10 | 2/6 |
| Ben Conte | NEW HOME INC LLC | loop | 14 | Day 5 call 9 bd; Day 6 Email 2 8 bd; Day 8 call 6 bd; Day 10 Email 3 4 bd | 9 | 2/6 |
| Michael Lipman | Ascot Homes | loop | 15 | Day 8 call 7 bd; Day 10 Email 3 5 bd | 7 | 3/6 |
| Michael Lipman | Caruso Homes | loop | 15 | Day 8 call 7 bd; Day 10 Email 3 5 bd | 7 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 11 | Day 5 call 6 bd; Day 6 Email 2 5 bd; Day 8 call 3 bd; Day 10 Email 3 1 bd | 6 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 11 | Day 5 call 6 bd; Day 6 Email 2 5 bd; Day 8 call 3 bd; Day 10 Email 3 1 bd | 6 | 1/6 |
| Michael Lipman | South Creek Construction | loop | 10 | Day 5 call 5 bd; Day 8 call 2 bd | 5 | 2/6 |
| Ben Conte | TruForge Homes | loop | 11 | Day 8 call 3 bd; Day 10 Email 3 1 bd | 3 | 4/6 |

**Due today or 1 bd late:** Ben Conte: Hopper Communities (Day 5 follow-up call, due today). Michael Lipman: CMC Enterprises (Day 5 follow-up call, 1 bd late).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 13 — Ben: Arthur Rutenberg Homes franchise, Evans Coghill Homes, PINNACLE HOMES USA, Niblock Homes, Adeo Homes, Marbella Homes, Rockhaven Homes, Risewell Homes (control). Mike: Baker Residential, WEAVER HOMES, Four Corners of Charlotte, Scott Lee Homes, SSC (control).

**Pull-backs (Loop clock passed, Ron's list items 36–38, 42, 48–50):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 15), BUILD RALEIGH, LLC and America Intownhomes (Day 11); Ben: NEW HOME INC LLC (Day 14), TruForge Homes (Day 11). All still hold their slots pending Ryan's Day 10 rule (D2).

## Strategist pass on today's Call List
- 79 ranked, 60 next up, 0 needs a person, 2 dropped by a recorded loan; nothing moved since Dec 20 (0 builders new to the ranked list, 0 left). All metros in scope (D-086).
- No allocation today: 0 slots filled, 0 left (rough.py). Pool offers 1 project; 3 wait at "your approval" on the Radar. Nothing loads without Ryan's Release (D-033). 0 bad leads waiting.
- Supply is the constraint: 11 of 50 slots open since last week and no new filings reach the gates until the Market Data feed writes them.

## Ryan's note
**Decided:** Rough 25 per rep; allocation only through your Radar approval + Release; no market list (Dec 20). **Open:** D1 supply, D2 Day 10 rule, D3 owner rule.

- **Apps refreshed this morning:** Reps v248, GTM v198, Lead gates v49.
- **Supply:** 11 of 50 slots open (Mike 6, Ben 5); Pool offers 1; 3 projects wait for your approval; 0 new filings since Dec 20.
- **Late Loops (8 builders 2+ bd late):** Mike: RiverWILD 10 bd, Ascot 7, Caruso 7, BUILD RALEIGH 6, America Intownhomes 6, South Creek 5. Ben: NEW HOME INC LLC 9, TruForge 3.
- **13 Rough builders have no first attempt yet** (Ben 8, Mike 5).
- **Scoreboard:** Capital Review this month **6** (last month 2); submissions 7; Deals 1.

Decisions, in order:
1. **D1 Supply — pick A:** approve the 3 waiting projects; ask Matt, Keenan and Trevor for the feed date. Evidence: pool.json Dec 21 (offer 1, your approval 3). Changes my mind: Pool offers 5+.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 7 Loops past the clock hold slots (rough-loop-touches.csv Dec 21). Changes my mind: reps log the missing steps today.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: board owners + My Projects pulls Dec 21.

Rep dashboards not updated: no per-rep copy is live. 0 bad leads waiting for review. Usage: see usage.md.

- [ ] Ryan: approve the 3 projects waiting on the Signal Radar (owner: Ryan, Mon 2026-12-21)

## What each specialist should do differently tomorrow
- Builder Prioritization: gather the 2 Verify leads' facts instead of leaving them; compare new filings against the last run.
- Scoreboard: write scoreboard-engagement.json itself (the Strategist ran scoreboard_engagement.py today).
- Outreach Prep: call-sheet drafts only; nothing to rewrite until reference/rep-email-examples/ has the reps' emails.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-21T10:34:27; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 7 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-20.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Monday 2026-12-21 unattended run. Headline unchanged from the last run: Capital Review this month 6 (last month 2), Project submissions 7 (Michael 3, Ben 4), Deals 1 (NovaCasa_BellaBrooke_RDU, now HOLD). No new logged activity since Friday 12-18 except Ben's email to Bridgetower on 12-19. Overdue Lo
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-20.
- Michael Lipman: touches 108 -> 108, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 110 -> 110, replies None -> None, new_builders 12 -> 12, engaged_entered 18 -> 18, submissions 4 -> 4, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-21; Michael Lipman: 69 builders touched, 0 meet 6 touches + 3 calls, 59 with no logged call; Ben Conte: 63 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 112 builders (Ben Conte: 53; Michael Lipman: 59). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 63 days ago; quiet > 14 days, re-queued |
| 2 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 227 days ago; quiet > 14 days, re-queued |
| 3 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 157 days ago; quiet > 14 days, re-queued |
| 4 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 189 days ago; quiet > 14 days, re-queued |
| 5 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 182 days ago; quiet > 14 days, re-queued |
| 6 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 460 days ago; quiet > 14 days, re-queued |
| 7 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 194 days ago; quiet > 14 days, re-queued |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 27 days ago; quiet > 14 days, re-queued |
| 11 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 175 days ago; quiet > 14 days, re-queued |
| 12 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 146 days ago; quiet > 14 days, re-queued |
| 16 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 264 days ago; quiet > 14 days, re-queued |
| 17 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 28 days ago; quiet > 14 days, re-queued |
| 18 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 27 days ago; quiet > 14 days, re-queued |
| 19 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 20 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 482 days ago; quiet > 14 days, re-queued |
| 21 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 179 days ago; quiet > 14 days, re-queued |
| 23 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 26 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 35 days ago; quiet > 14 days, re-queued |
| 27 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 788 days ago; quiet > 14 days, re-queued |
| 29 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 61 days ago; quiet > 14 days, re-queued |
| 31 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 189 days ago; quiet > 14 days, re-queued |
| 32 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 144 days ago; quiet > 14 days, re-queued |
| 34 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 35 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 510 days ago; quiet > 14 days, re-queued |
| 36 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 160 days ago; quiet > 14 days, re-queued |
| 39 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 181 days ago; quiet > 14 days, re-queued |
| 41 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 181 days ago; quiet > 14 days, re-queued |
| 42 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 65 days ago; quiet > 14 days, re-queued |
| 43 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 704 days ago; quiet > 14 days, re-queued |
| 44 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 266 days ago; quiet > 14 days, re-queued |
| 45 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 223 days ago; quiet > 14 days, re-queued |
| 46 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 243 days ago; quiet > 14 days, re-queued |
| 50 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 51 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 187 days ago; quiet > 14 days, re-queued |
| 52 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 453 days ago; quiet > 14 days, re-queued |
| 56 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 58 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 181 days ago; quiet > 14 days, re-queued |
| 61 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 161 days ago; quiet > 14 days, re-queued |
| 62 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 264 days ago; quiet > 14 days, re-queued |
| 63 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 64 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 249 days ago; quiet > 14 days, re-queued |
| 67 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 419 days ago; quiet > 14 days, re-queued |
| 68 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 70 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 788 days ago; quiet > 14 days, re-queued |
| 71 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 511 days ago; quiet > 14 days, re-queued |
| 79 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 161 days ago; quiet > 14 days, re-queued |

