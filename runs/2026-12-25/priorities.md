# Priorities, 2026-12-25 (Friday, Christmas Day; cloud run, unattended, fired 5:33 am ET)

## Blocked / flagged
- **Worker checks (check_run.py, runs/2026-12-25/checks.md):** Builder Prioritization pass; Scoreboard pass; Outreach Prep pass; The Rough pass; Strategist Ron's list and note pass (after writing). FAIL: pool_hubspot 1 (the publish block, below); Priority dates 1 (Giddens · Scofield Farms Phase 2 undated); Ledger views 1 (Lead gates page not rebuilt, as Dec 24); One build 1 (gtm-app.html differs from a fresh build; nothing published, so no page affected). No Worker retry needed: none of the failures is a Worker's output.
- **APPS NOT PUBLISHED: check_run publish gate pool_hubspot 1.** Riverside Homes of North Florida is on Allocation with no HubSpot company. Only a release run creates it after a duplicate check (D-035); this run writes nothing to HubSpot. Today's built apps are in runs/2026-12-25/launch/; reps keep GTM v229 / Reps v279 (Dec 24 10:44 pm ET refresh).
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only), Jev and both app databases answered.
- Lead checks: **0 not run** (coverage 1,057 in = 66 ready + 967 held + 24 waiting). No alert. Held research: 14 Elementix searches (10 found), 1 web lookup (Cortez Pointe: no site found).
- Gate engine: 3 unexplained diffs, all pending Bad-lead builders (Risewell, Arthur Rutenberg franchise, Pinnacle Homes USA) that the view still counts. Main trunk to look at.
- **Paid contact lookups not bought:** 29 leads are on unlock-queue.csv. Not bought in this unattended run: the same-day HubSpot store step (release.md 2c) is a HubSpot write this run may not make, and the values would sit only in this container. The next release or Data refresh buys and stores them.
- Elementix re-check due: Rea Farms Construction (UNCLEAR, re-checked every day; last 2026-12-24). Not re-run: today's apps cannot publish anyway. Next refresh runs it.
- Company picks open for the sales manager (D-108): 7 (BP Acquisition Co, Chapter Investments HTX V, JSII Builders, LKI Realty, R & A Custom Builders, Rea Farms Construction, TL Hardin).
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)").
- Giddens Homes (Mike): slot locked since 2026-12-17, no Quick check answer saved. Priority project Scofield Farms Phase 2 has no date (check_run flag).
- No new filings: Market Data has no load since 2026-12-23 (owners Matt, Keenan, Trevor).
- Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts). Rep dashboards not pushed: no per-rep copy is live.
- Loop clock: rules have no holiday list, so Dec 25 counts as a business day.

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-25 via scripts/loop.py; HubSpot rough-activity pull 2026-12-25 10:39 UTC: 144 activities on 47 Rough builders since 2026-12-01; calls out 51, in 2; emails out 71, in 20). A missing log counts as not done. 30 builders in the Rough (Ben 14, Mike 16; plus Giddens Homes locked). Nothing new was logged on Dec 24.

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
| Ben Conte | Hopper Communities | loop | 8 | Day 5 follow-up call 3 bd; Day 6 Email 2 2 bd; Day 8 follow-up call 0 bd | 3 | 2/6 |
| Ben Conte | Mangum Design-Build | loop | 7 | Day 5 follow-up call 2 bd; Day 6 Email 2 1 bd | 2 | 2/6 |

**1 bd late:** Ben Conte: Gracepoint Homes (Day 5 follow-up call 1 bd; Day 6 Email 2 0 bd).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 7. Ben: AZ Homes, Rockhaven Homes. Mike: Baker Residential, WEAVER HOMES, Bridgeport Homes, Four Corners of Charlotte, Scott Lee Homes.

