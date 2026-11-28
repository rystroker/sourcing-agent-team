# Panel dry run: front-loaded recency (half-life 180 days), 2026-11-28

Read-only dry run on `runs/2026-11-28/call-list.csv`. Nothing in `rules/` changed. Rows re-ordered: 45 (ranked + next up that are loan-screened and dated; stale and unverified rows are not re-ranked).

Check: my rebuild of the live score reproduces the file's top 16 order in 13 of 16 places (differences are rounding in the 2-decimal component columns and the cap's tier rule).

| Curve | Day 0 | Day 90 | Day 180 | Day 365 | Day 540 | Day 730 |
|---|---|---|---|---|---|---|
| live linear | 1.00 | 0.88 | 0.75 | 0.50 | 0.26 | 0.00 |
| shadow | 1.00 | 0.71 | 0.50 | 0.25 | 0.12 | 0.06 |

Top 16 under the live curve vs shadow: 0 builder(s) leave, 0 enter.
- Leave the top 16: none
- Enter the top 16: none

Biggest movers (position among the 45 re-ranked rows):

| Builder | Days since filed | Live pos | Shadow pos |
|---|---|---|---|
| Windstone Crossing Inc | 51 | 6 | 3 |
| BUILD RALEIGH, LLC | 345 | 29 | 32 |
| PRECISION CUSTOM HOMES & RENOVATIONS | 572 | 30 | 27 |
| Hopper Communities | 131 | 5 | 7 |
| City Choice Homes | 295 | 11 | 13 |
| DSLD Homes | 513 | 26 | 24 |
| HOWARD STREET CONDOS LP | 348 | 27 | 29 |
| Scott Lee Homes | 557 | 33 | 31 |
| Spencer Lane Construction | 501 | 42 | 44 |
| Victory Builders of America | 627 | 44 | 42 |
