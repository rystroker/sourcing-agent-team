# Sourcing Scoreboard — 2026-12-14            (previous: 2026-12-11)

## Blocked / flagged
Calls are still the gap: this month Ben has 18 calls vs 52 emails, Michael 9 calls vs 70 emails (month to date, C1/E1 re-pulled 2026-12-14 17:07 ET); Michael's last logged call is 2026-12-14 (SHAIL CONSTRUCTION, a disposition id 9d9162e7 that is not in the known list), Ben's 2026-12-11 (C3). Top three logging gaps: (1) Loop calls: counting Day 1 from the rep's first logged attempt (Rough slots from runs/2026-12-11/rough-state.json; the 2026-12-14 rough-state shows no new late steps), Michael has Ascot Homes, Caruso Homes and RiverWILD with the Day 5 follow-up call 5 business days late and the Day 8 call 2 bd late (Ascot also Day 6 email 4 bd late); their Day 10 Email 3 is due today, 2026-12-14. Ben has NEW HOME INC LLC (Day 5 call 4 bd, Day 6 email 3 bd late) and TRIPLE A HOMES INC (Day 5 call 2 bd late) (K1, K2, ARM-E, ARM-C). (2) Engaged builders with no outreach-attempted date: Ben 18, Michael 13 (Exeter Building Company added today); no engaged_date: Ben 18, Michael 12; Ben also has 1 Engaged builder with nothing logged (X4/X5/X6); latest outreach-attempted date is Ben 2026-11-04, Michael 2026-08-06 (X3), so that property is no longer filled. (3) Callbacks cannot be measured: callback_date, call_outcome and cadence_arm do not exist on COMPANY; texts are not logged anywhere; Michael's 2026-12-09 call on Ascot Homes (record 123064911967) has no direction set in HubSpot and no company link, so it is not counted as a touch (C3). Also: HDI_VCI_KNX (Michael) and DalamarHomes_BorrowingBase (Ben) have no company link, so they are in D1/D2/D5/D6 totals but not in the per-rep month lists (D3/D4); and WickendenPartners_Facility_CLT (Michael) now shows New Submission and Capital Review dates of 2026-12-11 (earlier pulls showed 2026-11-01, stage HOLD). Decision for Ryan: none.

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
Engaged builders that became Project submissions this month: **3 of 119 Engaged**  (Project submissions this month: 4 Projects, 3 from a builder that had entered Engaged at some point; 119 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, submitted 2026-12-01, now HOLD; builder entered Engaged 2026-11-03, 2026-11-06
  - HDI_VCI_KNX: owner Michael Lipman, submitted 2026-12-11, now Capital Review; builder never entered Engaged (HubSpot has no Engaged date)
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-12-11, now New Submission; builder entered Engaged 2025-09-10
  - DalamarHomes_BorrowingBase: owner Ben Conte, submitted 2026-12-11, now New Submission; builder entered Engaged 2026-11-12
  Engaged right now by owner: Ben Conte 31, Unassigned 25, Ryan Stroker 24, Michael Lipman 15, Gavin OHara 8, Jeremy King 5, Christopher Hubler 4, Kyle Beyer 2, Justin Martina 2, Max Weaver 1, Trevor Barran 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 4 (+1) | 12 (+4) | not approved* | not approved* | not logged (Michael) | 4 | 2 |
| Ben Conte | 0 | 0 (-5) | 9 (+0) | not approved* | not approved* | not logged (Ben) | 15 | 2 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 2, Ben Conte 2. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-12-13.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-30 to 2026-12-14 (queries K1, K2).
- **Michael Lipman**: 57 builders touched in the window; 0 meet 6 touches + 3 calls; 9 have 6+ touches but fewer than 3 calls; 48 have fewer than 6 touches; **49 have no logged call at all** (last call logged by Michael: 2026-12-14).
- **Ben Conte**: 55 builders touched in the window; 0 meet 6 touches + 3 calls; 7 have 6+ touches but fewer than 3 calls; 48 have fewer than 6 touches; **43 have no logged call at all** (last call logged by Ben: 2026-12-11).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Build Raleigh LLC | Michael Lipman | 1 | 0 | 2026-12-07 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-29) |
| CMC Homes | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Exeter Building Company | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Massengill Deisgn and Build | Michael Lipman | 1 | 0 | 2026-12-03 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-24) |
| Speight Built, Llc | Michael Lipman | 1 | 1 | 2026-12-14 | now (5 more touch(es), 2 call(s)) | touches short (window closes 2027-01-06) |
| TL Hardin | Michael Lipman | 1 | 0 | 2026-12-08 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-30) |
| Durham Building Co LLC | Michael Lipman | 2 | 1 | 2026-12-10 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-22) |
| RiverWild | Michael Lipman | 2 | 0 | 2026-12-08 | now (4 more touch(es), 3 call(s)) | touches short (window closes 2026-12-22) |
| JR Homes of Alabama LLC | Ben Conte | 2 | 1 | 2026-12-02 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-23) |
| Level Up Contracting | Ben Conte | 2 | 1 | 2026-12-10 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2027-01-04) |
| Precision Custom Homes | Ben Conte | 2 | 1 | 2026-12-03 | now (4 more touch(es), 2 call(s)) | touches short (window closes 2026-12-24) |
| Veer Development | Ben Conte | 2 | 0 | 2026-11-30 | now (4 more touch(es), 3 call(s)) | touches short (window closes 2026-12-21) |
| Axhoj Enterprises | Ben Conte | 3 | 1 | 2026-12-10 | now (3 more touch(es), 2 call(s)) | touches short (window closes 2026-12-28) |
| Sandcastle Homes | Ben Conte | 3 | 0 | 2026-11-30 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-21) |
| Sangster Investments, LLC | Ben Conte | 3 | 2 | 2026-12-11 | now (3 more touch(es), 1 call(s)) | touches short (window closes 2027-01-04) |
| Scott Communities | Ben Conte | 3 | 0 | 2026-12-09 | now (3 more touch(es), 3 call(s)) | touches short (window closes 2026-12-22) |
Fell behind yesterday: none whose 15-business-day window closed yesterday (the earliest new-builder window in this pull closes later)

