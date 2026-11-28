# What a Project submission needs (Builder Deal Pipeline, New Submission)

2026-11-28. Feeds the call sheet in `ben-callsheet.json` (`submission_facts` on every builder).
Goal (Ryan): every rep surface must "enable the rep to turn this outreach into a project that gets presented to capital."

## Blocked / flagged

- **HubSpot does not expose stage-required properties through the connector.** `discover_hubspot_schema` GET_PIPELINES
  returns the 10 stages of pipeline `791216433` (New Submission `1158225588` first, LOI Issued `1158225589`) with
  probabilities only; no "required properties to enter this stage" list. The list below is therefore built from
  (a) which deal properties exist, (b) how often they are filled on 2026 deals, and (c) what Ben himself asks a builder
  for before preliminary terms (HubSpot emails 114145857795 to Copper Builders, 112544903450 to Brookline Homes).
  Ron can confirm whether any property is set as required on the stage in HubSpot settings.
- **No deal property holds the current lender or the funding timing.** `requested_close_date` exists but is filled on
  17% of 2026 deals. Current lender lives only in notes and in the Elementix screen.
- `number_of_lots` is 28% filled; reps use `number_of_units` (95%). `amount` on these deals is Avenue One's fee
  (e.g. $33,572.50 on a funded Stoneworks deal), not the loan; the loan is `requested_loan_amount`.

## The eight facts a submission needs

| # | Fact | HubSpot deal property | Filled on 2026 deals (of 127) | Where the call sheet gets it today |
|---|---|---|---|---|
| 1 | Project and location (name, street, city, state) | `dealname`, `street`, `city`, `state`, `zip_code`, `market` | market 125 (98%), zip 109 (86%), state 99 (78%), city 97 (76%), street 77 (61%) | Keenan's sheet project and address (24 of 32 have an address) |
| 2 | Lots or units in the loan | `number_of_units` (`number_of_lots`) | 121 (95%) (lots 35, 28%) | Keenan's sheet lots (32 of 32); the call confirms how many this loan covers |
| 3 | Site stage / collateral (entitled land, finished lots, homes) | `collateral_type`, `property_type` | 112 (88%), 114 (90%) | Keenan's sheet: dated county filing and stage (32 of 32) |
| 4 | Loan type and structure (construction, A&D, AD&C; recourse) | `product_name`, `recourse` | 126 (99%), 103 (81%) | HubSpot notes where the builder said it (8 of 32 partial); otherwise the call |
| 5 | Loan amount requested (and total cost / budget) | `requested_loan_amount` (`total_cost`, `arv`) | 111 (87%) (total_cost 30, 24%; arv 36, 28%) | never on record before the call (0 of 32); never estimated |
| 6 | Timing: when the money is needed | `requested_close_date` | 21 (17%) | the call (0 of 32) |
| 7 | Current lender on this project | none (notes only) | n/a | Elementix screen files and HubSpot notes (14 of 32 partial) |
| 8 | Decision maker with a phone | associated contact (`num_associated_contacts` > 0) | 108 (85%) | HubSpot contacts: a senior title with a phone (20 of 32) |

`product_name` values on 2026 deals: Construction Loan 47, Asset Sale 30, AD&C 13, A&D 11, DSCR Term Loan 8,
Borrowing Base 7, Bridge Loan 5, JV/Pref Equity 4, Equity Acquisitions 1, Fix and Flip 1, not set 1.
2026 deals by current stage: New Submission 3, Capital Review 2, LOI Issued 3, Document Gathering 1, Underwriting 1,
Clear to Close 3, Funded - Active 1, Funded - Closed 22, Lost/Dead 72, HOLD 19.

What Ben asks for before preliminary terms (HubSpot email 114145857795, 2026-06-23, to Copper Builders): an executive
summary, site plan or plat, unit mix, sources and uses, pro forma, draw schedule, loan request (amount, LTV/LTC, term),
entitlement status, land documents, sponsor track record and guarantor net worth and liquidity. The eight facts above
are the minimum to open the New Submission record; the package follows.

## Ben's Monday list: what we have vs what the call must get

Status per builder is in `ben-callsheet.json` -> `submission_facts.<fact>.status` (`have`, `partial`, `the call must get this`), each with its source.

| Fact | have | partial | the call must get this |
|---|---|---|---|
| Project and location | 24 | 8 | 0 |
| Lots or units | 32 | 0 | 0 |
| Site stage | 32 | 0 | 0 |
| Loan type and structure | 0 | 8 | 24 |
| Loan amount requested | 0 | 0 | 32 |
| Timing | 0 | 0 | 32 |
| Current lender | 0 | 14 | 18 |
| Decision maker with a phone | 20 | 0 | 12 |

So every call has three questions to close: **how much, by when, and on what structure**, plus who finances it today
where the screen or notes do not say.

## How this was determined (queries, all read-only, 2026-11-28)

- Pipelines and stages: `discover_hubspot_schema` GET_PIPELINES, DEAL.
- Properties: `search_properties` on DEAL for lots, loan amount, stage, close date, lender, cost, recourse, address.
- Fill rates: `SELECT pipeline, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND createdate >= '2026-01-01' AND <prop> IS NOT NULL GROUP BY pipeline`, one per property; totals by `GROUP BY dealstage`. Saved in `callsheet-pulls/deal_fill_rates.json`.
- Builder data: contacts (`search_crm_objects` CONTACT associated with the 25 company ids; contact-to-company map by
  `query_crm_data` on CONTACT with `COMPANY.hs_object_id IN (...)`), companies (`get_crm_objects`), deals (`query_crm_data`
  on DEAL, pipeline 791216433), NOTE / CALL / MEETING_EVENT since 2025-01-01 and EMAIL since 2026-03-01 (2025 for six
  quiet companies) by company, then bodies of the latest records with `get_crm_objects`. Saved under `callsheet-pulls/`.
  Imported Drive-link notes (record source IMPORT, 2025-12-01 and 2025-12-19) are not counted as a touch.
- Rebuild: `python3 -I scripts/callsheet_feed.py --date 2026-11-28` (stdlib; reads the saved pulls, never calls HubSpot).
  The activity gists in `callsheet-pulls/hubspot_intel.json` are written by the agent from the record and must be
  refreshed with the pulls on each run.
