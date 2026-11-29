# Homes sold by year, per builder on the master ranking (2026-11-29)

**Result: 5 of 63 builders have a number (2 exact, 3 fuzzy needing confirmation). 58 are "not on record".** Mecklenburg County, NC only. Detail: `homes-sold-by-year.csv`.

## Where the count lives
- File: `Meck 35K Final Full String & Parent Rollup_vF.xlsx` (Drive id `1j-HeCkq5UV44kbph_J3OPxhZRVnfFXQK`).
- Tab **"Full Chain by Sale Year"** ("Full chain by parent builder and year of home sale"), one row per parent builder (612 parents plus an "All builders" row). Columns `2025 only` and `2026 only` are the homes sold in each year. The same table is repeated on tab "Stroker Template - Full Chain" (adds inventory columns) and checked against it.
- The "All builders" row: 3,249 (2025) and 2,046 (2026); the parent rows add up to both.

## What "sold" means
- A home counted by the year of its **closing** (the Closing Date, which is the sales-feed closing, tied to the builder-to-buyer deed; "Sale Basis: Builder-to-buyer deed" on the rows seen). It is a builder sale to a buyer, per parcel.
- **Full-chain homes only**: those with a complete deed, plat, permit, sale record. Partial-chain and no-chain closings are excluded, so these are floors. Across all builders the 35K file shows 3,556 closings in 2025 against 3,249 full-chain; 2,256 against 2,046 in 2026 (Summary tab, section 6).
- **2026 is partial.** The file states no as-of date. The latest date in the readable rows is 2026-10-23 (any date column); the latest closing in `Meck_append_full_string_timeline_v1.6`/`Meck_append_builder_parent_rollup_v1.6` is 2026-10-14. Treat 2026 as January to about mid/late October.

- **2024:** the same tab has a `2024 only` column (added as `homes_sold_2024`): Northway 75, Accent Homes Carolinas 12, Copper Builders 1, Four Corners Charlotte 0, Madison Simmons Homes 0. Re-read a second time and checked against the repeat tab: identical. Year columns on the tab: Before 2000, 2000 to 2010, 2011 to 2020, 2021 to 2022, 2023 only, 2024 only, 2025 only, 2026 only.

## Coverage
- Mecklenburg County (Charlotte) only. Houston, Austin, Atlanta and Raleigh builders, and Charlotte-market builders in Iredell, York, Union, Rowan, are not in this data.
- Matched: Northway Homes 122 / 50 (exact); Copper Builders 16 / 20 (exact name; but a Raleigh/Durham builder, so Mecklenburg-only count); Accent Homes to "Accent Homes Carolinas" 10 / 1 (fuzzy); Four Corners of Charlotte to "Four Corners Charlotte" 0 / 0 (fuzzy); North State Development to "Madison Simmons Homes" 12 / 7 (fuzzy, it is the partner named in the builder string; probably not North State's own count).
- Hopper Communities, Windstone Crossing and the other Charlotte-market builders are not named anywhere in the readable text of any file.
- Top by 2026 among the 63: Northway Homes 50, Copper Builders 20, Madison Simmons (via North State, fuzzy) 7, Accent (fuzzy) 1, Four Corners 0.

## What could not be read
Drive's `read_file_content` returns about the first 1 MB of each workbook's text only; download is not allowed here, and the Sheets API refuses .xlsx. In this file the "Full Chain by Sale Year" tab was fully inside the window, but later tabs (the 30,111-row "All Homes" parcel list is cut off after the first rows) were not. In the other files only the first tabs and the start of the row-level tabs were readable:
- `Meck_append_builder_parent_rollup_v1.6` "All Homes" (6,444 builder closings, has Closing Year): readable for about 2,105 rows, alphabetical A to part of N (ends at NVR); a builder-by-year count was not computed from it. It is a cross-check source only.
- `Meck_full_string_rollup_CRM_v1.2` (Shaofei sales folder): the per-parent "Closings (mapped)" table has no year split; its parcel rows were cut off at the A's.
- `Compiled_parent_rollup_v1.2` and `Compiled_cohort_mapping_v1.2` (Mecklenburg, Catawba, Gaston) and `NC parent rollup v2` / `NC cohort I mapping v4.1`: stage-based inventory (permitted and unsold homes), no builder-by-year sold count seen; their sale-date rows were cut off.
- `Mecklenburg_Q3_Signals_v3.2`, `Parcel_Journey_Map`, `All_Plats_Combined`: signal and plat files; not sales counts. Parcel Journey Map and All Plats were not opened beyond metadata.

**To get more:** (1) Ask Deeba for a CSV or Google Sheet copy of the `All Homes` tab (columns Parent Builder, Closing Date, Closing Year) from the 35K file, to count partial-chain closings too. (2) For Houston, Austin, Atlanta, Raleigh and the Charlotte-area counties, ask whether Deeba has the same file for those counties; none is in this folder. (3) Confirm the three fuzzy names.

## Check on my own work
Re-read the 35K file from Drive a second time (new read) and re-parsed the tab; also compared the repeat on tab "Stroker Template - Full Chain". Northway 122/50, Copper Builders 16/20, Accent Homes Carolinas 10/1, Four Corners Charlotte 0/0 and NVR (Ryan Homes) 355/260 were identical in all three, and the 613 rows matched across the two reads (0 differences). Parent rows sum to the "All builders" row (3,249 and 2,046).
