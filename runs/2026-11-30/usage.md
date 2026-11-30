# Usage, 2026-11-30

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, Strategist pass, Ryan's note, Ron's list, dashboard, Scoreboard note, scripts | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking | 101,738 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render (stopped at its 40-turn limit) | 152,619 | subagent_tokens in the task notification |
| outreach-prep | 1 brief (Hopper Communities), hooks.csv, 1 unsent Gmail draft | 76,962 | subagent_tokens in the task notification |
| skip-tracing | not run (on hold) | 0 | not run |
| research subagents | not run; no new dashboard row | 0 | not run |
| Jev (TypeSafe) | doctor 274, hubspot_match 1086 | 1,360 | input tokens reported by lib/jev_decide.py |
| scripts | merge_decisions, strategist_status, strategist_conversion, rough, time_split, scoreboard_render, strategist_usage | 0 | no model |
| **metered total** | | **332,679** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 32 | 241,587 | 6,261,349 |
| scoreboard | claude-sonnet-5-5 | 1 | 40 | 194,300 | 4,173,177 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 25 | 115,405 | 1,817,537 |
| outreach-prep | claude-sonnet-5-5 | 1 | 8 | 76,052 | 429,060 |
| **total** | | | | **627,344** | 12,681,123 |

- Session total: **627,344 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 241,587. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-11-30/decisions.csv: 2 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 2 | 2 | 0 | 2 | 0 | 0 | 1086 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 1086 |

Doctor: ok=True, model jev-1.14.0, checked 2026-11-30T11:03:28, doctor call 274 input tokens.
