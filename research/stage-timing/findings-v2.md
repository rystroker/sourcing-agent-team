# Stage timing, v2 audit (2026-11-27)

Re-run of the stage-timing research after the CFO / CEO critique (`plan-v2.md`). Scope changes
Ryan set: no PDF reading, no new Elementix mortgage pulls (only entity lookups for the four
unmatched builders and one documentation check). Everything below is reproducible from the
scripts in `scripts/` and the row-level CSVs beside this file. Every number names its source and
n. Mortgage data is used only to judge whether, when and by what kind of loan a project is
financed. Nothing in `rules/` or `runs/` was changed.

State of play: `rules/prioritization.json` is now v2026-11-27.7 and already carries the v1
researched scores (Ryan, decision 7: plat 1.0, bonding 0.9, plat_started 0.8, site work 0.7,
review 0.5, building 0.25 at his direction) and priors. So v2 does not re-propose those
numbers from scratch. It tests them: what they changed, how much the uncertainty bands matter,
and what the new evidence (permit hazard, sales cycle, loan kinds, capacity, product spec)
says about them. Six concrete decisions come out of it (section 9).

## 1. Stakes: what each rule touches (`phase0.md`)

Houston + Charlotte, 10-70 lot band, sheet of 2026-11-24.

| Rule or gap | Rows touched | Share of the 127 filing-stage rows |
|---|---|---|
| Plan sub-stage scores (the question v1 answered) | 12 | 9% |
| Undated plats (no plat date; ranked at the bottom as unverified) | 87 of 115 plats | 69% |
| plat_started score | 28 | Building tier |
| building score | 201 | Building tier |
| Loan column / loan screen | every ranked row (127 + 229) | 100% |

The undated-plat problem is seven times the size of the sub-stage question. It is intel item 2.

## 2. What the v1 scores actually changed (`shadow-delta.md`)

Shadow Call Lists at cap 40 under the same judgment calls as the official run: the v.2 scores
(plan 0.7 flat, plat 1.0, building 0.4) against the live v.7 scores, and the v2 low and high
bands around the live values.

- 12 of 99 rows changed section or rank. The top 10 and the top 15 under the live scores are the same sets
  of builders under the low band and the high band (positions 11 to 14 shuffle North State,
  Newmark, Sanders and Partners in Building); ranks move by at most three places inside the top
  20 (Windstone 4 to 2 under the high band, EHT 3 to 6, Stoneworks 5 to 4).
- The visible changes come from the sub-stage split plus the v.5 lead-project rule: Hopper's
  58-day plan in review fell from first to sixth (its 130-day site-work plan now leads),
  Robuck's lead became its bonding plan (53 d) instead of its in-review plan (42 d), Partners in
  Building's lead became its plat with a few permits (277 d) instead of its 410-day plat.
- Reading for Ryan: the exact point inside each band does not change who gets called this week.
  What does change the list is the age curve (section 4) and the lead-project rule.

## 3. Loan timing per stage, restated with the v2 evidence

The v1 evidence stands (loan records at the lot deed, 91% of purchase loans within 14 days of
it; 2% of loans at the permit; plat to takedown median 31.7 weeks; plat to first permit 120 to
196 days for 10-70-lot plats; `findings.md`). v2 adds three things.

**Permit hazard after a plat (Drive Journey Map v4.1, 198 dated Mecklenburg plats, 72 in the
10-70 band, recount in `drive-v2.md` and below; 2026-11-27).**

| Months since plat with no permit | n at risk (10-70) | first permit in the next 6 months | in the next 12 months |
|---|---|---|---|
| 0 | 72 | 22 of 69 (32%) | 29 of 69 (42%) |
| 3 | 55 | 12 of 55 (22%) | 18 of 55 (33%) |
| 6 | 47 | 7 of 47 (15%) | 10 of 47 (21%) |
| 9 | 43 | 6 of 43 (14%) | 6 of 43 (14%) |
| 12 | 40 | 3 of 40 (8%) | 3 of 40 (8%) |
| 18 | 37 | 0 of 37 | 0 of 37 |
| 24 | 37 | 0 of 37 | 0 of 37 |

Kaplan-Meier share still unpermitted, 10-70 band: 79% at 3 months, 69% at 6, 57% at 12, 54%
from 18 months on. Plats recorded 2020 or later are a selected cohort (31 of 34 permitted; 71%
within 6 months, 90% within 12), the pre-2020 plats are old stock (11 of 56 permitted). Both
cohorts agree on the shape: whatever a plat is going to do, it does inside 12 months, and
almost nothing starts after month 18. Permit coverage is a floor (portal not searched for 2,876
lots). A permit is not a loan; the loan comes with the lot deed or about three weeks before the
permit (v1).

