# Master ranking, 2026-12-02

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-12-01/master-ranking.csv; project statuses from runs/2026-12-01/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 102 |
| Filing older than the recency window | 110 |
| No filing date on record | 28 |
| Land with no plan yet, latest deed inside the recency window | 35 |
| Land with no plan yet, older deed or no deed date | 82 |
| **All** | **357** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

No new filings and no status changes on the sheet. Rank moves come from aging, new loan-screen or HubSpot results, a market added to the run, or a rule change.

Rank moved on the builder's own change: 41. Shifted by others or by aging: 314. Unchanged: 2. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 534 belong to builders in the scored groups, 277 to 117 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.917 | no change on the sheet | yes | yes | Ben Conte |
| 2 | new | GFO Home | Austin / Williamson | Lariat Secs | plat recorded, no homes started | 2026-09-29 | 11 | 0.861 | market added to the run | no | no | Michael Lipman |
| 3 | 2 | Newmark Homes | Houston / Montgomery | Kresston | plat recorded, no homes started | 2026-08-20 | 11 | 0.828 | no change on the sheet | yes | yes | Michael Lipman |
| 4 | 3 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.802 | no change on the sheet | yes | yes | Ben Conte |
| 5 | 4 | WEAVER HOMES | Raleigh / Harnett | Sandhills Real Estate Development, LLC | plan filed, no homes started (bonding / platting lots) | 2026-07-23 | 5 | 0.791 | no change on the sheet | no | no | Michael Lipman |
| 6 | 5 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.782 | no change on the sheet | no | no HubSpot company | none |
| 7 | 6 | Concept 8 Llc | Raleigh / Wake | DSLC - 1017 TRAILWOOD SUBDIVISION | plan filed, no homes started (plans in review) | 2026-10-08 | 7 | 0.772 | no change on the sheet | no | no HubSpot company | none |
| 8 | 7 | Classica Homes | Charlotte / Mecklenburg | ENCLAVE AT CARRINGTON | plat recorded, building homes | 2026-09-10 | 8 | 0.746 | no change on the sheet | yes | no | Ben Conte |
| 9 | 8 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.743 | no change on the sheet | no | yes | Ben Conte |
| 10 | 9 | Ben Stout Construction | Raleigh / Harnett | Sandhills Real Estate Development | plan filed, no homes started (bonding / platting lots) | 2026-09-15 | 5 | 0.737 | no change on the sheet | no | no HubSpot company | none |
| 11 | 10 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.735 | no change on the sheet | no | yes | Ben Conte |
| 12 | 11 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.735 | no change on the sheet | no | yes | Michael Lipman |
| 13 | 13 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.73 | no change on the sheet | yes | yes | Ben Conte |
| 14 | 12 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.729 | no change on the sheet | no | no | Michael Lipman |
| 15 | 14 | Massengill Design-Build | Raleigh / Wake | Holland Bluffs | plat recorded, no homes started | 2026-05-20 | 7 | 0.72 | no change on the sheet | no | no HubSpot company | none |
| 16 | 15 | STONEMANOR HOMES | Houston / Harris | Sur | plat recorded, no homes started | 2026-04-17 | 9 | 0.713 | no change on the sheet | no | yes | Ben Conte |
| 17 | 16 | TRIPLE A HOMES INC | Raleigh / Chatham | Summit Terrace | plat recorded, no homes started | 2026-04-13 | 9 | 0.701 | no change on the sheet | yes | yes | Ben Conte |
| 18 | new | Scott Felder Homes | Austin / Williamson | East View Terrace | plat recorded, building homes | 2026-07-15 | 95 | 0.693 | market added to the run | no | yes | Ben Conte |
| 19 | 17 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.681 | no change on the sheet | no | no | none |
| 20 | 18 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.679 | no change on the sheet | yes | yes | 488628763 |
| 21 | 64 | Risewell Homes | Austin / Williamson | Bluffview | plat recorded, no homes started | 2026-02-04 | 20 | 0.663 | no change on the sheet | no | no | Ben Conte |
| 22 | 19 | Robuck Homes | Raleigh / Johnston | Baylee Ridge Ph 2B | plat recorded, building homes | 2026-05-26 | 9 | 0.662 | no change on the sheet | yes | yes | 488628763 |
| 23 | 20 | Baker Residential | Raleigh / Wake | Parc At Bradley Farm | plat recorded, no homes started | 2026-01-07 | 25 | 0.66 | no change on the sheet | yes | yes | Michael Lipman |
| 24 | 21 | America Intownhomes | Houston / Harris | Mid Lane Reserve | plan filed, no homes started (bonding / platting lots) | 2026-04-17 | 6 | 0.656 | no change on the sheet | no | yes | Michael Lipman |
| 25 | new | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.654 | market added to the run | no | no | none |
| 26 | 22 | Niblock Homes | Charlotte / Cabarrus | Cordera | plat recorded, no homes started | 2025-12-23 | 25 | 0.654 | no change on the sheet | no | yes | Ben Conte |
| 27 | 23 | DESIGNER CONSTRUCTION | Charlotte / Mecklenburg | GLENWOOD DRIVE SITE | plat recorded, no homes started | 2026-01-05 | 86 | 0.643 | no change on the sheet | no | no HubSpot company | none |
| 28 | 24 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.635 | no change on the sheet | no | yes | Michael Lipman |
| 29 | 25 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.635 | no change on the sheet | yes | yes | Ben Conte |
| 30 | new | Suwanee Preserve | Atlanta / Forsyth | Suwanee Preserves | plat recorded, building homes | 2026-05-08 | 21 | 0.631 | market added to the run | no | no HubSpot company | none |
| 31 | 26 | RiverWILD | Raleigh / Johnston | Sommerset Pond | plat recorded, no homes started | 2025-12-17 | 21 | 0.629 | no change on the sheet | yes | yes | Ben Conte |
| 32 | 27 | Caruso Homes | Houston / Montgomery | Copia Pines | plat recorded, no homes started | 2025-12-16 | 36 | 0.628 | no change on the sheet | yes | yes | Ben Conte |
| 33 | 28 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 34 | 29 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.618 | no change on the sheet | no | yes | Ben Conte |
| 35 | 30 | JSJ Builders | Raleigh / Harnett | Anderson Creek , Anderson Creek Club | plat recorded, building homes | 2026-09-24 | 14 | 0.611 | no change on the sheet | yes | yes | Ben Conte |
| 36 | new | Stylecraft | Austin / Williamson | Rancho San Gabriel | plat recorded, no homes started | 2025-12-11 | 71 | 0.611 | market added to the run | yes | no | 488628763 |
| 37 | 31 | EHT OF TEXAS | Houston / Galveston | Townharbour Estates | plat recorded, no homes started | 2025-11-19 | 11 | 0.611 | no change on the sheet | no | no HubSpot company | none |
| 38 | 32 | BRANDYWINE HOMES INC | Raleigh / Franklin | Sanders Grove | plat recorded, building homes | 2026-02-26 | 5 | 0.609 | no change on the sheet | no | no HubSpot company | none |
| 39 | new | David Patterson Homes | Atlanta / Forsyth | Creekside Overlook | plat recorded, building homes | 2026-02-19 | 32 | 0.604 | market added to the run | no | no HubSpot company | none |
| 40 | 33 | Partners in Building | Houston / Galveston | Legacy | plat recorded, building homes | 2026-02-23 | 22 | 0.599 | no change on the sheet | no | no | Michael Lipman |

Full list: `master-ranking.csv` (357 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
