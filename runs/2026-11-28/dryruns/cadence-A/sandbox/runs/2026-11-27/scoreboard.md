# Sourcing Scoreboard — 2026-11-27            (previous: none, first run)

## Blocked / flagged
**Ryan: first run of the Scoreboard. Every number below comes from HubSpot with its query in `reference/scoreboard-queries.md`. No target is approved, so nothing is scored; the three biggest logging gaps are:**

1. **Calls are not in HubSpot.** Michael has no outbound call logged since 2026-09-21 and 0 in the 8 weeks to date; Ben has 2 (week of 10-12), last on 2026-10-14. Against that, Michael logged 83 sent emails and Ben 100 this month. So 25 of Michael's and 28 of Ben's builders touched since 11-16 have zero logged calls, and "at least 2 calls" cannot be met by any builder on record. HubSpot cannot tell us whether calls are not made or not logged.
2. **The sourcing-status properties are stale.** `sourcing_pipeline_outreach_attempted_date` is set on 250 of Michael's and 354 of Ben's companies, but Michael's latest date is 2026-08-06 and Ben's 2026-11-04, while both emailed new builders every week since. 8 of Michael's and 2 of Ben's flagged companies have no call, email or meeting logged against them at all.
3. **The Engaged list is not a clean builder list.** 22 of the 34 Engaged builders the two reps own (Michael 9 of 12, Ben 13 of 22) have no Engaged date, 23 have no outreach date (Michael 9, Ben 14), Ben has 2 Engaged builders with nothing logged (Glenwood Homes, Broadtail Homes), and the list includes Google, BBE Law, Roofstock, Asteris Lending and BUILDI. 3 of this month's 6 submissions come from builders that never entered Engaged.

**Not measurable as `CLAUDE.md` words it:** texts (HubSpot has no text object; none carry the Texted call disposition); "reply from the builder's contact" (incoming email cannot be tied to a builder contact, so replies are incoming emails on sourcing-flagged companies, which may miss new builders); "met" (meeting outcome is blank everywhere, so meetings count as logged, not held); cadence "tied to the builder's own filing" (a touch has no link to a filing); "Engaged builders that became submissions" (lifecycle is a current state, so it is measured with the Engaged date). Suggested wording is in `NOTES-for-build.md`.

**Also worth a look:** two of the three deals dated into Capital Review this month are dated 2026-11-01 and are now Lost/Dead and HOLD; Capital Review has 0 entries in January, February and May.

**One decision for you:** approve the recommended targets (8 new builders a day per rep; 4 touches in 10 business days with at least 2 calls) so the screen can score against them? The 8-week average is 2.2 new builders a week for Michael and 3.4 for Ben.

**Data gaps found by the pull (generated):**
- none

