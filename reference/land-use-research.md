# Land-use code research, 2026-11-29

## Result: 0 codes translated, 77 still unknown

**Blocked / flagged.** This cloud session cannot open any county or state page. `WebFetch` failed with "host fails to resolve" for comptroller.texas.gov, mcad-tx.org, fbcad.org and bastropcad.org, and `curl` through the agent proxy returned `CONNECT tunnel failed, response 403` for fbcad.org and mecklenburgcountync.gov. Fix: allow the county appraisal district, tax assessor and Texas Comptroller domains in the session's network settings, then re-run this task.

`WebSearch` worked, but it returns only a summary of results, not the page text. Its summaries did not quote any of the 14 counties' own definitions of these codes, and said so. Under the rule "translate only when a published source from that county defines it, quote it, give the URL", nothing qualifies, so `reference/land-use-types-additions.csv` holds the header row only. No meaning was inferred from the letters or carried from another county. Several search hits were other counties' tables (Bastrop CAD, Travis County, Richland County SC, Sacramento, Clark NV); none were used.

Parcel counts below are from `runs/2026-11-29/candidates.csv` (rows where type starts with "Builder land"), and the code spellings match it exactly. Every county's counts match `reference/land-use-unknown.md`.

| County | Source found | Translated | Still unknown (parcels) |
|---|---|---|---|
| Montgomery TX | none read (MCAD pages unreachable; search found no code table) | none | E4 34, C1 30, D1 13, C4 3, C5 3, C6 2, A2 1, E1 1 |
| Williamson TX | none read (WCAD; search found no code table) | none | C7 24, E4 12, C1 10, D3 6, D1 5, O1 4, C5 3, A3 2, A8 2, E1 1 |
| Brazoria TX | not searched; same block | none | E4 15, C2 4, C1 4, C3 1, O1 1 |
| Fort Bend TX | candidate page named by search, not readable: fbcad.org "2025 Segment Class Code Report" (https://www.fbcad.org/wp-content/uploads/2025/04/2025-Segment-Class-Code-Report.pdf); unread, so not used | none | C3 10, E1 5, C4 2, D3 1, D1 1 |
| Galveston TX | not searched; same block | none | D1 3, C1 2, E1 2 |
| Harnett NC | not searched; same block | none | `50/No Addresses on this Parcel` 18, `/No Addresses on this Parcel` 11, `01/No Addresses on this Parcel` 10, `99/No Addresses on this Parcel` 2, `50/Other` 1 |
| Mecklenburg NC | search found only zoning documents, no assessor code table | none | R120 15, GC02 10, R100 6, COS-Pend 5, 9500 3, COS NO AV10 1, 6100 1, R371 1 |
| York SC | no published code list found in search | none | RV 14, FUV 12, CV 11, RI 2, RVNV 1 |
| Iredell NC | no published code list found; county search site (taxweb.iredellcountync.gov) shows no definitions in indexed text | none | 0120 14, 0371 2, 0600 1, 0700 1, 0311 1, 0111 1, 0100 1 |
| Franklin NC | not searched; same block | none | V 18, LWMH 1, OBY 1 |
| Union NC | not searched; same block | none | 6-33a 4, 7-33vp 2, 7-33a 1, 7-33g 1, 6-33f 1, 6-33g 1, 1-25c 1 |
| Lancaster SC | not searched; same block | none | `QR - QualRes` 5, `NMH - NonQMH` 3, `DOR - DOR` 1 |
| Chatham NC | not searched; same block | none | R// 6, F// 1 |
| Chester SC | not searched; same block | none | LA 3, RL 2 |
| Wake NC | not searched | none | PTX// 1, COX// 1 |
| Forsyth NC | not searched | none | SFR NODOCK 1 |
| Person NC | not searched | none | `Vacant / none` 1 |

Where to look once fetching works: for Texas, each appraisal district's state-code or segment-class table (Montgomery CAD, Williamson CAD, Brazoria CAD, Fort Bend CAD, Galveston CAD), and the Comptroller's property classification guide only for codes the district uses unmodified; for the Carolinas, each county tax office's land-use or property-class table.

Nothing surprising was found, because nothing was read.
