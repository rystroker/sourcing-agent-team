# Plat to first permit: hazard and survival (Mecklenburg Journey Map v4.1)

Run 2026-11-27. Read only. Script `scripts/hazard.py` (raw output `scripts/hazard_output.txt`); per-plat rows in `plat-hazard.csv`. Source: `Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1.xlsx` (data cutoff 2026-10-30), tabs Lots and By Plat. Purpose: how fast the chance a plat is "already financed" should rise with plat age, using first building permit as the proxy for construction starting.

> Recount (parent session, 2026-11-27, from plat-hazard.csv): 10-70 band, first permit within the next 6 / 12 months given none by month m: m=0 32% / 42% (n 69), m=3 22% / 33% (55), m=6 15% / 21% (47), m=9 14% / 14% (43), m=12 8% / 8% (40), m=18 and 24: 0 of 37. KM unpermitted share 79% / 69% / 57% / 54% at 3 / 6 / 12 / 18+ months. The agent's table had a 12-month column lower than its 6-month column; use these figures.

## Method
- Unit: a plat (By Plat key `MB / P`). Included: plats with a dated "5 Final plat recorded" on at least one in-scope lot (In scope = 1): **198 plats, 72 in the 10-70 band** (band = "Lots on plat (team read)" 10 to 70; every one of the 198 has a team count).
- First permit = earliest "10 Building permit issued" across in-scope lots of the plat. Permits dated before the plat (61 lots) are dropped, not treated as permits.
- Months are calendar months from the plat date. Plats with no permit are censored at 2026-10-30.
- Hazard (table 1): among plats observed at least m months with no permit by month m, the share with first permit in months (m, m+6] and (m, m+12]. A plat enters a window's denominator only if observed through the whole window; the rest are listed as censored. Survival (table 2) is Kaplan-Meier on plats.
- Every table carries n. Small cells (under about 30) are directional only.

## Caveats (read first)
1. **Permit coverage is a floor.** The permit portal was not searched for 2,876 lots (By Plat column "Permit search: county not run"); a blank permit date on those is "unknown, not none". Every "no permit" below may include lots that did permit. True permit shares are higher and true survival lower.
2. **Older plats are mostly undated.** 5,558 lots on 149 plats recorded before 1990 have no plat date, so they are out of this analysis. Of the 198 dated plats, 142 were recorded 2020 or later; 117 in 2025-2026. Late-m rows (m of 12 or more) rest mostly on the 56 pre-2020 plats, which show only 11 permits: that is old stock (infill, built out, or uncovered by the permit search), not a clean read of a fresh plat's behavior.
3. **Selection.** The workbook is built on plats "behind signals" (permits, deeds, plans, new plats). 2025 plats show 29 of 29 with a permit, 2026 only 48 of 88; that pattern looks like selection plus right censoring, not a stable rate. Treat share-ever-permitted as an upper-leaning read on the recent cohorts and a floor on coverage.
4. Plat-level n is small (72 in band, 39 with a permit). Path is provisional and blank on 103 of 198 plats.
5. A permit is not a loan. Construction financing usually closes at or before the first permit or start, so permit timing bounds the loan date from above only roughly; no builder loan date is in these workbooks.

## 1. Hazard: chance of first permit in the next 6 / 12 months, given none by month m (plat level)
### 10-70 lot band (n = 72 plats; 39 ever permitted)
| m (months since plat) | at risk (no permit by m, observed >= m) | next 6m: evaluable | permit in 6m | share | censored | next 12m: evaluable | permit in 12m | share | censored |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71 | 66 | 19 | 28.8% | 5 | 54 | 15 | 27.8% | 17 |
| 3 | 54 | 50 | 7 | 14.0% | 4 | 45 | 8 | 17.8% | 9 |
| 6 | 47 | 45 | 6 | 13.3% | 2 | 41 | 4 | 9.8% | 6 |
| 9 | 43 | 41 | 4 | 9.8% | 2 | 39 | 2 | 5.1% | 4 |
| 12 | 39 | 38 | 1 | 2.6% | 1 | 37 | 0 | 0.0% | 2 |
| 18 | 37 | 37 | 0 | 0.0% | 0 | 37 | 0 | 0.0% | 0 |
| 24 | 37 | 37 | 0 | 0.0% | 0 | 37 | 0 | 0.0% | 0 |

