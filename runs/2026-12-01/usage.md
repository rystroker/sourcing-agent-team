# Usage, 2026-12-01

| Agent / model | Step | Tokens | How measured |
|---|---|---|---|
| gtm-strategist (Fable) | reading, connector checks, Strategist pass, Ryan's note, Ron's list, dashboard, scripts | not metered | scripts/session_usage.py |
| builder-prioritization | Call List, master ranking | 71,815 | subagent_tokens in the task notification |
| scoreboard | Scoreboard pull, build, render, ARM pulls | 126,300 | subagent_tokens in the task notification |
| outreach-prep | 8 briefs, hooks.csv, 8 unsent Gmail drafts | 145,596 | subagent_tokens in the task notification |
| skip-tracing | not run (on hold) | 0 | not run |
| research subagents | not run; no new dashboard row | 0 | not run |
| Jev (TypeSafe) | doctor 274, hubspot_match 7022 | 7,296 | input tokens reported by lib/jev_decide.py |
| scripts | merge_decisions, strategist_status, strategist_conversion, rough, time_split, scoreboard_render, strategist_usage | 0 | no model |
| **metered total** | | **351,007** | sum of metered rows only |


## Session meter (this session's transcript, start to now)

| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |
|---|---|---|---|---|---|
| main session | claude-fable-5-2 | 1 | 31 | 244,234 | 5,998,769 |
| outreach-prep | claude-sonnet-5-5 | 1 | 21 | 175,631 | 1,930,982 |
| scoreboard | claude-sonnet-5-5 | 1 | 28 | 155,129 | 2,512,827 |
| builder-prioritization | claude-sonnet-5-5 | 1 | 20 | 79,069 | 1,059,630 |
| **total** | | | | **654,063** | 11,502,208 |

- Session total: **654,063 fresh tokens** (input + cache-creation + output; cache reads apart). Main session (the Strategist in the cloud run): 244,234. Ceiling and review date: CLAUDE.md, lever 5.

wrote runs/2026-12-01/decisions.csv: 13 decisions (0 from the older log format)

## Jev (typed decisions)

| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |
|---|---|---|---|---|---|---|---|
| hubspot_match | 13 | 2 | 6 | 7 | 0 | 0 | 7022 |

| agent | Jev input tokens |
|---|---|
| builder-prioritization | 7022 |

Doctor: ok=True, model jev-1.14.0, checked 2026-12-01T11:03:18, doctor call 274 input tokens.
