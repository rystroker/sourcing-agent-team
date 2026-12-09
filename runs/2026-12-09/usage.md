# Usage, 2026-12-09

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist | reading, connector checks, db reads, the Rough, follow-ups, Ron's list, note, dashboard, checks | not metered | scripts/session_usage.py |
| builder-prioritization | sheet pull, HubSpot exports, 10 Radar loan checks, Call List, master ranking, lead triage | 272,449 | subagent notification |
| scoreboard | Scoreboard pulls, calendar, engagement rate | 181,807 | subagent notification |
| general-purpose (sonnet): HubSpot pulls | history, board, My Projects pulls | 160,125 | subagent notification |
| general-purpose (sonnet): Elementix refresh | 14 Priority project re-checks | 158,342 | subagent notification |
| outreach-prep | 1 first-email draft | 80,767 | subagent notification |
| **metered total** | | **853,490** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-opus-5-5 | 1 | 66 | 252,481 | 11,769,658 |
| general-purpose | claude-sonnet-5-5 | 2 | 31 | 377,972 | 3,082,945 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 73 | 322,027 | 12,784,082 |
| scoreboard | claude-sonnet-5-5 | 1 | 40 | 233,393 | 4,607,980 |
| outreach-prep | claude-sonnet-5-5 | 1 | 15 | 86,975 | 914,608 |
| **total** | | | | **1,272,848** | 33,159,273 |

- Session total: **1,272,848 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 252,481. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-09/decisions.csv: 8 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 8 | 4 | 0 | 8 | 0 | 0 | 4309 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 4309 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-09T10:31:20, doctor call 274 input tokens.