**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):
- **Michael Lipman**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Michael).
- **Ben Conte**: Callbacks: not on record (property not created yet, or CB1 not pulled) (Ben).

**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)
Loop arm = 6 touches in 15 business days, 2 to 3 business days apart, at least 3 logged calls. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned 2026-11-30); 46 builders matched to HubSpot, 20 row(s) not in HubSpot and left out.
| Arm | builders | touches | logged calls | replied | met | replied or met | Project submissions |
|---|---|---|---|---|---|---|---|
| Loop | 22 | 31 | 12 | 2 | 0 | 2 | 0 |
| Control | 24 | 32 | 13 | 2 | 0 | 2 | 0 |
Loop adherence: 0 of 22 loop builders have had 6 touches including 3 logged calls inside 15 business days; 22 of them are still inside their 15 business days.
Call exit condition (logged calls connect below 1 in 20): too few logged calls to read (12; the flag needs 20).
**Arm difference: too early to compare: loop 22, control 24 builders; needs 120 in each arm.** Counts only; nothing is concluded from them.

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 0 | 0 | 0 | 0 calls logged on a working day |
| Ben Conte | 0 | 0 | 0 | 0 calls logged on a working day |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 184 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 13 of 15 Engaged builders have no outreach-attempted date, 12 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Zenodro Homes, Roots Real Estate, Option One, Viera Builders, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law, Exeter Building Company
- Ben Conte: outreach-attempted date set on 295 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 18 of 31 Engaged builders have no outreach-attempted date, 18 have no Engaged date, 1 have nothing logged at all (X4, X5, X6). Names: Mandrake Capital Partners, LLC, RCM, Precision Custom Homes, MMG Real Estate Advisors, Davis Homes, JR Homes of Alabama LLC, Sangster Investments, LLC, Widewaters, Your Business, Broadtail Homes, The Beach Company, Centennial Homes, Equilibrium Advisory Partners, LLC, ARK Homes, (no name), cmllcs.com, Axhoj Enterprises, Level Up Contracting
- Michael Lipman: Loop steps overdue 2+ business days as of 2026-12-14: Ascot Homes (Day 5 call 5 bd, Day 6 Email 2 4 bd, Day 8 call 2 bd), Caruso Homes (Day 5 call 5 bd, Day 8 call 2 bd), RiverWILD (Day 5 call 5 bd, Day 8 call 2 bd). Their 10-business-day clock ends today (Day 10 Email 3 due 2026-12-14) (K1/K2/ARM-E/ARM-C; Day 3 CEO reply is not live and not scored)
- Ben Conte: Loop steps overdue 2+ business days as of 2026-12-14: NEW HOME INC LLC (Day 5 call 4 bd, Day 6 Email 2 3 bd; Day 8 call 1 bd), TRIPLE A HOMES INC (Day 5 call 2 bd). 1 bd late (not yet 2): TruForge Homes Day 5 call; Michael's BUILD RALEIGH and America Intownhomes Day 5 call. Not started (no attempt logged, not late): Hopper Communities, Niblock Homes
- Michael Lipman: one call on 2026-12-09 (Ascot Homes, record 123064911967) has no direction set in HubSpot, so it is not counted as a touch; if counted, Ascot's Day 5 call is done late and the Day 6 email and Day 8 call stay overdue (C3)
- Ben Conte: Mandrake Capital Partners, LLC and 17 other Engaged builders have no outreach-attempted date; Michael Lipman: Roofstock and 12 others (X4/X7)
- Ben Conte: Sangster Investments, LLC is Engaged with no outreach-attempted date and no engaged_date; Ben logged an email and two calls (12-10, 12-11) on it (X7, ARM-C)
- Deals with no company link (HDI_VCI_KNX, Michael; DalamarHomes_BorrowingBase, Ben; both entered 2026-12-11) are counted in D1/D2/D5/D6 but not by D3/D4/D8 (COMPANY.* columns); per-rep month-to-date submissions and Capital Review from the lists are understated until linked (Ron)
- Loop lateness lines above were computed at the 13:23 ET build from Rough slots of 2026-12-11; Michael logged 4 more calls on 2026-12-14 (Kinger, Caruso, Flintrock, Speight) after that build, so Caruso Homes' Day 5 call may now be logged; not recomputed in the second refresh (K2/ARM-C carry the rows)

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 4 | 3 | not logged (Michael) | 4 | 1 | 2 | 0 | 2 |
| Ben Conte | 0 | 5 | 6 | 16 | 1 | 6 | 0 | 1 |
(Monday to today: 2026-12-14 to 2026-12-14; previous Monday to Sunday: 2026-12-07 to 2026-12-13. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Michael).
- Calls: Michael Lipman has no outbound call logged since 2026-12-14.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Ben).
- Calls: Ben Conte has no outbound call logged since 2026-12-11.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Completed (COMPLETED), Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).
- Texts: not logged (no HubSpot object; only the Texted disposition exists), both reps
- callback_date, call_outcome and cadence_arm: properties do not exist on COMPANY (callbacks and the arm property cannot be read)
- ARM pulls: 51 ids (the 47 of 2026-12-11 plus Exeter Building Company, SHAIL CONSTRUCTION, Speight Built and Skyline Home Builders from the 2026-12-14 rough-state slots); arm rows with no HubSpot company id cannot be scored; ARM-M and ARM-D are empty
- Michael Lipman: a 2026-12-14 call on SHAIL CONSTRUCTION carries disposition 9d9162e7-6cf3-4944-bf63-4dff82258764, not in the known disposition list, so it counts as a touch but not as connected (C2/C3)

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-12-14/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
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
- **C3 (Ben Conte)**: `C3 ben [pulled 2026-12-14 mid-day refresh]`
- **C3 (Michael Lipman)**: `C3 mike [pulled 2026-12-14]`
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
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','9150293279') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('61846616676','62247136864','20622672555','62356544840','62356547696') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `X1 [pulled 2026-12-11 4th refresh]`
- **X2**: `X2 [pulled 2026-12-11 4th refresh]`
- **X3**: `X3 [pulled 2026-12-11 4th refresh]`
- **X4**: `X4 [pulled 2026-12-11 4th refresh]`
- **X5**: `X5 [pulled 2026-12-11 4th refresh]`
- **X6**: `X6 [pulled 2026-12-11 4th refresh]`
- **X7**: `X7 (per rep, name/owner/engaged_date/notes_last_contacted) [pulled 2026-12-11 4th refresh]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
Afternoon refresh 2026-12-14 (pull ~13:00 ET; the morning pull was 05:40 ET): D1-D8, G1, G2, G2d, X1-X7 re-read live (deals unchanged since morning; G1 Michael 14 to 15, Christopher Hubler 3 to 4; Michael entered Engaged 2026-12-14 = 1; X4 Michael 12 to 13, X5 11 to 12, X7 adds Exeter Building Company). E1/E2/E3/C1/C2/C3/M1 tails re-pulled from 2026-12-07/08 and merged by script (Michael 2026-12-14: 5 emails, 1 call; Ben 2026-12-14: 2 incoming emails on sourcing companies). K1/K2 tails from 2026-12-08 re-pulled (Michael K1 41 tail rows, K2 4; Ben K1 25, K2 7, unchanged). B1 total re-read via LIMIT 1: Michael 74 to 77 (CMC Homes, SHAIL CONSTRUCTION, Exeter Building Company first emailed 2026-12-14), B4 Michael 4 to 5 (SHAIL call), Ben 85/14 unchanged; V2/V5 for Michael re-run with the 3 new candidate ids, both empty. ARM pulls re-run with 51 ids (4 added from rough-state), tails from 2026-12-08; ARM-R gains Exeter Building Company reply 2026-12-14 (also 2 other replies on loop builders); ARM-M and ARM-D empty. Re-ran with query_crm_data: Capital Review entries in December = 4 (D1 and D3 agree: HDI, Wickenden, NovaCasa, TNG) and Michael's sent emails since 2026-12-01 = 68 (spot check count; E1 daily sum matched after a fifth 2026-12-14 email appeared during the run and was added to E1). Engagement files (scoreboard-engagement.json) and the calendar were not re-pulled this afternoon. Callbacks (CB1) still not on record. Nothing estimated; every 'not logged' names a rep. SECOND refresh 2026-12-14 (pull 14:47-14:55 ET, build 14:51): re-pulled tails from 2026-12-08 for E1/E2/E3/C1/C2/M1/K1/K2/B1/B4/ARM-E/ARM-C/ARM-R (ARM-M, ARM-D from 2026-11-30, empty), C3, G1, G2, G2d, D1-D8, X1-X7, engagement RWh/MWf. Changes vs 13:23: Michael 2026-12-14 emails 5 to 6, outbound calls 1 to 5 (4 were unlinked to a company at the first read, now linked; ARM-C and K2 add Kinger, Caruso, Flintrock, Speight), new builder Speight Built (B4), month calls 5 to 9; Ben 2026-12-14 emails 0 to 2 (L&L Construction, Nova Casa, Sylvan Road, TSG; one email to four companies), Engaged entered 1 (G1 30 to 31, X5 17 to 18). Deals D1-D8 and X1-X4, X6 unchanged. B1 tail ids were all already in the sets (no V2/V5 needed). Engagement and EM counts unchanged (Ben 19, Michael 28 December). Not re-run: a fresh E2/M1 spot check against the query tool beyond the E1 totals (E1 12-14 = 6 and 2 agree with the K1 activity-id counts). THIRD refresh 2026-12-14 (pull ~17:07 ET, build 17:09): every query in reference/scoreboard-queries.md re-run read-only: E1/E2/E3/C1/C2/M1/K1/K2 tails from 2026-12-08 (weekly E3/C2 from 2026-12-07), C3, G1, G2, G2d, D1-D8, X1-X7, ARM-E/C/R tails and ARM-M/ARM-D from 2026-11-30 (51 ids, no new ids; the rewritten 12-14 cadence-arms.csv/rough-state.json hold no ids outside it), engagement RWh/MWf and EM December; B1/B4 LIMIT 1 footers unchanged (Michael 77/8, Ben 85/14, file rows match), so no V2/V5. CB1 and cadence_arm still absent. Changes vs 14:55: Michael 2026-12-14 emails 6 to 7, one inbound call and one reply email on a sourcing company (Kinger, also ARM-R), Ben 12-14 emails 2 to 3; Ben December unique builders emailed 19 to 23 (EM); BUILDI and Equilibrium notes_last_contacted moved to 2026-12-14 (X7); control arm 25 to 24 builders because the 12-14 cadence-arms.csv was rewritten (split test still too early to compare). Spot re-run with count queries: Michael sent emails since 2026-12-01 = 70 (screen 70) and Capital Review entries in December = 4 (screen 4). Nothing estimated. FOURTH refresh 2026-12-14 (18:16-18:19 ET, requested mid-day re-run, not committed): D1-D8, G1, G2, G2d, X1-X7, C3 both reps, CB1 (still error: callback_date/call_outcome do not exist on COMPANY) re-read live; E1/E2/E3/C1/C2/M1 and K1/K2 tails from 2026-12-07 re-pulled and merged by script; B1/B4 LIMIT 1 footers (Ben 85/14, Michael 77/8) match distinct ids in the files, so no V2/V5 re-run (Michael B4 footer corrected 5 to 8); ARM-E/C/R/M/D re-pulled in full from 2026-11-30 with 52 ids (51 + Robuck Homes 28686608824, a current Ben slot); engagement RWh/MWf and EM December re-read (23/3/Ben 23/Michael 28, unchanged). Changed since the 17:10 build: Ben incoming emails on sourcing companies and all companies up 2, Michael calls re-read (C3 top 3 now 2026-12-14), split test loop 21 to 22 builders. Spot re-run: Michael's sent emails since 2026-12-01 = 70 (matches screen) and Capital Review entries in December = 4 (matches). Nothing estimated.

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
| 2026-12-14 (to date) | 7 | 5 | 12 | 4 | not logged (Michael) | 0 | 1 | 0 | 0 |
| **8-week average** | 27.1 | 0.5 | 27.6 | 2.6 | 7.1 | 1.4 | 1.2 | 0.9 | 0.4 |
(Incoming emails on all companies, for scale, per week: 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45, 11-30: 71, 12-07: 47, 12-14: 2 (E3); only those on sourcing-flagged companies count as replies.)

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
| 2026-12-14 (to date) | 3 | 0 | 3 | 0 | 6 | 2 | 1 | 0 | 0 |
| **8-week average** | 29.0 | 2.2 | 31.2 | 5.1 | 17.0 | 2.9 | 2.9 | 1.0 | 0.8 |
(Incoming emails on all companies, for scale, per week: 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25, 11-30: 58, 12-07: 31, 12-14: 9 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 4 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 5, 2026-12: 4 (D2).

_Generated 2026-12-14T18:19:48-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
