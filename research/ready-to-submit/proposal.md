# Ready to submit: a five-question check before a Project submission   `[ ] Approve  [ ] Decline`

Dashboard-row format (`runs/2026-11-27/dashboard.md`). Filed as IMP-008 in `improvements/inbox-gtm-strategist.csv`, status new. Nothing here is in force until Ryan ticks Approve; no rule file changed.

**Goal (Ryan, 2026-11-28):** New Submission to Capital Review pull-through above 80%.

## Evidence from HubSpot (read-only; one query)

Query (Builder Deal Pipeline `791216433`, entered New Submission on or after 2025-05-01): `SELECT hs_object_id, dealname, dealstage, hubspot_owner_id, amount, number_of_lots, number_of_units, product_name, collateral_type, market, state, hs_v2_date_entered_1158225588, ..._1322133851, ..._1158225589, ..._1158225664, closed_lost_reason, createdate FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2025-05-01'`. 169 rows (under the 500 cap, so complete). Raw: `raw/new-submission-deals.txt` (tool output) and `raw/new-submission-deals.csv` (flattened).

- The Capital Review stage first has a date on 2026-03-13. Before March no deal could reach it, so the clean window is submissions from 2026-03-01: **74 submissions, 47 reached Capital Review = 64%** (66% if the 3 still sitting in New Submission are left out). 95 earlier submissions cannot be scored. This matches the 66% company-wide figure.
- By owner (since March): Ben 17 of 26 (65%), Chris Hubler 18 of 22 (82%, has left), Mike 8 of 19 (42%), two others 4 of 7.
- Of the 47 that reached Capital Review, 25 did so the same day they entered New Submission, so for those the stage tells us the rep's own judgment, not a Capital Team filter. Gavin is already asked to confirm these dates (CLAUDE.md open items).
- **The 27 that did not reach it:** 19 Lost/Dead (all with a reason except one), 3 HOLD, 3 still New Submission, 2 Funded without a Capital Review date.
- **Why the 19 lost, in the rep's own words (`closed_lost_reason`):** pricing or a competing lender 5; equity or "no equity fit" (not our product) 4 (plus 1 sponsor valuation); sponsor or conflict-check failures 3 (West Point, two Blue Heron); very rural 1; employee departure or internal deal 4 (not real losses); no reason 1. Eight to nine of these 19 were knowable before the submission was created.
- **Fields that did not separate the two groups:** lot count (under 10 lots: 15 of 20; 10 to 70: 11 of 20; over 75: 21 of 34; mixed because `number_of_units` is used when lots is blank and 39 of 74 rows use units only); product (construction 21 of 31; A&D 4 of 7; AD&C 5 of 9); collateral type (blank on 25). Equity products are the exception: JV/Pref equity and Equity Acquisitions reached Capital Review 0 of 4. Market: Houston, Atlanta, Charlotte 21 of 26; Austin 2 of 7; Las Vegas, SLC, Nashville 0 of 6 (small numbers).
- **Not on record or not measured:** `amount` is a fee-sized number ($42,549 on a 13-lot loan), not loan size, so no size cut; time from first touch to submission (no first-touch timestamp on the deal; Ron item already open); whether the builder had engaged before the deal (needs a company join, not run in this pass); buy-box fit by county stage and filing date (the three deal properties for Ron are not created); lost reason is blank on 1 of 19 losses here but on 142 of 155 company-wide.

## What changes

Before a rep creates a Project submission, they answer five yes/no items from the approved call note (three questions, five fields). All five yes means create the deal. Any no has a fixed action, and none of them is "submit anyway". Nothing is sent to a builder by this check.

| # | Item (yes/no) | Source field | If no |
|---|---|---|---|
| 1 | The financing we can place: a construction, A&D or AD&C loan on a project in the buy box (10 to 70 lots, plat recorded or plan filed, no homes started), with the stage dated | Project stage (rep), the Call List row's county date | Equity, JV, bridge, DSCR or asset sale: not a fit, set Call outcome and stop. Stage unclear or date missing: ask the Capital Team before submitting |
| 2 | Capital needed within 12 months | Homes planned next 12 months, Q3 answer | Later than 12 months: set a Callback date and Call outcome "timing off" |
| 3 | A lender gap or appetite is stated: no current lender on this project, or the builder named what they would change | Current lender, Q2 answer | Lender in place and no reason to switch: Call outcome "has a lender", Callback date; recording the lender is the win |
| 4 | The decision-maker was reached (the person who signs for the capital) | Call outcome (not "wrong person") | Set "wrong person", get the right name, callback |
| 5 | The Capital Team has not already passed on this sponsor, location or product | Capital Team's pass and conflict list (not on record today) | Ask the Capital Team (Gavin) before submitting; if they pass, "not a fit" with the reason |

