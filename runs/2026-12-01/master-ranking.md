# Master ranking, 2026-12-01

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-11-30/master-ranking.csv; project statuses from runs/2026-11-30/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 85 |
| Filing older than the recency window | 97 |
| No filing date on record | 26 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 74 |
| **All** | **316** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| new filing | 177 |
| filing date now on record | 64 |
| stage date changed 2024-09-11 → 2023-07-14 | 2 |
| stalled | 2 |
| stage date changed 2026-02-10 → 2025-11-19 | 1 |
| stage date changed 2025-10-13 → 2025-07-29 | 1 |
| stage date changed 2025-09-18 → 2025-07-15 | 1 |
| stage date changed 2025-12-22 → 2025-07-03 | 1 |
| stage date changed 2025-06-30 → 2025-03-25 | 1 |
| stage date changed 2026-06-17 → 2025-01-13 | 1 |
| stage date changed 2025-09-10 → 2024-12-23 | 1 |
| stage date changed 2022-05-24 → 2022-09-26 | 1 |
| stage date changed 2022-09-28 → 2022-02-21 | 1 |
| stage date changed 2026-07-29 → 2017-12-04 | 1 |
| stage date changed 2024-12-18 → 2016-01-22 | 1 |
| stage date changed 2019-07-05 → 1958-08-11 | 1 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| Concept 8 Llc | DSLC - 1017 TRAILWOOD SUBDIVISION | new filing | up: enters the ranking |
| Ben Stout Construction | Sandhills Real Estate Development | new filing | up: enters the ranking |
| Newmark Homes | Kresston | filing date now on record (2026-08-20) | up: can be ranked by date |
| WEAVER HOMES | Sandhills Real Estate Development, LLC | new filing | up: enters the ranking |
| Massengill Design-Build | Holland Bluffs | new filing | up: enters the ranking |
| STONEMANOR HOMES | Sur | new filing | up: enters the ranking |
| America Intownhomes | Mid Lane Reserve | new filing | up: enters the ranking |
| TRIPLE A HOMES INC | Summit Terrace | new filing | up: enters the ranking |
| JR Homes | McKee Road Subdivision | new filing | up: enters the ranking |
| JR Homes | Chestnut Hill Subdivision | new filing | up: enters the ranking |
| WEAVER HOMES | Land 2020, INC | new filing | up: enters the ranking |
| Baker Residential | Parc At Bradley Farm | filing date now on record (2026-01-07) | up: can be ranked by date |
| DESIGNER CONSTRUCTION | GLENWOOD DRIVE SITE | new filing | up: enters the ranking |
| Niblock Homes | Cordera | filing date now on record (2025-12-23) | up: can be ranked by date |
| RiverWILD | Sommerset Pond | filing date now on record (2025-12-17) | up: can be ranked by date |
| Caruso Homes | Copia Pines | filing date now on record (2025-12-16) | up: can be ranked by date |
| EHT OF TEXAS | Townharbour Estates | stage date changed 2026-02-10 → 2025-11-19 | re-scored |
| Rock Service Station, LLC | Sword Development Subdivision - Old Stage Rd | new filing | up: enters the ranking |
| RiverWILD | Longleaf Village | filing date now on record (2025-08-21) | up: can be ranked by date |
| Partners in Building | Two Step Farm | stage date changed 2025-10-13 → 2025-07-29 | re-scored |
| NEW HOME INC LLC | Parkers Landing Ph 2 | filing date now on record (2025-07-16) | up: can be ranked by date |
| First America Homes | Granger Pines | stage date changed 2025-09-18 → 2025-07-15 | re-scored |
| North State Development (with Madison Simmons Homes & Communities) | Meadow Springs | stage date changed 2025-12-22 → 2025-07-03 | re-scored |
| CARROLL CONSTRUCTION HOMES | Graham'S Place Ph 1 | new filing | up: enters the ranking |
| KD RAYNA CHARLOTTE LLC | RAYNA ESTATES TOWNHOMES | filing date now on record (2025-05-27) | up: can be ranked by date |
| Houston Habitat for Humanity | Anderson Homes | filing date now on record (2025-04-07) | up: can be ranked by date |
| Newmark Homes | Wildtree | stage date changed 2025-06-30 → 2025-03-25 | re-scored |
| Niblock Homes | Brighton Park | filing date now on record (2025-03-17) | up: can be ranked by date |
| Signorelli Company | Granger Pines | filing date now on record (2025-02-25) | up: can be ranked by date |
| ZOOM HOMES LLC | Tuskegee Estates | filing date now on record (2025-01-27) | up: can be ranked by date |
| Risewell Homes | Tidwell Landing South | filing date now on record (2025-01-24) | up: can be ranked by date |
| Mcgee Huntley | Harris Farms Townhomes | new filing | up: enters the ranking |
| EHT OF TEXAS | Bridgeland Creekland Village | stage date changed 2026-06-17 → 2025-01-13 | re-scored |
| Caruso Homes | The Highlands | filing date now on record (2025-01-07) | up: can be ranked by date |
| Contempo Builder | Palmi | stage date changed 2025-09-10 → 2024-12-23 | re-scored |
| Risewell Homes | Tidwell Landing North | filing date now on record (2024-12-22) | up: can be ranked by date |
| KD RAYNA CHARLOTTE LLC | RAYNA TOWNHOUSES | filing date now on record (2024-12-12) | up: can be ranked by date |
| Orleans Homes | Christenbury Commons Townhomes | filing date now on record (2024-12-12) | up: can be ranked by date |
| Hopper Communities | CARDINAL LANDING RTAP | new filing | up: enters the ranking |
| Classica Homes | ENCLAVE AT CARRINGTON | new filing | up: enters the ranking |
| Ascot Homes | Anderson Creek | new filing | up: enters the ranking |
| Knotts Builders | MONTAGE | new filing | up: enters the ranking |
| Upright Builders | Summerlin Estates | new filing | up: enters the ranking |
| Raleigh Custom Homes Inc. | Wellington Reserve | new filing | up: enters the ranking |
| Robuck Homes | Baylee Ridge Ph 2B | new filing | up: enters the ranking |
| Four Corners of Charlotte | Woodlands Creek | new filing | up: enters the ranking |
| Massengill Design-Build | Bentwinds Bluffs | new filing | up: enters the ranking |
| Poythress Construction Co., Inc. | Summerlin Estates | new filing | up: enters the ranking |
| Caruso Homes | Blue Run Lane | new filing | up: enters the ranking |
| BRANDYWINE HOMES INC | Sanders Grove | new filing | up: enters the ranking |
| HOMES BY DICKERSON INC | The Peninsula At Cattail Ph 1 | new filing | up: enters the ranking |
| CW Audubon Two LLC | Audubon Heron Run | new filing | up: enters the ranking |
| Ben Stout Construction | Chantilly Acres | new filing | up: enters the ranking |
| Braswell Custom Homes | Sorrell Oaks | new filing | up: enters the ranking |
| Four Corners of Charlotte | Castle Heights | new filing | up: enters the ranking |
| NEW HOME INC LLC | The Preserve At Cattail Ph 1 | new filing | up: enters the ranking |
| Classica Homes | Mclean-South Shore | new filing | up: enters the ranking |
| DSLD Homes | Two Step Farm | new filing | up: enters the ranking |
| McKinley Homes | Kinsley | new filing | up: enters the ranking |
| WARDSON CONSTRUCTION INC | Carriage Farm | new filing | up: enters the ranking |

