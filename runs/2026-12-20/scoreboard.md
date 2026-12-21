# Sourcing Scoreboard — 2026-12-20            (previous: 2026-12-18)

## Blocked / flagged
Sunday 2026-12-20 manual run; no run on 12-19. Nothing changed in the Loop since Friday 12-18: Saturday and Sunday are not business days, so the Loop clocks did not advance, and HubSpot shows no touch since Friday evening on any of the 8 builders with a late step (K1/K2 tails re-pulled live from 12-17; the only logged activity after 12-17 is Ben emailing Scott Communities 12-18 and Bridgetower 12-19, and Michael emailing Durham Building Co and Marquis Homes 12-18, none of them late). The Strategist's rough-state for 12-20 does not exist yet, so lateness is read from the 12-18 file; a missing log counts as not done. Three biggest logging gaps: (1) Calls vs emails this month: Michael 11 calls against 97 emails, Ben 36 calls against 74 emails; Michael logged 0 outbound calls 12-17 and 12-18, Ben 0 on 12-18 and 12-19 (texts are not logged anywhere). (2) Engaged builders with no outreach-attempted date: Michael 16 of 19, Ben 21 of 33 (16 and 20 with no engaged_date; Broadtail Homes has nothing logged); the outreach date property is stale (latest 2026-08-06 Michael, 2026-11-04 Ben). (3) Late Loop steps, 19 lines on 8 builders: Michael RiverWILD (3 steps, worst 9 bd), Ascot Homes 6, Caruso Homes 6, BUILD RALEIGH 5, America Intownhomes 5, South Creek Construction 4; Ben NEW HOME INC LLC (4 steps, worst 8 bd), TruForge Homes 2. Not measurable: callbacks (callback_date and call_outcome do not exist on COMPANY; retried live 2026-12-20); meeting outcome is blank for Michael. Decision for Ryan: none.

**Data gaps found by the pull (generated):**
- Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)

## Headline
Projects delivered to the Capital Team this month:  **6** (+0)  | target: not approved (Ryan has not set a monthly figure) | last month: 2
  (entered "Capital Review", Builder Deal Pipeline `791216433`; queries D1, D3)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered Capital Review 2026-12-01, now **HOLD**
  - TNGCommunities_CeresChattahoochee_ATL: owner Ben Conte, entered Capital Review 2026-12-09, now **Lost/Dead**
  - WickendenPartners_Facility_CLT: owner Michael Lipman, entered Capital Review 2026-12-11, now **New Submission**
  - HDI_VCI_KNX: owner Michael Lipman, entered Capital Review 2026-12-11, now **New Submission**
  - Banner_Ridgeville_CHS: owner Ben Conte, entered Capital Review 2026-12-17, now **Capital Review**
  - TSGResidential_DavidsonCarwash_CLT: owner Ben Conte, entered Capital Review 2026-12-17, now **Capital Review**
  - 1 of these are dated the 1st of the month and are now Lost/Dead or HOLD: NovaCasa_BellaBrooke_RDU. Shown as HubSpot has them.
  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **1** | by rep: Michael 0, Ben 1, other owners 0 | last month: 3 (queries D7, D8)
    - NovaCasa_BellaBrooke_RDU: owner Ben Conte, entered LOI Issued 2026-12-01, now HOLD
  Capital Review by month (D1): 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 6

