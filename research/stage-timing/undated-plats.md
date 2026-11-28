# Undated Houston plats: first lot deed date (Elementix deeds)

Run 2026-11-27. Read-only. 20 rows from `undated-plats-input.csv`. Output: `undated-plats.csv`.

## Method
1. `match_entity` on builder_entity (TX). One miss (KILIMANJARO INVESTMENTS LLC); `search` found KILIMANJARO INVESTMENTS LP, similarity 1.0, accepted.
2. `get_entity_deeds`, sorted by recording date ascending, `bounds` = lat/lon +/-0.012 deg (about 1.3 km). First grantee deed in box = first lot deed; first grantor deed in box = earliest sale. Page size 5 to 25. Deed data only; no mortgages.
3. For rows with an empty box and an address: `match_address` then `get_address_transactions` (deeds, ascending, one page). Used for the 3 MRP HDFB rows, Highland, Landa Views, Granger Pines, Marbella.
4. About 51 Elementix calls. Entity calls were shared across rows with the same entity.

## Result per row (date = first grantee deed to the builder)
| County | Project | Date | Basis / note |
|---|---|---|---|
| Brazoria | The Village Sd | 2017-01-04 | box; builder already selling since 2016-12-19 |
| Fort Bend | Fulshear Lakes Hillside | 2025-12-29 | box; parcel conveyed back to seller 2026-01-12 |
| Harris | Anderson Homes | not found | 312 entity deeds, none in box |
| Harris | Bridgeland Central | not found | 5 entity deeds, none in box; address empty |
| Harris | Buckingham Place Estates | 2023-07-20 | box; low confidence, 0.9 km away |
| Harris | Buckingham Place Views | 2023-07-20 | box; same deed, low confidence |
| Harris | Landa Views | not found | box and address empty |
| Harris | Marbella At Holman | 2020-12-11 | box; selling since 2020-02-19 |
| Harris | Old Yale Villas | 2021-08-27 | box; on the plat's coordinates |
| Harris | Reynolds Landing | 2021-03-08 | box; 0.45 km away; sales from 2021-12-20 |
| Harris | Tidwell Landing North | 2021-12-15 | box; entity is LP not LLC |
| Harris | Tidwell Landing South | 2021-12-15 | box; same deed as North |
| Harris | Tuskegee Estates | not found | sales only in box (from 2023-09-15) |
| Montgomery | Chapel Run | 2020-10-06 | box; developer already selling lots |
| Montgomery | Copia Pines | 2026-10-20 | address; bulk deed from Beazer |
| Montgomery | Granger Pines | not found | no purchase deed; developer selling lots |
| Montgomery | Kresston | not found | 1 entity deed, not in box; no address |
| Montgomery | Magnolia Springs | not found | developer; on-site lots already sold |
| Montgomery | The Highlands | 2026-10-20 | address; same bulk deed |
| Montgomery | Timber Hollow | 2026-10-20 | address; same bulk deed |

## Summary
- Dated 13 of 20, not found 7.
- By county: Brazoria 1 of 1; Fort Bend 1 of 1; Harris 7 of 11; Montgomery 4 of 7.
- Dates by year: 2017 x1, 2020 x2, 2021 x4, 2023 x2, 2025 x1, 2026 x3.
- Confidence: medium-high for Old Yale and both Tidwell rows; medium for Reynolds, Marbella, Chapel Run, Fulshear; low for both Europa rows and The Village Sd; the three MRP rows are one bulk deed, not a per-plat date.
- Builder already selling lots or homes (contradicts "no homes started"):
  - Clear, on or next to the plat: Chapel Run (lots to builders since 2022-05, home listed 2026-11), Magnolia Springs (Blossom Ct lots sold 2025-06 and 2025-10), The Village Sd (12 sales since 2016-12), Reynolds Landing (Terry St sales since 2021-12).
  - Area level, not proven on the plat: Marbella (2020-02), Europa x2 (2022-10), Arcada (2019, a different subdivision), Zoom Tuskegee (2023-09), Granger Pines (2024-02, 1.1 km away).

## Caveats
- A lot deed is the builder's land acquisition, not the plat recording. The gap between the two is unknown for every row here.
- A builder-developer that platted its own land has no purchase deed to itself in the window. "Not found" for Granger Pines, Magnolia Springs and Kresston likely means builder-developed or acquired before the data starts.
- The box is 1.3 km wide. In-fill builders (Europa, Zoom, Marbella, Arcada) hold many nearby lots, so the first deed in the box may belong to another plat. Check the distance in the notes column.
- Some Zoom deeds have no coordinates and cannot be placed in any box.
- Zoom Reynolds and Zoom Tuskegee show page 1 only (5 deeds each).
- The three MRP HDFB rows share one 2026-10-20 portfolio deed from Beazer Homes; it dates a lot purchase by a capital vehicle, not the original land take-down.
- Deed `totalConsideration` is 0 on nearly all rows; no prices are used.

## Parent-session recount and county analysis (2026-11-27)

Why the plats are undated (sheet of 2026-11-24, all metros): it is county coverage, not the projects. Every plat row in Cabarrus (33), Gaston (29), Mecklenburg (6), Wake (5) and Forsyth (4) is undated, Johnston 20 of 21; Harris 11 of 17 and Montgomery 7 of 13; Iredell, Union, York, Galveston, Williamson are fully dated. Nothing else separates undated from dated rows (same lot sizes, style, zero permits and sales, addresses present, no note). By the sheet's definition a blank means neither a plat recording date nor a first lot deed was found, so the plat index is not loaded for those counties. Mecklenburg recording dates exist in Ryan's Parcel Journey Map (390 plats) but are keyed by map book and page, so they cannot be joined to the sheet by name.

Recount of `undated-plats.csv` (20 Houston rows): dated 13 (Brazoria 1 of 1, Fort Bend 1 of 1, Harris 7 of 11, Montgomery 4 of 7), not found 7. Years: 2017 x1, 2020 x2, 2021 x4, 2023 x2, 2025 x1, 2026 x3. Inside the 24-month window: 4, and three of those are one bulk lot deed from Beazer Homes to Caruso's MRP HDFB entity (2026-10-20, document 2026111498), which is a lot purchase, not a plat date. Basis: entity deeds in the site box 10, address transactions 3. Weak: both Europa rows (parcel about 0.9 km off), Marbella and Reynolds Landing (about 0.5 km). Already selling on or beside the plat (contradicts "no homes started"): Chapel Run, Magnolia Springs, The Village Sd, Reynolds Landing clearly; Marbella, Europa x2, Old Yale, Tuskegee, Granger Pines nearby but not proven on the plat.

Reading: the lot-deed fallback dates most rows but mostly to 2020-2023, so under the 24-month window they would land in "stale", not ranked, which is consistent with Ryan's recency principle. It does not replace the plat index: a lot deed is the builder's acquisition, builder-developers have none (Signorelli, Newmark rows), and the Caruso dates are a capital vehicle's bulk purchase. Keenan's plat index load for Cabarrus, Gaston, Mecklenburg, Johnston, and the Harris / Montgomery gap, remains the fix.
