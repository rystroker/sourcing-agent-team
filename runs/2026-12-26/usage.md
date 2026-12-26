# Usage, 2026-12-26

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |

- runs/2026-12-26/usage-tokens.json missing: no agent tokens recorded

## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 76 | 285,703 | 13,516,089 |
| general-purpose | claude-haiku-5-5 | 1 | 8 | 348,153 | 1,116,802 |
| scoreboard | claude-sonnet-5-6 | 1 | 18 | 343,201 | 2,536,397 |
| builder-prioritization | claude-sonnet-5-6 | 2 | 25 | 316,583 | 2,519,559 |
| **total** | | | | **1,293,640** | 19,688,847 |

- Session total: **1,293,640 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 285,703. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-26/decisions.csv: 0 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|

| agent | Jev input tokens |
|---|---|

Doctor: ok=True, model jev-1.14.0, checked 2026-12-26T10:54:03, doctor call 274 input tokens.