## Engaged → Project submissions
Engaged builders that became Project submissions this month: **6 of 126 Engaged**  (Project submissions this month: 7 Projects, 6 from a builder that had entered Engaged at some point; 126 = companies at lifecycle Engaged right now, all owners; queries D4, G1)
  - NovaCasa_BellaBrooke_RDU: owner Ben Conte, submitted 2026-12-01, now HOLD; builder entered Engaged 2026-11-03, 2026-11-06
  - WickendenPartners_Facility_CLT: owner Michael Lipman, submitted 2026-12-11, now New Submission; builder entered Engaged 2025-09-10
  - DalamarHomes_BorrowingBase: owner Ben Conte, submitted 2026-12-11, now New Submission; builder entered Engaged 2026-11-12
  - Kinger_Alderwood_CLT: owner Michael Lipman, submitted 2026-12-15, now New Submission; builder entered Engaged 2026-12-14
  - HDI_VCI_KNX: owner Michael Lipman, submitted 2026-12-16, now New Submission; builder never entered Engaged (HubSpot has no Engaged date)
  - Banner_Ridgeville_CHS: owner Ben Conte, submitted 2026-12-17, now Capital Review; builder entered Engaged 2025-09-10
  - TSGResidential_DavidsonCarwash_CLT: owner Ben Conte, submitted 2026-12-17, now Capital Review; builder entered Engaged 2026-10-02
  Engaged right now by owner: Ben Conte 33, Unassigned 27, Ryan Stroker 23, Michael Lipman 19, Gavin OHara 8, Jeremy King 5, Christopher Hubler 4, Kyle Beyer 2, Justin Martina 2, Max Weaver 1, Trevor Barran 1, Jason Savage 1

## New builders per rep (replied or met)             vs volume target
| Rep | yesterday | this week | this month | target/day | target/month | replies (MTD) | Engaged (MTD) | Project submissions (MTD) |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 | 8 (+0) | 16 (+0) | not approved* | not approved* | not logged (Michael) | 8 | 3 |
| Ben Conte | 0 | 3 (+0) | 12 (+0) | not approved* | not approved* | not logged (Ben) | 18 | 4 |

\* target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A).
Project submissions target: 10 a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: Michael Lipman 3, Ben Conte 4. Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.
New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). Yesterday = 2026-12-19.

## Cadence
Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: 6 touches in 15 business days, at least 3 calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). Window: 2026-11-30 to 2026-12-20 (queries K1, K2).
- **Michael Lipman**: 69 builders touched in the window; 0 meet 6 touches + 3 calls; 10 have 6+ touches but fewer than 3 calls; 59 have fewer than 6 touches; **59 have no logged call at all** (last call logged by Michael: 2026-12-17).
- **Ben Conte**: 63 builders touched in the window; 1 meet 6 touches + 3 calls; 9 have 6+ touches but fewer than 3 calls; 53 have fewer than 6 touches; **41 have no logged call at all** (last call logged by Ben: 2026-12-17).

New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):
| Builder | rep | touches in window | calls | last touch | next touch due | status |
|---|---|---|---|---|---|---|
| Build Raleigh LLC | Michael Lipman | 1 | 0 | 2026-12-07 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-29) |
| CMC Homes | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Exeter Building Company | Michael Lipman | 1 | 0 | 2026-12-14 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-06) |
| Marquis Homes | Michael Lipman | 1 | 0 | 2026-12-18 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-12) |
| Massengill Deisgn and Build | Michael Lipman | 1 | 0 | 2026-12-03 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-24) |
| South Creek Construction | Michael Lipman | 1 | 0 | 2026-12-16 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2027-01-08) |
| Speight Built, Llc | Michael Lipman | 1 | 1 | 2026-12-14 | now (5 more touch(es), 2 call(s)) | touches short (window closes 2027-01-06) |
| TL Hardin | Michael Lipman | 1 | 0 | 2026-12-08 | now (5 more touch(es), 3 call(s)) | touches short (window closes 2026-12-30) |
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
Loop arm = 6 touches in 15 business days, 2 to 3 business days apart, at least 3 logged calls. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned 2026-11-30); 58 builders matched to HubSpot, 27 row(s) not in HubSpot and left out.
| Arm | builders | touches | logged calls | replied | met | replied or met | Project submissions |
|---|---|---|---|---|---|---|---|
| Loop | 29 | 60 | 25 | 4 | 0 | 4 | 1 |
| Control | 29 | 48 | 19 | 3 | 0 | 3 | 0 |
Loop adherence: 1 of 29 loop builders have had 6 touches including 3 logged calls inside 15 business days; 29 of them are still inside their 15 business days.
Call exit condition (logged calls connect below 1 in 20): loop calls spoken 5 of 25 logged = 20.0%, above the exit line.
**Arm difference: too early to compare: loop 29, control 29 builders; needs 120 in each arm.** Counts only; nothing is concluded from them.

