# Usage, 2026-12-20

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |

- runs/2026-12-20/usage-tokens.json missing: no agent tokens recorded

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 64 | 284,382 | 11,835,120 |
| builder-prioritization | claude-sonnet-5-5 | 3 | 40 | 421,268 | 3,813,532 |
| general-purpose | claude-haiku-5-5 | 1 | 4 | 225,755 | 237,163 |
| scoreboard | claude-sonnet-5-5 | 1 | 47 | 203,743 | 4,607,031 |
| **total** | | | | **1,135,148** | 20,492,846 |

- Session total: **1,135,148 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 284,382. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-20/decisions.csv: 9 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 9 | 4 | 1 | 8 | 0 | 0 | 4846 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4846 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-21T03:18:25, doctor call 274 input tokens.
