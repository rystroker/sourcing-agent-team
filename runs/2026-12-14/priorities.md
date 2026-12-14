# Priorities, 2026-12-14 (Monday; unattended cloud run)

## Blocked / flagged

- **Worker checks: 34 of 39 pass; 5 FAIL after one retry (rebuild of call sheets and board), and the publish gate BLOCKS** (`checks.md`). Call List, Scoreboard, The Rough, Ron's list, note and dashboard, HubSpot fresh, Elementix, Data health, lock step all pass. Still failing, not to be relied on today: (1) One home per fact, 2: Impression Homes (Ben) and CMC Enterprises (Mike) are in a Rough but on no call sheet. (2) Rough meters, 5: Impression, Skyline (Ben), CMC, SHAIL, Speight Built (Mike) are in the Rough but not on the Pool board (their slot projects show no live project of 5+ lots). (3) Logged touch: South Creek Construction (Mike) shows 0 touches but 1 is logged since 2026-12-07 on record 62247134311. (4) LKI Realty is on Allocation with no HubSpot company (flag). (5) `reference/decisions.md` needs `scripts/decisions.py --render` (outside this run's commit scope; for the trunk thread). No check script was edited.
- Connectors: HubSpot, Google Sheets, Google Drive, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Mike Lipman: 3 Loops overdue 2+ business days and at Day 10 today.** Ascot Homes, Caruso Homes and RiverWILD: Day 5 call 5 bd late, Day 8 call 2 bd late, no call logged on any of them; Ascot's Day 6 Email 2 is 4 bd late. Day 10 Email 3 is due today. On the Scoreboard's flags with Mike's name.
- **Ben Conte: 2 Loops overdue 2+ business days:** NEW HOME INC LLC (Day 5 call 4 bd, Day 6 Email 2 3 bd); TRIPLE A HOMES INC (Day 5 call 2 bd). On the Scoreboard's flags with Ben's name.
- **Keenan's sheet was not re-pulled in full.** Drive shows an edit 2026-12-11 22:49 UTC, after Friday's pull. Builder Prioritization re-read the tab sizes, the last 10 Project rows and the lead counties (unchanged) and carried the 2026-12-11 snapshot forward. Edits to older cells are not detected. `scripts/sheet_json_to_csv.py` still expects 23 columns (sheet has 31). For the build thread.
- **Board and call sheets disagree on 3 picks (check_picks):** Speight Built and SHAIL CONSTRUCTION (Mike), Skyline Home Builders (Ben) are on the call sheets but not picks on the board. 7 Rough builders have no board card ("NOT ON A CALL SHEET": Impression Homes, Evans Coghill, Skyline, CMC Enterprises, Exeter, SHAIL, Speight Built; most show no live project of 5+ lots). The board is not to be republished until they agree.
- **Apps built, not published from this run.** The hourly Publisher is the only publisher (`reference/app-threads.md`). Rep dashboards not updated: no per-rep dashboard is published.
- **One Radar release request waits:** `loan_requests` doc release-2026-12-11T17:39 (pi_raleigh:6699335, already loaded 2026-12-09) is still "requested"; left for the hourly release session. This run wrote to no app database.
- **Pool suggestions wait for Ryan:** Ben 5 (Robuck Homes, Phil Stone Homes, LEMA Properties, Tiara Homes, LKI Realty); Mike none. No released pick was waiting to load.
- **HubSpot creates not written:** `release_creates.py --plan`: 4 companies, 5 contacts, 3 owner sets ready; 7 held (no deliverable email). LKI Realty is on Allocation with no HubSpot company. This unattended run never writes to HubSpot.
- HubSpot company and builder-deal exports for the Call List are 2026-12-11 copies (too large per query). Phones, leads, board, history, My Projects, Rough activity, Scoreboard, calendar and engagement-rate pulls were live today.
- Builder Prioritization merged the 2026-12-11 loan decisions into today's `decisions-loan.csv` by hand again (114 rows; load_approved.py seeds it first). For the build thread.
- `make_launch_sheets.py` again needed `scripts/window_rank.py --out <today> --today <today>` run first.
- Verify rule: facts for 2 more leads; 146 have none; 107 parcel owners unread ("facts not gathered today").
- Contacts: 1 paid unlock (Imagination Homes, unverified: a Weekley executive) and 6 free re-reads. KOA Group's contact came back, but Elementix describes KOA as a commercial multifamily and retail developer: a Not-a-fit candidate.
- Elementix Priority re-check: 10 queued, all re-screened, no drops; queue now empty. Scott Lee Homes / Big Pine 2 stays UNCLEAR (United Community Bank $2.7M on one Big Pine Rd house that sold 2026-05-18; kind and lots not stated). Arthur Rutenberg franchise: LOAN INTEL (Ascent lot purchase loans, not construction). Four Corners: NO ADDRESS. Cross Custom and Family Building: ENTITY MATCH.
- Wickenden Partners Facility (Mike) counts in December's Capital Review but now reads New Submission (entered 2026-12-11 18:09 UTC): Ron item 29 / Gavin. HDI_VCI_KNX and Dalamar's deal have no company link (Ron item 30).
- 3 HubSpot matches still unsure (Brandywine, CW Audubon Two, Victory Builders). Eval: 0 labeled rows.
- Engagement checks: 10 docs in `engage_checks` (6 on 2026-12-11).
- Outreach Prep paused (Ryan, 2026-12-10, until the Loop runs as a HubSpot Sequence): no briefs, no Gmail drafts. Skip Tracing on hold.
- No new rule row: no research subagents, no dry run, no `refute.py`.
- Hard rules kept: nobody contacted; nothing sent; no HubSpot or Google write; nothing in `rules/`, `scripts/` or CLAUDE.md changed; app databases read only.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-08 "the Loop starts at the first effort"; 2026-12-10 "A: Pool suggests"; 2026-12-09 "Rule decides, you review exceptions").

