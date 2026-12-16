# Sourcing Scoreboard — 2026-12-16            (previous: 2026-12-15)

## Blocked / flagged
Loop follow-up calls and the status fields are the gaps (HubSpot pulls refreshed 2026-12-16 about 13:35 ET; Loop lateness from runs/2026-12-16/priorities.md, rough-state.json). Three biggest logging gaps: (1) Calls vs emails this month: Michael 11 calls vs 82 emails sent; Ben 33 calls vs 69 emails sent (Ben logged 11 calls on 2026-12-15, 0 on 2026-12-14 and 4 so far on 2026-12-16; Michael 1 call on 12-15; texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 15 of 17, Ben 19 of 31 (14 and 18 with no engaged_date; Ben: Broadtail Homes has nothing logged); the outreach date property is stale (latest 2026-08-06 Michael, 2026-11-04 Ben). (3) Late Loop steps (2+ business days, a missing log counts as not done): Michael RiverWILD 7 bd, Ascot Homes 6, Caruso Homes 4, BUILD RALEIGH 3, America Intownhomes 3, South Creek Construction 2; Ben NEW HOME INC LLC 6, TRIPLE A HOMES INC 4 (as of the 05:58 ET Loop state; Ben has since logged 2 calls on Triple A Homes on 12-16, not yet reflected in the Loop state). Not measurable: callbacks (callback_date and call_outcome do not exist on COMPANY; CB1 re-tried today); meeting outcome is blank for Michael; deals with no company link are in the D1/D2 counts but not in D3/D4/D8 rows (DalamarHomes_BorrowingBase; HDI_VCI_KNX has company Home Development Inc. and now shows in D3/D4). Decision for Ryan: none.

**Data gaps found by the pull (generated):**
- Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)

