# Priorities, 2026-12-04 (Friday; unattended cloud run)

## Blocked / flagged

- Check, Builder Prioritization: Call List: pass
- Check, Scoreboard: pass
- Check, Outreach Prep: briefs: pass
- Check, The Rough: pass
- Check, Strategist: Ron's list: pass
- Check, Strategist: note and dashboard: pass
- Check, One home per fact: pass
- Check, HubSpot fresh (history and board pulled today): pass
- Check, Elementix (every Priority project loan-screened): pass
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Two or more business days late on the Loop day-1 call: 16 builders (Ben Conte 7, Mike Lipman 9).** Fifteen have no call logged at all; Ben's Precision Custom Homes call was logged 2026-12-03, two days late. Names under "Touches due and overdue"; all 16 are on the Scoreboard's flags with the rep's name. Of the 23 Rough builders, 4 have any call logged (New Home Inc, Precision, JR Homes, Baker Residential) (HubSpot, ARM-C and the history pull, 2026-12-04).
- **The month's one Project is now on HOLD.** NovaCasa_BellaBrooke_RDU (Ben) entered New Submission, Capital Review and LOI Issued on 2026-12-01 and reads HOLD today, with no reason on record (Scoreboard D3, D8, pulled today). The Scoreboard's "Engaged to Project submissions" line still shows it as LOI Issued, because that set (D4) was carried from an earlier pull; the HOLD reading is the live one. For Gavin.
- **The owner-to-blank master list (1,298 companies) was due to go blank today, Friday 2026-12-04, by default, through Ryan's access. Not applied:** an unattended run writes nothing to HubSpot. It needs an attended session with Ryan's yes.
- **The refill is paused (Ryan, 2026-12-03).** No slot was filled today: Ben 11 of 15, Mike 12 of 15. Six builders with a project in its call window sit outside a Rough, waiting for Ryan's picks: SSC, Level Up Contracting, Olympia & Wright Homes, Newmark Homes, Better Path Homes (loan check clear) and Sangster Investments (unsure).
- **Rep pages: the app was republished; the two old call sheet links were left as they are.** `rules/rep-pages.json` still tells the run to publish the shared call sheet to Mike's old link and a pointer page to Ben's, while the /daily skill (step 1a5, Ryan 2026-12-03) says the board link now holds the app and a call sheet is never published to the old links again. This run followed the newer instruction and changed nothing in `rules/`. For the Agent Architecture thread: bring `rules/rep-pages.json` in line. Detail in `rep-pages.md`.
- **Keenan's Projects and Builders tabs were not re-pulled again** (third day on a copy; the grids are unchanged at 7,869 and 1,494 rows, but a changed cell would not show). The new-leads tab was read live: 23 rows, all matching yesterday on builder, stage, date and lots.
- Call List: HubSpot company, deal and status exports are copies of 2026-12-03; phones and emails were read live. The Call List's own text still says "Tier 2 is empty: the Strategist has passed no list yet"; that line is stale script text, tier 2 holds the 23 Rough builders. 7 HubSpot matches stay unsure (Concept 8, Windstone, Upright, Brandywine, CW Audubon, Lob West, Victory). 9 project builders are not on Keenan's Builders tab. Eval has 0 labeled rows. Builder Prioritization repaired 16 rows of the seeded loan file in today's copy (text in the lots-financed column stopped the build); the original text is kept in the note column.
- Board HubSpot pull: 3 of 3 queries ran (81 companies, 399 contacts, none truncated). The saved contacts file is 34 bytes shorter than HubSpot reported; the row count matches. HubSpot did not return Weaver Homes (57101861239), as before.
- Elementix re-check of 4 Priority projects (step 1a4): Hopper clear; City Choice Homes and Stoneworks still unsure (no legal entity found; Keenan to give the legal name or parcel); Sangster still unsure (one open Builders Capital loan on 409 Church St N; the deed of trust would say which lots). Nothing changed since 2026-12-03. Document unlocks stay off in Elementix. All loan results are a stopgap until Keenan's mortgage-check system.
- **Three Rough builders carry no HubSpot company id in the Rough file** (Ben Stout Construction, TruForge Homes, JR Homes), so the Loop table reads them as "not logged". JR Homes does have a record (31650454351) with Ben's connected call and email of 2026-12-02; Ryan picked it back into Ben's Rough on 2026-12-03.
- Outreach Prep: no draft created today. Every Rough builder either has an unsent first-email draft or is held for doubt: Ben Stout Construction (its plan is filed under "Sandhills Real Estate Development", the same name as Weaver's project, and that entity sold land to another builder in October), Hopper, JR Homes, Weaver, Durham Building Co, PresPro, Caruso. All 4 pages of Gmail drafts were read; no duplicates. 23 briefs rendered from today's call sheets; brief and call sheet aligned, 0 findings.
- Northway Homes: the Rough slot is Grier Meadows (P-37119-00091, Ryan 2026-12-02), `hooks.csv` uses the Call List's site (P-37119-00097), and the board files it under "No date on record".
- PresPro Homes & Neighborhoods (Mike's Rough) sits in the board's "Probably too late" group with no loan check run.
- Scoreboard: its agent stopped at its turn limit once and was resumed; its own check is partly done (two screen numbers were not re-derived a second time). Older rows of the tail pulls, the pre-window first-touch sets (B2, B3, B5), older engagement chunks and D4 were carried from 2026-12-03. `reply-rate-by-touches.json` was not written (inputs missing), so the conversion read has no by-touches table.
- Callbacks and the cadence arm cannot be measured: the company properties do not exist (Ron's list, line 2).
- Rep dashboard database push skipped: no per-rep dashboard is published. Feed files were written; comparables skipped (no comparables.csv).
- Skip Tracing on hold (Ryan, 2026-11-27).
- No new rule row on the dashboard, so no research subagents, no rule dry run and no `refute.py` run. `dryruns/window-ranking/` is the board's input, not a rule change.
- `rules/assumptions.md` A20 still reads 10 to 70 lots (the rule is 5 or more since 2026-11-30). This run edits nothing in `rules/`.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-03 "Remove the automatic fills; pause the refill", "Plat in review is a dated signal", "'In the window' becomes three Priority groups by loan check", "Building projects need more loan certainty before a call", "Loan in place shows the lender; Caruso stays"; 2026-12-01 "Bare LLC names are filtered until mapped to a builder"; 2026-11-30 "Timely prospects only") and the panel (simulated voices, not evidence).

- **69 ranked rows; 27 builders with a project in its call window** (32 on yesterday's morning list; the drop is Ryan's 2026-12-03 dated-step rule, not a change in filings). On the board: 20 Priority Projects (loan check clear) and 7 Priority UNCLEAR LOAN. 21 of the 27 are in a Rough.
- **One new name on the ranked list: SSC, at rank 1.** It is yesterday's "SSC LLC" shown without its suffix, because Keenan's tab confirms the builder (the 2026-12-03 fix). 15 lots, plan dated 2026-12-15, loan check keep at 0.9: five First Citizens loans on the entity, all on Stough Rd warehouses, none on the site, which has been held without a loan since 2021. Not in HubSpot. Deep Roots Group has no call window (plan filed 2025-08-04) and sits in Next up.
- **Rows I expect Ryan to dispute:**
  - **SSC at rank 1.** Its plan date is eleven days in the future. Filings-officer voice: a date after today is a scheduled hearing or a typing slip, not a filing; for Keenan to confirm before a rep calls on it.
  - **Northway Homes (Mike).** In the Rough on Grier Meadows by Ryan's own word (2026-12-02); the board files it under "No date on record". The slot is Ryan's call and stands.
  - **PresPro (Mike).** The board reads "Probably too late" with no loan check run, and the launch sheet leaves it out as "no project worth calling about on record" (7 of 10 lots sold at Aberdeen). It is one of Ryan's 2026-11-30 picks. Sales-manager voice: a slot spent on a sold-out site is a slot not spent on SSC or Newmark.
  - **Ben Stout Construction (Ben) and Weaver Homes (Mike) show the same plan,** "Sandhills Real Estate Development", and Elementix shows that entity selling land to a third builder in October. One project is on two reps' lists and may belong to neither builder. Developer voice: the plan filer here looks like the land seller. For Keenan's parent-builder map.
  - **JR Homes (Ben)** was engaged on 2026-12-02 (connected call) and is back in the Rough by Ryan's pick; it sits in the control arm of the split test as if it were a cold builder.
- Caruso Homes stays in Mike's Rough (Ryan, 2026-12-03); that decision is closed.
- Nothing I would change in the rules today.

## Ryan's note

**The flow, sheet to Deal (first Friday table; `flow-table.md`).**

| Stage | Today | Source |
|---|---|---|
| Builders on Keenan's sheet | 1,493 | sheet snapshot |
| With a qualifying project (5+ lots, plat or plan) | 253 | candidates.csv |
| Project in its call window | 27 | call-list.csv |
| With a direct contact on record | 27 | board (HubSpot and Keenan's tab) |
| Loan check clear | 18 | call-list.csv |
| In a rep's Rough | 23 | rough-state.json |
| Rough builders touched this week | 11 | HubSpot history pull |
| Rough builders engaged this week | 1 | HubSpot history pull |
| Project submissions, December | 1 | Scoreboard D2 |
| Projects to Capital Review, December | 1 | Scoreboard D1 |
| Deals (LOI Issued), December | 1 | Scoreboard D7 |

**Narrowest stage: qualifying project to call window, 253 to 27 (11%).** There is no earlier table to compare with. The next module is supply: dates on Keenan's undated plats and plans are what move a builder into a window. The second-narrowest is inside our own walls: 23 builders in a Rough, 11 touched, 6 called.

**One Project to Capital Review in December so far, and it went on HOLD: NovaCasa_BellaBrooke_RDU, Ben's** (Scoreboard D1, D3, D8, pulled today). It was LOI Issued yesterday. No reason is on record. November closed at 3.

What moved on 2026-12-03 (HubSpot; E1, E2, C1, M1): Ben sent 11 emails and logged 1 call, with 3 incoming emails on sourcing-flagged companies. Michael sent 7 emails and logged no call and no meeting. On Rough builders that day: Ben a call (voicemail) and an email to Precision Custom Homes and two emails to Concept 8; Michael one email to Massengill.

The Rough, from HubSpot (ARM pulls and the history pull on every Rough company id since 2026-11-30, pulled today):

| Rep | Slots filled | Builders with any touch logged | Day-1 call logged | Two or more business days late | Newly engaged since yesterday |
|---|---|---|---|---|---|
| Ben Conte | 11 of 15 | 4 of 11 (New Home Inc, Precision, Concept 8, JR Homes) | 3 of 11 (New Home Inc and JR Homes a day late, Precision two days late) | 7 | 0 |
| Mike Lipman | 12 of 15 | 8 of 12 (emails; one call) | 1 of 12 (Baker Residential) | 9 | 0 |

Who is overdue, two or more business days, all on the day-1 call (a missing log counts as not done):
- **Ben Conte, 7:** Stoneworks, Hopper Communities, Concept 8, Triple A Homes, Designer Construction, Niblock Homes (three days, no call logged); Precision Custom Homes (call logged 2026-12-03, two days late).
- **Mike Lipman, 9:** Ascot Homes, Weaver Homes, Durham Building Co, Build Raleigh, Massengill Design-Build, Caruso Homes, RiverWILD, PresPro (three days, no call logged); Northway Homes (two days).
All 16 are on the Scoreboard's flags with the rep's name. Chasing is yours; I message no rep. No loop has passed its clock, so there are no pull-backs for Ron (the first ends 2026-12-21).

Share of logged activity on Rough builders, last 5 business days (`time-split.md`): Mike 12%, Ben 24%, against the 55% prospecting share. One window only.

Decisions, in order (one at a time):
1. **Speak to both reps today about the day-1 calls.** Recommend yes. Evidence: four days into the Loop, 4 of 23 Rough builders have any call logged (New Home Inc, Precision, JR Homes, Baker Residential; history pull); Mike has logged one call since the Rough began. Changes my mind: the calls are being made and not logged, which is the same conversation (every call logged with a disposition; Ryan, 2026-11-28).
2. **Fill the 7 open slots from the board, or lift the refill pause.** Recommend you pick today from the five loan-clear builders waiting on the board: SSC, Level Up Contracting, Olympia & Wright Homes, Newmark Homes, Better Path Homes. Sangster stays unsure until its deed of trust is read. Evidence: Ben has 4 open slots and Mike 3; nothing fills while the pause is on. Changes my mind: you want the reps to clear the late day-1 calls before they get more builders.
3. **The owner-to-blank list (1,298 companies) was due today by your default.** Recommend applying it in an attended session today; this run cannot write to HubSpot. Changes my mind: you want to wait until the picks with Ben and Mike are done.

Also for you: ask Gavin or Ben why NovaCasa went on HOLD the day after terms; and ask Keenan about SSC's plan date (2026-12-15, in the future).

Carried: Weaver's three HubSpot records (Ron, line 1); the three company properties (Ron, line 2); which order the reps follow (call-window trial; read 2026-12-29); the stronger loan check for Building projects (your next decision from the 2026-12-03 panel).

Outreach Prep today: 23 briefs rendered from the rebuilt call sheets (no openers); no new first-email draft (none was owed; seven builders stay undrafted for doubt, Ben Stout Construction is the new one).

Rep pages: the sourcing app (Allocation and Call Sheets) was republished to the board link after the checks passed, version 60, on today's HubSpot pulls. The two old call sheet links were left as pointers (`rep-pages.md`).

Tokens: 1,000,998 fresh tokens for the session at the time the meter ran (`usage.md`), under the 5M ceiling. The ceiling's review was set for today, 2026-12-04: 1.5 times the largest metered run is yours to set.

Both reviews (panel, User Experience Lead) did not run on the pages this morning: they are the approved templates rebuilt on today's data, not new copy.

## Touches due and overdue

Source: HubSpot, 2026-12-04 about 06:10 ET. Scoreboard ARM pulls (sent emails, outbound calls, incoming emails, meetings and deals on the Rough company ids since 2026-11-30; the query is the first line of each `scoreboard-raw/ARM-*.tsv`; `rough-loop-touches.csv`) and the history pull (`raw/history/*.tsv`). Loop due days are business days 1, 3, 6, 8, 11, 14 from entry. A missing log counts as not done.

**Overdue two or more business days: 16 builders (Ben Conte 7, Mike Lipman 9), all on the day-1 call. All 16 are on the Scoreboard's flags.** One day late on the day-1 call: Ben Stout Construction, JR Homes, TruForge Homes (Ben), America Intownhomes, City Choice Homes (Mike), all entered 2026-12-03; the three of Ben's carry no HubSpot company id in the Rough file, so a logged call would not show. One day late on the day-3 email: Stoneworks, Hopper, Triple A, Designer Construction, Niblock (Ben), Build Raleigh (Mike). Northway's day-3 email is due today. The day-6 call is due Tuesday 2026-12-08 for the 2026-12-01 entries. No pull-backs for Ron: no loop has passed its clock (the first ends 2026-12-21).

| Rep | Builder | Arm | Entered | Logged since 2026-11-30 (HubSpot) | Steps due by today | Next step | Business days late |
|---|---|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | 2026-12-01 | 2026-12-02 email; 2026-12-02 email; 2026-12-02 email; 2026-12-02 call: Left voicemail; 2026-12-02 call: No answer | Day 1 call due 2026-12-01: logged 2026-12-02 (Left voicemail), 1 bd late | Day 3 email due 2026-12-03: logged 2026-12-02, on time | Day 6 call due 2026-12-08 | 1 |
| Ben Conte | Stoneworks | control | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | Ben Stout Construction | loop | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 1 bd late | Day 3 email due 2026-12-07 | 1 |
| Ben Conte | PRECISION CUSTOM HOMES & RENOVATIONS | control | 2026-12-01 | 2026-12-03 email; 2026-12-03 call: Left voicemail | Day 1 call due 2026-12-01: logged 2026-12-03 (Left voicemail), 2 bd late | Day 3 email due 2026-12-03: logged 2026-12-03, on time | Day 6 call due 2026-12-08 | 2 |
| Ben Conte | Hopper Communities | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | Concept 8 Llc | control | 2026-12-01 | 2026-12-03 email; 2026-12-03 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-03, on time | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | TRIPLE A HOMES INC | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | DESIGNER CONSTRUCTION | control | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | Niblock Homes | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | JR Homes | control | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 1 bd late | Day 3 email due 2026-12-07 | 1 |
| Ben Conte | TruForge Homes | loop | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 1 bd late | Day 3 email due 2026-12-07 | 1 |
| Mike Lipman | Ascot Homes | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | WEAVER HOMES | control | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | Northway Homes | loop | 2026-12-02 | none logged | Day 1 call due 2026-12-02: NOT LOGGED, 2 bd late | Day 3 email due 2026-12-04: NOT LOGGED (due today) | Day 6 call due 2026-12-09 | 2 |
| Mike Lipman | DURHAM BUILDING CO LLC | control | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: NOT LOGGED, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | Massengill Design-Build | control | 2026-12-01 | 2026-12-03 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-03, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | Caruso Homes | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | Baker Residential | control | 2026-12-01 | 2026-12-01 email; 2026-12-01 call: Left voicemail | Day 1 call due 2026-12-01: logged 2026-12-01 (Left voicemail), on time | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 0 |
| Mike Lipman | RiverWILD | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | PresPro Homes & Neighborhoods | control | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 3 bd late | Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 3 |
| Mike Lipman | America Intownhomes | loop | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 1 bd late | Day 3 email due 2026-12-07 | 1 |
| Mike Lipman | City Choice Homes | control | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 1 bd late | Day 3 email due 2026-12-07 | 1 |

### What moved since the previous run

Previous run: 2026-12-03.
- Michael Lipman: touches 26 -> 33, replies None -> None, new_builders 4 -> 5, engaged_entered 1 -> 1, submissions 0 -> 0, capital_review 0 -> 0
- Ben Conte: touches 15 -> 27, replies None -> None, new_builders 2 -> 3, engaged_entered 6 -> 7, submissions 1 -> 1, capital_review 1 -> 1
- Call List: 1 builders new to the ranked list (SSC); 2 left it (Deep Roots Group LLC, SSC LLC).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-16 to 2026-12-04; Michael Lipman: 36 builders touched, 0 meet 6 touches + 3 calls, 35 with no logged call; Ben Conte: 43 builders touched, 0 meet 6 touches + 3 calls, 40 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-09).
Due now (touches short, inside the window): 65 builders (Michael Lipman: 27; Ben Conte: 38). Names in scoreboard.md, Cadence.


### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 2 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 3 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 210 days ago; quiet > 14 days, re-queued |
| 4 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 5 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 165 days ago; quiet > 14 days, re-queued |
| 7 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 162 days ago; quiet > 14 days, re-queued |
| 9 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 232 days ago; quiet > 14 days, re-queued |
| 10 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 465 days ago; quiet > 14 days, re-queued |
| 11 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 129 days ago; quiet > 14 days, re-queued |
| 12 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 170 days ago; quiet > 14 days, re-queued |
| 15 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 493 days ago; quiet > 14 days, re-queued |
| 16 | Stoneworks | Ben Conte | 2026-11-16 | today (next touch of 6; window closes 2026-12-07) | inside a 15-business-day window |
| 17 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 143 days ago; quiet > 14 days, re-queued |
| 18 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 20 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 127 days ago; quiet > 14 days, re-queued |
| 21 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 247 days ago; quiet > 14 days, re-queued |
| 22 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 164 days ago; quiet > 14 days, re-queued |
| 23 | Better Path Homes | Ben Conte | 2026-09-28 | today (touch 1 of a new loop) | last touch 2026-09-28, 67 days ago; quiet > 14 days, re-queued |
| 24 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 687 days ago; quiet > 14 days, re-queued |
| 25 | Olympia & Wright Homes | Ben Conte | 2026-02-23 | today (touch 1 of a new loop) | last touch 2026-02-23, 284 days ago; quiet > 14 days, re-queued |
| 26 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 158 days ago; quiet > 14 days, re-queued |
| 27 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 28 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 226 days ago; quiet > 14 days, re-queued |
| 29 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 249 days ago; quiet > 14 days, re-queued |
| 31 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 206 days ago; quiet > 14 days, re-queued |
| 32 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 247 days ago; quiet > 14 days, re-queued |
| 35 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 36 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 46 days ago; quiet > 14 days, re-queued |
| 37 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 164 days ago; quiet > 14 days, re-queued |
| 39 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 443 days ago; quiet > 14 days, re-queued |
| 40 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 42 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 48 days ago; quiet > 14 days, re-queued |
| 45 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 144 days ago; quiet > 14 days, re-queued |
| 46 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 246 days ago; quiet > 14 days, re-queued |
| 48 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 37 days ago; quiet > 14 days, re-queued |
| 49 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 164 days ago; quiet > 14 days, re-queued |
| 53 | DIO Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | DURHAM BUILDING CO LLC | Michael Lipman | 2026-12-01 | today (next touch of 6; window closes 2026-12-22) | inside a 15-business-day window |
| 55 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 44 days ago; quiet > 14 days, re-queued |
| 56 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 402 days ago; quiet > 14 days, re-queued |
| 57 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 59 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 771 days ago; quiet > 14 days, re-queued |
| 60 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 144 days ago; quiet > 14 days, re-queued |
| 68 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 494 days ago; quiet > 14 days, re-queued |
| 69 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |


## For each specialist tomorrow

- **Builder Prioritization:** re-pull the Projects and Builders tabs (three days on a copy); if the pull cannot fit, verify a named sample of rows live and say which. Label tier 2 "touch due", not "re-queued", and drop the stale "Tier 2 is empty" line from Blocked / flagged. Write the new-leads raw file from the live read, not a copy.
- **Scoreboard:** finish inside the turn limit: carry more, pull less (the pre-window sets do not change while the window start stays 2026-10-05). Pull D4 live so the submissions line agrees with D3 and D8. Read JR Homes on company 31650454351. Keep the Loop-late flags by rep; the day-6 call falls due Tuesday 2026-12-08.
- **Outreach Prep:** a first-email draft for any builder Ryan picks into a Rough; Ben Stout Construction once Keenan says whose plan "Sandhills Real Estate Development" is.
- **Skip Tracing:** on hold (Ryan, 2026-11-27).
- **User Experience Lead:** not run today; no page or copy changed, only data.
