# Unclear loan checks: what they have in common, and what Keenan can dig for (2026-12-07)

Ryan, on the Signal Radar (2026-12-07): "Look at all the remaining unclear loan status projects - do they have anything in
common that would allow Keenan to do more digging, on either the filings side or the elementix side?"

Sources: `runs/2026-12-07/lead-loan-checks-*.csv` (7 Radar leads) and `runs/2026-12-07/decisions-loan.csv` (3 Allocation
builders in Priority UNCLEAR LOAN). Elementix, checked 2026-12-03 to 2026-12-07.

## The 10 and why each is unclear

| Builder · project | County | Stage | Why unclear | Gap |
|---|---|---|---|---|
| Four Corners of Charlotte · Hirva Rose | Mecklenburg | Plan approved | no address, parcel or subdivision on record | A: site |
| Northway Homes · Blacksmith Simple EC plan | Mecklenburg | Plan approved | no address or parcel; related 2025/2026 LLCs not screened | A: site |
| Family Building Company · SUB26-0062 | Orange | Plan filed | no address; entity only 0.82 match (Family Building Co II LLC) | A: site, B: entity |
| Sangster Investments · Church Street N Townhomes | Cabarrus | Plan in review | no APN or coordinates; $1.70M Builders Capital loan on 409 Church St N, kind not shown | A: site, C: loan kind |
| Stoneworks · (plan row) | Harris | Plan | no Elementix entity; no address on the plan row | A: site, B: entity |
| City Choice Homes · (plan row) | Harris | Plan | no Elementix entity; no address on the plan row | A: site, B: entity |
| Cross Custom Homes · Fulshear Rose Estates | Fort Bend | Plan approved | only Cross Custom Homes LLC is a Weatherford (DFW) entity; 32526 Hunt Rd has no record | B: entity |
| NEW HOME INC LLC · Fish Hawk Ranch Ph 3, lots 81-88 | Johnston | Plan approved | $10.0M Town Bank loan on Meadowfern Pl (recorded in Wake, lead says Johnston); kind and lot tie not shown | C: loan kind |
| Scott Lee Homes · Big Pine 2 | Johnston | Plan approved | $2.7M United Community Bank loan 80 m from the site, past maturity; blanket or not unknown | C: loan kind |
| Arthur Rutenberg (Monterey Bay Construction) · Ferguson Farms | Mecklenburg | Plan approved | three open Ascent loans in Mecklenburg with no property address | C: loan kind |

## What they have in common

1. **All 10 are plan-stage, not platted.** Before a plat records, lots have no addresses, so a loan can only be tied to the
   raw parcel. Every unclear row comes back to one missing link: the parcel.
2. **Three gaps, in this order of size:**
   - **A. No site identifier (6 of 10).** The filing (stormwater, land-disturbance, sketch plan) carries a project name but
     our row has no parcel number (APN/PIN) or address.
   - **B. Legal entity not confirmed (4 of 10).** The applicant name on the permit is a brand, not the borrowing LLC.
   - **C. Loan found, kind unknown (4 of 10).** Elementix shows the mortgage but not whether it is a construction loan,
     a lot/land loan or a blanket line. Document unlocks are off for our account, so the deed of trust text is not visible.

## What Keenan can dig for

**Filings side (fixes A and B, no cost):**
- Pull the **parcel number (PIN/APN)** from each permit or plan application. Stormwater, land-disturbance and sketch-plan
  applications in NC and TX list the parcel; add it to the lead row (`parcel_apn`), as the Projects tab already does for land.
- Pull the **owner / applicant legal entity** from the same application or the plan's title block (the `plat_pdf_owner`
  idea, applied to plans), then confirm it on the NC or TX Secretary of State site.
- Check the **county line** where the record and the lead disagree (New Home Inc: loan recorded in Wake, lead in Johnston).

**Elementix side (fixes C):**
- With a PIN, the loan screen can search the parcel box and the parcel's deeds directly, instead of the builder's whole
  loan list.
- For the 4 "kind unknown" loans, read the **deed of trust** to see the collateral and the loan type: either free from the
  county Register of Deeds / County Clerk by book and page (Keenan), or by turning on Elementix document unlocks
  ($6 a document, about $24 for these 4; Ryan's decision, off today).

Next step: Keenan adds PIN and legal entity to the 10 rows; the loan screen re-runs on those rows the next morning.
