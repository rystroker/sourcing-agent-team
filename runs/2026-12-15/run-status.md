APPS NOT PUBLISHED: the publish gate blocks (Scoreboard check vs the page's new item kinds; 8 'Needs HubSpot' funnel events not in rules/lifecycle.json). Built in runs/2026-12-15/launch/, not pushed.

# Run status, 2026-12-15 (scheduled daily run; cloud)

This was a cloud run from the GitHub checkout, unattended; nobody was asked anything.
Started 2026-12-15 05:33:51 EST. Finished 2026-12-15 05:48:23 EST.

Not committed (contact details stay out of git): runs/2026-12-15/hubspot-creates.json and any lead-contacts file.

## Connectors
| Connector | Answered | Used for |
|---|---|---|
| HubSpot | yes | read-only: tool_guidance; Call List, lead, Scoreboard, engagement-rate, calendar, Rough activity, history, board, My Projects pulls |
| Google Sheets | yes | read-only: Keenan's sheet (snapshot data/sheet-2026-12-15/) |
| Google Drive | yes | read-only: sheet metadata |
| Elementix | yes | 5 Priority re-checks (no new loans, no drops); no paid unlock |
| Gmail | yes | list_drafts only; nothing written or sent |
| Jev (TypeSafe) | yes | doctor ok, jev-1.14.0 |
| App databases | yes | read only: triage, loan_requests, engage_checks, picks, pick_releases |

## Steps
| Step | Result |
|---|---|
| 1. Read CLAUDE.md, README, TASKS, Strategist file, ryan-principles | done (forked Strategist) |
| 2. Connector checks | done; all answered |
| 3. Step zero (Jev doctor) | ok |
| 3. Radar approvals, leads, unlock queue, lead triage, Verify | done by the forked Strategist |
| 3. Builder Prioritization | done: 82 ranked, 41 next up, master ranking 377 |
| 3. Scoreboard | pulls done by the fork; build, notes and render by the parent: 4 Projects to Capital Review in December |
| 3. Skip Tracing / Outreach Prep | not run: on hold / paused |
| 3. rough.py (re-run after scoreboard-raw existed), rough_log, funnel --sync, progress_log | done; no slot filled; Mike 17/25 (3 Control exits), Ben 17/25 |
| 3. Pulls history, board, My Projects (Haiku worker + 1 query) | done, built and schema-checked |
| 3. Board, call sheets, check_picks, Elementix refresh | done; picks and call sheets aligned; 5 re-checks, queue empty |
| 3. Calendar, engagement rate, data health, scoreboard/flow pages, rep feed, time split | done |
| 3. HubSpot creates | plan only; not written |
| 3. Worker checks | 41 of 44 pass after one retry; gate blocks |
| 3. Publish apps | NOT done: gate blocks |
| 3. Ron's list, conversion, dashboard, Ryan's note, gtm-decisions.json, usage | done |
| 4. Hard rules | kept |
| 5. Follow-ups | done: priorities.md "Touches due and overdue", rough-loop-touches.csv; overdue 2+ bd on the Scoreboard flags; 6 pull-backs on Ron's list |
| 6. This file | done |
| 7. Commit and push | see commit 'Daily run 2026-12-15 (cloud)' |

## Blocked, and why
- The forked Strategist stopped at its 60-turn cap after the Call List and pulls; the parent session finished the remaining steps.
- Publish gate: two checks disagree with code shipped on main 2026-12-14/15 (not edited during the run).
- Evans Coghill Homes · The Childers Subdivision: Priority project with no date (Keenan).
