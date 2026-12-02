# Priorities, 2026-12-01 (Tuesday; unattended cloud run)

## Blocked / flagged

- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Rep dashboards not updated: allocation not approved for the rolling refill.** Ryan's first allocation is on file (ryan-principles 2026-11-30: Ben 9, Mike 10; `cadence-arms.csv`, written by the attended session). No `rules/rough-approved.json` or `runs/2026-12-01/rough-approved.json` exists, and the Strategist's agent file does not record an approval for `rough.py` to fill the open slots (Ben 6, Mike 5), so this run wrote neither, dealt nothing, and skipped `rep_dashboard_feed.py` and the dashboard push.
- **Five builders in a rep's Rough are not in HubSpot** (JR Homes, DESIGNER CONSTRUCTION; Rock Service Station, DURHAM BUILDING CO, BUILD RALEIGH): their touches cannot be logged and count as not done. Urgent on Ron's list.
- **Builders in doubt inside the Rough** (Outreach Prep, today): Caruso Homes' project Copia Pines shows online as a Beazer Homes community and a 2024 HubSpot note says Caruso builds townhomes only (not briefed; Mike's pick 7). Baker Residential's listings show townhomes (our capital funds single-family). Triple A: the county file names another developer. Niblock, RiverWILD and New Home: listings show homes already selling, so the stage on the sheet may be stale. Ryan's picks stand; the briefs open with a question where a fact is shaky.
- NEW HOME INC LLC (Ben's pick 1) is lifecycle Disqualified in HubSpot, last contacted 2025-08-26 (read live today). It stays, flagged for Ben to confirm (Ryan, 2026-11-27).
- WEAVER HOMES: `cadence-arms.csv` says not in HubSpot; the Call List matched company 56012774916 (Michael, 3 - Working). Concept 8's match is unsure; Massengill's record is named "Robert Massengill" and owned by Christopher Hubler. All on Ron's list.
- Call List: the HubSpot company, deal and status exports are copies of the 2026-11-30 files (only phones were read live); 7 matches unsure and not adjudicated; 4 rows have no cached loan decision and no new screen was run; eval has 0 labeled rows.
- Keenan's sheet: the Projects tab shows 7,869 grid rows live, the same rows as the 2026-11-30 snapshot (last row matches). Nothing is new since yesterday.
- `strategist_status.py --section overdue` crashed (no cadence rows on the 1st of a month); the overdue read below comes from the Scoreboard's ARM pulls. Scoreboard oddities unresolved: the Cadence section says 0 builders touched in the window while Ben has 2 new builders on 11-30; Mike's X4 count is 8 and its name list (X7) has 9.
- Calls: 0 outbound calls logged by either rep since 2026-10-14 (Michael's last 2026-09-21). Callbacks and `cadence_arm` cannot be measured: the company properties do not exist.
- Cleanup not finished: Homebuilder-tagged still owned Ben 747, Michael 753, Christopher Hubler 346.
- Skip Tracing on hold (Ryan, 2026-11-27): contacts on the briefs are HubSpot records, unverified.
- Briefs: 8 written (unsent Gmail drafts, no recipient); Caruso, Concept 8, Massengill and PresPro not briefed. No comparable and no tagline used.
- No new rule row on the dashboard, so no research subagents, no dry run and no `refute.py` run. `conversion.md`: `reply-rate-by-touches.json` is absent.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-01 "The daily cap is retired", "Screen for a loan only when a project says they might need financing", "Wake County builders go in the Rough, flagged"; 2026-11-30 "The first allocation", "Timely prospects only"; 2026-11-29 "A builder in doubt never reaches a rep") and the panel (simulated voices, not evidence).

- **The list went from 5 ranked rows to 57** because the cap is retired. That is the rule working, not a change in the builders. 17 of the 57 are already in a Rough; I expect Ryan to ask which of the other 40 fill the 11 open slots. My order: in-window builders with a phone or email and a screened or flagged loan result first: Newmark Homes (#2), Garman Homes (#3), Ben Stout Construction (#8, not in HubSpot), STONEMANOR HOMES (#14, loan screen unsure), City Choice Homes (#17). Infill builders (Four Corners #10, Accent #11) only when a rep picks one, since that is when they are screened.
- **Two of Ryan's picks sit in "Stale filing" on the Call List** (PresPro, Durham Building Co). The picks stand (ryan-principles 2026-11-30); I would not refill from that section.
- **Caruso Homes (#25, Mike's Rough, loop arm)** strains "a builder in doubt never reaches a rep": Copia Pines reads as Beazer's. Land-developer voice: the plat may be a developer's with another builder taking the lots; no finding on record for this project. I change nothing; it is decision 2 below.
- **Baker Residential (#18)**: Wake County, no mortgage data, townhome listings. Banker voice: a capital-fit question, not a timing one; the rep asks product type first.
- **Stoneworks (#12, control arm)** is a Customer with an open deal (Stoneworks_718Curtin_HOU): a relationship call would not qualify, the Walthall Manors plan does.
- Sales-manager voice on NEW HOME INC LLC: a Disqualified record called as pick 1 needs the reason it was disqualified in front of Ben before he dials; the brief carries the flag, the reason is not on record.
- Nothing I would change in the rules today.

## Ryan's note

**Rep dashboards not updated: allocation not approved for the rolling refill.** Your 19 picks are the Rough; this run dealt nothing more.

What moved (pull-through first): 0 Projects to Capital Review in December so far (one day). November closed at 3 Projects to Capital Review, 6 Project submissions (Michael 5, Ben 1) and 3 Deals at LOI Issued (`scoreboard.md`, D1, D2, D7). On 2026-11-30 Ben sent 12 emails and logged 1 meeting and 3 email replies; Michael sent 6 emails and has 1 newly engaged builder; no call was logged. None of that activity was on a Rough builder.

The Rough, from HubSpot (ARM-E, ARM-C, ARM-R, ARM-M, ARM-D for the 13 company ids; `rough-loop-touches.csv`):
| Rep | Slots filled | Loop / Control | In HubSpot | Touches logged since assignment | Newly engaged | Days since last builder engagement |
|---|---|---|---|---|---|---|
| Ben Conte | 9 of 15 | 5 / 4 | 7 of 9 | 0 | 0 | not computed today (last contacted dates in the table below) |
| Mike Lipman | 10 of 15 | 5 / 5 | 7 of 10 (with Weaver) | 0 | 0 | not computed today |

Who is overdue: nobody by two days. Your picks went out at 16:07 ET on 2026-11-30, so I count Loop day 1 as today; counted from 11-30, every day-1 call would be one day late. Any day-1 call still unlogged on Thursday's run goes on the Scoreboard flags with the rep's name. Chasing is yours; I message no rep.

Decisions, in order (one at a time):
1. **Approve the standing rolling refill** (I then write `rules/rough-approved.json` in an attended session; `rough.py` fills Ben's 6 and Mike's 5 open slots from the ranking and the rep dashboards update). Recommend yes. Evidence: your words of 2026-11-28 ("This should be steady") and 2026-12-01 ("the Rough stays at 15"); 40 ranked builders are waiting. Changes my mind: you want every new builder picked in a meeting, as the first 19 were.
2. **Caruso Homes: keep in Mike's Rough or hold as builder unverified** until Keenan names who holds Copia Pines. Recommend hold and refill the slot; it is the Robuck rule (2026-11-29, "c"). Changes my mind: a deed or plat naming Caruso.
3. **Ask Ron today for the five missing companies and the three company properties** (Ron's list, lines 1 and 5). Recommend yes: until then 5 of 19 Rough builders cannot show a logged touch and the split test undercounts.

Carried: which order the reps follow (call-window trial or urgency score; read 2026-12-29); the "+5 when every call is logged" growth check (still to ask).

Today's deal: none by this run. Set under the delegation, reported not asked: Rough 15 per rep, unchanged; no daily cap (your decision of 2026-12-01).

Query, 2026-12-01: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' GROUP BY hubspot_owner_id` (Ben 747, Michael 753, Christopher Hubler 346, no owner 2,414).

Tokens: 654,063 fresh tokens for the session when metered, before the final files (`usage.md`, session meter).

## Touches due and overdue

Source: HubSpot, read 2026-12-01 about 06:15 ET: `SELECT hs_object_id, name, hubspot_owner_id, notes_last_contacted, hs_last_logged_call_date, lifecyclestage FROM COMPANY WHERE hs_object_id IN (the 13 ids in cadence-arms.csv)`, and the Scoreboard's ARM-E / ARM-C pulls from 2026-11-30 (both empty; a control query on a known id returned its emails). A missing log counts as not done.

**Overdue two or more days: none. Scoreboard flags: none.** No pull-backs for Ron: no loop has passed its clock (first clock ends 2026-12-21, 15 business days from 2026-12-01).

| Rep | Builder | Arm | HubSpot owner now | HubSpot last contacted | Touch due | Logged since 2026-11-30 | Status |
|---|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | Ben Conte | 2025-08-26 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | Stoneworks | control | Ben Conte | 2026-11-16 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | JR Homes | loop | not in HubSpot | not logged | 2026-12-01, Loop day 1 (call) | cannot be logged | due today; not in HubSpot, so the touch cannot be logged and will count as not done |
| Ben Conte | PRECISION CUSTOM HOMES & RENOVATIONS | control | no owner | not logged | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | Hopper Communities | loop | Ben Conte | 2026-05-08 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | Concept 8 Llc | control | Ben Conte | 2026-09-21 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | TRIPLE A HOMES INC | loop | Ben Conte | 2026-06-23 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Ben Conte | DESIGNER CONSTRUCTION | control | not in HubSpot | not logged | 2026-12-01, Loop day 1 (call) | cannot be logged | due today; not in HubSpot, so the touch cannot be logged and will count as not done |
| Ben Conte | Niblock Homes | loop | Ben Conte | 2026-06-17 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | Ascot Homes | loop | Michael Lipman | 2026-06-25 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | WEAVER HOMES | control | Michael Lipman | 2026-07-28 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | Rock Service Station, LLC | loop | not in HubSpot | not logged | 2026-12-01, Loop day 1 (call) | cannot be logged | due today; not in HubSpot, so the touch cannot be logged and will count as not done |
| Mike Lipman | DURHAM BUILDING CO LLC | control | not in HubSpot | not logged | 2026-12-01, Loop day 1 (call) | cannot be logged | due today; not in HubSpot, so the touch cannot be logged and will count as not done |
| Mike Lipman | BUILD RALEIGH, LLC | loop | not in HubSpot | not logged | 2026-12-01, Loop day 1 (call) | cannot be logged | due today; not in HubSpot, so the touch cannot be logged and will count as not done |
| Mike Lipman | Massengill Design-Build | control | Christopher Hubler | not logged | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | Caruso Homes | loop | Ben Conte | 2026-10-19 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | Baker Residential | control | Michael Lipman | 2026-04-22 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | RiverWILD | loop | Ben Conte | 2026-06-23 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |
| Mike Lipman | PresPro Homes & Neighborhoods | control | Michael Lipman | 2026-09-23 | 2026-12-01, Loop day 1 (call) | no | due today, not overdue; day 3 email due 2026-12-03 |

The 2026-11-30 launch sheets (29 builders) were replaced by Ryan's picks the same afternoon; their day-1 check is closed, not carried.

### What moved since the previous run

Previous run: 2026-11-30.
- Michael Lipman: touches 83 -> 0, replies 16 -> 0, new_builders 5 -> 0, engaged_entered 6 -> 0, submissions 5 -> 0, capital_review 2 -> 0
- Ben Conte: touches 100 -> 0, replies 72 -> 1, new_builders 24 -> 0, engaged_entered 8 -> 0, submissions 1 -> 0, capital_review 1 -> 0
- Call List: 54 builders new to the ranked list (Accent Homes, America Intownhomes, Ascot Homes, BUILD RALEIGH, LLC, Baker Residential, Ben Stout Construction, CANNON VILLAGE TMT LP, CATES BUILDING INC, CW-Audubon LLC, Caruso Homes, City Choice Homes, Concept 8 Llc, DESIGNER CONSTRUCTION, DSLD Homes, Exeter Building Company, First America Homes, Four Corners of Charlotte, Gracepoint Homes, Grand living Homes, HCH SANTA FE LLC, HOMES BY DICKERSON INC, HOWARD STREET CONDOS LP, Homes by Christopher, ICG Homes, LLC, J. Patrick Homes, JR Homes, JSJ Builders, LEGACY CUSTOM HOMES INC, Massengill Design-Build, McKee Homes, NEW HOME INC LLC, Newmark Homes, Niblock Homes, North State Development (with Madison Simmons Homes & Communities), Northway Homes, PRECISION CUSTOM HOMES & RENOVATIONS, Partners in Building, Poythress Construction Co., Inc., Prespro Homes, Psalms Fine Homes, Raleigh Custom Homes Inc., Ravenna Homes, RiverWILD, Rock Service Station, LLC, STONEMANOR HOMES, Sanders Custom Builder, Scott Lee Homes, Spencer Lane Construction, Stoneworks, TRIPLE A HOMES INC, Upright Builders, Victory Builders of America, WARDSON CONSTRUCTION INC, WEAVER HOMES); 2 left it (GFO Home, McVaugh Custom Homes).

Month-to-date counts reset on the 1st; the drops above are the month turning, not lost activity.

### Overdue (Scoreboard cadence table)

The script's block failed today (see Blocked / flagged). From `scoreboard.md`: no builder has a 15-business-day window closed; nothing is two or more days late.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 207 days ago; quiet > 14 days, re-queued |
| 2 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 162 days ago; quiet > 14 days, re-queued |
| 3 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 229 days ago; quiet > 14 days, re-queued |
| 4 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 126 days ago; quiet > 14 days, re-queued |
| 5 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 462 days ago; quiet > 14 days, re-queued |
| 8 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 159 days ago; quiet > 14 days, re-queued |
| 10 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 490 days ago; quiet > 14 days, re-queued |
| 11 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 140 days ago; quiet > 14 days, re-queued |
| 12 | Stoneworks | Ben Conte | 2026-11-16 | today (next touch of 6; window closes 2026-12-07) | inside a 15-business-day window |
| 13 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 244 days ago; quiet > 14 days, re-queued |
| 15 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 161 days ago; quiet > 14 days, re-queued |
| 16 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 18 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 223 days ago; quiet > 14 days, re-queued |
| 19 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 124 days ago; quiet > 14 days, re-queued |
| 20 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 167 days ago; quiet > 14 days, re-queued |
| 21 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 246 days ago; quiet > 14 days, re-queued |
| 23 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 203 days ago; quiet > 14 days, re-queued |
| 24 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 161 days ago; quiet > 14 days, re-queued |
| 25 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 43 days ago; quiet > 14 days, re-queued |
| 26 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 244 days ago; quiet > 14 days, re-queued |
| 28 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 440 days ago; quiet > 14 days, re-queued |
| 29 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 31 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 141 days ago; quiet > 14 days, re-queued |
| 35 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 243 days ago; quiet > 14 days, re-queued |
| 37 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 45 days ago; quiet > 14 days, re-queued |
| 38 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 34 days ago; quiet > 14 days, re-queued |
| 39 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 42 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 161 days ago; quiet > 14 days, re-queued |
| 43 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 41 days ago; quiet > 14 days, re-queued |
| 44 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 399 days ago; quiet > 14 days, re-queued |
| 45 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 47 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 768 days ago; quiet > 14 days, re-queued |
| 48 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 141 days ago; quiet > 14 days, re-queued |
| 56 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 491 days ago; quiet > 14 days, re-queued |

Note: "Touch due: today" is what the Loop would say if the builder were allocated. Only the rows marked in a Rough on `call-list.md` are with a rep.

## Per specialist: what to do differently tomorrow

**Builder Prioritization.** Re-export the HubSpot company, deal and status files live (today's are copies of 2026-11-30). Adjudicate the 7 unsure matches. Run the 4 loan screens without a cached decision if their project is in a window. Show the Rough builders that sit outside the ranked table (PresPro, Durham Building Co) in the "Already in a rep's Rough" section too.

**Scoreboard.** Add WEAVER HOMES (56012774916) to the ARM pulls. Explain the two oddities (0 builders touched in the window; X4 8 against X7 9). From Thursday, any Rough builder with no logged day-1 call goes in `notes.flags` with the rep's name.

**Outreach Prep.** Brief PresPro, and Concept 8 and Massengill once Ron confirms their records. Hold Caruso until decision 2. Keep "no comparable, no tagline" until a real Avenue One deal is named.

**Skip Tracing.** On hold.
