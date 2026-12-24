# Usage, 2026-12-24

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 59 | 262,870 | 9,464,792 |
| builder-prioritization | claude-sonnet-5-6 | 6 | 131 | 1,700,024 | 26,448,520 |
| general-purpose | claude-haiku-5-5 | 1 | 5 | 225,540 | 299,457 |
| scoreboard | claude-sonnet-5-6 | 1 | 18 | 220,877 | 2,093,196 |
| **total** | | | | **2,409,311** | 38,305,965 |

- Session total: **2,409,311 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 262,870. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-24/decisions.csv: 3 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 3 | 3 | 0 | 3 | 0 | 0 | 1609 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 1609 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-24T20:46:27, doctor call 274 input tokens.
