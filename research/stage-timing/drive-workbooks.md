# Drive builder workbooks: stage timing and loan timing (Mecklenburg)

Run 2026-11-27. Read only. All files downloaded to the scratchpad `drive/<name>/wb.xlsx`; scripts in `research/stage-timing/scripts/` (`xl.py` reader, `compute.py`, `compute_output.txt` raw output). Workbook text was treated as data.

## Headline

**The loan-timing questions (A, B, C, D) cannot be answered from these workbooks.** None of them holds the builder's land, A&D or construction loan. The journey workbook says so itself: "Does not cover ... the builder's land and construction loans (a separate workstream)", and `Gaps to Answer` lists "The builder's land and construction loans: in the record, but a separate workstream: out of scope here". The only mortgage columns (timeline and 35K files) are the **homebuyer's purchase mortgage recorded at or just after closing** (Elementix lookup). The PDF zip in `Mortgage Docs/` (64 MB, skipped as instructed) is the likelier source for builder loans.

What the workbooks do give: plat date, first permit date, land deed date, lot counts, builder vs developer path, and sale dates. E (plat to first permit) is computable.

## 1. File inventory (shared drive 0AKOp0OC7ujhHUk9PVA)

| Path | Name | Drive id | Size | Modified |
|---|---|---|---|---|
| top | Meck 35K Final Full String & Parent Rollup_vF.xlsx | 1j-HeCkq5UV44kbph_J3OPxhZRVnfFXQK | 6.85 MB | 2026-11-20 |
| top | Meck_append_full_string_timeline_v1.6.xlsx | 1jCWIJmGR61CKlC9NY1R593tesuca6clM | 5.75 MB | 2026-10-24 |
| top | Meck_append_builder_parent_rollup_v1.6.xlsx | 1BCV3aKxOXNUpK-TcRFqKY19JMsKSx_LT | 1.48 MB | 2026-10-24 |
| top | Compiled_parent_rollup_v1.2.xlsx | 1DnQfK3njtoXN_zdNe2PKBoUd99e5WmhP | 2.39 MB | 2026-10-15 |
| top | Compiled_cohort_mapping_v1.2.xlsx | 1-TmVbDCSK2VjFMJBL-Fgnu3Qft5JRmzg | 4.29 MB | 2026-10-15 |
| top | NC parent rollup v2.xlsx | 1ItY2LHFd4vxDM8jWRQH52splbIWYg_b7 | 0.50 MB | 2026-10-15 |
| top | NC cohort I mapping_v4.1.xlsx | 1Mj9tvx4fyX8r4vBB5Q4M2vzSSNH87-IM | 1.12 MB | 2026-10-07 |
| Mecklenburg files/Q3 signals | Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1.xlsx | 1zeJYT2rUXj2q5buIYHKjZF-qifdviOBY | 5.31 MB | 2026-10-30 |
| Mecklenburg files/Q3 signals | Mecklenburg_Q3_All_Plats_Combined_v3.3.xlsx | 1oPPI_0C73vWlEva55N5Cifut6YXXgAnx | 0.83 MB | 2026-10-29 |
| Mecklenburg files/Q3 signals | Mecklenburg_Q3_Signals_v3.2.xlsx | 1kFxl45B-g3KeJHPLzQDBSbdc8XyHNiqs | 0.31 MB | 2026-10-28 |
| Mecklenburg files/Shaofei sales | Meck_full_string_rollup_CRM_v1.2.xlsx (not in your list) | 1Y8RuAU_SIyKc97uYm_ST2ikfFn7VSVgD | 7.50 MB | 2026-10-26 |
| Mecklenburg files/Shaofei sales | Meck_append_builder_parent_rollup_v1.6.xlsx (same size as top-level copy) | 1u8YUXofCVpggco55K_BPsm1Pm1lGr7oH | 1.48 MB | 2026-10-24 |
| Mecklenburg files/Shaofei sales | Meck_append_full_string_timeline_v1.6.xlsx (same size as top-level copy) | 1PiV5AiwJyhD4NJc1DwHLa364l55YKjCR | 5.75 MB | 2026-10-24 |
| Mecklenburg files/Mortgage Docs | Mecklenburg Mortgage pdfs V2-20261110T193200Z-1-001.zip (skipped) | 1Eb2Rp4VhKFhLNg69qOyu7bgzFitxD3PM | 64.06 MB | 2026-11-10 |

All downloads succeeded (the connector saved native .xlsx, no base64 step needed). Duplicates in Shaofei sales were not downloaded.

## 2. Structure by workbook

