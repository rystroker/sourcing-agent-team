# New-lead intake audit, 2026-12-21 (systems engineer, data engineer, GTM Strategist lenses)

Asked by Ryan, 2026-12-21: "any time new leads are loaded, I need to be able to wake up in the morning, with each and every
one of them processed and run through all gates ... audit the process and fix this forever."

Read-only audit of run 2026-12-21. Numbers are measured from the run files unless marked "est.". Record matching was by
site code + builder + project, because no stage carries `market_id`; 2 of the 7 "no row anywhere" may be join misses.

## "Processed" (the test every morning)

Every loaded record is one of: Ready for approval · held with a final reason · waiting on a named owner or a cap, with a
clear-by date. Never "not run", "not checked yet", "not read back yet".

## Where records stand today

| Market Data records | Count |
|---|---|
| In the table | 8,361 |
| Reached the gate run | 873 |
| Dropped earlier with a label (lot band, stage, mostly permitted) | 7,136 |
| Attached to a builder already worked | 113 |
| Passed the prioritizer, never gated ("other project" 231, "stale filing" 1) | 232 |
| No row at any stage | 7 |

Of the 138 that passed the free gates, 37 carry a check that never ran (loan 22, address check 13, web 6, HubSpot read-back 3;
some miss more than one).

Keenan's 36 (2026-12-20): 14 held timely (final), 12 held address, 7 loan screen not run, 1 under 5 lots, 2 no gate row.
10 of the 12 "no location" have an address in the Market Data table.

## Leaks

| # | Leak | Size today | Where | Detected today |
|---|---|---|---|---|
| 1 | No load path: `market.csv` is rebuilt from the frozen 2026-12-20 workbook copy; a direct write would be diffed out | every future load | `scripts/market_data.py` write(), D-082 | no |
| 2 | Mid-day load waits a day: `--emit-sheet` runs only when today's sheet folder is missing | every mid-day load | data-refresh.md 4.2; `market_data.py` | no |
| 3 | Weekend / pre-6:02 load waits; Sunday refresh blocked (needs `rough-state.json`) | Fri evening to Mon | data-refresh.md 1; D-089 | partly |
| 4 | Each check picks its own list, before the gate run | 16 held; 22 loan checks unrun | `loan_screen_input.py`; `held_groups.py` source `auto` | no |
| 5 | Location read only by site code: a row with no site code never gets its own address | 40 held "no location" with an address on record (10 of the 36) | `gates.py` location lookup | no |
| 6 | 232 qualifying projects never gated | 232 | `gates.py` sheet_rows reads only consolidated rows | no |
| 7 | Blank-builder rows dropped with no reason | 2 (of 7 with no row) | `facts.py` extra_project_rows | no |
| 8 | No permanent id: every stage joins by name; 6 projects have two engine ids; Land ids merge parcels (2 rows cover 6) | all | gates, facts, lead_triage, pool, funnel | no |
| 9 | Checks are AI workers following prose; a skipped or short batch is invisible (4 Elementix projects researched, cap 100; 2 Verify leads and 65 parcel-owner rows not gathered) | daily | SKILL.md; `daily.js` is an unrun draft | prose flag only |
| 10 | Caps overflow silently; two web caps (20 and 50); no clear-by date | est. 800-lead load: 4 to 22 days on unlocks | `web_lookup.py`, `unlock_queue.py`, held research | no |
| 11 | Check-down signals never push (`health:elementix`, `web_queue`, `radar_web` are level "lead") | 19 due, 0 blocking | `publish-blockers.json`; `data_health.py` | chip only |
| 12 | A researched project is never re-queued, whatever the result | grows | `held_research_queue.done()` | no |
| 13 | Readers by tab name; `new-leads.csv` no longer emitted, readers use the 2026-12-18 copy or skip | 8 scripts | facts, lead_triage, gates, pull_workbook, others | no |
| 14 | Ledger records "Not a fit" for projects whose loan check never ran | 7 of the 36 | funnel sync | no |
| 15 | `window_rank.py` has no runbook step | daily | SKILL.md | no |

Pattern: 4 of the 6 incidents from 2026-12-11 to 2026-12-21 were an input or a step nothing watches.

## Revised build order (replaces the chunk order in plan.md; same D-091 scope plus leaks 1-3, 5-7)

| Order | Chunk | Closes leaks | Why here |
|---|---|---|---|
| 1 | Coverage count in `check_run.py`: in = gated + labelled + attached + held "not checked"; named lines for every remainder | makes all visible | measure first; every later chunk is proven by this number |
| 2 | One check list from the gate run; held research source fix; location read from the row; gate the 232; blank builder held with a reason; `window_rank` in the runbook | 4, 5, 6, 7, 15 | the stuck leads |
| 3 | Alert ladder with a push; cap overflow file with clear-by dates | 10, 11 | silence ends |
| 4 | Load path and a run that fires on any load, weekends included (proposal to Matt, Keenan, Trevor through the trunk) | 1, 2, 3 | "any time new leads are loaded" |
| 5 | `market_id` through every stage; check_run fails a name join; readers by record type | 8, 13 | permanence |
| 6 | Check status as Lead Ledger events; retries on every refresh; stale results re-queued | 12, 14 | history and retries |
| 7 | Checks as scripts the runbook calls, with a completion check per batch | 9 | no step depends on prose alone |

## Decisions for Ryan (through the main trunk, one at a time)

1. Paid-check caps when a load arrives (D-076): A keep · B new-load checks go first, ahead of old held research · C lift caps on load days. Pick B: fresh leads are the timely ones.
2. Contact unlock cap, 25 a day (Ryan, 2026-12-09): A keep, show "contact queued, clears by <date>" · B raise to 100 · C no cap. Pick A: the Rough takes about 25 new builders a week.
3. Runs after a load: A a load triggers the full chain any day · B weekdays plus Sunday only · C as today. Pick A: Ryan's words are "any time".
