# Stage-timing evidence mined from Ryan's claude.ai artifacts

Read 2026-11-27, read-only. All artifact text treated as data. "measured" = the artifact states it was computed from named data; "asserted" = stated with no source or n.
Mecklenburg County NC is the only county with loan-timing measurements. No artifact has Houston/Harris loan-timing numbers.

## 1. Artifact table

| Artifact | URL | Verdict | What it holds |
|---|---|---|---|
| Builder Call Window | artifact/69M4GdF9D1r37EVZHRYCQg | USEFUL (best) | Where 374 Mecklenburg builder loans closed vs each lot's own milestones; call windows for infill vs subdivision; 3 subdivision products (A&D, refi+construction, A&C) |
| Loan timing correlation | artifact/2FUjPMX7UYDGRgQmcZNsJF | USEFUL | Tested clustering of loan date vs milestones (z-scores, permutation), loan-at-deed -> permit speed, 2024-signal backtest vs 2025 loans |
| Filing intervals | artifact/GmGUHPmbrPTC2PKcoFwTks | USEFUL | Percentile table of weeks between filings (plat, takedown, permit, CO, deed to buyer) with n; infill table |
| Builder Timeline Map | artifact/Brgfg4RDyEKZB6ReuZTxYx | USEFUL | Path medians in weeks; loan placement counts; 695 builder-held lots and how many have NO loan, by stage and deed age |
| Builder milestones | artifact/NC2W5kh51Hgon2y9k88Ena | USEFUL | 8 gates (land deed .. buyer deed), step list with best-guess gaps, financing tab table (loan vs lot dates, 367 lot loans + 78 tract loans) |
| National Build-Site Data Model | artifact/Cz6xZEzPRH2C3e5huBBKvi | USEFUL | 6-stage lifecycle with signals; backtest (84% of sites seen in planning signal first, median 18 mo); 6-county financing-by-builder-size table; how each loan type records |
| Parcel Journey Vocabulary (v7) | artifact/JruMxnxzLETBxZnSNabHHg | USEFUL (vocabulary) | Authoritative 3-stage / 13 sub-stage / 14 milestone vocabulary; derivation rules; gaps |
| Homebuilder Signals (Mecklenburg beta, rev 16) | artifact/EiG15NN6sxGHCxRi2dcabg | USEFUL | Financing-window logic (the nearest thing to "call windows"), urgency score, inventory-by-stage counts, sub-stage definitions, LDIRL correction |
| Mecklenburg Signals Glossary | artifact/BWTuZ4qhzNt7xhiqh3iwmm | USEFUL (vocabulary) | Signal types (Land deed, LDIRL, Plat, Permit), medians, "permitted still unsold" = strongest financing leads (asserted) |
| County loan playbook | artifact/QMpoSKirjjJXkhQJnGjSNM | PARTLY | "Plat is public 7-10 months before the builder's loan" (no n on page); who-borrows-when groups; unseen-borrower gap |
| Land Loan Placement Handoff | artifact/9iXM8opUVxFjxCCd74LJ3D | PARTLY | Why tract/land loans cannot be tied to a project: 563 of 694; screening caveat for any loan-based "financed" test |
| Mecklenburg Builder Acquisitions | artifact/EGeeQxVyhkfFyQQhDbLPkM | PARTLY | Plat -> builder lot purchase median 4.2 mo (n 36 lots) |
| Construction Signal Intelligence | artifact/4i5PPG1tRR1z7do7pRZkq8 | PARTLY | Chained medians + "financing starts at plat, ~2 month window" claim; tiny n (18-32), no loan data behind the claim |
| A1 Builder Intel: Pipeline & Timeline (Slides) | artifact/Ah9fiXSX9FxrwKPcwCq9us | PARTLY | Mecklenburg median days table (n 14,465 homes); 5 builder timelines |
| Builder Inventory Timelines From Public Records (Slides) | artifact/EYmmuA5WB5vitm5URBvSJk | PARTLY (concept only) | 4-stage inventory model (Land/Paper/Finished/Homes) and the three matches; slide says bars and loans are illustrative, NOT data |
| Mecklenburg Inventory by Stage (extra) | artifact/MhzLDmgVtGzL7rtgo334PQ | PARTLY | Older (Oct 28) 6-step stage strip incl. "Unfinished Lots"; row-level lineage; no timing stats beyond Signals |
| New Builder Inventory Dashboard Nov25 / "Six-Metro Builder Outreach" | artifact/Ltqk3vUC3NFaiuiontGWvM | PARTLY | Atlas step bar: Land, Zoning, Plans, Site work, Lots ready, Building, Built out, with steps 5-6 ("Lots ready", "Building") highlighted as a window; priority points from recorded-loan maturity |
| Ellington Builder Buy Box | artifact/5uzAEySuBhSHX4BnHisjJ3 | PARTLY | Project stage buckets used on Keenan-style data: Land parcels, Platted, Building, Stalled, Sold-out, Built-out; "only 53 of 174 platted projects carry a stage date" |
| Mecklenburg Loan Documents | artifact/5tTVx8iCDVERU2r1YouUti | NOT for timing | 25 hand-read recorded loan docs; A&D example (Wilora Lake 2022); small private 1-year single-lot notes |
| Project-Loan Targets (extra) | artifact/DNTD4y1f7ygoAeEhLDKnCm | NOT | 5-75 home project-loan targets by volume; no stage timing |
| Lifecycle Stage Briefing | artifact/Hk1KAvfkKxVmqPrtUUaL3h | NOT | HubSpot lifecycle stages (Known..Customer), not county stages |
| Stage A Before and After | artifact/CijLox2kcwMEGt9QQ7cPwE | NOT | Loan-flow steps "Source, screen, match"; no timing |
| Builder tag groups | artifact/QHdtSv49qFp6G9pjD1SFp6 | NOT | Docs-type; rendered page contains only the title "Claude Docs" (141 files, content not exposed by this read) |
| Builder Stage Radar | artifact/GNQ8hSxtWU2Lhxf2Xw69MF | NOT READ (data in store) | Dashboard-type artifact; content lives in an artifact database, not readable by the page read. Title only. |
| Avenue One Builder Profiles with Permits | artifact/7a1kftL8HZZeKXK41uyyid | NOT (no numbers exposed) | 10 builders, 7 NC counties, closed sales Jan 2023 - Sep 2026; per-builder 'typical timeline' but values are in interactive charts the read did not expose; no loan data |
| A1 Builder Leads: Project Cards | artifact/AmVgcNXs85QECHRxcjHzrs | NOT READABLE | Public third-party artifact; page text is only the word 'Slides'; no content exposed |
| Builder Pre-Score: Lifecycle Draft (Slides) | artifact/Po198cwwkfLLVyHaRiunE8 | NOT for timing | 4-event lifecycle model (Deed, Plat, Permit, Sale); Pre-Score -> Post-Data Pull (~1 week) -> Official (~2 weeks). No county timing data. Only lifecycle.html and phases.html read; other slides (timeline-investor, flow, audit-trail, execution-risk) not read |

