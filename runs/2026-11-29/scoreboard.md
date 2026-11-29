# Sourcing Scoreboard — 2026-11-29            (previous: 2026-11-27)

## Blocked / flagged
Sunday 2026-11-29. Nothing new was logged in HubSpot since the 2026-11-27 screen: no calls, sent emails or meetings by either rep on 11-28 or 11-29 (last logged touch: Michael 2026-11-27, 2 emails; Ben 2026-11-25). The numbers differ from 11-27 in two places because of the 11-28 owner changes in HubSpot: Engaged builders by owner (Michael 12 to 11, Ben 22 to 23) and which deals each rep owns. No allocation has been made and there is no cadence-arms.csv, so the split test has not started and no arm is scored. Three biggest logging gaps:
1. Calls. Michael: 0 outbound calls logged this month, last call logged 2026-09-21 (83 emails MTD). Ben: 0 calls this month, last call 2026-10-14 (100 emails MTD). The cadence (6 touches, at least 3 calls) cannot be met by any of the 55 builders touched in the window (Michael 25, Ben 30): all 55 have no logged call (K1, K2, C3).
2. Engaged builders with no Engaged date or outreach date. Michael 8 of 11, Ben 14 of 23 (X4, X5); Ben has 2 Engaged builders with nothing logged at all (X6: Glenwood Homes, Broadtail Homes). The Engaged list also holds non-builders (Google, BBE Law, Roofstock).
3. The outreach-attempted date is not kept current: latest 2026-08-06 for Michael (250 companies) and 2026-11-04 for Ben (324); 8 of Michael's and 2 of Ben's have that date and nothing logged on the company (X1 to X3).
Not measurable: callbacks. HubSpot rejected the company properties callback_date and call_outcome (neither exists on COMPANY; CB1), so the Callbacks line reads "not on record". Michael's company 60790990962 has 9 sent emails since 11-09 but no name in HubSpot, and 4 more sent emails on 11-24 sit on companies with no company record (shown as Unassigned).
One decision for Ryan: ask Ron to create the callback_date and call_outcome company properties (names the Call List and CB1 read), or tell us the names he wants; until then callbacks stay unmeasured.

**Data gaps found by the pull (generated):**
- Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- split test: no allocated builders yet (no cadence-arms.csv, or every row is still a proposed deal), so no arm is scored

