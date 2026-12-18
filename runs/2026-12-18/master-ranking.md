# Master ranking, 2026-12-18

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-17/master-ranking.csv; project statuses from runs/2026-12-17/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 121 |
| Filing older than the recency window | 109 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 83 |
| **All** | **375** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| no longer on the sheet | 5 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| Giddens Homes | Scofield Farms Phase 2 | no longer on the sheet | leaves |
| Mangum Design-Build | 800 STRADELLA RD RALEIGH 27614 | no longer on the sheet | leaves |
| Veer Homes | Aria Townes (Sardis Road) | no longer on the sheet | leaves |
| CMC Enterprises | Highland Crossing replat no 1 | no longer on the sheet | leaves |
| Evans Coghill Homes | The Childers Subdivision | no longer on the sheet | leaves |

Rank moved on the builder's own change: 4. Shifted by others or by aging: 369. Unchanged: 2. Left the ranking: 2.

| Left the ranking | Was # | Why |
|---|---|---|
| Mangum Design-Build | 28 | 800 STRADELLA RD RALEIGH 27614: no longer on the sheet |
| Veer Homes | 34 | Aria Townes (Sardis Road): no longer on the sheet |

Land with no plan yet: 811 parcels on the sheet; 534 belong to builders in the scored groups, 277 to 117 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.954 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 2 | Caruso Homes | Raleigh / Wake | Green Drive Development | plan filed, no homes started (plans in review) | 2026-10-27 | 58 | 0.952 | no change on the sheet | yes | yes | Ben Conte |
| 3 | 230 | Rockhaven Homes | Atlanta / Forsyth | Etowah Landing Phase 3 | plan filed, no homes started (plans in review) | 2026-08-25 | 97 | 0.949 | no change on the sheet | no | no | 488628763 |
| 4 | 3 | Kinger Homes | Charlotte / Mecklenburg | Dan Hood Subdivision | plan filed, no homes started (plans in review) | 2026-09-21 | 38 | 0.93 | no change on the sheet | yes | yes | Ben Conte |
| 5 | 4 | Partners in Building | Houston / Fort Bend | Deer Run Estates | plan filed, no homes started (plans in review) | 2026-07-23 | 41 | 0.923 | no change on the sheet | no | yes | Michael Lipman |
| 6 | 5 | Robuck Homes | Raleigh / Wake | Summerdale II | plan filed, no homes started (plans in review) | 2026-10-15 | 32 | 0.912 | no change on the sheet | yes | yes | 488628763 |
| 7 | 6 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.911 | no change on the sheet | no | no HubSpot company | none |
| 8 | 7 | SHAIL CONSTRUCTION | Raleigh / Wake | Cottages at Wellington | plan filed, no homes started (plans in review) | 2026-08-20 | 13 | 0.903 | no change on the sheet | no | no HubSpot company | none |
| 9 | 8 | Impression Homes | Charlotte / Mecklenburg | The Reserve At Smith Circle | plan filed, no homes started (plans in review) | 2026-08-24 | 12 | 0.901 | no change on the sheet | no | no HubSpot company | none |
| 10 | 9 | Riverway Homes | Houston / Harris | Estates at Knoll Street replat no 1 | plat recorded, no homes started | 2026-10-01 | 17 | 0.895 | no change on the sheet | yes | yes | Ben Conte |
| 11 | 96 | Risewell Homes | Houston / Montgomery | The Canopies Sec 6 | plan filed, no homes started | 2026-11-19 | 82 | 0.892 | no change on the sheet | no | no | Ben Conte |
| 12 | 10 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.886 | no change on the sheet | yes | yes | Michael Lipman |
| 13 | new | Adeo Homes | Houston / Harris | Braeswood Park Estate | plat recorded, no homes started | 2026-09-03 | 5 | 0.879 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 14 | 11 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.877 | no change on the sheet | no | no HubSpot company | none |
| 15 | 12 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 16 | 13 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.865 | no change on the sheet | no | no | Michael Lipman |
| 17 | 14 | SKYLINE HOME BUILDERS | Houston / Harris | Cullen Living | plat recorded, no homes started | 2026-08-06 | 10 | 0.857 | no change on the sheet | no | yes | Ben Conte |
| 18 | 48 | Gracepoint Homes | Houston / Montgomery | Kresston Sec 14 | plan filed, no homes started | 2026-11-19 | 54 | 0.856 | no change on the sheet | no | yes | Ben Conte |
| 19 | 16 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.843 | no change on the sheet | yes | yes | 488628763 |
| 20 | 18 | TL Hardin Group | Raleigh / Harnett | TL Hardin | plan filed, no homes started | 2026-11-03 | 5 | 0.836 | no change on the sheet | no | no | Michael Lipman |
| 21 | 17 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.836 | no change on the sheet | no | yes | Ben Conte |
| 22 | 19 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.835 | no change on the sheet | no | yes | Michael Lipman |
| 23 | 20 | Exeter Building Company | Raleigh / Wake | ROSEWOOD ESTATES | plan filed, no homes started | 2026-09-04 | 9 | 0.833 | no change on the sheet | no | no HubSpot company | none |
| 24 | new | Marbella Homes | Houston / Harris | Winzer Heights | plat recorded, no homes started | 2026-10-01 | 39 | 0.825 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | yes | none |
| 25 | 21 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.825 | no change on the sheet | no | yes | none |
| 26 | 23 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.808 | no change on the sheet | no | yes | Ben Conte |
| 27 | 22 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.805 | no change on the sheet | yes | yes | Ben Conte |
| 28 | 24 | Raleigh Custom Homes | Raleigh / Wake | 2101 RESERVE LN RALEIGH 27606 | plan filed, no homes started (plan approved) | 2026-11-09 | 17 | 0.791 | no change on the sheet | no | no | none |
| 29 | 25 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.769 | no change on the sheet | no | no HubSpot company | none |
| 30 | 26 | JSJ Builders | Raleigh / Johnston | Earp Farm East Subdivision ( Lots # 1 thru 13 ) | plan filed, no homes started (plan approved) | 2026-09-30 | 14 | 0.762 | no change on the sheet | yes | yes | Ben Conte |
| 31 | 27 | Family Building Company | Raleigh / Orange | Subdivision - Regulated SUB26-0062 | plan filed, no homes started (plans in review) | 2026-06-30 | 10 | 0.755 | no change on the sheet | no | yes | Ben Conte |
| 32 | 29 | South Creek Construction | Charlotte / Mecklenburg | Bailey's Forest Ph 1 Map 1 | plan filed, no homes started (plan approved) | 2026-09-15 | 72 | 0.741 | no change on the sheet | no | yes | Michael Lipman |
| 33 | 30 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.74 | no change on the sheet | no | yes | Michael Lipman |
| 34 | new | Marquis Homes / Snyder Hankins Custom Homes | Raleigh / Wake | Averette Reserve Subdivision | plan filed, no homes started | 2026-10-14 | 31 | 0.739 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 35 | 31 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.733 | no change on the sheet | yes | no | Ben Conte |
| 36 | 33 | Speight Built | Raleigh / Wake | 6812 BRIXLEY CIR RALEIGH 27614 | plan filed, no homes started (plan approved) | 2026-09-21 | 21 | 0.731 | no change on the sheet | no | no HubSpot company | none |
| 37 | 35 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.729 | no change on the sheet | no | no HubSpot company | none |
| 38 | 32 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.728 | no change on the sheet | no | yes | Ben Conte |
| 39 | 36 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.716 | no change on the sheet | no | no | Michael Lipman |
| 40 | 37 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.712 | no change on the sheet | no | no | none |

Full list: `master-ranking.csv` (375 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
