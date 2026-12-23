# Job 1 fix plan, ranked (Builder Prioritization and Processing; 2026-12-23)

Job 1 (Ryan, 2026-12-22): "a seamless process that takes new raw leads, delivers them through all gates, every time …
a process that the sales manger never has to fix - all leads that pass through the gates end up in the Alocation pool."
Ranked by the leads and failures each fix removes, from the deep audit (`deep-audit-part2-2026-12-22.md`, 34 failures,
root causes RC1–RC9). Nothing here is built unless marked. Each fix is rehearsed on a worktree before merge (D-091 rule 6)
and is checked by `scripts/process_audit.py`.

## Already done (for the record)

| Fix | Root cause | State |
|---|---|---|
| Refresh pushes: each git command alone; sensitive-data push gate dropped for now (D-106; OI-24 to add it back) | RC1 | merged 12-22 4:22 PM ET. First refresh push since 6:55 AM on 12-22 landed 12-23 7:37 AM (7cfeb9b) |
| Timeline: the gate writes one timing, the Radar reads it (part of fix 5 below) | RC7 | on the branch (8fee0d3e, 152d2ad9), sent to the trunk to merge |
| First live Processing run (D-104 runbook step) | RC2 | ran 12-22 3:42 PM inside the refresh |

## The plan

| Rank | Fix | Root cause | Removes (leads / failures) | Ryan's decision needed |
|---|---|---|---|---|
| 1 | **Gate every qualifying project row.** The gates read the Signal Explorer's full project table (every Market Data project row that passes the prioritizer), not the narrow consolidated list plus each builder's best Call List row | RC4 | 134 records never gated (7 in their call window, e.g. Hopper Communities x3) | no: implements D-048 "one path for every lead" and D-091 |
| 2 | **One-step approval** (`design-one-step-approval.md`): Approve alone runs the D-035 chain; company match by confidence; every waiting state gets an owner, a deadline and an alert; approval → Pool by the next refresh, alert at 24 h; switch right away once rehearsed | RC6, RC5, RC7 | 25 leads in states with no owner or limit; 7 approved leads stuck short of the Pool; the Release press | decisions 1 and 2 **approved**; 3 to 11 open |
| 3 | **Processing is a step, with a report and a score.** The agent is invoked whenever the check list is non-empty (Data refresh, morning run, release). `coverage.py --report` writes `processing-report.json` (worked, still not run with why and who, score). check_run "processing" lists a list with no report. Includes the daily research queue and stale loan re-checks (D-105 window: 3 months before filing) | RC2 | 3 checks not run; 11 stale loan checks found by hand; 4 hand fixes since 12-15 | no (D-104, D-105 in force). Built once, held on a local branch since 12-22 |
| 4 | **Company match covers every gated builder, and a failed pull stops the step.** `pull_company_match.py` scope = every builder with a gate row (not only the 346 "actionable"); a pull that errors or is cut off (result too large) is paged or retried, else the step stops and says so | RC5, RC8 | 3 leads showing "no contact" though HubSpot holds 14 and 10 contacts (Grand Homes x2, Shaddock); F33 silent pull failure | no |
| 5 | **One timing per lead** (`design-timing.md`): full record, every page reads it, no fallback, no "—", golden cases, check_run "timing" | RC7 | 16 blank Timelines (13 fixed on the branch); wrong Construction / Development labels | approved as a fix-plan item; the plan needs the go |
| 6 | **One writer for placement and the Rough.** Lead placement is written only by the funnel log (`load_approved --merge` in the processing run). The Rough's state is derived from the funnel log, so `rough-state.json` and the log cannot disagree | RC7 | funnel BLOCK (4 Rough builders); Keystone and Plattner shown in two states | no |
| 7 | **Outside sources checked when read.** Elementix: a coverage check per county before a "no mortgage records" rule (the stale Wake rule). HubSpot: every pull validates its shape and size (exists for most; extend to all). Keenan's text: encoding cleaned at load (U+FFFD) | RC8 | 14 Wake leads with a stale NO DATA; F01, F13, F26, F33 | no |
| 8 | **Load path and load trigger** (D-094): a new Market Data load starts the full chain, any day, weekends included. Proposal to Matt, Keenan and Trevor (they own the load side) | RC8, RC9 | every future load (none since 12-20); F14 Sunday | Matt, Keenan, Trevor own the load; Ryan already said "a" (Q3) |
| 9 | **Rehearse before merge, by rule.** `merge_desk.py --check` runs the branch's build on today's live data (gate run, page build, check_run) on a worktree; a failure is HOLD | RC3 | 5 blocked refreshes since 12-15 from merged code or format changes | no (D-060 desk) |
| 10 | **Job 1 scores daily.** `process_audit.py` in the morning run and every refresh. Scores: checks not run, approved → Pool within SLA, hand fixes (commits to main touching run files that no scheduled run made), days from filing to call sheet. Shown on the GTM tab; missed targets in the health check | all | makes every fix above visible; hand fixes so far: 7 since 12-15 | no |