## Headline
Projects delivered to the Capital Team this month:  **3** (+0)  | target: not approved (Ryan has not set a monthly figure) | last month: 9
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  - ModaHomes_ConservancyGilbert_CHI: owner Michael Lipman, entered Capital Review 2026-11-01, now **Lost/Dead**
  - WickendenPartners_Facility_CLT: owner Michael Lipman, entered Capital Review 2026-11-01, now **HOLD**
  - Banner/CenterPark_Langtree_CLT: owner Ben Conte, entered Capital Review 2026-11-23, now **Capital Review**
  - 2 of these are dated the 1st of the month and are now Lost/Dead or HOLD: ModaHomes_ConservancyGilbert_CHI, WickendenPartners_Facility_CLT. Shown as HubSpot has them.
  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **3** | by rep: Michael 1, Ben 2, other owners 0 | last month: 6 (queries D7, D8)
    - Edgehill_LeoTerra_Brigham_GSO: owner Michael Lipman, entered LOI Issued 2026-11-04, now Lost/Dead
    - NewPeak_1203WildGinger_JAC: owner Ben Conte, entered LOI Issued 2026-11-04, now Clear to Close
    - NewPeakConstruction_BirchBerryDr_JAC: owner Ben Conte, entered LOI Issued 2026-11-09, now Funded - Closed
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **3 of 76 Engaged**  (Project submissions this month: 6 Projects, 3 from a builder that had entered Engaged at some point; 76 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - ModaHomes_ConservancyGilbert_CHI: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder never entered Engaged (HubSpot has no Engaged date)
  - BearHomes_DSCR14_BOIS: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder never entered Engaged (HubSpot has no Engaged date)
  - MikeHolman_PalmEstates_BOIS: owner Michael Lipman, submitted 2026-11-01, now Lost/Dead; builder entered Engaged 2025-09-10
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-11-01, now HOLD; builder entered Engaged 2025-09-10
  - Banner/CenterPark_Langtree_CLT: owner Ben Conte, submitted 2026-11-05, now Capital Review; builder entered Engaged 2025-09-10, 2025-09-15
  - ECH_OldfieldTHPhases2&3_COLA: owner Michael Lipman, submitted 2026-11-12, now New Submission; builder never entered Engaged (HubSpot has no Engaged date)
  Engaged right now by owner: Ben Conte 23, Ryan Stroker 17, Michael Lipman 11, Unassigned 8, Christopher Hubler 5, Gavin OHara 4, Jeremy King 3, Kyle Beyer 2, Trevor Barran 1, Justin Martina 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 3 (+0) | 5 (+0) | not approved* | not approved* | 16 | 6 | 5 |
| Ben Conte | 0 | 5 (+0) | 24 (+0) | not approved* | not approved* | 72 | 7 | 1 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 5, Ben Conte 1. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-11-28.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-09 to 2026-11-29 (queries K1, K2).
- **Michael Lipman**: 25 builders touched in the window; 0 meet 6 touches + 3 calls; 8 have 6+ touches but fewer than 3 calls; 17 have fewer than 6 touches; **25 have no logged call at all** (last call logged by Michael: 2026-09-21).
- **Ben Conte**: 30 builders touched in the window; 0 meet 6 touches + 3 calls; 6 have 6+ touches but fewer than 3 calls; 24 have fewer than 6 touches; **30 have no logged call at all** (last call logged by Ben: 2026-10-14).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Avencia | Michael Lipman | 1 | 0 | 2026-11-24 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-16) |
| Colina Homes | Michael Lipman | 1 | 0 | 2026-11-24 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-16) |
| Doug Parr Homes | Michael Lipman | 1 | 0 | 2026-11-24 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-16) |
| BBE Law | Michael Lipman | 3 | 0 | 2026-11-17 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-07) |
| Unassigned | Michael Lipman | 9 | 0 | 2026-11-27 | call now (3 more call(s)) | calls short (window closes 2026-12-02) |
| Anchor Homes Construction | Ben Conte | 1 | 0 | 2026-11-17 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-09) |
| Arey Properties | Ben Conte | 1 | 0 | 2026-11-10 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-02) |
| Cornerstone Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-09) |
| Deluxeton Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-09) |
| Growth Homes | Ben Conte | 1 | 0 | 2026-11-17 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-09) |
| Heatherland Homes LLC | Ben Conte | 1 | 0 | 2026-11-18 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-10) |
| Loudermilk Homes | Ben Conte | 1 | 0 | 2026-11-18 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-10) |
| Park Street Homes | Ben Conte | 1 | 0 | 2026-11-24 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-16) |
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):
- **Michael Lipman**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Michael).
- **Ben Conte**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Ben).

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
No arm is scored yet: no builder has been allocated to the test (no `cadence-arms.csv` with an approved deal; allocation needs the owned-accounts cleanup, the loop size, and the Strategist's approval via Ryan).

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 0 | 0 | 0 | 0 calls logged on a working day; 83 emails but 0 calls logged this month; last call logged 2026-09-21 |
| Ben Conte | 0 | 0 | 0 | 0 calls logged on a working day; 100 emails but 0 calls logged this month; last call logged 2026-10-14 |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 250 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 8 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 8 of 11 Engaged builders have no outreach-attempted date, 8 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law
- Ben Conte: outreach-attempted date set on 324 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 2 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 14 of 23 Engaged builders have no outreach-attempted date, 14 have no Engaged date, 2 have nothing logged at all (X4, X5, X6). Names: Davis Homes, Widewaters, Glenwood Homes, Broadtail Homes, NHK Capital Partners, Invest 5S, Renovo, Fairland Frontier, The Beach Company, Equilibrium Advisory Partners, LLC, L&L Construction Group, Nova Casa, (no name; domain drwinvestorscapital.com), cmllcs.com
- Michael Lipman: 9 sent emails since 2026-11-09 are on company id 60790990962, which has no name in HubSpot (shown as Unassigned in the cadence table); 4 sent emails on 2026-11-24 and 1 on 2026-11-02 have no associated company at all (K1, E1).
- Ben Conte: 2 sent emails on 2026-11-18 and 2026-11-23 have no associated company (K1 rows named Unassigned); they count as touches but cannot count toward any builder.
- Michael Lipman: an incoming email on 2026-11-28 landed on Executive Construction Homes (company 53509263397, a Homebuilder) with Michael as the activity owner; it is not counted as a reply on the Scoreboard because that company has no outreach-attempted date (RWe vs E2).
- Cross-check: Ben has 23 Engaged builders (G1) but only 7 entered Engaged this month (G2d); the other 16 have no Engaged date on record (X4, X5 list 14 by name).

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 3 | 0 | 2 | 1 | 3 | 0 | 0 | 0 |
| Ben Conte | 5 | 8 | 10 | 22 | 0 | 1 | 0 | 0 |
(Monday to today: 2026-11-23 to 2026-11-29; previous Monday to Sunday: 2026-11-16 to 2026-11-22. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Michael Lipman has no outbound call logged since 2026-09-21.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Ben Conte has no outbound call logged since 2026-10-14.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- Reply-rate-by-touches (scoreboard_touches.py) and the Christopher Hubler row of the engagement emailed counts were not re-pulled on this Sunday run; the 2026-11-27 files stand (no new activity since).
- Engagement history (scoreboard-engagement.json) was refreshed incrementally: the 2026-11-27 chunks (to 2026-11-27) plus a new RWe/MWc chunk for 2026-11-28 to 2026-11-29 (3 replies, 0 meetings); EM.csv November counts re-checked (Ben 21, Michael 15, unchanged).

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-11-29/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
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
- **D7**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH')`
- **D8**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225589, COMPANY.name FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '2026-10-01'`
- **E1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status`
- **E1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status`
- **E2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY')`
- **E2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY')`
- **E3 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK')`
- **E3 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-09-28' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK')`
- **G1**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id`
- **G2**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-09-28' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id`
- **G2d**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-11-01' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id`
- **K1 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-09'`
- **K1 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-09'`
- **K2 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-09'`
- **K2 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-09'`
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
- **X7**: `SELECT name, hubspot_owner_id, lifecyclestage, sourcing_pipeline_outreach_attempted_date, engaged_date, notes_last_contacted FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND hubspot_owner_id IN ('81820750', '404745642') AND (sourcing_pipeline_outreach_attempted_date IS NULL OR notes_last_contacted IS NULL)  [run once per rep; JSON converted to TSV by hand; outreach date absent on every row]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
Row counts: every raw file's row count equals HubSpot's footer (grep -v '^#' | wc -l = footer + 1), except B2_ben and B5_ben/B5a_ben, which came back short when pulled on 2026-11-27 and are accepted only through the direct verification pulls V2_ben and V5_ben, re-run today for all 32 candidate new builders (both empty; positive control returned the two known companies). Pre-window sets (B2, B3, B5) were not re-copied by hand: their HubSpot totals were re-queried today (Ben 421 / 446 / 393, Michael 131 / 206+412 / 13) and equal the 2026-11-27 footers, so the 11-27 files were reused byte for byte. Per-day and per-week tables (E1, E2, C1, C2, M1, G2d) were transcribed from the tool output by script from typed values and checked against the day counts. Header lines of D3, D4, D5, D6, G2, G2d were normalised to the builder's expected names (data unchanged). Spot re-runs: Projects delivered to the Capital Team this month = 3 (COUNT query, matches D1 and the three rows in D3); Ben's sent emails 2026-11-23 to today = 18 (COUNT query, matches the Weekly view). Deals (LOI Issued) this month: D7 says 3 and the three D8 rows agree. New builders, cadence and activity tie to B1 to B5, K1, K2, E1, C1, M1. Nothing estimated; callbacks and texts shown as not logged. Layout matches the 2026-11-27 file section for section.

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
| 2026-11-09 | 19 | 0 | 19 | 2 | 3 | 2 | 3 | 1 | 0 |
| 2026-11-16 | 15 | 0 | 15 | 0 | 1 | 1 | 0 | 0 | 0 |
| 2026-11-23 | 33 | 0 | 33 | 3 | 2 | 1 | 3 | 0 | 0 |
| **8-week average** | 25.1 | 0.0 | 25.1 | 2.3 | 7.2 | 1.0 | 0.8 | 0.8 | 0.4 |
(Incoming emails on all companies, for scale, per week: 09-28: 37, 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45 (E3); only those on sourcing-flagged companies count as replies.)

**Ben Conte**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-28 | 10 | 0 | 10 | 0 | 18 | 3 | 1 | 3 | 3 |
| 2026-10-05 | 20 | 0 | 20 | 2 | 28 | 3 | 0 | 0 | 2 |
| 2026-10-12 | 27 | 2 | 29 | 0 | 30 | 1 | 0 | 0 | 0 |
| 2026-10-19 | 35 | 0 | 35 | 1 | 18 | 1 | 0 | 1 | 0 |
| 2026-10-26 | 36 | 0 | 36 | 5 | 14 | 2 | 1 | 4 | 3 |
| 2026-11-02 | 33 | 0 | 33 | 6 | 28 | 4 | 3 | 1 | 0 |
| 2026-11-09 | 21 | 0 | 21 | 5 | 12 | 3 | 3 | 0 | 0 |
| 2026-11-16 | 28 | 0 | 28 | 8 | 22 | 6 | 1 | 0 | 0 |
| 2026-11-23 | 18 | 0 | 18 | 5 | 10 | 0 | 0 | 0 | 1 |
| **8-week average** | 25.3 | 0.2 | 25.6 | 3.6 | 20.0 | 2.6 | 1.0 | 1.0 | 1.0 |
(Incoming emails on all companies, for scale, per week: 09-28: 39, 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 6 (D2).

_Generated 2026-11-29T06:19:36-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
