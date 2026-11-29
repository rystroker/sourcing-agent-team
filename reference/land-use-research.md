# Land-use code research, 2026-11-29 (second pass, network widened)

**Result: 28 of 77 codes translated, covering 136 of 408 parcels; 49 codes (272 parcels) remain unknown.** New rows are in `reference/land-use-types-additions.csv`; each quotes the county's words and gives the URL. Parcel counts are from `runs/2026-11-29/candidates.csv` ("Builder land" rows); every county and code in the additions file was checked against it as written.

Split of the 136 newly translated parcels: Common area or exempt 28, Residential vacant 26, Rural or farm 26, Vacant lots or tracts 19, Residential 17, Commercial or industrial 6, Has a building or improvements 8, Farm-tax valuation 5, Other 1.

Checked by re-reading the saved sources after writing: Fort Bend C3, Iredell 0371, Galveston D1, Brazoria C2, and the Williamson C1 record all match the quoted words.

## Texas

| County | Source | Translated | Still unknown (parcels) |
|---|---|---|---|
| Fort Bend | Fort Bend CAD Residential Appraisal Manual, Rev. 2/06/2019, section 10.4 "State Code List" (https://www.fbcad.org/wp-content/uploads/2020/01/Residential-Appraisal-Manual.pdf). It is a 2019 manual; the 2025 Segment Class report on the same site is an improvement-class table, not the state codes. | C3 10, C4 2, D1 1, D3 1, E1 5 (all 19) | none |
| Brazoria | Brazoria CAD building attributes sheet, "LAND CODES" list (https://brazoriacad.org/wp-content/uploads/2024/02/attributes.pdf) | C1 4, C2 4, C3 1, E4 15, O1 1 (all 25) | none |
| Galveston | GCAD "State Property Tax Division (PTD) & GCAD Property Category Codes" (https://galvestoncad.org/wp-content/uploads/2024/07/State-Property-Tax-Codes.pdf) | C1 2, D1 3, E1 2 (all 7) | none |
| Williamson | No code table found. Labels are the ones printed beside the state code on WCAD's own public property records (search.wcad.org; record URLs are in each row's basis). The Comptroller's 2026 Property Classification Guide (https://comptroller.texas.gov/taxes/property-tax/docs/96-313.pdf) lists only the broad categories (A, B, C1, C2, D1, D2, E, F1 ...), so it does not define these sub-codes. | C7 24, E4 12, C1 10, D3 6, D1 5, O1 4, A8 2, E1 1 (64) | C5 3, A3 2 (no record label found) |
| Montgomery | MCAD's site (mcad-tx.org) is a script-driven page that returns no text to curl, and esearch.mcad-tx.org fails TLS verification (not bypassed) and does not resolve in WebFetch. A search summary says MCAD records label E4 "Vac Rural Land over 5 acres", but I could not open that record, so it is not used. MCAD's "State-Class-Codes.pdf" appears to be a capitalization-rate notice, not a code list. | none | E4 34, C1 30, D1 13, C4 3, C5 3, C6 2, A2 1, E1 1 (87) |

Notes on Texas:
- The same letters mean different things by county, which is why nothing was borrowed. Brazoria C2 is "Commerical/Industrial in city limits" (the state guide's C2 is colonia lots); Williamson C1 is "Vac Res Land - 20ac Or Less"; Fort Bend C3 and C4 are vacant residential lots.
- Galveston also publishes a separate "LAND TYPE CODES" table (https://galvestoncad.org/wp-content/uploads/2025/02/LAND-TYPE-CODES.pdf) in which C1 is "Pecan Orchards", D1 "Improved Pasture and/or Hay", E1 "Native Pasture/Mostly Clean". I used the state-category table because Keenan's column is described as the state code. If the column is actually the land-type code, the three Galveston rows are wrong; Keenan should confirm.
- Fort Bend D1 "Ranch Land" and Williamson D3 "Dry Crop Or Farmland" are mapped to Rural or farm because the wording does not say they are tax-valued as agricultural; only Williamson D1 "Qualified AG Use" is mapped to Farm-tax valuation.
- Brazoria O1 is mapped to Other: the definition is a valuation category ("Inventory Lots/Developers Discounts"), not a physical land type.

## North and South Carolina

| County | Source | Translated | Still unknown (parcels) |
|---|---|---|---|
| Iredell NC | Iredell County 2023 Reappraisal, Land Appraisal Procedures, "LAND USE CODES" (https://www.iredellcountync.gov/DocumentCenter/View/20753/2023-Chapter-04-Land-Appraisal-Procedures) | 0120 14, 0371 2, 0100 1, 0111 1, 0311 1, 0600 1, 0700 1 (all 21) | none |
| Mecklenburg NC | no published code list found (searches returned zoning ordinances and the Polaris site; Polaris pages returned a proxy error). R100, R120 etc. may be zoning-style labels. | none | R120 15, GC02 10, R100 6, COS-Pend 5, 9500 3, COS NO AV10 1, 6100 1, R371 1 (42) |
| Harnett NC | no published code list found | none | `50/No Addresses on this Parcel` 18, `/No Addresses on this Parcel` 11, `01/No Addresses on this Parcel` 10, `99/No Addresses on this Parcel` 2, `50/Other` 1 (42) |
| York SC | no published code list found; the county's "Land Use Codes" page sits on yorkcountysc.gov, which this session cannot resolve | none | RV 14, FUV 12, CV 11, RI 2, RVNV 1 (40) |
| Franklin NC | no published code list found | none | V 18, LWMH 1, OBY 1 (20) |
| Union NC | unioncountync.gov documents return 403 from this session; no list read | none | 6-33a 4, 7-33vp 2, 7-33a 1, 7-33g 1, 6-33f 1, 6-33g 1, 1-25c 1 (11) |
| Lancaster SC | county's 2025 Reassessment Guide on cms9files.revize.com returns 403; no list read | none | `QR - QualRes` 5, `NMH - NonQMH` 3, `DOR - DOR` 1 (9) |
| Chatham NC | chathamcountync.gov documents return 403; no list read | none | R// 6, F// 1 (7) |
| Chester SC | no published code list found | none | LA 3, RL 2 (5) |
| Wake NC, Forsyth NC, Person NC | not searched this pass (4 parcels in all) | none | Wake PTX// 1, COX// 1; Forsyth SFR NODOCK 1; Person `Vacant / none` 1 |

## Surprises
- Williamson C7 (24 parcels, the largest single code translated) is "Commonly Owned Area Or Greenbelt": common land, not a buildable tract.
- Brazoria C2 (4 parcels) is commercial or industrial, not colonia lots.
- Iredell 0120 (14 parcels) is "SINGLE FAMILY RESIDENTIAL RURAL ACREAGE": residential-use acreage; the code does not say whether a home stands on it. Iredell has four common-area codes (0111, 0311, 0371) across 4 parcels.

## Where to look next
Montgomery (87 parcels): the MCAD code table or a property record label for each code, read in a browser. York, Union, Lancaster, Chatham: allow yorkcountysc.gov, unioncountync.gov, cms9files.revize.com and chathamcountync.gov (403 or unresolved here). Mecklenburg, Harnett, Franklin, Chester: ask the tax office for the land-use code table.
