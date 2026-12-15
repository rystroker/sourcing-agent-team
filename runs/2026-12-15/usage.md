# Usage, 2026-12-15

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |

- runs/2026-12-15/usage-tokens.json missing: no agent tokens recorded

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 58 | 261,736 | 8,381,603 |
| gtm-strategist | claude-fable-5-2 | 1 | 60 | 438,612 | 14,722,669 |
| general-purpose | claude-haiku-5-5 | 1 | 10 | 195,029 | 708,236 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 7 | 54,582 | 272,635 |
| **total** | | | | **949,959** | 24,085,143 |

- Session total: **949,959 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 261,736. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-15/decisions.csv: 5 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 5 | 4 | 0 | 5 | 0 | 0 | 2688 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 2688 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-15T10:34:10, doctor call 274 input tokens.
