# Plan v2: finish the Market Data table and have it feed the Master Leads table (2026-12-18)

Ryan: "I want to execute on finishing the market data table and having that feed the master leads table."
Then: "improve on your plan from a data and systems engineer pro".

```
Keenan's workbook ─► dated copy ─► MARKET DATA ──┐
                     (checked at the door)       ├─► MASTER LEADS ─► All Leads viewer
Gate run, HubSpot ─► LEAD LEDGER ────────────────┤
Elementix, web ────► research files ─────────────┘
```

## What changed from v1

| # | v1 weakness | v2 |
|---|---|---|
| 1 | Columns had no stated owner | A column-ownership list first: every Master Leads column names the one table it comes from |
| 2 | Leads re-matched to market records by name on every build | The match is made once and stored in the ID registry (`ids.csv` gains `market_id`); later builds look it up |
| 3 | Unmatched leads only counted | An exceptions file lists each one with the reason; the build fails on a new one |
| 4 | Switch first, report after | Shadow first: build the new route beside the old, review the differences, then switch; one setting switches back |
| 5 | Pull trusted as-is | Checks at the door: row counts against the live tabs, duplicate keys, dates and numbers well-formed, no contacts; a failed pull keeps the last good copy |
| 6 | Order of builds assumed | Each build stamps what it read; Master Leads refuses to build on a Market Data table older than the workbook copy |
| 7 | Audit log mixes real changes with rebuilds | Each change row carries a cause: source changed, rule changed, or table rebuilt; a column added is one row, not thousands |
| 8 | Dictionary written by hand after | One schema file per table (columns, types, allowed values); the dictionary and the checks are generated from it |

## Chunks

| # | Chunk | Done when |
|---|---|---|
| 1 | Column-ownership list + schema files for both tables | Every column has one owner; checks read the schema |
| 2 | Fresh pull of all 6 tabs with checks at the door | Counts equal the live tabs; meta records each tab's count and the workbook's last edit |
| 3 | Finish Market Data: rebuild, settle the 3 ambiguous land leads, cause on every change row | No id repeats; every tab row accounted for |
| 4 | Link: `market_id` stored per lead; exceptions file | Every lead is matched or named in the exceptions file |
| 5 | Shadow run + difference report | Ryan has seen every market value that would change, old → new |
| 6 | Switch: Master Leads reads its market columns from Market Data; freshness guard | The script opens neither the Signal Explorer file nor Keenan's copy for a market column |
| 7 | Generated dictionaries for both tables; map redrawn | Dictionary column count equals the table's |
| 8 | Hand to the trunk: refresh order Market Data → Master Leads | Both rebuild on every refresh |

Out of scope (unchanged): gate rules; the Call List and gate engine keep their current inputs; a database; Keenan's direct feed.
Watch item: files in git are fine at 8,324 records; revisit a database when the audit logs pass about 50 MB.

## Status, 2026-12-18 (after Ryan's "go", then "a" on the switch)

| # | Chunk | Status |
|---|---|---|
| 1 | Column owners + schema files | Done: `schemas/master_leads.schema.json` (one owner per column), `schemas/market_data.schema.json`; both `--check` commands read them |
| 2 | Fresh pull with door checks | Done: `scripts/pull_workbook.py` -> `data/workbook/2026-12-18/`; equals the live tabs |
| 3 | Finish Market Data | Done: 8,325 records, 136 columns, built from the stored copy; cause on every audit row |
| 4 | Link + exceptions | Done: `market-links.csv` (906 of 906), `exceptions.csv` (3 land leads, each linked to the newest of 2-4 parcels) |
| 5 | Shadow run | Done: `shadow-diff.csv`. Ryan chose A: plain facts from Market Data; our Stage and Site code kept; Keenan's stage added beside ours |
| 6 | Switch | Done: `data/master-leads/settings.json` market_columns_from = market-data. Rule: Market Data's value when it has one, else ours (nothing lost). Guard: refuses a Market Data table older than the workbook copy |
| 7 | Generated dictionaries | Done: `data-dictionary.md` (Master Leads), `market-data-dictionary.md` |
| 8 | Refresh wiring | With the main trunk: pull_workbook (when the workbook changed) -> market_data.py -> master_leads.py -> make_app |

Deviation from the plan: the link is stored in its own file (`market-links.csv`), not as a column of `ids.csv`.
