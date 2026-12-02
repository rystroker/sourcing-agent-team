# Master ranking, 2026-11-30

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-11-29/master-ranking.csv; project statuses from runs/2026-11-29/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 64 |
| Filing older than the recency window | 46 |
| No filing date on record | 50 |
| Land with no plan yet, latest deed inside the recency window | 45 |
| Land with no plan yet, older deed or no deed date | 105 |
| **All** | **310** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

No new filings and no status changes on the sheet. Rank moves come from aging, new loan-screen or HubSpot results, a market added to the run, or a rule change.

Rank moved on the builder's own change: 1. Shifted by others or by aging: 294. Unchanged: 15. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 352 belong to builders in the scored groups, 459 to 150 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Hopper Communities | Charlotte / Mecklenburg | Sam Newell PCO Concept Plan | plan filed, no homes started (plans in review) | 2026-09-30 | 20 | 0.921 | no change on the sheet | yes | yes | Ben Conte |
| 2 | 2 | GFO Home | Austin / Williamson | Lariat Secs | plat recorded, no homes started | 2026-09-29 | 11 | 0.867 | no change on the sheet | no | no | Michael Lipman |
| 3 | 4 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.802 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 5 | McVaugh Custom Homes | Houston / Harris | Royal Oaks Landing | plat recorded, no homes started | 2026-07-29 | 10 | 0.801 | no change on the sheet | no | no HubSpot company | none |
| 5 | 6 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.786 | no change on the sheet | no | no HubSpot company | none |
| 6 | 7 | EHT OF TEXAS | Houston / Harris | Bridgeland Creekland Village | plat recorded, no homes started | 2026-06-17 | 12 | 0.766 | no change on the sheet | no | no HubSpot company | none |
| 7 | 8 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.739 | no change on the sheet | no | yes | Ben Conte |
| 8 | 9 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.735 | no change on the sheet | no | yes | Ben Conte |
| 9 | 10 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.735 | no change on the sheet | no | yes | Michael Lipman |
| 10 | 11 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.73 | no change on the sheet | yes | yes | Ben Conte |
| 11 | 12 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.728 | no change on the sheet | no | no | Michael Lipman |
| 12 | 13 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.681 | no change on the sheet | no | no | none |
| 13 | 14 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.674 | no change on the sheet | yes | yes | 488628763 |
| 14 | 15 | Risewell Homes | Austin / Williamson | Bluffview | plat recorded, no homes started | 2026-02-04 | 20 | 0.654 | no change on the sheet | no | no | Ben Conte |
| 15 | new | Stylecraft | Austin / Williamson | Rancho San Gabriel | plat recorded, no homes started | 2025-12-11 | 71 | 0.646 | newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv) | yes | no | 488628763 |
| 16 | 16 | Newmark Homes | Houston / Fort Bend | Sienna | plat recorded, building homes | 2026-05-20 | 30 | 0.644 | no change on the sheet | yes | yes | Michael Lipman |
| 17 | 17 | North State Development (with Madison Simmons Homes & Communities) | Charlotte / Iredell | Meadow Springs | plat recorded, no homes started | 2025-12-22 | 17 | 0.642 | no change on the sheet | no | yes | Michael Lipman |
| 18 | 18 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.64 | no change on the sheet | no | yes | Michael Lipman |
| 19 | 19 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.635 | no change on the sheet | yes | yes | Ben Conte |
| 20 | 20 | Suwanee Preserve | Atlanta / Forsyth | Suwanee Preserves | plat recorded, building homes | 2026-05-08 | 21 | 0.631 | no change on the sheet | no | no HubSpot company | none |
| 21 | 21 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 22 | 22 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.618 | no change on the sheet | no | yes | Ben Conte |
| 23 | 23 | JSJ Builders | Raleigh / Harnett | Anderson Creek , Anderson Creek Club | plat recorded, building homes | 2026-09-24 | 14 | 0.609 | no change on the sheet | yes | yes | Ben Conte |
| 24 | 24 | Partners in Building | Houston / Galveston | Legacy | plat recorded, building homes | 2026-02-23 | 22 | 0.604 | no change on the sheet | no | no | Michael Lipman |
| 25 | 25 | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.604 | no change on the sheet | no | no | none |
| 26 | 26 | David Patterson Homes | Atlanta / Forsyth | Creekside Overlook | plat recorded, building homes | 2026-02-19 | 32 | 0.604 | no change on the sheet | no | no HubSpot company | none |
| 27 | 27 | BUILD RALEIGH, LLC | Raleigh / Wake | DSLC- POWELL COTTAGE COURT | plan filed, no homes started (plans in review) | 2025-12-18 | 19 | 0.599 | no change on the sheet | no | no HubSpot company | none |
| 28 | 28 | Homes by Christopher | Charlotte / York | Stonecrest Meadows | plat recorded, building homes | 2025-12-16 | 24 | 0.591 | no change on the sheet | no | no | 488628763 |
| 29 | 282 | Contempo Builder | Houston / Harris | Palmi | plat recorded, no homes started | 2025-09-10 | 72 | 0.589 | no change on the sheet | yes | yes | Ben Conte |
| 30 | 29 | CW-Audubon LLC | Houston / Brazoria | Creekhaven | plat recorded, building homes | 2026-02-09 | 20 | 0.575 | no change on the sheet | no | no HubSpot company | none |
| 31 | 30 | Ben Stout Construction | Raleigh / Johnston | Margot Manor Sec 1 | plat recorded, building homes | 2025-12-16 | 12 | 0.564 | no change on the sheet | no | no HubSpot company | none |
| 32 | 31 | First America Homes | Houston / Montgomery | Granger Pines | plat recorded, no homes started | 2025-09-18 | 50 | 0.552 | no change on the sheet | no | yes | Ben Conte |
| 33 | 32 | ICG Homes, LLC | Raleigh / Wake | Summerlin Estates | plat recorded, building homes | 2026-07-24 | 10 | 0.545 | no change on the sheet | yes | yes | Ben Conte |
| 34 | 33 | HOWARD STREET CONDOS LP | Houston / Brazoria | Palm Point Sd | plat recorded, building homes | 2025-12-15 | 10 | 0.528 | no change on the sheet | no | no HubSpot company | none |
| 35 | 34 | CATES BUILDING INC | Raleigh / Wake | Shadow Ridge | plat recorded, building homes | 2026-06-22 | 13 | 0.527 | no change on the sheet | no | no | 488628763 |
| 36 | 38 | Northway Homes | Charlotte / Mecklenburg | Northway at Kentberry | plan filed, no homes started (plans in review) | 2025-07-15 | 11 | 0.507 | no change on the sheet | yes | yes | Michael Lipman |
| 37 | 36 | HHHunt | Raleigh / Chatham | Summit At Morgan | plat recorded, building homes | 2025-08-28 | 21 | 0.498 | no change on the sheet | no | yes | Michael Lipman |
| 38 | 35 | DSLD Homes | Houston / Brazoria | Aldeana | plat recorded, no homes started | 2025-07-03 | 36 | 0.498 | no change on the sheet | yes | yes | Ben Conte |
| 39 | 37 | CANNON VILLAGE TMT LP | Charlotte / York | Cannon Village | plat recorded, building homes | 2026-05-28 | 30 | 0.491 | no change on the sheet | no | no HubSpot company | none |
| 40 | 39 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.476 | no change on the sheet | no | yes | none |

Full list: `master-ranking.csv` (310 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
