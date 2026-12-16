# Sourcing Scoreboard — 2026-12-15            (previous: 2026-12-14)

## Blocked / flagged
Loop follow-up calls and the status fields are the gaps (HubSpot pulls 2026-12-15 17:4x ET; Loop lateness from rough-state.json 16:25 UTC). Three biggest logging gaps: (1) Calls vs emails this month: Michael 10 calls vs 78 emails sent; Ben 29 calls vs 64 emails sent (Ben logged 0 calls on 2026-12-14, 11 on 2026-12-15; texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 15 of 17, Ben 19 of 31 (and 14 / 18 with no engaged_date; Ben 1 Engaged builder with nothing logged); the outreach date property is stale (latest 2026-08-06 Michael, 2026-11-04 Ben). (3) Late Loop steps: Michael Ascot Homes (Day 6 Email 2 5 bd, Day 8 call 3 bd), Caruso Homes and RiverWILD (Day 8 calls 3 bd; RiverWILD Day 5 call 6 bd), BUILD RALEIGH and America Intownhomes (Day 5 calls 2 bd); Ben NEW HOME INC LLC (Day 5 call 5 bd, Day 6 Email 2 4 bd, Day 8 call 2 bd) and TRIPLE A HOMES INC (Day 5 call 3 bd, Day 6 Email 2 2 bd). Not measurable: callbacks (callback_date and call_outcome do not exist on COMPANY; CB1 re-tried today); meeting outcome is blank for Michael; 4 Deals have no company link in D3/D4/D8. Decision for Ryan: none.

**Data gaps found by the pull (generated):**
- Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)

