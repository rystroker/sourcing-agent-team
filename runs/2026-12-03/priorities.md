# Priorities, 2026-12-03 (Thursday; unattended cloud run)

## Blocked / flagged

- Check, Builder Prioritization: Call List: pass
- Check, Scoreboard: pass
- Check, Outreach Prep: briefs: FAIL on the first check (2 findings), pass after the retry
- Check, The Rough: FAIL on the first check (2 findings), pass after the retry
- Check, Strategist: Ron's list: pass
- Check, Strategist: note and dashboard: pass (the first check ran before this note was written)
- Check, One home per fact: FAIL on the first check (2 findings), pass after the retry
- **What failed and what the retry did.** The first refill put SSC LLC (Ben) and Deep Roots Group LLC (Mike) into a Rough. Both are bare LLC names not yet mapped to a builder, which Ryan's 2026-12-01 rule holds. The refill read yesterday's held-name list, because today's list (`launch/unmapped-entities.csv`) is only built by the board step that runs after it. `rough.py` was run once more after the board was rebuilt: both are out, the call sheets, board and briefs were rebuilt, and their two briefs were moved to `briefs/held/`. No rep page was published with either builder on it. For the Agent Architecture thread: the morning order needs the held-name list built before the refill.
- **This overrides part of Ryan's 2026-12-02 go-live ("the 9 fill open slots"):** 6 of the 9 new-lead builders filled a slot, 2 are held as bare LLCs (SSC LLC, Deep Roots Group LLC), and Pinnacle Homes USA did not fill (stale filing, as the thread predicted). Decision 2 on the note.
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Two or more days late on the Loop day-1 call (due 2026-12-01): 15 builders.** Ben Conte 7, Mike Lipman 8. Names under "Touches due and overdue"; all 15 are on the Scoreboard's flags with the rep's name.
- **Keenan's sheet was not re-pulled today.** The Projects and Builders tabs used for the Call List are copies of the 2026-12-02 snapshot (itself matching 2026-11-30); only the "just new project leads" tab was read live (23 leads, same as yesterday). The grid sizes are unchanged (7,869 and 1,494 rows), but a changed cell would not show.
- Call List: HubSpot company, deal and status exports are again copies of 2026-11-30, with one live row added (Durham Building Co LLC). Phones and emails were read live for 108 company ids. 7 HubSpot matches stay unsure (Concept 8, Windstone, Upright, Brandywine, CW Audubon, Lob West, Victory). 9 builders from the new-leads tab are not on Keenan's Builders tab. Eval has 0 labeled rows.
- Loan check on the new-lead builders was by entity name only (the leads carry no coordinates): Sangster Investments, Better Path Homes and Olympia & Wright Homes read "unsure" and are in Ben's Rough with that flag (a flag, never a hold: Ryan, 2026-11-27). All loan results are a stopgap until Keenan's mortgage-check system.
- **Three new Rough builders have no HubSpot company** (TruForge Homes, Level Up Contracting, DIO Custom Homes). Their touches cannot be measured until the records exist. This run writes nothing to HubSpot (Ron's list, line 3).
- Outreach Prep: 7 unsent first-email drafts created with no recipient (`email-drafts.md`). Not drafted: Better Path Homes and Olympia & Wright Homes (no contact on record and the builder-to-project link is not confirmed), SSC LLC and Deep Roots Group LLC (held). It created one draft for Deep Roots and deleted it itself when the check named the builder as held. Its record lists Sangster under Mike and Level Up under Ben; after the retry Sangster is Ben's and Level Up is Mike's (the drafts carry no recipient, so nothing else changes). Six builders from 2026-12-02 still have no draft for doubt (Caruso, Hopper, JR Homes, Weaver, Durham, PresPro). Its check of existing Gmail drafts read the first 50 only.
- Northway Homes: `hooks.csv` is keyed to the Kentberry site; the draft and the Rough slot are Grier Meadows, as Ryan set on 2026-12-02.
- **Conversion read:** `strategist_conversion.py` stopped on today's `reply-rate-by-touches.json`, which the Scoreboard step wrote with no data in it (its own problems list: no touch files). I renamed that empty file to `reply-rate-by-touches.empty.json` and re-ran; `conversion.md` is written without the by-touches table, as on 2026-12-02. No script was edited.
- Scoreboard: the pre-window first-touch sets (B2, B3, B5 and Ben's B3c, B3d, B5a-d), C3 for Michael, engagement chunks before 2026-11-30 and rows before 2026-12-02 in E1, E2, C1, M1, K1, K2 were carried from the 2026-12-02 pull. Everything else was pulled live.
- **For Gavin:** NovaCasa_BellaBrooke_RDU (Ben) entered New Submission, Capital Review and LOI Issued all on 2026-12-01; it is the whole December headline. ModaHomes_ConservancyGilbert_CHI (now Lost/Dead) and WickendenPartners_Facility_CLT (HOLD) both show New Submission and Capital Review on 2026-11-01.
- Weaver Homes still has three HubSpot ids; the Rough tracks one HubSpot does not return (Ron's list, line 1).
- Builders in doubt inside the Rough (carried): Caruso Homes, Triple A, Baker Residential, Hopper, Weaver, Durham Building Co, PresPro. New today: TruForge Homes (Outreach Prep found a deed from Olympia & Wright LLC to Gaddis Bros on the plat site; the tie to TruForge is through one person's name).
- Rep dashboard database push skipped: no per-rep dashboard is published (`surfaces.md` lists only drafts with sample data). Feed files were written; comparables skipped (no comparables.csv).
- Callbacks and the cadence arm cannot be measured: the company properties do not exist (Ron's list, line 2).
- Skip Tracing on hold (Ryan, 2026-11-27).
- No new rule row on the dashboard, so no research subagents, no rule dry run and no `refute.py` run. `dryruns/window-ranking/` is the board's input (`window_rank.py`), not a rule change.
- `rules/assumptions.md` A20 still reads 10 to 70 lots (the rule is 5 or more since 2026-11-30). This run edits nothing in `rules/`.
- The owner-to-blank master list (1,298 companies) goes blank tomorrow, Friday 2026-12-04, by default, through Ryan's access. Not applied by this run.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-02 "Keenan's 'just new project leads' tab: stage mapping approved" and "New leads go live from the 2026-12-03 run"; 2026-12-01 "Bare LLC names are filtered until mapped to a builder" and "Only builders with a project in its call window fill a Rough slot automatically"; 2026-11-30 "Timely prospects only"; 2026-11-29 "A builder in doubt never reaches a rep") and the panel (simulated voices, not evidence).

- **70 ranked rows; 32 builders in a call window; 26 are in a Rough after today's refill.** Keenan's new-leads tab went live and is what moved the count from 21 to 32. Not placed: SSC LLC and Deep Roots Group LLC (held names), Rock Service Station, LLC (held name), Ben Stout Construction (not in HubSpot, loan check unsure), Pinnacle Homes USA and Nest (stale filing). 4 slots stay open (Ben 2, Mike 2).
- **Rows I expect Ryan to dispute:**
  - **Sangster Investments and Better Path Homes (Ben).** Their plats are 121 and 128 days past the typical first permit with no permit on record. They are "in window" by the approved mapping, but they are the oldest plats in either Rough. CFO voice: at four months past, the construction loan is either placed or the project is stalled; no finding on record for either builder. The rep's first question settles it.
  - **Level Up Contracting and DIO Custom Homes (Mike), Olympia & Wright Homes (Ben).** Mapped as "plan approved, window open now" (Ryan, 2026-12-02); the construction window opens at the plat, which is not recorded. DIO's site plan approval is dated 2025-03-20, 20 months ago. Developer voice: an approval that old with no plat can mean the plan lapsed; no data on record.
  - **TruForge Homes (Ben).** The plat site was deeded by Olympia & Wright LLC to Gaddis Bros Property Holdings (Elementix deed, read by Outreach Prep). TruForge and Olympia & Wright Homes are both in Ben's Rough on neighbouring Concord sites; they may be one relationship. Filings-officer voice: the builder on the plat is the entity, not the brand; for Keenan's parent-builder map.
  - **Better Path Homes reads 6 - Customer in HubSpot (owner Ben Conte).** A customer is not a new prospect; it sits in a Rough slot because the Rough is filled from projects, not lifecycle. Sales-manager voice: fine if Ben treats it as a warm call, wrong if it is counted as a cold engagement in the split test.
- **JR Homes left Ben's Rough as engaged** (connected call 2026-12-02, HubSpot disposition Connected). It is the first engagement out of the Rough. Yesterday's doubt stands (not confirmed that the Georgia owner runs the NC company); the call is the place that was settled, and nothing in HubSpot says how.
- Caruso Homes still strains "a builder in doubt never reaches a rep" (decision 3, carried).
- Nothing I would change in the rules today. One process fix for the build thread: build the held-name list before the refill.

## Ryan's note

**One Project to Capital Review in December so far: NovaCasa_BellaBrooke_RDU, Ben's** (`scoreboard.md`, D1, D3). Unchanged since yesterday. It is also the month's one Project submission and one Deal at LOI Issued, all dated 2026-12-01, so Gavin should confirm the dates. November closed at 3.

What moved on 2026-12-02 (HubSpot; E1, E2, C1, M1): Ben sent 6 emails and logged 3 calls, 3 replies. Michael sent 10 emails, logged no call and 2 meetings, 2 replies; none of his 10 emails went to a Rough builder (K1).

**First engagement from the Rough: JR Homes (Ben), a connected call on 2026-12-02.** It moves to the Corral and its slot was refilled today.

The Rough, from HubSpot (ARM-E, ARM-C, ARM-R, ARM-M, ARM-D pulled today on every Rough company id since 2026-11-30):

| Rep | Slots filled | Added today | Carried builders with any touch logged | Day-1 call logged | Two or more days late | Newly engaged |
|---|---|---|---|---|---|---|
| Ben Conte | 13 of 15 | Better Path Homes, TruForge Homes, Sangster Investments, Olympia & Wright Homes | 2 of 10 (New Home Inc, JR Homes) | 2 of 10, both a day late | 7 | 1 (JR Homes) |
| Mike Lipman | 13 of 15 | Level Up Contracting, DIO Custom Homes | 7 of 11 (emails) | 1 of 11 (Baker Residential) | 8 | 0 |

Who is overdue, two or more days (day-1 call due 2026-12-01, nothing logged as a call; a missing log counts as not done):
- **Ben Conte, 7:** Stoneworks, Precision Custom Homes & Renovations, Hopper Communities, Concept 8, Triple A Homes, Designer Construction, Niblock Homes. None has a touch of any kind.
- **Mike Lipman, 8:** Ascot Homes, Weaver Homes, Durham Building Co, Caruso Homes, RiverWILD, PresPro (an email each on 2026-12-01, no call), Build Raleigh and Massengill Design-Build (no touch of any kind).
All 15 are on the Scoreboard's flags with the rep's name. Chasing is yours; I message no rep.

Share of logged activity on Rough builders, last 5 business days (`time-split.md`): Mike 11% (1 call and 6 emails), Ben 17% (3 calls and 4 emails), against the 55% prospecting share. One window only; the Rough is three days old.

Decisions, in order (one at a time):
1. **Speak to both reps today about the day-1 calls.** Recommend yes. Evidence: 15 of the 18 builders whose day-1 call was due 2026-12-01 have no call logged two days later; Ben started yesterday (3 calls, one connected, one engagement), Mike has logged one call since the Rough began and sent yesterday's 10 emails elsewhere. Changes my mind: calls are being made and not logged, which is the same conversation (every call logged with a disposition; Ryan, 2026-11-28).
2. **SSC LLC and Deep Roots Group LLC: keep them held as bare LLC names, or name the builder so they fill a slot.** Recommend hold until mapped; the tab itself names who is behind each (Stancil Services; Daniel Owen and Christopher Castano, also Castano Design Build), so one line from you or Keenan releases them. Evidence: your 2026-12-01 rule holds bare LLCs; your 2026-12-02 "1" expected all 9 to fill. SSC's plan filing is also dated 2026-12-15, after today, and its window opens 2027-02-06. Changes my mind: you say the go-live yes was meant to override the held-name rule for this tab.
3. **Caruso Homes: keep in Mike's Rough or hold as builder unverified** until Keenan names who holds Copia Pines (carried). Recommend hold; it is the Robuck rule (2026-11-29). Changes my mind: a deed or plat naming Caruso.

Carried: Weaver's three HubSpot records (Ron, line 1); the three company properties (Ron, line 2); which order the reps follow (call-window trial; read 2026-12-29); the owner-to-blank list goes blank tomorrow, Friday 2026-12-04, by default.

Outreach Prep today: 26 briefs rendered from the rebuilt call sheets (no openers), 2 held; 7 new unsent first-email drafts with no recipient (City Choice, Northway, America Intownhomes, TruForge, Level Up, Sangster, DIO); 2 new builders not drafted for doubt (Better Path, Olympia & Wright).

Rep pages republished after the checks passed (`rep-pages.md`): the shared call sheet, Ben's pointer page and the allocation board, charted at today. Both reviews (panel, User Experience Lead) did not run on these pages this morning: they are the approved templates rebuilt on today's data, not new copy.

Today's allocation, by the standing approval (Ryan, 2026-12-01, `rules/rough-approved.json`): six slots filled as above, one refill for JR Homes's slot. Rough 15 per rep, no daily cap; unchanged. Arms: `cadence-arms.csv` (12 loop, 14 control).

Tokens: 704,768 fresh tokens for the session when metered, before the final files (`usage.md`, session meter).

## Touches due and overdue

Source: HubSpot, 2026-12-03 about 06:10 ET. Scoreboard ARM pulls (sent emails, outbound calls, incoming emails, meetings and deals on the Rough company ids since 2026-11-30; the query is the first line of each `scoreboard-raw/ARM-*.tsv`; `rough-loop-touches.csv`) and the history pull (`raw/history/*.tsv`). Loop due days are business days 1, 3, 6, 8, 11, 14 from entry. A missing log counts as not done.

**Overdue two or more days: 15 builders (Ben Conte 7, Mike Lipman 8), all on the day-1 call. All 15 are on the Scoreboard's flags.** One day late: City Choice Homes (Ben), Northway Homes and America Intownhomes (Mike). The day-3 email is due today for the 18 builders that entered on 2026-12-01. No pull-backs for Ron: no loop has passed its clock (the first ends 2026-12-21).

| Rep | Builder | Arm | Logged since 2026-11-30 (HubSpot) | Status today | Days late |
|---|---|---|---|---|---|
| Ben Conte | NEW HOME INC LLC | loop | 2026-12-02 3 emails; 2026-12-02 call: No answer; 2026-12-02 call: Left voicemail | Day-1 call logged 2026-12-02 (1 day late; no answer, voicemail); Day 3 email due 2026-12-03 (3 emails logged 2026-12-02) | 1 |
| Ben Conte | Stoneworks | control | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | JR Homes | loop | 2026-12-02 email; 2026-12-02 call: Connected | Day-1 call logged 2026-12-02 (1 day late; Connected); Day 3 email due 2026-12-03 (email logged 2026-12-02) | 1 |
| Ben Conte | PRECISION CUSTOM HOMES & RENOVATIONS | control | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | Hopper Communities | loop | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | Concept 8 Llc | control | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | TRIPLE A HOMES INC | loop | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | DESIGNER CONSTRUCTION | control | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Ben Conte | Niblock Homes | loop | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | Ascot Homes | loop | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | WEAVER HOMES | control | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | Rock Service Station, LLC | loop | n/a | removed from Mike's Rough 2026-12-01; not counted | 0 |
| Mike Lipman | DURHAM BUILDING CO LLC | control | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | Massengill Design-Build | control | no | Day-1 call not logged, 2 days late; no touch of any kind logged; Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | Caruso Homes | loop | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | Baker Residential | control | 2026-12-01 email; 2026-12-01 call: Left voicemail | Day-1 call logged 2026-12-01 (voicemail, on time); Day 3 email due 2026-12-03 | 0 |
| Mike Lipman | RiverWILD | loop | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Mike Lipman | PresPro Homes & Neighborhoods | control | 2026-12-01 email | Day-1 call not logged, 2 days late (email logged 2026-12-01, not the call); Day 3 email due 2026-12-03 | 2 |
| Ben Conte | City Choice Homes | control | no | Day-1 call not logged, 1 day late (entered 2026-12-02); no touch of any kind logged | 1 |
| Mike Lipman | Northway Homes | loop | no | Day-1 call not logged, 1 day late (entered 2026-12-02); no touch of any kind logged | 1 |
| Mike Lipman | America Intownhomes | control | no | Day-1 call not logged, 1 day late (entered 2026-12-02); no touch of any kind logged | 1 |
| Ben Conte | Better Path Homes | loop | n/a (entered today; HubSpot company 39089794081) | Day 1 call is today, 2026-12-03 | 0 |
| Ben Conte | TruForge Homes | control | n/a (entered today; HubSpot company not created) | Day 1 call is today, 2026-12-03 | 0 |
| Ben Conte | Sangster Investments | loop | n/a (entered today; HubSpot company 39089855536) | Day 1 call is today, 2026-12-03 | 0 |
| Ben Conte | Olympia & Wright Homes | control | n/a (entered today; HubSpot company 20564796596) | Day 1 call is today, 2026-12-03 | 0 |
| Michael Lipman | Level Up Contracting | loop | n/a (entered today; HubSpot company not created) | Day 1 call is today, 2026-12-03 | 0 |
| Michael Lipman | DIO Custom Homes | control | n/a (entered today; HubSpot company not created) | Day 1 call is today, 2026-12-03 | 0 |

JR Homes left Ben's Rough today (engaged 2026-12-02); its row is its last. Weaver Homes: the email is on id 61859839855; ids 56012774916 and 57101861239 show no touch.

### What moved since the previous run

Previous run: 2026-12-02.
- Michael Lipman: touches 16 -> 26, replies None -> None, new_builders 4 -> 4, engaged_entered 1 -> 1, submissions 0 -> 0, capital_review 0 -> 0
- Ben Conte: touches 6 -> 15, replies 0 -> None, new_builders 1 -> 2, engaged_entered 2 -> 6, submissions 1 -> 1, capital_review 1 -> 1
- Call List: 9 builders new to the ranked list (Better Path Homes, DIO Custom Homes, DURHAM BUILDING CO LLC, Deep Roots Group LLC, Level Up Contracting, Olympia & Wright Homes, SSC LLC, Sangster Investments, TruForge Homes); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-16 to 2026-12-03; Michael Lipman: 35 builders touched, 0 meet 6 touches + 3 calls, 34 with no logged call; Ben Conte: 40 builders touched, 0 meet 6 touches + 3 calls, 38 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-09).
Due now (touches short, inside the window): 63 builders (Ben Conte: 36; Michael Lipman: 27). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | SSC LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 2 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 3 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 209 days ago; quiet > 14 days, re-queued |
| 4 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 5 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 164 days ago; quiet > 14 days, re-queued |
| 6 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 231 days ago; quiet > 14 days, re-queued |
| 8 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 128 days ago; quiet > 14 days, re-queued |
| 9 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 161 days ago; quiet > 14 days, re-queued |
| 13 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 464 days ago; quiet > 14 days, re-queued |
| 14 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 492 days ago; quiet > 14 days, re-queued |
| 15 | Stoneworks | Ben Conte | 2026-11-16 | today (next touch of 6; window closes 2026-12-07) | inside a 15-business-day window |
| 16 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 142 days ago; quiet > 14 days, re-queued |
| 17 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 169 days ago; quiet > 14 days, re-queued |
| 18 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 246 days ago; quiet > 14 days, re-queued |
| 20 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 163 days ago; quiet > 14 days, re-queued |
| 21 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 686 days ago; quiet > 14 days, re-queued |
| 23 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 157 days ago; quiet > 14 days, re-queued |
| 24 | Better Path Homes | Ben Conte | 2026-09-28 | today (touch 1 of a new loop) | last touch 2026-09-28, 66 days ago; quiet > 14 days, re-queued |
| 25 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 26 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 126 days ago; quiet > 14 days, re-queued |
| 27 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 225 days ago; quiet > 14 days, re-queued |
| 28 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 29 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 248 days ago; quiet > 14 days, re-queued |
| 30 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 205 days ago; quiet > 14 days, re-queued |
| 31 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 246 days ago; quiet > 14 days, re-queued |
| 34 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 35 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 45 days ago; quiet > 14 days, re-queued |
| 36 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 163 days ago; quiet > 14 days, re-queued |
| 38 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 442 days ago; quiet > 14 days, re-queued |
| 40 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 41 | Olympia & Wright Homes | Ben Conte | 2026-02-23 | today (touch 1 of a new loop) | last touch 2026-02-23, 283 days ago; quiet > 14 days, re-queued |
| 42 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 143 days ago; quiet > 14 days, re-queued |
| 45 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 245 days ago; quiet > 14 days, re-queued |
| 47 | Deep Roots Group LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 36 days ago; quiet > 14 days, re-queued |
| 49 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 47 days ago; quiet > 14 days, re-queued |
| 50 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 163 days ago; quiet > 14 days, re-queued |
| 54 | DIO Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | DURHAM BUILDING CO LLC | Michael Lipman | 2026-12-01 | today (next touch of 6; window closes 2026-12-22) | inside a 15-business-day window |
| 56 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 43 days ago; quiet > 14 days, re-queued |
| 57 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 401 days ago; quiet > 14 days, re-queued |
| 58 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 60 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 770 days ago; quiet > 14 days, re-queued |
| 61 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 67 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 143 days ago; quiet > 14 days, re-queued |
| 69 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 493 days ago; quiet > 14 days, re-queued |
| 70 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |


## For each specialist tomorrow

- **Builder Prioritization:** re-pull the Projects and Builders tabs (two days on a copy now); if the pull cannot fit, say which rows were checked. Add a touches-due section to the Call List instead of a "re-queued" flag. Keep reading the new-leads tab live.
- **Scoreboard:** do not write `reply-rate-by-touches.json` when its inputs are missing (it stopped the conversion script today). Keep the Loop-late flags by rep; from tomorrow the day-3 email can be two days late as well.
- **Outreach Prep:** first-email drafts for any builder that enters a Rough tomorrow; Better Path and Olympia & Wright once a contact and the builder-to-project link are on record. Check all Gmail draft pages, not the first 50.
- **Skip Tracing:** on hold (Ryan, 2026-11-27).
- **User Experience Lead:** not run today; no page or copy changed, only data.