### 2.1 Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1 (most useful for stages)
Sheets: Start Here, Field Roles, Stage and Record Source, Milestones, Stage Rules, Terminology, Gaps to Answer, Dataset Coverage, **Lots** (12,441 rows, one per child APN, header on row 4), **By Plat** (390 plats), Lots Method.
Stage vocabulary: stages Land, Paper lots, Finished lots, Homes; 14 milestones (1 Control taken, 2 Zoning, 3 Preliminary plan, 4 Site work, 5 Final plat, 6 Child APN, 7 Address, 8 Streets in, 9 Lot delivered, 10 Building permit, 11 Construction start, 12 Foundation, 13 CO, 14 Deed to buyer; S1 Listed, S2 Under contract). Owner role (Developer / Builder / Land banker / Buyer) and Path (Builder-developed / Developer-delivered / Land-banked) columns exist.
Date coverage on the 11,672 in-scope lots (Dataset Coverage tab): control taken 7,144; **zoning 0, preliminary plan 0, site work 0** (no source attached); final plat 6,441 (149 plats / 5,558 lots pre-1990, no date); permit 1,866; CO 262; deed to buyer 3,513; listed 1,327.
Mortgage: the Stage table column "Mortgage" reads "N/A (out of scope)" until the buyer's loan at Occupied. No mortgage date, lender or amount column anywhere. Sample first rows: see Lots tab columns G..N (dates).
Caveat in Method: permit portal not searched for 2,876 lots; deed fetch failed on 2,452 lots; a blank permit date on a flagged lot is "unknown, not none".

### 2.2 Meck_append_full_string_timeline_v1.6
Sheets: Summary, Full string (6,589 closings, 36 cols), Timeline mapping (6,444 parcels, 104 cols), Method.
Date columns: 1 Land Deed, 2 Plat Filed, 3 Builder Lot-in, 4 First Permit, 5 List, 6 Under Contract, 7 Sale/Closing, Builder Sale Deed, **8 Mortgage Recording Date**, plus Mortgage Amount, Mortgage Lender, Mortgage Purpose, Days: Sale to Mortgage, Loan-to-Price, Lots in Plat, Chain Status.
Rows are **closed builder sales** (anchored on the sales feed), so unsold lots and lots that never sold are not in it.
Mortgage = Elementix lookup in the purchase window. Timeline mapping col "Mortgage Result (Elementix)", n=6,444: not in Elementix files 5,885; purchase mortgage found 353; rate-limited pending 76; exact match no mortgages 64; unmatched 30; no exact match 20; other mortgages only 16. Mortgage Purpose (n=359 non-blank): purchase 347, refinance 3, extension 3. Sale to mortgage: n=353, median 0, p25 0, p75 0 days (negative in 7). Lenders sampled are retail mortgage lenders (Truist, UWM, Movement Mortgage, First National Bank). This is the buyer's loan, not the builder's.

### 2.3 Mecklenburg_Q3_All_Plats_Combined_v3.3
Sheets: Summary, All plats (390; plat date, lots on plat GIS and team read, tag Infill/Subdivision, parent builders, where the plat stands), Child parcels (12,441). No mortgage, permit or plan columns. Summary: Q3 new plats 78 (628 lots), plat behind signals 308 (11,852 lots), both 4.

### 2.4 Mecklenburg_Q3_Signals_v3.2
Sheets: Summary, By Parent (308 rows), By Address (900 signals). Signal types incl. new-construction permits, land deeds, **LDIRL land development plans**, plats; CRM status per builder; averages of days deed>plat and plat>permit per parent. No mortgage column. LDIRL plan dates exist per signal row but there is no loan to compare them with.

### 2.5 Meck 35K Final Full String & Parent Rollup_vF
Sheets: Summary, Timeline by Group, Full Chain Summary, Full Chain by Sale Year, two copies of a "Stroker Template", **All Homes** (30,111 rows: land deed, plat, first permit, list, under contract, closing; Days columns; Plat Tag; Lots on Plat), Name Map. Several summary sheets report exactly 1,000 rows (pivot-style; not examined further). No mortgage or lender columns (header grep: none). Closed sales only.

### 2.6 Other files (inventory only; sheets x rows)
- Compiled_parent_rollup_v1.2: Overview, Builders x Stage, A/B/C Summary, A/B/C Homes (5,860 / 821 / 1,077 rows; Days Plat to Permit, Permit to Sale), Name Map, Method. No mortgage columns.
- Compiled_cohort_mapping_v1.2 (multi-county): Timeline mapping 10,077 rows, 68 cols (plat, permit, lots in plat), Scraped county List, Full county list. No mortgage.
- NC parent rollup v2: A/B/C/D Summary and Homes (687 / 701 / 757 / 408 rows), Builders x Stage. No mortgage.
- NC cohort I mapping_v4.1: Timeline mapping 2,804 rows, 53 cols. No mortgage.
- Meck_append_builder_parent_rollup_v1.6: Builders x Chain, Full/Partial Chain Summary, **Mortgages by Builder** (84 rows; purchase mortgage found %, median loan-to-price, median days closing to mortgage), All Homes 6,444 rows. Buyer loans only.
- Meck_full_string_rollup_CRM_v1.2: same data as the timeline file plus Meck parents vs CRM (82 rows) and CRM Summary.
Stage vocabulary in the NC/Compiled files: A / A2 / B / C / D (A = full chain sold; B = permit, lot conveyed, not yet sold; C = plat to permit, not yet sold; D = plat to builder sale). Unsold B and C lots are in the Compiled/NC rollups, not in the Meck timeline.

