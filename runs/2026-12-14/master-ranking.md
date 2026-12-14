# Master ranking, 2026-12-14

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-11/master-ranking.csv; project statuses from runs/2026-12-11/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 117 |
| Filing older than the recency window | 109 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 83 |
| **All** | **371** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| no longer on the sheet | 11 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| MX4 Real Estate & Investments Group / MX4 Construction | Oasis Residences | no longer on the sheet | leaves |
| CMC Enterprises | Highland Crossing replat no 1 | no longer on the sheet | leaves |
| CLEAR CONSTRUCTION GROUP | DSLC - 1013 GARDNER STREET | no longer on the sheet | leaves |
| Speight Built | 6812 BRIXLEY CIR RALEIGH 27614 | no longer on the sheet | leaves |
| Exeter Building Company | ROSEWOOD ESTATES | no longer on the sheet | leaves |
| Impression Homes | The Reserve At Smith Circle | no longer on the sheet | leaves |
| SKYLINE HOME BUILDERS | Cullen Living | no longer on the sheet | leaves |
| SHAIL CONSTRUCTION | DSLC - Carolina Pines Multi-Family | no longer on the sheet | leaves |
| LAMCO CUSTOM BUILDERS | Bella Brook Place | no longer on the sheet | leaves |
| Evans Coghill Homes | The Childers Subdivision | no longer on the sheet | leaves |
| Rock Service Station, LLC | Sword Development Subdivision - Old Stage Rd | no longer on the sheet | leaves |

Rank moved on the builder's own change: 1. Shifted by others or by aging: 364. Unchanged: 6. Left the ranking: 10.

| Left the ranking | Was # | Why |
|---|---|---|
| CMC Enterprises | 7 | Highland Crossing replat no 1: no longer on the sheet |
| MX4 Real Estate & Investments Group / MX4 Construction | 8 | Oasis Residences: no longer on the sheet |
| Impression Homes | 9 | The Reserve At Smith Circle: no longer on the sheet |
| SHAIL CONSTRUCTION | 12 | DSLC - Carolina Pines Multi-Family: no longer on the sheet |
| LAMCO CUSTOM BUILDERS | 16 | Bella Brook Place: no longer on the sheet |
| SKYLINE HOME BUILDERS | 18 | Cullen Living: no longer on the sheet |
| Evans Coghill Homes | 29 | The Childers Subdivision: no longer on the sheet |
| CLEAR CONSTRUCTION GROUP | 32 | DSLC - 1013 GARDNER STREET: no longer on the sheet |
| Speight Built | 36 | 6812 BRIXLEY CIR RALEIGH 27614: no longer on the sheet |
| Rock Service Station, LLC | 80 | Sword Development Subdivision - Old Stage Rd: no longer on the sheet |

