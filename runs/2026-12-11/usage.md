# Usage, 2026-12-11

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 67 | 250,777 | 12,012,432 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 76 | 317,343 | 12,322,890 |
| scoreboard | claude-sonnet-5-5 | 1 | 49 | 223,226 | 5,391,135 |
| general-purpose | claude-haiku-5-5 | 1 | 5 | 134,649 | 335,002 |
| general-purpose | claude-sonnet-5-5 | 1 | 9 | 122,556 | 731,531 |
| **total** | | | | **1,048,551** | 30,792,990 |

- Session total: **1,048,551 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 250,777. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-11/decisions.csv: 9 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 9 | 6 | 2 | 7 | 0 | 0 | 4861 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4861 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-11T10:34:58, doctor call 274 input tokens.
