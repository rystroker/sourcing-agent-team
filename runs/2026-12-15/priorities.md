# Priorities, 2026-12-15 (Tuesday; unattended cloud run)

## Blocked / flagged

- **Worker checks: 41 of 44 pass after one retry; publish gate BLOCKS** (`checks.md`). Still failing: (1) Scoreboard, 2: the page's Needs attention kinds `stuck_deal` and `no_next_step` (added on main 2026-12-14) are not in `check_run.py`'s known list; the items carry owner, action and source, so the check looks out of date, not the output. (2) Standards, 8: funnel.py --sync wrote 'placed' events with outcome 'Needs HubSpot' (the D-035 HubSpot gate, new today), which rules/lifecycle.json does not list. Writer and rules disagree. (3) Priority dates, 1: Evans Coghill Homes · The Childers Subdivision has no date (Keenan; a flag, does not block). Fixed on retry: Funnel log (rough_log.py), note and dashboard (written), one build (make_app re-run). (1) and (2) go to the Agent Architecture thread; check_run.py and rules/ not edited.
- **APPS NOT PUBLISHED:** the publish gate blocks on (1) and (2) above. Reps and GTM apps built in `launch/` but not pushed to their URLs. Rep pages and rep dashboards not updated.
- Connectors: HubSpot, Google Sheets, Google Drive, Elementix, Gmail (list_drafts only) and the app databases all answered. Jev doctor ok (jev-1.14.0).
- **Mike Lipman: 3 Loops past Day 10 with steps missing** (Ascot Homes, Caruso Homes, RiverWILD) and 2 more 2 bd late (BUILD RALEIGH, America Intownhomes). On the Scoreboard's flags with Mike's name. Pull-backs on Ron's list (items 36 to 38).
- **Ben Conte: 3 Loops overdue 2+ bd:** NEW HOME INC LLC (Day 5 call 5 bd), TRIPLE A HOMES INC (Day 5 call 3 bd), TruForge Homes (Day 5 call 2 bd). On the Scoreboard's flags. Ben logged 0 calls yesterday; last logged call 2026-12-11.
- Mike's WEAVER HOMES, DURHAM BUILDING CO LLC and Baker Residential left the Rough today (Control window closed). Ron items 39 to 41.
- Refill suggestions wait for Ryan on the Pool: Mike 2 (MX4, LEMA Properties), Ben 2 (LAMCO CUSTOM BUILDERS, CLEAR CONSTRUCTION GROUP). No released pick waiting to load.
- HubSpot creates planned, not written (`release_creates.py --plan`): 1 company, 4 contacts, 23 Leads, 5 owner sets ready; 2 companies, 2 contacts held; 5 Leads blocked. This unattended run never writes to HubSpot.
- Elementix: 5 Priority re-checks (unsure, daily), 0 new loans, no drops; queue empty.
- Keenan's sheet re-pulled today (snapshot `data/sheet-2026-12-15/`). 20 project builders missing from the Builders tab.
- Callbacks not measurable (callback property absent on COMPANY; Ron item 3).
- Outreach Prep paused (rules/workers.json): no briefs, no Gmail drafts. Skip Tracing on hold.
- The forked Strategist hit its 60-turn cap after the Call List and the pulls; the parent session finished the run. No research subagents, no dry run, no rule row today.
- Hard rules kept: nobody contacted; nothing sent; no HubSpot or Google write; nothing in rules/, scripts/ or CLAUDE.md changed; app databases read only.

## Strategist pass on today's Call List

- **82 ranked, 41 next up, master ranking 377 (123 inside the recency window).** Sheet re-pulled today; 3 projects left the sheet, 0 new builders on the ranked list.
- **Supply is not the constraint; logged follow-up calls are.** Rough share is 33% (Mike) and 34% (Ben) vs the 55% target (`time-split.md`, Dec 8 to 14). Nothing I would change in the rules today.
- Rows I expect Ryan to dispute: Evans Coghill (Priority, no date on The Childers Subdivision).

## Ryan's note

**Mike's 3 oldest Loops ran out yesterday with the Day 8 calls never logged. Pull them back today.**

- **Mike:** Ascot, Caruso, RiverWILD past Day 10 (2 to 3 of 6 steps). Weaver, Durham Building, Baker left today (Control window closed). Rough 17 of 25. 9 calls vs 72 emails this month.
- **Ben:** NEW HOME INC (5 bd), TRIPLE A (3 bd), TruForge (2 bd) late on the Day 5 call. 0 calls yesterday. Rough 17 of 25. 18 calls vs 52 emails this month.
- **Scoreboard:** **4 Projects to Capital Review in December** (unchanged; D1/D3). Only HDI_VCI_KNX still sits in Capital Review. 1 Deal (NovaCasa, HOLD). Engagement rate 21.0% (164 of 782; goal 33%).
- **Apps not published today:** two checks disagree with code shipped yesterday (Scoreboard item kinds; 'Needs HubSpot' outcome). For the Agent Architecture thread.

| Rep | Rough | Overdue 2+ bd | Past clock | Calls / emails MTD |
|---|---|---|---|---|
| Ben Conte | 17 of 25 | 3 | 0 | 18 / 52 |
| Mike Lipman | 17 of 25 | 5 | 3 | 9 / 72 |