Land with no plan yet: 811 parcels on the sheet; 534 belong to builders in the scored groups, 277 to 117 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.954 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 2 | Caruso Homes | Raleigh / Wake | Green Drive Development | plan filed, no homes started (plans in review) | 2026-10-27 | 58 | 0.943 | no change on the sheet | yes | yes | Ben Conte |
| 3 | 3 | Kinger Homes | Charlotte / Mecklenburg | Dan Hood Subdivision | plan filed, no homes started (plans in review) | 2026-09-21 | 38 | 0.93 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 4 | Partners in Building | Houston / Fort Bend | Deer Run Estates | plan filed, no homes started (plans in review) | 2026-07-23 | 41 | 0.927 | no change on the sheet | no | yes | Michael Lipman |
| 5 | 5 | Robuck Homes | Raleigh / Wake | Summerdale II | plan filed, no homes started (plans in review) | 2026-10-15 | 32 | 0.912 | no change on the sheet | yes | yes | 488628763 |
| 6 | 6 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.911 | no change on the sheet | no | no HubSpot company | none |
| 7 | 10 | Riverway Homes | Houston / Harris | Estates at Knoll Street replat no 1 | plat recorded, no homes started | 2026-10-01 | 17 | 0.897 | no change on the sheet | yes | yes | Ben Conte |
| 8 | 11 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.886 | no change on the sheet | yes | yes | Michael Lipman |
| 9 | 14 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.879 | no change on the sheet | no | no HubSpot company | none |
| 10 | 15 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 11 | 13 | Phil Stone Homes | Raleigh / Chatham | GOVERNORS CLUB STONEBROOK | plat recorded, no homes started | 2026-08-13 | 14 | 0.874 | no change on the sheet | no | no HubSpot company | none |
| 12 | 17 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.869 | no change on the sheet | no | no | Michael Lipman |
| 13 | 19 | LEMA Properties | Houston / Harris | Napoleon Gardens | plat recorded, no homes started | 2026-08-06 | 7 | 0.86 | no change on the sheet | no | no HubSpot company | none |
| 14 | 20 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.848 | no change on the sheet | yes | yes | 488628763 |
| 15 | 21 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.845 | no change on the sheet | no | yes | Ben Conte |
| 16 | 22 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.839 | no change on the sheet | no | yes | Michael Lipman |
| 17 | 23 | TL Hardin Group | Raleigh / Harnett | TL Hardin | plan filed, no homes started | 2026-11-03 | 5 | 0.836 | no change on the sheet | no | no | Michael Lipman |
| 18 | 25 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.825 | no change on the sheet | no | yes | none |
| 19 | 26 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.81 | no change on the sheet | yes | yes | Ben Conte |
| 20 | 27 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.808 | no change on the sheet | no | yes | Ben Conte |
| 21 | 28 | Raleigh Custom Homes | Raleigh / Wake | 2101 RESERVE LN RALEIGH 27606 | plan filed, no homes started (plan approved) | 2026-11-09 | 17 | 0.798 | no change on the sheet | no | no | none |
| 22 | 30 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.775 | no change on the sheet | no | no HubSpot company | none |
| 23 | 31 | JSJ Builders | Raleigh / Johnston | Earp Farm East Subdivision ( Lots # 1 thru 13 ) | plan filed, no homes started (plan approved) | 2026-09-30 | 14 | 0.766 | no change on the sheet | yes | yes | Ben Conte |
| 24 | 33 | Family Building Company | Raleigh / Orange | Subdivision - Regulated SUB26-0062 | plan filed, no homes started (plans in review) | 2026-06-30 | 10 | 0.759 | no change on the sheet | no | yes | Ben Conte |
| 25 | 34 | South Creek Construction | Charlotte / Mecklenburg | Bailey's Forest Ph 1 Map 1 | plan filed, no homes started (plan approved) | 2026-09-15 | 72 | 0.745 | no change on the sheet | no | yes | Michael Lipman |
| 26 | 35 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.745 | no change on the sheet | no | yes | Michael Lipman |
| 27 | 37 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.738 | no change on the sheet | yes | no | Ben Conte |
| 28 | 39 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.735 | no change on the sheet | no | yes | Ben Conte |
| 29 | 38 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.733 | no change on the sheet | no | no HubSpot company | none |
| 30 | 40 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.723 | no change on the sheet | no | no | Michael Lipman |
| 31 | 41 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.712 | no change on the sheet | no | no | none |
| 32 | 42 | TRIPLE A HOMES INC | Raleigh / Chatham | Summit Terrace | plat recorded, no homes started | 2026-04-13 | 9 | 0.688 | no change on the sheet | yes | yes | Ben Conte |
| 33 | 43 | Scott Felder Homes | Austin / Williamson | East View Terrace | plat recorded, building homes | 2026-07-15 | 95 | 0.684 | no change on the sheet | no | yes | Ben Conte |
| 34 | 44 | RiverWILD | Raleigh / Johnston | Country Store Meadows Subdivision | plan filed, no homes started (plan approved) | 2026-07-02 | 44 | 0.677 | no change on the sheet | yes | yes | Michael Lipman |
| 35 | 45 | Tiara Homes | Raleigh / Chatham | Hickory Mountain Reserve First Plat 7-27-2026 | plan filed, no homes started (plan approved) | 2026-07-27 | 48 | 0.674 | no change on the sheet | no | no HubSpot company | none |
| 36 | 46 | LKI Realty | Charlotte / Mecklenburg | 7235 THERMAL FDP | plan filed, no homes started (plan approved) | 2026-07-15 | 56 | 0.659 | no change on the sheet | no | no HubSpot company | none |
| 37 | 47 | Sangster Investments | Charlotte / Cabarrus | Church Street N Townhomes (unit 5) | plat recorded, no homes started | 2026-04-06 | 9 | 0.654 | no change on the sheet | no | no | none |
| 38 | 48 | Northway Homes | Charlotte / Mecklenburg | Blacksmith Simple EC plan | plan filed, no homes started (plan approved) | 2026-09-08 | 31 | 0.653 | no change on the sheet | yes | yes | Michael Lipman |
| 39 | 49 | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.645 | no change on the sheet | no | no | none |
| 40 | 50 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.626 | no change on the sheet | no | yes | Michael Lipman |

Full list: `master-ranking.csv` (371 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
