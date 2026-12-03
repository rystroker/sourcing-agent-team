# Spec questions (blind rebuild, 2026-12-03)

| # | Section | Unclear | Reading chosen | Rows affected |
|---|---|---|---|---|
| 1 | Step 1, tier 4b | Does "buy-box site" also exclude `builder_unverified` rows? Spec lists only in-market, 5+ lots, type, stage, not excluded. | Built as written: unverified rows still count as buy-box sites. | Not measured separately; 0 of the 6 unverified keys are buy-box-type rows, so likely 0 |
| 2 | Step 1, row 3 vs 4b | Land rows skip the lot check; rows 1 and 2 (unverified, excluded) still apply to them. | Applied rows 1, 2, 4, 5 to land rows; only row 3 skipped. | all tier 4b land rows |
| 3 | Step 1, row 5 | Land rows / blank lots in the permitted ratio. | Only checked when stage = Building homes and lots > 0. | 0 observed |
| 4 | Step 2, plan-filed non-building rows | Rows of type plan filed with stage Building homes: spec table lists the Building row first. | Building rule wins (stage check first). | 0 (all 58 plan-filed rows have stage 'Lots planned or platted') |
| 5 | Step 2, builder land | Land rows have no plat dates (likely) so land is "Platted with no date". Spec says "any other type". | Built as written. | not measured |
| 6 | Step 2, plan filed / plan in review | If `entered_stage_on` is blank on a Plans-in-review row: spec says "no date, key (9,0)". | Group 5 "no date on record", stage "Plan in review". | not measured |
| 7 | Step 2, "no step dated" key | Platted no-date key (9,0) vs plan-approved (8,0); plan-filed with no lead stage and no review date is "Plan approved with no date" → (8,0). | As written. | not measured |
| 8 | Step 2, blank homes_permitted/sold | Blank not defined. | Treated as 0. | not measured |
| 9 | Step 2, "Plan in review" tie of `age>365` vs `not yet open` | Order given; followed exactly. | — | 0 ambiguity |
| 10 | Step 2, "plat N months old" | N formula not given. | N = months() from Step 7 (ceil) on the effective date. Reason text does not affect output. | none (text unused) |
| 11 | Step 3, tie-break "newest step date first" | Which date for plat in review (review vs estimated record)? | Raw step date shown (review date); no step date sorts last. | ties only |
| 12 | Step 3, rough-slots prefix | Builders not in rough-slots: spec gives no prefix. | Same constant prefix for all their projects (no effect). Matched on exact trimmed project name. | 23 rough rows |
| 13 | Step 3, key tuple comparison | Keys mix tuple shapes (a, b); compared lexicographically, numeric. | As written. | — |
| 14 | Step 4A (1)-(2) | Multiple parent-map rows for one name, or builder class with low confidence. | Any builder/high-or-medium row stops A; else any developer/land_banker/other row triggers A; builder/low falls through to rules 3 and 4. Name matched on exact trimmed `entity_on_sheet`. | not measured |
| 15 | Step 4A (4) | Spec shows `\|` escaped in markdown; read as regex alternation. HubSpot match on exact trimmed name. | As written. | 24 A rows total |
| 16 | Step 4, C vs "reason" | "Probably too late" = group 5 whose reason does not start "no date". Plat-stale reason starts "plat". | As written. | 77 rows |
| 17 | Step 5 | `undated-builders.csv` project not found in projects.csv by site_code+builder. | Counts as "no plat_review_on" (so undated). | not measured |
| 18 | Step 5 | Builders with an undated-builders row but a qualifying project: spec only applies Step 5 to builders w/o qualifying. | Qualifying projects take precedence. | — |
| 19 | Step 5 | `lots_all` as whole number if it had commas. | Commas stripped, rounded. | 0 had commas |
| 20 | Step 6 | Lender ties: "first seen"; N = distinct other lenders. | Distinct lenders; first seen in detail order. A decision of `drop` with no parsable lender → "lender not on record". | 0 rows reach this (see summary) |
| 21 | Step 6 | `drop` check applies only to Priority-group leads. | Yes: drops on Active/Too late/No-date leads are ignored since groups A-D win first. | 13 drops, 0 become LOAN IN PLACE |
| 22 | Step 6 | Builder in loan-screen with blank value → "NOT RUN"; blank-loan_check priority rows. | NOT RUN → UNCLEAR LOAN; builders absent from screen get blank loan check and land in UNCLEAR LOAN. | 0 absent among priority rows |
| 23 | Output | Builders in projects.csv but absent from builders.csv (20 builders) have no row. | Rows follow builders.csv only ("one row per builder on Keenan's sheet"). | 20 builders omitted |
| 24 | Output | Row order and `lots` empty when lead project lots blank. | builders.csv order; blank lots stay blank. | — |
