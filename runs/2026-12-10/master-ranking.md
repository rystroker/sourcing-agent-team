# Master ranking, 2026-12-10

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-09/master-ranking.csv; project statuses from runs/2026-12-09/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 134 |
| Filing older than the recency window | 108 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 82 |
| **All** | **386** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

| Event | Projects |
|---|---|
| new filing | 6 |

| Builder | Project | What changed | Effect on rank |
|---|---|---|---|
| Deep Roots Group | Riverbrook | new filing | up: enters the ranking |
| New Life Developers | Kannapolis SW Sect 4 (Plat A & B) | new filing | up: enters the ranking |
| Brookwood Home Building & Remodeling | Hannah's Meadow Ph 1 | new filing | up: enters the ranking |
| DIO Custom Homes | Corinth Church Road Subdivision | new filing | up: enters the ranking |
| Pinnacle Homes USA | Providence Road Subdivision | new filing | up: enters the ranking |
| Pinnacle Homes USA | Mills Harris Estates | new filing | up: enters the ranking |

Rank moved on the builder's own change: 22. Shifted by others or by aging: 362. Unchanged: 2. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 535 belong to builders in the scored groups, 276 to 116 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.957 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 42 | Caruso Homes | Raleigh / Wake | Green Drive Development | plan filed, no homes started (plans in review) | 2026-10-27 | 58 | 0.934 | no change on the sheet | yes | yes | Ben Conte |
| 3 | new | Kinger Homes | Charlotte / Mecklenburg | Dan Hood Subdivision | plan filed, no homes started (plans in review) | 2026-09-21 | 38 | 0.93 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | yes | yes | Ben Conte |
| 4 | 53 | Partners in Building | Houston / Fort Bend | Deer Run Estates | plan filed, no homes started (plans in review) | 2026-07-23 | 41 | 0.927 | no change on the sheet | no | no | Michael Lipman |
| 5 | 3 | JR Homes | Charlotte / Union | Chateau Estates | plan filed, no homes started (plans in review) | 2026-10-05 | 14 | 0.916 | no change on the sheet | no | no HubSpot company | none |
| 6 | 29 | Robuck Homes | Raleigh / Wake | Summerdale II | plan filed, no homes started (plans in review) | 2026-10-15 | 32 | 0.912 | no change on the sheet | yes | yes | 488628763 |
| 7 | 1 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.911 | no change on the sheet | no | no HubSpot company | none |
| 8 | new | CMC Enterprises | Houston / Harris | Highland Crossing replat no 1 | plat recorded, no homes started | 2026-11-12 | 18 | 0.909 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 9 | new | MX4 Real Estate & Investments Group / MX4 Construction | Houston / Harris | Oasis Residences | plat recorded, no homes started | 2026-11-12 | 20 | 0.909 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 10 | new | SHAIL CONSTRUCTION | Raleigh / Wake | Cottages at Wellington | plan filed, no homes started (plans in review) | 2026-08-20 | 13 | 0.903 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 11 | new | Impression Homes | Charlotte / Mecklenburg | The Reserve At Smith Circle | plan filed, no homes started (plans in review) | 2026-08-24 | 12 | 0.901 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 12 | 158 | Riverway Homes | Houston / Harris | Estates at Knoll Street replat no 1 | plat recorded, no homes started | 2026-10-01 | 17 | 0.897 | no change on the sheet | yes | yes | Ben Conte |
| 13 | 6 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.888 | no change on the sheet | yes | yes | Michael Lipman |
| 14 | 7 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.886 | no change on the sheet | no | no HubSpot company | none |
| 15 | new | Phil Stone Homes | Raleigh / Chatham | GOVERNORS CLUB STONEBROOK | plat recorded, no homes started | 2026-08-13 | 14 | 0.88 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 16 | new | LAMCO CUSTOM BUILDERS | Raleigh / Harnett | Bella Brook Place | plan filed, no homes started (plans in review) | 2026-06-30 | 19 | 0.877 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 17 | 5 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 18 | new | Heaven Dream Homes | Houston / Harris | Telge OST Development | plat recorded, no homes started | 2026-08-06 | 14 | 0.869 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 19 | 12 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.869 | no change on the sheet | no | no | Michael Lipman |
| 20 | new | SKYLINE HOME BUILDERS | Houston / Harris | Cullen Living | plat recorded, no homes started | 2026-08-06 | 10 | 0.868 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 21 | 10 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.852 | no change on the sheet | no | yes | Ben Conte |
| 22 | 27 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.852 | no change on the sheet | yes | yes | 488628763 |
| 23 | 11 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.846 | no change on the sheet | no | yes | Michael Lipman |
| 24 | new | TL Hardin Group | Raleigh / Harnett | TL Hardin | plan filed, no homes started | 2026-11-03 | 5 | 0.836 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no | Michael Lipman |
| 25 | 95 | Exeter Building Company | Raleigh / Wake | ROSEWOOD ESTATES | plan filed, no homes started | 2026-09-04 | 9 | 0.833 | no change on the sheet | no | no HubSpot company | none |
| 26 | 8 | Niblock Homes | Charlotte / Cabarrus | Cumberland (Niblock), plats 109-94 and 109-95 | plat recorded, no homes started | 2026-06-08 | 47 | 0.831 | no change on the sheet | no | yes | Ben Conte |
| 27 | 80 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.825 | no change on the sheet | no | yes | none |
| 28 | 18 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.81 | no change on the sheet | yes | yes | Ben Conte |
| 29 | 14 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.808 | no change on the sheet | no | yes | Ben Conte |
| 30 | new | Raleigh Custom Homes | Raleigh / Wake | 2101 RESERVE LN RALEIGH 27606 | plan filed, no homes started (plan approved) | 2026-11-09 | 17 | 0.807 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no | none |
| 31 | new | Evans Coghill Homes | Charlotte / Mecklenburg | The Childers Subdivision | plan filed, no homes started | 2026-06-12 | 13 | 0.783 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 32 | 13 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.775 | no change on the sheet | no | no HubSpot company | none |
| 33 | 45 | JSJ Builders | Raleigh / Johnston | Earp Farm East Subdivision ( Lots # 1 thru 13 ) | plan filed, no homes started (plan approved) | 2026-09-30 | 14 | 0.775 | no change on the sheet | yes | yes | Ben Conte |
| 34 | new | CLEAR CONSTRUCTION GROUP | Raleigh / Wake | DSLC - 1013 GARDNER STREET | plan filed, no homes started (plan approved) | 2026-10-19 | 5 | 0.773 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 35 | 24 | Family Building Company | Raleigh / Orange | Subdivision - Regulated SUB26-0062 | plan filed, no homes started (plans in review) | 2026-06-30 | 10 | 0.768 | no change on the sheet | no | yes | Ben Conte |
| 36 | 19 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.754 | no change on the sheet | no | yes | Michael Lipman |
| 37 | new | South Creek Construction | Charlotte / Mecklenburg | Bailey's Forest Ph 1 Map 1 | plan filed, no homes started (plan approved) | 2026-09-15 | 72 | 0.75 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | yes | Michael Lipman |
| 38 | new | Speight Built | Raleigh / Wake | 6812 BRIXLEY CIR RALEIGH 27614 | plan filed, no homes started (plan approved) | 2026-09-21 | 21 | 0.742 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 39 | 15 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.742 | no change on the sheet | yes | no | Ben Conte |
| 40 | 16 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.739 | no change on the sheet | no | yes | Ben Conte |

Full list: `master-ranking.csv` (386 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
