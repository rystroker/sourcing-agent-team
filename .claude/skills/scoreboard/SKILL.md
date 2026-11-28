---
name: scoreboard
description: 'Refresh the one-screen sourcing Scoreboard from HubSpot and write it to runs/<today>/scoreboard.md.'
argument-hint: '[optional date, defaults to today]'
context: fork
agent: scoreboard
background: false
---

Refresh the Scoreboard as described in your agent file for the run date $ARGUMENTS
(empty means today, US Eastern): pull the queries in `reference/scoreboard-queries.md` into
`runs/<date>/scoreboard-raw/`, run `scripts/scoreboard_build.py` then `scripts/scoreboard_render.py`,
write only the flags and the check by hand (into `notes` in `scoreboard-data.json`), and end with
`runs/<date>/scoreboard.md` and `runs/<date>/scoreboard-data.json`. Never overwrite an earlier day.

Reply with the full screen as written, nothing else.
