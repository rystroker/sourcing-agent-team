# Elementix loan-timing sample: filing date to first recorded mortgage

Source: Elementix (recorded mortgage data), query date 2026-11-27. Read-only; entity-level data, used only to judge whether and when a project got financed.

## Method

- Input: `elementix-sample-input.csv`, 86 rows (stratified sample, Houston and Charlotte). Output rows: `elementix-sample.csv`.
- Tools: `match_entity` (name + state; exact only), `search` (entityFilter=entity) as fallback, `get_entity_mortgages` (`scope=count`, then data pages sorted by recordingDate; `dateStart` = filing date minus 365 days; `dateEnd` for the 365-day-before window). `countyName` filter not used; county judged from returned `countyName`.
- Per row: (1) match builder record entity; (2) count since filing-365; (3) first recorded mortgage on or after `entered_stage_on` (asc, perPage 1, or a full page for entities with 10 or fewer records); (4) most recent mortgage in the 365 days before filing, and the count in that window; (5) for rows with lat/lon and a nonzero entity count, site-tied check: returned mortgage coordinates inside a box of +/-0.012 deg around the project, or a `bounds` query of the same box (large entities).
- Definitions: "within N days" = first mortgage on or after the filing date, any county of the entity, 0 <= days <= N. "In-county" = that mortgage (or, where noted, the first in-county one) is in the row county. "In-bounds" = first site-tied mortgage after filing, where checked. "Before-365" = at least one mortgage recorded in the 365 days before the filing date.
- Fallback matches used: Essex Homes Southeast Inc, Kinger Homes LLC, Peltier Builders Inc (search similarity 1.0, name differs only by designator). DSLD matched on normalized name "DSLD HOMES LLC" while the sheet says "(Southwest), LLC": possible different legal entity.
- Not measured: 4 builders / 7 rows with no Elementix entity match.

## Per-stage summary

> Reconciliation (2026-11-27, by the parent session): the row-level `elementix-sample.csv` column `first_after_in_bounds` holds yes/no for 20 rows only, and the notes column records later site-tied loans; recounted site-tied within 365 days: plat 4 of 8 checked, plat_started 2 of 7, building 2 of 5. The in-bounds column of the table below is slightly larger than the rows support; use the recount. Site checks here are coordinate boxes only; loans without coordinates (common for tract and lot loans) are missed, so the in-bounds count is a floor. Today's three-part screen (`runs/2026-11-27/decisions-loan.csv`), which also matches by street name, is the better site-tied measure.

| stage | n sampled | n measured | <=90d | <=180d | <=365d | in-county <=90/180/365 | in-bounds <=90/180/365 (of rows checked) | no mortgage after filing | mortgage in 365d before | median days to first (n) |
|---|---|---|---|---|---|---|---|---|---|---|
| plan_review | 5 | 4 | 1 | 1 | 1 | 1/1/1 | 0/0/0 (0) | 3 | 1 | 8 (1) |
| plan_sitework | 3 | 3 | 1 | 1 | 1 | 0/0/0 | 0/0/0 (0) | 2 | 1 | 12 (1) |
| plan_bonding | 5 | 0 | 0 | 0 | 0 | 0/0/0 | 0/0/0 (0) | 0 | 0 | n/a (0) |
| plat | 29 | 28 | 6 | 8 | 8 | 5/6/6 | 4/5/5 (9) | 18 | 8 | 71 (10) |
| plat_started | 29 | 29 | 8 | 8 | 9 | 8/8/9 | 2/2/4 (9) | 20 | 10 | 13 (9) |
| building | 15 | 15 | 4 | 5 | 7 | 4/5/6 | 2/2/4 (7) | 8 | 5 | 83 (7) |
| all | 86 | 79 | 20 | 23 | 26 | | | 51 | 25 | 47 (28) |

Notes on the table: "in-bounds" column counts only rows where a site check was possible (rows with lat/lon and an entity that has mortgages; count of rows checked in parentheses). Plan rows have no coordinates. In-county uses the first mortgage after filing, plus the first in-county one where it was retrieved (rows 48, 15, 84); for three large-entity rows (7, 17, 20) a later in-county loan was not searched for.

