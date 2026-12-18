# Held projects: what is actually missing in the filings data (2026-12-17)

Source: runs/2026-12-17/held-groups.json joined to data/sheet-2026-12-17/consolidated.csv (Keenan's upload) on lead_id / site_code.
Call List rows (cl:) are not on the consolidated sheet, so they are not in this read.

| Group | Held | What the data shows | Finding |
|---|---|---|---|
| Stalled on the county record | 60 | 40 have a lot purchase, home permit or loan in the last 12 months (latest_lot_purchase_on, site_latest_home_permit_on, latest_loan_on) | Data contradicts the hold |
| Plat over 12 months old, nothing started | 22 | 14 have a lot purchase, permit or loan in the last 12 months; 9 plats are under 12 months old | Data contradicts the hold |
| No date on record | 15 | 13 have a plat or plan date on the sheet (plat_recorded_on, plan_filed_on); first_filed and entered_stage_on are blank | Gate reads the blank field, not the date that is there |
| No company named | 63 | 54 on the sheet: builder, builder_entity, land_deed_buyer, plat_pdf_owner all blank; address on all 54, lat/long on 42 | Owner lookup by address (Elementix) can name the company |
| Builder not confirmed + No website | 123 | 110 on the sheet have a builder name and address; homes_sold and first_lot_deed_on blank on all 110 | Elementix entity deeds can show lots sold to buyers (homes built to sell) |
| Lot count not on record | 12 | lots = "not on record" on 10 of 10 joined; acres on 2 | Plat PDF / county plat needed; acres-based estimate possible on 2 |

## Dry run (Ryan: "c")

**Gate reads the data already on the sheet.** Of 67 contradicted holds: 28 still fail Project (under 5 lots), 7 fail Homebuilder (held name 6, no website 1),
36 would go to the loan screen and then approval (1,200 lots; 16 with a contact on file; Stalled 25, Plat over 12 months 6, No date 5).
Caveat: recent lot buys or permits do not prove unbuilt lots; the loan screen and the already-building check still run.

**Elementix on held rows with an address (sample of 20 of 164):** found something on 13, cleared a gate on 5 (25%): no company named 1 of 10,
builder not confirmed 1 of 6, no website 2 of 4 (one more with a name-match caveat). 43 Elementix calls, about 220k tokens for 20 rows.
Results: elementix-sample-results.json.