**Pull-backs (Loop clock passed; Ron's list):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 18), BUILD RALEIGH, LLC and America Intownhomes (Day 14), South Creek Construction (Day 13); Ben: NEW HOME INC LLC (Day 17), TruForge Homes (Day 14). All still hold slots.

## Strategist pass on today's Call List
- 97 ranked, 48 next up; master ranking 409 builders (151 in window). No new filings.
- No allocation today: 0 slots filled (rough.py). Nothing loads without Ryan's Release (D-033).
- The Pool grew overnight to **42 projects from 33 builders** (Dec 24: 17 / 14), after the Dec 24 evening releases. Dallas leads (13 projects; First Texas Homes 3 has no contact). Rows I expect Ryan to question: First Texas (no contact, D-035 strain) and the two Chesapeake Homes rows (two HubSpot records; Ron item 11 family).
- Expert panel: no rule change proposed today, so no panel line.

## Ryan's note
**JOB 1 2026-12-25:** checks not run **0** (target 0) · in the Pool 45 of 64 passed (70%; target 100%; Dec 24 29%) · hand fixes 0 (target 0) · approved past 24 h 7. All `fixes` switches on (D-117).

**Decided:** Rough 40 per rep (D-102); auto-Pool on (D-117); one pipeline (D-118). **Open:** D1 release, D2 Day 10 rule, D3 owner rule.

- **Your Dec 23 ask is met:** every lead has run through every check (0 not run). **42 projects / 33 builders sit in the Pool ready to allocate.**
- **Apps NOT refreshed:** one block, Riverside Homes of North Florida needs its HubSpot company (a release creates it). Reps see the Dec 24 night refresh.
- **Open slots: 49 of 80** (Ben 26, Mike 23).
- **Late Loops (11 builders 2+ bd late), unchanged:** Mike: RiverWILD 13 bd, Ascot 10, Caruso 10, BUILD RALEIGH 9, America Intownhomes 9, South Creek 8, CMC 4. Ben: NEW HOME INC LLC 12, TruForge 6, Hopper 3, Mangum 2. Chasing reps is yours.
- **6 Bad leads wait for your review** (GTM tab).
- **Scoreboard:** Capital Review this month **6** (last month 2); Deals 1; submissions 8 (Ben 5, Mike 3). Engagement rate 21.0% (166 of 792; goal 33%).
- **Friday flow table:** narrowest stage is sheet builders to a qualifying project (1,493 to 294, 20%). Rough builders touched this week: 1 (last table 11).
- **Friday time split:** Rough share Mike 19% (−36 pts), Ben 36% (−19 pts) vs 55% target, one week (holiday week).

Decisions, in order:
1. **D1 Release — pick A:** release the 32 contactable offered builders by open slot. Evidence: pool.json Dec 25 (offer 42), rough-state.json (49 open). Changes my mind: a rep says the list is wrong.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 8 Loops past the clock hold slots (rough-loop-touches.csv Dec 25). Changes my mind: reps log the missing steps.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: lead-hubspot + My Projects pulls Dec 25.

Rep dashboards not updated: no per-rep copy is live. Usage: see usage.md.

- [ ] Ryan: release the Pool builders on the Allocation board (owner: Ryan, by Mon 2026-12-28)
- [ ] Next release run: create Riverside Homes of North Florida's HubSpot company; buy and store the 29 queued contact lookups (owner: release run)

## What each specialist should do differently tomorrow
- Builder Prioritization: re-check Rea Farms in Elementix (due daily); buy the queued contact lookups in the release.
- Scoreboard: nothing new; overdue-Loop flags added from rough-loop-touches.csv.
- Outreach Prep: call-sheet drafts only.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-25T10:34:33; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 8 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-24.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - HubSpot decisions file missing: no HubSpot stage or deal check applied.
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Friday 2026-12-25 (Christmas Day). Capital Review this month 6 (last month 2). Three biggest logging gaps: (1) Calls vs emails this month: Michael 12 outbound calls against 109 emails, Ben 43 against 83 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 16
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-24.
- Michael Lipman: touches 121 -> 121, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 126 -> 126, replies None -> None, new_builders 14 -> 14, engaged_entered 20 -> 20, submissions 5 -> 5, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-25; Michael Lipman: 72 builders touched, 0 meet 6 touches + 3 calls, 61 with no logged call; Ben Conte: 65 builders touched, 2 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 115 builders (Ben Conte: 54; Michael Lipman: 61). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 2 | Rockhaven Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 3 | Kinger Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 4 | Newmark Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 5 | Partners in Building | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | Robuck Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Kerley Family Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Risewell Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | Chesapeake Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Riverway Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | Grand Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | GFO Home | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 18 | Gracepoint Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | WEAVER HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 20 | SKYLINE HOME BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Hopper Communities | unassigned | none | today (touch 1 of 6) | no touch logged |
| 23 | TL Hardin Group | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | City Choice Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | MTY Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | Stylecraft | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | NEW HOME INC LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | Ascot Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | Chapter Investments HTX V | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | ZOOM HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | TGC Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Malibu Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | Brookson Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Shaddock Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | Stoneworks | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | MARONDA HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Rea Farms Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 42 | GARMAN HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | JSII Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Raleigh Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | JSJ Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Family Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | South Creek Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | America Intownhomes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Four Corners of Charlotte | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | R & A Custom Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Accent Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | TRIPLE A HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | DOMAIN HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | RiverWILD | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Sangster Investments | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | Northway Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | J. Patrick Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | McKee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | CARDEL FL HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | Homes by Christopher | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 70 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 71 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | Baker Residential | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | BP Acquisition Co | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Cross Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | NEW HOME INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | DAVID LINDSEY HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 81 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 82 | KM Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | Impression Homes LLC (NC; Stephen Terpak) | unassigned | none | today (touch 1 of 6) | no touch logged |
| 84 | BILTMORE HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 85 | Niblock Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 86 | Ravenna Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 87 | North State Development (with Madison Simmons Homes & Communities) | unassigned | none | today (touch 1 of 6) | no touch logged |
| 88 | BROCK BUILT HOMES LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 89 | STONEMANOR HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 90 | ASTORIA HOMES | unassigned | none | today (touch 1 of 6) | no touch logged |
| 91 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 92 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 93 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 94 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 95 | Spencer Lane Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 96 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 97 | Grand living Homes | unassigned | none | today (touch 1 of 6) | no touch logged |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-25, no earlier run to compare; rep feedback rows: 0 |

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