## Headline
Projects delivered to the Capital Team this month:  **4** (+0)  | target: not approved (Ryan has not set a monthly figure) | last month: 2
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered Capital Review 2026-12-01, now **HOLD**
  - TNGCommunities_CeresChattahoochee_ATL: owner Ben Conte, entered Capital Review 2026-12-09, now **Lost/Dead**
  - WickendenPartners_Facility_CLT: owner Michael Lipman, entered Capital Review 2026-12-11, now **New Submission**
  - HDI_VCI_KNX: owner Michael Lipman, entered Capital Review 2026-12-11, now **Capital Review**
  - 1 of these are dated the 1st of the month and are now Lost/Dead or HOLD: NovaCasa_BellaBrooke_RDU. Shown as HubSpot has them.
  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **1** | by rep: Michael 0, Ben 1, other owners 0 | last month: 3 (queries D7, D8)
    - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered LOI Issued 2026-12-01, now HOLD
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 4

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **4 of 121 Engaged**  (Project submissions this month: 5 Projects, 4 from a builder that had entered Engaged at some point; 121 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, submitted 2026-12-01, now HOLD; builder entered Engaged 2026-11-03, 2026-11-06
  - HDI_VCI_KNX: owner Michael Lipman, submitted 2026-12-11, now Capital Review; builder never entered Engaged (HubSpot has no Engaged date)
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-12-11, now New Submission; builder entered Engaged 2025-09-10
  - DalamarHomes_BorrowingBase: owner Ben Conte, submitted 2026-12-11, now New Submission; builder entered Engaged 2026-11-12
  - Kinger_Alderwood_CLT: owner Michael Lipman, submitted 2026-12-15, now New Submission; builder entered Engaged 2026-12-14
  Engaged right now by owner: Ben Conte 31, Unassigned 25, Ryan Stroker 24, Michael Lipman 17, Gavin OHara 8, Jeremy King 5, Christopher Hubler 4, Kyle Beyer 2, Justin Martina 2, Max Weaver 1, Trevor Barran 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 4 | 5 (+1) | 13 (+1) | not approved* | not approved* | not logged (Michael) | 6 | 3 |
| Ben Conte | 0 | 1 (+1) | 10 (+1) | not approved* | not approved* | not logged (Ben) | 16 | 2 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 3, Ben Conte 2. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-12-14.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-30 to 2026-12-15 (queries K1, K2).
- **Michael Lipman**: 58 builders touched in the window; 0 meet 6 touches + 3 calls; 10 have 6+ touches but fewer than 3 calls; 48 have fewer than 6 touches; **50 have no logged call at all** (last call logged by Michael: 2026-12-14).
- **Ben Conte**: 59 builders touched in the window; 0 meet 6 touches + 3 calls; 7 have 6+ touches but fewer than 3 calls; 52 have fewer than 6 touches; **41 have no logged call at all** (last call logged by Ben: 2026-12-15).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Build Raleigh LLC | Michael Lipman | 1 | 0 | 2026-12-07 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-29) |
| CMC Homes | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Exeter Building Company | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Giddens Homes | Michael Lipman | 1 | 0 | 2026-12-15 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-07) |
| Massengill Deisgn and Build | Michael Lipman | 1 | 0 | 2026-12-03 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-24) |
| Speight Built, Llc | Michael Lipman | 1 | 1 | 2026-12-14 | now (5 more touch(es), 2 call(s)) | touches short (window closes 2027-01-06) |
| TL Hardin | Michael Lipman | 1 | 0 | 2026-12-08 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-30) |
| Durham Building Co LLC | Michael Lipman | 2 | 1 | 2026-12-10 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-22) |
| Impression Homes (Charlotte NC) | Ben Conte | 2 | 1 | 2026-12-15 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-07) |
| JR Homes of Alabama LLC | Ben Conte | 2 | 1 | 2026-12-02 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-23) |
| Level Up Contracting | Ben Conte | 2 | 1 | 2026-12-10 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-04) |
| Precision Custom Homes | Ben Conte | 2 | 1 | 2026-12-03 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-24) |
| Axhoj Enterprises | Ben Conte | 3 | 1 | 2026-12-10 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-28) |
| Sandcastle Homes | Ben Conte | 3 | 0 | 2026-11-30 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-21) |
| Sangster Investments, LLC | Ben Conte | 3 | 2 | 2026-12-11 | now (3 more touch(es), 1 call(s)) | touches short (window closes 2027-01-04) |
| Scott Communities | Ben Conte | 3 | 0 | 2026-12-09 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-22) |
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):
- **Michael Lipman**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Michael).
- **Ben Conte**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Ben).

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
Loop arm = 6 touches in 15 business days, 2 to 3 business days apart, at least 3 logged calls. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned 2026-11-30); 51 builders matched to HubSpot, 23 row(s) not in HubSpot and left out.
| Arm | builders | touches | logged calls | replied | met | replied or met | Project submissions |
|---|---|---|---|---|---|---|---|
| Loop | 24 | 46 | 20 | 3 | 0 | 3 | 1 |
| Control | 27 | 39 | 16 | 2 | 0 | 2 | 0 |
Loop adherence: 0 of 24 loop builders have had 6 touches including 3 logged calls inside 15 business days; 24 of them are still inside their 15 business days.
Call exit condition (logged calls connect below 1 in 20): loop calls spoken 5 of 20 logged = 25.0%, above the exit line.
**Arm difference: too early to compare: loop 24, control 27 builders; needs 120 in each arm.** Counts only; nothing is concluded from them.

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 5 | 9 | 0 | none |
| Ben Conte | 0 | 3 | 2 | 0 calls logged on a working day |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 185 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 15 of 17 Engaged builders have no outreach-attempted date, 14 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Zenodro Homes, Roots Real Estate, Option One, River North Real Estate Partners, Viera Builders, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law, Exeter Building Company, Celestial Fund
- Ben Conte: outreach-attempted date set on 294 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 19 of 31 Engaged builders have no outreach-attempted date, 18 have no Engaged date, 1 have nothing logged at all (X4, X5, X6). Names: Mandrake Capital Partners, LLC, RCM, Precision Custom Homes, MMG Real Estate Advisors, Davis Homes, JR Homes of Alabama LLC, Sangster Investments, LLC, Skyline Homes, Widewaters, Your Business, Broadtail Homes, The Beach Company, Centennial Homes, Equilibrium Advisory Partners, LLC, ARK Homes, (no name), cmllcs.com, Axhoj Enterprises, Level Up Contracting
- Overdue 2+ business days, 2026-12-15: Michael Lipman: Ascot Homes: Day 6 Email 2 5 bd late, Day 8 follow-up call 3 bd late
- Overdue 2+ business days, 2026-12-15: Michael Lipman: BUILD RALEIGH, LLC: Day 5 follow-up call 2 bd late
- Overdue 2+ business days, 2026-12-15: Michael Lipman: Caruso Homes: Day 8 follow-up call 3 bd late
- Overdue 2+ business days, 2026-12-15: Michael Lipman: RiverWILD: Day 5 follow-up call 6 bd late, Day 8 follow-up call 3 bd late
- Overdue 2+ business days, 2026-12-15: Michael Lipman: America Intownhomes: Day 5 follow-up call 2 bd late
- Overdue 2+ business days, 2026-12-15: Ben Conte: TRIPLE A HOMES INC: Day 5 follow-up call 3 bd late, Day 6 Email 2 2 bd late
- Overdue 2+ business days, 2026-12-15: Ben Conte: NEW HOME INC LLC: Day 5 follow-up call 5 bd late, Day 6 Email 2 4 bd late, Day 8 follow-up call 2 bd late
- Overdue 2+ business days, 2026-12-15: Ben Conte: TruForge Homes: Day 5 follow-up call was 2 bd late, now done (logged 2026-12-15)
- Engaged with no outreach-attempted date, 2026-12-15: Michael Lipman 15 (new: Exeter Building Company, Celestial Fund), Ben Conte 19; Ben: Broadtail Homes has nothing logged

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 5 | 3 | not logged (Michael) | 4 | 3 | 2 | 1 | 2 |
| Ben Conte | 1 | 5 | not logged (Ben) | 16 | 2 | 6 | 0 | 1 |
(Monday to today: 2026-12-14 to 2026-12-15; previous Monday to Sunday: 2026-12-07 to 2026-12-13. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Michael).
- Calls: Michael Lipman has no outbound call logged since 2026-12-14.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Ben).
- Calls: Ben Conte has no outbound call logged since 2026-12-15.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Completed (COMPLETED), Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- CB1 callbacks: callback_date / call_outcome not on COMPANY (error re-confirmed 2026-12-15)
- ARM-M and ARM-D empty for the 56 arm ids: no meetings or New Submissions yet

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-12-15/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
- **B1 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name [tail from 2026-12-03 re-pulled 2026-12-04; ids already in the set keep their earlier minimum] [tail from 2026-12-04 re-pulled 2026-12-09; ids already in the set keep their earlier minimum] [tail from 2026-12-08 re-pulled 2026-12-11; ids already in the set keep their earlier minimum] [2026-12-11 refresh: tail from 2026-12-08 re-pulled; ids already in set keep earlier minimum]`
- **B1 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name [tail from 2026-12-03 re-pulled 2026-12-04; ids already in the set keep their earlier minimum] [tail from 2026-12-04 re-pulled 2026-12-09; ids already in the set keep their earlier minimum] [tail from 2026-12-08 re-pulled 2026-12-11; ids already in the set keep their earlier minimum] [2026-12-11 refresh: tail from 2026-12-08 re-pulled; ids already in set keep earlier minimum]`
- **B2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2025-09-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3a (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2025-09-01' AND hs_timestamp < '2026-02-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3b (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-02-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3c (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3c (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B3d (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17682205445','21136307526','31385767760','56848781414','39089917510','53545187162') GROUP BY COMPANY.hs_object_id, COMPANY.name  [supplementary pre-window rows, pulled 2026-12-02 for the window companies absent from B2/B3]`
- **B4 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name [tail from 2026-12-03 re-pulled 2026-12-04; ids already in the set keep their earlier minimum] [tail from 2026-12-08 re-pulled 2026-12-11; ids already in the set keep their earlier minimum] [2026-12-11 refresh: tail from 2026-12-08 re-pulled; ids already in set keep earlier minimum]`
- **B4 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name [tail from 2026-12-03 re-pulled 2026-12-04; ids already in the set keep their earlier minimum] [tail from 2026-12-08 re-pulled 2026-12-11; ids already in the set keep their earlier minimum] [2026-12-11 refresh: tail from 2026-12-08 re-pulled; ids already in set keep earlier minimum]`
- **B5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5a (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-01-01' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5b (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-01-01' AND hs_timestamp < '2026-09-28' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5c (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5c (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-09-28' AND hs_timestamp < '2026-10-05' GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **B5d (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17682205445','21136307526','31385767760','56848781414')  GROUP BY COMPANY.hs_object_id, COMPANY.name  [supplementary pre-window rows, pulled 2026-12-02]`
- **C1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **C1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-11-30' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **C2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [week 2026-11-30 re-pulled 2026-12-04] [rows from 2026-12-07 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **C2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-30' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [week 2026-11-30 re-pulled 2026-12-04] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **C3 (Ben Conte)**: `C3 ben [pulled 2026-12-15 15:5x ET refresh]`
- **C3 (Michael Lipman)**: `C3 mike [pulled 2026-12-15 15:5x ET refresh]`
- **D1**: `D1 [pulled 2026-12-14]`
- **D2**: `D2 [pulled 2026-12-14]`
- **D3**: `D3 [pulled 2026-12-14]`
- **D4**: `D4 [pulled 2026-12-14]`
- **D5**: `D5 WSTART=2026-10-19 [pulled 2026-12-14]`
- **D6**: `D6 WSTART=2026-10-19 [pulled 2026-12-14]`
- **D7**: `D7 [pulled 2026-12-14]`
- **D8**: `D8 [pulled 2026-12-14]`
- **E1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **E1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **E2 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY') [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-03 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **E2 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL GROUP BY DATE_TRUNC(hs_timestamp, 'DAY') [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-03 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **E3 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK') [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [week 2026-11-30 re-pulled 2026-12-04] [rows from 2026-12-07 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **E3 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK') [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [week 2026-11-30 re-pulled 2026-12-04] [rows from 2026-12-07 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **G1**: `G1 [pulled 2026-12-14]`
- **G2**: `G2 WSTART=2026-10-19 [pulled 2026-12-14]`
- **G2d**: `SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '2026-11-01' AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'DAY'), hubspot_owner_id [rows before 2026-10-05 dropped; rows from 2026-11-30 re-pulled 2026-12-02] [rows from 2026-11-30 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [rows from 2026-12-04 re-pulled 2026-12-11] [rows from 2026-12-01 re-pulled 2026-12-11 refresh]`
- **K1 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled]`
- **K1 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled]`
- **K2 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16' [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled]`
- **K2 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16' [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled]`
- **M1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **M1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696','62640898333') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696','62640898333') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `X1 [pulled 2026-12-15 15:5x ET refresh]`
- **X2**: `X2 [pulled 2026-12-15 15:5x ET refresh]`
- **X3**: `X3 [pulled 2026-12-15 15:5x ET refresh]`
- **X4**: `X4 [pulled 2026-12-15 15:5x ET refresh]`
- **X5**: `X5 [pulled 2026-12-15 15:5x ET refresh]`
- **X6**: `X6 [pulled 2026-12-15 15:5x ET refresh]`
- **X7**: `X7 (per rep, name/owner/engaged_date/notes_last_contacted) [pulled 2026-12-11 4th refresh]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
Mid-day refresh 2026-12-15 (build 11:30 ET): tails re-pulled live from 2026-12-10 (E/C/M/K), 2026-12-07 (weekly, G2, D5/D6), D1-D8, G1, X1-X7, C3, ARM-E/C/R/M/D (56 ids, diffed against cadence-arms.csv and rough-state slots: all covered; 'removed' slots excluded), B1/B4 for Ben in full (86 and 18 rows, footers match; Michael B1 77/B4 8 footers unchanged). Ben's 43 candidate new-builder ids are all covered by V2/V5 (empty). Spot re-checks: Michael emails 12-14: E1 9 = 9 distinct K1 activity ids, Ben calls 12-15 = 6 = K2 rows 6; D2 December 4 = 4 distinct deals in D4. Engagement: RWh/MWf re-pulled to run date+1, EM Ben Dec 27, Michael 28. Layout unchanged; no number estimated. Raw header/footer tags added to every changed file. | 13:10 ET refresh: tails from 2026-12-12 re-pulled live for E1/E2/E3/C1/C2/M1/K1/K2 (both reps), D1-D8, G1, G2, G2d, X1-X6, C3 re-read; changes vs 11:30: D2 December 4 to 5, G1 Ben Engaged 32 to 31, Ben sent emails 12-15 7 to 8, Michael incoming emails week 12-14 6 to 11. B1/B4 LIMIT 1 footers unchanged (86/77/18/8) and file rows = footer+1. ARM-* and X7 not re-pulled this refresh (carried from 11:30). Spot re-run: D2 Dec count and Ben's 12-15 sent emails agree with the screen. | 15:5x ET refresh: tails from 2026-12-11 re-pulled live for E1/E2/E3/C1/C2/M1/K1/K2/C3 (both reps), D1-D8, G1, G2, G2d, X1-X7 and ARM-E/C/R/M/D (56 ids, diffed against cadence-arms.csv and rough-state slots: all covered). B1/B4 LIMIT 1 footers moved (Ben B1 86 to 88, B4 18 to 20; Michael B1 77 to 78, B4 8): B1/B4 re-pulled in full for both reps; added giddens homes to B1_mike and hopper communities to B4_ben (Hopper already in Ben's pre-window set B3). Giddens Homes (new Michael builder, first email 2026-12-15) verified by V2_mike/V5_mike (empty). Ben V2/V5 unchanged (44 ids, no new candidate). Spot checks: D2 December 5 = 5 distinct deals in D4 (HDI_VCI_KNX and DalamarHomes counted by aggregate only); Ben sent emails 2026-12-15 E1 10 = 10 distinct K1 activity ids dated 12-15 (Robuck x2, Harpeth, Cross, Skyline, Roots, Bridgetower, Sylvan, Avenue One, Veer, TruForge, Impression minus shared ids). Changes since 13:4x: Ben calls 12-15 6 to 11, emails 8 to 10; Michael emails 12-15 3; D2 Dec 4 to 5 (Kinger_Alderwood_CLT), X4 Michael 14 to 15, ARM-E 51 to 52, ARM-C 32 to 36, ARM-R 16, ARM-D 1. CB1 not on record. Layout unchanged; nothing estimated. | 17:2x ET refresh: tails from 2026-12-12 re-pulled live for E1/E2/C1/K1/K2 (both reps), D1-D8, G1, G2, G2d, X1-X6; ARM-E/C/R tails from 2026-12-14 re-pulled (56 ids, diffed against cadence-arms.csv and rough-state slots rewritten 17:25 ET: all covered; ARM-E gained Hopper 12-15 and one Kinger email). B1/B4 full re-pull for Michael B1 (78), Ben B1 (88), Michael B4 (8): identical to files, no new candidate builders (LIMIT 1 footers count differently from the id+name grouping, so full pulls were used). X7, M1, E3, C2, C3, ARM-M/D not re-pulled this refresh (carried from 15:5x). Spot checks: Michael sent emails 12-15 E1 6 = 6 distinct K1 activity ids; D2 December 5 = 5 distinct deals in D4. Changes since 15:5x: Michael emails 12-15 3 to 6, Michael calls 12-15 0 to 1. CB1 not on record. Nothing estimated. | 17:4x ET refresh (build ~17:50 ET): tails from 2026-12-11 re-pulled live for E1/E2/C1/K1/K2/M1 (both reps), E3/C2 from week 12-07, D1-D8, G1, G2, G2d, X1-X7, C3, ARM-E/C/R/M/D in full (56 ids, rebuilt from the id list in the 12-15 ARM-E query; all covered by cadence-arms.csv and rough-state), B1/B4 in full for both reps (78/88/8/20 rows; no new candidate id vs the files, so V2/V5 unchanged), engagement RWh/MWf re-pulled to 12-16 (27/3 rows, as in files). Changes vs 15:5x/17:2x: Ben sent emails 12-15 11 to 12, Ben incoming-email count 12-15 6 to 4, Michael's 12-15 Giddens Homes call (123782019653) and Ben's Hopper email (123692325028) no longer appear in HubSpot (removed from K2_mike/K1_ben; Michael C1 still counts 1 outbound call 12-15 with no company link). Spot check: Ben E1 12-15 12 vs K1_ben 12-15 distinct activity ids; D2 Dec 5 = 5 distinct deals in D4. CB1 not on record. Nothing estimated.

## Trailing 8 weeks
Baseline for the Strategist. Same definitions, per rep per week (Monday to Sunday; last row is this week to date). Window starts 2026-10-19.

**Michael Lipman**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-19 | 31 | 0 | 31 | 4 | 14 | 0 | 0 | 1 | 0 |
| 2026-10-26 | 34 | 0 | 34 | 4 | 17 | 2 | 0 | 3 | 1 |
| 2026-11-02 | 16 | 0 | 16 | 0 | 10 | 0 | 0 | 0 | 0 |
| 2026-11-09 | 19 | 0 | 19 | 2 | 3 | 2 | 3 | 1 | 0 |
| 2026-11-16 | 15 | 0 | 15 | 0 | 1 | 1 | 0 | 0 | 0 |
| 2026-11-23 | 33 | 0 | 33 | 3 | 2 | 1 | 3 | 0 | 0 |
| 2026-11-30 | 38 | 1 | 39 | 5 | 6 | 2 | 2 | 0 | 0 |
| 2026-12-07 | 31 | 3 | 34 | 3 | 4 | 3 | 2 | 2 | 2 |
| 2026-12-14 (to date) | 15 | 6 | 21 | 5 | not logged (Michael) | 0 | 3 | 1 | 0 |
| **8-week average** | 27.1 | 0.5 | 27.6 | 2.6 | 7.1 | 1.4 | 1.2 | 0.9 | 0.4 |
(Incoming emails on all companies, for scale, per week: 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45, 11-30: 71, 12-07: 47, 12-14: 13 (E3); only those on sourcing-flagged companies count as replies.)

**Ben Conte**
| week of | emails sent | calls out | touches | new builders | replies | meetings | Engaged | Project submissions | Capital Review |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-19 | 35 | 0 | 35 | 1 | 18 | 1 | 0 | 1 | 0 |
| 2026-10-26 | 36 | 0 | 36 | 5 | 14 | 2 | 1 | 4 | 3 |
| 2026-11-02 | 33 | 0 | 33 | 6 | 28 | 4 | 3 | 1 | 0 |
| 2026-11-09 | 21 | 0 | 21 | 5 | 12 | 3 | 3 | 0 | 0 |
| 2026-11-16 | 28 | 0 | 28 | 8 | 22 | 6 | 1 | 0 | 0 |
| 2026-11-23 | 18 | 0 | 18 | 5 | 10 | 0 | 1 | 0 | 1 |
| 2026-11-30 | 43 | 7 | 50 | 6 | 16 | 1 | 8 | 1 | 1 |
| 2026-12-07 | 18 | 11 | 29 | 5 | 16 | 6 | 6 | 1 | 1 |
| 2026-12-14 (to date) | 15 | 11 | 26 | 1 | not logged (Ben) | 5 | 2 | 0 | 0 |
| **8-week average** | 29.0 | 2.2 | 31.2 | 5.1 | 17.0 | 2.9 | 2.9 | 1.0 | 0.8 |
(Incoming emails on all companies, for scale, per week: 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25, 11-30: 58, 12-07: 31, 12-14: 24 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 4 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 5, 2026-12: 5 (D2).

_Generated 2026-12-15T17:45:00-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
