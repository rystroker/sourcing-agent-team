# Usage, 2026-12-14

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 66 | 276,513 | 11,466,704 |
| builder-prioritization | claude-sonnet-5-5 | 2 | 87 | 344,904 | 8,902,102 |
| scoreboard | claude-sonnet-5-5 | 1 | 44 | 226,326 | 4,856,195 |
| general-purpose | claude-haiku-5-5 | 1 | 3 | 131,774 | 138,873 |
| **total** | | | | **979,517** | 25,363,874 |

- Session total: **979,517 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 276,513. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-14/decisions.csv: 3 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 3 | 3 | 0 | 3 | 0 | 0 | 1618 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 1618 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-14T10:34:10, doctor call 274 input tokens.
