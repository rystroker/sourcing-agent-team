## Population per stage key, Houston + Charlotte (sheet snapshot 2026-11-24)

| stage key | rows | dated | in 10-70 lot band | dated and filed <= 365 d | <= 730 d | median days since entered (dated) | lat/lon |
|---|---|---|---|---|---|---|---|
| plan_review | 5 | 5 | 5 | 3 | 4 | 271 | 0 |
| plan_sitework | 3 | 3 | 2 | 2 | 3 | 140 | 0 |
| plan_bonding | 5 | 5 | 5 | 4 | 5 | 123 | 0 |
| plat | 118 | 29 | 115 | 4 | 11 | 1518 | 118 |
| plat_started | 29 | 29 | 28 | 12 | 24 | 477 | 29 |
| building | 207 | 207 | 201 | 18 | 57 | 1218 | 207 |

Notes: `entered_stage_on` is the first filing for plan rows, the plat recording date for `plat`, and the FIRST PERMIT OR SALE date for `plat_started` and `building` (reference/keenan-sheet.md). 89 of 118 `plat` rows have no date (note blank): their plat date is not on the sheet.

## Today's three-part Elementix loan screen by stage key (runs/2026-11-27/decisions-loan.csv, checked 2026-11-27)

| stage key | screened | drop (site-tied loan) | keep (clean) | unsure | of which filed <= 730 d: screened / drop / unsure |
|---|---|---|---|---|---|
| plan_review | 4 | 0 | 2 | 2 | 3 / 0 / 2 |
| plan_sitework | 0 | | | | not screened today |
| plan_bonding | 2 | 0 | 0 | 2 | 2 / 0 / 2 |
| plat | 22 | 4 | 16 | 2 | 8 / 2 / 0 |
| plat_started | 14 | 3 | 8 | 3 | 14 / 3 / 3 |
| building | 13 | 5 | 8 | 0 | 13 / 5 / 0 |
