# Master ranking, 2026-11-29

Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and project status alone. Warm, phone and owner are columns, not inputs to the rank.

## Check

- Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1.
- Compared with: runs/2026-11-28/call-list.csv (ordered the same way); project statuses from runs/2026-11-28/candidates.csv.

## Counts

| Group | Builders |
|---|---|
| Dated filing inside the recency window | 63 |
| Filing older than the recency window | 46 |
| No filing date on record | 50 |
| Land with no plan yet, latest deed inside the recency window | 44 |
| Land with no plan yet, older deed or no deed date | 106 |
| **All** | **309** |

Score = recency 0.444 + stage need 0.278 + unfinanced 0.222 + lots in play 0.056 (`rules/prioritization.json`).

## What changed since the last run

No new filings and no status changes on the sheet. Rank moves come from aging, new loan-screen or HubSpot results, a market added to the run, or a rule change.

Rank moved on the builder's own change: 150. Shifted by others or by aging: 93. Unchanged: 66. Left the ranking: 0.

Land with no plan yet: 811 parcels on the sheet; 355 belong to builders in the scored groups, 456 to 150 land-only builders. Land carries no score and is not dealt to reps.

## Top 40

| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | GFO Home | Austin / Williamson | Lariat Secs | plat recorded, no homes started | 2026-09-29 | 11 | 0.868 | no change on the sheet | no | no | Michael Lipman |
| 2 | 1 | Robuck Homes | Houston / Harris | Gardenlight City Place Sec 2 | plan filed, no homes started (bonding / platting lots) | 2026-10-05 | 51 | 0.823 | no change on the sheet | yes | yes | 488628763 |
| 3 | 3 | GARMAN HOMES LLC | Raleigh / Orange | Tupelo Junction South Ph3 | plat recorded, no homes started | 2026-07-21 | 30 | 0.802 | no change on the sheet | yes | yes | Ben Conte |
| 4 | 4 | McVaugh Custom Homes | Houston / Harris | Royal Oaks Landing | plat recorded, no homes started | 2026-07-29 | 10 | 0.801 | no change on the sheet | no | no HubSpot company | none |
| 5 | 7 | Windstone Crossing Inc | Charlotte / Iredell | Windstone At Weathers Creek | plat recorded, building homes | 2026-10-08 | 23 | 0.788 | no change on the sheet | no | no HubSpot company | none |
| 6 | 6 | Hopper Communities | Charlotte / Mecklenburg | Mountain Park Village | plan filed, no homes started (site work permitted) | 2026-07-20 | 14 | 0.779 | no change on the sheet | yes | yes | Ben Conte |
| 7 | 8 | EHT OF TEXAS | Houston / Harris | Bridgeland Creekland Village | plat recorded, no homes started | 2026-06-17 | 12 | 0.766 | no change on the sheet | no | no HubSpot company | none |
| 8 | 13 | NEW HOME INC LLC | Raleigh / Harnett | Milton West | plat recorded, no homes started | 2026-07-16 | 24 | 0.739 | no change on the sheet | no | yes | Ben Conte |
| 9 | 9 | Four Corners of Charlotte | Charlotte / Mecklenburg | LONG CREEK | plat recorded, building homes | 2026-08-12 | 53 | 0.737 | no change on the sheet | no | yes | Ben Conte |
| 10 | 12 | Ascot Homes | Raleigh / Harnett | The Haven | plat recorded, no homes started | 2026-07-22 | 11 | 0.735 | no change on the sheet | no | yes | Michael Lipman |
| 11 | 5 | Stoneworks | Houston / Harris | Walthall Manors | plan filed, no homes started (bonding / platting lots) | 2026-07-25 | 12 | 0.734 | no change on the sheet | yes | yes | Ben Conte |
| 12 | 10 | Accent Homes | Charlotte / Mecklenburg | TUCKASEEGEE TOWNS | plat recorded, building homes | 2026-07-27 | 19 | 0.73 | no change on the sheet | no | no | Michael Lipman |
| 13 | 14 | HOMES BY DICKERSON INC | Raleigh / Chatham | Parkland Dr | plat recorded, building homes | 2026-07-30 | 10 | 0.681 | no change on the sheet | no | no | none |
| 14 | 11 | City Choice Homes | Houston / Harris | Tanglewood Manor | plan filed, no homes started (bonding / platting lots) | 2026-02-06 | 55 | 0.674 | no change on the sheet | yes | yes | 488628763 |
| 15 | 16 | Risewell Homes | Austin / Williamson | Bluffview | plat recorded, no homes started | 2026-02-04 | 20 | 0.654 | no change on the sheet | no | no | Ben Conte |
| 16 | 17 | Newmark Homes | Houston / Fort Bend | Sienna | plat recorded, building homes | 2026-05-20 | 30 | 0.649 | no change on the sheet | yes | yes | Michael Lipman |
| 17 | 18 | North State Development (with Madison Simmons Homes & Communities) | Charlotte / Iredell | Meadow Springs | plat recorded, no homes started | 2025-12-22 | 17 | 0.642 | no change on the sheet | no | yes | Michael Lipman |
| 18 | 19 | J. Patrick Homes | Houston / Montgomery | Redbird Meadows | plat recorded, building homes | 2026-04-23 | 16 | 0.64 | no change on the sheet | no | yes | Michael Lipman |
| 19 | 20 | McKee Homes | Raleigh / Johnston | The Walk @ East Village Ph 4A,4B,4C | plat recorded, building homes | 2026-03-30 | 20 | 0.639 | no change on the sheet | yes | yes | Ben Conte |
| 20 | 21 | Suwanee Preserve | Atlanta / Forsyth | Suwanee Preserves | plat recorded, building homes | 2026-05-08 | 21 | 0.631 | no change on the sheet | no | no HubSpot company | none |
| 21 | 23 | Sanders Custom Builder | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-04-09 | 12 | 0.626 | no change on the sheet | no | no HubSpot company | none |
| 22 | 22 | Gracepoint Homes | Houston / Montgomery | Kresston | plat recorded, building homes | 2026-01-05 | 24 | 0.618 | no change on the sheet | no | yes | Ben Conte |
| 23 | 15 | JSJ Builders | Raleigh / Harnett | Anderson Creek , Anderson Creek Club | plat recorded, building homes | 2026-09-24 | 14 | 0.609 | no change on the sheet | yes | yes | Ben Conte |
| 24 | 24 | Partners in Building | Houston / Galveston | Legacy | plat recorded, building homes | 2026-02-23 | 22 | 0.606 | no change on the sheet | no | no | Michael Lipman |
| 25 | 27 | Blackburn Group Llc | Austin / Williamson | Heights At San Gabriel Condos | plat recorded, building homes | 2026-02-20 | 60 | 0.604 | no change on the sheet | no | no | none |
| 26 | 25 | David Patterson Homes | Atlanta / Forsyth | Creekside Overlook | plat recorded, building homes | 2026-02-19 | 32 | 0.604 | no change on the sheet | no | no HubSpot company | none |
| 27 | 26 | Homes by Christopher | Charlotte / York | Stonecrest Meadows | plat recorded, building homes | 2025-12-16 | 24 | 0.591 | no change on the sheet | no | no | 488628763 |
| 28 | 28 | CW-Audubon LLC | Houston / Brazoria | Creekhaven | plat recorded, building homes | 2026-02-09 | 20 | 0.575 | no change on the sheet | no | no HubSpot company | none |
| 29 | 29 | Ben Stout Construction | Raleigh / Johnston | Margot Manor Sec 1 | plat recorded, building homes | 2025-12-16 | 12 | 0.564 | no change on the sheet | no | no HubSpot company | none |
| 30 | 33 | First America Homes | Houston / Montgomery | Granger Pines | plat recorded, no homes started | 2025-09-18 | 50 | 0.552 | no change on the sheet | no | yes | Ben Conte |
| 31 | 30 | ICG Homes, LLC | Raleigh / Wake | Summerlin Estates | plat recorded, building homes | 2026-07-24 | 10 | 0.545 | no change on the sheet | yes | yes | Ben Conte |
| 32 | 32 | HOWARD STREET CONDOS LP | Houston / Brazoria | Palm Point Sd | plat recorded, building homes | 2025-12-15 | 10 | 0.528 | no change on the sheet | no | no HubSpot company | none |
| 33 | 34 | CATES BUILDING INC | Raleigh / Wake | Shadow Ridge | plat recorded, building homes | 2026-06-22 | 13 | 0.527 | no change on the sheet | no | no | 488628763 |
| 34 | 31 | DSLD Homes | Houston / Brazoria | Aldeana | plat recorded, no homes started | 2025-07-03 | 36 | 0.502 | no change on the sheet | yes | yes | Ben Conte |
| 35 | 35 | HHHunt | Raleigh / Chatham | Summit At Morgan | plat recorded, building homes | 2025-08-28 | 21 | 0.498 | no change on the sheet | no | yes | Michael Lipman |
| 36 | 36 | BUILD RALEIGH, LLC | Raleigh / Wake | DSLC- POWELL COTTAGE COURT | plan filed, no homes started (plans in review) | 2025-12-18 | 19 | 0.493 | no change on the sheet | no | no HubSpot company | none |
| 37 | 37 | CANNON VILLAGE TMT LP | Charlotte / York | Cannon Village | plat recorded, building homes | 2026-05-28 | 30 | 0.491 | no change on the sheet | no | no HubSpot company | none |
| 38 | 38 | PRECISION CUSTOM HOMES & RENOVATIONS | Raleigh / Harnett | Summit Springs | plan filed, no homes started (bonding / platting lots) | 2025-05-05 | 35 | 0.481 | no change on the sheet | no | yes | none |
| 39 | 43 | Scott Lee Homes | Raleigh / Johnston | Big Pine 2 | plat recorded, no homes started | 2025-05-20 | 12 | 0.472 | no change on the sheet | no | no | none |
| 40 | 42 | HCH SANTA FE LLC | Houston / Montgomery | The Enclave At Spring Branch | plat recorded, building homes | 2025-09-12 | 31 | 0.462 | no change on the sheet | no | no HubSpot company | none |

Full list: `master-ranking.csv` (309 rows). Source: Keenan's sheet snapshot behind `candidates.csv`; HubSpot and Elementix columns as carried on `call-list.csv`.