## Estimated gain, and how

From the 74 submissions: if checks 1, 4 and 5 had stopped the 8 losses that were knowable (4 equity, 3 sponsor or conflict, 1 rural), the rate is 47 of 63 = 75% (excluding the 3 open). If check 3 also moved the 5 pricing or competing-lender losses to a logged callback, 47 of 58 = **81%**. So the check can plausibly reach 80% only if all eight categories are caught; the 4 internal or departure losses are not fixable by a rep check, and a clean 82% for Chris's book is the ceiling seen so far. This is an upper bound: it assumes every flagged case would have been a no, and that a callback converts later without a new loss. The honest range is 70 to 80%, not a promise of 80%.

**The cost:** submissions fall about 15% (13 of 74 would have been held or deferred) against the approved target of 10 a month per rep. The check trades volume for quality; Ryan's two numbers pull against each other unless hand size rises.

## Evidence for and against

- **HubSpot:** above. The reasons for loss are from the rep's own field after the fact, so they show what reps knew later, not necessarily before.
- **For (external):** qualification in general is associated with better outcomes. Gong reports win rates about 10% higher when pricing is discussed on the first call and far lower when no decision-maker is involved (https://www.gong.io/blog/bant-sales); a Forrester figure of 36% higher win rate with mature qualification is quoted second-hand and could not be traced to the original. Vendor sources, not a study.
- **Against (external):** a search for evidence that pre-qualification screening raises construction-loan pull-through found none measured; the claim comes from a vendor blog with no results (https://www.wipro.com/blogs/ben-peters/from-click-to-close-4-strategies-to-boost-lending-conversion-rates/), and Gartner argues simple checklists like BANT suit transactional leads, not complex deals (https://www.gartner.com/en/documents/5276163). Mortgage pull-through for context: 55% in H1 2025, the lowest since 2000 (https://newslink.mba.org/?p=264486), so 80% is a high bar for any pipeline. Our own data is the only test.

## Expert panel (one line per voice)

- **Builder CFO:** Agrees with 3 and 5; a builder with a working lender line and no complaint is a relationship, not a submission. Item 2 is right, since a loan for a project that starts in 18 months has no draw schedule yet.
- **Regional investment banker:** Partly disagrees: a builder with a lender and a maturing line, or one with a full bank line, is our best target, so item 3 should accept "lender in place but near its limit or maturing" as a yes, not send it to a callback.
- **Builder CEO:** Agrees with 4 and 2; I will not give numbers to an associate. But item 3 asks me to criticise my bank before you have earned it; let me volunteer it.
- **Municipal filings officer:** Item 1 depends on a dated record; 87 of 115 plats in Houston and Charlotte are undated, so "stage dated" will fail often for reasons that are not the builder's. Use the rep's Project stage answer when the county date is missing.
- **Sales manager:** Agrees if every "no" ends in a logged date or outcome, so no one is dropped; objects that item 5 has no source today and that five items may slow reps who already log little. Keep it to the call-note fields.

**Where the panel disagrees:** (a) item 3 as written, banker versus CEO and CFO: asked as "has a lender" it filters out the best target, asked as "gap or appetite" it needs trust first; (b) item 1's date test, filings officer versus the rule; (c) item 5 has no record today.

## What would change my mind

- If, after four weeks of check-passing submissions (about 30), pull-through is under 70%, the items are not the cause and I will drop the check and look at Capital Team capacity and pricing instead.
- If a build of the check holds back more than 25% of submissions without lifting the rate, it costs more volume than it earns and Ryan should choose between the two goals.
- If the Gavin check on Capital Review dates shows the same-day stage moves are not real filters, the 64% base is wrong and the gain estimate changes.
- If Ron confirms the call-note fields cannot be created, items 2 to 4 have nowhere to live and the check cannot be audited.

## Decisions for Ryan

1. Approve the five items, or edit item 3 per the banker.
2. Who owns the Capital Team pass list for item 5 (Gavin?).
3. Accept the volume cost, or raise hand size.