## Rows

Format: idx | stage | county | builder | filed | entity found | first after (days, lender, amount, county) | before-365

- 0 | plan_review | Mecklenburg | Niblock Homes | 2022-06-21 | NIBLOCK HOMES (since-365 count 0) | none after filing | before: none
- 1 | plan_review | Mecklenburg | Hopper Communities | 2026-02-26 | HOPPER COMMUNITIES INC (since-365 count 0) | none after filing | before: none
- 2 | plan_review | Mecklenburg | Northway Homes | 2025-07-15 | NORTHWAY HOMES LLC (since-365 count 79) | 2025-07-23 (+8d) Genesis Capital $360,000 Mecklenburg County NC | before: 2025-07-08 Regions Bank $20,000,000 Mecklenburg County NC
- 3 | plan_review | Mecklenburg | Hopper Communities | 2026-09-30 | HOPPER COMMUNITIES INC (since-365 count 0) | none after filing | before: none
- 4 | plan_review | Harris | Robuck Homes | 2026-10-16 | NOT MEASURED: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- 5 | plan_sitework | Mecklenburg | Hopper Communities | 2026-07-07 | HOPPER COMMUNITIES INC (since-365 count 0) | none after filing | before: none
- 6 | plan_sitework | Mecklenburg | Hopper Communities | 2026-07-20 | HOPPER COMMUNITIES INC (since-365 count 0) | none after filing | before: none
- 7 | plan_sitework | Mecklenburg | Northway Homes | 2025-06-01 | NORTHWAY HOMES LLC (since-365 count 87) | 2025-06-13 (+12d) Ameris Bank $0 Iredell County NC | before: 2025-05-21 Carter Bank & Trust $5,000,000 Iredell County NC
- 8 | plan_bonding | Harris | Robuck Homes | 2026-10-05 | NOT MEASURED: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- 9 | plan_bonding | Harris | Robuck Homes | 2026-07-24 | NOT MEASURED: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- 10 | plan_bonding | Harris | City Choice Homes | 2026-02-06 | NOT MEASURED: entity not found (match_entity none; search top CHOICE HOMES INC sim 0.733 (not accepted))
- 11 | plan_bonding | Harris | City Choice Homes | 2025-08-22 | NOT MEASURED: entity not found (match_entity none; search top CHOICE HOMES INC sim 0.733 (not accepted))
- 12 | plan_bonding | Harris | Stoneworks | 2026-07-25 | NOT MEASURED: entity not found (match_entity none; search top STONEWORKS CUSTOM HOMES LLC sim 0.476 (not accepted))
- 13 | plat | Iredell | Nest Homes | 2022-09-28 | HELMSMAN HOMES LLC (since-365 count 699) | 2022-09-28 (+0d) Upright (FTF Lending) $896,000 Iredell County NC | before: 2022-09-27 Upright (FTF Lending) $199,000 Lincoln County NC
- 14 | plat | Iredell | Nest Homes | 2022-05-24 | HELMSMAN HOMES LLC (since-365 count 795) | 2022-05-24 (+0d) Upright (FTF Lending) $8,897,000 Iredell County NC | before: 2022-05-23 Upright (FTF Lending) $175,000 Gaston County NC
- 15 | plat | Iredell | North State Development (with Madison Simmons Homes & Communities) | 2025-12-22 | MADISON SIMMONS HOMES & COMMUNITIES LLC (since-365 count 34) | 2026-02-26 (+66d) George Mason Mortgage $210,588 Buncombe County NC | before: 2025-11-21 George Mason Mortgage $276,695 Buncombe County NC
- 16 | plat | Lancaster | Nest Homes | 2013-08-02 | DHG RP LLC (since-365 count 0) | none after filing | before: none
- 17 | plat | Lancaster | Essex Homes | 2015-04-30 | ESSEX HOMES SOUTHEAST INC (since-365 count 63) | 2015-08-20 (+112d) Regions Bank $3,689,500 York County SC | before: 2015-04-02 First National Bank (Yadkin Bank) $10,150,998 York County SC
- 18 | plat | Union | H & H Homes | 2021-06-17 | H & H CONSTRUCTORS FAYETTEVILLE LLC (since-365 count 1) | none after filing | before: 2021-01-08 HomeTrust Bank $16,000,000 Johnston County NC
- 19 | plat | Union | H & H Homes | 2022-07-01 | H & H CONSTRUCTORS FAYETTEVILLE LLC (since-365 count 0) | none after filing | before: none
- 20 | plat | York | Wjh LLC | 2018-09-04 | WJH LLC (since-365 count 39) | 2019-01-30 (+148d) Paramount Residential Mortgage Group $134,891 Spartanburg County SC | before: 2018-06-11 Gateway Bank Mortgage $15,000,000 Anderson County SC
- 21 | plat | York | NW Lake Wylie | 2013-08-13 | NW LAKE WYLIE LLC (since-365 count 0) | none after filing | before: none
- 22 | plat | York | Hopper Communities | 2022-03-28 | HC FERGUS CROSSING LLC (since-365 count 3) | 2022-03-28 (+0d) Flagstar Bank $14,760,000 York County SC | before: none
- 23 | plat | Brazoria | DSLD Homes | 2025-07-03 | DSLD HOMES LLC (since-365 count 0) | none after filing | before: none
- 24 | plat | Brazoria | Terrenos Houston | 2004-04-17 | COLONY RIDGE (since-365 count 0) | none after filing | before: none
- 25 | plat | Brazoria | Savannah Plantation Homes | 2019-07-05 | SAVANNAH PLANTATION HOMES (since-365 count 0) | none after filing | before: none
- 26 | plat | Fort Bend | Charleston CMI Ltd | 2021-03-23 | CHARLESTON CMI LTD (since-365 count 0) | none after filing | before: none
- 27 | plat | Fort Bend | Partners in Building | 2025-08-12 | TOWN & COUNTRY VENTURES LLC (since-365 count 2) | 2026-09-21 (+405d) NewFirst National Bank $725,000 Fort Bend County TX | before: 2025-01-30 NewFirst National Bank $2,000,000 Fort Bend County TX
- 28 | plat | Galveston | BHD HOMES LLC | 2024-10-22 | BHD HOMES LLC (since-365 count 4) | 2024-11-01 (+10d) HomeTown Bank $1,405,000 Galveston County TX | before: 2023-10-24 HomeTown Bank $636,000 Galveston County TX
- 29 | plat | Galveston | EHT OF TEXAS | 2026-02-10 | EHT OF TEXAS (since-365 count 0) | none after filing | before: none
- 30 | plat | Harris | EHT OF TEXAS | 2026-06-17 | EHT OF TEXAS (since-365 count 0) | none after filing | before: none
- 31 | plat | Harris | America Intownhomes | 2024-12-18 | AMERICA INTOWNHOMES LLC (since-365 count 30) | 2025-03-05 (+77d) US Bank $1,293,750 Harris County TX | before: none
- 32 | plat | Harris | Contempo Builder | 2025-09-10 | RL DEL PAPA LLC (since-365 count 0) | none after filing | before: none
- 33 | plat | Harris | City Choice Homes | 2024-09-11 | CEDAR PARK HOMES LP (since-365 count 0) | none after filing | before: none
- 34 | plat | Harris | City Choice Homes | 2024-09-11 | CEDAR PARK HOMES LP (since-365 count 0) | none after filing | before: none
- 35 | plat | Harris | McVaugh Custom Homes | 2026-07-29 | MCVAUGH CUSTOM HOMES (since-365 count 0) | none after filing | before: none
- 36 | plat | Montgomery | First America Homes | 2025-09-18 | FIRST AMERICA HOMES (since-365 count 0) | none after filing | before: none
- 37 | plat | Montgomery | FURLONG INC | 1994-04-11 | FURLONG INC (since-365 count 0) | none after filing | before: none
- 38 | plat | Montgomery | Partners in Building | 2025-10-13 | PARTNERS IN BUILDING (since-365 count 0) | none after filing | before: none
- 39 | plat | Montgomery | GICOR INC | 1993-06-22 | GICOR INC (since-365 count 1) | 2018-09-13 (+9214d) Sergio Compo (individual) $6,000 Montgomery County TX | before: none
- 40 | plat | Montgomery | LOOMIS HOMES INC | 2002-09-02 | NOT MEASURED: entity not found (match_entity none; search top LOOMIS INVESTMENTS LLC sim 0.556 (not accepted))
- 41 | plat | Montgomery | Newmark Homes | 2025-06-30 | NEWMARK HOMES HOUSTON (since-365 count 0) | none after filing | before: none
- 42 | plat_started | Iredell | Caruso Homes | 2025-06-16 | CARUSO BUILDER ROLLING MEADOWS LLC (since-365 count 9) | 2025-07-29 (+43d) George Mason Mortgage $93,750 Iredell County NC | before: 2025-04-04 Flagstar Bank $30,000,000 Iredell County NC
- 43 | plat_started | Iredell | Windstone Crossing Inc | 2026-10-08 | WINDSTONE CROSSING INC (since-365 count 0) | none after filing | before: none
- 44 | plat_started | Mecklenburg | Four Corners of Charlotte | 2026-08-12 | FOUR CORNERS CHARLOTTE LLC (since-365 count 0) | none after filing | before: none
- 45 | plat_started | Mecklenburg | Accent Homes | 2026-07-27 | ACCENT HOMES INC (since-365 count 0) | none after filing | before: none
- 46 | plat_started | Mecklenburg | Kinger Development Group (Kinger Homes) | 2025-11-24 | KINGER HOMES LLC (since-365 count 55) | 2025-11-25 (+1d) Genesis Capital $1,233,700 Mecklenburg County NC | before: 2025-10-09 Genesis Capital $2,340,000 Mecklenburg County NC
- 47 | plat_started | Union | Mcgee Huntley | 2024-12-14 | MHC AT PIPER MEADOWS LLC (since-365 count 0) | none after filing | before: none
- 48 | plat_started | Union | Linnane Homes | 2024-11-23 | LINNANE CONSTRUCTION LLC (since-365 count 4) | 2025-07-25 (+244d) Bank OZK $1,850,000 Wake County NC | before: none
- 49 | plat_started | York | Homes by Christopher | 2025-12-16 | HOMES BY CHRISTOPHER LLC (since-365 count 9) | 2025-08-27 (+-111d) Arthur State Bank $452,329 York County SC | before: none
- 50 | plat_started | Brazoria | CW-Audubon LLC | 2026-02-09 | CW AUDUBON LLC (since-365 count 3) | none after filing | before: 2025-03-20 CWI Investor Holdings Two $720,000 Brazoria County TX
- 51 | plat_started | Brazoria | HOWARD STREET CONDOS LP | 2025-12-15 | HOWARD STREET CONDOS LP (since-365 count 0) | none after filing | before: none
- 52 | plat_started | Brazoria | Sullivan Brothers Family of Companies | 2024-10-15 | SULLIVAN BROTHERS BUILDERS LTD (since-365 count 0) | none after filing | before: none
- 53 | plat_started | Brazoria | Peltier Builders | 2016-07-08 | PELTIER BUILDERS INC (since-365 count 6) | 2016-10-04 (+88d) Sovereign Bank $300,000 Brazoria County TX | before: 2016-02-12 Sovereign Bank $370,400 Brazoria County TX
- 54 | plat_started | Fort Bend | CW-Audubon LLC | 2025-08-04 | CW AUDUBON LLC (since-365 count 3) | none after filing | before: 2025-03-14 FC V Financial $4,186,400 Fort Bend County TX
- 55 | plat_started | Fort Bend | Newmark Homes | 2026-05-20 | NEWMARK HOMES HOUSTON (since-365 count 0) | none after filing | before: none
- 56 | plat_started | Galveston | Partners in Building | 2026-02-23 | PARTNERS IN BUILDING (since-365 count 0) | none after filing | before: none
- 57 | plat_started | Harris | Liberty Home Builders | 2024-10-04 | LIBERTY DS HIRAM CLARKE LLC (since-365 count 1) | none after filing | before: 2023-11-21 Flagstar Bank $3,420,000 Harris County TX
- 58 | plat_started | Harris | ZOOM HOMES LLC | 2024-04-16 | ZOOM HOMES LLC (since-365 count 6) | 2024-06-10 (+55d) MPF $217,000 Harris County TX | before: 2024-03-08 Sesma Constantino $362,000 Harris County TX
- 59 | plat_started | Harris | J. Patrick Homes | 2025-07-22 | J PATRICK HOMES (since-365 count 0) | none after filing | before: none
- 60 | plat_started | Harris | America Intownhomes | 2025-06-09 | AMERICA INTOWNHOMES LLC (since-365 count 30) | 2025-06-12 (+3d) US Bank $1,560,000 Harris County TX | before: 2025-05-08 Southside Bank $580,000 Harris County TX
- 61 | plat_started | Harris | Riverway Homes | 2025-02-21 | CITYSIDE HOMES (since-365 count 0) | none after filing | before: none
- 62 | plat_started | Montgomery | Ravenna Homes | 2025-07-08 | RAVENNA HOMES (since-365 count 0) | none after filing | before: none
- 63 | plat_started | Montgomery | EHT OF TEXAS | 2025-09-29 | EHT OF TEXAS (since-365 count 0) | none after filing | before: none
- 64 | plat_started | Montgomery | First America Homes | 2025-05-09 | FIRST AMERICA HOMES (since-365 count 0) | none after filing | before: none
- 65 | plat_started | Montgomery | J. Patrick Homes | 2025-01-23 | J PATRICK HOMES (since-365 count 0) | none after filing | before: none
- 66 | plat_started | Montgomery | Partners in Building | 2025-02-10 | PARTNERS IN BUILDING (since-365 count 0) | none after filing | before: none
- 67 | plat_started | Montgomery | Gracepoint Homes | 2026-01-05 | COX COMMUNITIES LLC (since-365 count 56) | 2026-01-05 (+0d) The MINT National Bank $579,200 Montgomery County TX | before: 2025-12-02 Citizens State Bank $154,864 Grimes County TX
- 68 | plat_started | Montgomery | Sanders Custom Builder | 2026-04-09 | SANDERS CUSTOM BUILDER HOUSTON LLC (since-365 count 0) | none after filing | before: none
- 69 | plat_started | Montgomery | J. Patrick Homes | 2026-04-23 | J PATRICK HOMES (since-365 count 0) | none after filing | before: none
- 70 | plat_started | Montgomery | HCH SANTA FE LLC | 2025-09-12 | HCH SANTA FE LLC (since-365 count 20) | 2025-09-25 (+13d) International Bank of Commerce $12,000,000 Montgomery County TX | before: 2025-09-08 International Bank of Commerce $10,000,000 Liberty County TX
- 71 | building | Mecklenburg | Four Corners of Charlotte | 2026-07-21 | FOUR CORNERS CHARLOTTE LLC (since-365 count 0) | none after filing | before: none
- 72 | building | Harris | Contempo Builder | 2023-03-09 | CONTEMPO BUILDER LLC (since-365 count 57) | 2023-03-23 (+14d) The MINT National Bank (Texas Builders Finance II) $1,087,305 Harris County TX | before: 2023-01-31 Prosperity Bank $228,674 Harris County TX
- 73 | building | Mecklenburg | Brookline Homes | 2025-05-21 | BROOKLINE HOMES LLC (since-365 count 3) | 2025-12-17 (+210d) First National Bank $12,000,000 Gaston County NC | before: none
- 74 | building | Harris | Clarity Homes | 2024-01-23 | ANGLIA HOMES (since-365 count 0) | none after filing | before: none
- 75 | building | Rowan | PLATINUM NC LLC | 2024-09-23 | PLATINUM NC LLC (since-365 count 0) | none after filing | before: none
- 76 | building | Galveston | Bayway Homes | 2023-04-14 | SEABROOK MIJA LLC (since-365 count 3) | 2023-07-06 (+83d) First Continental Investment $5,000,000 Galveston County TX | before: none
- 77 | building | Harris | City Choice Homes | 2023-01-26 | WHITE OAK STATION HEIGHTS LP (since-365 count 0) | none after filing | before: none
- 78 | building | Mecklenburg | Four Corners of Charlotte | 2026-02-18 | FOUR CORNERS CHARLOTTE LLC (since-365 count 0) | none after filing | before: none
- 79 | building | Mecklenburg | Knotts Builders | 2025-01-10 | KNOTTS DEVELOPMENT RESOURCES INC (since-365 count 0) | none after filing | before: none
- 80 | building | Mecklenburg | Kinger Development Group (Kinger Homes) | 2025-01-02 | KINGER HOMES LLC (since-365 count 84) | 2025-01-17 (+15d) First Community Bank $3,399,875 Mecklenburg County NC | before: 2024-12-31 Genesis Capital $336,000 Mecklenburg County NC
- 81 | building | York | Greybrook Homes | 2024-02-28 | GREYBROOK HOMES LLC (since-365 count 7) | 2024-04-19 (+51d) Pinnacle Financial Partners $0 York County SC | before: 2024-01-08 Pinnacle Financial Partners $0 York County SC
- 82 | building | Mecklenburg | Meeting Street Homes & Communities | 2025-10-20 | MEETING STREET TOWNS V LLC (since-365 count 2) | 2026-03-17 (+148d) First National Bank in Pinckneyville $1,494,750 Mecklenburg County NC | before: none
- 83 | building | Montgomery | First America Homes | 2024-01-09 | FIRST AMERICA HOMES (since-365 count 0) | none after filing | before: none
- 84 | building | Montgomery | HCH SANTA FE LLC | 2023-09-18 | HCH SANTA FE LLC (since-365 count 30) | 2024-03-21 (+185d) International Bank of Commerce $10,000,000 Liberty County TX | before: 2023-07-20 International Bank of Commerce $10,000,000 Montgomery County TX
- 85 | building | Mecklenburg | Hopper Communities | 2025-09-19 | WILLIAMS LAND DEVELOPMENT INC (since-365 count 1) | none after filing | before: 2025-02-27 Triad Business Bank $10,000,000 Forsyth County NC