**Decisions, in order:**
1. **Mike's 3 expired Loops.** A: pull Ascot, Caruso, RiverWILD back to the Pool today (my pick: the clock ran out; Ron items 36 to 38). B: 2 more days. Would change my mind: Mike says the calls happened and weren't logged.
2. **Refill suggestions.** A: release Ben's 2 (LAMCO, CLEAR CONSTRUCTION) (my pick). B: release all 4. C: hold Mike's 2 until his late Loops are worked.
3. **HubSpot creates (23 Leads, 4 contacts ready).** A: a writing session runs release_creates once Ron makes the owner optional (item 17) (my pick). B: wait for Friday.

## Touches due and overdue

From `rough-loop-touches.csv` (rough-state.json 2026-12-15 + HubSpot rough-activity pulled 2026-12-15; plays per Loop day). A missing log counts as not done. The Day 3 CEO reply is off (live=false) and never due.

### Overdue

| Rep | Builder | Steps late | Max bd late |
|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | Day 5 follow-up call 5 bd late, Day 6 Email 2 4 bd late, Day 8 follow-up call 2 bd late | 5 |
| Ben Conte | TRIPLE A HOMES INC | Day 5 follow-up call 3 bd late, Day 6 Email 2 2 bd late | 3 |
| Ben Conte | TruForge Homes | Day 5 follow-up call 2 bd late, Day 6 Email 2 1 bd late | 2 |
| Michael Lipman | RiverWILD | Day 5 follow-up call 6 bd late, Day 8 follow-up call 3 bd late, Day 10 Email 3 1 bd late | 6 |
| Michael Lipman | Ascot Homes | Day 6 Email 2 5 bd late, Day 8 follow-up call 3 bd late, Day 10 Email 3 1 bd late | 5 |
| Michael Lipman | Caruso Homes | Day 8 follow-up call 3 bd late, Day 10 Email 3 1 bd late | 3 |
| Michael Lipman | BUILD RALEIGH, LLC | Day 5 follow-up call 2 bd late, Day 6 Email 2 1 bd late | 2 |
| Michael Lipman | America Intownhomes | Day 5 follow-up call 2 bd late, Day 6 Email 2 1 bd late | 2 |
| Michael Lipman | South Creek Construction | Day 5 follow-up call 1 bd late | 1 |

### Due today (2026-12-15), not logged yet

| Rep | Builder | Step due |
|---|---|---|
| Michael Lipman | Newmark Homes | Day 6 Email 2 (not logged yet) |
| Michael Lipman | SSC | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Michael Lipman | South Creek Construction | Day 6 Email 2 (not logged yet) |
| Michael Lipman | TL Hardin Group | Day 6 Email 2 (not logged yet) |
| Michael Lipman | Giddens Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Michael Lipman | Four Corners of Charlotte | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Michael Lipman | Scott Lee Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Impression Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Arthur Rutenberg Homes franchise | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Cross Custom Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Hopper Communities | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Evans Coghill Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | TRIPLE A HOMES INC | Day 8 follow-up call (not logged yet) |
| Ben Conte | Family Building Company | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Niblock Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | NEW HOME INC LLC | Day 10 Email 3 (not logged yet) |
| Ben Conte | SKYLINE HOME BUILDERS | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Mangum Design-Build | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Raleigh Custom Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Robuck Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |
| Ben Conte | Veer Homes | Day 1 call (not logged yet), Day 1 Email 1 (not logged yet) |

### Pull-backs (Loop clock passed; on Ron's list)

| Rep | Builder | Why |
|---|---|---|
| Michael Lipman | Ascot Homes | Day 11, 2 of 6 live steps logged |
| Michael Lipman | Caruso Homes | Day 11, 3 of 6 live steps logged |
| Michael Lipman | RiverWILD | Day 11, 2 of 6 live steps logged |
| Michael Lipman | WEAVER HOMES | left the Rough today: Control window closed (10 bd) |
| Michael Lipman | DURHAM BUILDING CO LLC | left the Rough today: Control window closed (10 bd) |
| Michael Lipman | Baker Residential | left the Rough today: Control window closed (10 bd) |

### What moved since the previous run

Previous run: 2026-12-14.
- Michael Lipman: touches 79 -> 81, replies None -> None, new_builders 12 -> 12, engaged_entered 4 -> 5, submissions 2 -> 2, capital_review 2 -> 2
- Ben Conte: touches 70 -> 70, replies None -> None, new_builders 9 -> 9, engaged_entered 15 -> 15, submissions 2 -> 2, capital_review 2 -> 2
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-15; Michael Lipman: 57 builders touched, 0 meet 6 touches + 3 calls, 49 with no logged call; Ben Conte: 55 builders touched, 0 meet 6 touches + 3 calls, 43 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 96 builders (Michael Lipman: 48; Ben Conte: 48). Names in scoreboard.md, Cadence.

## For each specialist tomorrow

- Builder Prioritization: run `window_rank.py` before `make_launch_sheets.py`; ask Keenan for Evans Coghill's Childers date.
- Scoreboard: no change; callbacks stay a GAP until Ron item 3.
- Strategist (this run): keep the fork under its turn cap: run rough.py only after scoreboard-raw exists, and rough_log.py before check_run.
