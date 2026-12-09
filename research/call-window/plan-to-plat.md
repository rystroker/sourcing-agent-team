# Plan filed → plat recorded: what our data says (2026-12-09)

Ryan: "now measure the plan-to-plat times where we have data". Source: Keenan's lead tabs (`data/sheet-2026-12-09/raw`, 419 leads,
the only place with a plan date and a plat date on one row; the Projects tab keeps one date per project). Script:
`research/call-window/plan_to_plat.py`; full output `plan_to_plat-2026-12-09.txt`.

| Step | Pairs | Median | Middle half | Out of order (dropped) |
|---|---|---|---|---|
| Plan filed → plat recorded | 49 | 52 days | 14 to 356 | 39 |
| … Harris only | 26 | 21 days | 14 to 60 | 12 |
| … all but Harris | 23 | 337 days | 21 to 776 | — |
| Plan filed → plan approved | 72 | 384 days | 159 to 872 | 36 |
| … Mecklenburg (Charlotte) | 24 | 268 days | 147 to 1,013 | 11 |
| Plan approved → plat recorded | 22 | 284 days | 145 to 737 | 17 |
| Plat in review → recorded | 56 | 13 days | 10 to 41 | 22 |

Readings
- **No usable plan → plat number yet.** Harris "plans" are mostly the plat application itself (14 days); outside Harris 23 pairs
  over 6 counties, spread 0 to 2,638 days. No Mecklenburg pair at all. 39 of 88 pairs are out of order (the "plan" is a later
  document than the plat), so the columns mix document types.
- **Our 143-day plan → approval (Charlotte, no n) looks short.** Mecklenburg measures 268 days (n 24, middle half 147 to 1,013).
  Not a rule change until Ryan decides; the spread is wide and the leads are recent filings (fast projects over-represented).
- Leads are recent filings, so slow projects that have not reached the later step yet are missing: every median here is biased short.

## Deeba's Mecklenburg files, Ryan's builder data folder (checked 2026-12-09, after Ryan: "Deeba's file has access to this Info for Mecklenberg")

| File | Plan step dates? |
|---|---|
| Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1 (Lots tab, 12,441 lots, read in full) | "2 Zoning approved" 0 filled, "3 Preliminary plan approved" 0, "4 Site work begins" 0, "8 Streets in" 0. Filled: control taken 7,710, final plat 6,883, permit 1,866. Milestones tab: "Preliminary plan approved: No source attached. LDIRL signals are kept on Lots as evidence, not mapped here" (no LDIRL text found on Lots) |
| Meck_append_full_string_timeline_v1.6 (first ~1M characters read) | Chain is land deed > plat > lot-in > permit > list > sale; no plan step |
| Meck 35K Final Full String & Parent Rollup_vF (first ~1M characters read) | Same chain; no plan step |
| Mecklenburg_Q3_Signals_v3.2 | 155 LDIRL plans, Aug 17 to Oct 14 2026 only; none has reached a plat |
| Mecklenburg_Q3_All_Plats_Combined | Plat dates; no plan dates |

Usable from these files: land deed > plat median 582 days (Q3 Signals) / 94 weeks (Timeline Map, n 20,657); plat > permit 211 days (Q3 Signals) / 30.1 weeks (v4.1, n 1,533), against 120 days in `call_window`.
Not read: NC cohort mapping v4.1, NC parent rollup v2, Compiled parent rollup / cohort mapping v1.2, Meck_full_string_rollup_CRM_v1.2 (rollups by builder; names suggest no plan dates).
