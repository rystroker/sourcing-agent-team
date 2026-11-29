# Loan screen, batch e: 3 builders on Mike's Monday list

Run 2026-11-29 for the 2026-11-28 list. Rule in force: construction loans only (Ryan, 2026-11-28; `rules/prioritization.json` `loan_screen.option_1`). A row comes off only when open construction loans on its own lots cover 75% or more of them. Source for every loan below: Elementix (recorded mortgages). Per-loan detail: `loan-status-e.csv`. Per-project summary: `loan-status-input-e.csv`.

Why these three: each passed every other gate for Mike's list (Mike-owned or Mike's warm, phone on record, not Disqualified or Recycle) and carried "not loan-screened (tier 4)" on the Call List, so it was held until screened. Three is under the cap of six.

**Result: all 3 stay on the list.** None comes near 75%. These rows leave "not loan-screened (tier 4)" and rank with the loan intel below. This file only records the decisions. `decisions-loan.csv` and the call list were not changed.

| Builder (project, lots) | Verdict | Construction cover | Rep intel (lender, kind, date, lots, source) |
|---|---|---|---|
| Sitterle Homes (Cottages At Parmer Ranch Condo, 56) | stays | 7 of 56 (12.5%); at most 9 of 56 (16%) | Builds unit by unit with one house-sized loan per condo unit ($335k-$600k) from seven lenders: Broadway Bank, Jefferson Bank, PrimeLending, SouthStar Bank, Huntington, Hancock Whitney and Cadence Bank (2025-04-01 to 2026-07-08). 13 loans in the site box; 5 already repaid. Borrower is Sitterle Homes Austin LLC (Frank Sitterle, Jeffrey Buell). Elementix. |
| HHHunt (Summit At Morgan, 21) | stays | 0 of 21 | No builder loan on the site. HHHunt has sold 6 finished homes on Ivy Ridge Rd since 2025-08-28 ($916k-$1.16M) with no per-house loan on record, so it funds the site from corporate capital or an unrecorded line. Its only recorded loans since the plat are $40M-$42M instruments elsewhere: Fifth Third Bank (2025-09-03 Moore, 2026-03-05 Wake) and Wells Fargo (2026-09-15 Moore). Elementix. |
| America Intownhomes (Rh Eleventh Street, 37) | stays | at most 5 of 37 (14%) | US Bank lends on lots in pairs by purchase-money loan (2025-07-07 $905,000 and 2026-02-10 $1,140,000, Green Nook Ln / Golden Nectar Ln) and Southside Bank made one $580,000 house-sized loan (3303 Green Daisy Ln, 2025-06-26). Regions Bank holds $60M (2026-05-05) and $21M (2025-03-18) on the builder's Cottage Grove Lake land nearby: a line to ask about. Elementix. |

## How it was screened (method v3, three parts, from `entered_stage_on`)

- **A. Entity.** `match_entity` found HHHUNT HOMES RALEIGH DURHAM LLC (NC) and AMERICA INTOWNHOMES LLC (TX) exactly. For Sitterle the sheet name SITTERLE HOMES AUSTIN matched an entity with 0 loans since the plat and no related entities; the site loans are recorded to SITTERLE HOMES AUSTIN LLC, whose signers include Jeffrey Buell (the Owner in HubSpot), so that LLC is the builder. Loans were paged without the county filter (counts first, `scope='count'`).
- **B. Site.** Mortgages inside a box of plus or minus 0.012 degrees around the sheet's lat/lon, for the builder and for any borrower (`list_transactions`, business purpose, since the plat date), plus the builder's deeds in the box for HHHunt. `match_address` on each site address: 1002 Lamelia Ln matched exactly and has no documents; 100 Cottage Trail Dr did not match; 108 Ivy Ridge Rd matched only a different street (108 Ivy Brook Ln), so it was not used.
- **C. Related entities.** `get_entity_co_occurring_entities` for each builder. HHHunt's affiliates (HHHunt Homes Wilmington, HHHunt Lot Acquisition, HHHunt Wackena and others) and America Intownhomes' (Intownhomes Ltd, Texas Intownhomes, Austin Modern Lofts, Lou Ellen Homes and others) have no loan in the site boxes other than the Austin Modern Lofts co-borrower line on Cottage Grove Lake, which sits on another project. Sitterle Homes Austin (sheet entity) has none.

## Self-check (CLAUDE.md rule 5)

- The two CSVs use the same headers as `loan-status-d.csv` and `loan-status-input-d.csv` (verified by script). 20 loan rows covering 3 keys; every key is one of the three requested.
- Coverage recomputed from `loan-status-e.csv`, counting only per-house construction loans that are open and placed on the project: Sitterle 7 of 56, HHHunt 0 of 21, America Intownhomes 1 of 37 (5 of 37 if the two US Bank pairs, kind unclear, are counted). None reaches 75% in any case.
- Not possible: no recorded plat lot list, so lots are matched by street and unit number; Elementix has no loan-status field, so "open" means no satisfaction is on record.
- Found in passing, for Keenan: Summit At Morgan is staged "Building homes, 0 permitted", but HHHunt has sold 6 finished homes on Ivy Ridge Rd since the plat date. The project may be further along than the sheet says.
- Mortgage data is used here only for the financed check and the rep intel line (ground rule 3). It is not used for ranking or in any why-sentence.