### All plat sizes (n = 198; 106 ever permitted)
| m (months since plat) | at risk (no permit by m, observed >= m) | next 6m: evaluable | permit in 6m | share | censored | next 12m: evaluable | permit in 12m | share | censored |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 197 | 128 | 39 | 30.5% | 69 | 104 | 30 | 28.8% | 93 |
| 3 | 110 | 95 | 13 | 13.7% | 15 | 86 | 18 | 20.9% | 24 |
| 6 | 89 | 85 | 11 | 12.9% | 4 | 76 | 8 | 10.5% | 13 |
| 9 | 82 | 78 | 10 | 12.8% | 4 | 73 | 5 | 6.8% | 9 |
| 12 | 74 | 70 | 2 | 2.9% | 4 | 69 | 2 | 2.9% | 5 |
| 18 | 68 | 68 | 1 | 1.5% | 0 | 65 | 2 | 3.1% | 3 |
| 24 | 67 | 64 | 1 | 1.6% | 3 | 62 | 2 | 3.2% | 5 |

### 10-70 band, plats recorded 2020 or later (n = 33 at m=0; sanity cut, tiny n after month 6)
| m (months since plat) | at risk (no permit by m, observed >= m) | next 6m: evaluable | permit in 6m | share | censored | next 12m: evaluable | permit in 12m | share | censored |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 33 | 28 | 19 | 67.9% | 5 | 16 | 14 | 87.5% | 17 |
| 3 | 16 | 12 | 6 | 50.0% | 4 | 7 | 7 | 100.0% | 9 |
| 6 | 9 | 7 | 5 | 71.4% | 2 | 3 | 3 | 100.0% | 6 |
| 9 | 6 | 4 | 4 | 100.0% | 2 | 2 | 2 | 100.0% | 4 |
| 12 | 2 | 1 | 1 | 100.0% | 1 | 0 | 0 | n/a | 2 |
| 18 | 0 | 0 | 0 | n/a | 0 | 0 | 0 | n/a | 0 |
| 24 | 0 | 0 | 0 | n/a | 0 | 0 | 0 | n/a | 0 |

Reading: a newly recorded 10-70 lot plat has about a 29% chance of a first permit within 6 months, 14% in the 6 months after month 3, 13% after month 6, 10% after month 9, and about 3% or less after month 12. The 2020+ cut is far higher (68% at m=0) because the old plats with no permit data are removed; it is the better read of a fresh plat but has n of 33, 16, 9, 6, 2.

## 2. Kaplan-Meier: share of plats still with no permit
### 10-70 band
| t months | S(t) no permit yet | plats at risk | lots at risk (team read) | events by t (plats) | censored by t |
|---|---|---|---|---|---|
| 3 | 78.7% | 54 | 1861 | 15 | 3 |
| 6 | 68.5% | 47 | 1556 | 22 | 3 |
| 12 | 56.9% | 39 | 1268 | 30 | 3 |
| 18 | 53.9% | 37 | 1228 | 32 | 3 |
| 24 | 53.9% | 37 | 1228 | 32 | 3 |
| 36 | 53.9% | 37 | 1228 | 32 | 3 |

### All sizes
| t months | S(t) no permit yet | plats at risk | lots at risk (team read) | events by t (plats) | censored by t |
|---|---|---|---|---|---|
| 3 | 71.5% | 111 | 4038 | 49 | 38 |
| 6 | 58.5% | 89 | 2745 | 69 | 40 |
| 12 | 48.7% | 74 | 1922 | 84 | 40 |
| 18 | 44.7% | 68 | 1786 | 90 | 40 |
| 24 | 44.1% | 67 | 1783 | 91 | 40 |
| 36 | 42.0% | 60 | 1754 | 94 | 44 |

