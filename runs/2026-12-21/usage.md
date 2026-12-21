# Usage, 2026-12-21

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| builder-prioritization (Sonnet) | Call List, ranking, leads | 64,415 | subagent notification |
| scoreboard (Sonnet) | Scoreboard + calendar | 129,456 | subagent notification |
| builder-prioritization (Sonnet) | held research, 4 projects | 90,104 | subagent notification |
| pull worker (Haiku) | rough-activity pull, 4 queries | 100,314 | subagent notification |
| pull worker (Haiku) | lead-hubspot, history, board, my-projects, engagement-rate, scoreboard-deals, 21 queries | 251,022 | subagent notification |
| pull worker (Haiku) | board owners + my-projects deals, 3 queries | 110,188 | subagent notification |
| **metered total** | | **745,499** | sum of metered rows only |

- Strategist's own tokens: session meter (scripts/session_usage.py).

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 77 | 351,495 | 15,570,065 |
| general-purpose | claude-haiku-5-5 | 3 | 35 | 423,784 | 4,336,970 |
| builder-prioritization | claude-sonnet-5-5 | 2 | 23 | 147,741 | 1,128,808 |
| scoreboard | claude-sonnet-5-5 | 1 | 21 | 146,585 | 1,844,334 |
| **total** | | | | **1,069,605** | 22,880,177 |

- Session total: **1,069,605 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 351,495. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-21/decisions.csv: 8 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 8 | 8 | 0 | 8 | 0 | 0 | 4300 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4300 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-21T10:34:27, doctor call 274 input tokens.
