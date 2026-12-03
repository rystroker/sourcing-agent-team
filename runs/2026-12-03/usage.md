# Usage, 2026-12-03

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, the Rough, history pull, checks and retry, rep pages, Strategist pass, Ryan's note, Ron's list, dashboard | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking, new leads | 122,549 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render, engagement, ARM pulls | 130,707 | subagent_tokens in the task notification |
| outreach-prep | hooks.csv, 7 unsent first-email drafts, email-drafts.md | 73,761 | subagent_tokens in the task notification |
| **metered total** | | **327,017** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 38 | 324,227 | 7,410,911 |
| scoreboard | claude-sonnet-5-5 | 1 | 24 | 161,252 | 2,068,739 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 40 | 144,699 | 3,238,919 |
| outreach-prep | claude-sonnet-5-5 | 1 | 19 | 74,590 | 1,167,031 |
| **total** | | | | **704,768** | 13,885,600 |

- Session total: **704,768 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 324,227. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-03/decisions.csv: 15 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 15 | 11 | 8 | 7 | 0 | 0 | 8144 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 8144 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-03T11:04:18, doctor call 274 input tokens.