## Activity logged
| Rep | calls yesterday | emails yesterday | meetings yesterday | flag |
|---|---|---|---|---|
| Michael Lipman | 0 | 0 | 0 | 0 calls logged on a working day |
| Ben Conte | 0 | 1 | 0 | 0 calls logged on a working day |

Unlogged-activity flags:
- Michael Lipman: outreach-attempted date set on 185 companies, latest date **2026-08-06** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Michael Lipman: 16 of 19 Engaged builders have no outreach-attempted date, 16 have no Engaged date, 0 have nothing logged at all (X4, X5, X6). Names: Roofstock, Google, Maymont Homes, Zenodro Homes, Roots Real Estate, Option One, River North Real Estate Partners, Celestial Fund, Viera Builders, Flint Development, GEM Venture Partners, Merino & Associates, BUILDI, BBE Law, Exeter Building Company, Giddens Homes
- Ben Conte: outreach-attempted date set on 294 companies, latest date **2026-11-04** (property is not being kept current; X2, X3); 0 of them have no call, email or meeting logged on the company (X1).
- Ben Conte: 21 of 33 Engaged builders have no outreach-attempted date, 20 have no Engaged date, 1 have nothing logged at all (X4, X5, X6). Names: Mandrake Capital Partners, LLC, RCM, Precision Custom Homes, MMG Real Estate Advisors, Davis Homes, JR Homes of Alabama LLC, Sangster Investments, LLC, Skyline Homes, Widewaters, Your Business, Oakwood Strategic Capital LLC, Broadtail Homes, The Beach Company, Centennial Homes, Equilibrium Advisory Partners, LLC, ARK Homes, (no name), Brookridge Capital, cmllcs.com, Axhoj Enterprises, Level Up Contracting
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Ben Conte: NEW HOME INC LLC, Day 5 follow-up call, 8 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Ben Conte: NEW HOME INC LLC, Day 6 Email 2, 7 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Ben Conte: NEW HOME INC LLC, Day 8 follow-up call, 5 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Ben Conte: NEW HOME INC LLC, Day 10 Email 3, 3 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Ben Conte: TruForge Homes, Day 8 follow-up call, 2 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: RiverWILD, Day 5 follow-up call, 9 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: RiverWILD, Day 8 follow-up call, 6 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: RiverWILD, Day 10 Email 3, 4 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: Ascot Homes, Day 8 follow-up call, 6 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: Ascot Homes, Day 10 Email 3, 4 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: Caruso Homes, Day 8 follow-up call, 6 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: Caruso Homes, Day 10 Email 3, 4 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: BUILD RALEIGH, LLC, Day 5 follow-up call, 5 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: BUILD RALEIGH, LLC, Day 6 Email 2, 4 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: BUILD RALEIGH, LLC, Day 8 follow-up call, 2 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: America Intownhomes, Day 5 follow-up call, 5 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: America Intownhomes, Day 6 Email 2, 4 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: America Intownhomes, Day 8 follow-up call, 2 bd late
- Loop touch overdue 2+ business days (runs/2026-12-18/overdue-flags.md, rough-state 2026-12-18, checked against HubSpot activity through 2026-12-20; unchanged since Friday 12-18): Michael Lipman: South Creek Construction, Day 5 follow-up call, 4 bd late