## 2. Quantitative claims, useful artifacts

### 2.1 Builder Call Window (updated 2026-10-30)
Source stated on page: Deeba's Parcel Journey Map v4.1 (12,441 lots on 390 Mecklenburg plats; 11,672 in scope); 17,906 Elementix Mecklenburg loans; 374 business-purpose loans matched to parcels by street address. Builder type = plat's infill tag, or a controlling party holding 4 or fewer lots.
- Infill track: 1,810 lots, 274 of 374 matched loans. Note median 13 months; 62% of notes <= 24 months; median $420K. [measured, source above]
- Infill loans by moment (n=274): 27 before builder's deed (seller's loan), 143 at builder's deed (+/-2 wks), 47 on a parcel held with no permit (refinance), 3 at permit, 10 construction/draws/extensions, 37 after deed to buyer (buyer's mortgage). "Loans closed here: 190 of 274 (69%)" = deed + held-parcel refi. [measured]
- Infill leg medians: builder's deed -> permit 5.8 mo; permit -> CO 10.6 mo; permit -> deed to buyer 10.3 mo; plat -> builder's deed 17.9 mo (old plats). [measured, "on lots carrying both dates"]
- Subdivision track: 9,862 lots, 100 matched loans (facilities rarely record per lot). Note median 26 months, $515K median. 53 of 100 are refinances. [measured]
- Subdivision loans by moment (n=100): 5 before builder's deed, 2 at plat, 34 at the takedown deed (+/-2 wks), 9 refinancing held paper lots (no permit), 1 at permit, 3 construction, 19 no milestone dates, 27 buyer's mortgage after deed to buyer. "43 of 100 lot-level loans" at takedown or held-lot refi. [measured]
- Subdivision leg medians: plat -> takedown 6.9 mo; takedown -> permit 11.3 mo; permit -> CO 7.2 mo; permit -> deed to buyer 6.8 mo. Plat -> permit 3.7 mo infill, 6.8 mo subdivision. [measured]
- Permit stage: 3 infill loans and 1 subdivision loan at the permit: "too late for both... the money is placed." [measured counts, interpretation asserted]
- A&D context: "New plats this quarter were recorded by developers for 177 lots and builders for 43." Across lots with a known path: developer-delivered 2,981, land-banked 1,786, builder-developed 74. [measured]
- Proxy: on 54 recent plats where the plat party's deed came first, deed -> plat median 17.9 months (4 under 9 months, 16 over 24). Includes site work. [measured]
- Paper-lot refi targets: 88 paper lots held 11+ months with no permit, by builders who record debt (Epcon Quail Park 52, Vineyard Row 14, Enclave at Carrington 8, Preservation Point 5, Image Custom 3). Filtered from 931: the other 843 lots sit with 14 holders with no recorded loan in the county since 2022 (DRB 295, Tri Pointe 134, Stanley Martin 124, Meritage 117, LGI 58) -> "corporate balance sheets; not a private-lender call". [measured]
- 177 paper lots on 4 developer plats not yet taken (Banner CV 82, Wayford 81, Bethel Road 12); 1,786 lots land-banked on 27 plats. [measured]

