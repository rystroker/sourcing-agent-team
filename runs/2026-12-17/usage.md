# Usage, 2026-12-17

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |

- runs/2026-12-17/usage-tokens.json missing: no agent tokens recorded

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 40 | 198,139 | 5,423,533 |
| gtm-strategist | claude-fable-5-2 | 1 | 60 | 531,216 | 18,925,249 |
| scoreboard | claude-sonnet-5-5 | 1 | 46 | 443,523 | 5,508,976 |
| **total** | | | | **1,172,878** | 29,857,758 |

- Session total: **1,172,878 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 198,139. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-17/decisions.csv: 4 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 4 | 4 | 0 | 4 | 0 | 0 | 2148 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 2148 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-17T10:34:55, doctor call 274 input tokens.
