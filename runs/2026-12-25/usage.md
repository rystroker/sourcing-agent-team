# Usage, 2026-12-25

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| **metered total** | | **0** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 73 | 269,978 | 13,711,134 |
| general-purpose | claude-haiku-5-5 | 1 | 6 | 272,543 | 458,841 |
| scoreboard | claude-sonnet-5-6 | 1 | 15 | 234,821 | 1,787,048 |
| builder-prioritization | claude-sonnet-5-6 | 1 | 8 | 216,349 | 897,169 |
| **total** | | | | **993,691** | 16,854,192 |

- Session total: **993,691 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 269,978. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-25/decisions.csv: 0 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|

| agent | Jev input tokens |
|---|---|

Doctor: ok=True, model jev-1.14.0, checked 2026-12-25T10:34:33, doctor call 274 input tokens.
