# Sourcing Scoreboard — 2026-12-01            (previous: 2026-11-30)

## Blocked / flagged
Projects to Capital Review: 0 so far in December (month-to-date is one day); November closed at 3 (D1), 6 Project submissions in November (D2; Michael 5, Ben 1) and 3 Deals at LOI Issued (D7). Three biggest logging gaps. (1) Calls: 0 outbound calls logged in the trailing 8 weeks for Michael and 0 this month for Ben (C1; last logged call Michael 2026-09-21, Ben 2026-10-14), so the cadence rule of at least 3 calls in 15 business days cannot be met or measured; the Day-1 call for all 13 first-focus builders in HubSpot is not logged (1 day late). (2) Engaged builders with no outreach-attempted date: Michael 8 of 12, Ben 15 of 24 (X4); engaged_date is also empty for the same (X5). (3) Outreach date set with nothing logged on the company: Michael 8, Ben 2 (X1); Engaged with nothing logged: Ben 2 (X6); Michael's latest outreach-attempted date is 2026-08-06 and Ben's 2026-11-04 (X3), so the property is not being kept up. Unmeasurable: texts (no object), meeting outcome (blank), callbacks (properties callback_date and call_outcome do not exist), cadence_arm company property does not exist so arms are read from cadence-arms.csv; 6 of the 19 first-focus builders are not in HubSpot so their touches cannot be logged. No decision for Ryan.

**Data gaps found by the pull (generated):**
- Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)

