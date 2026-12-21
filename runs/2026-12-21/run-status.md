# Run status, 2026-12-21

APPS PUBLISHED: GTM v198 / Reps v248 (data/publish-ledger.csv)

This was a cloud run from the GitHub checkout, unattended (weekday routine, Monday 2026-12-21); nobody was asked anything.
Started 2026-12-21 05:34:27 EST. Finished 2026-12-21 05:55:26 EST.

## Connectors
| Connector | Answered | Used for |
|---|---|---|
| HubSpot | yes | read-only: tool_guidance; pull queue (rough-activity, lead-hubspot, history, board, My Projects incl. deals, engagement-rate, scoreboard-deals: 28 queries, Haiku workers); Scoreboard pulls (Sonnet subagent); calendar wins |
| Google Sheets | yes | metadata only (tab list); no Keenan sheet read (D-082) |
| Elementix | yes | welcome; held research, 4 projects read-only (Sonnet worker); no paid unlock |
| Gmail | yes | list_drafts only; nothing written or sent |
| Jev (TypeSafe) | yes | doctor ok |
| App databases | yes | read run_queue, triage, loan_requests, picks, pick_releases (GTM), engage_checks (Sourcing); all unchanged since Dec 20; run_queue lock taken and released |

## Steps
| Step | Result |
|---|---|
| 1. Read CLAUDE.md, README, TASKS, Strategist file, ryan-principles | done |
| 2. Connector checks | done; all answered |
| 3. Step zero (Jev doctor) | ok |
| 3. Run queue | TAKE (daily:2026-12-21) |
| 3. Builder Prioritization (Sonnet) | done: 79 ranked, 60 next up, 0 new filings (Market Data 0 change rows) |
| 3. Scoreboard + calendar (Sonnet) | done; overdue flags filled by the Strategist from today's rough-state |
| 3. Pulls, gates, held research, funnel, pool, Rough, load_picks, bad leads | done; 0 left / 0 filled; Massengill not loaded (allocated: past) |
| 3. Skip Tracing / Outreach Prep | not run: on hold / scope is call-sheet drafts only (built with the call sheets) |
| 3. refresh_today / check_run | READY; publish gate: nothing blocks (flags: Priority dates 2, Lead door 59, One build 1) |
| 3. Publish apps | Reps v248 / GTM v198 (first publish v247/v197, republished after the note so GTM matches its sources); Lead gates v49 |
| 3. Rep pages / rep dashboard push | old call-sheet links are pointer pages (not republished); no per-rep dashboard live (not pushed) |
| 3. Elementix re-checks (19, held, non-blocking) | not run |
| 3. HubSpot creates | none written (hard rule) |
| 4. Hard rules | kept: no contact, no send, no HubSpot/Google write, no rules/ edit, no allocation beyond Ryan's releases |
| 5. Follow-ups | priorities.md "Touches due and overdue"; 8 Loops 2+ bd late on the Scoreboard flags (Mike 6, Ben 2); 7 pull-backs on Ron's list (36-38, 42, 48-50) |
| 6. This file | done |
| 7. Commit and push | 'Daily run 2026-12-21 (cloud)' |

## Blocked or flagged, and why
- make_launch_sheets.py needed dryruns/window-ranking/ (scripts/window_rank.py), which no runbook step writes; ran it by hand. Main trunk: add the step.
- check_run flags (not blocking): Priority dates (Giddens · Scofield Farms Ph 2; Evans Coghill · Childers), Lead door (59 NL- leads, D-087 vs the check), One build (gtm-app differs on every re-check; same on Dec 18 and Dec 20).
- 19 Elementix re-checks due; 2 Verify leads and 65 parcel-owner rows not gathered.