### 2.2 Loan timing correlation (updated 2026-11-14)
Source stated: tested Nov 13, 2026 on Deeba's 35K sold-home rollup and v4.1 lot file against Elementix loans (through Oct 29). Non-national builders only. Population: 733 loans on 35K homes; 262 on v4.1 lots; 904 non-national homes with a lot deed and permit for velocity.
- 91% of PURCHASE loans sit within 14 days of the builder's lot deed. All loans: 56% at deed vs 4% by chance; on v4.1 lots 69% vs 9%. "Partly definitional: purchase money is filed with its deed." [measured]
- 32-38% of loans Elementix labels "refinance" also sit within 14 days of the lot deed, vs 7-13% by chance (construction loan recorded the day the lot is taken). Rest sit mid-hold, median 11 months after the permit. [measured]
- Permit, listing, contract, sale: no bump. 2% of loans sit at the permit and not also at the deed (62 of 74 loans near the permit are also at the deed). Listing/contract below chance (5-9% vs 11-18%). [measured]
- Velocity: median lot deed -> permit 83 days with a loan at the deed vs 170 without (p < 0.0001; replicates 81 vs 164). v4.1 deed -> sale 545 vs 1,414 days (p 0.01). After permit: permit -> sale 277 vs 248, not consistent. [measured]
- Term: median 12-14 month fixed note ("13 mo"); no link between term and build length (rho 0.09, n 222). 1-9 home builders rho 0.32. [measured]
- Maturity: share that refinance/extend when loan matures before sale 29% vs 5% when it covers the sale. One loan in three runs out; private money 34%, banks 4%. [measured]
- Loan/price: median 0.65 of eventual sale price. [measured]
- Backtest, 2024 signals vs 2025 loans: land deed by builder-developer -> 20 of 28 (71%) borrowed within two weeks, 23 of 28 within a year; v4.1 lots: builders 18 of 29, developers 2 of 6, land bankers 0 of 3. [measured]
- Plat as trigger: median plat -> first takedown 105 days on 31 of 103 2024 plats where lot buyer was not the plat party (the other 72 already builder-owned). 18 of 31 first takedowns financed at the deed. [measured]
- Maturity backtest: 23% of loans maturing in 2025 still open past maturity; 70% paid off; new recorded loan on same address followed only 1 in 9. [measured]
- Takedown batches: 26 of 195 2024 first takedowns show a second batch (13%, median 120 days apart) - "not confirmed". New LLC traced to parent: 5% of 1,354 first-time borrowers of 2025. [measured]
- Stated revised rule (asserted/interpretive): "a land deed by a builder or developer is the one reliable trigger. A plat is a trigger only when the plat party is not the lot buyer, and then the takedown comes in about three and a half months."
- Caveats stated: loans with no street address (blanket/tract) invisible, so "unfinanced" is a floor; only 25% of non-national loans resolve to a named builder (rest are project LLCs); 35K = sold homes only.

### 2.3 Filing intervals (updated 2026-11-04)
Source stated: Parcel Journey Map v4.1 (Deeba, Oct 30, 2026): 11,672 in-scope lots on 390 Mecklenburg plats; subdivision = every lot not on an infill-tagged plat. Weeks; only lots with both dates in order. [measured]
| Leg | n | P10 | P25 | Median | P75 | P90 |
|---|---|---|---|---|---|---|
| Plat -> takedown deed | 1,909 (3,439 had deed before plat) | 3.6 | 6.1 | 31.7 | 57.0 | 160.5 |
| Plat -> building permit | 1,533 | 10.5 | 17.3 | 30.1 | 50.4 | 74.1 |
| Takedown deed -> permit | 943 | 5.0 | 12.7 | 53.0 | 179.7 | 245.7 |
| Permit -> listed | 302 | 3.3 | 7.1 | 15.9 | 27.0 | 50.7 |
| Permit -> CO | 256 | 15.6 | 22.7 | 36.2 | 54.9 | 71.2 |
| Permit -> deed to buyer | 520 | 16.9 | 21.8 | 30.4 | 44.6 | 60.1 |
| Listed -> under contract | 962 | 0.1 | 0.7 | 2.9 | 10.1 | 24.0 |
| Under contract -> deed to buyer | 816 | 3.6 | 4.6 | 7.3 | 19.9 | 48.2 |
| CO -> deed to buyer | 156 | 0.1 | 0.6 | 1.3 | 4.3 | 11.5 |
| Plat -> deed to buyer | 2,112 | 25.3 | 37.0 | 59.3 | 99.3 | 179.2 |
| Takedown -> deed to buyer | 3,025 | 13.0 | 21.9 | 53.1 | 120.7 | 225.1 |
Infill (n small): plat -> takedown median 16.0 (n 49), plat -> permit 12.9 (n 53), takedown -> permit 60.4 (n 40), plat -> deed to buyer 97.1 (n 28). Page says: "directional". Note the wide plat->takedown spread (P25 6 wk, P75 57 wk, P90 160 wk).

