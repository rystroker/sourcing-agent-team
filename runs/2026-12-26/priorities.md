# Priorities, 2026-12-26 (Saturday; cloud run, unattended, fired 5:33 am ET)

## Blocked / flagged
- **Worker checks:** see runs/2026-12-26/checks.md (final check_run after this file is written; the publish line is the first line of run-status.md).
- **Base chain:** build_call_list.py stopped on runs/2026-12-25/decisions-loan.csv, which held its header and 199 rows twice (carried into today's copy). Today's copy was de-duplicated (248 lines) and the chain re-run; the re-check worker confirms the script now overwrites it. Main trunk to find which Dec 25 step appended it.
- **Stale run-queue lock:** the Data refresh of Dec 26 01:22 UTC (8:22 pm ET Dec 25) held the lock with no result for over 60 minutes; this run took the lock and marked that job blocked (its apps had published: GTM v244 / Reps v294 at 01:33 UTC).
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only), Jev (doctor ok, jev-1.14.0) and both app databases answered.
- Lead checks: **0 not run** (coverage 1,048 in = 64 ready + 960 held + 24 waiting). Two alerts during the run, both cleared in-run: HubSpot read-back on 17 approved leads (load_approved --merge, read-only) and 17 loan re-checks due (Elementix, read-only: UNCLEAR 6, LOAN INTEL 2, NO ADDRESS 5, ENTITY MATCH 3, NO DATA 1; no lead changed place). New intel: LKI Realty has an open Builders Capital loan (2026-05-27) at 7235 Thermal Rd, kind unreadable, stays UNCLEAR.
- Held research: 3 Elementix searches (2 found: Triangle Wholesale role unknown; Santa Rita KC a developer), 0 web lookups.
- **Paid contact lookups:** unlock queue 0 today. Nothing bought.
- **Needs HubSpot (D-035): 10 Pool projects** wait for company/contact/Lead; created only by a release run. Marquis Homes & Co: possible duplicate contact on 62906387557.
- Company picks open for the sales manager (D-108): 6 (Cates Building, David Lindsey Homes, Homes by Dickerson, JS Development / Envision Homes, Marquis Homes & Co, Stylecraft).
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)").
- Giddens Homes (Mike): slot locked since 2026-12-17, no Quick check answer saved.
- No new filings: Market Data has no load since 2026-12-23 (owners Matt, Keenan, Trevor).
- Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts). Rep dashboards not pushed: no per-rep copy is live.
- Saturday run: no Loop step fell due today (weekend), so the overdue list is unchanged from Dec 25.

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-26, scripts/loop.py plays; HubSpot rough-activity pull 2026-12-26 10:42 UTC: 144 activities on 47 Rough builders since 2026-12-01; calls out 51, in 2; emails out 71, in 20). A missing log counts as not done. 30 builders in the Rough (Ben 14, Mike 16), plus Giddens Homes locked. Nothing new logged since Dec 24. **Due today: none** (Saturday).