**Order of work** (dependencies, not rank):
1. Fix 10 (the scores) and fix 3 (Processing) first, so every later fix is measured and every check list is worked.
2. Fix 1 and fix 4 next (they feed fix 2).
3. Fix 5 and fix 6.
4. Fix 2, cut over right away once rehearsed (decision 5: no shadow run).
5. Fixes 7 to 9 in parallel.
Fix 8 waits on Matt, Keenan and Trevor.

## How each is tested before merge

| Fix | Rehearsal on a worktree of the day's run |
|---|---|
| 1 | gate run reads the full project table: the 134 get gate rows. Gate steps for the existing 871 are unchanged. The 7 in-window projects show their timing |
| 2 | the 7 tests in the design's §6; then live, watched by the 24-hour alert and the Job 1 scores (decisions 4 and 5) |
| 3 | a planted todo with no report fails check_run "processing"; the agent's pass writes a report whose score equals the recount |
| 4 | Grand Homes and Shaddock get their HubSpot ids; a planted oversized pull stops the step with its reason |
| 5 | golden cases; zero "—"; check_run "timing" catches a planted contradiction |
| 6 | funnel BLOCK clears with no hand edit; a replayed day shows one state per lead in every view |
| 7 | the Wake coverage check reports LIVE; a planted bad HubSpot result stops its pull; a planted U+FFFD is cleaned |
| 8 | a planted load on a Saturday starts the chain and is gated by morning |
| 9 | a branch with a planted crash (the D-088 `_F` bug) is HOLD at the desk |
| 10 | the trace's totals reconcile; the hand-fix count for 12-22 is 5 |

## How fixes ship (Ryan, 2026-12-23: "add all 6 to the plan"; GTM Strategist's conditions)

| # | Rule | How |
|---|---|---|
| 1 | Every fix ships behind an on/off switch | `rules/prioritization.json` `fixes.<name>.on`, changed only through `scripts/rules_log.py --add` (logged with Ryan's words). Off = the code path is skipped, so turning one off takes a minute |
| 2 | One fix goes live per day | a fix merges with its switch off; it is turned on the next weekday morning only after the Job 1 scores from the previous refreshes are checked (no score worse than the day before) |
| 3 | Fix 1 runs count-only first | for its first day, the gate run reads every project row but only reports how many of the 134 would pass each gate (`research/bpp-agent/fix1-count-<date>.md`); no lead reaches the Ready list until Ryan has seen the count |
| 4 | Baseline before any fix | `scripts/process_audit.py --date 2026-12-23 --score` saved as `research/bpp-agent/job1-baseline-2026-12-23.json` |
| 5 | Fix 1's new in-window leads go first on the Ready list | leads newly gated by fix 1 that pass and sit in their call window (7 today) sort ahead of the rest, then best first (urgency score) |
| 6 | Weekly note to Ryan, Fridays | the 3 Job 1 scores, trend vs the baseline, and what shipped that week (the Strategist writes it from `job1-score.json`) |
| 7 | Success = targets with a date | checks not run 0; passed-every-gate leads in the Pool 100% (baseline 50%); hand fixes 0 (7 since 12-15). Each held for 5 consecutive weekdays by **2027-01-15**. Review date in `data/decisions.csv` |
| 8 | Reps are not disrupted | Approve = deal to a rep (fix 2) respects the 40-slot Rough (D-102), the Loop / Control split-test arms and the engaged-owner rules. Anything a fix would move off a rep's Rough is listed for Ryan first, never moved silently |
| 9 | The Strategist's morning note leads with the Job 1 scores | and with any fix switch that is turned off |

Sign-off: the GTM Strategist owns the plan (conditions 7 to 9).

## Order change (Ryan, 2026-12-23: "C but start right now")

The Master Leads foundation moves up to step 3, so every later fix writes straight into the one table:
1. Job 1 scores (live)
2. Processing step (switch on after the scores check)
3. **Master Leads foundation**: 11 columns, ownership map, change log with writer and rules version, loan-check table,
   daily metrics; behind `fixes.master_leads_foundation`; no page change. Built and rehearsed 2026-12-23
4. Gate every project (count-only first)
5. Company lookup coverage
6. One timing per lead
7. One writer for placement and the Rough
8. Master Leads pages and history (tabs 3 and 4 read it; "as of" read)
9. One-step approval
10. Outside sources checked
11. Load trigger
12. Test before merge
