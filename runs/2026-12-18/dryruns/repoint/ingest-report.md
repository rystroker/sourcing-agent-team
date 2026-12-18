# Filing registry, shadow run (2026-12-18, mode registry)

Source Repoint chunk 2 / Lead Ledger chunk 3. Shadow only: nothing live was written.

| Snapshot | Received | New | Repeat | Updated | Probable duplicate | Rejected | Fields that changed |
|---|---|---|---|---|---|---|---|
| 2026-11-27 | 2929 | 2929 | 0 | 0 | 0 | 0 |  |
| 2026-11-30 | 7868 | 4939 | 1638 | 1291 | 0 | 0 | plat_recorded_on 1251, plat_review_on 510, entered_stage_on 87, stage 5 |
| 2026-12-01 | 7868 | 0 | 7868 | 0 | 0 | 0 |  |
| 2026-12-02 | 7891 | 23 | 7868 | 0 | 0 | 0 |  |
| 2026-12-03 | 7914 | 23 | 7891 | 0 | 0 | 0 |  |
| 2026-12-04 | 7914 | 2 | 7912 | 0 | 0 | 0 |  |
| 2026-12-06 | 419 | 396 | 23 | 0 | 0 | 0 |  |
| 2026-12-07 | 8329 | 19 | 8310 | 0 | 0 | 0 |  |
| 2026-12-09 | 8336 | 13 | 8323 | 0 | 0 | 0 |  |
| 2026-12-10 | 8344 | 2 | 8342 | 0 | 0 | 0 |  |
| 2026-12-11 | 8323 | 0 | 8323 | 0 | 0 | 0 |  |
| 2026-12-14 | 8359 | 41 | 8045 | 273 | 0 | 0 | plan_approved_on 230, plan_filed_on 175, plat_review_on 68, plat_recorded_on 51 |
| 2026-12-15 | 8355 | 0 | 8355 | 0 | 0 | 0 |  |
| 2026-12-16 | 8356 | 0 | 8356 | 0 | 0 | 0 |  |
| 2026-12-17 | 8362 | 6 | 8356 | 0 | 0 | 0 |  |
| 2026-12-18 | 8359 | 0 | 8359 | 0 | 0 | 0 |  |

Counts add up on every snapshot: yes

| Registry | Filings |
|---|---|
| land | 811 |
| lead | 456 |
| project | 7126 |
| without a builder_id: name not in the registry | 25 |
| without a builder_id: no builder named | 61 |
| on the Projects tab | 634 |
| values the Projects tab filled | 554 filings |

Conflicts kept at the old tab's value, listed for Keenan in conflicts.csv (filings): plat_source 195, plat_review_on 109, plat_recorded_on 92, bond_on 14, builder_land_date 4

Fields the Projects tab filled or updated (filings): metro 279, size_band 279, lat 255, lon 255, plan_approved_on 230, plan_approved_source 230, in_10_75_band 200, plan_filed_on 175, acres 87, plat_review_on 68

`ingested` events the live run would append: 9871 (contract errors: 0)
Probable-duplicate pairs waiting for a decision: 0
Lead filings linked to a Projects & land site (crosswalk, no re-key): 78

Emitted projects.csv vs today's (cells changed, by column): plat_review_on 68, plat_source 57, plat_recorded_on 51, bond_on 17

Builder names not in the registry yet (15; registry.build() adds them at cut-over): Brookson Builders; Cadence Homes; Dream Finders Homes; Lennar; Grand Homes; HAT GROUP LLC; HILLS OF KINGSWOOD 6A LLC; Malibu Homes; ROCKWELL TX LLC; RPM XCONSTRUCTION LLC; Risland Homes; Shaddock Homes; Sumeer Homes; TEXAS4 LAND LLC; TGC Custom Homes; William Ryan Homes Texas, Inc.

Same filing, same id in both sources: 597 Projects-tab rows match an old-tab row; 0 do not (listed in id-survival.csv) (PASS)