- **75 ranked, 46 screened, master ranking 371 (117 in window).** No new filings detectable. The drop from 96 ranked is mostly builders now dealt to a Rough (7 of the 9 that left), plus 3 days of aging on a carried-forward sheet.
- **Top 10:** Hopper Communities, Caruso Homes, Kinger Homes, Partners in Building, Robuck Homes, SSC, Riverway Homes, Newmark Homes, TruForge Homes, Ben Stout Construction.
- **Rows I expect Ryan to dispute:** SSC (stage date 2026-12-15 is in the future, for Keenan); Caruso Homes reads HubSpot "Engaged" while Mike's Loop shows no reply (lifecycle is set by a workflow on a voicemail; not trusted alone).
- **Supply is not the constraint; calls are.** Mike: 4 calls vs 63 emails this month, Rough share 26% vs 55% for the second week. Nothing I would change in the rules today.

## Ryan's note

**Mike's 3 oldest Loops (Ascot, Caruso, RiverWILD) hit Day 10 today with no follow-up call logged. Talk to Mike this morning.**

- **Mike:** Day 5 calls are 5 business days late and Day 8 calls 2 late on all three. Email 3 is due today. 4 calls vs 63 emails this month. Rough 20 of 25.
- **Ben:** NEW HOME INC (4 bd) and TRIPLE A (2 bd) are late. 5 Pool suggestions wait for your release. Rough 13 of 25.
- **Scoreboard:** **4 Projects to Capital Review in December** (was 2 on Friday): Wickenden Facility and HDI VCI entered Dec 11. Only HDI still sits in Capital Review. 1 Deal (NovaCasa, now HOLD). Engagement rate 21.0% (goal 33%).
- **Verify rule:** 42 approved (22 to Allocation, 18 need a contact, 2 stay on the Radar), 15 held, 102 waiting on fixes (`radar-loaded.json`, `verify/verdicts.csv`). Only 3 of the 42 were approved by the rule itself.
- Keenan's sheet: edited Friday evening, not re-pulled in full; no new filings detectable since 2026-12-05. Owner: Keenan, plus the build thread for the full pull.
- Tokens: 979,517 fresh this session (`usage.md`), under the 5M ceiling.

