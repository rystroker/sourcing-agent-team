# Usage, 2026-12-04

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, the Rough, history pull, board rebuild, checks, app republish, Strategist pass, Ryan's note, Ron's list, dashboard | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking, new leads | 113,244 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render, engagement, ARM pulls (stopped at its turn limit once, resumed) | 148,683 | subagent_tokens in the task notification |
| general-purpose (Sonnet) | board HubSpot pull: 3 queries saved, board-hubspot.json built | 133,517 | subagent_tokens in the task notification |
| builder-prioritization | Elementix re-check of 4 Priority projects (step 1a4) | 98,509 | subagent_tokens in the task notification |
| outreach-prep | hooks.csv, email-drafts.md, brief check; no draft created | 107,868 | subagent_tokens in the task notification |
| **metered total** | | **601,821** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 45 | 305,514 | 8,014,746 |
| builder-prioritization | claude-sonnet-5-5 | 2 | 43 | 230,844 | 3,004,146 |
| scoreboard | claude-sonnet-5-5 | 1 | 42 | 191,095 | 3,993,022 |
| general-purpose | claude-sonnet-5-5 | 1 | 8 | 161,630 | 639,391 |
| outreach-prep | claude-sonnet-5-5 | 1 | 10 | 111,915 | 689,965 |
| **total** | | | | **1,000,998** | 16,341,270 |

- Session total: **1,000,998 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 305,514. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-04/decisions.csv: 8 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 8 | 7 | 1 | 7 | 0 | 0 | 4305 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4305 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-04T11:03:43, doctor call 274 input tokens.
