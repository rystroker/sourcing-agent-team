# Priorities, 2026-12-23 (Wednesday; unattended cloud run)

## Blocked / flagged
- **APPS NOT PUBLISHED: the GTM app's live page (15.2 MB) is over the 11 MB read limit, so its live check (D-021, publish_ledger --check) cannot run.** Its served version id (1797972405-fc13) matches the ledger's v217 (Data refresh, 2026-12-22 21:22 UTC), so no outside publish is apparent; the Reps app's live check passed (v267). Both apps are published together or not at all (D-014), so neither was republished. Today's built apps are in runs/2026-12-23/launch/ (app.html 4.4 MB, gtm-app.html 15.2 MB). Fix for the main trunk: a live check that works from list_files' sha256 or a smaller GTM page; or Ryan's --ack. Reps work from the Dec 22 3:37 pm refresh.
- Connectors: HubSpot, Google Sheets (metadata only, D-082), Elementix, Gmail (list_drafts only), Jev and both app databases answered.
- **Worker checks (check_run.py, runs/2026-12-23/checks.md):** Builder Prioritization pass; Scoreboard pass; The Rough pass; flags only (not blocking): Coverage 3. The publish gate's two "not produced" findings (ron-hubspot.md, priorities.md) were written after the check.
- Coverage: 872 in = 37 ready + 818 held + 14 waiting + 3 with a check not run (amber, 4 gate runs): Shaw Ridge III web/builder check (no builder named; recorded unknown); Mayes Meadows Ph 2 and Giordano HubSpot read-back (owner: the release run). No alert.
- Company-match pull not built: its "names" query result came back too large and was saved to a file whose wording `pull_queue.py --harvest` does not follow ("...has been saved to"). The earlier company dump (2026-12-11) is used; weak matches stay flagged. Main trunk: widen the harvest pattern or batch the names query.
- Contact lookup: 1 paid Elementix unlock (GFO Home, Lariat Secs; the GFO HOME LLC manager; ledger data/elementix-unlocks.csv). Two mobile phones found; every email flagged risky, so the lead reads "bad email" and still sits on unlock-queue.csv. No second purchase.
- `rough.py` re-adds the 6 Bad-lead builders on every rebuild; `bad_leads.py --remove` takes them out again (run twice today). Main trunk: make rough.py honour pending Bad leads.
- 22 Elementix re-checks due (held, not blocking) and 1 web lookup queued: not run in this unattended run.
- Massengill Design-Build: released to Mike 2026-12-17, still not loaded ("allocated: past (mike)").
- No new filings: Market Data wrote 0 change rows (no scraper feed yet; owners Matt, Keenan, Trevor).
- Skip Tracing on hold; Outreach Prep scoped to call-sheet drafts (no briefs, no Gmail drafts). Rep dashboards not pushed: no per-rep copy is live.
- `rough-loop-touches.csv` still has no writer script; the Strategist wrote it from rough-state.json (loop.py plays).

## Touches due and overdue

