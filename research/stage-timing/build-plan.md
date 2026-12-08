# Closed-loop build plan (approved by Ryan, 2026-11-27)

One loop around one call. Three steps.

| Step | What | Who builds it | Where |
|---|---|---|---|
| 1. Before the call | The Call List shows the rep the builder's money picture: homes left to build and pace (inventory, lots not started, closings per year), how they borrow now (lot by lot from a private lender / project facility with a bank / nothing on record), any bank line in the metro, any loan coming due. | **Keenan** | Avenue OS, HubSpot or elsewhere, as Keenan decides |
| 2. After the call | The rep ticks one box: needed capital, had a lender, timing off, wrong person, dead. Plus the county stage at first touch and the filing date on the deal, and a required reason on Lost. | **Keenan** (the fields); reps fill them | HubSpot or Avenue OS |
| 3. Every week | The GTM Strategist is notified of the reps' closed-loop rates (share of called rows with a tick) and timing (days from call to tick), counts the ticks by stage, and shows which stages actually needed capital. Stage scores and p_financed priors change from that, through Ryan. | GTM Strategist (dashboard section) | `runs/<date>/dashboard.md` |

## Ryan's decisions, verbatim (2026-11-27)

- "agree and these capabilities need to be created by Keenan in either Avenue OS, HubSpot or
  elsewhere. Lock that."
- "The Strategist is notified re: sales reps closed loop rates and timing."

## What this means for the agents

- The agents do **not** build steps 1 and 2. They consume them once Keenan ships them: Builder
  Prioritization reads the money-picture fields onto the Call List, Outreach Prep turns them
  into the hook line, the Strategist reads the ticks.
- Until Keenan ships, the Call List carries only what it carries today (bank-line flag,
  loan-pattern flag from rules v.4 and v.7). No interim columns are built here.
- The Strategist's dashboard gains a standing section: closed-loop rate and timing per rep,
  outcomes by stage with counts, and the current stage scores with their evidence (Ryan,
  decision 7, 2026-11-27).

## Spec for Keenan (the ask, for Ryan to send)

Fields per Call List row, before the call: `inventory_homes`, `lots_not_started`,
`closings_per_year`, `years_of_inventory`, `loan_pattern` (per-lot private / per-lot bank /
project facility / none on record, with lender and date), `bank_line_in_metro` (lender,
amount, date), `note_maturing` (date, lender, amount). Sources today: Builders tab, Elementix
mortgages (`maturityDate`, `loanTermMonths` documented), today's loan screen.

Fields per call, after the call: `call_outcome` (needed capital / had a lender / timing off /
wrong person / dead), `county_stage_at_first_touch`, `filing_date`, `lost_reason` (required
on Lost). Plus a true first-touch timestamp (first logged call or email), not the manually
entered outreach date.

Feed to the Strategist, weekly: per rep, rows called, rows with an outcome, days from call to
outcome; per stage, outcome counts.

## What waits behind this

Bonding score to 1.0 (needs the cycle measured from step 2), the maturity flag as a rule-3
change (needs step 1's `note_maturing`), Keenan's plat index for the undated plats
(`undated-plats.md`), and the rest of `critical-intel.md`.


## Engagement check (Ryan, 2026-12-07): fields for Keenan's capture

Asked once per builder when HubSpot moves it to Engaged; the rep's Rough slot stays locked until answered. Interim home: the
shared app db collection `engage_checks` (Ryan chose "A"). Move these into the closed-loop capture as-is:

| Field | Values |
|---|---|
| q1 Is this project right? | Did not ask yet · Yes, as shown · Theirs, details off · Not theirs / no project |
| q2 How will they fund it? | Did not ask yet · Needs a loan · Has a loan · Self-funded |
| q2b What kind of loan? (only after Needs / Has a loan) | Construction (finished lots) · A,D&C (land + build) · Land development only · Bank line |
| company_id, builder, project, rep, by, at | HubSpot company id; the project on the call sheet; who answered and when |

### v2 (Ryan, 2026-12-08: "What kind of a loan is secondary to 'have they lined up financing?' We need them to adjust any of the data that is incorrect")

| Field | Values |
|---|---|
| project_ok | Right · Not theirs · Not asked |
| lots_ok, lots_ours, lots_fix | Right · Fix · Not asked; our count; the rep's count when Fix |
| stage_ok, stage_ours, stage_fix | Right · Fix · Not asked; our stage; Plan in review / Plan approved / Plat in review / Platted / Building / No project yet |
| financing | Not asked · Not yet, still looking · Yes, lined up · Self-funded |
| loan_kind (after Not yet / Yes) | Construction (finished lots) · A,D&C (land + build) · Land development only · Bank line |
| loan_check_ours, loan_check_result | our loan check at the time; graded from financing (matches · we missed a loan · loan may not be in place · a loan is in place · no loan yet) |

Rep fixes are labeled rep + date and go to Keenan to correct the sheet; they never overwrite the county record on our pages.
