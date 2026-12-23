# Run status, 2026-12-23

APPS NOT PUBLISHED: GTM live page is 15.2 MB, over the read limit; the D-021 live check could not run (version matches ledger v217); both or neither

This was a cloud run from the GitHub checkout, unattended (weekday routine, Wednesday 2026-12-23); nobody was asked anything.
Started 2026-12-23 05:34:19 EST. Finished 2026-12-23 05:54 EST.

## Connectors
| Connector | Answered | Used for |
|---|---|---|
| HubSpot | yes | read-only: tool_guidance; pull queue (lead-hubspot, board, rough-activity, history, My Projects, company-match, engagement-rate; Haiku workers); Scoreboard pulls + calendar (Sonnet subagent) |
| Google Sheets | yes | metadata only (tab list); no Keenan sheet read (D-082) |
| Elementix | yes | welcome; Builder Prioritization reads and held research; 1 paid contact unlock (GFO Home officer; ledger) |
| Gmail | yes | list_drafts only; nothing written or sent |
| Jev (TypeSafe) | yes | doctor ok |
| App databases | yes | read run_queue, triage, loan_requests, picks, pick_releases, releases (GTM), engage_checks (Sourcing); run_queue lock taken and released; nothing else written |

## Steps
| Step | Result |
|---|---|
| 1. Read CLAUDE.md, README, TASKS, Strategist file, ryan-principles | done |
| 2. Connector checks | done; all answered |
| 3. Step zero (Jev doctor) | ok |
| 3. Run queue | TAKE (daily:2026-12-23) |
| 3. Market Data + emit-sheet | 0 change rows (no new filings) |
| 3. Builder Prioritization (Sonnet) | done: 85 ranked (56 in window), 62 next up, 0 new filings; gates 0 unexplained diffs |
| 3. Scoreboard + calendar + engagement rate (Sonnet) | done: Capital Review this month 6; Deals 1; engagement rate 21.0% |
| 3. Funnel, pool, Rough, load_picks, bad leads | done; 0 filled; Adeo Homes engaged (Ben); 6 Bad leads out (2 new); Massengill not loaded (allocated: past) |
| 3. Contact unlocks | 1 bought (GFO Home): phones found, emails risky (bad email) |
| 3. Coverage | 872 in = 37 ready + 818 held + 14 waiting + 3 not run (amber); no alert |
| 3. Skip Tracing / Outreach Prep | not run: on hold / scope is call-sheet drafts only (built with the call sheets) |
| 3. refresh_today / check_run | NOT READY: GTM live check cannot run (page over read limit); company-match pull not built; check_run: flags only |
| 3. Publish apps | not published (see first line) |
| 3. Rep dashboard push | no per-rep dashboard live (not pushed) |
| 3. Elementix re-checks (22, held, non-blocking) | not run |
| 3. HubSpot creates | none written (hard rule) |
| 4. Hard rules | kept: no contact, no send, no HubSpot/Google write, no rules/ edit, no allocation beyond Ryan's releases |
| 5. Follow-ups | priorities.md "Touches due and overdue"; 10 Loops 2+ bd late on the Scoreboard flags (Mike 7, Ben 3); 8 pull-backs on Ron's list (36-38, 42, 48-51) |
| 6. This file | done |
| 7. Commit and push | 'Daily run 2026-12-23 (cloud)' |

## Blocked or flagged, and why
- Apps not published: GTM live page 15.2 MB exceeds the 11 MB read limit, so publish_ledger --check cannot run (D-021); served version 1797972405-fc13 = ledger v217. Needs a main-trunk fix or Ryan's ack.
- Company-match pull not built: pull_queue --harvest does not follow the "...has been saved to" note of the large names result.
- rough.py re-adds pending Bad leads on each rebuild; bad_leads.py --remove run twice.
- Two pulls planned concurrently (Builder Prioritization and Scoreboard) overwrote raw/pulls-queue.json once; both pulls rebuilt fine.
- 22 Elementix re-checks due and 1 web lookup queued, not run.
