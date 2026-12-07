# Master ranking, 2026-12-07

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-04/master-ranking.csv; project statuses from runs/2026-12-04/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 113 |
| Filing older than the recency window | 110 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 35 |
| Land with no plan yet, older deed or no deed date | 81 |
| **All** | **367** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

No new filings and no status changes on the sheet. Rank moves come from aging, new loan-screen or HubSpot results, a market added to the run, or a rule change.

Rank moved on the builder's own change: 0. Shifted by others or by aging: 129. Unchanged: 238. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 535 belong to builders in the scored groups, 276 to 116 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.917 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 1 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.915 | no change on the sheet | no | no HubSpot company | none |
| 3 | 2 | JR Homes | Charlotte / Union | Chateau Estates | plan filed, no homes started (plans in review) | 2026-10-05 | 14 | 0.876 | no change on the sheet | no | no HubSpot company | none |
| 4 | 4 | GFO Home | Austin / Williamson | Lariat Secs | plat recorded, no homes started | 2026-09-29 | 11 | 0.861 | no change on the sheet | no | no | Michael Lipman |
| 5 | 5 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.826 | no change on the sheet | no | no HubSpot company | none |
| 6 | 7 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.826 | no change on the sheet | no | no HubSpot company | none |
| 7 | 6 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.821 | no change on the sheet | yes | yes | Michael Lipman |
| 8 | 14 | Niblock Homes | Charlotte / Cabarrus | Cumberland (Niblock), plats 109-94 and 109-95 | plat recorded, no homes started | 2026-06-08 | 47 | 0.8 | no change on the sheet | no | yes | Ben Conte |
| 9 | 9 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.795 | no change on the sheet | yes | yes | Ben Conte |
| 10 | 10 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.794 | no change on the sheet | no | yes | Ben Conte |
| 11 | 8 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.788 | no change on the sheet | no | yes | Michael Lipman |
| 12 | 11 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.785 | no change on the sheet | no | no | Michael Lipman |
| 13 | 12 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.782 | no change on the sheet | no | no HubSpot company | none |
| 14 | 13 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.772 | no change on the sheet | no | no HubSpot company | none |
| 15 | 15 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.742 | no change on the sheet | yes | no | Ben Conte |
| 16 | 16 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.731 | no change on the sheet | no | yes | Ben Conte |
| 17 | 17 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.73 | no change on the sheet | yes | yes | Ben Conte |
| 18 | 18 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.729 | no change on the sheet | no | no | Michael Lipman |
| 19 | 21 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.723 | no change on the sheet | no | yes | Michael Lipman |
| 20 | 19 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.719 | no change on the sheet | no | no | none |
| 21 | 20 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.715 | no change on the sheet | no | no HubSpot company | none |
| 22 | 22 | STONEMANOR HOMES | Houston / Harris | Sur | plat recorded, no homes started | 2026-04-17 | 9 | 0.707 | no change on the sheet | no | yes | Ben Conte |
| 23 | 23 | TRIPLE A HOMES INC | Raleigh / Chatham | Summit Terrace | plat recorded, no homes started | 2026-04-13 | 9 | 0.694 | no change on the sheet | yes | yes | Ben Conte |
| 24 | 24 | Scott Felder Homes | Austin / Williamson | East View Terrace | plat recorded, building homes | 2026-07-15 | 95 | 0.689 | no change on the sheet | no | yes | Ben Conte |
| 25 | 25 | Better Path Homes | Charlotte / Cabarrus | Better Path Subdivision (Kerr St NW) | plat recorded, no homes started | 2026-03-30 | 5 | 0.679 | no change on the sheet | yes | yes | Ben Conte |
| 26 | 31 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.675 | no change on the sheet | yes | yes | 488628763 |
| 27 | 26 | Sangster Investments | Charlotte / Cabarrus | Church Street N Townhomes (unit 5) | plat recorded, no homes started | 2026-04-06 | 9 | 0.672 | no change on the sheet | no | no | none |
| 28 | 28 | Olympia & Wright Homes | Charlotte / Cabarrus | Olympia & Wright at Maiden (440 Maiden Ln SW) | plan filed, no homes started (plan approved) | 2026-03-24 | 5 | 0.66 | no change on the sheet | no | yes | Ben Conte |
| 29 | 27 | Robuck Homes | Raleigh / Johnston | Baylee Ridge Ph 2B | plat recorded, building homes | 2026-05-26 | 9 | 0.658 | no change on the sheet | yes | yes | 488628763 |
| 30 | 29 | Risewell Homes | Austin / Williamson | Bluffview | plat recorded, no homes started | 2026-02-04 | 20 | 0.656 | no change on the sheet | no | no | Ben Conte |
| 31 | 32 | Baker Residential | Raleigh / Wake | Parc At Bradley Farm | plat recorded, no homes started | 2026-01-07 | 25 | 0.655 | no change on the sheet | yes | yes | Michael Lipman |
| 32 | 30 | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.649 | no change on the sheet | no | no | none |
| 33 | 33 | DESIGNER CONSTRUCTION | Charlotte / Mecklenburg | GLENWOOD DRIVE SITE | plat recorded, no homes started | 2026-01-05 | 86 | 0.636 | no change on the sheet | no | no HubSpot company | none |
| 34 | 34 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.633 | no change on the sheet | no | yes | Michael Lipman |
| 35 | 35 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.628 | no change on the sheet | yes | yes | Ben Conte |
| 36 | 36 | Suwanee Preserve | Atlanta / Forsyth | Suwanee Preserves | plat recorded, building homes | 2026-05-08 | 21 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 37 | 47 | RiverWILD | Raleigh / Johnston | Sommerset Pond | plat recorded, no homes started | 2025-12-17 | 21 | 0.622 | no change on the sheet | yes | yes | Ben Conte |
| 38 | 44 | Caruso Homes | Houston / Montgomery | Copia Pines | plat recorded, no homes started | 2025-12-16 | 36 | 0.621 | no change on the sheet | yes | yes | Ben Conte |
| 39 | 37 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.62 | no change on the sheet | no | no HubSpot company | none |
| 40 | 38 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.613 | no change on the sheet | no | yes | Ben Conte |

Full list: `master-ranking.csv` (367 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
