# Plan: Step 0 (Add leads) + a Keenan upload starts the whole machine (BPP, 2026-12-23)

Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process ... any time that happens,
so begins our entire machine"; "make it \"Step 0\""; "I want you to plan this out, check w the Systems Engineer, the UI
Design Agent, the GTM Strategist and run this to full completion and publishm, without any approvals from me".

## Today (facts)

- Keenan loads from his own Claude session: copies the workbook to `data/workbook/<d>/`, runs `market_data.py`, his Mac's
  Stop hook pushes to main (6 pushes on 12-23, 9:35 to 11:20 AM ET).
- 12-23: 33 records added; 0 reached the gates. They sit on a new tab the sheet snapshot and `facts.READ_TABS` don't read.
- Data refresh (`trig_01AbJ6UQjejX8V39C2uUwanK`) runs weekdays every 2 h; it does not rebuild candidates or read new tabs.
- Built on the branch: `load_watch.py` (detector, read-only), `gate_every_project.py` (fix 1 count-only), Step 0 content.

## Chunks

| # | Chunk | Files | Switch |
|---|---|---|---|
| 1 | **Load receipt**: `load_watch.py --write` → `runs/<d>/load-watch.json`: per load: added, reached the gates, sent back (no builder, no date, no location) with reasons, waiting on a check, ready for Ryan, in the Pool | `scripts/load_watch.py` | none (read-only) |
| 2 | **Fix 1 live**: `gates.py` adds the ungated project rows (`gate_every_project.rows()`) as `pl:` rows when `fixes.gate_every_project.mode == "live"`; new in-window leads sort first on the Ready list | `scripts/gates.py`, `scripts/gate_every_project.py` | `fixes.gate_every_project` |
| 3 | **Load mode**: the Data refresh runbook runs `load_watch.py` first; on exit 2 it runs `prioritize.py`, `gates.py`, the Processing pass, `funnel.py --sync`, then the normal build. Rep screens still change once a day (D-062) | `.claude/skills/daily/data-refresh.md`, morning runbook | `fixes.load_trigger` |
| 4 | **Start at once**: `market_data.py` ends with `LOAD: N records added → fire the Data refresh (load mode)`; Keenan's session fires `trig_01AbJ6UQjejX8V39C2uUwanK` with "Data refresh — load <d>: N records" | `scripts/market_data.py`, CLAUDE.md line | `fixes.load_trigger` |
| 5 | **Alarm**: check_run "load" (flag, never blocks) and the health check: a load pending > 2 h → alert line | `scripts/check_run.py`, `.claude/skills/daily/health.md` | `fixes.load_trigger` |
| 6 | **Step 0 tab**: first tab in Ryan's app (left of Signal Explorer): the one rule, 3 steps, the template, the live receipt from chunk 1 | `scripts/make_gtm_app.py` (`step0_page`) | none (page only) |
| 7 | **Weekend watch**: a Sat/Sun scheduled task every 2 h, fresh session, runs `load_watch.py`; exits at once when nothing is pending, else fires the Data refresh | scheduled task (trunk creates) | `fixes.load_trigger` |
| 8 | Rehearse on a worktree of today's run; push the branch; the trunk merges and publishes (D-060: only the trunk pushes to main) | — | — |

## Questions for the reviewers

1. Systems: simplest structure? One definition of "a load" (changes.csv added rows), one receipt writer, one trigger path?
2. UI: Step 0 placement, wording, what Keenan must see at a glance?
3. GTM Strategist: Ryan's "without any approvals from me" vs the fix plan's conditions (one fix live per weekday;
   fix 1 count seen by Ryan before live; reps not disrupted). What ships live today, what stays behind a switch?
