# Priorities, 2026-12-24 (Thursday; cloud run, hand re-run started 3:45 pm ET)

## Blocked / flagged
- **APPS NOT PUBLISHED: check_run publish gate blocks (pool_hubspot 3, lead_door 2).** Same two blocks as this morning's 10:34 run (whose files were never pushed). Today's built apps are in runs/2026-12-24/launch/; reps keep the last published refresh (GTM v225 / Reps v275, Dec 23 Data refresh).
  - pool_hubspot 3: e.g. Malibu Homes is on Allocation with no HubSpot company. Only a release run creates it (D-035); this run writes nothing to HubSpot.
  - lead_door 2: Bridgeport Homes (NL-9599FAA8) and AZ Homes (NL-14880E32) sit on the Call List / in a Rough without a load_approved record. Commit 799918c fixed Chapter Investments only. Main trunk to fix.
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only), Jev and both app databases answered.
- **Worker checks (check_run.py, runs/2026-12-24/checks.md):** Builder Prioritization pass; Scoreboard pass; The Rough pass; publish gate FAIL (above). Also FAIL (not in the publish-gate block list): Priority dates 1, One build 1, Ledger views 1 (Lead gates page not rebuilt). Flags: Coverage 2.
- **Coverage ALERT (told Ryan by push):** 1,040 in = 61 ready + 950 held + 27 waiting + **2 not run**: Keystone Custom Homes · Mayes Meadows Ph 2 and Plattner Custom Builders · Giordano, HubSpot read-back not run 24+ h. Owner: Builder Prioritization and Processing, at the release (the records only exist after Ryan's release). Down from 80 not run at the first count: 78 held Elementix searches ran today (4 workers), then 7 loan screens they surfaced.
- **Unlock ledger gap:** Elementix shows officer unlocks for Massengill and Cardel at 10:47 today (the unpushed morning run); data/elementix-unlocks.csv has no Dec 24 rows. Not hand-edited. Main trunk to reconcile.
- Paid contact lookups not bought in this re-run: Gammon (Old Sanders) and Fleming (Whisper Hill) became lookup-eligible late in the run; they show on unlock-queue.csv for the next run.
- First Texas Homes (3 Pool projects): no officer, HubSpot contact Disqualified, so no contact. Massengill and Designer Construction read "no contact" though HubSpot has contacts: a matching gap.
- Company pick open for the sales manager (D-108): JS Development / Envision Homes; Marquis Homes & Co.
- match_hubspot used the 2026-12-11 company export; land-builder HubSpot match not run.
- No new filings: Market Data wrote 0 change rows (owners Matt, Keenan, Trevor).
- Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts). Rep dashboards not pushed: no per-rep copy is live.
- `rough.py` still re-adds the 6 pending Bad leads on every rebuild; `bad_leads.py --remove` run after each.
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)").

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-24, loop.py; HubSpot rough-activity pull 2026-12-24 21:05 UTC: 144 activities on 47 Rough builders since 2026-12-01; calls out 51, in 2; emails out 71, in 20). A missing log counts as not done. 31 builders in the Rough (Ben 14, Mike 17 incl. Giddens Homes locked for Mike's engagement check since Dec 17).

**Overdue 2+ business days (on the Scoreboard's flags, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Michael Lipman | RiverWILD | loop | 18 | Day 5 follow-up call 13 bd; Day 8 follow-up call 10 bd; Day 10 Email 3 8 bd | 13 | 2/6 |
| Ben Conte | NEW HOME INC LLC | loop | 17 | Day 5 follow-up call 12 bd; Day 6 Email 2 11 bd; Day 8 follow-up call 9 bd; Day 10 Email 3 7 bd | 12 | 2/6 |
| Michael Lipman | Ascot Homes | loop | 18 | Day 8 follow-up call 10 bd; Day 10 Email 3 8 bd | 10 | 3/6 |
| Michael Lipman | Caruso Homes | loop | 18 | Day 8 follow-up call 10 bd; Day 10 Email 3 8 bd | 10 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 14 | Day 5 follow-up call 9 bd; Day 6 Email 2 8 bd; Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 9 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 14 | Day 5 follow-up call 9 bd; Day 6 Email 2 8 bd; Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 9 | 1/6 |
| Michael Lipman | South Creek Construction | loop | 13 | Day 5 follow-up call 8 bd; Day 8 follow-up call 5 bd; Day 10 Email 3 3 bd | 8 | 2/6 |
| Ben Conte | TruForge Homes | loop | 14 | Day 8 follow-up call 6 bd; Day 10 Email 3 4 bd | 6 | 4/6 |
| Michael Lipman | CMC Enterprises | loop | 9 | Day 5 follow-up call 4 bd; Day 6 Email 2 3 bd; Day 8 follow-up call 1 bd | 4 | 1/6 |
| Ben Conte | Hopper Communities | loop | 8 | Day 5 follow-up call 3 bd; Day 6 Email 2 2 bd | 3 | 2/6 |
| Ben Conte | Mangum Design-Build | loop | 7 | Day 5 follow-up call 2 bd; Day 6 Email 2 1 bd | 2 | 2/6 |

**Due today or 1 bd late:** Ben Conte: Gracepoint Homes (Day 5 call 1 bd late; Day 6 Email 2 due today); Hopper Communities (Day 8 call due today); Impression Homes, Cross Custom Homes, Veer Homes (Day 8 call, Control). Mike: DURHAM BUILDING CO LLC, Marquis Homes / Snyder Hankins (Day 5 call, Control).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 7. Ben: AZ Homes, Rockhaven Homes. Mike: Baker Residential, WEAVER HOMES, Bridgeport Homes, Four Corners of Charlotte, Scott Lee Homes.

**Pull-backs (Loop clock passed; Ron's list items 36–38, 42, 48–51, 53):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 18), BUILD RALEIGH, LLC and America Intownhomes (Day 14), South Creek Construction (Day 13); Ben: NEW HOME INC LLC (Day 17), TruForge Homes (Day 14). All still hold slots pending the Day 10 rule (D2). Partners in Building (Ben) left today: Control window closed.

## Strategist pass on today's Call List
- 95 ranked (66 in a call window), 50 next up; 0 new filings; master ranking 403 builders. Gate engine: 0 unexplained diffs.
- No allocation today: 0 slots filled (rough.py). Nothing loads without Ryan's Release (D-033).
- The Pool offers **17 projects from 14 builders**: BP Acquisition Co (2, Raleigh), First Texas Homes (3, Dallas; no contact), BROCK BUILT, KM Homes (Atlanta), GFO Home (Austin), JSII Builders, LKI Realty, Rea Farms (Charlotte), ASTORIA, BILTMORE (Dallas), Chapter Investments HTX V, MTY Builders, R & A Custom Builders, STONEMANOR (Houston). **49 of 80 slots are open** (Ben 26, Mike 23). Supply is not the constraint; the release is.
- Held research filled real gaps: lot-deed dates for McKee Holston, Gammon, Fleming Whisper Hill, KM Glory Meadows and three Carroll projects. Their loan screens: Fleming CLEAR; Carroll x3, Gammon, McKee LOAN INTEL; KM Glory Meadows UNCLEAR.

## Ryan's note
**JOB 1 2026-12-24:** checks not run 2 (target 0) · in the Pool 17 of 59 passed (29%; target 100%) · hand fixes 1 (target 0) · approved past 24 h 12. All `fixes` switches on (D-117).

**Decided:** Rough 40 per rep (D-102); auto-Pool on (D-117); you allocate from the Pool. **Open:** D1 release, D2 Day 10 rule, D3 owner rule.

- **Your report (Dec 23 ask): every lead has been run through every check except 2**, both HubSpot read-backs that only your release can unblock (Keystone · Mayes Meadows Ph 2; Plattner · Giordano). **17 projects / 14 builders sit in the Pool ready to allocate.** 42 more passed every gate but wait on HubSpot records (29 Needs HubSpot) or a contact (10).
- **Apps NOT refreshed:** publish gate blocks on 3 Pool leads with no HubSpot company and 2 call-list leads outside the Radar door. Reps see the Dec 23 refresh.
- **Open slots: 49 of 80** (Ben 26, Mike 23).
- **Late Loops (11 builders 2+ bd late):** Mike: RiverWILD 13 bd, Ascot 10, Caruso 10, BUILD RALEIGH 9, America Intownhomes 9, South Creek 8, CMC 4. Ben: NEW HOME INC LLC 12, TruForge 6, Hopper 3, Mangum 2.
- **6 Bad leads wait for your review** (GTM tab).
- **Scoreboard:** Capital Review this month **6** (last month 2); Deals 1. Engagement rate 21.0% (166 of 789; goal 33%).

Decisions, in order:
1. **D1 Release — pick A:** release the 13 contactable offered builders (First Texas waits). Evidence: pool.json Dec 24 (offer 17), rough-state.json (49 open). Changes my mind: a rep says the list is wrong.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 8 Loops past the clock hold slots (rough-loop-touches.csv Dec 24). Changes my mind: reps log the missing steps.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: board owners + My Projects pulls Dec 24.

Rep dashboards not updated: no per-rep copy is live. Usage: see usage.md.

- [ ] Ryan: release the Pool builders on the Allocation board (owner: Ryan, by Mon 2026-12-28)
- [ ] Main trunk: clear lead_door (Bridgeport, AZ Homes) and reconcile the Dec 24 unlock ledger (owner: trunk thread)

## What each specialist should do differently tomorrow
- Builder Prioritization: run the held research itself in the processing step (it has no subagent tool; today the Strategist spawned 4 workers); buy the queued Gammon and Fleming lookups.
- Scoreboard: nothing new; the overdue-Loop flags were added from rough-loop-touches.csv.
- Outreach Prep: call-sheet drafts only; nothing to rewrite until reference/rep-email-examples/ has the reps' emails.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-24T20:46:27; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 7 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-23.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Thursday 2026-12-24. Capital Review this month 6 (last month 2). Three biggest logging gaps: (1) Calls vs emails this month: Michael 12 outbound calls against 109 emails, Ben 43 against 83 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 16 of 19, Ben 22
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-23.
- Michael Lipman: touches 121 -> 121, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 126 -> 126, replies None -> None, new_builders 14 -> 14, engaged_entered 20 -> 20, submissions 5 -> 5, capital_review 4 -> 4
- Call List: 12 builders new to the ranked list (Brookson Builders, CARDEL FL HOMES LLC, Chapter Investments HTX V, DOMAIN HOMES INC, GFO Home, Grand Homes, Kerley Family Homes, MARONDA HOMES, Malibu Homes, Shaddock Homes, TGC Custom Homes, ZOOM HOMES LLC); 2 left it (AZ Homes, Bridgeport Homes).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-24; Michael Lipman: 72 builders touched, 0 meet 6 touches + 3 calls, 61 with no logged call; Ben Conte: 65 builders touched, 2 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 115 builders (Ben Conte: 54; Michael Lipman: 61). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 4 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 185 days ago; quiet > 14 days, re-queued |
| 7 | Kerley Family Homes | Ben Conte | 2026-07-20 | today (touch 1 of a new loop) | last touch 2026-07-20, 157 days ago; quiet > 14 days, re-queued |
| 12 | Grand Homes | Ben Conte | 2026-10-26 | today (touch 1 of a new loop) | last touch 2026-10-26, 59 days ago; quiet > 14 days, re-queued |
| 14 | GFO Home | Michael Lipman | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 30 days ago; quiet > 14 days, re-queued |
| 15 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 149 days ago; quiet > 14 days, re-queued |
| 20 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 21 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 230 days ago; quiet > 14 days, re-queued |
| 22 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 30 days ago; quiet > 14 days, re-queued |
| 25 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 485 days ago; quiet > 14 days, re-queued |
| 27 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 29 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 182 days ago; quiet > 14 days, re-queued |
| 30 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | ZOOM HOMES LLC | Ben Conte | 2026-03-31 | today (touch 1 of a new loop) | last touch 2026-03-31, 268 days ago; quiet > 14 days, re-queued |
| 33 | TGC Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | Shaddock Homes | unassigned | 2025-09-11 | today (touch 1 of a new loop) | last touch 2025-09-11, 469 days ago; quiet > 14 days, re-queued |
| 35 | Malibu Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | Brookson Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 38 days ago; quiet > 14 days, re-queued |
| 39 | MARONDA HOMES | Michael Lipman | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 226 days ago; quiet > 14 days, re-queued |
| 43 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 147 days ago; quiet > 14 days, re-queued |
| 49 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 163 days ago; quiet > 14 days, re-queued |
| 53 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 184 days ago; quiet > 14 days, re-queued |
| 56 | DOMAIN HOMES INC | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 59 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 707 days ago; quiet > 14 days, re-queued |
| 60 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 269 days ago; quiet > 14 days, re-queued |
| 61 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 226 days ago; quiet > 14 days, re-queued |
| 62 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | CARDEL FL HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 68 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 246 days ago; quiet > 14 days, re-queued |
| 70 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | DAVID LINDSEY HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | KM Homes | 488628763 | 2026-09-10 | today (touch 1 of a new loop) | last touch 2026-09-10, 105 days ago; quiet > 14 days, re-queued |
| 81 | Impression Homes LLC (NC; Stephen Terpak) | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 226 days ago; quiet > 14 days, re-queued |
| 82 | BILTMORE HOMES | Ben Conte | 2026-06-12 | today (touch 1 of a new loop) | last touch 2026-06-12, 195 days ago; quiet > 14 days, re-queued |
| 83 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 190 days ago; quiet > 14 days, re-queued |
| 84 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 184 days ago; quiet > 14 days, re-queued |
| 85 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 164 days ago; quiet > 14 days, re-queued |
| 86 | BROCK BUILT HOMES LLC | 488628763 | 2026-11-19 | today (touch 1 of a new loop) | last touch 2026-11-19, 35 days ago; quiet > 14 days, re-queued |
| 87 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 267 days ago; quiet > 14 days, re-queued |
| 88 | ASTORIA HOMES | Ben Conte | 2026-04-23 | today (touch 1 of a new loop) | last touch 2026-04-23, 245 days ago; quiet > 14 days, re-queued |
| 89 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 90 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 91 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 92 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 93 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 94 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 514 days ago; quiet > 14 days, re-queued |
| 95 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 164 days ago; quiet > 14 days, re-queued |
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 66 days ago; quiet > 14 days, re-queued |
| 2 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 160 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 192 days ago; quiet > 14 days, re-queued |
| 5 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 463 days ago; quiet > 14 days, re-queued |
| 6 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 197 days ago; quiet > 14 days, re-queued |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | Ben Conte | none | today (touch 1 of 6) | no touch logged |
| 10 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 178 days ago; quiet > 14 days, re-queued |
| 11 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 30 days ago; quiet > 14 days, re-queued |
| 13 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 267 days ago; quiet > 14 days, re-queued |
| 19 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 31 days ago; quiet > 14 days, re-queued |
| 23 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 24 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | MTY Builders | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 30 days ago; quiet > 14 days, re-queued |
| 28 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | Chapter Investments HTX V | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | Rea Farms Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 791 days ago; quiet > 14 days, re-queued |
| 42 | JSII Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 64 days ago; quiet > 14 days, re-queued |
| 45 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 192 days ago; quiet > 14 days, re-queued |
| 46 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 50 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 513 days ago; quiet > 14 days, re-queued |
| 51 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | R & A Custom Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 184 days ago; quiet > 14 days, re-queued |
| 58 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 68 days ago; quiet > 14 days, re-queued |
| 67 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 71 | BP Acquisition Co | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 456 days ago; quiet > 14 days, re-queued |
| 75 | NEW HOME INC | Ben Conte | 2026-12-02 | today (touch 1 of a new loop) | last touch 2026-12-02, 22 days ago; quiet > 14 days, re-queued |
| 76 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-24, no earlier run to compare; rep feedback rows: 0 |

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

