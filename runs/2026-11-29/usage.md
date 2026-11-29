# Usage, 2026-11-29

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, Strategist pass, dashboard row F, Ryan's note, Ron's list, scripts | not metered | the session meter is not exposed to the agent; no estimate is written |
| builder-prioritization | Call List | 155,299 | subagent_tokens in the task notification |
| scoreboard | Scoreboard | 259,262 | subagent_tokens in the task notification |
| outreach-prep | 5 briefs, hooks.csv, comparables (no Gmail drafts) | 130,125 | subagent_tokens in the task notification |
| skip-tracing | not run (on hold) | 0 | not run |
| research subagents | not run; row F reuses sources read 2026-11-27 | 0 | not run |
| Jev (TypeSafe) | doctor 274, hubspot_match 1086, refute 1921 (shadow), hook_choice 497 (shadow) | 3,778 | input tokens reported by lib/jev_decide.py |
| scripts | merge_decisions, strategist_status, strategist_conversion, strategist_dryrun x1, refute, eval_decisions --seed, rough, time_split, rep_dashboard_feed, strategist_usage | 0 | no model |
| **metered total** | | **548,464** | sum of metered rows only |


wrote runs/2026-11-29/decisions.csv: 6 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hook_choice | 1 | 0 | 0 | 1 | 1 | 0 | 497 |
| hubspot_match | 2 | 2 | 0 | 2 | 0 | 0 | 1086 |
| refute | 3 | 0 | 1 | 2 | 3 | 0 | 1921 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 1086 |
| gtm-strategist | 1921 |
| outreach-prep | 497 |

Doctor: ok=True, model jev-1.14.0, checked 2026-11-29T06:11:58, doctor call 274 input tokens.