## Weekly view
| Rep | new builders week to date | trailing full week | replies WTD | trailing | Engaged WTD | trailing | Project submissions WTD | trailing |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | 8 | 3 | 5 | 4 | 5 | 2 | 2 | 1 |
| Ben Conte | 3 | 5 | 53 | 16 | 4 | 6 | 2 | 1 |
(Monday to today: 2026-12-14 to 2026-12-20; previous Monday to Sunday: 2026-12-07 to 2026-12-13. Same definitions as above.)

## Not logged / data gaps
- Texts: not logged (Michael Lipman); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Michael).
- Calls: Michael Lipman has no outbound call logged since 2026-12-17.
- Meeting outcome: not logged (Michael Lipman); outcome is blank on every meeting row (values seen: Unassigned), so meetings are counted as logged, not as held.
- Texts: not logged (Ben Conte); HubSpot has no text object. Calls carrying the Texted disposition this month: not logged (Ben).
- Calls: Ben Conte has no outbound call logged since 2026-12-17.
- Meeting outcome: not logged (Ben Conte); outcome is blank on every meeting row (values seen: Completed (COMPLETED), Unassigned), so meetings are counted as logged, not as held.
- Capital Review: HubSpot shows 0 deals entering Capital Review in 2026-01, 2026-02, 2026-05 (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.
- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).

## Queries
Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/2026-12-20/scoreboard-raw/<ID>[_mike|_ben].tsv`; the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.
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
- **C3 (Ben Conte)**: `C3 ben [pulled 2026-12-17]`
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
- **K1 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled] [2026-12-18 ~12:0x ET data-refresh: tail from 2026-12-15 re-pulled live]`
- **K1 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '2026-11-16'  [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled] [2026-12-18 ~12:0x ET data-refresh: tail from 2026-12-15 re-pulled live]`
- **K2 (Ben Conte)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16' [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled] [2026-12-18 ~12:0x ET data-refresh: tail from 2026-12-15 re-pulled live]`
- **K2 (Michael Lipman)**: `SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16' [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-08 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 re-pulled] [2026-12-18 ~12:0x ET data-refresh: tail from 2026-12-15 re-pulled live]`
- **M1 (Ben Conte)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '404745642' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **M1 (Michael Lipman)**: `SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT WHERE hubspot_owner_id = '81820750' AND hs_timestamp >= '2026-10-05' GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome [rows from 2026-12-02 re-pulled 2026-12-03; earlier rows carried from 2026-12-02 file] [rows from 2026-12-02 re-pulled 2026-12-04] [rows from 2026-12-04 re-pulled 2026-12-09] [tail from 2026-12-07 re-pulled 2026-12-10] [tail from 2026-12-07 re-pulled 2026-12-11] [2026-12-11 refresh: tail from 2026-12-08 (E3/C2 week 12-07) re-pulled, identical to earlier]`
- **V2 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '404745642' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279','17254262139','62640651127') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V2 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL WHERE hubspot_owner_id = '81820750' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('62906387557',61846616676','62247136864','20622672555','62356544840','62356547696','62640898333','35907423085','44395542278','44398484906','62247134311','22740024412') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Ben Conte)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '404745642' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('17253890422','19797255012','31197305698','31385767760','31441044760','31544989261','31650454351','35134229784','35376042924','36311530405','39089855536','39089917359','39505265202','43251208863','45165131032','45366948725','53545187162','53548401427','53700863348','55519988613','57101812655','57671414032','58534812567','58963950500','59033859900','59044727186','59071986784','60132033704','60135336817','60181316702','60516665646','60587617968','60596078244','60604906241','60949285233','61081585029','61120003642','61126327732','61770317589','61846618006','62139887013','62247088476','62356610688','9150293279','17254262139','62640651127') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **V5 (Michael Lipman)**: `SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM CALL WHERE hubspot_owner_id = '81820750' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp < '2026-10-05' AND COMPANY.hs_object_id IN ('62906387557',61846616676','62247136864','20622672555','62356544840','62356547696','62640898333','35907423085','44395542278','44398484906','62247134311','22740024412') GROUP BY COMPANY.hs_object_id, COMPANY.name`
- **X1**: `X1 [pulled 2026-12-15 15:5x ET refresh]`
- **X2**: `X2 [pulled 2026-12-15 15:5x ET refresh]`
- **X3**: `X3 [pulled 2026-12-15 15:5x ET refresh]`
- **X4**: `X4 [pulled 2026-12-15 15:5x ET refresh]`
- **X5**: `X5 [pulled 2026-12-15 15:5x ET refresh]`
- **X6**: `X6 [pulled 2026-12-15 15:5x ET refresh]`
- **X7**: `X7 (per rep, name/owner/engaged_date/notes_last_contacted) [pulled 2026-12-11 4th refresh]`

Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).

