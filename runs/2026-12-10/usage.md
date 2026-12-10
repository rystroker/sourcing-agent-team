# Usage, 2026-12-10

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 76 | 296,958 | 13,636,772 |
| builder-prioritization | claude-sonnet-5-5 | 2 | 62 | 329,589 | 7,022,316 |
| general-purpose | claude-sonnet-5-5 | 1 | 41 | 277,413 | 6,370,888 |
| scoreboard | claude-sonnet-5-5 | 1 | 36 | 209,962 | 3,833,738 |
| general-purpose | claude-haiku-5-5 | 1 | 11 | 117,217 | 778,340 |
| outreach-prep | claude-sonnet-5-5 | 1 | 7 | 46,123 | 247,727 |
| **total** | | | | **1,277,262** | 31,889,781 |

- Session total: **1,277,262 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 296,958. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-10/decisions.csv: 22 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 22 | 14 | 8 | 14 | 0 | 0 | 11852 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 11852 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-10T10:34:55, doctor call 274 input tokens.
