# Gate Tuning (artifact source)

- `gate-tuning.html`: the published Gate Tuning page (https://claude.ai/artifact/SQU3wpgx4QrYLjUwbE1yBu, v11), built
  2026-12-17 from runs/2026-12-17/gates.json (all 808 rows). Data is embedded (`const R=`); rebuild by re-splicing rows.
- `loan-out-1..4.csv`: the lean shadow loan screens (Ryan "a", 2026-12-17) on 157 past-window Signal Explorer projects
  that feed the Timely Looser count. Read-only Elementix; no sister-LLC step.

**A dated research snapshot, not a live page** (D-NEW-ledgerfanout, Ryan, 2026-12-17: "The ledger should update all
related lead status artifacts"). Its header says "Research snapshot of 2026-12-17; live counts are on Lead gates". No
script rebuilds it from the Project Ledger, so it is listed in `reference/lead-status-pages.json` with `live: false`:
check_run views_agree never compares it, and the Data refresh republishes it only when this file changes
(`scripts/lead_pages.py`). Live lead counts: Lead gates (https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc).