**Avenue One's own sales cycle (`hubspot-cycle.md`, HubSpot cache 2026-11-27, 222 deals).**

| Leg | n | median days | note |
|---|---|---|---|
| Deal created to Funded - Closed, 2025 cohort | 9 | 112 | 2026 cohort is back-filled (close before create), unusable |
| Deal created to Lost/Dead | 154 | 42 | 155 of 222 deals are lost; 142 have no disposition |
| Engaged to deal created | 15 | 185 | only 18 deals join to a company with sourcing dates |
| Outreach to funded close | 3 | 350 | n too small to use |
| Open deals, age | 36 | 152 | 22 are HOLD, parked a median 155 days |

Joined to the loan clock: engaged to funded is roughly 185 + 112 = about 300 days (small n,
back-filled dates). A plat's loan event is 3 to 7 months out. If the cycle is really 10 months
from engagement, a fresh plat is already late and the right first touch is at bonding or site
work; if the deal-to-close leg (112 days) is the real constraint, a fresh plat is on time. This
is the single most decision-relevant unknown, and HubSpot cannot answer it today (no stage at
first touch, no true first-touch timestamp, lost reasons blank on 92%).

**Loan kinds (`phase0.md`, `loan-kinds.csv`: 114 loan records from today's screen and the v1
sample, classified by lender name, amount and lot count).** Among loans on plat rows, 16 of 39
records are project-size facilities ($2M+ or multi-lot $1M+), 8 per-lot bank, 13 per-lot
private or individual. On plat_started rows 14 facilities, 13 per-lot bank, 6 per-lot private.
Ryan's v.4 rule already keeps per-lot borrowers on the list. The product artifacts say the
product is an AD&C loan at about 70% of cost or a land loan plus a home-by-home construction
line, $3M to $25M, 5 to 75 homes (Project-Loan Targets, asserted framing; `artifacts-v2.md`), so
a builder paying private per-lot money is the customer, not a drop. Elementix documents
`maturityDate` and `loanTermMonths` on mortgages with `maturityStart` / `maturityEnd` filters
(`elementix-v2.md`), untested for Texas construction loans.

## 4. Age curve: the evidence says saturate by 12 months, not climb to 24

The live rule adds the age weight linearly over 730 days. The hazard table says the chance of a
start, and so of the loan that precedes it, is front-loaded: 32% in the first 6 months, 10% in
months 6 to 12, 8% in months 12 to 24, 0 after 18 (10-70 band). Two readings, both consistent
with Ryan's recency principle:

- A plat with no permit at 12 months is in the 57% that stalls; its capital is either placed
  off-record (balance sheet, blanket line) or the project is not moving. Either way it is not a
  construction-loan prospect this quarter.
- So p_financed should reach most of its age weight by 12 months. A shadow run with
  `age_horizon_days` 365 (`shadow/age365/`) keeps the same top 9, moves EHT (163 d) from 3 to 6
  and Stoneworks up to 3, and pushes the 12-to-24-month plats (DSLD 512 d, First America 435 d,
  HCH Santa Fe 441 d, Ravenna 507 d) down by 1 to 2 places with p_financed up 0.10 to 0.20. No
  row crosses the 0.85 drop line. Decision 2 in section 9.

## 5. Capacity: the number the rep should carry (`phase0.md`)

