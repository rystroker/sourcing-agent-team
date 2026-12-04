# Master ranking, 2026-12-04

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-03/master-ranking.csv; project statuses from runs/2026-12-03/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 115 |
| Filing older than the recency window | 108 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 35 |
| Land with no plan yet, older deed or no deed date | 81 |
| **All** | **367** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| new filing | 2 |
| no longer on the sheet | 2 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| SSC | Roberta Road Townhomes (2615 Roberta Rd) | new filing | up: enters the ranking |
| Deep Roots Group | Riverbrook | new filing | up: enters the ranking |
| SSC LLC | Roberta Road Townhomes (2615 Roberta Rd) | no longer on the sheet | leaves |
| Deep Roots Group LLC | Riverbrook | no longer on the sheet | leaves |

Rank moved on the builder's own change: 2. Shifted by others or by aging: 69. Unchanged: 296. Left the ranking: 2.

| Left the ranking | Was # | Why |
|---|---|---|
| SSC LLC | 1 | Roberta Road Townhomes (2615 Roberta Rd): no longer on the sheet |
| Deep Roots Group LLC | 69 | Riverbrook: no longer on the sheet |

Land with no plan yet: 811 parcels on the sheet; 535 belong to builders in the scored groups, 276 to 116 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | new | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.92 | Roberta Road Townhomes (2615 Roberta Rd): new filing | no | no HubSpot company | none |
| 2 | 2 | JR Homes | Charlotte / Union | Chateau Estates | plan filed, no homes started (plans in review) | 2026-10-05 | 14 | 0.87 | no change on the sheet | no | no HubSpot company | none |
| 3 | 3 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.868 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 4 | GFO Home | Austin / Williamson | Lariat Secs | plat recorded, no homes started | 2026-09-29 | 11 | 0.861 | no change on the sheet | no | no | Michael Lipman |
| 5 | 12 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.827 | no change on the sheet | no | no HubSpot company | none |
| 6 | 5 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.821 | no change on the sheet | yes | yes | Michael Lipman |
| 7 | 6 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.819 | no change on the sheet | no | no HubSpot company | none |
| 8 | 14 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.795 | no change on the sheet | no | yes | Michael Lipman |
| 9 | 7 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.795 | no change on the sheet | yes | yes | Ben Conte |
| 10 | 15 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.793 | no change on the sheet | no | yes | Ben Conte |
| 11 | 8 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.789 | no change on the sheet | no | no | Michael Lipman |
| 12 | 9 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.782 | no change on the sheet | no | no HubSpot company | none |
| 13 | 10 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.772 | no change on the sheet | no | no HubSpot company | none |
| 14 | 18 | Niblock Homes | Charlotte / Cabarrus | Cumberland (Niblock), plats 109-94 and 109-95 | plat recorded, no homes started | 2026-06-08 | 47 | 0.762 | no change on the sheet | no | yes | Ben Conte |
| 15 | 11 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.742 | no change on the sheet | yes | no | Ben Conte |
| 16 | 13 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.731 | no change on the sheet | no | yes | Ben Conte |
| 17 | 16 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.73 | no change on the sheet | yes | yes | Ben Conte |
| 18 | 17 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.729 | no change on the sheet | no | no | Michael Lipman |
| 19 | 23 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.724 | no change on the sheet | no | no | none |
| 20 | 19 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.716 | no change on the sheet | no | no HubSpot company | none |
| 21 | 30 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.714 | no change on the sheet | no | yes | Michael Lipman |
| 22 | 20 | STONEMANOR HOMES | Houston / Harris | Sur | plat recorded, no homes started | 2026-04-17 | 9 | 0.707 | no change on the sheet | no | yes | Ben Conte |
| 23 | 21 | TRIPLE A HOMES INC | Raleigh / Chatham | Summit Terrace | plat recorded, no homes started | 2026-04-13 | 9 | 0.701 | no change on the sheet | yes | yes | Ben Conte |
| 24 | 22 | Scott Felder Homes | Austin / Williamson | East View Terrace | plat recorded, building homes | 2026-07-15 | 95 | 0.693 | no change on the sheet | no | yes | Ben Conte |
| 25 | 27 | Better Path Homes | Charlotte / Cabarrus | Better Path Subdivision (Kerr St NW) | plat recorded, no homes started | 2026-03-30 | 5 | 0.686 | no change on the sheet | yes | yes | Ben Conte |
| 26 | 24 | Sangster Investments | Charlotte / Cabarrus | Church Street N Townhomes (unit 5) | plat recorded, no homes started | 2026-04-06 | 9 | 0.676 | no change on the sheet | no | no | none |
| 27 | 26 | Robuck Homes | Raleigh / Johnston | Baylee Ridge Ph 2B | plat recorded, building homes | 2026-05-26 | 9 | 0.662 | no change on the sheet | yes | yes | 488628763 |
| 28 | 51 | Olympia & Wright Homes | Charlotte / Cabarrus | Olympia & Wright at Maiden (440 Maiden Ln SW) | plan filed, no homes started (plan approved) | 2026-03-24 | 5 | 0.662 | no change on the sheet | no | yes | Ben Conte |
| 29 | 25 | Risewell Homes | Austin / Williamson | Bluffview | plat recorded, no homes started | 2026-02-04 | 20 | 0.656 | no change on the sheet | no | no | Ben Conte |
| 30 | 28 | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.654 | no change on the sheet | no | no | none |
| 31 | 29 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.644 | no change on the sheet | yes | yes | 488628763 |
| 32 | 31 | Baker Residential | Raleigh / Wake | Parc At Bradley Farm | plat recorded, no homes started | 2026-01-07 | 25 | 0.643 | no change on the sheet | yes | yes | Michael Lipman |
| 33 | 32 | DESIGNER CONSTRUCTION | Charlotte / Mecklenburg | GLENWOOD DRIVE SITE | plat recorded, no homes started | 2026-01-05 | 86 | 0.636 | no change on the sheet | no | no HubSpot company | none |
| 34 | 33 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.633 | no change on the sheet | no | yes | Michael Lipman |
| 35 | 34 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.633 | no change on the sheet | yes | yes | Ben Conte |
| 36 | 35 | Suwanee Preserve | Atlanta / Forsyth | Suwanee Preserves | plat recorded, building homes | 2026-05-08 | 21 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 37 | 36 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.622 | no change on the sheet | no | no HubSpot company | none |
| 38 | 37 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.613 | no change on the sheet | no | yes | Ben Conte |
| 39 | 38 | Stylecraft | Austin / Williamson | Rancho San Gabriel | plat recorded, no homes started | 2025-12-11 | 71 | 0.611 | no change on the sheet | yes | no | 488628763 |
| 40 | 39 | EHT OF TEXAS | Houston / Galveston | Townharbour Estates | plat recorded, no homes started | 2025-11-19 | 11 | 0.611 | no change on the sheet | no | no HubSpot company | none |

Full list: `master-ranking.csv` (367 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
