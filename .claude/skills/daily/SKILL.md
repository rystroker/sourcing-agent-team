---
name: daily
description: 'Morning run of the sourcing team. The GTM Strategist reads yesterday''s results, runs Builder Prioritization, Scoreboard, Skip Tracing and Outreach Prep, and writes today''s priorities, Ron''s HubSpot list, the conversion read and the daily approval dashboard to runs/<today>/.'
argument-hint: '[notes for the Strategist, e.g. "Ryan approved 4-in-10 cadence"]'
context: fork
agent: gtm-strategist
background: false
---

Run the morning cycle for today as described in your "Every morning" section, starting
with step zero (`python3 -I lib/jev_decide.py --doctor --date <today>`) and ending with
the daily dashboard and `usage.md`. Prefer the workflow script `.claude/workflows/daily.js`
once it is marked ready in README.md; until then run the specialists yourself in the stated
order (Skip Tracing stays on hold until its process is in `CLAUDE.md`). After the
specialists, run your scripts first (`scripts/strategist_status.py`,
`strategist_conversion.py`, `strategist_dryrun.py` per rule row, `refute.py`,
`strategist_usage.py`; the table in your agent file) and spend Fable only on the Strategist
pass, the dashboard rows and Ryan's note. Every rule or target row on the dashboard carries a
dry run and the eval score; nothing in `rules/` is edited by you.

Notes from Ryan for this run (may be empty): $ARGUMENTS

When finished, reply with: the path of today's run folder, the Blocked / flagged items
from every agent in one list, the three decisions Ryan needs today with your
recommendation on each, and the headline Scoreboard number.
