# Avenue One builder-deal cycle (HubSpot cache 2026-11-27)

Read-only. Source: `data/hubspot/builder-deals-2026-11-27.csv` (341 rows = 222 unique deals; a deal repeats once per associated company, including lenders such as Center Street Lending), `company-status-2026-11-27.csv` (91 companies), HubSpot pipeline metadata (live). Script: `scripts/hubspot_cycle.py`. Per-deal rows: `hubspot-cycle.csv`.

## 1. Stage mix and creation year (222 deals, Builder Deal Pipeline 791216433)
| Stage | Deals |
|---|---|
| Lost/Dead | 155 |
| Funded - Closed | 31 |
| HOLD | 22 |
| LOI Issued / Clear to Close / New Submission | 3 / 3 / 3 |
| Capital Review | 2 |
| Funded - Active, Underwriting, Document Gathering | 1 / 1 / 1 |

Created: 2025 = 95, 2026 = 127. Nothing earlier than 2025 (the pipeline starts in 2025). All stage ids map to labels (see reference/hubspot.md; connector confirmed the same ten stages).

## 2. Days from createdate to closedate (deal-level, dedup'd)
| Outcome | Create year | n | median | p25 | p75 | range |
|---|---|---|---|---|---|---|
| Funded - Closed | all | 31 | 48 | -3 | 105 | -434 to 171 |
| Funded - Closed | 2025 | 9 | 112 | 98 | 134 | -66 to 144 |
| Funded - Closed | 2026 | 22 | 32 | -24 | 68 | -434 to 171 |
| Lost/Dead | all | 154 | 42 | 24 | 80 | 0 to 300 |
| Lost/Dead | 2025 | 83 | 46 | 31 | 79 | 0 to 300 |
| Lost/Dead | 2026 | 71 | 39 | 22 | 83 | 0 to 167 |

Caution: Funded - Closed contains negative values (closedate before createdate), so those deals were created in HubSpot after funding (back-filled). The p25 and 2026 median are unreliable. Funded deals with a positive span only (see CSV) are the cleaner read: 2025 cohort median 112 days (n=9, one negative). One Lost/Dead deal has no closedate.
Lost/Dead is mostly fast: median 42 days, 75% inside 80 days. The 155 Lost/Dead are 70% of all deals.

## 3. Open deals (36, age = days since createdate, as of 2026-11-27)
Median 152, p25 64, p75 155, range 15-441. Buckets: 0-30 d: 2; 31-90: 10; 91-180: 16; 181-365: 5; 366+: 3.
By stage (n, median age): HOLD 22 (155; range 60-441); LOI Issued 3 (87); Clear to Close 3 (32); New Submission 3 (31); Capital Review 2 (74); Document Gathering 1 (99); Underwriting 1 (112); Funded - Active 1 (155).
Read: 22 of 36 "open" deals are HOLD, parked a median of 155 days; the live funnel is 14 deals.

## 4. Sourcing legs (company join)
The company-status file covers 91 companies, but only **18 of 222 deals** (13 of 155 Lost/Dead, 3 of 31 Funded) belong to a company in it. For the other 204 deals the outreach and engaged dates were not pulled (the broader companies file has lifecycle stage only), so these legs are mostly unmeasured, not absent.
| Leg | n | median | p25 | p75 | note |
|---|---|---|---|---|---|
| Outreach attempted to Engaged | 15 | -56 | -67 | -41 | NEGATIVE: engaged_date precedes the outreach date for most. Outreach date was logged after the fact; the leg is not usable. |
| Engaged to deal createdate | 15 | 185 | 66 | 343 | none negative; range 0-424 |
| Outreach to deal createdate | 18 | 160 | 44 | 250 | 1 negative |
| Outreach to Funded - Closed | 3 | 350 | 261 | 414 | anecdotal, n=3 |
| Engaged to Funded - Closed | 3 | 391 | 317 | 455 | anecdotal, n=3 |

Of 31 funded deals, 3 have an outreach date and 3 an engaged date. 28 have neither in the cache.

## 5. What "lost" means
Companies with a Lost/Dead deal that are in the status file: 13 deals, all `lead_disposition` = "Lost deal". Detail: Pricing Gap 6, Competing Offer 4, Timing Misalignment 2, blank 1. 142 of 155 Lost/Dead deals have no disposition in the cache. Lifecycle of all 222 deals' builders where known (18): customer 7, Engaged 6, Pipeline 4, Recycle 1.
Read (n=13 only): lost is mostly price or a competing lender, not "no loan need". Timing misalignment is 2 of 13.

## 6. Connector findings (properties)
Pipeline stage labels: retrieved (item 6). Deal properties that could carry project stage or timing:
| Property | Object | Type | Populated? |
|---|---|---|---|
| `number_of_lots` | deal | number | yes, in some deals (portal sum 4,872 across the pipeline) |
| `requested_loan_amount` | deal | number | yes (sum about $3.75B across the pipeline) |
| `project_size` | deal | number | no (sum 0) |
| `stage_grouping` | deal | enum: Deal Review / Signed Term Sheet / Clear to Close | unknown; this is a capital-process grouping, not county stage |
| `previous_stage` | deal | enum (Prospect ... Lost): the partner-pipeline stages, not builder | not county stage |
| `requested_close_date` | deal | date | exists; fill rate not checked |
| `deal_source` | deal | enum Broker/Direct | exists |
| `sourced_date` | deal | date | exists; sum query returned a nonsense date, so values are suspect or sparse |
| `days_to_close`, `hs_v2_time_in_current_stage`, `hs_v2_date_entered_<stage>` | deal | calc | system |
| `project_details` | company | string | populated on 3,130 of 6,519 companies (free text; not parsed) |
| `development_pipeline___lots`, `upcoming_project_count` | company | number | populated, builder-level, not per project |

**No property records the county stage (plat recorded, plan filed, permit) at first touch or at close.** Searches on plat, plan, permit, county, maturity, capital need, timing found none on deals or companies. (The company count query ignored the deal-association filter and returned all companies, so deal-linked fill rates for company fields are unknown.)

## 7. Missing / method
- Dedup by deal_id; a deal's company = the one in the status file if any, else the first listed (lender rows can appear first).
- Fill rates were measured with sums, not counts (the tool rejects COUNT on enums and returns sums for others).
- Not measured: logged call and email dates (first touch), per-deal stage history, lender-vs-builder company split.