## Rows not measured

- row 4: Robuck Homes (Harris, plan_review): not measured: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- row 8: Robuck Homes (Harris, plan_bonding): not measured: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- row 9: Robuck Homes (Harris, plan_bonding): not measured: entity not found (match_entity none; search top ROBUST HOMES LLC sim 0.833 (not accepted))
- row 10: City Choice Homes (Harris, plan_bonding): not measured: entity not found (match_entity none; search top CHOICE HOMES INC sim 0.733 (not accepted))
- row 11: City Choice Homes (Harris, plan_bonding): not measured: entity not found (match_entity none; search top CHOICE HOMES INC sim 0.733 (not accepted))
- row 12: Stoneworks (Harris, plan_bonding): not measured: entity not found (match_entity none; search top STONEWORKS CUSTOM HOMES LLC sim 0.476 (not accepted))
- row 40: LOOMIS HOMES INC (Montgomery, plat): not measured: entity not found (match_entity none; search top LOOMIS INVESTMENTS LLC sim 0.556 (not accepted))

## Caveats

- Entity-level, not site-level: a mortgage recorded against the builder entity may finance a different project; the 365-day-before and first-after fields are entity activity. Site-tied evidence is only where returned coordinates fall in the box.
- Multi-project builders: most large entities (Helmsman, Northway, Kinger, Cox, HCH Santa Fe, Contempo, America Intownhomes) record loans continuously, so "within 90 days" is often just their next unrelated loan. Their before-365 counts (up to 341) show they were already borrowing.
- Many builders have 0 mortgages on their entity at all since the filing window (46 of 79 measured rows): these builders may finance through a different entity, unrecorded, cash, or loans not yet recorded. Not evidence of "no loan".
- Several amounts are recorded as 0 (GreyBrook, Ameris loan on Northway); these are kept as recorded.
- Plat-stage dates for plat_started and building rows are first-permit/sale dates, not plat dates; days after those dates understate time from plat.
- Sample is stratified, not random; small n per stage.