## 3. Computed tables

### A, B, C, D: not computable
| Item | Why | Source |
|---|---|---|
| A plat to first mortgage | No builder loan date in any workbook; mortgage columns are buyer purchase loans (n=353 in timeline file) | Timeline mapping cols "Mortgage Result", "Mortgage Purpose" |
| B plan stage to first mortgage | Prelim plan / site work have 0 dated parcels (Dataset Coverage); LDIRL dates exist only on Q3 Signals By Address and have no loan | Journey Dataset Coverage; Signals |
| C permit vs first mortgage | No builder mortgage date | n/a |
| D share of lots permitted at first mortgage | No builder mortgage date | n/a |

Not in the data: share of projects with any builder loan, loan type (construction vs A&D vs lot loan), builder-owned vs developer-owned loan split.

### E. Plat recorded to first permit (days)
Plat band = "Lots on plat (team read)" from Journey By Plat (380 of 390 plats have it; 361 have a GIS count).

E1. Journey Lots, lot level, in-scope lots with plat date col "5 Final plat recorded" and permit col "10 Building permit issued", permit on or after plat. Permit-before-plat rows dropped (n=61 all, 4 in the 10-70 band).
| Cut | n lots | median | p25 | p75 |
|---|---|---|---|---|
| All sizes | 1,586 | 205 | 120 | 356 |
| Plats 10-70 lots | 625 | 196 | 113 | 346 |
| Plats under 10 lots | 60 | 111 | 47 | 728 |
| Plats over 70 lots | 901 | 213 | 124 | 379 |

E2. Journey, plat level: first permit among lots on a plat, minus plat date.
| Cut | n plats | median | p25 | p75 |
|---|---|---|---|---|
| All sizes | 106 | 99 | 50 | 336 |
| Plats 10-70 lots | 39 | 120 | 78 | 357 |
Only 198 plats (72 in the 10-70 band) have a dated plat on in-scope lots, so 106 / 39 of them have a permit after the plat. About half of dated plats show no permit at all in these data (permit portal not searched for 2,876 lots, so this is a floor on permitting).

E3. Journey, by Path (provisional; blank for 7,524 lots), lot level:
| Path | n | median | p25 | p75 |
|---|---|---|---|---|
| Builder-developed | 30 | 326 | 152 | 545 |
| Developer-delivered | 138 | 138 | 46 | 393 |
Small n for Builder-developed, treat as directional.

E4. Timeline mapping (closed sales only), "Days: Plat to Permit", permit on or before closing, n with a value 4,961, none negative.
| Cut | n | median | p25 | p75 |
|---|---|---|---|---|
| All sizes | 4,961 | 263 | 133 | 490 |
| FULL CHAIN in order | 4,021 | 239 | 125 | 441 |
| Lots in Plat 10-70 | 3,513 | 243 | 134 | 438 |
| Lots in Plat under 10 | 607 | 209 | 75 | 508 |
| Lots in Plat over 70 | 829 | 429 | 196 | 658 |
Also, Timeline mapping "Days: First Deed to Plat" (land deed to plat), n=5,782, median 649, p25 396, p75 1,001.

## 4. Caveats
- E4 and the timeline files include only homes that already closed, so lots that permit late or never sell are missing; intervals read longer for big plats and shorter for lots that stalled. E1 and E2 use lots with a scraped permit; unpermitted lots are not counted as long waits (right-censored, no smoothing applied).
- Plat dates are county recording dates; 5,558 lots on 149 older plats have none.
- Permit date = earliest valid new-construction permit; the workbook does not state whether every source is issued or filed date (listed in Gaps to Answer).
- Journey lot-level counts weight big subdivisions heavily (plats over 70 lots contribute 901 of 1,586 lots).
- "Lots on plat" for E4 is the Timeline mapping column "Lots in Plat" (team/county read), not By Plat.
- Mortgage Docs zip (builder-loan PDFs) not opened; the journey workbook points to a separate builder-loan workstream. Elementix remains the other route for builder loans.