From the Builders tab: inventory still to build or sell, lots not started, and a crude closings
per year (total homes sold on the builder's projects divided by years active). Years of
inventory = inventory / closings per year. Examples on today's list: Stoneworks 31 homes of
inventory, 24 closings a year, 1.3 years (needs lots and the money to build them); DSLD 2.5
years; Wjh 1.6; Essex 2.4; against Hopper 1,513 homes and 25 years, Niblock 69 years, Caruso
76 years, Robuck 17 years (land-heavy; the need is A&D or lot takedown capital, or the builder
is also the developer). Not a score (Ryan: urgency over amount), a column for the rep and a
hook for Outreach Prep: "you have N homes of inventory and close about X a year". Decision 4.

## 6. Who filed the plan, and the Houston gap

- Of the 12 banded plan rows, 6 are Houston (1 in review, 5 bonding) and 6 Charlotte (4 in
  review, 2 site work). None of the Houston plan builders resolves to an Elementix entity under
  its record name (`elementix-v2.md`): Robuck Homes' Elementix company record rolls up North
  Carolina entities only and the web shows only Robuck Homes Inc of NC, so the Harris County
  plats may belong to a different company or the sheet's parent roll-up is wrong; City Choice
  borrows through project LPs sharing two principals (Tulane Park LP 18 mortgages $36.8M, Beall
  Street Acres LP $33M, CITY CHOICE GROUP LLC 0 mortgages), so its screen needs principal-based
  related entities, not a builder entity; Stoneworks' best match STONEWORKS BUILDING GROUP LLC
  has zero recorded instruments.
- The plan party (builder-developer or developer) is not on the sheet and not derivable for plan
  rows; the Journey Map's Path column is blank on 103 of 198 plats and only 6 are
  builder-developed. Intel item 4.
- Every loan-timing measurement is Mecklenburg. The Houston bonding score (0.9, five rows) rests
  on the Mecklenburg order of events only. Intel item 5.

## 7. Product and stage entry (`artifacts-v2.md`)

No artifact states an Avenue One product sheet. Closest: $3-25M project loans for 5-75 homes
(Project-Loan Targets, asserted); AD&C at about 70% of cost or land loan plus per-home line
(Loan Flow example, asserted); comparable facilities price entitled lots, lots in progress,
finished lots and vertical separately (Landmark 24: SOFR+375 to +475, 24 months, 20 spec cap per
project; measured from the page) but none ranks stages. The buy box artifact says 10-75 lots
while CLAUDE.md says 10-70: a discrepancy to settle. The flow has 27 steps and no measured
durations except a 60-day target from signed terms to close. Intel item 1 stays open.

## 8. What v2 could not do, and why

- Plan sub-stage loan timing in Houston: no source. The sheet has 6 Houston plan rows, none
  measurable in Elementix.
- Bonding vs platting separately: Keenan is splitting the column (Ryan, 2026-11-27); until then
  one score.
- A true survival curve for the loan (rather than the permit): no builder-loan dates in Drive;
  the Elementix sample was not extended at Ryan's direction.
- Sales cycle by stage at first touch: no HubSpot property; the sourcing dates exist for 18 of
  222 deals and the outreach date is logged after the fact.

## 9. Decisions for Ryan, one at a time, with the rows each moves

1. **Keep the live stage scores as they are, as bands.** plat 1.0; bonding 0.8 to 1.0 (live
   0.9); plat_started 0.7 to 0.9 (0.8); site work 0.6 to 0.8 (0.7); review 0.4 to 0.6 (0.5);
   building 0.25 to 0.4 (0.25). Evidence: the top 10 and top 15 are the same builders under every
   point in the bands; v1 timing evidence unchanged. Moves nothing today.
2. **p_financed age horizon 365 days for plat and plat_started** (plan stages keep 730, since
   plan to plat alone takes 10 to 12 months). Evidence: hazard table, 0 of 37 plats start after
   18 months, 57% still unpermitted at 12 months. Moves EHT 3 to 6, Stoneworks 5 to 3, four
   12-to-24-month plats down one or two places; no drops.
3. **Bonding to 1.0 if, and only if, the engaged-to-funded cycle is confirmed near 300 days.**
   Evidence: engaged to deal 185 days (n 15) + deal to close 112 days (n 9) against a loan event
   3 to 7 months after the plat. Moves Stoneworks 5 to 4 and Robuck stays 1. Needs intel item 6
   first; otherwise hold at 0.9.
4. **Add a capacity column and hook** (inventory homes, closings per year, years of inventory,
   labelled crude) for the rep; no score change. Moves nothing; changes what the rep says.
5. **Maturity window as rep intel**: flag a recorded loan on the builder maturing within 90 days
   ("note maturing <date>, <lender>: ask about the refinance"). This widens CLAUDE.md rule 3
   (mortgage data for p_financed only) the way v.7 already did for bank lines. Needs a field
   test on Texas loans first (one Elementix call, not run).
6. **Clean-up to Keenan and Ron before any Houston plan score is trusted**: the plat owner name
   on Robuck's three Harris County filings (Robuck Homes may be the wrong parent), City Choice's
   project LPs and principals, Stoneworks' borrowing entity. Moves Robuck (rank 1) from
   "unsure" to a real screen result either way.

## 10. Verification done

- Every subagent table was recounted from its row-level CSV: the hazard table (agent's 12-month
  column was lower than its 6-month column; corrected here from `plat-hazard.csv`), the loan
  kinds (script), the shadow deltas (script). HubSpot numbers were checked against the per-deal
  CSV for the funded 2025 cohort (n 9) and lost deals (n 154).
- The first shadow comparison in this session compared the live rules with themselves (the
  rules file had already adopted the v1 scores); it was rebuilt against the v.2 baseline.