197 more in `master-events.csv`.

Rank moved on the builder's own change: 144. Shifted by others or by aging: 169. Unchanged: 3. Left the ranking: 34.

| Left the ranking | Was # | Why |
|---|---|---|
| GFO Home | 2 | not on today's sheet |
| Stylecraft | 15 | no qualifying project today (stage_not_a_fit x12, outside_lot_band x3) |
| Suwanee Preserve | 20 | not on today's sheet |
| Blackburn Group Llc | 25 | not on today's sheet |
| David Patterson Homes | 26 | not on today's sheet |
| Pacesetter Homes | 47 | not on today's sheet |
| Giddens Homes | 55 | not on today's sheet |
| United Family Homes | 57 | not on today's sheet |
| Waterford Homes | 59 | not on today's sheet |
| Scott Felder Homes | 63 | not on today's sheet |
| VALE BUILDING GROUP INC | 82 | not on today's sheet |
| Baccus Jackson Custom Builders | 88 | not on today's sheet |
| Silver Hill Homes | 91 | no qualifying project today (stage_not_a_fit x4, outside_lot_band x1) |
| Caledonia Builders | 95 | not on today's sheet |
| ROC Homes | 101 | no qualifying project today (homes_mostly_permitted x1, stage_not_a_fit x3, outside_lot_band x2) |
| Jimmy Jacobs Homes | 104 | not on today's sheet |
| Peachland Homes | 105 | not on today's sheet |
| Hoff Homes | 110 | not on today's sheet |
| JW Collection | 116 | not on today's sheet |
| Patrick Malloy Communities | 134 | not on today's sheet |
| KM Homes | 144 | not on today's sheet |
| Streetman Homes | 146 | no qualifying project today (homes_mostly_permitted x1, outside_lot_band x6, stage_not_a_fit x1) |
| Santa Rita KC, LLC | 171 | not on today's sheet |
| Aernandez Homes | 222 | not on today's sheet |
| MIDDLEBROOK LTD | 259 | not on today's sheet |
| DIONYSUS GROUP LLLP | 270 | not on today's sheet |
| Bowen & Bowen Homebuilders | 277 | not on today's sheet |
| Clark Wilson Builder | 281 | not on today's sheet |
| CMH PARKS INC | 283 | not on today's sheet |
| H4WR PHASE 1 LLC | 287 | not on today's sheet |
| HICKORY ROAD LLC | 288 | not on today's sheet |
| Jim Chapman Communities | 292 | not on today's sheet |
| PHAU ELDORADO 333 LLC | 299 | not on today's sheet |
| The Orchards Group | 305 | not on today's sheet |