### 2.4 Builder Timeline Map (updated 2026-11-13, "Single-family only")
Sources stated: Elementix Mecklenburg loans (17,906, Oct 29); Parcel Journey Map v4.1 (12,441 lots); Meck 35K Parent Rollup (30,111 sold homes, 2022-25); Deeba's timeline v1.6 and Signals v3.2.
- Path, medians in weeks: land deed -> plat 94 (n 20,657); plat -> takedown 52 (n 15,290, developer-delivered lots); takedown -> permit 70 (n 14,925); permit -> buyer deed 28 (n 21,435); inside the sale permit -> listed 18, -> contract 5, -> close 7. Subdivision 3.4 yr land deed -> buyer deed; infill 3.0 yr. Infill: parcel deed -> plat 77 wk (n 332), permit 15 wk, sold 41 wk. [measured on 30K sold homes; v4.1 gives faster numbers because it only sees lots that already moved: plat -> takedown 29, takedown -> permit 54 - page says use the 30K figures]
- Warning: Permit -> CO 37 wk rests on 235 lots; permits dated on 15% of active lots, COs on 2%. 1,727 active lots and 10,238 sold homes have the builder's deed BEFORE the plat (builder-developers fall out of takedown measure). Old 18-month deed->plat figure retired; measured 22 months on 20,657 lots.
- No file dates: rezoning, preliminary plan, site work, streets in, utilities accepted, construction start, foundation. Columns exist and are empty. Would be filled by planning case files, grading permits (LDIRL), street acceptance, POSSE/Accela inspections.
- Loan placement: subdivision lot at takedown = 32 loans, 80% recorded same day as deed; permit follows ~5 weeks later; 0 of 23 dated permits had a loan within two weeks. Infill house purchase 147 (permit ~14 wk after loan; sale ~55 wk after). Existing house years in 89 (renovation/knockdown). Later than deed 96 (median 4 months after deed, ~a year before sale). Raw-land tract loans tied by borrower name: 25 before plat, 29 after, 24 undated ("low"). 32 refinance-flagged, private money, 6-19 month terms recorded with the purchase deed (bridge/construction). [measured, n as shown]
- The inverse (key for "least likely financed"): 695 single-family lots bought by a builder or developer since Jan 2024 and not yet sold. 81 financed on the lot (73 paper lots, 6 finished lots); 161 financed by the holder not on the lot ("likely a blanket"); 427 no loan anywhere. 326 of the 427 sit with 7 nationals (NVR 90, Meritage 72, Eastwood 47, Clayton 34, DRB 32, SDH 26, Tri Pointe 25); other 101 lots with 51 small holders. [measured]
  By stage: Finished lots 245 held, 160 with no loan anywhere (65%), 6 financed on the lot. Paper lots 446 held, 266 no loan (60%), 73 financed on the lot. "The money that is recorded sits on paper lots, at the takedown." By deed age: 0-6 months 51% no loan, 6-12 months 68%, 12-24 months 76% (part is the Oct 29 loan-export cutoff). Real unfinanced small-builder population: "a few dozen lots, not hundreds". 26 lots: holder borrows elsewhere but nothing within 90 days of the deed (cash buys).
- Caveats: 159 of 397 lot loans paid off, 98 past maturity; "These shares describe the market: No"; national builders' balance-sheet financing not seen; 2022-26 history on one quarter's plats.

### 2.5 Builder milestones (updated 2026-11-17) - Financing tab
Gate-to-gate medians (page note): plat to permit 30 wk, permit to CO 36 wk, CO to buyer deed 9 days (Parcel Journey Map v4.1). Segment labels on the track: 10 mo, 10 mo, 13 wk, 17 wk, 17 d, 34 wk, 9 d. "Every step-level number, and the land-side totals, is a best guess." Step-level best-guess gaps (asserted): rezoning +2 mo, hearing +3 mo, council vote +1 mo, prelim plan filed +1 mo, site plans approved +3 mo, grading permit +1 mo, clear and grade +6 wk, water/sewer +6 wk, storm and roads +8 wk, bond posted +2 wk, final plat filed +1 wk, final paving +4 wk, APNs/addresses +3 wk, utilities accepted +4 wk, house plan +6 wk, permit app +1 wk, city plan review +4 wk.
Financing table (367 of 397 lot loans matched by address, Nov 13, after property-type filter) [measured]:
- At the deed (very high confidence): takedown on a dated plat 32 (one-unit purchase 8, refi 1; multi-unit purchase 6, refi 17); pre-1990 plat 139; parcel bought before infill plat 7. 80% same day as deed.
- Later, months after deed: before deed 35; 0-3 mo 10; 3-6 mo 11; 6-12 mo 18; 1-2 yr 12; 2-5 yr 9; >5 yr 1; no deed date 4.
- Existing house (renovation/knockdown, Ryan rule Nov 13: loan >1 yr after last sale or house on tax roll): 89 (<$300K 42, $300-750K 35, >$750K 12).
- Tract loans (78): before plat 25 (multi-unit), 0-3 mo after 6, 3-6 mo 3, 6-12 mo 9, 1-2 yr 1, 2-5 yr 2, >5 yr 8, no plat date 24.
- Unmatched (Nov 10 split): of 1,214 loans, 520 matched to a lot, 694 not (tract loans, no street address). Of 419 named unmatched borrowers 116 (28%) builders/developers; 275 (40%) have no borrower name; builder loans median $1.2M, 98 of 116 refinances.

### 2.6 National Build-Site Data Model (6 Nov 2026; content through 24 Nov)
- Stage durations/timing: "1 - Raw land: 1-3 years before homes"; site plans in review median 143 days to approval in Charlotte; "5+ new addresses on one street (a median of 280 days before the first permit)". [measured, no n on page]
- Backtest: of 697 sites whose first home permit came 2023 or later, 588 (84%) appeared in a planning/approval signal first, median 18 months ahead; best sources: new addresses (402), Charlotte land-development projects (220), plan layers (206). [measured]
- Loans placed on parcels: 25,600 of 36,515 Elementix loans (70%). Elementix purpose is only Purchase/Refinance/Extension; a construction loan recorded without a deed reads as a refinance.
- How builders finance (field note, 18 Nov; "Our data, 6 counties, 430k new homes since 2016") [measured]:
  | Builder group | Builder's own recorded loan on the home | Loan covers one lot | Median |
  |---|---|---|---|
  | Small and mid builders, established neighbourhoods | 43-45% | 90-94% | about $650k, recorded about 3 weeks before the permit; home sold 11-15 months later |
  | Small and mid builders, subdivisions | 18-19% | 45-69% | $350-620k |
  | National builders (1,000+ homes) | 1-7% | 22% | multi-lot lines and model-home loans |
  Nationals borrow unsecured at corporate level and control lots via land banks (Lennar 98%, D.R. Horton 75% of lots optioned). "Small builders, Avenue One's market, leave a recorded loan on most projects" (asserted summary of the table; note subdivisions are only 18-19% on a per-home basis).
