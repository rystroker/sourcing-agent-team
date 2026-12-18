# Usage, 2026-12-18

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |

- runs/2026-12-18/usage-tokens.json missing: no agent tokens recorded

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 80 | 319,445 | 15,475,284 |
| general-purpose | claude-haiku-5-5 | 1 | 7 | 323,588 | 948,152 |
| scoreboard | claude-sonnet-5-5 | 1 | 42 | 221,789 | 4,547,165 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 47 | 182,670 | 4,745,404 |
| **total** | | | | **1,047,492** | 25,716,005 |

- Session total: **1,047,492 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 319,445. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-18/decisions.csv: 4 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 4 | 4 | 0 | 4 | 0 | 0 | 2148 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 2148 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-18T10:34:15, doctor call 274 input tokens.
wrote runs/2026-12-18/decisions.csv: 244 decisions (240 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
|  | 240 | 0 | 0 | 0 | 0 | 0 | 0 |
| hubspot_match | 4 | 4 | 0 | 4 | 0 | 0 | 2148 |

| agent | Jev input tokens |
|---|---|
| (untagged) | 0 |
| builder-prioritization | 2148 |
