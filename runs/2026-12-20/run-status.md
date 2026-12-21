# Run status, 2026-12-20 (second run)

APPS NOT PUBLISHED: check_run publish gate: standards (94 ledger events written before 5528dae) and lead_door (59 NL- leads); main trunk

This was a cloud run, fired by hand on Sunday night, unattended. It re-ran the day after main's fixes c677960 (card build crash) and 5528dae (registry ids for new-tab builders). It started 2026-12-20 23:54 EST and finished 2026-12-21 00:05:13 EST. Nothing was committed to main. The run was saved to branch claude/inspiring-volta-4wo0id, because Ryan interrupted mid-run and had not answered whether to push to main.

## Connectors
| Connector | Answered | Used for |
|---|---|---|
| HubSpot | yes | read only: tool_guidance, full pull queue (44 queries, Haiku worker; 42 returned, 2 too large), Scoreboard re-pull (Sonnet) |
| Google Sheets | yes | tab list only (no Keenan sheet read, D-082) |
| Elementix | yes | welcome; held research, 8 read-only calls |
| Gmail | yes | list_drafts only |
| Jev | yes | doctor ok |
| App databases | yes | run_queue lock taken; picks, triage, loan_requests, pick_releases, engage_checks read (unchanged since 03:18 UTC; nothing pending) |

## Steps
| Step | Result |
|---|---|
| Step zero (Jev doctor) | ok |
| Builder Prioritization (Sonnet) | done: 79 ranked, 60 next up; held research 4 projects |
| Scoreboard + calendar (Sonnet) | done: Capital Review this month 6, submissions 7, Deals 1 |
| leads, gates, funnel sync, pool, rough, load_picks, bad leads, master_leads | done: 0 slots filled, 0 left; 20 new qualified events (real ids); Massengill not loaded (allocated: past) |
| HubSpot pull queue | 7 of 8 pulls built; board FAILED (owners-0, touched-0 not run); company-match/known-4 not run |
| check_run | FAIL: publish gate BLOCKS (see audit) |
| Publish apps, rep pages, Lead gates page, rep dashboard push | not done |
| Ron's list, priorities, dashboard, Ryan's note | carried from the 03:20 UTC run, not rewritten (run interrupted) |
| Skip Tracing / Outreach Prep | on hold / call-sheet drafts only |
| HubSpot writes, emails, contact | none |

## Audit: why the apps did not publish
1. **standards: 94 events (BLOCKS).** At 03:20 UTC the earlier run wrote 94 'qualified' events to data/events/funnel.csv with fallback name keys, for example n:hat group, n:shaddock homes, n:sumeer homes and n:historymaker homes. b91fc73 put Keenan's new-tab projects into the gate engine before the registry knew those builders. 5528dae (04:51 UTC) added their real ids, and tonight's 20 new events use them. The ledger is append-only, though, so the 94 old rows stay, and check_run counts them as new against the 2026-12-18 baseline. To clear it, the main trunk can either map the name keys in rules/lifecycle.json or teach the check to accept events that were superseded by a real-id event. This run may not edit rules/ or scripts/.
2. **lead_door: 59 leads (BLOCKS).** This run skipped the Radar loader step (`scripts/load_approved.py`), so `runs/2026-12-20/radar-loaded.json` was never written. check_lead_door only accepts an NL- lead that the loader placed in Allocation (or a grandfathered one); with no file, it rejects all 59. The cause is not b91fc73: Friday's run (2026-12-18) had radar-loaded.json, and the check passed with the same 32 NL- rows on the Call List. Fix: run the loader before check_run. (Correction from Ryan, 2026-12-21; the first version of this file blamed b91fc73, and so does the earlier run's priorities.md.)
3. **pii_tracked: 1 file (BLOCKS, fixed at commit).** runs/2026-12-20/raw/my-projects/companies.json is a tracked file, and tonight's My Projects pull wrote 56 contact values into it. lib/pii.py --clean-staged turned them into tokens before the commit.
4. **Flags (do not block):** 2 Priority projects have no date: Giddens Homes, Scofield Farms Ph 2; and Evans Coghill, The Childers Subdivision. 5 views are behind the ledger (Lead gates page, 4 GTM tabs). They are rebuilt only by a publish.
5. **Board pull incomplete:** 2 queries (owners-0, touched-0) did not come back from the worker, so board-hubspot.json is from the 03:20 UTC run. check_run 'HubSpot fresh' would fail a publish on it too.
6. **Re-queue did not take:** Builder Prioritization keyed the overdue file on the wrong column, so Tier 2 is empty. The overdue builders are on the Scoreboard flags.

## Touches due and overdue (unchanged since 03:20 UTC; no activity logged over the weekend)
- Overdue 2+ bd, on the Scoreboard flags: Ben: NEW HOME INC LLC (8 bd), TruForge Homes (2). Mike: Ascot Homes (9), RiverWILD (9), Caruso Homes (6), BUILD RALEIGH (5), America Intownhomes (5).
- Pull-backs for Ron: Ascot, RiverWILD, Caruso (Mike); NEW HOME INC LLC (Ben). They wait on Ryan's Day 10 rule (D2).
