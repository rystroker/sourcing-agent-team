# Priorities, 2026-12-16 (Wednesday; unattended cloud run)

## Blocked / flagged

- **Update 05:58 ET (parent session):** Scoreboard rebuilt by the Scoreboard subagent (all pulls; CB1 callbacks property absent), calendar pull built, `refresh_today.py` READY TO PUBLISH, live-app ledger check PASS; both apps published (GTM v155, Reps v206) and recorded in `data/publish-ledger.csv`. The overdue-2+ Loops are on the Scoreboard flags with the rep's name. The FAIL and APPS NOT PUBLISHED lines below are from before this update and no longer hold.

- **Worker checks (`checks.md`, after the rebuild):** 4 FAIL, the rest pass. (1) Scoreboard, 1: `scoreboard.md` / `scoreboard-data.json` not produced. (2) HubSpot fresh, 1: Scoreboard calendar not built. (3) Data health, 1: "HubSpot refresh failed: not pulled today: Scoreboard, Scoreboard calendar". (4) Priority dates, 1: a Priority project with no date (Keenan; a flag, does not block). All other Workers pass, including the Call List, The Rough, Leads, Pulls, One build and Ryan's private app in lock step. No retry could clear (1) to (3): they need the Scoreboard pull.
- **APPS NOT PUBLISHED:** `refresh_today.py` reads NOT READY TO PUBLISH. Two D-021 fixes are still due: the Scoreboard and Scoreboard calendar pulls (health:hubspot) and the live-app ledger check. Both apps are built on today's data in `launch/` (`app.html`, `gtm-app.html`); nothing was pushed to either URL. Rep pages and rep dashboards not updated. To finish: run the Scoreboard pull (`reference/scoreboard-queries.md`) and `pull_calendar.py`, then `refresh_today.py`, then publish both apps together.
- **Scoreboard not rebuilt today.** This session has no subagent tool, and the Scoreboard's ~60 hand-saved pulls (E, C, M, B, K, ARM sets) are not in the scripted pull queue. `conversion.md` per-rep cuts, `time-split.md` and the growth check read "not on record". The headline number comes from the scripted deals pull (`scoreboard-deals.json`, pulled 2026-12-16 10:37 UTC).
- **No subagents in this session** (the Agent tool was not offered): Builder Prioritization ran as scripts under the Strategist; no research subagents, no refute run, no dry run, no rule row today; no UX Lead gate.
- Connectors answered: HubSpot (every scripted pull: company-match, lead-hubspot, rough-activity, history, board, My Projects, scoreboard-deals; 30 queries, results saved by code), Google Drive (sheet metadata), app databases (triage, loan_requests, picks, pick_releases, engage_checks; read only). Elementix and Gmail not used. Jev doctor ok (jev-1.14.0); 4 typed decisions, 0 dry-run.
- **Keenan's sheet not re-pulled:** Drive shows it unchanged since 2026-12-14 20:54 UTC (same as yesterday's check). `data/sheet-2026-12-16/` is a carry-forward of the 2026-12-15 snapshot (itself carried from 2026-12-14); the cell edits of 2026-12-14 are still not re-pulled.
- **Loader defect, for the Signal Radar thread:** on a fresh day folder `load_approved.py` drops leads the Verify rule approved earlier whose builder is now worked (Giddens Homes, Veer Homes, Mangum Design-Build): its "kept" rule reads the same day's `radar-loaded.json`, which does not exist on the first run. Worked around without editing code: yesterday's `radar-loaded.json` copied in as the previous state and the 3 lead rows restored to today's `projects.csv` from the 2026-12-15 snapshot. Without it Giddens (Mike's slot 16) reads "not screened" and the Rough check fails. Treat those 3 rows as carried, not re-verified.
- **HubSpot match ran on the 2026-12-11 company export** (`data/hubspot/companies-2026-12-11.csv`; no newer export). 4 matches below the gate stay flagged on the Clean-up list (Impression Homes, Brandywine Homes Inc, CW Audubon Two LLC, Victory Builders of America; Ron item 11). `phones.csv`, `decisions-hubspot-land.csv`, `loan-clarity.csv` and 108 loan screens are carried from 2026-12-15.
- **Mike Lipman: 6 Loops overdue 2+ business days**, 3 of them past Day 10 (Ascot Homes, Caruso Homes, RiverWILD). Table below. For the Scoreboard flags with Mike's name.
- **Ben Conte: 2 Loops overdue 2+ business days** (NEW HOME INC LLC, now past Day 10; TRIPLE A HOMES INC). For the Scoreboard flags with Ben's name.
- **Not started:** Ben 6 builders with no logged attempt (Arthur Rutenberg, Evans Coghill, Niblock, Family Building, Mangum, Raleigh Custom); Mike 3 (SSC, Four Corners of Charlotte, Scott Lee Homes). Not late by rule (Day 1 = first logged attempt), but Niblock has sat since 2026-12-01 and SSC since 2026-12-07.
- **19 open Rough slots, 0 refill suggestions** (Mike 9, Ben 10). Nothing is waiting in the Pool: 47 approved leads, 27 already on Allocation (all picked), 4 wait on HubSpot records, 15 stay on the Radar (web presence), 1 needs a contact. No released pick waiting to load; no release or Rough-size request open.
- HubSpot creates planned, not written (`release_creates.py --plan`): ready 2 companies, 8 contacts, 22 Leads, 5 owner sets, 3 Lead owner sets; held 2 companies, 2 contacts; 6 Leads blocked. This unattended run never writes to HubSpot.
- Not run today: 2 Radar web lookups (Hayden Marshburn Custom Homes LLC, AISLA LLC; listed under BEFORE YOU PUBLISH as a lead-level item, which does not block under D-039); Verify facts for 2 leads (CLEAR CONSTRUCTION GROUP, LAMCO CUSTOM BUILDERS); 46 parcel-owner reads. Queued in `runs/2026-12-16/` for the next run. Contact unlock queue: 0. Priority loan re-check queue: 0.
- `engagement-rate` did not build (needs the Scoreboard's engagement pulls); the tab shows the last good day.
- Gate engine (shadow): 28 diffs, 0 unexplained (`gates-diff.csv`).
- Evans Coghill Homes · The Childers Subdivision and CMC Enterprises · Highland Crossing replat no 1 read "no longer on the sheet" against yesterday's candidates (`master-events.csv`). Both builders are in a Rough (Ben, Mike). Keenan.
- Callbacks not measurable (callback property absent on COMPANY; Ron item 3).
- Outreach Prep paused (`rules/workers.json`): no briefs, no Gmail drafts. Skip Tracing on hold.
- Usage: 649,167 fresh tokens for the session at the time `usage.md` was written (`scripts/session_usage.py`); no subagent rows.
- Hard rules kept: nobody contacted; nothing sent; no HubSpot or Google write; nothing in `rules/`, `scripts/` or CLAUDE.md changed; app databases read only; no commit or push by this session. Files changed outside the run folder, all by scripts: `data/events/funnel.csv`, `data/decisions-cache.json`, `data/open-items.csv`, `data/registry/hubspot-lookup.csv`, `data/sheet-2026-12-16/`.

## Strategist pass on today's Call List

- **78 ranked, 41 next up, master ranking 373 (119 inside the recency window).** Same sheet as yesterday; the ranked count moved 82 to 78 as builders moved to My Engaged and two lead rows left.
- **The constraint moved overnight: it is now supply into the Rough.** 19 of 50 slots are open and the refill suggests nobody, because the approved leads sit behind the HubSpot gate (D-035) and the web-presence hold (D-020, "b" on 2026-12-15). Yesterday the constraint was follow-up calls; that one is still open too.
- Rows I expect Ryan to dispute: Evans Coghill (in Ben's Rough, lead project now off the sheet, no attempt logged); Giddens / Veer / Mangum (kept in the Pool by a workaround, above).
- Nothing I would change in the rules today. No rule row, so no dry run and no full panel (skipped: no rule change).

## Ryan's note

**Mike got a Project submission yesterday (Kinger_Alderwood_CLT, 54 lots, $24.5M). 19 Rough slots are open and nothing can fill them until the HubSpot creates run.**

- **Scoreboard:** **4 Projects to Capital Review in December** (unchanged). **5 Project submissions in December** (was 4): Kinger_Alderwood_CLT entered New Submission 2026-12-15, owner Mike. 3 deals sit in Capital Review today (Farrell, Banner/CenterPark, HDI_VCI_KNX).
- **Newly engaged, Dec 14 to 15:** Ben: Robuck Homes (connected call + reply), Skyline (2 connected calls). Mike: Kinger (inbound call, replies, then the submission), Exeter (reply).
- **Mike:** Rough 16 of 25. Ascot, Caruso, RiverWILD past Day 10 (still not pulled back). BUILD RALEIGH, America Intownhomes, South Creek 2 to 3 bd late. 1 logged call yesterday (Giddens); 5 on Dec 14.
- **Ben:** Rough 15 of 25. NEW HOME INC now past Day 10 (6 bd late). TRIPLE A 4 bd late. 11 logged calls yesterday (first since Dec 11), Hopper started.
- **Apps not published:** both are built on today's data; the Scoreboard pull is the one step missing. Chasing late Loops is yours, not mine.

| Rep | Rough | Overdue 2+ bd | Past Day 10 | Not started | Calls / emails out, logged Dec 15 (builders dealt to a Rough) |
|---|---|---|---|---|---|
| Ben Conte | 15 of 25 | 2 | 1 | 6 | 11 / 8 |
| Mike Lipman | 16 of 25 | 6 | 3 | 3 | 1 / 3 |

Source: `rough-state.json` 2026-12-16; HubSpot `rough-activity` pull 2026-12-16 10:37 UTC (queries in `raw/pulls-queue.json`). Deals: `SELECT ... FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-01-01'` and `... AND hs_is_closed = 'false'`.

**Decisions, in order:**
1. **Open the Pool: run the HubSpot creates (22 Leads, 8 contacts, 2 companies ready).** A: a writing session runs `release_creates` today, owner blank (my pick: 19 slots are idle; D-035 makes HubSpot the gate; ground rule 2 allows the create). B: wait for Ron's Friday batch. C: hold. Would change my mind: Ron item 17 (owner optional on create) still refuses blank-owner creates.
2. **Expired Loops: pull back Ascot, Caruso, RiverWILD (Mike) and NEW HOME INC (Ben).** A: pull all 4 back today (my pick: the clock ran out 1 to 2 days ago and the slots are needed; Ron items 36 to 38, 42). B: 2 more days. Would change my mind: the rep says the calls happened and were not logged.
3. **Kinger owner.** The company is Ben's (20360324871); the submission and every Dec 9 to 15 touch are Mike's. A: company owner to Mike (my pick: deal owner = company owner, and Kinger responded to Mike; D-028, your yes needed). B: deal owner to Ben. C: leave. Would change my mind: Ben has a live thread with Kinger this year.

Also waiting, no decision needed today: Robuck Homes owner is blank and it engaged with Ben yesterday (Ron item 44, your yes); 2 web lookups and 1 contact lookup roll to the next run.

Reviews: expert panel one-liners below; the UX Lead gate did not run (no subagent tool); nothing here is a rep-facing page.

**Panel on decisions 1 to 3 (evidence first: `research/FINDINGS.md` not re-read today; each line says so where it matters).**
- Builder CFO: no data on record on these builders' loans beyond the carried screens; no objection.
- Regional investment banker: agrees with 1; idle slots cost more than a blank-owner record.
- Builder CEO: on 2, a builder who never got the Day 5 call will not notice a pull-back; agrees.
- Municipal filings officer: flags that the sheet is a 2026-12-14 snapshot; no objection to 1 to 3.
- Land developer: no data on record for these rows.
- Sales manager: on 3, settle the owner before Kinger gets a second voice; agrees with A.
- Systems engineer: on 1, one writer and a read-back per create (release runbook step 4); the loader's same-day "previous state" is a defect, fix at the source.

## Touches due and overdue

From `rough-loop-touches.csv` (built from `rough-state.json` 2026-12-16, which reads the HubSpot `rough-activity` pull of 2026-12-16 10:37 UTC; activity through 2026-12-15). A missing log counts as not done. The Day 3 CEO reply is off (live=false) and never due. Today's due touches cannot be logged yet at 5:40 am ET; the "Due Dec 15" column answers whether yesterday's due touch was logged.

### Overdue (Loop arm)

| Rep | Builder | Loop day | Steps late | Max bd late | Past Day 10 |
|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | 11 | Day 5 call 6 bd, Day 6 Email 2 5 bd, Day 8 call 3 bd, Day 10 Email 3 1 bd | 6 | yes |
| Ben Conte | TRIPLE A HOMES INC | 9 | Day 5 call 4 bd, Day 6 Email 2 3 bd, Day 8 call 1 bd | 4 | no |
| Michael Lipman | RiverWILD | 12 | Day 5 call 7 bd, Day 8 call 4 bd, Day 10 Email 3 2 bd | 7 | yes |
| Michael Lipman | Ascot Homes | 12 | Day 6 Email 2 6 bd, Day 8 call 4 bd, Day 10 Email 3 2 bd | 6 | yes |
| Michael Lipman | Caruso Homes | 12 | Day 8 call 4 bd, Day 10 Email 3 2 bd | 4 | yes |
| Michael Lipman | BUILD RALEIGH, LLC | 8 | Day 5 call 3 bd, Day 6 Email 2 2 bd | 3 | no |
| Michael Lipman | America Intownhomes | 8 | Day 5 call 3 bd, Day 6 Email 2 2 bd | 3 | no |
| Michael Lipman | South Creek Construction | 7 | Day 5 call 2 bd, Day 6 Email 2 1 bd | 2 | no |

### Due today (2026-12-16)

| Rep | Builder | Due today |
|---|---|---|
| Ben Conte | TruForge Homes | Day 8 follow-up call (on pace: 3 calls, 2 emails) |
| Michael Lipman | BUILD RALEIGH, LLC | Day 8 follow-up call (and 2 late steps) |
| Michael Lipman | America Intownhomes | Day 8 follow-up call (and 2 late steps) |
| Ben Conte | Arthur Rutenberg, Evans Coghill, Niblock, Mangum Design-Build | Day 1 call + Email 1 (not started; not late by rule) |
| Michael Lipman | Four Corners of Charlotte, Scott Lee Homes | Day 1 call + Email 1 (not started; not late by rule) |

### Was the touch due 2026-12-15 logged?

| Rep | Builder | Due Dec 15 | Logged |
|---|---|---|---|
| Ben Conte | Hopper Communities | Day 1 call + Email 1 | yes (3 calls, 1 email) |
| Ben Conte | NEW HOME INC LLC | Day 10 Email 3 | no |
| Ben Conte | TRIPLE A HOMES INC | Day 8 follow-up call | no |
| Michael Lipman | South Creek Construction | Day 6 Email 2 | no |

Control arm (own cadence, nothing due by rule): Ben: Impression Homes, Cross Custom Homes, Veer Homes (all first touched Dec 15), Partners in Building, Precision Custom Homes; not started: Family Building, Raleigh Custom. Mike: Giddens Homes (first touched Dec 15), SHAIL, Speight Built, Massengill, Newmark, TL Hardin; not started: SSC.

Overdue 2+ business days, for the Scoreboard flags: **Ben Conte:** NEW HOME INC LLC (6), TRIPLE A HOMES INC (4). **Michael Lipman:** RiverWILD (7), Ascot Homes (6), Caruso Homes (4), BUILD RALEIGH (3), America Intownhomes (3), South Creek Construction (2). Loop-clock pull-backs are on Ron's list (items 36 to 38, 42).

## Status blocks (`scripts/strategist_status.py --section all`)

See `dashboard.md` for the pasted blocks (blocked, moved, next touch, approvals, ranking logic, closed loop). Overdue from the Scoreboard cadence table: not available (no `scoreboard-data.json` today).

## Per specialist: do differently tomorrow

- **Builder Prioritization:** run `load_approved.py` only after `lead_triage.py` and `verify_queue.py --verdicts`; refresh `data/hubspot/companies-<date>.csv` (last export 2026-12-11); re-pull `phones.csv`. Touch-due list to pass as `--requeue`: none until Ryan decides the pull-backs.
- **Scoreboard:** full pull first thing; add Kinger_Alderwood_CLT to December's submissions; flag the 8 Loops overdue 2+ bd with the rep's name.
- **Skip Tracing:** on hold.
- **Outreach Prep:** paused.
- **User Experience Lead:** nothing today.