Land with no plan yet: 715 parcels on the sheet; 488 belong to builders in the scored groups, 227 to 108 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.921 | CARDINAL LANDING RTAP: new filing; Mooreland Oaks: new filing; Fergus Crossing: new filing; Sherron Creek-CD Only: new filing; NORMAN PARK: filing date now on record (2011-08-30) | yes | yes | Ben Conte |
| 2 | 16 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.828 | Kresston: filing date now on record (2026-08-20); Wildtree: stage date changed 2025-06-30 → 2025-03-25; Fulbrook On Fulshear Creek: new filing | yes | yes | Michael Lipman |
| 3 | 3 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.802 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 179 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.791 | Sandhills Real Estate Development, LLC: new filing; Land 2020, INC: new filing | no | no | Michael Lipman |
| 5 | 5 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.786 | no change on the sheet | no | no HubSpot company | none |
| 6 | new | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.777 | DSLC - 1017 TRAILWOOD SUBDIVISION: new filing | no | no HubSpot company | none |
| 7 | 122 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.746 | ENCLAVE AT CARRINGTON: new filing; Mclean-South Shore: new filing; Granary Oaks: filing date now on record (2018-09-07) | yes | no | Ben Conte |
| 8 | 7 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.743 | Parkers Landing Ph 2: filing date now on record (2025-07-16); The Preserve At Cattail Ph 1: new filing; The Peninsula At Cattail Ph 2: new filing | no | yes | Ben Conte |
| 9 | 31 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.737 | Sandhills Real Estate Development: new filing; Chantilly Acres: new filing; Julia Atkinson S/D: new filing | no | no HubSpot company | none |
| 10 | 8 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.735 | Woodlands Creek: new filing; Castle Heights: new filing | no | yes | Ben Conte |
| 11 | 9 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.735 | Anderson Creek: new filing | no | yes | Michael Lipman |
| 12 | 11 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.734 | Sherwood Hills: filing date now on record (2023-06-23); Hugh Hill: filing date now on record (2018-02-27) | no | no | Michael Lipman |
| 13 | 10 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.73 | no change on the sheet | yes | yes | Ben Conte |
| 14 | new | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.72 | Holland Bluffs: new filing; Bentwinds Bluffs: new filing; Hilltop Bluffs: new filing; Carriage Farm: new filing | no | no HubSpot company | none |
| 15 | new | STONEMANOR HOMES | Houston / Harris | Sur | plat recorded, no homes started | 2026-04-17 | 9 | 0.713 | Sur: new filing; Summer Place: new filing; Alicante: new filing | no | yes | Ben Conte |
| 16 | new | TRIPLE A HOMES INC | Raleigh / Chatham | Summit Terrace | plat recorded, no homes started | 2026-04-13 | 9 | 0.701 | Summit Terrace: new filing; Ryans Crossing: new filing | yes | yes | Ben Conte |
| 17 | 12 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.681 | The Peninsula At Cattail Ph 1: new filing; Corbett Landing: stalled | no | no | none |
| 18 | 13 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.679 | Colonial Green: new filing; Park At Pinemont Annex East: stage date changed 2024-09-11 → 2023-07-14; Park At Pinemont Annex West: stage date changed 2024-09-11 → 2023-07-14; Sugarland Point: new filing | yes | yes | 488628763 |
| 19 | 164 | Robuck Homes | Raleigh / Johnston | Baylee Ridge Ph 2B | plat recorded, building homes | 2026-05-26 | 9 | 0.662 | Baylee Ridge Ph 2B: new filing; Kennebec Crossing: new filing | yes | yes | 488628763 |
| 20 | 132 | Baker Residential | Raleigh / Wake | Parc At Bradley Farm | plat recorded, no homes started | 2026-01-07 | 25 | 0.66 | Parc At Bradley Farm: filing date now on record (2026-01-07); Atwater Station: new filing | yes | yes | Michael Lipman |
| 21 | 44 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.656 | Mid Lane Reserve: new filing; Kolbe Farms: stage date changed 2024-12-18 → 2016-01-22 | no | yes | Michael Lipman |
| 22 | 111 | Niblock Homes | Charlotte / Cabarrus | Cordera | plat recorded, no homes started | 2025-12-23 | 25 | 0.654 | Cordera: filing date now on record (2025-12-23); Brighton Park: filing date now on record (2025-03-17); Red Hill: filing date now on record (2021-12-16); Cumberland: new filing; Olde Homestead: filing date now on record (2021-04-26); Kensley: filing date now on record (2019-11-13); Addison Park: filing date now on record (2019-09-24); Woodbridge: filing date now on record (2018-01-04); Hunton Forest: filing date now on record (2017-08-04); Bedford Farms: new filing; Overbrook Manor: filing date now on record (2017-02-06); Kensington: filing date now on record (2015-01-22) | no | yes | Ben Conte |
| 23 | new | DESIGNER CONSTRUCTION | Charlotte / Mecklenburg | GLENWOOD DRIVE SITE | plat recorded, no homes started | 2026-01-05 | 86 | 0.643 | GLENWOOD DRIVE SITE: new filing | no | no HubSpot company | none |
| 24 | 18 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.64 | no change on the sheet | no | yes | Michael Lipman |
| 25 | 19 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.635 | no change on the sheet | yes | yes | Ben Conte |
| 26 | 115 | RiverWILD | Raleigh / Johnston | Sommerset Pond | plat recorded, no homes started | 2025-12-17 | 21 | 0.629 | Sommerset Pond: filing date now on record (2025-12-17); Longleaf Village: filing date now on record (2025-08-21); Riverwood Ranch North: new filing; Marin Woods Ph 1: filing date now on record (2023-08-15); East River Ph 1: filing date now on record (2019-10-18) | yes | yes | Ben Conte |
| 27 | 43 | Caruso Homes | Houston / Montgomery | Copia Pines | plat recorded, no homes started | 2025-12-16 | 36 | 0.628 | Copia Pines: filing date now on record (2025-12-16); The Highlands: filing date now on record (2025-01-07); Blue Run Lane: new filing; Stonewood Ii: new filing; Colton: new filing; Madeley Creek Preserve: new filing; Timber Hollow: filing date now on record (2021-12-02) | yes | yes | Ben Conte |
| 28 | 21 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 29 | 22 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.618 | no change on the sheet | no | yes | Ben Conte |
| 30 | 23 | JSJ Builders | Raleigh / Harnett | Anderson Creek , Anderson Creek Club | plat recorded, building homes | 2026-09-24 | 14 | 0.614 | Earp Farm East: filing date now on record (2024-09-03); Powhatan Rd Tract: new filing | yes | yes | Ben Conte |
| 31 | 6 | EHT OF TEXAS | Houston / Galveston | Townharbour Estates | plat recorded, no homes started | 2025-11-19 | 11 | 0.611 | Townharbour Estates: stage date changed 2026-02-10 → 2025-11-19; Bridgeland Creekland Village: stage date changed 2026-06-17 → 2025-01-13 | no | no HubSpot company | none |
| 32 | new | BRANDYWINE HOMES INC | Raleigh / Franklin | Sanders Grove | plat recorded, building homes | 2026-02-26 | 5 | 0.609 | Sanders Grove: new filing | no | no HubSpot company | none |
| 33 | 24 | Partners in Building | Houston / Galveston | Legacy | plat recorded, building homes | 2026-02-23 | 22 | 0.604 | Two Step Farm: stage date changed 2025-10-13 → 2025-07-29 | no | no | Michael Lipman |
| 34 | 27 | BUILD RALEIGH, LLC | Raleigh / Wake | DSLC- POWELL COTTAGE COURT | plan filed, no homes started (plans in review) | 2025-12-18 | 19 | 0.599 | no change on the sheet | no | no HubSpot company | none |
| 35 | 28 | Homes by Christopher | Charlotte / York | Stonecrest Meadows | plat recorded, building homes | 2025-12-16 | 24 | 0.591 | no change on the sheet | no | no | 488628763 |
| 36 | 133 | JR Homes | Charlotte / Mecklenburg | McKee Road Subdivision | plan filed, no homes started (site work permitted) | 2026-02-18 | 6 | 0.587 | McKee Road Subdivision: new filing; Chestnut Hill Subdivision: new filing | no | no HubSpot company | none |
| 37 | 30 | CW-Audubon LLC | Houston / Brazoria | Creekhaven | plat recorded, building homes | 2026-02-09 | 20 | 0.575 | no change on the sheet | no | no HubSpot company | none |
| 38 | new | CW Audubon Two LLC | Houston / Montgomery | Audubon Heron Run | plat recorded, building homes | 2026-01-02 | 90 | 0.573 | Audubon Heron Run: new filing | no | no HubSpot company | none |
| 39 | new | Rock Service Station, LLC | Raleigh / Wake | Sword Development Subdivision - Old Stage Rd | plan filed, no homes started (bonding / platting lots) | 2025-11-03 | 9 | 0.569 | Sword Development Subdivision - Old Stage Rd: new filing | no | no HubSpot company | none |
| 40 | 33 | ICG Homes, LLC | Raleigh / Wake | Summerlin Estates | plat recorded, building homes | 2026-07-24 | 10 | 0.546 | Grandiflora: new filing; Earp Farm West: new filing; Chapel Ridge: stalled | yes | yes | Ben Conte |

Full list: `master-ranking.csv` (316 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
