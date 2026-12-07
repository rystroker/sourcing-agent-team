# Usage, 2026-12-07

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, sheet pull, the Rough, history pull, board rebuild, checks, app republish, Strategist pass, Ryan's note, Ron's list, dashboard | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking, new leads | 65,836 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render | 136,633 | subagent_tokens in the task notification |
| claude (Sonnet) | board HubSpot pull and engagement-rate pull | 128,252 | subagent_tokens in the task notification |
| builder-prioritization | Elementix re-check of 4 Priority projects | 51,083 | subagent_tokens in the task notification |
| **metered total** | | **381,804** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 56 | 382,303 | 11,502,336 |
| scoreboard | claude-sonnet-5-5 | 1 | 35 | 174,240 | 3,153,461 |
| claude | claude-sonnet-5-5 | 1 | 8 | 158,212 | 618,165 |
| builder-prioritization | claude-sonnet-5-5 | 2 | 21 | 127,046 | 942,826 |
| **total** | | | | **841,801** | 16,216,788 |

- Session total: **841,801 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 382,303. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-07/decisions.csv: 7 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 7 | 7 | 0 | 7 | 0 | 0 | 3766 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 3766 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-07T11:03:06, doctor call 274 input tokens.