Lots at risk = team-read lots on plats still unpermitted and observed to t. The survival curve flattens after month 12 (53.9% band, 44% all) because the late tail is dominated by old plats that never show a permit (caveat 2).

## 3. Share of plats recorded 2020 or later with at least one permit by 2026-10-30
| plat year | all: plats | with permit | share | 10-70: plats | with permit | share |
|---|---|---|---|---|---|---|
| 2020 | 3 3 100% | 1 1 100% |
| 2021 | 4 4 100% | 0 0 n/a |
| 2022 | 7 4 57% | 1 1 100% |
| 2023 | 2 2 100% | 0 0 n/a |
| 2024 | 9 5 56% | 3 3 100% |
| 2025 | 29 29 100% | 15 15 100% |
| 2026 | 88 48 55% | 14 11 79% |

Plats dated before 2020: 56, of which 11 have a permit (20%). 2025's 100% and 2026's 55% reflect selection and censoring (caveat 3). 2020-2024 have n of 2 to 9 per year.

## 4. Lot-level hazard cross-check (10-70 band; lot's own permit; n = 2,480 lots on band plats, 625 with a permit)
band lots 2480 permitted 625
| m (months since plat) | at risk (no permit by m, observed >= m) | next 6m: evaluable | permit in 6m | share | censored | next 12m: evaluable | permit in 12m | share | censored |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2479 | 2377 | 276 | 11.6% | 102 | 1855 | 267 | 14.4% | 624 |
| 3 | 2304 | 2018 | 223 | 11.1% | 286 | 1690 | 259 | 15.3% | 614 |
| 6 | 2101 | 1735 | 147 | 8.5% | 366 | 1393 | 88 | 6.3% | 708 |
| 9 | 1795 | 1569 | 138 | 8.8% | 226 | 1312 | 56 | 4.3% | 483 |
| 12 | 1588 | 1329 | 24 | 1.8% | 259 | 1262 | 17 | 1.3% | 326 |
| 18 | 1305 | 1253 | 8 | 0.6% | 52 | 1237 | 6 | 0.5% | 68 |
| 24 | 1245 | 1233 | 2 | 0.2% | 12 | 1233 | 2 | 0.2% | 12 |

Lot level is slower than plat level (first permit on a plat comes early; the other lots follow over years): at m=0 11.6% of lots permit within 6 months and 14.4% within 12, falling to under 2% after month 12.

## 5. Survival by Path (provisional; plat Path = most common lot Path on the plat)
Plats: Developer-delivered 61, Land-banked 28, Builder-developed 6, blank 103.
| Path | n plats | ever permitted | S(6m) | S(12m) | S(24m) |
|---|---|---|---|---|---|
| Developer-delivered, all sizes | 61 | 20 | 93.4% | 86.9% | 85.2% |
| Developer-delivered, 10-70 | 40 | 10 | 97.5% | 92.5% | 92.5% |
| Builder-developed, all sizes | 6 | 6 | 50.0% | 16.7% | 16.7% |
| Builder-developed, 10-70 | 3 | 3 | 33.3% | 0% | 0% |

Builder-developed n is 3 to 6: not usable beyond direction (builder-developed plats permit fast, developer-delivered ones sit). Developer-delivered survival is overstated because older developer plats are the unpermitted (or uncovered) tail.

## What this implies for "already financed vs plat age"
- Risk of a start is front-loaded: roughly 30% of 10-70 band plats get a first permit within 6 months, a third more in the next six; after about 12 months with no permit the hazard drops to 3% or less per 6 months. A plat with no permit at 12 months is either waiting on a seller, uncovered by the permit search, or dead, not "about to build".
- The plat-level share with a permit stays near 46% (band) after month 12, with a floor effect from permit coverage; a rising "financed" probability should plateau by about 12 months rather than keep climbing.
