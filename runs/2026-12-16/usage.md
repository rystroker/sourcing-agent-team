# Usage, 2026-12-16

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 23 | 206,989 | 2,874,208 |
| gtm-strategist | claude-fable-5-2 | 1 | 52 | 555,871 | 15,834,146 |
| scoreboard | claude-sonnet-5-5 | 1 | 38 | 208,890 | 4,219,678 |
| **total** | | | | **971,750** | 22,928,032 |

- Session total: **971,750 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 206,989. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-16/decisions.csv: 4 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 4 | 4 | 0 | 4 | 0 | 0 | 2148 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 2148 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-16T10:34:16, doctor call 274 input tokens.