## Headline
Projects delivered to the Capital Team this month:  **4** (+0)  | target: not approved (Ryan has not set a monthly figure) | last month: 2
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered Capital Review 2026-12-01, now **HOLD**
  - TNGCommunities_CeresChattahoochee_ATL: owner Ben Conte, entered Capital Review 2026-12-09, now **Lost/Dead**
  - WickendenPartners_Facility_CLT: owner Michael Lipman, entered Capital Review 2026-12-11, now **New Submission**
  - HDI_VCI_KNX: owner Michael Lipman, entered Capital Review 2026-12-11, now **New Submission**
  - 1 of these are dated the 1st of the month and are now Lost/Dead or HOLD: NovaCasa_BellaBrooke_RDU. Shown as HubSpot has them.
  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **1** | by rep: Michael 0, Ben 1, other owners 0 | last month: 3 (queries D7, D8)
    - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered LOI Issued 2026-12-01, now HOLD
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 4

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **4 of 121 Engaged**  (Project submissions this month: 5 Projects, 4 from a builder that had entered Engaged at some point; 121 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, submitted 2026-12-01, now HOLD; builder entered Engaged 2026-11-03, 2026-11-06
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-12-11, now New Submission; builder entered Engaged 2025-09-10
  - DalamarHomes_BorrowingBase: owner Ben Conte, submitted 2026-12-11, now New Submission; builder entered Engaged 2026-11-12
  - Kinger_Alderwood_CLT: owner Michael Lipman, submitted 2026-12-15, now New Submission; builder entered Engaged 2026-12-14
  - HDI_VCI_KNX: owner Michael Lipman, submitted 2026-12-16, now New Submission; builder never entered Engaged (HubSpot has no Engaged date)
  Engaged right now by owner: Ben Conte 31, Unassigned 25, Ryan Stroker 24, Michael Lipman 17, Gavin OHara 8, Jeremy King 5, Christopher Hubler 4, Kyle Beyer 2, Justin Martina 2, Max Weaver 1, Trevor Barran 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 2 | 7 (+2) | 15 (+2) | not approved* | not approved* | not logged (Michael) | 6 | 3 |
| Ben Conte | 1 | 3 (+2) | 12 (+2) | not approved* | not approved* | not logged (Ben) | 16 | 2 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 3, Ben Conte 2. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-12-15.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-30 to 2026-12-16 (queries K1, K2).
- **Michael Lipman**: 63 builders touched in the window; 0 meet 6 touches + 3 calls; 10 have 6+ touches but fewer than 3 calls; 53 have fewer than 6 touches; **53 have no logged call at all** (last call logged by Michael: 2026-12-16).
- **Ben Conte**: 61 builders touched in the window; 1 meet 6 touches + 3 calls; 8 have 6+ touches but fewer than 3 calls; 52 have fewer than 6 touches; **41 have no logged call at all** (last call logged by Ben: 2026-12-16).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Build Raleigh LLC | Michael Lipman | 1 | 0 | 2026-12-07 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-29) |
| CMC Homes | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Exeter Building Company | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Massengill Deisgn and Build | Michael Lipman | 1 | 0 | 2026-12-03 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-24) |
| South Creek Construction | Michael Lipman | 1 | 0 | 2026-12-16 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-08) |
| Speight Built, Llc | Michael Lipman | 1 | 1 | 2026-12-14 | now (5 more touch(es), 2 call(s)) | touches short (window closes 2027-01-06) |
| TL Hardin | Michael Lipman | 1 | 0 | 2026-12-08 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-30) |
| The Cape Companies | Michael Lipman | 1 | 0 | 2026-12-15 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-07) |
| Impression Homes (Charlotte NC) | Ben Conte | 2 | 1 | 2026-12-15 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-07) |
| JR Homes of Alabama LLC | Ben Conte | 2 | 1 | 2026-12-02 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-23) |
| Level Up Contracting | Ben Conte | 2 | 1 | 2026-12-10 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-04) |
| Mangum Design-Build | Ben Conte | 2 | 1 | 2026-12-16 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-08) |
| Precision Custom Homes | Ben Conte | 2 | 1 | 2026-12-03 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-24) |
| RALEIGH CUSTOM HOMES INC | Ben Conte | 2 | 1 | 2026-12-16 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-08) |
| Axhoj Enterprises | Ben Conte | 3 | 1 | 2026-12-10 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-28) |
| Sandcastle Homes | Ben Conte | 3 | 0 | 2026-11-30 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-21) |
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):
- **Michael Lipman**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Michael).
- **Ben Conte**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Ben).

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
Loop arm = 6 touches in 15 business days, 2 to 3 business days apart, at least 3 logged calls. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned 2026-11-30); 51 builders matched to HubSpot, 24 row(s) not in HubSpot and left out.
| Arm | builders | touches | logged calls | replied | met | replied or met | Project submissions |
|---|---|---|---|---|---|---|---|
| Loop | 24 | 57 | 23 | 4 | 0 | 4 | 1 |
| Control | 27 | 42 | 18 | 2 | 0 | 2 | 0 |
Loop adherence: 1 of 24 loop builders have had 6 touches including 3 logged calls inside 15 business days; 24 of them are still inside their 15 business days.
Call exit condition (logged calls connect below 1 in 20): loop calls spoken 5 of 23 logged = 21.7%, above the exit line.
**Arm difference: too early to compare: loop 24, control 27 builders; needs 120 in each arm.** Counts only; nothing is concluded from them.

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 1 | 6 | 0 | none |
| Ben Conte | 11 | 12 | 3 | none |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 185 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 15 of 17 Engaged builders have no outreach-attempted date, 14 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Zenodro Homes, Roots Real Estate, Option One, River North Real Estate Partners, Celestial Fund, Viera Builders, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law, Exeter Building Company
- Ben Conte: outreach-attempted date set on 294 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 19 of 31 Engaged builders have no outreach-attempted date, 18 have no Engaged date, 1 have nothing logged at all (X4, X5, X6). Names: Mandrake Capital Partners, LLC, RCM, Precision Custom Homes, MMG Real Estate Advisors, Davis Homes, JR Homes of Alabama LLC, Sangster Investments, LLC, Skyline Homes, Widewaters, Your Business, Broadtail Homes, The Beach Company, Centennial Homes, Equilibrium Advisory Partners, LLC, ARK Homes, (no name), cmllcs.com, Axhoj Enterprises, Level Up Contracting
- Loop touches overdue 2+ business days, 2026-12-16 (priorities.md 'Touches due and overdue'): Michael Lipman: RiverWILD 7 bd (Day 5 call 7 bd, Day 8 call 4 bd, Day 10 Email 3 2 bd; past Day 10)
- Loop touches overdue 2+ business days, 2026-12-16: Michael Lipman: Ascot Homes 6 bd (Day 6 Email 2 6 bd, Day 8 call 4 bd, Day 10 Email 3 2 bd; past Day 10)
- Loop touches overdue 2+ business days, 2026-12-16: Michael Lipman: Caruso Homes 4 bd (Day 8 call 4 bd, Day 10 Email 3 2 bd; past Day 10)
- Loop touches overdue 2+ business days, 2026-12-16: Michael Lipman: BUILD RALEIGH, LLC 3 bd (Day 5 call 3 bd, Day 6 Email 2 2 bd; Day 8 call due today)
- Loop touches overdue 2+ business days, 2026-12-16: Michael Lipman: America Intownhomes 3 bd (Day 5 call 3 bd, Day 6 Email 2 2 bd; Day 8 call due today)
- Loop touches overdue 2+ business days, 2026-12-16: Michael Lipman: South Creek Construction 2 bd (Day 5 call 2 bd, Day 6 Email 2 1 bd)
- Loop touches overdue 2+ business days, 2026-12-16: Ben Conte: NEW HOME INC LLC 6 bd (Day 5 call 6 bd, Day 6 Email 2 5 bd, Day 8 call 3 bd, Day 10 Email 3 1 bd; past Day 10)
- Loop touches overdue 2+ business days, 2026-12-16: Ben Conte: TRIPLE A HOMES INC 4 bd (Day 5 call 4 bd, Day 6 Email 2 3 bd, Day 8 call 1 bd)
- Engaged with no outreach-attempted date, 2026-12-16: Michael Lipman 15, Ben Conte 19 (unchanged since 12-15); Ben: Broadtail Homes has nothing logged
- HDI_VCI_KNX (Michael Lipman): stage moved from Capital Review back to New Submission, with New Submission date re-entered 2026-12-16 (Capital Review date still 2026-12-11); December submissions now 5, Capital Review 4. Check with Ron whether the stage move was intended.
- Ben Conte, 2026-12-16 midday: Triple A Homes has 2 outbound calls logged 12-16 (one No answer, one Left voicemail); an earlier K2 pull showed one of them with no disposition, so late-logged dispositions change counts.

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 7 | 3 | not logged (Michael) | 4 | 3 | 2 | 2 | 1 |
| Ben Conte | 3 | 5 | not logged (Ben) | 16 | 2 | 6 | 0 | 1 |
(Monday to today: 2026-12-14 to 2026-12-16; previous Monday to Sunday: 2026-12-07 to 2026-12-13. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Michael).
- Calls: Michael Lipman has no outbound call logged since 2026-12-16.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Ben).
- Calls: Ben Conte has no outbound call logged since 2026-12-16.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Completed (COMPLETED), Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- CB1 callbacks: callback_date / call_outcome not on COMPANY (error re-confirmed 2026-12-16)
- ARM-M empty for the 56 arm ids: no meetings yet; ARM-D has 1 New Submission (Kinger_Alderwood_CLT)

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-12-16/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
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
- **C3 (Ben Conte)**: `C3 ben [pulled 2026-12-16]`
- **C3 (Michael Lipman)**: `C3 mike [pulled 2026-12-16]`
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
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279','17254262139','62640651127') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696','62640898333','35907423085','44395542278','44398484906','62247134311','22740024412') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279','17254262139','62640651127') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696','62640898333','35907423085','44395542278','44398484906','62247134311','22740024412') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `X1 [pulled 2026-12-15 15:5x ET refresh]`
- **X2**: `X2 [pulled 2026-12-15 15:5x ET refresh]`
- **X3**: `X3 [pulled 2026-12-15 15:5x ET refresh]`
- **X4**: `X4 [pulled 2026-12-15 15:5x ET refresh]`
- **X5**: `X5 [pulled 2026-12-15 15:5x ET refresh]`
- **X6**: `X6 [pulled 2026-12-15 15:5x ET refresh]`
- **X7**: `X7 (per rep, name/owner/engaged_date/notes_last_contacted) [pulled 2026-12-11 4th refresh]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
Morning run 2026-12-16: raw dir copied from 2026-12-15 and tails re-pulled live: E1/E2/C1/M1/K1/K2 from 2026-12-11 (both reps), E3/C2 from week 2026-12-07, C3, D1-D8, G1, G2, G2d, X1-X7 (X7 per-rep, 15 + 19 rows unchanged), ARM-E/C/R/M/D in full (56 ids, diffed against cadence-arms.csv and rough-state slots: all covered), B1/B4 in full for both reps (Michael B1 81 rows incl. Unassigned, B4 9; Ben B1 89, B4 20) and engagement RWh/MWf to run date +1 and EM December. New Michael first-touch ids since 12-15: Southern Impression Homes, JK Equities and The Cape Companies (one email 12-15), Giddens Homes B4; V2/V5 re-run with 9 candidate ids: Southern Impression and JK Equities have 18 earlier emails each (not new), Cape and Giddens empty (new). Ben Hopper Communities is in his pre-window set (not new). Spot re-runs agree with the screen: D1 count Capital Review December = 4 (COUNT(*)), Ben sent emails December = 64 (COUNT(*)); Michael emails 12-14 E1 9 = 9 distinct K1 ids, 12-15 6 = 6; Ben 12-15 E1 12 = 12 distinct K1 ids. Changes vs 2026-12-15 build: Michael emails 12-15 gained late-logged rows (K1 +7), Michael new builders +3 (B1), Engaged and deals unchanged. Layout unchanged; nothing estimated; CB1 not on record. | Midday refresh 2026-12-16 ~11:50-12:00 ET: tails from 2026-12-14 re-pulled live for E1/E2/E3/C1/C2/K1/K2 (both reps), C3, D1-D8, G1, G2, G2d (from 12-10), X1-X7 (unchanged; X7 re-read), RW/MW engagement to run date +1 (unchanged, 27 and 6 rows), EM December via LIMIT 1 (Ben 29, Michael 32, unchanged), ARM-E/C/R/D in full with the same 56 ids (cadence-arms.csv and rough-state.json rewritten 11:51 ET, all arm ids still covered; Evans Coghill Homes is not in HubSpot), B1/B4 LIMIT 1 totals vs files (Michael 81/9, Ben 89/20, ids match; no new first-touch ids, so no V2/V5). Changes since morning: Ben +3 emails, +2 calls on 12-16, Michael +1 email; HDI_VCI_KNX moved to New Submission 12-16; Ben's Triple A Homes second call; Ben's C2 12-14 connected 3 / no answer 3 / voicemail 7 (late-logged). Spot check: LIMIT 1 footers for B1/B4 and live ARM-D (1 row, Kinger) agree with the files. | Second midday refresh 2026-12-16 ~13:30-13:40 ET (requested Data refresh, read-only, not committed): tails from 2026-12-14 re-pulled live for E1/E2/E3/C1/C2/M1/K1/K2/C3 (both reps), B1/B4 in full (Ben B1 91, B4 20 from aggregate + 2 rows added from K2 because the aggregate lagged behind LIMIT 1 total 22: Raleigh Custom Homes, Mangum Design-Build; Michael B1 82, B4 10), Ben V2/V5 re-run with 46 candidate ids (empty), ARM-E/C/R/M/D from 12-14 (56 ids unchanged), D1-D8, D5/D6/G1/G2/G2d, X1-X7, RWh/MWf, EM unchanged (29/32). Changes vs morning: Ben emails 12-16 3 to 5, calls 12-16 2 to 4; Michael emails 12-16 4, HDI deal entered New Submission 2026-12-16. CB1 still not on record. Refresh 14:14 ET: tails from 2026-12-14 re-pulled live; global D/G/X pulls re-read (data identical to 13:56 except Michael 12-16 emails 4 to 6 and later calls); B1/B4 LIMIT 1 footers unchanged (82/10 Michael, 91/20 Ben). | Afternoon refresh 2026-12-16 ~15:00-15:07 ET: tails re-pulled live from 2026-12-13/14: E1/E2/E3/C1/C2/M1/K1/K2 (both reps), C3, D1-D8, G1, G2, G2d, X1-X7 (X7 re-read, unchanged), ARM-E/C/R/M/D tails (56 ids, unchanged row counts 23/20/7/0/1), RWh/MWf (unchanged) and EM December (Michael 36, Ben 31; was 32 and 29). B1/B4 LIMIT 1 totals re-read: Michael 82 and 10 and Ben 91 and 23 (Ben B4 gained Family Building Company, first call 12-16, but it was emailed 2026-06-15 so it is not new). Changes vs the 14:1x build: Michael emails 12-16 6 to 7, Michael incoming emails 12-14 week 19 to 21, Ben emails 12-16 5 to 6, Ben calls 12-16 4 to 5. Ben E1 12-16 (6) is one above the 5 distinct K1 email ids (aggregate runs ahead of the row-level pull; re-check on the next refresh). Deals, Engaged, submissions unchanged (D2 December 5). Layout unchanged; nothing estimated.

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
| 2026-12-07 | 31 | 3 | 34 | 3 | 4 | 3 | 2 | 1 | 2 |
| 2026-12-14 (to date) | 22 | 7 | 29 | 7 | not logged (Michael) | 0 | 3 | 2 | 0 |
| **8-week average** | 27.1 | 0.5 | 27.6 | 2.6 | 7.1 | 1.4 | 1.2 | 0.8 | 0.4 |
(Incoming emails on all companies, for scale, per week: 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45, 11-30: 71, 12-07: 47, 12-14: 21 (E3); only those on sourcing-flagged companies count as replies.)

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
| 2026-12-14 (to date) | 21 | 16 | 37 | 3 | not logged (Ben) | 6 | 2 | 0 | 0 |
| **8-week average** | 29.0 | 2.2 | 31.2 | 5.1 | 17.0 | 2.9 | 2.9 | 1.0 | 0.8 |
(Incoming emails on all companies, for scale, per week: 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25, 11-30: 58, 12-07: 31, 12-14: 25 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 4 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 5, 2026-12: 5 (D2).

_Generated 2026-12-16T15:07:39-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
