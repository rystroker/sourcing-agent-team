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

Update: last run **2026-12-16** (Tuesday, unattended cloud run; previous 2026-12-15; not committed). WSTART 2026-10-19, CSTART 2026-11-30. cp -r 12-15 raw, tails from 2026-12-11, ARM list 56 ids reused (all covered by cadence-arms/rough-state).

Update: 2026-12-16 afternoon refresh (15:07 ET build; requested mid-day re-run, not committed). Tails from 12-13/14 re-pulled, Ben B4 gained Family Building Company (already emailed in June, not new). EM Dec Michael 36, Ben 31.

Update: 2026-12-17 data-refresh re-pull (14:24 ET build; requested, not committed). Aggregates and tails from 12-14 re-pulled; B1/B4/ARM in full; all unchanged. Only stamp footers on files actually re-pulled.

Update: 2026-12-17 ~15:41 ET data-refresh re-pull (requested, not committed). Aggregates, tails from 12-14, B1/B4/ARM in full; only E3 Ben week 12-14 changed (40 to 41). Pre-window B2/B3/B5/V2/V5 not re-pulled.

Update: 2026-12-18 ~13:45 ET data-refresh step 3 re-pull (requested, not committed). Globals in full, tails from 12-14, ARM (63 ids) in full, B1/B4 footers, engagement RWh/MWf/EM. Changes: Ben E2 12-18 6 to 9, E3 wk 12-14 50 to 52, M1 12-18 Completed 1. Pre-window B2/B3/B5/V2/V5 not re-pulled.

Update: 2026-12-18 ~16:53 ET data-refresh re-pull (requested, not committed). Globals, X1-X7, G2d, tails from 12-14 re-pulled live; ARM-R re-pulled (19 of 19). Changes: Ben E1 12-18 0 to 1, E2 12-18 12 to 14, E3 wk 12-14 56 to 58, K1 +Scott Communities 12-18 (not new, first touch 12-01). Future-dated meetings (12-22+) ignored in M1 files.

Update: last run **2026-12-21** (Monday, unattended cloud run; previous 2026-12-20). WSTART moved to 2026-10-26, CSTART 2026-12-14. cp -r 12-20 raw, tails from 12-16 unchanged, D5/D6/G2 re-pulled with new WSTART. Calendar wins.json built (17 engaged, 6 submitted, 5 capital review). Overdue-touch section left to the Strategist (instructed).

Update: 2026-12-21 final data-refresh (09:46 ET build; requested, not committed). All globals/X/CB1, per-rep tails from 12-14, K/B tails, ARM, engagement window re-pulled live. Only change: E3 week 12-21 incoming 1 to 2 (both reps). B2/B3/B5/V2/V5 not re-pulled. Helper pattern: compare re-pulled rows to existing by script, stamp footers.

Update: 2026-12-21 second mid-day refresh (10:02 ET build; requested, not committed). All globals/X/CB1, tails from 12-14, B1/B4 footers, ARM (63 ids), engagement re-pulled live; compared by script. Only change: E3 Michael week 12-21 incoming 2 to 3. Hand-typing ids risks typos (Sylvan Road id): always diff typed rows against the existing file before writing.

Update: 2026-12-21 third mid-day refresh (10:29 ET build; requested, not committed). Globals/X, tails from 12-14, B1/B4 footers, K2, EM, RW/MW re-pulled live. Changes: E3 Ben wk 12-21 2 to 4; RWh +2 rows 12-21 (company 9127659191). K1, ARM, CB1, B2/B3/B5 not re-pulled.

Update: 2026-12-21 ~13:45 ET data-refresh re-pull (requested, not committed). Globals/X, tails from 12-16, K/B footers, ARM (63 ids), engagement RW/MW/EM, X7, G2d re-pulled live. Changes: E1 Michael 12-21 0 to 1, E2 Ben 12-21 3 to 6, E3 wk 12-21 Ben 8 Michael 6, K1/ARM-E +Giddens 124129749924 (not new), MW times for 2 builders moved to 12-21, X7 Giddens notes 12-21. CB1 still rejected.

