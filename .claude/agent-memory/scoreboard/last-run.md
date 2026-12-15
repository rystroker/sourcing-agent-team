---
name: scoreboard-last-run
description: Date of the last Scoreboard run and where its numbers live
metadata:
  type: project
---

Last run: **2026-12-03** (Thursday, unattended, no subagents, tail re-pull from 2026-12-02 over a copy of the 2026-12-02 raw dir). Previous: 2026-12-02. Files in `runs/<date>/`: `scoreboard.md`, `scoreboard-data.json`, `scoreboard-raw/`.
WSTART = 2026-10-05 (this week's Monday 2026-11-30 minus 8 weeks) until Monday 2026-12-07; pre-window B2/B3/B5 sets only change when WSTART moves.

**Why:** the delta against the previous day needs a real earlier file; never overwrite it.
**How to apply:** use [[scoreboard-queries-that-worked]]; keep only dates here, never data.

Update: last run **2026-12-04** (Friday, unattended; previous 2026-12-03). WSTART still 2026-10-05.

Update: last run **2026-12-09** (Wednesday, unattended; previous 2026-12-07; no 12-08 folder). WSTART 2026-10-12 (unchanged since 12-07).

Update: last run **2026-12-10** (Thursday, unattended cloud run; previous 2026-12-09). WSTART 2026-10-12.

Update: last run **2026-12-11** (Friday, unattended cloud run; previous 2026-12-10). WSTART 2026-10-12. Raw dir copied from 12-10 and tails re-pulled; Ben's V2/V5 re-run with 43 candidate ids when new first-touch ids appeared.

Update: last run **2026-12-14** (Monday, unattended cloud run; previous 2026-12-11; weekend has no folders). WSTART moved to 2026-10-19 (D5/D6/G2 re-pulled; B window files keep 2026-10-05 and still valid). CSTART 2026-11-30.

Update: 2026-12-14 afternoon refresh (13:02 ET, second pull same day; requested re-run, not committed). Previous 2026-12-11.

Update: 2026-12-14 second afternoon refresh (14:47-14:55 ET, build 14:51; requested re-run, not committed). Tails from 2026-12-08 re-pulled; late-logged calls appear within minutes (Michael 12-14 calls 1 to 5), so pull 12-14 rows last.

Update: 2026-12-14 third refresh (17:07-17:10 ET, build 17:10; requested mid-day re-run, not committed). Tails from 2026-12-08 re-pulled; cadence-arms.csv/rough-state.json were rewritten by another thread at 17:05 ET (29 ids) but the 51-id ARM list still covers them.

Update: 2026-12-15 mid-day refresh (11:30 ET build; requested full refresh before app republish; not committed). Tails from 2026-12-10; Ben B1/B4 pulled in full (footers moved 85 to 86, 14 to 18).

Update: 2026-12-15 17:2x ET refresh (build 17:27; requested re-run, not committed). Tails from 2026-12-12 re-pulled; ARM tails from 12-14. B1/B4 LIMIT 1 footers (89/81/20/9) differ from the id+name grouping totals (88/78/20/8): use full re-pulls to compare, they matched the files. cadence-arms.csv/rough-state.json rewritten 17:25 ET; ARM id list (56) still covers them.
