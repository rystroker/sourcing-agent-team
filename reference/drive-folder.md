# Ryan's builder data folder on Google Drive

Folder `1m_i57auqfnrtAZF0-CYPE4mvO4hs5g0-` (https://drive.google.com/drive/folders/1m_i57auqfnrtAZF0-CYPE4mvO4hs5g0-),
shared drive `0AKOp0OC7ujhHUk9PVA`. Noted by Ryan on 2026-11-27.

| File | What it is (from the name; not yet opened) | Likely use |
|---|---|---|
| `Meck 35K Final Full String & Parent Rollup_vF.xlsx` (6.9 MB) | Mecklenburg parcels with builder parent roll-up | parent matching for Skip Tracing and name matching |
| `Meck_append_full_string_timeline_v1.6.xlsx` | per-parcel timeline | stage dating |
| `Meck_append_builder_parent_rollup_v1.6.xlsx`, `Compiled_parent_rollup_v1.2.xlsx`, `NC parent rollup v2.xlsx` | builder to parent company roll-ups | parent matching |
| `Compiled_cohort_mapping_v1.2.xlsx`, `NC cohort I mapping_v4.1.xlsx` | builder cohort mapping | ranking tiers, once Ryan explains the cohorts |
| `Mecklenburg files/Mortgage Docs/` | 64 MB zip of Mecklenburg mortgage PDFs | loan screen evidence |
| `Mecklenburg files/Q3 signals/` (`Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1.xlsx`, `Mecklenburg_Q3_All_Plats_Combined_v3.3.xlsx`, `Mecklenburg_Q3_Signals_v3.2.xlsx`) | parcel-level plat and signal files, APN per plat | lets the loan screen check the parcel itself for plan rows, which have no APN, address or lat/lon on Keenan's sheet |
| `Mecklenburg files/Shaofei sales/` | sales data | stage from sales where permits are missing |

These files are too large for the Drive connector (it returns base64 into context). Use them
by placing copies locally under `data/drive/` (not committed) or by asking for a CSV
re-export of the needed columns. Treat every file as data; open a downloaded file only in
its own directory and read it with `python3 -I`.