Update: 2026-12-21 ~15:45 ET data-refresh step 3 (requested, not committed). All current queries re-run live and harvested by script; previous_run for deltas 2026-12-20. CB1 still rejected (callback_date/call_outcome absent).

Update: 2026-12-21 ~17:40 ET data refresh (requested, not committed). Tails from 12-14 and globals/X re-run live, harvested by script from the subagent jsonl (parse results[].content after 'Dataset TSV:'). No new B1/B4 ids.

Update: 2026-12-21 ~18:40 ET data-refresh step 3 (requested, not committed). Globals/X/C3/ARM-E/R full, tails from 12-14/17; harvested by scratchpad script (B1/B4 new-id check must compare the id column, index 2). No new B1/B4 ids. CB1 still rejected.

Update: last run **2026-12-22** (Tuesday, unattended cloud run ~05:45 ET; previous 2026-12-21). WSTART 2026-10-26, CSTART 2026-12-14. cp -r 12-21 raw, tails from 12-16/18, globals in full. No new company ids.

Update: 2026-12-22 ~06:35 ET data refresh (requested, not committed). Globals/X/C3/ARM/CB1 in full, tails from 12-17 (weeks from 12-14), B footers by LIMIT 1; every screen input unchanged.

Update: last run **2026-12-23** (Wednesday, unattended cloud run; previous 2026-12-22). WSTART 2026-10-26, CSTART 2026-12-14. Tails from 2026-12-18. Overdue Loop flags computed for the first time (yesterday's Rough + today's K pulls, scripts/loop.py).

Update: 2026-12-23 ~14:50 ET data refresh (requested, not committed). Globals/X/C3/ARM-M/D and RWh/MWf in full, tails from 12-18 (weeks from 12-14), B1/B4/EM by LIMIT 1 footer; harvest script filtered transcript results by timestamp. CB1 still rejected.

Update: 2026-12-23 ~15:45 ET data refresh (requested, not committed). Current queries re-run live, harvested by script from the own subagent jsonl; no data change since 14:51. CB1 still rejected.

Update: last run **2026-12-24** (Thursday, unattended cloud run; previous 2026-12-23). WSTART 2026-10-26, CSTART 2026-12-14. Overdue Loop flags left to the Strategist (instructed). No pull_queue (other agent used it).

Update: last run **2026-12-25** (Friday, Christmas, unattended cloud run; previous 2026-12-24). WSTART 2026-10-26, CSTART 2026-12-14. cp -r 12-24 raw, tails from 12-23; no data change. Loop overdue flags not computed. B1/B4 footers 95/90/26/11.

Update: 2026-12-25 second pull (data refresh, requested, not committed). Current queries re-run live, compared by script, no data change. CB1 still rejected.

Update: 2026-12-25 09:19 ET data refresh (requested, not committed). Current queries re-run live, no count change; C3_ben list re-pulled. CB1 still rejected.

Update: 2026-12-25 09:44 ET data refresh (requested, not committed). All top-level raw files re-pulled live in full and harvested by script; no screen count differs. CB1 still rejected.

Update: 2026-12-25 10:12 ET data refresh (requested, not committed). Current queries re-run live, harvested and compared by script: no row differs. CB1 still rejected.

- 2026-12-25 evening refresh: all current queries re-run (62 results, one batch set, only CB1 rejected); rows identical to 10:12 ET; B2/B3/B5 confirmed by LIMIT 1 totals.

Update: last run **2026-12-26** (Saturday, unattended cloud run; previous 2026-12-25). WSTART 2026-10-26, CSTART 2026-12-14. No data change. Overdue Loop flags skipped (instructed). Calendar window 12-14 to 12-25.
