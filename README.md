# Avenue One Sourcing Agent Team

A Claude Code agent team that gives the sourcing reps a current call list, contacts and
briefs every morning, and gives the Sales Manager a scoreboard and a daily dashboard of
suggested changes. Built from "Sourcing Agent Briefs v10.1" (28 Nov 2026; `runs/2026-11-28/spec-v10.1.md`). The plain-English
plan with mock-ups of every deliverable is the Claude doc "Sourcing Agent Team: Build Plan".

## Status

| Phase | What | Gate | Status |
|---|---|---|---|
| 1. Foundation | rules file, sheet filter script, Call List and master ranking on real data | Ryan agrees with 10 of 10 Call List rows | running daily; ranking by call window on trial since 2026-11-30 |
| 2. Contacts, briefs | Skip Tracing live, briefs as Gmail drafts | dial test passed, openers approved | Skip Tracing on hold (lifted once, for 8 builders, 2026-11-30); briefs run each morning as files, one Gmail draft per new builder |
| 3. Strategist | Scoreboard, Ryan's note, Ron's list, dashboard | every number traced to HubSpot in a minute | running daily in the cloud since 2026-11-29 |
| 4. Daily autopilot | full run each morning, cost meter, test set | two weeks of clean runs | cloud routine runs weekdays 6:02 am Eastern (`/daily` skill); the workflow script `daily.js` is still an unrun draft |

## Run it

Open this folder in Claude Code, then:

| Command | What happens |
|---|---|
| `/daily` | The GTM Strategist runs the whole morning cycle, ending with the daily dashboard, and writes `runs/<today>/` |
| `/call-list` | Builder Prioritization only |
| `/contacts` | Skip Tracing only (on hold: do not run until its process is in `CLAUDE.md`) |
| `/briefs` | Outreach Prep only (files + unsent Gmail drafts) |
| `/scoreboard` | Scoreboard only |

Callbacks (Ryan, 2026-11-28): the Call List has a "Callbacks due" section and the Scoreboard a per-rep "Callbacks" line, both read from the HubSpot company properties named in `rules/prioritization.json` -> `hubspot.properties` (assumed `callback_date`, `call_outcome`); a callback is a next touch due, not a rank change.

Each command takes optional notes, e.g. `/daily Ryan approved the 6-in-15 cadence` or
`/call-list Charlotte first`. You can also just talk to the Strategist:
"what should Mike do today" or "why is this builder on the list".

The workflow script `.claude/workflows/daily.js` is a draft and is **not ready**: once it
has run clean end to end, change this line and `/daily` will prefer it.

## Layout

```
CLAUDE.md                     shared rules, people, definitions, data sources, models, open items
reference/keenan-sheet.md     column and stage definitions for Keenan's sheet
reference/hubspot.md          pipeline, stage and owner ids; query sketches
reference/decisions.md        how typed judgment calls work; thresholds; caching
schemas/decisions.json        the typed judgment calls (choice + confidence)
lib/jev_decide.py             the live Jev (TypeSafe) client for those calls; dry-runs without a key
rules/prioritization.json     ranking rules as data; rules/CHANGELOG.md beside it
scripts/                      prioritize.py, eval.py (python3 -I, stdlib only)
scripts/rough.py              the rolling Rough per rep: 25 slots (rules daily_cap), leaves, next-morning refill, Loop/Control arm,
                              logging shown as hygiene (the +5 growth was retired 2026-12-01); runs when rules/rough-approved.json (standing, on since 2026-12-01) or runs/<date>/rough-approved.json exists. Writes
                              rough-state.json (the day's view of the Rough; the record is data/events/funnel.csv, systems plan step 6) and rough-status.md. "Play on time" = the Loop step is done on or
                              before its due business day (loop days 1,3,6,8,11,14; calls need a disposition)
scripts/rep_dashboard_feed.py per-rep today/hand/comparables/corral JSON in runs/<date>/rep-dashboard/<rep>/ plus
                              manifest.json (shapes: runs/2026-11-28/rep-dashboard/README.md)
scripts/time_split.py         Rough vs Corral share of each rep's logged calls and emails, last 5 business days,
                              against assumptions A14; writes time-split.md / .json
evals/                        Ryan's labeled rows and the scores
data/                         dated sheet snapshots, decisions cache
.claude/agents/               the six agents (gtm-strategist is the lead, on Fable; the rest on Sonnet)
.claude/skills/               the slash commands above
.claude/workflows/daily.js    the morning run as a deterministic workflow (draft)
.claude/agent-memory/         what each agent remembers between runs (created on first run)
runs/YYYY-MM-DD/              every day's outputs; never overwritten
```

## Models

Fable only for the Strategist's strategic decisions. Sonnet for Skip Tracing, Outreach
Prep and Scoreboard. Typed judgment calls go to Jev (Haiku only as the fallback); Haiku at low effort for merges and
refutation research. Python for everything deterministic. Details in `CLAUDE.md`, "Models, cost and
typed decisions".

## What the agents never do

Contact a builder, lender or rep. Write to HubSpot, except each rep's own Loop sequence once Ron
approves the permissions (Ron gets a one-line instruction for every other change). Use mortgage data
for anything but the loan screen and the one line of loan intel in a brief.
Show a number that isn't in HubSpot. Change a rule without Ryan's approval.

## Before the first unattended run

Fill the **Open items** in `CLAUDE.md`. Until then every agent uses the stated default
and flags it.

## TypeSafe / Jev key

Typed decisions call TypeSafe's Jev when `TYPESAFE_API_KEY` is set in your environment
(`~/.claude/settings.json` `env` block or your shell profile). Never put it in this folder.
Check with `python3 -I lib/jev_decide.py --doctor`. Without a key the decisions dry-run
and every row goes to "needs a person".

## Connectors

The agents use the HubSpot, Google Sheets, Google Drive, Gmail, Elementix, Fireflies and
Claude Meetings connectors already attached to this workspace. If a connector is
reconnected its tool prefix changes; update the connector map in `CLAUDE.md`. Connectors
answered in the scheduled cloud runs of 2026-11-29 and 2026-11-30 (`runs/<date>/run-status.md`).