## Check
2026-12-20 second pull (about 23:45 ET, requested data refresh), HubSpot read-only. Re-pulled live: D1 to D8, G1, G2, G2d, X1 to X6 (X7 count 37 of 37, names carried), per rep E1, E2, E3, C1, C2, C3, M1 tails from 12-14, K1/K2 tails from 12-14 (56/32 emails, 7/18 calls), B1/B4 footer totals (87, 93, 10, 24, equal to the saved row counts), ARM-E/C/R/M/D in full from 11-30 (63 ids; 67, 44, 19, 0, 1 rows equal to the saved files), engagement RW total (37 of 37), MW (4 rows from 12-14, equal), EM (Ben 32, Michael 39 for December). CB1 retried live: callback_date and call_outcome still do not exist on COMPANY. Result: every pulled number is identical to the morning 2026-12-20 file, since nothing was logged Saturday or Sunday. Not re-pulled: pre-window B2/B3/B5/V2/V5 (WSTART unchanged, so the sets are still valid) and older raw rows before 12-14. Spot checks: December Capital Review 6 ties to the D3 row list; December submissions 7 ties to D2; Ben's week sent emails 3+12+6+2+1+1 = 25 equals E1. Layout is the renderer's, same as the previous file.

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
| 2026-12-14 | 34 | 7 | 41 | 8 | 5 | 0 | 5 | 2 | 0 |
| **8-week average** | 27.9 | 1.2 | 29.1 | 3.2 | 6.9 | 1.2 | 1.7 | 0.9 | 0.3 |
(Incoming emails on all companies, for scale, per week: 10-05: 42, 10-12: 38, 10-19: 48, 10-26: 55, 11-02: 74, 11-09: 78, 11-16: 80, 11-23: 45, 11-30: 71, 12-07: 47, 12-14: 42 (E3); only those on sourcing-flagged companies count as replies.)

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
| 2026-12-14 | 25 | 18 | 43 | 3 | 53 | 9 | 4 | 2 | 2 |
| **8-week average** | 28.6 | 4.0 | 32.6 | 4.9 | 21.0 | 3.6 | 3.0 | 1.1 | 0.9 |
(Incoming emails on all companies, for scale, per week: 10-05: 50, 10-12: 65, 10-19: 58, 10-26: 62, 11-02: 133, 11-09: 81, 11-16: 72, 11-23: 25, 11-30: 58, 12-07: 31, 12-14: 68 (E3); only those on sourcing-flagged companies count as replies.)

Company-wide, builder pipeline: Capital Review by month 2026-01: 0, 2026-02: 0, 2026-03: 9, 2026-04: 4, 2026-05: 0, 2026-06: 11, 2026-07: 4, 2026-08: 15, 2026-09: 6, 2026-10: 9, 2026-11: 2, 2026-12: 6 (D1); Project submissions by month 2026-01: 10, 2026-02: 9, 2026-03: 17, 2026-04: 0, 2026-05: 0, 2026-06: 6, 2026-07: 10, 2026-08: 19, 2026-09: 8, 2026-10: 8, 2026-11: 5, 2026-12: 7 (D2).

_Generated 2026-12-20T23:45:10-05:00 from scoreboard-data.json by scripts/scoreboard_render.py. target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)._