| Rep | Rough | Overdue 2+ bd | Due today | Not started | Calls / emails MTD |
|---|---|---|---|---|---|
| Ben Conte | 13 of 25 | 2 | 1 (TruForge Email 2) | 8 | 18 / 49 |
| Mike Lipman | 20 of 25 | 3 | 5 | 8 | 4 / 63 |

**Decisions, in order:**
1. **Mike's 3 Loops.** A: talk to Mike today; calls on Ascot, Caruso and RiverWILD logged today (my pick: tomorrow they go back to the Pool unworked). B: let the clocks run out. Would change my mind: Mike says the calls happened and weren't logged (then it's Ron item 6).
2. **Release Ben's 5 Pool suggestions?** A: release all 5 today (my pick: Ben is at 13 of 25 and logging calls). B: release 3 (Robuck, Phil Stone, Tiara: the largest projects). C: hold.
3. **HubSpot creates (12 ready).** A: have the trunk thread run `release_creates` once Ron makes the owner optional (item 17) (my pick). B: wait for Friday's batch.

## Touches due and overdue

From `rough-loop-touches.csv` (rough-state.json + HubSpot Rough activity pulled 2026-12-14; `loop_summary` and `plays`). A missing log counts as not done. The Day 3 CEO reply is off (live=false) and never due.

| Rep | Builder | Arm | Day 1 | Overdue | Due today |
|---|---|---|---|---|---|
| Mike Lipman | Ascot Homes | loop | 2026-12-01 | Day 5 call (due 12-07, 5 bd); Day 6 Email 2 (due 12-08, 4 bd); Day 8 call (due 12-10, 2 bd) | Day 10 Email 3 |
| Mike Lipman | Caruso Homes | loop | 2026-12-01 | Day 5 call (due 12-07, 5 bd); Day 8 call (due 12-10, 2 bd) | Day 10 Email 3 |
| Mike Lipman | RiverWILD | loop | 2026-12-01 | Day 5 call (due 12-07, 5 bd); Day 8 call (due 12-10, 2 bd) | Day 10 Email 3 |
| Ben Conte | NEW HOME INC LLC | loop | 2026-12-02 | Day 5 call (due 12-08, 4 bd); Day 6 Email 2 (due 12-09, 3 bd); Day 8 call (due 12-11, 1 bd) | — |
| Ben Conte | TRIPLE A HOMES INC | loop | 2026-12-04 | Day 5 call (due 12-10, 2 bd); Day 6 Email 2 (due 12-11, 1 bd) | — |
| Ben Conte | TruForge Homes | loop | 2026-12-07 | Day 5 call (due 12-11, 1 bd) | Day 6 Email 2 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | 2026-12-07 | Day 5 call (due 12-11, 1 bd) | Day 6 Email 2 |
| Mike Lipman | America Intownhomes | loop | 2026-12-07 | Day 5 call (due 12-11, 1 bd) | Day 6 Email 2 |

Loop builders not started (Day 1 call + Email 1 when the rep starts; never late before it): Ben: Arthur Rutenberg Homes franchise, Hopper Communities, Evans Coghill Homes, Niblock Homes, Skyline Home Builders. Mike: CMC Enterprises, South Creek Construction, Four Corners of Charlotte, Scott Lee Homes. Control-arm builders (own cadence, never late): Ben: Impression Homes, Cross Custom Homes, Family Building Company and others in `rough-loop-touches.csv`; Mike: SSC, Exeter Building Company, SHAIL CONSTRUCTION, Speight Built and others.

**Pull-backs for Ron's list: none today.** No Loop has passed its 10-business-day clock (window_closed false for every slot). Ascot, Caruso and RiverWILD close after today.

## For each specialist tomorrow

- **Builder Prioritization:** a full sheet pull (by a runner that can hold it, or a script); keep gathering Verify facts (146 waiting) and parcel owners (107); use more of the 25 unlocks; mark KOA Group for Ryan as Not a fit.
- **Scoreboard:** read today's `rough-state.json` (it ran before it existed again); finish inside 40 turns (it needed a resume today).
- **Outreach Prep:** paused. **Skip Tracing:** on hold.

## Script blocks (`strategist_status.py`)

### What moved since the previous run

Previous run: 2026-12-11.
- Michael Lipman: touches 67 -> 67, replies None -> None, new_builders 8 -> 8, engaged_entered 3 -> 3, submissions 0 -> 2, capital_review 0 -> 2
- Ben Conte: touches 67 -> 67, replies None -> None, new_builders 9 -> 9, engaged_entered 14 -> 14, submissions 1 -> 2, capital_review 2 -> 2
- Call List: 0 builders new to the ranked list (none); 9 left it (CLEAR CONSTRUCTION GROUP, CMC Enterprises, Evans Coghill Homes, Impression Homes, LAMCO CUSTOM BUILDERS, MX4 Real Estate & Investments Group / MX4 Construction, SHAIL CONSTRUCTION, SKYLINE HOME BUILDERS, Speight Built).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-14; Michael Lipman: 53 builders touched, 0 meet 6 touches + 3 calls, 49 with no logged call; Ben Conte: 53 builders touched, 0 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 90 builders (Michael Lipman: 44; Ben Conte: 46). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 220 days ago; quiet > 14 days, re-queued |
| 2 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 56 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 182 days ago; quiet > 14 days, re-queued |
| 4 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 453 days ago; quiet > 14 days, re-queued |
| 5 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 187 days ago; quiet > 14 days, re-queued |
| 6 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Riverway Homes | Ben Conte | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 8 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 175 days ago; quiet > 14 days, re-queued |
| 9 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | Phil Stone Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 139 days ago; quiet > 14 days, re-queued |
| 13 | LEMA Properties | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 15 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 475 days ago; quiet > 14 days, re-queued |
| 16 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 172 days ago; quiet > 14 days, re-queued |
| 17 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 18 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 28 days ago; quiet > 14 days, re-queued |
| 20 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 21 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 781 days ago; quiet > 14 days, re-queued |
| 22 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 23 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 54 days ago; quiet > 14 days, re-queued |
| 24 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 182 days ago; quiet > 14 days, re-queued |
| 25 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 26 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 137 days ago; quiet > 14 days, re-queued |
| 27 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 503 days ago; quiet > 14 days, re-queued |
| 28 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 153 days ago; quiet > 14 days, re-queued |
| 30 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 31 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 174 days ago; quiet > 14 days, re-queued |
| 32 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 174 days ago; quiet > 14 days, re-queued |
| 33 | Tiara Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | LKI Realty | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 697 days ago; quiet > 14 days, re-queued |
| 36 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 58 days ago; quiet > 14 days, re-queued |
| 37 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 259 days ago; quiet > 14 days, re-queued |
| 38 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 216 days ago; quiet > 14 days, re-queued |
| 39 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 257 days ago; quiet > 14 days, re-queued |
| 42 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 236 days ago; quiet > 14 days, re-queued |
| 44 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 45 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 180 days ago; quiet > 14 days, re-queued |
| 46 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 446 days ago; quiet > 14 days, re-queued |
| 51 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 53 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 174 days ago; quiet > 14 days, re-queued |
| 56 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 154 days ago; quiet > 14 days, re-queued |
| 57 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 257 days ago; quiet > 14 days, re-queued |
| 58 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 168 days ago; quiet > 14 days, re-queued |
| 59 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 60 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 242 days ago; quiet > 14 days, re-queued |
| 62 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 412 days ago; quiet > 14 days, re-queued |
| 63 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 65 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 781 days ago; quiet > 14 days, re-queued |
| 66 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 70 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 71 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 504 days ago; quiet > 14 days, re-queued |
| 75 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 154 days ago; quiet > 14 days, re-queued |