Source: `rough-loop-touches.csv` (rough-state.json 2026-12-23, loop.py; HubSpot rough-activity pull 2026-12-23 ~10:40 UTC: 143 activities on 47 Rough builders since 2026-12-01; calls out 51, in 2; emails out 71, in 19). A missing log counts as not done. 30 builders in the Rough (Ben 14, Mike 16 incl. Giddens Homes locked for Mike's engagement check).

**Overdue (2+ business days = Scoreboard flag, with the rep's name):**

| Rep | Builder | Arm | Loop day | Overdue (bd late) | Max late | Steps logged |
|---|---|---|---|---|---|---|
| Michael Lipman | RiverWILD | loop | 17 | Day 5 call 12; Day 8 call 9; Day 10 Email 3 7 | 12 | 2/6 |
| Ben Conte | NEW HOME INC LLC | loop | 16 | Day 5 call 11; Day 6 Email 2 10; Day 8 call 8; Day 10 Email 3 6 | 11 | 2/6 |
| Michael Lipman | Ascot Homes | loop | 17 | Day 8 call 9; Day 10 Email 3 7 | 9 | 3/6 |
| Michael Lipman | Caruso Homes | loop | 17 | Day 8 call 9; Day 10 Email 3 7 | 9 | 3/6 |
| Michael Lipman | BUILD RALEIGH, LLC | loop | 13 | Day 5 call 8; Day 6 Email 2 7; Day 8 call 5; Day 10 Email 3 3 | 8 | 1/6 |
| Michael Lipman | America Intownhomes | loop | 13 | Day 5 call 8; Day 6 Email 2 7; Day 8 call 5; Day 10 Email 3 3 | 8 | 1/6 |
| Michael Lipman | South Creek Construction | loop | 12 | Day 5 call 7; Day 8 call 4; Day 10 Email 3 2 | 7 | 2/6 |
| Ben Conte | TruForge Homes | loop | 13 | Day 8 call 5; Day 10 Email 3 3 | 5 | 4/6 |
| Michael Lipman | CMC Enterprises | loop | 8 | Day 5 call 3; Day 6 Email 2 2 | 3 | 1/6 |
| Ben Conte | Hopper Communities | loop | 7 | Day 5 call 2; Day 6 Email 2 1 | 2 | 2/6 |

**Due today or 1 bd late:** Ben Conte: Gracepoint Homes (Day 5 follow-up call, due today); Mangum Design-Build (Day 5 follow-up call, 1 bd late).

**No first attempt logged (not late; Day 1 starts at the first attempt):** 5. Ben: Rockhaven Homes. Mike: Baker Residential, WEAVER HOMES, Four Corners of Charlotte, Scott Lee Homes.

**Newly engaged:** Adeo Homes (Ben; connected calls 2026-12-22): left the Rough for My Projects; Ben owes the Quick check.

**Pull-backs (Loop clock passed; Ron's list items 36–38, 42, 48–51):** Mike: RiverWILD, Ascot Homes, Caruso Homes (Day 17), BUILD RALEIGH, LLC and America Intownhomes (Day 13), South Creek Construction (Day 12); Ben: NEW HOME INC LLC (Day 16), TruForge Homes (Day 13). All still hold their slots pending Ryan's Day 10 rule (D2).

## Strategist pass on today's Call List
- 85 ranked (56 in a call window), 62 next up; 0 new filings; master ranking 402 builders. Gate engine: 0 unexplained diffs.
- No allocation today: 0 slots filled (rough.py); 2 new Bad lead reports (Risewell, Niblock) took Ben's slots; Adeo Homes engaged. Nothing loads without Ryan's Release (D-033).
- The Pool offers **9 projects from 8 builders**: BP Acquisition Co (2, Raleigh), JSII Builders, LKI Realty, Rea Farms Construction (Charlotte), AZ Homes, MTY Builders, R & A Custom Builders (Houston), Bridgeport Homes (Raleigh). **50 of 80 slots are open** (Ben 26, Mike 24). Supply is not the constraint; the release is.

## Ryan's note
**Decided:** Rough 40 per rep from today (D-102); allocation only through your Radar approval + Release; every lead processed before approvals (D-091). **Open:** D1 release, D2 Day 10 rule, D3 owner rule.

- **Apps NOT refreshed today:** the GTM page is now 15 MB, too big for the live check; nothing published (both or neither). Reps see yesterday afternoon's refresh.
- **Open slots: 50 of 80** (Ben 26, Mike 24). Pool offers 9 projects / 8 builders.
- **Late Loops (10 builders 2+ bd late):** Mike: RiverWILD 12 bd, Ascot 9, Caruso 9, BUILD RALEIGH 8, America Intownhomes 8, South Creek 7, CMC 3. Ben: NEW HOME INC LLC 11, TruForge 5, Hopper 2.
- **New engagement:** Adeo Homes (Ben, connected Dec 22).
- **6 Bad leads wait for your review** (new: Risewell, Niblock; GTM tab).
- **Scoreboard:** Capital Review this month **6** (last month 2); Deals 1. Engagement rate 21.0% (166 of 789; goal 33%).

Decisions, in order:
1. **D1 Release — pick A:** release the 8 offered builders today (Ben 4, Mike 4). Evidence: pool.json Dec 23 (offer 9), rough-state.json (50 open). Changes my mind: a rep says the list is wrong.
2. **D2 Day 10 rule — pick A:** a Loop past Day 10 with steps unlogged opens its slot after 2 bd. Evidence: 8 Loops past the clock hold slots (rough-loop-touches.csv Dec 23). Changes my mind: reps log the missing steps today.
3. **D3 Owner rule — pick A:** owner = rep the builder answered (Kinger, Robuck). Evidence: board owners + My Projects pulls Dec 23.

Rep dashboards not updated: no per-rep copy is live. Usage: see usage.md.

- [ ] Ryan: release the 8 Pool builders on the Allocation board (owner: Ryan, Wed 2026-12-23)

## What each specialist should do differently tomorrow
- Builder Prioritization: don't plan the company-match pull until harvest can read its large "names" result; run the 22 due Elementix re-checks.
- Scoreboard: plan its pulls after Builder Prioritization's (both wrote runs/<date>/raw/pulls-queue.json at once today).
- Outreach Prep: call-sheet drafts only; nothing to rewrite until reference/rep-email-examples/ has the reps' emails.

## Script blocks (`scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-23T10:34:19; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 7 line(s)
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - New filings are rows absent from snapshot 2026-12-22.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
  - builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).
- Scoreboard (scoreboard.md): 4 line(s)
  - Wednesday 2026-12-23. Capital Review this month 6 (last month 2). Three biggest logging gaps: (1) Calls vs emails this month: Michael 12 outbound calls against 109 emails, Ben 43 against 82 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 16 of 19, Ben 2
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-22.
- Michael Lipman: touches 114 -> 121, replies None -> None, new_builders 17 -> 17, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 114 -> 125, replies None -> None, new_builders 12 -> 14, engaged_entered 19 -> 20, submissions 5 -> 5, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 8 left it (CATES BUILDING INC, GARMAN HOMES LLC, ICG Homes, LLC, LEGACY CUSTOM HOMES INC, Poythress Construction Co., Inc., Raleigh Custom Homes Inc., Upright Builders, WARDSON CONSTRUCTION INC).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-12-07 to 2026-12-23; Michael Lipman: 72 builders touched, 0 meet 6 touches + 3 calls, 61 with no logged call; Ben Conte: 65 builders touched, 2 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-29).
Due now (touches short, inside the window): 115 builders (Ben Conte: 54; Michael Lipman: 61). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 65 days ago; quiet > 14 days, re-queued |
| 2 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 159 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 191 days ago; quiet > 14 days, re-queued |
| 4 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 184 days ago; quiet > 14 days, re-queued |
| 5 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 462 days ago; quiet > 14 days, re-queued |
| 6 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 196 days ago; quiet > 14 days, re-queued |
| 7 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | Impression Homes | Ben Conte | none | today (touch 1 of 6) | no touch logged |
| 9 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 29 days ago; quiet > 14 days, re-queued |
| 10 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 177 days ago; quiet > 14 days, re-queued |
| 11 | Bridgeport Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 148 days ago; quiet > 14 days, re-queued |
| 16 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 266 days ago; quiet > 14 days, re-queued |
| 17 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 30 days ago; quiet > 14 days, re-queued |
| 18 | AZ Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 20 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 229 days ago; quiet > 14 days, re-queued |
| 21 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 29 days ago; quiet > 14 days, re-queued |
| 22 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 23 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 484 days ago; quiet > 14 days, re-queued |
| 25 | MTY Builders | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 29 days ago; quiet > 14 days, re-queued |
| 26 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 181 days ago; quiet > 14 days, re-queued |
| 27 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 37 days ago; quiet > 14 days, re-queued |
| 30 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | Rea Farms Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 790 days ago; quiet > 14 days, re-queued |
| 33 | JSII Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 63 days ago; quiet > 14 days, re-queued |
| 36 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 191 days ago; quiet > 14 days, re-queued |
| 37 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 39 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 146 days ago; quiet > 14 days, re-queued |
| 40 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 512 days ago; quiet > 14 days, re-queued |
| 42 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 162 days ago; quiet > 14 days, re-queued |
| 44 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | R & A Custom Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 183 days ago; quiet > 14 days, re-queued |
| 47 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 183 days ago; quiet > 14 days, re-queued |
| 48 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 67 days ago; quiet > 14 days, re-queued |
| 49 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 706 days ago; quiet > 14 days, re-queued |
| 50 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 268 days ago; quiet > 14 days, re-queued |
| 51 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 225 days ago; quiet > 14 days, re-queued |
| 53 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 56 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 189 days ago; quiet > 14 days, re-queued |
| 57 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 245 days ago; quiet > 14 days, re-queued |
| 61 | BP Acquisition Co | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 455 days ago; quiet > 14 days, re-queued |
| 64 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 66 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | DAVID LINDSEY HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 70 | KM Homes | 488628763 | 2026-09-10 | today (touch 1 of a new loop) | last touch 2026-09-10, 104 days ago; quiet > 14 days, re-queued |
| 71 | Impression Homes LLC (NC; Stephen Terpak) | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 225 days ago; quiet > 14 days, re-queued |
| 72 | BILTMORE HOMES | Ben Conte | 2026-06-12 | today (touch 1 of a new loop) | last touch 2026-06-12, 194 days ago; quiet > 14 days, re-queued |
| 73 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 183 days ago; quiet > 14 days, re-queued |
| 74 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 163 days ago; quiet > 14 days, re-queued |
| 75 | BROCK BUILT HOMES LLC | 488628763 | 2026-11-19 | today (touch 1 of a new loop) | last touch 2026-11-19, 34 days ago; quiet > 14 days, re-queued |
| 76 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 266 days ago; quiet > 14 days, re-queued |
| 77 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 78 | ASTORIA HOMES | Ben Conte | 2026-04-23 | today (touch 1 of a new loop) | last touch 2026-04-23, 244 days ago; quiet > 14 days, re-queued |
| 79 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 81 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 82 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 84 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 513 days ago; quiet > 14 days, re-queued |
| 85 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 163 days ago; quiet > 14 days, re-queued |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-23, no earlier run to compare; rep feedback rows: 0 |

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

