# Master ranking, 2026-12-15

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-14/master-ranking.csv; project statuses from runs/2026-12-14/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 123 |
| Filing older than the recency window | 109 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 83 |
| **All** | **377** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| no longer on the sheet | 3 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| CMC Enterprises | Highland Crossing replat no 1 | no longer on the sheet | leaves |
| Impression Homes | The Reserve At Smith Circle | no longer on the sheet | leaves |
| Evans Coghill Homes | The Childers Subdivision | no longer on the sheet | leaves |

Rank moved on the builder's own change: 9. Shifted by others or by aging: 362. Unchanged: 6. Left the ranking: 3.

| Left the ranking | Was # | Why |
|---|---|---|
| Phil Stone Homes | 11 | not on today's sheet |
| Tiara Homes | 35 | not on today's sheet |
| LKI Realty | 36 | not on today's sheet |

Land with no plan yet: 811 parcels on the sheet; 534 belong to builders in the scored groups, 277 to 117 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.954 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 2 | Caruso Homes | Raleigh / Wake | Green Drive Development | plan filed, no homes started (plans in review) | 2026-10-27 | 58 | 0.948 | no change on the sheet | yes | yes | Ben Conte |
| 3 | 3 | Kinger Homes | Charlotte / Mecklenburg | Dan Hood Subdivision | plan filed, no homes started (plans in review) | 2026-09-21 | 38 | 0.93 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 4 | Partners in Building | Houston / Fort Bend | Deer Run Estates | plan filed, no homes started (plans in review) | 2026-07-23 | 41 | 0.923 | no change on the sheet | no | yes | Michael Lipman |
| 5 | 5 | Robuck Homes | Raleigh / Wake | Summerdale II | plan filed, no homes started (plans in review) | 2026-10-15 | 32 | 0.912 | no change on the sheet | yes | yes | 488628763 |
| 6 | 6 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.911 | no change on the sheet | no | no HubSpot company | none |
| 7 | new | MX4 Real Estate & Investments Group / MX4 Construction | Houston / Harris | Oasis Residences | plat recorded, no homes started | 2026-11-12 | 20 | 0.907 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 8 | new | SHAIL CONSTRUCTION | Raleigh / Wake | Cottages at Wellington | plan filed, no homes started (plans in review) | 2026-08-20 | 13 | 0.903 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 9 | 7 | Riverway Homes | Houston / Harris | Estates at Knoll Street replat no 1 | plat recorded, no homes started | 2026-10-01 | 17 | 0.897 | no change on the sheet | yes | yes | Ben Conte |
| 10 | 8 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.886 | no change on the sheet | yes | yes | Michael Lipman |
| 11 | 9 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.879 | no change on the sheet | no | no HubSpot company | none |
| 12 | 10 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 13 | 12 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.869 | no change on the sheet | no | no | Michael Lipman |
| 14 | new | LAMCO CUSTOM BUILDERS | Raleigh / Harnett | Bella Brook Place | plan filed, no homes started (plans in review) | 2026-06-30 | 19 | 0.868 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 15 | new | SKYLINE HOME BUILDERS | Houston / Harris | Cullen Living | plat recorded, no homes started | 2026-08-06 | 10 | 0.861 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no | Ben Conte |
| 16 | 13 | LEMA Properties | Houston / Harris | Napoleon Gardens | plat recorded, no homes started | 2026-08-06 | 7 | 0.86 | no change on the sheet | no | no HubSpot company | none |
| 17 | 14 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.848 | no change on the sheet | yes | yes | 488628763 |
| 18 | 104 | Giddens Homes | Austin / Williamson | Scofield Farms Phase 2 | plan filed, no homes started | 2026-10-13 | 35 | 0.845 | no change on the sheet | no | no HubSpot company | none |
| 19 | 15 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.841 | no change on the sheet | no | yes | Ben Conte |
| 20 | 16 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.839 | no change on the sheet | no | yes | Michael Lipman |
| 21 | 17 | TL Hardin Group | Raleigh / Harnett | TL Hardin | plan filed, no homes started | 2026-11-03 | 5 | 0.836 | no change on the sheet | no | no | Michael Lipman |
| 22 | 89 | Exeter Building Company | Raleigh / Wake | ROSEWOOD ESTATES | plan filed, no homes started | 2026-09-04 | 9 | 0.833 | no change on the sheet | no | no HubSpot company | none |
| 23 | 18 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.825 | no change on the sheet | no | yes | none |
| 24 | 19 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.81 | no change on the sheet | yes | yes | Ben Conte |
| 25 | 20 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.808 | no change on the sheet | no | yes | Ben Conte |
| 26 | 21 | Raleigh Custom Homes | Raleigh / Wake | 2101 RESERVE LN RALEIGH 27606 | plan filed, no homes started (plan approved) | 2026-11-09 | 17 | 0.798 | no change on the sheet | no | no | none |
| 27 | new | R & A Custom Builders | Houston / Harris | Liberty Green | plan filed, no homes started (plans in review) | 2026-12-03 | 5 | 0.785 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 28 | 22 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.775 | no change on the sheet | no | no HubSpot company | none |
| 29 | 23 | JSJ Builders | Raleigh / Johnston | Earp Farm East Subdivision ( Lots # 1 thru 13 ) | plan filed, no homes started (plan approved) | 2026-09-30 | 14 | 0.766 | no change on the sheet | yes | yes | Ben Conte |
| 30 | new | CLEAR CONSTRUCTION GROUP | Raleigh / Wake | DSLC - 1013 GARDNER STREET | plan filed, no homes started (plan approved) | 2026-10-19 | 5 | 0.765 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 31 | 24 | Family Building Company | Raleigh / Orange | Subdivision - Regulated SUB26-0062 | plan filed, no homes started (plans in review) | 2026-06-30 | 10 | 0.759 | no change on the sheet | no | yes | Ben Conte |
| 32 | new | Mangum Design-Build | Raleigh / Wake | 800 STRADELLA RD RALEIGH 27614 | plan filed, no homes started (plan approved) | 2026-10-06 | 13 | 0.752 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 33 | 25 | South Creek Construction | Charlotte / Mecklenburg | Bailey's Forest Ph 1 Map 1 | plan filed, no homes started (plan approved) | 2026-09-15 | 72 | 0.745 | no change on the sheet | no | yes | Michael Lipman |
| 34 | 26 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.745 | no change on the sheet | no | yes | Michael Lipman |
| 35 | 27 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.738 | no change on the sheet | yes | no | Ben Conte |
| 36 | new | Speight Built | Raleigh / Wake | 6812 BRIXLEY CIR RALEIGH 27614 | plan filed, no homes started (plan approved) | 2026-09-21 | 21 | 0.737 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 37 | 28 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.735 | no change on the sheet | no | yes | Ben Conte |
| 38 | 29 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.733 | no change on the sheet | no | no HubSpot company | none |
| 39 | new | Veer Homes | Charlotte / Mecklenburg | Aria Townes (Sardis Road) | plan filed, no homes started (plan approved) | 2026-09-15 | 31 | 0.73 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | yes | Ben Conte |
| 40 | 30 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.723 | no change on the sheet | no | no | Michael Lipman |

Full list: `master-ranking.csv` (377 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
