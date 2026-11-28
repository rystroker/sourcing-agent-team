# Panel brief: three supply proposals (2026-11-28)

Context: Avenue One sourcing team calls homebuilders that need construction capital. The Call List ranks builders from Keenan's county-record sheet (snapshot 2026-11-27). Supply today: 63 builders in the window (ranked + next up); the target needs about 150 cold builders a month per rep. Rules: only open construction loans covering 75%+ of a project's lots take a builder off the list; mortgage data never ranks; every fact names its source; missing data is "not on record".

## Proposal S1: put the 50 undated buy-box builders into the dealable list, after every dated row
- 50 builders have a buy-box project (plat recorded per the sheet, 10-70 lots, no homes started) but no plat date (87 of 115 Houston+Charlotte plats are undated: Cabarrus, Gaston, Mecklenburg, Johnston, part of Harris/Montgomery). Today they sit in "Unverified stage", below the dealable list.
- Proposal: deal them after all dated rows, flag "plat date not on record: ask on the call".
- Dry run: dealable builders 63 -> 113. 27 Charlotte, 11 Raleigh, 8 Houston, 4 Atlanta. 31 of 50 have 10-24 lots; 17 have more than one undated project. HubSpot: 20 not in HubSpot, 26 at Known/Sales Ready/Working, 2 Disqualified, 1 Pipeline, 1 Recycle; 25 have no owner. None can be loan-screened today (the screen is dated from the filing), so p_financed is 0.50 "not screened".
- Estimated gain: 1.0 to 3.4 Project submissions per pass of 50 (cold rates 3.9 to 6.7 per 100, halved at the low end because the stage age is unknown).

## Proposal S2: fresh start at 90 quiet days
- HubSpot, month resolution, 2025-05 to 2026-11, Homebuilder companies, team outbound email or call. Reply = inbound email or logged meeting within the episode month plus two.
- Builders that never replied: cold first touch 18.9% (193 of 1,019); re-touched after 3-5 months 18.1% (26 of 144); 6-11 months 13.2% (42 of 318, p=0.018); 12+ months 9.7% (19 of 196, p=0.001). Re-touch overall 13.2% (87 of 658), about 70% of cold.
- Builders that had replied before: re-touch reply 43.9% (144 of 328).
- Proposal: a builder quiet 90+ days re-enters the dealable list as a new prospect, ranked after never-touched builders; 12+ months ranks after 3-11 months.

## Proposal S3: second list from the builders the cleanup returns to a blank owner
- 1,910 Homebuilder-tagged builders return (Ben 815, Michael 741, Chris 354). 349 blocked (272 Disqualified, 72 flagged not-a-builder by keyword, open deals). 1,544 callable (17 more are a fuzzy sheet match a person must verify).
- Only 214 of 1,910 match a builder on Keenan's sheet by normalized name (floor; the sheet names are often project LLCs). Sheet metros: Houston, Charlotte, Raleigh, Austin, Atlanta; the pool is mostly elsewhere (FL, CA, TN, state blank).
- Filing signal: 49 callable builders have a buy-box project (28 dated, 21 undated); all but a few are already counted in the 63 and 50 above. The other 1,495 have no filing signal: 79 on the sheet with no fitting project, 346 in TX/NC/GA with no sheet match, 1,070 outside the five metros or state blank.
- Proposal: keep these as a reserve list ranked by: replied in last 90 days, engaged before, never contacted, started, finished, over-worked; deal from it only when the filing-ranked list is empty, and treat a no-filing builder as a cold call on the company, not on a project.

Defining files: CLAUDE.md, rules/priority-framework.md, runs/2026-11-28/call-list.md, research/supply/*.csv.
