# Usage, 2026-12-23

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 86 | 278,359 | 14,865,948 |
| builder-prioritization | claude-sonnet-5-6 | 1 | 52 | 386,821 | 11,497,982 |
| general-purpose | claude-haiku-5-5 | 3 | 17 | 377,458 | 1,180,104 |
| scoreboard | claude-sonnet-5-6 | 1 | 29 | 228,962 | 3,713,288 |
| **total** | | | | **1,271,600** | 31,257,322 |

- Session total: **1,271,600 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 278,359. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-23/decisions.csv: 8 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 8 | 7 | 1 | 7 | 0 | 0 | 4319 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4319 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-23T10:34:19, doctor call 274 input tokens.
