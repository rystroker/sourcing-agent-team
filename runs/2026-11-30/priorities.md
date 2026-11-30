# Priorities, 2026-11-30 (Monday; unattended cloud run)

## Blocked / flagged

- **Rep dashboards not updated: allocation not approved.** No `rules/rough-approved.json` exists; `rough.py` printed "allocation not approved: no slots filled". No `cadence-arms.csv` was written and no builder was dealt by this run. The reps hold the launch call sheets built on 2026-11-29 (Ben 20, Mike 9; `launch/README.md`); the allocation meeting is on Ryan's calendar for 10:00 today.
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- The Scoreboard specialist stopped at its 40-turn limit after the pull, build and render. The screen is complete; its hand note and check were written by the Strategist from the rendered data, and the specialist's own check of each raw file's row count was not reported.
- Cleanup not finished: Homebuilder-tagged companies still owned are Ben 746, Michael 753, Christopher Hubler 346, the same as 2026-11-29 (query under Ryan's note). Nothing in HubSpot shows Ron's owner clears applied.
- Calls: 0 outbound calls logged this month by either rep (last logged call Michael 2026-09-21, Ben 2026-10-14; `scoreboard.md`). The Loop needs 3 logged calls per builder.
- Callbacks cannot be measured: HubSpot has no `callback_date` or `call_outcome` company property (only `latest_call_outcome`).
- Skip Tracing on hold (Ryan, 2026-11-27): no contacts.
- Keenan's sheet is still the 24 Nov snapshot (2,930 and 1,494 rows live, unchanged): no new filings can be shown. The wider lot band (5 or more, no upper limit) has no data behind it until Keenan widens the Projects tab.
- Call List: HubSpot names, lifecycle and deals come from the 2026-11-28 export after live totals matched (6,519 companies, 222 deals); owners were checked live today for the 108 matched and land builders (one change: River Rock Communities, Ben to no owner).
- Two HubSpot matches are unsure and wait for Ron: Windstone Crossing Inc (ranked #5), Victory Builders of America.
- Briefs: one new brief (Hopper Communities) as a file and one unsent Gmail draft with no recipient (id r8221319692775671991); four carried from 2026-11-29. Contacts are HubSpot records only, unverified. Hopper: the Sam Newell land is under contract per a HubSpot note of 2026-11-04, so the opener asks who holds the filing; the contact Bart Hopper is marked Disqualified; the local area name "Matthews" is the town (medium confidence).
- No new dashboard row today, so no research subagents, no dry run and no `refute.py` run; rows are carried.
- `conversion.md`: `reply-rate-by-touches.json` is absent, so the by-touches table is not shown.
- `strategist_status.py` still prints "recommended cadence, not approved" on the Overdue block and "Outreach Prep: no output" (it looks for briefs/README.md; the briefs are in briefs/INDEX.md). Both are stale script wording, for the build session.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-11-30 "Timely prospects only", "Who owns a builder", "One In the window group"; 2026-11-29 "A builder in doubt never reaches a rep") and the panel (simulated voices, not evidence).

- **The Call List order and the allocation board order now differ.** The Call List is ranked by the approved urgency score; the board Ryan takes into the 10:00 meeting is ordered by call window (a trial, `dryruns/window-ranking/`, to be read on 2026-12-29). I expect Ryan to ask which one the reps follow. Until he decides, the board is the meeting's order and the Call List is the record of the approved rule. I change nothing.
- **#1 Hopper Communities** (plan filed 2026-09-30, 20 lots, 9 projects on the sheet) is on Ben's launch sheet. Its last builder engagement on record is 2025-08-12, so under "nine quiet months blanks it" its owner goes blank (on Ron's list) and it is not warm. Land-developer voice: the Sam Newell land is under contract per a HubSpot note of 2026-11-04, so Hopper may not hold title yet; the brief asks, it does not assert. Agrees it ranks.
- **#2 GFO Home** (Michael's, last touch 2026-11-24): 10 of 11 lots carry Prosperity Bank lot loans. Lot loans are intel, not a drop. It is not on Mike's launch sheet (`launch/mike.html`); the launch README gives phone-ready builders as the limit. CFO voice: lot loans do not fund the houses; agrees it ranks.
- **#3 Garman Homes** is on Ben's launch sheet in The Rough bucket; last builder engagement 2025-02-13, owner to blank on Ron's list.
- **#4 McVaugh Custom Homes** is not in HubSpot and **#5 Windstone Crossing Inc** has an unsure match with 0 of 23 lots permitted: neither can reach a rep until Ron settles the record (builder in doubt).
- Robuck Homes left the ranked list: its three Houston plans are held as builder unverified (rules v2026-11-29.2) until Keenan names the filer.
- Nothing I would change in the rules today.

## Ryan's note

**Rep dashboards not updated: allocation not approved.** Nothing was dealt by this run. The picks from today's 10:00 allocation meeting are what the first allocation waits for.

What moved (pull-through first): nothing since 2026-11-29. Month to date: 3 Projects to Capital Review (2 of the 3 are dated 11-01 and are now Lost/Dead or HOLD), 6 Project submissions (Michael 5, Ben 1), 3 Deals at LOI Issued (`scoreboard.md`, queries D1, D3, D4, D7, D8). No call, email or meeting was logged by either rep on 11-28 or 11-29. One company entered Engaged under Ben (7 to 8, G2d).

Per rep, from HubSpot (`scoreboard.md`):
| Rep | Homebuilder-tagged companies owned | Engaged now | Touches MTD | Calls logged MTD | Builders in a 15-business-day window | Meeting 6 touches + 3 calls | Launch-sheet builders (Loop day 1 today) |
|---|---|---|---|---|---|---|---|
| Ben Conte | 746 | 24 | 100 | 0 | 28 | 0 | 20 |
| Michael Lipman | 753 | 11 | 83 | 0 | 25 | 0 | 9 |

Query, 2026-11-30: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' GROUP BY hubspot_owner_id` (Christopher Hubler 346, no owner 2,414). Loops open and past the clock, conversion over the last three loops, and level: not measurable, because no loop has been allocated or closed.

Who is overdue: nobody by two or more days. The launch sheets start today, and the earliest 15-business-day window in the Scoreboard pull closes 2026-12-09. 46 builders are short of touches inside their window (Ben 27, Michael 19). Chasing is yours; I message no rep.

Decisions, in order (one at a time):
1. **After the 10:00 meeting, paste the picks.** I then approve the allocation through you, the sheets are rebuilt from the picks, and the owner changes go to Ron. Recommend the reps pick first from "In the window" (13 builders) before the other groups: it is the only group with a dated reason to call now. Changes my mind: too few of those 13 have a phone or email on record to fill a day, then the infill builders come next.
2. **Which order the reps follow from tomorrow: the call-window order (trial) or the approved urgency score.** Recommend the call-window order for the rep lists while the trial runs, with the read on 2026-12-29 as set. Evidence: your own question on 2026-11-30 ("why are we prioritizing builders who don't have an immediately live deal"); no outcome data yet for either order. Changes my mind: reply and submission rates by group on 2026-12-29.
3. **Ask Ron to create `callback_date` and `call_outcome` on companies.** Recommend yes; carried from 2026-11-29. Without them callbacks are unmeasured.

Carried, not re-argued: dashboard row F (15 per rep, rolling) still waits for a tick.

Today's deal: none by this run. Set under the delegation, reported not asked: size 15 per rep and cap 5 a day for the team, unchanged.

Tokens: 627,344 fresh tokens for the session when metered, before the final files (`usage.md`, session meter).

## Touches due and overdue

Source: HubSpot, read 2026-11-30 06:10 ET (`get_crm_objects` on COMPANY for the 29 launch-sheet company ids, property `notes_last_contacted`; file `launch-loop-touches.csv`), and the Scoreboard cadence table (queries K1, K2). A missing log counts as not done.

**Overdue two or more days: none.** No pull-backs for Ron: no loop has passed its clock (no loop was allocated before today).

**Launch-sheet builders, Loop day 1 due today (call).** None was logged when read, which is before the working day; tomorrow's run counts any still unlogged as one day late, and from Wednesday they go on the Scoreboard flags with the rep's name.

| Rep | Builder | Bucket | HubSpot last contacted | Touch due | Logged | Status |
|---|---|---|---|---|---|---|
| Ben Conte | Stoneworks | Warm | 2026-11-16 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | JSJ Builders | Warm | 2026-10-21 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Ben Stout Construction | Warm | 2026-09-16 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | DSLD Homes | Warm | 2026-10-28 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Copper Builders | Warm | 2026-08-03 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Riverway Homes | Warm | 2026-11-24 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Garman Homes | Rough | 2026-04-16 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Hopper Communities | Rough | 2026-05-08 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | McKee Homes | Rough | 2026-05-12 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | ICG Homes, LLC | Rough | 2025-10-28 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Caruso Homes | Rough | 2026-10-19 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Brookline Homes | Rough | 2026-07-08 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | RiverWILD | Rough | 2026-06-23 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | MTY Builders | Rough | 2026-11-24 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Four Corners of Charlotte | Rough | 2025-07-29 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Gracepoint Homes | Rough | 2026-04-01 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Precision Custom Homes | Rough | not logged | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Pacesetter Homes | Rough | 2025-09-15 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Spencer Lane Construction | Rough | 2025-07-28 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Ben Conte | Scott Felder Homes | Rough | 2026-04-28 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | Baker Residential | Warm | 2026-04-22 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | Northway Homes | Warm | 2026-10-17 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | Newmark Homes | Rough | 2026-06-22 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | Sitterle Homes | Rough | 2026-02-03 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | Ascot Homes | Rough | 2026-06-25 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | North State Development (with Madison Simmons Homes & Communities) | Rough | 2026-07-13 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | J. Patrick Homes | Rough | 2026-03-30 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | HHHunt | Rough | 2026-07-08 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |
| Michael Lipman | America Intownhomes | Rough | 2026-07-30 | 2026-11-30, Loop day 1 (call) | no | due today, not overdue |

**Builders already inside a 15-business-day window (Scoreboard), touches short:** Ben Conte 27, Michael Lipman 19; names and due dates in `scoreboard.md`, Cadence, and every builder in `scoreboard-data.json`.

### What moved since the previous run

Previous run: 2026-11-29.
- Michael Lipman: touches 83 -> 83, replies 16 -> 16, new_builders 5 -> 5, engaged_entered 6 -> 6, submissions 5 -> 5, capital_review 2 -> 2
- Ben Conte: touches 100 -> 100, replies 72 -> 72, new_builders 24 -> 24, engaged_entered 7 -> 8, submissions 1 -> 1, capital_review 1 -> 1
- Call List: 1 builders new to the ranked list (Windstone Crossing Inc); 1 left it (Robuck Homes).

### Overdue (Scoreboard cadence table; approved cadence, Ryan 2026-11-28, Option A)

Window 2026-11-16 to 2026-11-30; Michael Lipman: 25 builders touched, 0 meet 6 touches + 3 calls, 25 with no logged call; Ben Conte: 28 builders touched, 0 meet 6 touches + 3 calls, 28 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-09).
Due now (touches short, inside the window): 46 builders (Ben Conte: 27; Michael Lipman: 19). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 206 days ago; quiet > 14 days, re-queued |
| 2 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 3 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 228 days ago; quiet > 14 days, re-queued |
| 4 | McVaugh Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 5 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |

Note: "Touch due: today" is what the Loop would say if these builders were allocated. Only Hopper and Garman are on a rep's launch sheet.

## Per specialist: what to do differently tomorrow

**Builder Prioritization.** Rules as they stand. Tomorrow, check for the picks file from the allocation meeting before building; if the Strategist has passed a touch-due list, show it as tier 2. Say "Robuck held: builder unverified" on the list so its absence is explained.

**Scoreboard.** Finish inside the turn limit: do the pull through the Haiku subagents your file describes and write the note and check before any extra query. From tomorrow, read `launch-loop-touches.csv` builders against logged calls and put any launch-sheet touch two or more days late on the flags with the rep's name.

**Outreach Prep.** Briefs only for builders new to the ranked list; drafts with no recipient until an allocation is approved. Carry the Hopper title question until a deed answers it.

**Skip Tracing.** On hold.
