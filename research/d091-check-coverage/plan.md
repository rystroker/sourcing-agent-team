# D-091 build plan: one check list, checks in the Lead Ledger, alerts (New lead processing thread, 2026-12-21)

Decision: D-091 (Ryan, 2026-12-20, "yes"; trial, review 2027-01-08). Branch `claude/new-lead-processing-d091`.

## Root cause found (2026-12-21)

16 projects held `not_financed: loan screen not run` (runs/2026-12-21/gates.json). Two leaks, one cause: each check picks its own list.

| Leak | Count | Why |
|---|---|---|
| Not the builder's #1 project (`pl:` rows) | 10 | `loan_screen_input.py` takes `is_builder_best` rows of the Call List's ranked section only |
| Call List "next up" rows D-088 passes at Timely | 6 | the screen list is chosen before `gates.py` runs |
| Safety net missed both | 16 | held research (D-076) marks the group "Loan screen not run yet" with source `auto` ("the morning screen will do it"), so it queues none of them (0 of 16 on today's queue) |

```
TODAY                                         AFTER CHUNK 1
Call List ─► screen list (own pick)           Call List ─► gates.py pass 1 (free gates only)
   │                                                           │
   ▼                                                           ▼
gates.py ─► Timely passes more ─► "not run"   check_list.py: every project passing the free gates
                                                  │  (one row per market_id; checks owed: loan, web, contact)
                                                  ▼
                                              loan screen · web check · contact/HubSpot  (all read it)
                                                  │
                                                  ▼
                                              gates.py pass 2 ─► result, or a named reason
```

## Chunks (each rehearsed on a worktree copy of 2026-12-21, full D-091 rule 6 sequence + check_run --test, then sent to the trunk)

| # | Chunk | Files | Proof in the rehearsal |
|---|---|---|---|
| 1 | One check list; screen sees what Timely passes | new `scripts/check_list.py`; `loan_screen_input.py` (+`--check-list`, default); web and unlock queues read it; held research: `auto` → `elementix`; runbook order + `window_rank.py` added to `.claude/skills/daily/SKILL.md` | the 16: each has a loan result or a named reason (no mortgage data county, no location, cap) |
| 2 | Check status as Lead Ledger events | `rules/lifecycle.json` stage `check` (outcomes waiting / done / failed / stale; reason = loan, web, contact); `funnel.py --sync` appends only on change | events for the 16; ledger only grows (row count before/after) |
| 3 | One permanent id | `market_id` on check list, loan and web result files; crosswalk from `pl:` / `cl:` / `pi:` ids; check_run fails a join by name | every check row carries a market_id; planted name-only row fails |
| 4 | Retries on every Data refresh | `check_list.py --refresh`: waiting checks, priority order, daily caps from `rules/prioritization.json` (Elementix 100, web 50, unlocks 25); step in `data-refresh.md` | backlog count printed; over-cap rows stay waiting, named |
| 5 | Coverage count every run | `check_run.py` check `coverage`: records in = checked + held (reason) + excluded | planted: a dropped record, an unlabeled hold → both fail |
| 6 | Alert ladder | `data-health.json` chip amber after 2 runs; Strategist note leads with it; 24h or a whole check down → push to Ryan naming the owner; `health.md` alerts if the coverage count did not run; unrun check = held "not checked" | planted stale backlog → amber, then push text |
| 7 | Intake flags | proposal only (Matt, Keenan, Trevor own `data/market-data`): flag missing location, builder or stage date on Keenan's load report | sent via the trunk |
| + | Also queued | D-090 "New since new leads added"; readers by `record_type`, never `source_tab`; Call List overdue re-queue column fix | each rehearsed the same way |

Rule parameters (caps, amber threshold, push delay) go only in `rules/prioritization.json`, logged with `scripts/rules_log.py --add`, schema-checked.

## What Ryan sees when done

- Lead gates page: no "loan screen not run" without a reason and a date; a "Checks owed" backlog line.
- Health chip: green, or amber with the count and owner; a push if a check is down a day.
- Strategist note: "New since new leads added" per Keenan batch; a coverage line (in = checked + held + excluded).
