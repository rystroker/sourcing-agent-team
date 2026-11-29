# Permits vs homes sold on Keenan's sheet (2026-11-29)

Source: `runs/2026-11-29/candidates.csv` (Keenan's sheet copied 2026-11-27), all 2,102 `Project (subdivided)` rows.
Definitions on the sheet (`reference/keenan-sheet.md`): `homes_permitted` = lots with a building permit;
`homes_sold` = lots sold to a first buyer.

| | Projects |
|---|---|
| Sold more than permitted | 862 |
| Sold, with zero permits on record | 506 |
| Sold fewer than permitted | 597 |
| Equal | 643 |

By county, share of projects where sold exceeds permitted: Williamson 132 of 139, Franklin 61 of 62, Iredell 51 of 54,
Forsyth 47 of 75, Montgomery 86 of 198, Johnston 39 of 103, Mecklenburg 49 of 182, Harris 68 of 397, Wake 33 of 219,
Harnett 11 of 116.

Read: the gap follows the county, not the builder. A home cannot close without a building permit, so "sold > permitted"
is a gap in the permit source for those counties (permits issued by cities or MUDs, or a short permit history), not a
builder behaviour. Until Keenan confirms the permit source per county, treat `homes_permitted` as a floor and prefer
`homes_sold` for progress. Open question for Keenan: which permit office feeds each county, and from what date.

## Correction, 2026-11-29
The sheet already explains most of this. Its Definitions tab lists missing permits as a known gap, and 506 of the 862 rows carry the note `no permits on record; stage from sales`. "Homes sold" is defined as the finished home sold to its first buyer, so lot sales to builders are not counted. What remains unexplained is 356 projects with some permits but more sales than permits (Montgomery 73, Harris 66, Mecklenburg 48, Williamson 46).
