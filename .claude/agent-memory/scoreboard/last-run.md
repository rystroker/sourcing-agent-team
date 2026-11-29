---
name: scoreboard-last-run
description: Date of the last Scoreboard run and where its numbers live
metadata:
  type: project
---

Last run: **2026-11-29** (Sunday, unattended). Previous: 2026-11-27. Files in `runs/<date>/`: `scoreboard.md`, `scoreboard-data.json`, `scoreboard-raw/`.
WSTART stays 2026-09-28 until Monday 2026-12-07 (pre-window B2/B3/B5 sets only change when WSTART moves).

**Why:** the delta against the previous day needs a real earlier file; never overwrite it.
**How to apply:** use [[scoreboard-queries-that-worked]]; keep only dates here, never data.
