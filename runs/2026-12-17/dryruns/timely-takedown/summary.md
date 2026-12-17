# Dry run: Timely clock from the builder's lot deed on developer plats (2026-12-17)
Asked by Ryan: "dry run". Nothing applied. Rows: old-plats.csv (101 leads held only by Timely as old plats).
Join: runs/2026-12-17/gates.json -> signal-explorer.csv -> data/sheet-2026-12-17/consolidated.csv, then projects.csv by site_code.

| Who recorded the plat | Lot deed to builder | Leads |
|---|---|---|
| unknown | none on record | 52 |
| unknown | older than 120 days | 41 |
| unknown | in the last 120 days | 1 |
| no county row | - | 7 |

Plat age: no plat date 35, over 5 years 29, 2-5 years 15, 1-2 years 8, under 1 year 7.
Result: the fix would bring back at most 1 of 101 today. Plat owner (plat_pdf_owner) is blank on all 94 joined rows, so the developer/builder split cannot be applied with today's data.