## Headline
Projects delivered to the Capital Team this month:  **3**  | target: not approved (Ryan has not set a monthly figure) | last month: 9
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  - ModaHomes_ConservancyGilbert_CHI: owner Michael Lipman, entered Capital Review 2026-11-01, now **Lost/Dead**
  - WickendenPartners_Facility_CLT: owner Michael Lipman, entered Capital Review 2026-11-01, now **HOLD**
  - Banner/CenterPark_Langtree_CLT: owner Ben Conte, entered Capital Review 2026-11-23, now **Capital Review**
  - 2 of these are dated the 1st of the month and are now Lost/Dead or HOLD: ModaHomes_ConservancyGilbert_CHI, WickendenPartners_Facility_CLT. Shown as HubSpot has them.
  **Deals** (records entering LOI Issued, terms issued by a capital partner): not logged (queries D7, D8 not pulled).
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **3 of 76 Engaged**  (Project submissions this month: 6 Projects, 3 from a builder that had entered Engaged at some point; 76 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - ModaHomes_ConservancyGilbert_CHI: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder never entered Engaged (HubSpot has no Engaged date)
  - BearHomes_DSCR14_BOIS: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder never entered Engaged (HubSpot has no Engaged date)
  - MikeHolman_PalmEstates_BOIS: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder entered Engaged 2025-09-10
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-11-01, now HOLD; builder entered Engaged 2025-09-10
  - Banner/CenterPark_Langtree_CLT: owner Ben Conte, submitted 2026-11-05, now Capital Review; builder entered Engaged 2025-09-10, 2025-09-15
  - ECH_OldfieldTHPhases2&3_COLA: owner Michael Lipman, submitted 2026-11-12, now New Submission; builder never entered Engaged (HubSpot has no Engaged date)
  Engaged right now by owner: Ben Conte 22, Ryan Stroker 17, Michael Lipman 12, Unassigned 8, Christopher Hubler 7, Jeremy King 3, Kyle Beyer 2, Gavin OHara 2, Trevor Barran 1, Justin Martina 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 3 | 5 | not approved* | not approved* | 16 | 7 | 5 |
| Ben Conte | 0 | 5 | 24 | not approved* | not approved* | 72 | 8 | 1 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 4 touches in 10 business days, at least 2 calls).
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-11-26 (Thanksgiving, US holiday).

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-16 to 2026-11-27 (queries K1, K2).
- **Michael Lipman**: 25 builders touched in the window; 0 meet 6 touches + 3 calls; 7 have 6+ touches but fewer than 3 calls; 18 have fewer than 6 touches; **25 have no logged call at all** (last call logged by Michael: 2026-09-21).
- **Ben Conte**: 28 builders touched in the window; 0 meet 6 touches + 3 calls; 6 have 6+ touches but fewer than 3 calls; 22 have fewer than 6 touches; **28 have no logged call at all** (last call logged by Ben: 2026-10-14).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Avencia | Michael Lipman | 1 | 0 | 2026-11-24 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-09) |
| Colina Homes | Michael Lipman | 1 | 0 | 2026-11-24 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-09) |
| Doug Parr Homes | Michael Lipman | 1 | 0 | 2026-11-24 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-09) |
| Anchor Homes Construction | Ben Conte | 1 | 0 | 2026-11-17 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-02) |
| Cornerstone Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-02) |
| Deluxeton Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-02) |
| Growth Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-02) |
| Heatherland Homes LLC | Ben Conte | 1 | 0 | 2026-11-18 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-03) |
| Loudermilk Homes | Ben Conte | 1 | 0 | 2026-11-18 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-03) |
| Park Street Homes | Ben Conte | 1 | 0 | 2026-11-24 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-09) |
| Skyline Homes | Ben Conte | 1 | 0 | 2026-11-23 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-08) |
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
No arm is scored yet: no builder has been allocated to the test (no `cadence-arms.csv` with an approved deal; allocation needs the owned-accounts cleanup, the loop size, and the Strategist's approval via Ryan).

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 0 | 0 | 0 | yesterday was a US holiday; last working day 2026-11-25: 0 calls, 6 emails, 1 meetings; 83 emails but 0 calls logged this month; last call logged 2026-09-21 |
| Ben Conte | 0 | 0 | 0 | yesterday was a US holiday; last working day 2026-11-25: 0 calls, 3 emails, 0 meetings; 100 emails but 0 calls logged this month; last call logged 2026-10-14 |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 250 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 8 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 9 of 12 Engaged builders have no outreach-attempted date, 9 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Asteris Lending, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law
- Ben Conte: outreach-attempted date set on 354 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 2 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 14 of 22 Engaged builders have no outreach-attempted date, 13 have no Engaged date, 2 have nothing logged at all (X4, X5, X6). Names: Davis Homes, Widewaters, Glenwood Homes, Broadtail Homes, NHK Capital Partners, Invest 5S, Renovo, Fairland Frontier, Equilibrium Advisory Partners, LLC, DLP Capital, L&L Construction Group, Nova Casa, (no name; drwinvestorscapital.com), cmllcs.com
- Michael Lipman: sent emails continue (33 this week) while the outreach-attempted property is last set 2026-08-06; the Call List's "outreach attempted" is therefore wrong for his builders touched since August.
- Both reps: incoming emails on all companies are 43 to 133 a week each; only 1 to 28 a week are on sourcing-flagged companies, so reply counts will lag whenever a builder is contacted before its flag is set.

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 3 | 0 | 2 | 1 | 3 | 0 | 0 | 0 |
| Ben Conte | 5 | 8 | 10 | 22 | 0 | 1 | 0 | 0 |
(Monday to today: 2026-11-23 to 2026-11-27; previous Monday to Sunday: 2026-11-16 to 2026-11-22. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Michael Lipman has no outbound call logged since 2026-09-21.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Ben Conte has no outbound call logged since 2026-10-14.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- New builders can include non-builders (Anchor Loans, Avenue One appear in the touched-company lists); HubSpot has no builder flag on an activity, so none are removed and none are guessed.
- Row-level company ids in the B and K sets were copied by Haiku subagents and their row counts were verified against HubSpot's footers; ids themselves were not independently re-verified.

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-11-27/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
- **B1 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B1 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3a (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-02-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3b (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-02-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B4 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B4 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5a (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-01-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5b (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-01-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **C1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction`
- **C1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction`
- **C2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition`
- **C2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition`
- **C3 (Ben Conte)**: `SELECT hs_timestamp, hs_call_direction, hs_call_disposition, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' ORDER BY hs_timestamp DESC LIMIT 3`
- **C3 (Michael Lipman)**: `SELECT hs_timestamp, hs_call_direction, hs_call_disposition, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' ORDER BY hs_timestamp DESC LIMIT 3`
- **D1**: `SELECT DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH')`
- **D2**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH')`
- **D3**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1322133851, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-10-01'`
- **D4**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage, COMPANY.hs_v2_date_entered_salesqualifiedlead FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-11-01'`
- **D5**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-09-28' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id`
- **D6**: `SELECT DATE_TRUNC(hs_v2_date_entered_1322133851, 'WEEK'), hubspot_owner_id, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-09-28' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_1322133851, 'WEEK'), hubspot_owner_id`
- **E1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status`
- **E1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status`
- **E2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY')`
- **E2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY')`
- **E3 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK')`
- **E3 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK')`
- **G1**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id`
- **G2**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-09-28' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id`
- **G2d**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-11-01' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id`
- **K1 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'`
- **K1 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'`
- **K2 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16'`
- **K2 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16'`
- **M1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome`
- **M1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome`
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-09-28' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31441044760','31544989261','35376042924','36311530405','39089917359','39505265202','43251208863','45165131032','45366948725','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-09-28' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31441044760','31544989261','35376042924','36311530405','39089917359','39505265202','43251208863','45165131032','45366948725','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND notes_last_contacted IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X2**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X3**: `SELECT hubspot_owner_id, MAX(sourcing_pipeline_outreach_attempted_date) FROM COMPANY WHERE hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X4**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND sourcing_pipeline_outreach_attempted_date IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X5**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND engaged_date IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X6**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND notes_last_contacted IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X7**: `SELECT name, hubspot_owner_id, sourcing_pipeline_outreach_attempted_date, engaged_date, notes_last_contacted FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND hubspot_owner_id IN ('81820750', '404745642') AND (sourcing_pipeline_outreach_attempted_date IS NULL OR notes_last_contacted IS NULL)`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · cross-checks (X1 to X7).

## Check
Row counts of every saved raw file were compared with HubSpot's footer (the builder refuses a file that is short; two of Ben's pre-window sets, B2 emails and B5 calls, came back 1 and 3 rows short from the hand-copy, so his 32 candidate new builders were verified directly with V2 and V5, each with a positive control). Weekly sent-email counts for both reps matched ad-hoc aggregates run before the pull (Ben 10, 20, 27, 35, 36, 33, 21, 28, 18; Michael 22, 37, 19, 31, 34, 16, 19, 15, 33). Capital Review this month (3) and submissions this month (6) match both the aggregate (D1, D2) and the row-level deals (D3, D4, de-duplicated). Nothing is estimated; every blank is 'not logged' with a name. First run, so there is no previous file to compare layout or deltas with.

## Trailing 8 weeks
Baseline for the Strategist. Same definitions, per rep per week (Monday to Sunday; last row is this week to date). Window starts 2026-09-28.

**Michael Lipman**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-28 | 22 | 0 | 22 | 2 | 7 | 1 | 0 | 0 | 0 |
| 2026-10-05 | 37 | 0 | 37 | 4 | 6 | 1 | 1 | 1 | 1 |
| 2026-10-12 | 19 | 0 | 19 | 2 | 5 | 1 | 0 | 0 | 1 |
| 2026-10-19 | 31 | 0 | 31 | 4 | 14 | 0 | 0 | 1 | 0 |
| 2026-10-26 | 34 | 0 | 34 | 4 | 17 | 2 | 0 | 4 | 2 |
| 2026-11-02 | 16 | 0 | 16 | 0 | 10 | 0 | 0 | 0 | 0 |
| 2026-11-09 | 19 | 0 | 19 | 2 | 3 | 2 | 4 | 1 | 0 |
| 2026-11-16 | 15 | 0 | 15 | 0 | 1 | 1 | 0 | 0 | 0 |
| 2026-11-23 (to date) | 33 | 0 | 33 | 3 | 2 | 1 | 3 | 0 | 0 |
| **8-week average** | 24.1 | 0.0 | 24.1 | 2.2 | 7.9 | 1.0 | 0.6 | 0.9 | 0.5 |
(Incoming emails on all companies, for scale, per week: 09-28: 37, 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 43 (E3); only those on sourcing-flagged companies count as replies.)

**Ben Conte**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-28 | 10 | 0 | 10 | 0 | 18 | 3 | 1 | 2 | 1 |
| 2026-10-05 | 20 | 0 | 20 | 2 | 28 | 3 | 0 | 0 | 2 |
| 2026-10-12 | 27 | 2 | 29 | 0 | 30 | 1 | 0 | 0 | 0 |
| 2026-10-19 | 35 | 0 | 35 | 1 | 18 | 1 | 0 | 1 | 0 |
| 2026-10-26 | 36 | 0 | 36 | 5 | 14 | 2 | 1 | 4 | 3 |
| 2026-11-02 | 33 | 0 | 33 | 6 | 28 | 4 | 3 | 1 | 0 |
| 2026-11-09 | 21 | 0 | 21 | 5 | 12 | 3 | 4 | 0 | 0 |
| 2026-11-16 | 28 | 0 | 28 | 8 | 22 | 6 | 1 | 0 | 0 |
| 2026-11-23 (to date) | 18 | 0 | 18 | 5 | 10 | 0 | 0 | 0 | 1 |
| **8-week average** | 26.2 | 0.2 | 26.5 | 3.4 | 21.2 | 2.9 | 1.2 | 1.0 | 0.8 |
(Incoming emails on all companies, for scale, per week: 09-28: 39, 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 6 (D2).

_Generated 2026-11-27T16:07:21-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 4 touches in 10 business days, at least 2 calls)._
