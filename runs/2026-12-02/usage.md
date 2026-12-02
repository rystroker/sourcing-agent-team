# Usage, 2026-12-02

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, Strategist pass, Ryan's note, Ron's list, dashboard, scripts | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking | 85,400 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render, engagement, ARM pulls (stopped at its turn limit once, resumed) | 168,318 | subagent_tokens in the task notification after the resume |
| outreach-prep | hooks.csv, 4 unsent first-email drafts, email-drafts.md | 95,184 | subagent_tokens in the task notification |
| fork of the Strategist (session model) | read both call sheets in full and republished them | 404,745 | subagent_tokens in the task notification; includes the inherited context |
| skip-tracing | not run (on hold) | 0 | not run |
| research subagents | not run; no new dashboard row | 0 | not run |
| Jev (TypeSafe) | doctor; 7 hubspot_match decisions (cached) | 3,766 | merge_decisions.py, Jev input tokens |
| **metered total** | | **757,413** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 35 | 226,520 | 6,068,256 |
| scoreboard | claude-sonnet-5-5 | 1 | 44 | 217,864 | 4,759,446 |
| fork | claude-fable-5-2 | 1 | 10 | 211,178 | 2,680,219 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 23 | 95,333 | 1,466,391 |
| outreach-prep | claude-sonnet-5-5 | 1 | 11 | 94,863 | 745,913 |
| **total** | | | | **845,758** | 15,720,225 |

- Session total: **845,758 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 226,520. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-02/decisions.csv: 7 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 7 | 7 | 0 | 7 | 0 | 0 | 3766 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 3766 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-02T11:03:18, doctor call 274 input tokens.
