# Priorities, 2026-12-07 (Monday; unattended cloud run)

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
- Check, Priority dates: pass
- Check, Data health: pass
- Check, Ryan's private app in lock step: pass
- Connectors: HubSpot, Google Sheets, Google Drive, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Keenan's sheet has no update for today's allocation (owner: Keenan).** Pulled whole this morning: Projects & land (7,869 rows) and Builders (1,494 rows) are cell for cell the same as 2026-12-01. The lead tabs are the same as 2026-12-06 (122 new leads, 297 held; Keenan's last edit 2026-12-05 12:41 UTC). Fix: Keenan refreshes the Projects tab, or Ryan triages the 122 leads on the Radar.
- **12 of 14 Rough builders have no day-1 call logged, 2 to 4 business days late (Ben Conte 4 of 5, Mike Lipman 8 of 9).** All 12 are on the Scoreboard's flags with the rep's name. Triple A Homes (Ben) got its call on 2026-12-04, 3 days late. Only Baker Residential (Mike) is on time. Names under "Touches due and overdue" (HubSpot history pull, 2026-12-07).
- **NovaCasa_BellaBrooke_RDU, December's one Project, still reads HOLD with no reason** (HubSpot deal 68837055927, read today). For Gavin.
- **The refill is paused (Ryan, 2026-12-03); no slot was filled.** Ben 5 of 15, Mike 9 of 15: 16 open slots. Waiting with a clear loan check: SSC, Newmark Homes, Level Up Contracting. Sangster is unsure.
- **99 of Keenan's 122 new leads are not on Allocation**, by Ryan's 2026-12-06 rule (triage on the Radar first). The 23 leads live since 2026-12-02 stay. The Radar's triage and loan-request lists are empty: nothing triaged yet. Suggested: Approve 19, Verify 92, Hold 308 (`lead-triage.json`).
- **HubSpot company, deal and status exports for the Call List are copies of 2026-12-04** (a full export did not fit the agent's budget). Phones, emails, history, the board pull and the Scoreboard were read live today.
- Weaver Homes: the Rough tracks id 57101861239, which HubSpot does not return; Michael's 2026-12-01 email sits on 61859839855, so the Loop reads Weaver as untouched (Ron's list, line 1).
- TruForge Homes (Ben's Rough) has no HubSpot company: its touches read "not logged" (Ron's list, line 5).
- Scoreboard: ARM pulls, B2, B3, B5 and older engagement chunks are carried from 2026-12-04; `scoreboard_touches.py` not refreshed. X1 fell to 0 and X2 fell (Mike 251 to 184, Ben 323 to 293) since 2026-12-04, unexplained; the owner-to-blank change is the likely cause, not confirmed.
- Callbacks and the cadence arm cannot be measured: the company properties do not exist (Ron's list, line 3).
- Elementix re-check of 4 Priority projects: nothing changed. Precision clear; Stoneworks and City Choice unsure (no legal entity; Keenan to supply); Sangster unsure (document unlocks are off).
- Outreach Prep: the agent was not started. No builder is new to a Rough or the Call List since 2026-12-04, so no first-email draft is owed; no Gmail draft was created. 14 briefs were re-rendered by `brief_facts.py` from today's call sheets.
- 7 HubSpot matches stay unsure (Concept 8, Windstone, Upright, Brandywine, CW Audubon, Lob West, Victory). 9 project builders are not on Keenan's Builders tab. Eval has 0 labeled rows.
- `scripts/sheet_json_to_csv.py` expects the old 23-column Projects header and fails on Keenan's 31 columns; today's snapshot was converted by code in the run. For the build thread.
- `rules/rep-pages.json` still lists the two old call sheet links; the /daily skill says never publish to them. The newer instruction was followed.
- Rep dashboard database push skipped: no per-rep dashboard is published. Skip Tracing on hold. No new rule row, so no research subagents, dry run or `refute.py`.
- Hard rules kept: nobody contacted, nothing sent, no HubSpot or Google write, nothing in `rules/` changed.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-12-06 "Open slots wait for Monday's allocation with Keenan's updated list", "Keenan's new leads are triaged on the Radar before they reach Allocation"; 2026-12-04 "Engaged or later never enters the Rough"; 2026-12-03 "Remove the automatic fills; pause the refill"). Panel voices are simulated, not evidence.

- **68 ranked rows; 27 builders with a project in its call window; same 251 builders as 2026-12-04.** Nothing new: the sheet did not change.
- **Supply is the problem today.** 16 open slots; 3 loan-clear builders wait (SSC, Newmark, Level Up).
- **Rows I expect Ryan to dispute:**
  - **SSC (rank 2).** Its plan date is 2026-12-15, in the future. Filings-officer voice: a hearing date or a typing slip, not a filing. Keenan to confirm.
  - **JR Homes, Ben Stout, New Home Inc, Stoneworks, Designer Construction, Precision** still rank in a window. All left the Rough (engaged, or removed by Ryan); they are not refill candidates.
  - **Weaver Homes (Mike)** and Ben Stout share one plan filer, "Sandhills Real Estate Development". Developer voice: the filer looks like the land seller. For Keenan's parent-builder map.
- Nothing I would change in the rules today.

## Ryan's note

**Keenan has no updated list for today's allocation: his Projects and Builders tabs are unchanged since 2026-12-01 (owner: Keenan).**

- **What is new:** only his lead tabs, last edited 2026-12-05: 122 new leads, 297 held. 23 are already on Allocation. The other 99 wait for your triage on the Radar (suggested: Approve 19, Verify 92, Hold 308). You have triaged none yet.
- **What moved since Friday (HubSpot):** Ben logged a call (no answer) and 2 emails to Triple A Homes on 2026-12-04. Mike logged nothing on a Rough builder since 2026-12-03. No new reply, no newly engaged builder.
- **Scoreboard headline:** 1 Project to Capital Review in December (NovaCasa_BellaBrooke_RDU, Ben), now on HOLD. November closed at 3. (Scoreboard D1, D3.)

| Rep | Rough slots | Any touch logged | Day-1 call logged | 2+ business days late | Newly engaged |
|---|---|---|---|---|---|
| Ben Conte | 5 of 15 | 2 of 5 (Concept 8, Triple A) | 1 of 5 (Triple A, 3 days late) | 4 | 0 |
| Mike Lipman | 9 of 15 | 6 of 9 (emails; 1 call) | 1 of 9 (Baker Residential) | 8 | 0 |

Source: HubSpot history pull on the 13 Rough company ids since 2026-12-01, pulled 2026-12-07 (`raw/history/*.tsv`; queries printed by `pull_history.py --plan`). TruForge has no company id.

Rough share of logged activity, last 5 business days (`time-split.md`): Mike 11%, Ben 28%, against 55%.

**Decisions, one at a time:**

1. **Fill the open slots today?** 
   - A. Fill 3 now: SSC, Newmark, Level Up (loan check clear). **My pick.**
   - B. Wait for Keenan's refresh.
   - C. Triage the 19 "Approve" leads on the Radar first, request loan checks, fill after.
   - Why A: 16 slots are open and nothing fills while the pause is on. Do C next. Changes my mind: you want the late day-1 calls cleared first.
2. **Speak to both reps about day-1 calls today.** Recommend yes. Evidence: 12 of 14 Rough builders have no call logged; Mike's last logged call is 2026-12-01. Changes my mind: calls are made but not logged, which is the same talk.
3. **NovaCasa on HOLD with no reason.** Recommend: ask Gavin this week.

Also for you:
- [ ] Keenan: refresh date for the Projects tab; confirm SSC's plan date (2026-12-15) (Ryan)
- [ ] Hubler still owns 161 companies in HubSpot: which go blank? (Ryan)

Done on Ron's list: the owner-to-blank list reads applied (40 of 40 sampled companies are Unassigned today).

Rep pages: the sourcing app was republished to the board link (version 82) and your private app in the same step (version 20), rebuilt on the blue-header merge shipped at 11:13 UTC during the run, after 12 of 12 checks passed. The two old call sheet links stay as pointers (`rep-pages.md`).

Tokens: 841,801 fresh tokens for the session when the meter ran (`usage.md`), under the 5M ceiling.

Both reviews (panel, User Experience Lead) did not run on the pages: they are the approved templates rebuilt on today's data, not new copy.

**ONE next step: pick A, B or C on the open slots.**

## Touches due and overdue

Source: HubSpot, 2026-12-07 about 06:15 ET. History pull on the Rough company ids since 2026-12-01 (`raw/history/emails-new.tsv`, `calls-new.tsv`, `meetings-new.tsv`; `builder-history.csv`; `rough-loop-touches.csv`). Loop due days are business days 1, 3, 6, 8, 11, 14 from entry. A missing log counts as not done.

**Overdue two or more business days: 12 builders (Ben Conte 4, Mike Lipman 8), all on the day-1 call. All 12 are on the Scoreboard's flags with the rep's name.**
- **Ben Conte, 4:** Hopper Communities, Concept 8, Niblock Homes (4 days); TruForge Homes (2 days; no HubSpot company).
- **Mike Lipman, 8:** Ascot Homes, Weaver Homes, Durham Building Co, Build Raleigh, Massengill Design-Build, Caruso Homes, RiverWILD (4 days); America Intownhomes (2 days).
- Day-3 email also missing, 2 days late: Hopper, Niblock (Ben); Weaver, Build Raleigh (Mike). Weaver's 2026-12-01 email sits on another record.
- Done late: Triple A Homes (Ben), day-1 call logged 2026-12-04, 3 days late.
- Due today: day-3 email for TruForge (Ben) and America Intownhomes (Mike). Due tomorrow, 2026-12-08: the day-6 call for the eleven 2026-12-01 entries.
- **Pull-backs for Ron: none.** No loop has passed its clock; the first ends 2026-12-21.

Chasing a late rep is Ryan's; no agent messages a rep.

| Rep | Builder | Arm | Entered | Logged since entry (HubSpot) | Steps due by today | Next step | Business days late |
|---|---|---|---|---|---|---|---|
| Ben Conte | Hopper Communities | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: NOT LOGGED, 2 bd late | Day 6 call due 2026-12-08 | 4 |
| Ben Conte | Concept 8 Llc | control | 2026-12-01 | 2026-12-03 email; 2026-12-03 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-03, on time | Day 6 call due 2026-12-08 | 4 |
| Ben Conte | TRIPLE A HOMES INC | loop | 2026-12-01 | 2026-12-04 email; 2026-12-04 email; 2026-12-04 call: No answer | Day 1 call due 2026-12-01: logged 2026-12-04 (No answer), 3 bd late; Day 3 email due 2026-12-03: logged 2026-12-04, 1 bd late | Day 6 call due 2026-12-08 | 3 |
| Ben Conte | Niblock Homes | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: NOT LOGGED, 2 bd late | Day 6 call due 2026-12-08 | 4 |
| Ben Conte | TruForge Homes | loop | 2026-12-03 | not logged (no HubSpot company id on the Rough) | Day 1 call due 2026-12-03: NOT LOGGED, 2 bd late; Day 3 email due 2026-12-07: NOT LOGGED (due today) | Day 6 call due 2026-12-10 | 2 |
| Mike Lipman | Ascot Homes | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | WEAVER HOMES | control | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: NOT LOGGED, 2 bd late | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | DURHAM BUILDING CO LLC | control | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | BUILD RALEIGH, LLC | loop | 2026-12-01 | none logged | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: NOT LOGGED, 2 bd late | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | Massengill Design-Build | control | 2026-12-01 | 2026-12-03 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-03, on time | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | Caruso Homes | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | Baker Residential | control | 2026-12-01 | 2026-12-01 email; 2026-12-01 call: Left voicemail | Day 1 call due 2026-12-01: logged 2026-12-01 (Left voicemail), on time; Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 0 |
| Mike Lipman | RiverWILD | loop | 2026-12-01 | 2026-12-01 email | Day 1 call due 2026-12-01: NOT LOGGED, 4 bd late; Day 3 email due 2026-12-03: logged 2026-12-01, on time | Day 6 call due 2026-12-08 | 4 |
| Mike Lipman | America Intownhomes | loop | 2026-12-03 | none logged | Day 1 call due 2026-12-03: NOT LOGGED, 2 bd late; Day 3 email due 2026-12-07: NOT LOGGED (due today) | Day 6 call due 2026-12-10 | 2 |

### What moved since the previous run

Previous run: 2026-12-06.
- Call List: 68 builders new to the ranked list (Accent Homes, America Intownhomes, Ascot Homes, BUILD RALEIGH, LLC, Baker Residential, Ben Stout Construction, Better Path Homes, CANNON VILLAGE TMT LP, CATES BUILDING INC, CW-Audubon LLC, Caruso Homes, City Choice Homes, Concept 8 Llc, DESIGNER CONSTRUCTION, DIO Custom Homes, DSLD Homes, Exeter Building Company, First America Homes, Four Corners of Charlotte, GARMAN HOMES LLC, GFO Home, Gracepoint Homes, Grand living Homes, HCH SANTA FE LLC, HOMES BY DICKERSON INC, HOWARD STREET CONDOS LP, Homes by Christopher, Hopper Communities, ICG Homes, LLC, J. Patrick Homes, JR Homes, JSJ Builders, LEGACY CUSTOM HOMES INC, Level Up Contracting, Massengill Design-Build, McKee Homes, NEW HOME INC LLC, Newmark Homes, Niblock Homes, North State Development (with Madison Simmons Homes & Communities), Northway Homes, Olympia & Wright Homes, PRECISION CUSTOM HOMES & RENOVATIONS, Partners in Building, Poythress Construction Co., Inc., Prespro Homes, Psalms Fine Homes, Raleigh Custom Homes Inc., Ravenna Homes, Risewell Homes, RiverWILD, Rock Service Station, LLC, SSC, STONEMANOR HOMES, Sanders Custom Builder, Sangster Investments, Scott Lee Homes, Spencer Lane Construction, Stoneworks, Stylecraft, Suwanee Preserve, TRIPLE A HOMES INC, TruForge Homes, Upright Builders, Victory Builders of America, WARDSON CONSTRUCTION INC, WEAVER HOMES, Windstone Crossing Inc); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-23 to 2026-12-07; Michael Lipman: 36 builders touched, 0 meet 6 touches + 3 calls, 35 with no logged call; Ben Conte: 46 builders touched, 0 meet 6 touches + 3 calls, 40 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-15).
Due now (touches short, inside the window): 67 builders (Ben Conte: 40; Michael Lipman: 27). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 213 days ago; quiet > 14 days, re-queued |
| 2 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 3 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 4 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 5 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 7 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 168 days ago; quiet > 14 days, re-queued |
| 8 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 173 days ago; quiet > 14 days, re-queued |
| 9 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 235 days ago; quiet > 14 days, re-queued |
| 10 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 468 days ago; quiet > 14 days, re-queued |
| 11 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 165 days ago; quiet > 14 days, re-queued |
| 12 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 132 days ago; quiet > 14 days, re-queued |
| 13 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Concept 8 Llc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 496 days ago; quiet > 14 days, re-queued |
| 16 | Stoneworks | Ben Conte | 2026-11-16 | today (next touch of 6; window closes 2026-12-07) | inside a 15-business-day window |
| 17 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 146 days ago; quiet > 14 days, re-queued |
| 18 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 130 days ago; quiet > 14 days, re-queued |
| 19 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 20 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 250 days ago; quiet > 14 days, re-queued |
| 22 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 167 days ago; quiet > 14 days, re-queued |
| 23 | Better Path Homes | Ben Conte | 2026-09-28 | today (touch 1 of a new loop) | last touch 2026-09-28, 70 days ago; quiet > 14 days, re-queued |
| 24 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 25 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 690 days ago; quiet > 14 days, re-queued |
| 26 | Olympia & Wright Homes | Ben Conte | 2026-02-23 | today (touch 1 of a new loop) | last touch 2026-02-23, 287 days ago; quiet > 14 days, re-queued |
| 27 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 161 days ago; quiet > 14 days, re-queued |
| 28 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 229 days ago; quiet > 14 days, re-queued |
| 29 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 252 days ago; quiet > 14 days, re-queued |
| 31 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 209 days ago; quiet > 14 days, re-queued |
| 32 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 33 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 167 days ago; quiet > 14 days, re-queued |
| 34 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 49 days ago; quiet > 14 days, re-queued |
| 35 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 36 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 250 days ago; quiet > 14 days, re-queued |
| 37 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 38 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 446 days ago; quiet > 14 days, re-queued |
| 40 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 51 days ago; quiet > 14 days, re-queued |
| 42 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 43 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 44 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 45 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 147 days ago; quiet > 14 days, re-queued |
| 46 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 249 days ago; quiet > 14 days, re-queued |
| 48 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 40 days ago; quiet > 14 days, re-queued |
| 49 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 50 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 51 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 167 days ago; quiet > 14 days, re-queued |
| 53 | DIO Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 47 days ago; quiet > 14 days, re-queued |
| 55 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 405 days ago; quiet > 14 days, re-queued |
| 56 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 58 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 774 days ago; quiet > 14 days, re-queued |
| 59 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 61 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 63 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 147 days ago; quiet > 14 days, re-queued |
| 67 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 68 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 497 days ago; quiet > 14 days, re-queued |

## For each specialist tomorrow

- **Builder Prioritization:** export HubSpot companies and deals fresh (the copies are three runs old); use the saved-result file to parse large pulls.
- **Scoreboard:** re-pull the ARM set and run `scoreboard_touches.py`; explain the X1 and X2 drop.
- **Outreach Prep:** runs when a builder enters a Rough.
- **Skip Tracing:** on hold.
