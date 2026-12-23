# Master ranking, 2026-12-23

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-22/master-ranking.csv; project statuses from runs/2026-12-22/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 147 |
| Filing older than the recency window | 109 |
| No filing date on record | 29 |
| Land with no plan yet, latest deed inside the recency window | 34 |
| Land with no plan yet, older deed or no deed date | 83 |
| **All** | **402** |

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

Rank moved on the builder's own change: 8. Shifted by others or by aging: 392. Unchanged: 2. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 534 belong to builders in the scored groups, 277 to 117 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Caruso Homes | Raleigh / Wake | Green Drive Development | plan filed, no homes started (plans in review) | 2026-10-27 | 58 | 0.957 | no change on the sheet | yes | not checked | Ben Conte |
| 2 | 3 | Rockhaven Homes | Atlanta / Forsyth | Etowah Landing Phase 3 | plan filed, no homes started (plans in review) | 2026-08-25 | 97 | 0.949 | no change on the sheet | no | not checked | 488628763 |
| 3 | 4 | Kinger Homes | Charlotte / Mecklenburg | Dan Hood Subdivision | plan filed, no homes started (plans in review) | 2026-09-21 | 38 | 0.93 | no change on the sheet | yes | not checked | Ben Conte |
| 4 | 5 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.929 | no change on the sheet | yes | not checked | Michael Lipman |
| 5 | 6 | Partners in Building | Houston / Fort Bend | Deer Run Estates | plan filed, no homes started (plans in review) | 2026-07-23 | 41 | 0.914 | no change on the sheet | no | not checked | Michael Lipman |
| 6 | 7 | Robuck Homes | Raleigh / Wake | Summerdale II | plan filed, no homes started (plans in review) | 2026-10-15 | 32 | 0.912 | no change on the sheet | yes | not checked | 488628763 |
| 7 | 9 | SHAIL CONSTRUCTION | Raleigh / Wake | Cottages at Wellington | plan filed, no homes started (plans in review) | 2026-08-20 | 13 | 0.903 | no change on the sheet | no | no HubSpot company | none |
| 8 | 10 | Impression Homes | Charlotte / Mecklenburg | The Reserve At Smith Circle | plan filed, no homes started (plans in review) | 2026-08-24 | 12 | 0.901 | no change on the sheet | no | not checked | Ben Conte |
| 9 | 11 | Riverway Homes | Houston / Harris | Estates at Knoll Street replat no 1 | plat recorded, no homes started | 2026-10-01 | 17 | 0.895 | no change on the sheet | yes | not checked | Ben Conte |
| 10 | 12 | Risewell Homes | Houston / Montgomery | The Canopies Sec 6 | plan filed, no homes started | 2026-11-19 | 82 | 0.892 | no change on the sheet | no | not checked | Ben Conte |
| 11 | new | Bridgeport Homes | Raleigh / Harnett | ATLANTIS HOMEBUYERS LLC (MIN/A) | plat recorded, no homes started | 2026-09-28 | 5 | 0.886 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | not checked | none |
| 12 | 13 | Adeo Homes | Houston / Harris | Braeswood Park Estate | plat recorded, no homes started | 2026-09-03 | 5 | 0.879 | no change on the sheet | no | no HubSpot company | none |
| 13 | 15 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 14 | 14 | TruForge Homes | Charlotte / Cabarrus | Olympia & Wright at Wilkinson (141 Wilkinson Ct SE) | plat recorded, no homes started | 2026-08-24 | 5 | 0.875 | no change on the sheet | no | no HubSpot company | none |
| 15 | 16 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.86 | no change on the sheet | no | not checked | Michael Lipman |
| 16 | 17 | Gracepoint Homes | Houston / Montgomery | Kresston Sec 14 | plan filed, no homes started | 2026-11-19 | 54 | 0.856 | no change on the sheet | no | not checked | Ben Conte |
| 17 | 18 | SKYLINE HOME BUILDERS | Houston / Harris | Cullen Living | plat recorded, no homes started | 2026-08-06 | 10 | 0.85 | no change on the sheet | no | not checked | Ben Conte |
| 18 | new | AZ Homes | Houston / Harris | MDA Development | plat recorded, no homes started | 2026-08-06 | 6 | 0.849 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 19 | 28 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.841 | no change on the sheet | no | not checked | Ben Conte |
| 20 | 2 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.839 | no change on the sheet | yes | not checked | Ben Conte |
| 21 | 19 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.839 | no change on the sheet | yes | not checked | 488628763 |
| 22 | 20 | TL Hardin Group | Raleigh / Harnett | TL Hardin | plan filed, no homes started | 2026-11-03 | 5 | 0.836 | no change on the sheet | no | not checked | Michael Lipman |
| 23 | 21 | Exeter Building Company | Raleigh / Wake | ROSEWOOD ESTATES | plan filed, no homes started | 2026-09-04 | 9 | 0.831 | no change on the sheet | no | no HubSpot company | none |
| 24 | 22 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.83 | no change on the sheet | no | not checked | Ben Conte |
| 25 | 23 | MTY Builders | Houston / Harris | Aurora Fields | plat recorded, no homes started | 2026-11-12 | 44 | 0.829 | no change on the sheet | yes | not checked | Ben Conte |
| 26 | 24 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.828 | no change on the sheet | no | not checked | Michael Lipman |
| 27 | 25 | Marbella Homes | Houston / Harris | Winzer Heights | plat recorded, no homes started | 2026-10-01 | 39 | 0.825 | no change on the sheet | no | not checked | none |
| 28 | 26 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.823 | no change on the sheet | no | not checked | none |
| 29 | 27 | Grand Homes | Dallas / Collin | Elevon Section 2 Phase 2F (Cla) | plat recorded, building homes | 2026-11-12 | 24 | 0.807 | no change on the sheet | no | not checked | Ben Conte |
| 30 | 29 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.801 | no change on the sheet | yes | not checked | Ben Conte |
| 31 | 8 | SSC | Charlotte / Cabarrus | Roberta Road Townhomes (2615 Roberta Rd) | plan filed, no homes started (plans in review) | 2026-12-15 | 15 | 0.8 | no change on the sheet | no | no HubSpot company | none |
| 32 | new | Rea Farms Construction | Charlotte / Mecklenburg | Rea Farms Major Infrastructure | plan filed, no homes started (plans in review) | 2026-10-05 | 33 | 0.795 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 33 | 30 | First Texas Homes | Dallas / Collin | The Bluffs Phase 1A (Ccl) | plat recorded, building homes | 2026-11-17 | 110 | 0.793 | no change on the sheet | no | not checked | none |
| 34 | 31 | Raleigh Custom Homes | Raleigh / Wake | 2101 RESERVE LN RALEIGH 27606 | plan filed, no homes started (plan approved) | 2026-11-09 | 17 | 0.787 | no change on the sheet | no | not checked | none |
| 35 | new | JSII Builders | Charlotte / York | Reid Rd / Tuckaway Rd Lots # 1-6 | plan filed, no homes started (plans in review) | 2026-09-24 | 6 | 0.785 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | no | no HubSpot company | none |
| 36 | 32 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.769 | no change on the sheet | no | no HubSpot company | none |
| 37 | 33 | JSJ Builders | Raleigh / Johnston | Earp Farm East Subdivision ( Lots # 1 thru 13 ) | plan filed, no homes started (plan approved) | 2026-09-30 | 14 | 0.757 | no change on the sheet | yes | not checked | Ben Conte |
| 38 | 34 | Family Building Company | Raleigh / Orange | Subdivision - Regulated SUB26-0062 | plan filed, no homes started (plans in review) | 2026-06-30 | 10 | 0.75 | no change on the sheet | no | not checked | Ben Conte |
| 39 | 35 | Marquis Homes / Snyder Hankins Custom Homes | Raleigh / Wake | Averette Reserve Subdivision | plan filed, no homes started | 2026-10-14 | 31 | 0.739 | no change on the sheet | no | no HubSpot company | none |
| 40 | 36 | South Creek Construction | Charlotte / Mecklenburg | Bailey's Forest Ph 1 Map 1 | plan filed, no homes started (plan approved) | 2026-09-15 | 72 | 0.737 | no change on the sheet | no | not checked | Michael Lipman |

Full list: `master-ranking.csv` (402 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
