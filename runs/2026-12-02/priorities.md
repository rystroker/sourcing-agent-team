# Priorities, 2026-12-02 (Wednesday; unattended cloud run)

## Blocked / flagged

- Check, Builder Prioritization: Call List: pass
- Check, Scoreboard: pass
- Check, Outreach Prep: briefs: pass
- Check, The Rough: pass
- Check, Strategist: Ron's list: pass
- Check, Strategist: note and dashboard: pass
- Check note: the first check run failed only because Ron's list and this note were not yet written; they were then written and the check re-run (results above). One finding was mine: I told Outreach Prep to save its email-draft record inside `briefs/`, where the check reads every file as a brief; the record now sits at `runs/2026-12-02/email-drafts.md`. The check was right.
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- Rep call sheets republished to their existing links after the checks passed (`rep-pages.md`).
- **Ben's call sheet is private to its owner in the republish result, so Ben may not be able to open it;** Mike's is shared with the organization. This run did not change sharing. Ryan to check.
- Seen on the republished call sheets (published as built, nothing edited; for the Strategist thread that owns them): every time chart is labelled "TODAY · Nov 30"; the three builders added today (City Choice, Northway, America Intownhomes) each show a different project from their Rough slot, with no history, lender table or similar deal; Northway's card tells the rep to ask Ryan for a HOLD reason before calling; PresPro's chart reads "Probably too late"; Caruso's card does not carry the doubt over who holds Copia Pines; Weaver's HubSpot link points to 57101861239, which HubSpot did not return today.
- **Ben Conte: nothing logged on any of his 9 Rough builders since they were assigned** (0 emails, 0 calls; ARM-E, ARM-C). The Loop day-1 call (due 2026-12-01) is one day late on 17 of 18 builders; only Baker Residential has it (Mike, voicemail). Any still unlogged tomorrow is two days late and goes on the Scoreboard flags with the rep's name.
- **Weaver Homes has three HubSpot ids.** Mike's 2026-12-01 email is on 61859839855; the Rough tracks 57101861239, which HubSpot did not return today; the Call List matches 56012774916. The split test scores Weaver as untouched until Ron merges them (Ron's list, line 1).
- **NovaCasa_BellaBrooke_RDU (Ben) entered New Submission, Capital Review and LOI Issued all on 2026-12-01.** It is the whole December headline. For Gavin: confirm the stage dates before it counts.
- Builders in doubt inside the Rough (carried; Outreach Prep's check today): Caruso Homes (Copia Pines reads as a Beazer community; no email draft; Mike emailed Caruso on 2026-12-01), Triple A (county file names another developer), Baker Residential (townhome listings), Hopper (project not confirmed), JR Homes (not confirmed that the Georgia owner runs the NC company), Weaver (its project name also sits under Ben Stout), Durham Building Co (Garman tie unconfirmed), PresPro (past its window). Triple A and Baker still have yesterday's unsent drafts in Ryan's Gmail.
- NEW HOME INC LLC now reads 3 - Working in HubSpot (yesterday's note said Disqualified). Read live today; the change is not explained by anything on file.
- Call List: HubSpot company, deal and status exports are again copies of 2026-11-30 (a live export of about 6,500 companies did not fit the run; live counts differ: Engaged 88 against 78, Pipeline 71 against 69, Working 1,143 against 1,149; `data/hubspot/export-2026-12-02.md`). Phones were read live. 7 HubSpot matches stay unsure (Jev below its gate). 19 Wake County builders flagged "no mortgage data". Eval has 0 labeled rows. The "Already in a rep's Rough" section was added by hand by the specialist: the script has none.
- Scoreboard: pre-window first-touch sets (B2, B3, B5), C3 for Ben and the engagement RP and MP sets were carried from 2026-12-01, not re-pulled; rows before 2026-11-30 in the other files are carried too. The specialist hit its turn limit once and was resumed. Yesterday's "0 builders touched" was a missing header row in its own files (fixed: Michael 34, Ben 36 in the window).
- Rep dashboard database push skipped: the registry (`surfaces.md`) lists only the template and drafts with sample data; no per-rep dashboard is published. The feed files were written (`rep-dashboard/`); comparables were skipped (no comparables.csv today).
- Keenan's sheet: 7,869 and 1,494 grid rows, last rows match the snapshot. Nothing is new since 2026-11-30.
- Callbacks and the cadence arm cannot be measured: the company properties do not exist (Ron's list, line 2).
- Skip Tracing on hold (Ryan, 2026-11-27). Three builders entered a Rough today and get their first-email draft on the next run (Ryan, 2026-12-02).
- No new rule row on the dashboard, so no research subagents, no dry run and no `refute.py` run. `conversion.md`: `reply-rate-by-touches.json` is absent.
- `rules/assumptions.md` A20 still reads 10 to 70 lots (the rule is 5 or more since 2026-11-30); it needs a History line in an attended session. This run edits nothing in `rules/`.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-01 "Only builders with a project in its call window fill a Rough slot automatically", "Merge the plat-date fix; the in-window count is 22", "Bare LLC names are filtered until mapped to a builder", "HubSpot ownership is not a reason to pick a builder"; 2026-11-30 "Timely prospects only"; 2026-11-29 "A builder in doubt never reaches a rep") and the panel (simulated voices, not evidence).

- **61 ranked rows, 21 in a call window; 19 of the 21 are now in a Rough.** The two left are Ben Stout Construction (#9; no HubSpot record, so no phone on record) and Rock Service Station, LLC (#37; held as a bare LLC by Ryan's 2026-12-01 rule). So the refill is out of builders: 9 slots stay open (Ben 5, Mike 4) and nothing fills them until Keenan adds counties or plat dates, or a rep or Ryan picks from "Active Projects in Construction". This is the constraint in `PLAN.md` section 2, now reached.
- **The refill added three today** (Northway Homes and America Intownhomes to Mike, City Choice Homes to Ben). I expect Ryan to question America Intownhomes: the name reads as townhomes, and our capital funds single-family (Ryan, 2026-11-29). Banker voice: a capital-fit question, the rep asks product type first; no finding on record for this builder. City Choice Homes was owned by Christopher Hubler on the 11-30 export; owner not re-read today.
- **Ben Stout Construction and Weaver share a project name** ("Sandhills Real Estate Development"). Filings-officer voice: one of the two rows is likely the developer's entity, not a second builder; no data on record to settle it. For Keenan's parent-builder map.
- **GFO Home ranks #2 and is new to the list** with a touch logged 2026-11-24 by Michael; it is not in a window, so it does not fill a slot.
- **Caruso Homes** still strains "a builder in doubt never reaches a rep"; Mike has now emailed them. Decision 2 below, unchanged.
- Nothing I would change in the rules today.

## Ryan's note

**One Project to Capital Review in December so far: NovaCasa_BellaBrooke_RDU, Ben's.** It also counts as the month's one Project submission and one Deal at LOI Issued, all dated 2026-12-01, so Gavin should confirm the dates (`scoreboard.md`, D1, D2, D7). November closed at 3.

What moved on 2026-12-01 (HubSpot; E1, C1, E2, G2d): Michael sent 15 emails and logged 1 call (Baker Residential, voicemail), 2 replies; Ben sent 6 emails, no call, no reply, and 2 of his builders entered Engaged.

The Rough, from HubSpot (ARM-E, ARM-C, ARM-R, ARM-M, ARM-D; company read today):

| Rep | Slots filled | Added today | Builders with a touch logged since assignment | Day-1 call logged | Newly engaged |
|---|---|---|---|---|---|
| Ben Conte | 10 of 15 | City Choice Homes | 0 of 9 | 0 of 9 | 0 |
| Mike Lipman | 11 of 15 | Northway Homes, America Intownhomes | 7 of 9 (emails) | 1 of 9 (Baker Residential) | 0 |

Share of logged activity on Rough builders, last 5 business days (`time-split.md`): Mike 9% (1 call and 6 emails of 74), Ben 0% (0 of 42), against the 55% prospecting share. One window only; the Rough is two days old.

Who is overdue: nobody by two days yet. Tomorrow every day-1 call still unlogged is two days late and goes on the Scoreboard flags by rep. Chasing is yours; I message no rep.

Decisions, in order (one at a time):
1. **Speak to Ben today about his Rough.** Recommend yes. Evidence: 0 touches on 9 builders in two days while he sent 6 emails elsewhere; Mike reached 7 of 9. Changes my mind: Ben is calling and not logging, which is the same conversation.
2. **Caruso Homes: keep in Mike's Rough or hold as builder unverified** until Keenan names who holds Copia Pines (carried). Recommend hold; it is the Robuck rule (2026-11-29). Changes my mind: a deed or plat naming Caruso.
3. **The refill has run out of in-window builders; 9 slots are open.** Recommend you or the reps pick from "Active Projects in Construction" this week, and that Keenan's weekly number (builders in a call window, by county) starts now. Evidence: 21 in a window, 19 placed, 2 not placeable. Changes my mind: Keenan dates the six undated plats this week.

Carried: Weaver's three HubSpot records (Ron, line 1); the three company properties (Ron, line 2); which order the reps follow (call-window trial; read 2026-12-29); the owner-to-blank list goes blank Friday 2026-12-04 by default.

Outreach Prep today: 21 briefs rendered from the rebuilt call sheets (no openers); 4 new unsent first-email drafts with no recipient (Designer Construction, Concept 8, Build Raleigh, Massengill); 6 not drafted because a fact is in doubt (`email-drafts.md`). Rep call sheets republished.

Today's allocation, by the standing approval (Ryan, 2026-12-01, `rules/rough-approved.json`): three slots filled as above. Rough 15 per rep, no daily cap; unchanged.

Tokens: 845,758 fresh tokens for the session when metered, before the final files (`usage.md`, session meter).

## Touches due and overdue

Source: HubSpot, 2026-12-02 about 06:10 ET. Scoreboard ARM pulls (emails, calls, replies, meetings, deals on the Rough company ids since 2026-11-30; `scoreboard-raw/ARM-*.tsv`, `rough-loop-touches.csv`) and, for owner, lifecycle and last contacted, `SELECT hs_object_id, name, hubspot_owner_id, lifecyclestage, notes_last_contacted, hs_last_logged_call_date FROM COMPANY WHERE hs_object_id IN (the Rough company ids)`. A missing log counts as not done.

**Overdue two or more days: none. Scoreboard flags: none today.** One day late: the day-1 call on 17 of 18 builders. No pull-backs for Ron: no loop has passed its clock (the first ends 2026-12-21).

| Rep | Builder | Arm | HubSpot owner now | Lifecycle now | HubSpot last contacted | Logged since 2026-11-30 | Day-1 call (due 2026-12-01) | Next due |
|---|---|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | Ben Conte | 3 - Working | 2025-08-26 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | Stoneworks | control | Ben Conte | 6 - Customer | 2026-11-16 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | JR Homes | loop | Ben Conte | 2 - Sales Ready | not logged | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | PRECISION CUSTOM HOMES & RENOVATIONS | control | Ben Conte | 2 - Sales Ready | not logged | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | Hopper Communities | loop | Ben Conte | 3 - Working | 2026-05-08 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | Concept 8 Llc | control | Ben Conte | 3 - Working | 2026-09-21 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | TRIPLE A HOMES INC | loop | Ben Conte | 3 - Working | 2026-06-23 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | DESIGNER CONSTRUCTION | control | Ben Conte | 1 - Known | not logged | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Ben Conte | Niblock Homes | loop | Ben Conte | 3 - Working | 2026-06-17 | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | Ascot Homes | loop | Michael Lipman | 1 - Known | 2026-12-01 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | WEAVER HOMES | control | Michael Lipman | 3 - Working | 2026-12-01 on id 61859839855 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | DURHAM BUILDING CO LLC | control | Michael Lipman | 3 - Working | 2026-12-01 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | Michael Lipman | 1 - Known | not logged | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | Massengill Design-Build | control | Michael Lipman | 2 - Sales Ready | not logged | no | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | Caruso Homes | loop | Michael Lipman | 3 - Working | 2026-12-01 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | Baker Residential | control | Michael Lipman | 3 - Working | 2026-12-01 | 2026-12-01 email; 2026-12-01 call: Left voicemail | logged (voicemail) | Day 3 email, 2026-12-03 |
| Mike Lipman | RiverWILD | loop | Michael Lipman | 3 - Working | 2026-12-01 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | PresPro Homes & Neighborhoods | control | Michael Lipman | 5 - Pipeline | 2026-12-01 | 2026-12-01 email | not logged, 1 day late | Day 3 email, 2026-12-03 |
| Mike Lipman | Northway Homes | loop | (entered today) | | | n/a | Day 1 is today, 2026-12-02 | Day 1 call today |
| Mike Lipman | America Intownhomes | control | (entered today) | | | n/a | Day 1 is today, 2026-12-02 | Day 1 call today |
| Ben Conte | City Choice Homes | control | (entered today) | | | n/a | Day 1 is today, 2026-12-02 | Day 1 call today |

Rock Service Station, LLC left Mike's Rough on 2026-12-01 (held as a bare LLC); its touches are not tracked.

### What moved since the previous run

Previous run: 2026-12-01.
- Michael Lipman: touches 0 -> 16, replies 0 -> None, new_builders 0 -> 4, engaged_entered 0 -> 1, submissions 0 -> 0, capital_review 0 -> 0
- Ben Conte: touches 0 -> 6, replies 1 -> 0, new_builders 0 -> 1, engaged_entered 0 -> 2, submissions 0 -> 1, capital_review 0 -> 1
- Call List: 4 builders new to the ranked list (GFO Home, Risewell Homes, Stylecraft, Suwanee Preserve); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-16 to 2026-12-02; Michael Lipman: 34 builders touched, 0 meet 6 touches + 3 calls, 33 with no logged call; Ben Conte: 36 builders touched, 0 meet 6 touches + 3 calls, 36 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-09).
Due now (touches short, inside the window): 59 builders (Michael Lipman: 27; Ben Conte: 32). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 208 days ago; quiet > 14 days, re-queued |
| 2 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 3 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 163 days ago; quiet > 14 days, re-queued |
| 4 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 230 days ago; quiet > 14 days, re-queued |
| 5 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 127 days ago; quiet > 14 days, re-queued |
| 6 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 463 days ago; quiet > 14 days, re-queued |
| 9 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 160 days ago; quiet > 14 days, re-queued |
| 11 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 491 days ago; quiet > 14 days, re-queued |
| 12 | Stoneworks | Ben Conte | 2026-11-16 | today (next touch of 6; window closes 2026-12-07) | inside a 15-business-day window |
| 13 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 141 days ago; quiet > 14 days, re-queued |
| 14 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 245 days ago; quiet > 14 days, re-queued |
| 16 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 162 days ago; quiet > 14 days, re-queued |
| 17 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 18 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 19 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 156 days ago; quiet > 14 days, re-queued |
| 20 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 224 days ago; quiet > 14 days, re-queued |
| 21 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 125 days ago; quiet > 14 days, re-queued |
| 22 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 168 days ago; quiet > 14 days, re-queued |
| 23 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 247 days ago; quiet > 14 days, re-queued |
| 25 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 204 days ago; quiet > 14 days, re-queued |
| 26 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 27 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 162 days ago; quiet > 14 days, re-queued |
| 28 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 44 days ago; quiet > 14 days, re-queued |
| 29 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 245 days ago; quiet > 14 days, re-queued |
| 31 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 32 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 441 days ago; quiet > 14 days, re-queued |
| 34 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 35 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 142 days ago; quiet > 14 days, re-queued |
| 39 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 244 days ago; quiet > 14 days, re-queued |
| 41 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 46 days ago; quiet > 14 days, re-queued |
| 42 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 35 days ago; quiet > 14 days, re-queued |
| 43 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 162 days ago; quiet > 14 days, re-queued |
| 47 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 42 days ago; quiet > 14 days, re-queued |
| 48 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 400 days ago; quiet > 14 days, re-queued |
| 49 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 51 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 769 days ago; quiet > 14 days, re-queued |
| 52 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 56 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 142 days ago; quiet > 14 days, re-queued |
| 60 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 492 days ago; quiet > 14 days, re-queued |

Note: "Touch due: today" is what the Loop would say if the builder were in a Rough. Only the builders in the table above are with a rep.

## Per specialist: what to do differently tomorrow

**Builder Prioritization.** The HubSpot export has been a copy for three runs: export only the companies matched to the sheet (about 120), not all 6,500. Re-read the owner of every Rough builder. Carry the Ben Stout / Weaver shared project name to the Clean-up list for Keenan.

**Scoreboard.** Track Weaver on 61859839855 as well until Ron merges. From tomorrow, each Rough builder with no day-1 call logged goes in `notes.flags` with the rep's name. Write TSV headers every time. Budget the pulls so the report fits the turn limit.

**Outreach Prep.** First-email drafts for Northway Homes, America Intownhomes (check product type first) and City Choice Homes. Save the draft record outside `briefs/`.

**Skip Tracing.** On hold.