## Headline
Projects delivered to the Capital Team this month:  **0** (-3)  | target: not approved (Ryan has not set a monthly figure) | last month: 3
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **0** | by rep: Michael 0, Ben 0, other owners 0 | last month: 3 (queries D7, D8)
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3, 2026-12: 0

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **0 of 83 Engaged**  (Project submissions this month: 0 Projects, 0 from a builder that had entered Engaged at some point; 83 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  Engaged right now by owner: Ben Conte 24, Ryan Stroker 19, Michael Lipman 12, Unassigned 9, Christopher Hubler 5, Jeremy King 5, Gavin OHara 4, Kyle Beyer 2, Trevor Barran 1, Justin Martina 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 0 (+0) | 0 (-5) | not approved* | not approved* | 0 | 0 | 0 |
| Ben Conte | 2 | 2 (+2) | 0 (-24) | not approved* | not approved* | 1 | 0 | 0 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 0, Ben Conte 0. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-11-30.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-16 to 2026-12-01 (queries K1, K2).
- **Michael Lipman**: 0 builders touched in the window; 0 meet 6 touches + 3 calls; 0 have 6+ touches but fewer than 3 calls; 0 have fewer than 6 touches; **0 have no logged call at all** (last call logged by Michael: 2026-09-21).
- **Ben Conte**: 0 builders touched in the window; 0 meet 6 touches + 3 calls; 0 have 6+ touches but fewer than 3 calls; 0 have fewer than 6 touches; **0 have no logged call at all** (last call logged by Ben: 2026-10-14).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
(no new builder first touched inside the cadence window)
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):
- **Michael Lipman**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Michael).
- **Ben Conte**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Ben).

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
Loop arm = 6 touches in 15 business days, 2 to 3 business days apart, at least 3 logged calls. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned 2026-11-30); 13 builders matched to HubSpot, 6 row(s) not in HubSpot and left out.
| Arm | builders | touches | logged calls | replied | met | replied or met | Project submissions |
|---|---|---|---|---|---|---|---|
| Loop | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| Control | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
Loop adherence: 0 of 7 loop builders have had 6 touches including 3 logged calls inside 15 business days; 7 of them are still inside their 15 business days.
Call exit condition (logged calls connect below 1 in 20): too few logged calls to read (0; the flag needs 20).
**Arm difference: too early to compare: loop 7, control 6 builders; needs 120 in each arm.** Counts only; nothing is concluded from them.

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 0 | 6 | 0 | 0 calls logged on a working day |
| Ben Conte | 0 | 12 | 1 | 0 calls logged on a working day |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 250 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 8 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 8 of 12 Engaged builders have no outreach-attempted date, 8 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Roots Real Estate, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law
- Ben Conte: outreach-attempted date set on 324 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 2 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 15 of 24 Engaged builders have no outreach-attempted date, 15 have no Engaged date, 2 have nothing logged at all (X4, X5, X6). Names: Davis Homes, Widewaters, Your Business (gladstonecapitalconsulting.com), Glenwood Homes, Broadtail Homes, NHK Capital Partners, Invest 5S, Renovo, Fairland Frontier, The Beach Company, Equilibrium Advisory Partners, LLC, L&L Construction Group, Nova Casa, (no name; domain drwinvestorscapital.com), cmllcs.com

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 3 | 0 | 2 | not logged (Michael) | 3 | 0 | 0 |
| Ben Conte | 2 | 5 | 5 | 10 | not logged (Ben) | 1 | 0 | 0 |
(Monday to today: 2026-11-30 to 2026-12-01; previous Monday to Sunday: 2026-11-23 to 2026-11-29. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Michael Lipman has no outbound call logged since 2026-09-21.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: 0.
- Calls: Ben Conte has no outbound call logged since 2026-10-14.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- Callbacks: company properties callback_date and call_outcome do not exist in HubSpot; callbacks cannot be counted (CB1 saved as error).
- ARM-prop: company property cadence_arm does not exist (HubSpot rejected the query); arms come from runs/2026-12-01/cadence-arms.csv.
- Rough follow-up (ARM-E sent emails any owner, ARM-C outbound calls, since 2026-11-30; 13 builders with a HubSpot id): NONE logged by either rep. Day-1 call due 2026-11-30 is 1 day late for all 13: Ben Conte / NEW HOME INC LLC (loop): not logged; Ben Conte / Stoneworks (control): not logged; Ben Conte / Precision Custom Homes & Renovations (control): not logged; Ben Conte / Hopper Communities (loop): not logged; Ben Conte / Concept 8 Llc (control): not logged; Ben Conte / Triple A Homes Inc (loop): not logged; Ben Conte / Niblock Homes (loop): not logged; Mike Lipman / Ascot Homes (loop): not logged; Mike Lipman / Massengill Design-Build (control): not logged; Mike Lipman / Caruso Homes (loop): not logged; Mike Lipman / Baker Residential (control): not logged; Mike Lipman / RiverWILD (loop): not logged; Mike Lipman / PresPro Homes & Neighborhoods (control): not logged. 1 day late is not a flag; day-3 email is due 2026-12-02 and goes to flags if still unlogged on 2026-12-04 (2 days late). Not in HubSpot: touches cannot be logged: Ben Conte: JR Homes (loop), Designer Construction (control) | Mike Lipman: Weaver Homes (control), Rock Service Station LLC (loop), Durham Building Co LLC (control), Build Raleigh LLC (loop).
- Mike's Engaged-with-no-outreach-date count is 8 (X4) but the name list (X7) returns 9 Engaged companies with an outreach date or a last-contacted date missing; one name cannot be placed (the X7 JSON omits the outreach date).

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-12-01/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
- **B1 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B1 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3a (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-02-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3b (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-02-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3c (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3c (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B4 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B4 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5a (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-01-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5b (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-01-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5c (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5c (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **C1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **C1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **C2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **C2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **C3 (Ben Conte)**: `SELECT hs_timestamp, hs_call_direction, hs_call_disposition, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' ORDER BY hs_timestamp DESC LIMIT 3`
- **C3 (Michael Lipman)**: `SELECT hs_timestamp, hs_call_direction, hs_call_disposition, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' ORDER BY hs_timestamp DESC LIMIT 3`
- **D1**: `SELECT DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH')`
- **D2**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH')`
- **D3**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1322133851, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-11-01'`
- **D4**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage, COMPANY.hs_v2_date_entered_salesqualifiedlead FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-12-01'`
- **D5**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-10-05' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id`
- **D6**: `SELECT DATE_TRUNC(hs_v2_date_entered_1322133851, 'WEEK'), hubspot_owner_id, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-10-05' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_1322133851, 'WEEK'), hubspot_owner_id`
- **D7**: `SELECT DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH'), COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '2026-01-01' GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH')`
- **D8**: `SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225589, COMPANY.name FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '2026-11-01'`
- **E1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical] [rows from 2026-11-30 re-pulled 2026-12-01]`
- **E1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical] [rows from 2026-11-30 re-pulled 2026-12-01]`
- **E2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY') [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical] [rows from 2026-11-30 re-pulled 2026-12-01]`
- **E2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY') [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **E3 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK') [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **E3 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK') [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **G1**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id`
- **G2**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-10-05' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id`
- **G2d**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-11-01' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id`
- **K1 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-11-16 of the 2026-11-29 pull, unchanged; 2026-11-26 onward re-pulled; unique emails checked against COUNT(*) = 46] [rows from 2026-11-30 re-pulled 2026-12-01; earlier rows from the 2026-11-30 pull]`
- **K1 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-11-16 of the 2026-11-29 pull, unchanged; 2026-11-26 onward re-pulled; unique emails checked against COUNT(*) = 48] [rows from 2026-11-30 re-pulled 2026-12-01; earlier rows from the 2026-11-30 pull]`
- **K2 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16'`
- **K2 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16'`
- **M1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical] [rows from 2026-11-30 re-pulled 2026-12-01]`
- **M1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows before 2026-10-05 dropped; rows from 2026-11-23 re-pulled 2026-11-30 and identical]`
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31441044760','31544989261','35376042924','36311530405','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31441044760','31544989261','35376042924','36311530405','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND notes_last_contacted IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X2**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X3**: `SELECT hubspot_owner_id, MAX(sourcing_pipeline_outreach_attempted_date) FROM COMPANY WHERE hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X4**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND sourcing_pipeline_outreach_attempted_date IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X5**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND engaged_date IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X6**: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND notes_last_contacted IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id`
- **X7**: `SELECT name, hubspot_owner_id, engaged_date, notes_last_contacted FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND hubspot_owner_id IN ('81820750', '404745642') AND (sourcing_pipeline_outreach_attempted_date IS NULL OR notes_last_contacted IS NULL) [row-level JSON typed to TSV]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
Re-ran: Capital Review by month (D1) twice in the session, November 3 and December 0, ties to D3's 4 rows (3 deals, one on two companies); Ben's 11-30 sent emails 12 (E1) equals the 12 unique companies in B1/K1 (18 rows, fan-out), Michael 6 (E1) vs K1 10 rows on 6 companies. ARM pulls: positive control on a Rough-adjacent id (Sandcastle Homes 53545187162, not an arm builder) returned its 3 emails, so the IN filter works and the empty ARM-E/C/R/M/D results for the 13 arm ids are real. Ben's new-builder candidates (34 ids) re-verified empty in V2 and V5 (pre 2026-10-05). Window start unchanged from 2026-11-30 (2026-10-05) so pre-window sets B2/B3/B5 were copied unchanged; 11-30 rows of E1, E2, M1, K1, B1, G2 and G2d were re-pulled today because the 11-30 file was pulled before the day's work. Not re-run: C1 for Michael before 11-30, K2 before 11-30 (copied). D4 (this month's submissions) is empty by the queries file's month-start rule. Layout matches the previous file.

## Trailing 8 weeks
Baseline for the Strategist. Same definitions, per rep per week (Monday to Sunday; last row is this week to date). Window starts 2026-10-05.

**Michael Lipman**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-05 | 37 | 0 | 37 | 4 | 6 | 1 | 1 | 1 | 1 |
| 2026-10-12 | 19 | 0 | 19 | 2 | 5 | 1 | 0 | 0 | 1 |
| 2026-10-19 | 31 | 0 | 31 | 4 | 14 | 0 | 0 | 1 | 0 |
| 2026-10-26 | 34 | 0 | 34 | 4 | 17 | 2 | 0 | 4 | 2 |
| 2026-11-02 | 16 | 0 | 16 | 0 | 10 | 0 | 0 | 0 | 0 |
| 2026-11-09 | 19 | 0 | 19 | 2 | 3 | 2 | 3 | 1 | 0 |
| 2026-11-16 | 15 | 0 | 15 | 0 | 1 | 1 | 0 | 0 | 0 |
| 2026-11-23 | 33 | 0 | 33 | 3 | 2 | 1 | 3 | 0 | 0 |
| 2026-11-30 (to date) | 6 | 0 | 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| **8-week average** | 25.5 | 0.0 | 25.5 | 2.4 | 7.2 | 1.0 | 0.9 | 0.9 | 0.5 |
(Incoming emails on all companies, for scale, per week: 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45, 11-30: 0 (E3); only those on sourcing-flagged companies count as replies.)

**Ben Conte**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-05 | 20 | 0 | 20 | 2 | 28 | 3 | 0 | 0 | 2 |
| 2026-10-12 | 27 | 2 | 29 | 0 | 30 | 1 | 0 | 0 | 0 |
| 2026-10-19 | 35 | 0 | 35 | 1 | 18 | 1 | 0 | 1 | 0 |
| 2026-10-26 | 36 | 0 | 36 | 5 | 14 | 2 | 1 | 4 | 3 |
| 2026-11-02 | 33 | 0 | 33 | 6 | 28 | 4 | 3 | 1 | 0 |
| 2026-11-09 | 21 | 0 | 21 | 5 | 12 | 3 | 3 | 0 | 0 |
| 2026-11-16 | 28 | 0 | 28 | 8 | 22 | 6 | 1 | 0 | 0 |
| 2026-11-23 | 18 | 0 | 18 | 5 | 10 | 0 | 1 | 0 | 1 |
| 2026-11-30 (to date) | 12 | 0 | 12 | 2 | 5 | 2 | 0 | 0 | 0 |
| **8-week average** | 27.2 | 0.2 | 27.5 | 4.0 | 20.2 | 2.5 | 1.1 | 0.8 | 0.8 |
(Incoming emails on all companies, for scale, per week: 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25, 11-30: 0 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 3, 2026-12: 0 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 6, 2026-12: 0 (D2).

_Generated 2026-12-01T06:06:18-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