**Overdue 2+ business days (on the Scoreboard's flags, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Michael Lipman | RiverWILD | loop | 18 | Day 5 call 13; Day 8 call 10; Day 10 Email 3 8 | 13 | 2/6 |
| Ben Conte | NEW HOME INC LLC | loop | 17 | Day 5 call 12; Day 6 Email 2 11; Day 8 call 9; Day 10 Email 3 7 | 12 | 2/6 |
| Michael Lipman | Ascot Homes | loop | 18 | Day 8 call 10; Day 10 Email 3 8 | 10 | 3/6 |
| Michael Lipman | Caruso Homes | loop | 18 | Day 8 call 10; Day 10 Email 3 8 | 10 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 14 | Day 5 call 9; Day 6 Email 2 8; Day 8 call 6; Day 10 Email 3 4 | 9 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 14 | Day 5 call 9; Day 6 Email 2 8; Day 8 call 6; Day 10 Email 3 4 | 9 | 1/6 |
| Michael Lipman | South Creek Construction | loop | 13 | Day 5 call 8; Day 8 call 5; Day 10 Email 3 3 | 8 | 2/6 |
| Ben Conte | TruForge Homes | loop | 14 | Day 8 call 6; Day 10 Email 3 4 | 6 | 4/6 |
| Michael Lipman | CMC Enterprises | loop | 9 | Day 5 call 4; Day 6 Email 2 3; Day 8 call 1 | 4 | 1/6 |
| Ben Conte | Hopper Communities | loop | 8 | Day 5 call 3; Day 6 Email 2 2; Day 8 call 0 | 3 | 2/6 |
| Ben Conte | Mangum Design-Build | loop | 7 | Day 5 call 2; Day 6 Email 2 1 | 2 | 2/6 |

**1 bd late:** Ben Conte: Gracepoint Homes (Day 5 call 1 bd; Day 6 Email 2 0 bd).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 7. Ben: AZ Homes, Rockhaven Homes. Mike: Baker Residential, WEAVER HOMES, Bridgeport Homes, Four Corners of Charlotte, Scott Lee Homes.

**Pull-backs (Loop clock passed; on Ron's list):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 18), BUILD RALEIGH, LLC and America Intownhomes (Day 14), South Creek Construction (Day 13); Ben: NEW HOME INC LLC (Day 17), TruForge Homes (Day 14). All still hold slots.

## Strategist pass on today's Call List
- 104 ranked, 48 next up; master ranking 411 builders (153 in window). No new filings.
- No allocation today: 0 slots filled (rough.py). Nothing loads without Ryan's Release (D-033).
- **Pool: 51 projects from 42 builders** (Dallas 14, Houston 8, Raleigh 8, Atlanta 7, Jacksonville 6, Charlotte 4, Tampa 3, Austin 1). Rows I expect Ryan to question: the Dallas block (14, the most, farthest from the reps' market order) and builders with no contact on record (BROCK BUILT, Moody Built, GFO Home and others; D-035 strain).
- Expert panel: no rule change proposed today, so no panel line.

## Ryan's note
**JOB 1 2026-12-26:** checks not run **0** (target 0) · in the Pool 52 of 64 passed (81%; target 100%; Dec 25 70%) · hand fixes 0 (target 0) · approved past 24 h 10. All `fixes` switches on (D-117).

**Decided:** Rough 40 per rep (D-102); auto-Pool on (D-117); one pipeline (D-118). **Open:** D1 release, D2 Day 10 rule, D3 owner rule.

- **Every lead ran every check (0 not run).** 17 loan re-checks came due today; all 17 run, none changed a lead's place.
- **51 projects / 42 builders sit in the Pool ready to allocate. Open slots: 49 of 80** (Ben 26, Mike 23).
- **Late Loops (11 builders 2+ bd late), unchanged since Dec 24:** Mike: RiverWILD 13 bd, Ascot 10, Caruso 10, BUILD RALEIGH 9, America Intownhomes 9, South Creek 8, CMC 4. Ben: NEW HOME INC LLC 12, TruForge 6, Hopper 3, Mangum 2.
- **6 Bad leads wait for your review** (GTM tab). **6 company picks** wait (Radar).
- **Scoreboard:** Capital Review this month **6** (last month 2); Deals 1; submissions 8 (Ben 5, Mike 3). Engagement rate 21.0% (166 of 792; goal 33%).

Decisions, in order:
1. **D1 Release — pick A:** release the contactable offered builders by open slot. Evidence: pool.json Dec 26 (offer 51), rough-state.json (49 open). Changes my mind: a rep says the list is wrong.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 8 Loops past the clock hold slots (rough-loop-touches.csv Dec 26). Changes my mind: reps log the missing steps.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: lead-hubspot + My Projects pulls Dec 26.

Rep dashboards not updated: no per-rep copy is live. Usage: see usage.md.

- [ ] Ryan: release the Pool builders on the Allocation board (owner: Ryan, by Mon 2026-12-28)
- [ ] Main trunk: find the Dec 25 step that wrote decisions-loan.csv twice (owner: main trunk)

## What each specialist should do differently tomorrow
- Builder Prioritization: re-check Rea Farms and the 6 UNCLEAR leads when due; HubSpot read-back runs in the morning chain, not only at a release.
- Scoreboard: run the engagement (RW/MW/RP/MP) pulls with the rest; today they were missed on the first pass.
- Outreach Prep: call-sheet drafts only.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-26T10:34:07; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 8 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until the mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-25.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - HubSpot decisions file missing: no HubSpot stage or deal check applied.
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Master Leads).
- Scoreboard (scoreboard.md): 4 line(s)
  - Saturday 2026-12-26. Capital Review this month 6 (last month 2). Three biggest logging gaps: (1) Calls vs emails this month: Michael 12 outbound calls against 109 emails, Ben 43 against 83 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 16 of 19, Ben 22
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-25.
- Michael Lipman: touches 121 -> 121, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 126 -> 126, replies None -> None, new_builders 14 -> 14, engaged_entered 20 -> 20, submissions 5 -> 5, capital_review 4 -> 4
- Call List: 5 builders new to the ranked list (Ashley Homes, Dostie Homes LLC, ICI Homes, Providence Construction Co, Riverside Homes of North Florida); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-26; Michael Lipman: 72 builders touched, 0 meet 6 touches + 3 calls, 61 with no logged call; Ben Conte: 65 builders touched, 2 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 115 builders (Ben Conte: 54; Michael Lipman: 61). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 4 | Newmark Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Kerley Family Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Grand Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | GFO Home | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | WEAVER HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Hopper Communities | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | City Choice Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | Stylecraft | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | NEW HOME INC LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | Ascot Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | ZOOM HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | TGC Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Malibu Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | Brookson Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Shaddock Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | MARONDA HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | Stoneworks | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | America Intownhomes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | Accent Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | TRIPLE A HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | DOMAIN HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | Ashley Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Sangster Investments | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | J. Patrick Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | McKee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 70 | CARDEL FL HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 71 | Homes by Christopher | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Baker Residential | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | Riverside Homes of North Florida | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Providence Construction Co | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | ICI Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | Dostie Homes LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 86 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 87 | DAVID LINDSEY HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 88 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 89 | KM Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 90 | Impression Homes LLC (NC; Stephen Terpak) | unassigned | none | today (touch 1 of 6) | no touch logged |
| 91 | BILTMORE HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 92 | Niblock Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 93 | Ravenna Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 94 | North State Development (with Madison Simmons Homes & Communities) | unassigned | none | today (touch 1 of 6) | no touch logged |
| 95 | BROCK BUILT HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 96 | STONEMANOR HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 97 | ASTORIA HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 98 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 99 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 100 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 101 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 102 | Spencer Lane Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 103 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 104 | Grand living Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 1 | Caruso Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 2 | Rockhaven Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 3 | Kinger Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 5 | Robuck Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | Partners in Building | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Chesapeake Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | Riverway Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Risewell Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 18 | Gracepoint Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 20 | SKYLINE HOME BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 23 | TL Hardin Group | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | MTY Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | Chapter Investments HTX V | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Rea Farms Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 42 | GARMAN HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | SFA Caywood No 2 | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | JSII Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | Raleigh Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | JSJ Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | Family Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | South Creek Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | Four Corners of Charlotte | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | R & A Custom Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | Keystone Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | RiverWILD | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Northway Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | BP Acquisition Co | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Cross Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | NEW HOME INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |

