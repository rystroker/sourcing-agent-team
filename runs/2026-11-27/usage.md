# Usage, 2026-11-27

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading the run folder, Strategist pass, dashboard reasoning, Ryan's note, Ron's list, scripts | not metered | the session meter is not exposed to the agent; no estimate is written |
| research subagent haiku-A (general-purpose, haiku) | external sources for and against dashboard rows A, B, E | 96,579 | subagent_tokens in the task notification |
| research subagent haiku-B (general-purpose, haiku) | external sources for and against dashboard rows C, D | 91,543 | subagent_tokens in the task notification |
| Jev (TypeSafe) refute, shadow | 12 findings judged (scripts/refute.py; 10 on 2026-11-27, 2 for row B2 on 2026-11-28, the first 10 served from cache on the re-run) | 8,014 | input tokens reported by lib/jev_decide.py on stderr |
| scripts/strategist_conversion.py, strategist_status.py, strategist_dryrun.py x4, strategist_usage.py, refute.py, eval_decisions.py --seed | conversion.md, status blocks, four dry runs, usage.md, refutations.csv, label seeding | 0 | no model |
| builder-prioritization, scoreboard (other sessions, earlier today) | call-list.md, scoreboard.md, scoreboard-engagement.md, reply-rate-by-touches.md | not metered | ran in sibling sessions; their usage is not in this folder |
| **metered total** | | **196,136** | sum of metered rows only |

- Skip Tracing and Outreach Prep did not run today (on hold; no deal yet), so 0 tokens.
- Jev doctor at 18:59 (ok, jev-1.14.0) cost 274 input tokens, counted separately by merge_decisions.py.
- 2026-11-28: row B2 added after the follow-up validation; refute.py re-run (2 new Jev decisions, 1,509 input tokens); the validation itself ran in the Scoreboard session and is not metered here.

wrote runs/2026-11-27/decisions.csv: 22 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| refute | 22 | 10 | 18 | 4 | 22 | 0 | 14519 |

| agent | Jev input tokens |
|---|---|
| gtm-strategist | 14519 |

Doctor: ok=True, model jev-1.14.0, checked 2026-11-27T18:59:31, doctor call 274 input tokens.
