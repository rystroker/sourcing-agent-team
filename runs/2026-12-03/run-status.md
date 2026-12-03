# Run status, 2026-12-03 (scheduled daily run; cloud)

This was a cloud run from the GitHub checkout, unattended; nobody was asked anything.
Started 2026-12-03 06:03 EST. Finished 2026-12-03 06:13 EST.

## Connectors
| Connector | Answered | Used for |
|---|---|---|
| HubSpot | yes | read-only queries (Call List phones, Scoreboard, the Rough ARM pulls, the daily history pull) |
| Google Sheets | yes | read-only: grid sizes of Keenan's sheet (7,869 and 1,494 rows) and the "just new project leads" tab (23 leads). The Projects and Builders tabs were not re-pulled |
| Elementix | yes | welcome check; entity-name loan checks for the new-lead builders |
| Gmail | yes | list of drafts; 7 unsent first-email drafts created with no recipient (ids in email-drafts.md); one draft the specialist created for a held builder was deleted by it |
| Jev (TypeSafe) | yes | doctor ok, jev-1.14.0 |

## Steps
| Step | Result |
|---|---|
| 1. Read CLAUDE.md, README, TASKS, the Strategist's agent file, ryan-principles | done (principles: every entry from 2026-12-01 on in full, headings before that) |
| 2. Connector checks | done, all four answered |
| 3. Step zero (Jev doctor) | done, ok |
| 3. Builder Prioritization (Sonnet) | done: 70 ranked, 32 builders in a call window, master ranking 367; new-leads tab live; sheet snapshot and HubSpot exports are copies of earlier days |
| 3. Scoreboard (Sonnet) | done in one pass. Headline: 1 Project to Capital Review in December so far; some history sets carried from 2026-12-02 |
| 3. Skip Tracing | not run: on hold (Ryan, 2026-11-27) |
| 3. rough.py (standing approval, Ryan 2026-12-01) | run twice. First run placed two held names (SSC LLC, Deep Roots Group LLC); the Worker check failed; re-run after the board rebuilt the held-name list. Final: 6 slots filled, JR Homes left as engaged; Ben 13 of 15, Mike 13 of 15 |
| 3. Daily history pull | done: 3 of 3 queries, builder-history.csv 709 rows |
| 3. window_rank.py (input the board needs), allocation board, call sheets, check_picks, briefs | done: picks and call sheets aligned (13 and 13); 26 briefs, 2 moved to briefs/held/ |
| 3. Outreach Prep (Sonnet) | done: 7 unsent first-email drafts; 4 new builders not drafted (2 held, 2 for doubt) |
| 3. Worker checks (check_run.py, full mode) | first run: 3 pass, 3 FAIL on the two held names (plus the note not yet written); after one retry: 7 of 7 pass |
| 3. Republish the rep pages | done: 3 pages, no force (rep-pages.md) |
| 3. rep_dashboard_feed, time_split, merge_decisions, strategist_status, strategist_usage | done |
| 3. strategist_conversion | failed once on an empty reply-rate-by-touches.json written by the Scoreboard step; the empty file was renamed (kept as .empty.json) and the script re-run; conversion.md written without the by-touches table |
| 3. Rep dashboard database push | skipped: no per-rep dashboard is published |
| 3. Research subagents, refute.py, rule dry runs | not run: no new rule row on the dashboard |
| 3. Ron's list, conversion read, dashboard, Ryan's note | done |
| 4. Hard rules | kept: nobody contacted; nothing sent; no write to HubSpot or any Google file; nothing in rules/, scripts/ or CLAUDE.md changed; the only allocation is the refill under Ryan's standing approval. Three existing rep pages were republished to their own links, as the /daily skill directs |
| 5. Follow-ups | done: priorities.md "Touches due and overdue"; rough-loop-touches.csv. 15 builders two days late on the day-1 call (Ben Conte 7, Mike Lipman 8), all on the Scoreboard flags; no pull-backs |
| 6. This file | done |
| 7. Commit and push to main | done (interim commits were pushed during the run because the repository's Stop hook asks for it) |

## Blocked, and why
- 15 Rough builders are two or more days late on the Loop day-1 call (Ben 7, Mike 8).
- SSC LLC and Deep Roots Group LLC are held as bare LLC names, so 6 of Ryan's expected 9 new-lead builders filled a slot; 4 Rough slots stay open.
- Keenan's Projects and Builders tabs were not re-pulled (copies of 2026-12-02); HubSpot exports for the Call List are copies of 2026-11-30.
- Three new Rough builders have no HubSpot company (TruForge, Level Up, DIO); nothing was written to HubSpot.
- Weaver Homes has three HubSpot ids; callbacks and the cadence arm cannot be measured (properties do not exist).
- Full list: priorities.md, Blocked / flagged.

## Written outside runs/2026-12-03/
- data/sheet-2026-12-03/ (snapshot copy and the live new-leads tab), data/hubspot/*-2026-12-03.*, data/decisions-cache.json, .claude/agent-memory/scoreboard/ (last-run.md, queries-that-worked.md).
