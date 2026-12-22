# Usage, 2026-12-22

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 87 | 371,626 | 18,025,336 |
| builder-prioritization | claude-sonnet-5-6 | 2 | 50 | 472,236 | 6,653,965 |
| general-purpose | claude-haiku-5-5 | 3 | 14 | 346,755 | 1,011,551 |
| scoreboard | claude-sonnet-5-6 | 1 | 25 | 230,850 | 3,116,901 |
| **total** | | | | **1,421,467** | 28,807,753 |

- Session total: **1,421,467 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 371,626. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-22/decisions.csv: 8 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 8 | 8 | 0 | 8 | 0 | 0 | 4300 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4300 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-22T10:34:11, doctor call 274 input tokens.
