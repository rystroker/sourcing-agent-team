---
name: scoreboard-last-run
description: Date of the last Scoreboard run and where its numbers live
metadata:
  type: project
---

Last run: **2026-11-27** (first run; trailing 8 weeks baseline from 2026-09-28). Files:
`runs/2026-11-27/scoreboard.md`, `scoreboard-data.json`, `scoreboard-raw/*.tsv`.
Next run: pull again into `runs/<date>/scoreboard-raw/`, then `scoreboard_build.py` and `scoreboard_render.py`;
the build finds this date as "previous" by listing earlier `runs/*/scoreboard-data.json`.

**Why:** the delta against the previous day needs a real earlier file; never overwrite it.
**How to apply:** use [[scoreboard-queries-that-worked]] for the pull; keep only dates here, never data.