- How each financing type is recorded: land purchase = lien on acreage on day of land deed; A&D = large lien on tract before plat, then lot-by-lot partial releases; per-home construction = one lien per lot weeks before permit, released near sale; bank master line = one lien over many lots or master DOT + per-lot supplements; seller financing; land-bank options = deeds to land bank then batch takedowns; never visible: mezzanine, equity, corporate debt. Matching loans to builders by name found only 6% of small builders' own loans in Mecklenburg (19-29% Texas).
- Houston/Texas notes: Texas can't show prices (non-disclosure); county scorecard run per county. Texas MUD/CDD districts fund infrastructure. No Houston timing statistics on the page.

### 2.7 Homebuilder Signals (Mecklenburg beta, rev 16, Oct 30)
County signals Aug 17 - Oct 14, 2026; enriched Oct 28. Financing windows (WINDOWS table; points are "base" urgency) [asserted design rules, not measured]:
- "Open: land moving, homes next" base 45: lots being created/bought and homes not started, so the construction money is not placed yet; need A&D now, vertical next.
- "Open: starts with no recorded loan" 45: permits pulled with no loan on record in 24 months (cash or a lender we cannot see).
- "Open: borrowing loan by loan" 35: five or more loans in 24 months, mostly private lenders.
- "Likely placed" 15: starts are up and a bank is already on the loans.
- "Refinance only" 10; "Quiet" 5 (one signal this quarter).
Urgency 1-100 = financing window up to 45 + units in play up to 20 (20 pts at 20+ parcels needing money now) + target units up to 20 (20 pts at 15+ parcels in planning or permitted) + freshness up to 15 (latest signal within 3 weeks 15, 6 weeks 10, 11 weeks 5).
Leads tab rev 15 (Oct 30): "Call now" vs "Next 60 days"; signals: Subdivision = note maturing, paper lots held with no permit, plat recorded with no taker, lot grading permits pulled (next phase); Infill = note maturing, deed to buyer recorded, infill plat recorded, parcel held. Only builders with a recorded business-purpose loan in Mecklenburg since 2022. "From the Builder Call Window work (Oct 30): the call belongs before the deed that closes the loan."
Correction logged (rev 15): LDIRL was read as a land development (A&D) plan; "Checked against the lots: it is never before the plat (0 of 67), it files the same day as the building permit (median 0 days), and 66 of 137 LDIRL lots are already permitted. It is a per-lot grading permit." Moved to "Next 60 days, building now, next phase". [measured]
Held-lot and permit-stage signals exclude 924 lots held by builders with no recorded loans (publicly traded/balance-sheet builders).
Inventory by stage (this quarter's filings, Aug 17 - Oct 14): Land 180 units (162 sites; share 3%), Paper lots 707 lots (130 sites; 606 of 707 platted this quarter; 13%), Finished lots 4,668 lots (258 projects; 84%). Months in stage now vs historic: Land avg 28.4 vs 20.0, median 0.9 vs 15.0; Paper lots avg 1.2 vs 9.0, median 1.1 vs 6.0 (historic range 0-334). Top holders Finished lots (vacant): NVR 815, Tri Pointe 442, DRB 411, Smith Douglas 389, Lennar 223. [measured]

### 2.8 Mecklenburg Signals Glossary (data as of Oct 28, 2026)
Counts: Land deed 222, LDIRL 155, Plat 82, Permit 441, "Home sold" 30. Medians: 582 days deed -> plat, 211 days plat -> permit, 36 days median since permit. 371 permitted-still-unsold: "permits with no sale since, so the builder is likely carrying construction cost. These are the strongest financing leads" [asserted]. File: 3,559 raw signals -> 900 rows; 308 parents; 53 "call now" builders. Caveat: "Putting LDIRL before the plat is my reading of the process; the file's timelines don't include it" (later disproven, see 2.7).

### 2.9 County loan playbook (updated 2026-11-19)
- "the plat is public 7 to 10 months before the builder's loan. This is the heads-up." [stated, no n; conflicts with other medians - see section 5]
- "Loans we can see coming: 1 in 2 of the multi-unit loans taken by companies in our lot file"; best rules do it with 30 names instead of 91, and 14 of the 30 borrowed. "Loans we cannot see coming: 3 in 4 of multi-unit borrowers are not in our lot file at all." Deed -> multi-unit loan: only 2% of deeds by a company with no loan on record. Plats flag Builders "two in three" (by group). 2025 multi-unit loans by group: Developer 20 (11 flagged ahead), Land banker 8 (5), Builder 31 (10-20 of ~32), Company role unconfirmed 12 (10), Not in lot file 241 (27-35). Backtest honesty: first run 0.41 used future loans; fixed 0.33; noise 0.03 year to year. [measured, Mecklenburg, 2025 scoring year; n shown]
- Playbook stage table (asserted descriptions): Land: loan signed the day the land deed records, "zero notice"; Platted lots: takedown loan signed with the builder's lot deed; Finished lots: construction loan, often recorded as a refinance of the lot loan; "the permit comes after the loan. No notice."

### 2.10 Land Loan Placement Handoff (Nov 4)
563 of 694 project-level (tract) loans cannot be tied to a project (81%); 520 loans sit on individual lots; 17,906 loans in Mecklenburg; 694 no-address business loans median $1.85M; 131 of 694 tied to builder by name (78 by plat parties). A loan's Doc ID is the county recording number; the deed it financed is usually 1-3 instruments before it; 132 loans already line up inside Deeba's 8-week deed window. Implication: any "financed" screen that uses address-matched loans will miss project/tract loans.

### 2.11 Others (partly useful)
- Mecklenburg Builder Acquisitions (county records as of Oct 14, 2026; 791 parcels with a filing Aug 17 - Oct 14; 24-month window Oct 15, 2024 - Oct 14, 2026): 89 land deals (184 parcels, 67 in last 12 months), 25 lot deals (49 lots); plat -> builder purchase median 4.2 months (36 lots on plats <= 3 years old; range -1.4 to 16.6; negative = bought before plat recorded). Land = purchase with no plat on record before it. [measured]
- A1 Builder Intel (method slide, counts as of Nov 4, 2026): Mecklenburg median days land->plat 661, plat->permit 259, permit->list 97, list->sale 126, permit->sale 199, n 14,465 homes. Northway (n 86): 146 / 53 / 201 / 60 / 274. Epcon (n 8): 697 / 49 / -31 / 322 / 304. Brookline (n 61): 1,057 / 174 / 140 / 135 / 252. Note permit->list and list->sale rest on far fewer homes (Northway 34, Epcon 4, Brookline 1). "Next milestone (est.) = latest signal date + builder's own median lag." [measured medians, estimates asserted]
- Construction Signal Intelligence (Charlotte cohort example, Jan-Aug 2026; platform claim 36 counties, 351,630 signal events): medians chained: deed -> plat 214d, plat -> permit 84d, permit -> listed 321d, listed -> sold 97d. Sample n 18-32 properties per segment. Claims "FINANCING CONVERSATION starts at Plat - ~2 month window (median plat -> permit = 84 days)"; "By the time permit is pulled... funding is typically already secured - plat is the last clean entry point" [asserted, no loan data on the page]. Check-ins: no permit ~4 months after plat (about 2x median gap); unlisted ~11 months after permit. Houston signal counts there: Houston TX 65,280 signals (deed 27,147; plat 786), Montgomery TX 3,117.
- Ellington Builder Buy Box: stage buckets per builder (Land parcels, Platted projects, Building projects, Stalled, Sold-out, Built-out), "Median months building", "Homes to finance = platted homes + homes still to sell in projects building". "Land, est. homes = acres x 4 on unsubdivided parcels of 2.5-50 acres". "Platted months are thin: only 53 of 174 platted projects carry a stage date."
- Six-Metro Builder Outreach / New Builder Inventory Dashboard: Atlas steps Land, Zoning, Plans, Site work, Lots ready, Building, Built out; steps 5 and 6 (Lots ready, Building) drawn as the "win" window. Priority points: funded deal with us 3, mostly private lenders 2, loan maturing within 12 months 1, 6+ loans in last 12 months 1; "loans maturing... builders refinance or take the next loan around maturity (2-3x the usual rate)" [asserted rate, no source on page].
- Mecklenburg Loan Documents (25 recorded docs in a Drive folder, read Nov 13): private lender (Hines Real Estate Group / Lenox Land) single-lot notes of ~11-13 months; Wilora Lake tract: first lien $3.31M recorded 2022-03-31 (max secured $6.62M), second liens $1.1M and $0.5M; builder deposit liens (Century, SDH/Smith Douglas) are earnest-money security, not builder debt. No timing statistics.
- Project-Loan Targets (Oct 1): thesis tests for 5-75 home project loans; warns CRM annual_unit_production unreliable by 2-10x vs transaction counts for ~half of builders sampled. Not stage timing.

## 3. Stage and sub-stage vocabulary (Mecklenburg / Parcel Journey, v7 30 Oct 2026, Ryan ruling 29 Oct)
Three stages (a stage names what the parcel is; sub-stage how far along; milestone the dated event):
| Stage | Enters at | Leaves at | Sub-stages in order |
|---|---|---|---|
| Land: acreage, no lot yet | Control taken (deed or contract) | Site work begins | Vacant land; Future lots (lots in approval: zoning, preliminary plan) |
| Paper lots: lots exist on a plan/plat, not yet buildable | Site work begins | Lot delivered | Survey stakes; Equipment on site; Excavation; Street paving; Streets in (Final plat recorded, Child APN, Address are milestones inside this stage) |
| Finished lots: buildable lot through construction through occupancy | Lot delivered (plat + streets + utilities, derived) | none | Vacant developed lot; Permitted, not started (Census); Started (Census); Under construction (beyond foundation); Finished vacant; Occupied |
Fourteen milestones: 1 Control taken (deed), 2 Zoning approved (skipped if by-right), 3 Preliminary plan approved, 4 Site work begins (first of grading/land-development permit issued, or stakes seen), 5 Final plat recorded (creates lot id; timing varies), 6 Child APN assigned, 7 Address assigned, 8 Streets in, 9 Lot delivered (derived), 10 Building permit issued (issued, not filed), 11 Construction start (footing excavation; proxy footing inspection passed), 12 Foundation complete, 13 Certificate of occupancy (rarely indexed), 14 Deed to buyer. Stage-border milestones: 1, 4, 9. Sales track separate (Not listed, Listed, Under contract, Closed) and never changes the stage.
Derivation (first rule that passes): Finished lots if delivered_date exists; Paper lots if sitework_date or plat_date exists and delivered_date missing; Land if control_date exists and nothing later. If streets/utilities missing and permit issued: delivered_date = permit issued date, Provisional.
Charlotte specifics: City bond program lets developers "record subdivision plats ... in the absence of completed required public improvements" (so plat can precede streets); NC footing inspection first.
Earlier 4-stage version (Land, Paper lots, Finished lots, Homes) in Builder Call Window / Timeline Map / Builder milestones: Homes (gate 7 CO ->) was folded into Finished lots on Oct 29 because CO is rarely a date in the data.
Builder milestones 8 gates: 1 Builder's deed (Raw land), 2 Preliminary plan (Entitled), 3 Plat recorded (Paper lots), 4 Lot delivered (takedown/permit), 5 Permit issued (Permitted), 6 Footing passed (Building), 7 CO (Complete), 8 Deed to buyer (Sold). Bands: Land gates 1-3, Paper lots 3-4, Finished lots 4-7, Homes 7-.
Steps within gates (Builder milestones): Raw land: rezoning filed, public hearing, council vote, preliminary plan filed. Entitled: site plans approved, grading permit, clear and grade, water and sewer in, storm and roads, bond posted, final plat filed. Paper lots (after plat recorded): final paving, APNs and addresses, lot stakeout, utilities accepted. Finished lots: house plan per lot, HOA approval, plot plan, permit app filed, city plan review, permit fees paid. Permitted: lot staked, footings dug. Building: foundation, framing, rough-in, insulation, drywall, lot inspection, final inspections. Complete: buyer contract, appraisal, buyer loan approved, closing.
National Build-Site 6-stage lifecycle: 1 Raw land (rezoning/hearing/council vote/prelim plan filed); 2 Entitled (site plans approved, grading, water and sewer, streets and storm, bond posted, final plat filed); 3-4 Paper and finished lots (paving, addresses assigned, utilities accepted, builder's permit prep; final plat recorded); 5 Building (permit -> inspection -> completion -> listing -> sale); 6 Sold out (~95% sold). Signals are tagged FIND/ENRICH/ACTIVE. Site types: Subdivision = 6+ homes; Infill = 5 or fewer.
Signals-tab sub-stages: Vacant land (deed, nothing later); Excavation (land development plan filed); "Excavation - final plat recorded" (vacant lots on plats recorded this quarter; still Excavation, past milestone 5); Vacant developed lot (older plats; streets-in proxied by neighbours permitting); "Vacant developed lot - permit Expected" (permit filed/in review); Started/Under construction (permit in inspection phase); Occupied; Finished vacant or Occupied (improved on tax roll). Older Inventory-by-Stage page: Land, Parcels (plat recorded), Unfinished Lots (land development plan filed), Permit, Building, Sold.

### Mapping to Ryan's six stages (my reading; not written in any artifact)
| Ryan's stage | Closest artifact vocabulary |
|---|---|
| plans in review | Land / Future lots (prelim plan in approval); National model stage 2 "site plans in review" (median 143 days to approval, Charlotte); Atlas step "Plans". Not LDIRL (per-lot grading permit) |
| site work permitted | Paper lots, milestone 4 "Site work begins" (grading or land-development permit issued): sub-stages Survey stakes / Equipment on site / Excavation; Atlas step "Site work" |
| bonding / platting | Between milestone 4 and 5: "Bond posted", "Final plat filed" (Builder milestones, gate 2 -> 3). Charlotte allows plat to record on a bond before streets are in |
| plat recorded, no homes started | Paper lots (milestone 5 recorded, streets not in) or Finished lots / Vacant developed lot (plat + streets + utilities; older plats); Signals calls these "Excavation - final plat recorded" or "Vacant developed lot"; Atlas "Lots ready" |
| plat with a few permits | Finished lots / Permitted, not started or Started; "permit Expected" while filed/in review |
| building homes | Finished lots / Under construction (beyond foundation); Atlas "Building"; Buy Box "Building projects / Building homes to sell"; Ryan's rule (CLAUDE.md) "under half the lots permitted" is not stated in any artifact |

## 4. Loan-timing-by-stage logic, call windows, least-likely-financed reasoning
- Core finding (Loan timing correlation, Builder Call Window, Timeline Map, all Mecklenburg): the loan records on the day (+/- 2 weeks) the builder takes title to the lot (takedown deed / infill house purchase). Nothing at the permit. So the lot-takedown, not the plat or permit, is the financing event for small/mid builders. Call window as the artifacts state it: before the deed that closes the loan (Signals rev 15 note), at plat when the plat party is not the lot buyer (takedown ~3.5 months later, 2024 sample 105 days), 60-90 days before an infill note matures (13-month note), "after each deed to buyer while he is contracting for his next parcel" (infill).
- Builder Call Window subdivision products (asserted logic, supported by counts above): A&D decided during entitlement (raw land, 12-24 month contract) or inside a 60-120 day contract (entitled land); refi + construction as the plat nears recording; A&C at finished-lot purchase agreement with the developer before first takedown (plat -> takedown median 6.9 mo). "Permit: too late for both."
- Financed share by stage (all Mecklenburg, builder-held, unsold, since Jan 2024, Timeline Map): 65% of finished lots and 60% of paper lots have no loan anywhere, but 326 of 427 unfinanced lots belong to 7 nationals; small-holder remainder is 101 lots. Unfinanced share rises with deed age (51% / 68% / 76% at 0-6 / 6-12 / 12-24 months), partly an export-cutoff artifact. No artifact isolates "plans in review" or "site work permitted" stage-level financed shares (no loan-by-stage table exists for pre-plat parcels because tract loans lack addresses: 563 of 694 not placed).
- Least-likely-already-financed (stated or implied): (a) Signals window logic treats "land moving, homes next" and "starts with no recorded loan" as open (45 pts) and "starts up with a bank already on the loans" as likely placed (15 pts). (b) Builder Call Window: "After the builder's deed records, the money is placed"; (c) Construction Signal Intelligence (asserted): by permit funding "typically already secured; plat is the last clean entry point." (d) Mecklenburg Signals Glossary (asserted): permitted-still-unsold lots are "strongest financing leads" - this conflicts with (b),(c) and the measured finding that permit-stage loans are 2-3%. (e) County loan playbook: plat is the only public event with time to spare (7-10 months). Net: measured data supports "earliest stage before the builder's deed" as least financed; the artifacts disagree on whether permitted-unsold is open.
- Texas/Houston: no loan-timing numbers. Houston artifacts only list signal counts and county scorecard notes.

## 5. Conflicts and cautions to carry forward
- Plat -> takedown/builder purchase medians disagree by source: 31.7 wk (Filing intervals, n 1,909), 52 wk (Timeline Map, 30K sold homes, n 15,290), 29 wk (v4.1 per Timeline Map), 6.9 mo (Call Window subdivision), 105 days (Loan timing correlation, 31 of 103 2024 plats), 4.2 mo (Acquisitions, n 36), 7-10 months (County loan playbook). Different populations (all lots vs developer-delivered vs recent buys). 72 of 103 2024 plats were already builder-owned.
- Plat -> permit: 30.1 wk (Filing intervals), 259 d (Intel, n 14,465), 211 d (Signals Glossary median), 84 d (Construction Signal Intelligence, n 18-32). Use the large-n ones.
- LDIRL was mislabeled as A&D plan; now a per-lot grading permit that files with the building permit.
- All loan numbers are Mecklenburg only, address-matched (70% of loans resolve to a parcel; tract/blanket loans invisible), so "no loan" is a floor on financed.
- Nationals excluded from most loan tests; they borrow off-record (1-7% own recorded loan per home).
- Slides "Builder Inventory Timelines" bars are illustrative, not data.

## 6. Extra titles from the list
List returned 187 artifacts in one page (no further page token). Titles that looked relevant and were read: Mecklenburg Inventory by Stage; Project-Loan Targets; Charlotte Lead Plan (SUZ95xBkDyyBLWfYaAWMgS: no timing, tables empty in the capture; only the 6-month loan-due threshold and window Aug 17 - Oct 14); New Builder Inventory Dashboard Nov25 (also in assigned list). 5 extras read in total. Titles that looked relevant and NOT read (budget): Homebuilder Signals REVIEW and ADJUST (8tEoLJSAe5CdhiNDYt7zMe); Homebuilder Signals Dashboard (PL92GBNbA9JwgSVMacQ2yS) and (GAVIN) (U3kwFPvwJdDE6HSWisWtP3); Charlotte Lead Plan Layouts (1tobizaefiVSGmSMf2AMU7); Loan Flow steps and owners (UUEXeVt2uiSwacGNmVv3PP); How a loan moves at Avenue One (XbM4z2c3NkGeC9eQyYpJ5M); Avenue One - Elementix APN matches (8QWnFuxSqgLSJdJdjccRVe); Counterparty map (6wqXx9Li4yZ7S9kpUnXQUA); Senior Lending Stack (PuhZcYuqsHFU5dmw7yCJoL); RTL vs. Ground-Up (F3rJHDw2j7qfxNBKt6zniy); Homebuilder Finance Footprint: Top 40 Metros (JUjx6sn7hkYwXoHwp4HZ44); Builder Stage Radar (Copy) variants; Six-Metro Builder Outreach (Stroker Copy) (PoMJxgu5jkhbftZxCuRQnM).

## 7. Reading limits
- Not exposed by the read tool: Builder Stage Radar (database-backed dashboard), A1 Builder Leads: Project Cards (public, text 'Slides'), Builder tag groups (title only), chart values on Profiles with Permits.
- Builder milestones and Homebuilder Signals were read from saved HTML (page head plus targeted extraction of the embedded script: stage text, WINDOWS, STG_HELP, change log, financing tab). Per-lead rows in Homebuilder Signals (the 298-builder ledger) were not read.
- Mecklenburg Inventory by Stage is an older (Oct 28) snapshot of the Signals build; rows not read.
- Pagination: the artifact list returned all 187 rows in one page; there was no page_token.
