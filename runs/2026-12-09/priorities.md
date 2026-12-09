# Priorities, 2026-12-09 (Wednesday; unattended cloud run)

## Blocked / flagged

- **Check, One home per fact: FAIL (5), still failing after the retry.** Impression Homes, Kinger Homes, Raleigh Custom Homes, South Creek Construction and TL Hardin Group are in a Rough but on no call sheet (the loader regression below). Today's call sheets are not to be relied on for these 5. **The apps were not republished** (`check_picks.py` also exits 1: Ben's 4 locked engaged builders are picks with no call sheet card). Reps still see the last published version (`rep-pages.md`).
- Checks that passed (15 of 16; Ron's list failed once on format, then passed): Call List, Scoreboard, briefs, The Rough, Ron's list (first run failed on format; fixed and passed), note and dashboard, HubSpot fresh, Elementix, Priority dates, County notes, Data health, lock step, Engagement checks, Triage, Rules.
- Rep dashboards not updated: no per-rep dashboard is published. Allocation stands approved (`rules/rough-approved.json`), refill paused.
- Connectors: HubSpot, Google Sheets, Google Drive, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **5 Rough builders have no card on the board and no call sheet today: Impression Homes (Ben), Kinger Homes, Raleigh Custom Homes, South Creek Construction, TL Hardin Group (Mike).** Riverway Homes (Ben) shows the wrong project: Uptown District instead of Estates at Knoll Street. Cause: since 2026-12-08, `lead_triage.py` attaches a worked builder's lead to its card and drops it from the triage rows. `load_approved.py` reads only the triage rows, so it now says "lead not on Keenan's tabs any more" for 14 of the 19 approved leads and doesn't load their NL- project rows. Not fixed in the run: it's a code change for the build thread. Their 2026-12-07 briefs and their 2026-12-08 Gmail drafts still exist.
- **Keenan's sheet is unchanged.** Projects (7,869 rows), Builders (1,494) and both lead tabs (122 new, 297 held) are cell for cell the same as 2026-12-07. Drive last edit: 2026-12-05 12:41 UTC. Owner: Keenan.
- **Loop overdue 2+ business days (Mike Lipman, 3): Ascot Homes, Caruso Homes, RiverWILD.** All three are on the Scoreboard's flags with Mike's name. Ascot's Day 3 CEO reply (Ryan sends it) is 4 business days late.
- **NovaCasa_BellaBrooke_RDU, December's one Project, still reads HOLD with no reason.** HubSpot deal 68837055927 was read today and last modified 2026-12-08. For Gavin.
- **Ben has 4 engaged builders holding slots until he answers the Quick check:** JR Homes, New Home Inc, Precision Custom Homes, Designer Construction. The shared app's `engage_checks` collection is empty.
- The refill is paused (Ryan, 2026-12-03). Ben has 14 of 15 slots (4 of them locked) and Mike has 15 of 15. No slot was filled. No released pick was waiting: all 20 released picks already carry `loaded_at`.
- Radar: the 10 leads Ryan sent for loan checks on 2026-12-08 were all checked, and all came back CLEAR (`lead-loan-checks-2026-12-09.csv`). The 4 `loan_requests` docs are marked done. Two of the 10 have open land-purchase loans on the site, shown as loan intel: Clear Construction Group (Anchor Loans, $420K) and Speight Built (private lender, $717K). None of the 10 is in the triage Approve list, so none loaded to Allocation. 0 Elementix contact unlocks today (none needed).
- The 2026-12-08 run folder has no priorities, scoreboard or run-status: the morning run of 2026-12-08 left no record. Today compares against 2026-12-07.
- `scripts/time_split.py` crashed on the locked slots (KeyError 'entered'), so there is no `time-split.md` today. `scripts/sheet_json_to_csv.py` still rejects Keenan's 31-column tabs, so projects/builders.csv were copied from the identical 2026-12-07 snapshot. `make_launch_sheets.py` needed `window_rank.py`, which the /daily skill doesn't list; it was run first. All three are for the build thread.
- The HubSpot pull TSVs (history, board, My Projects) were typed out by the pull subagent rather than saved straight from the tool. It fixed two transcription errors and did not diff the rest. My Projects `companies.json` is the tool's wrapper object.
- `conversion.md`'s Blocked lines are script boilerplate that contradicts today's data ("no calls since 2026-09-21"). Today's pull shows Ben with 11 calls and Mike with 1 call this month. Trust the tables.
- Outreach Prep made 1 new unsent Gmail draft with no recipient: Impression Homes (Ben). Caution: HubSpot's "Impression Homes" companies are in Fort Worth TX, not the NC builder. Held: Riverway Homes (already in a live thread, reply 2026-12-07), Raleigh Custom Homes (Disqualified in HubSpot, no card) and SSC (plan date 2026-12-15 is in the future). `hooks.csv` holds only today's 2 rows.
- Scoreboard: X7 returned 25 of 27 names. B2/B3/B5 pre-window sets are carried from 2026-12-07 with their coverage re-checked. Callbacks and cadence arm can't be measured (properties absent). Its Day-1 flags use the older clock (Day 1 = entry date); under Ryan's 2026-12-08 rule a builder with no attempt yet is "not started".
- 6 HubSpot matches stay unsure. 10 project builders are missing from Keenan's Builders tab. The eval has 0 labeled rows.
- Skip Tracing is on hold. No new rule row, so no research subagents, dry run or `refute.py`. The rep dashboard database push was skipped: no per-rep dashboard is published.
- Hard rules kept: nobody was contacted and nothing was sent. No HubSpot or Google write. Nothing in `rules/`, `scripts/` or CLAUDE.md changed. The only writes were to the apps' own databases, as the /daily skill directs: `loan_requests` marked done.

## Strategist pass on today's Call List

Read against `ryan-principles.md`: 2026-12-08 "the Loop starts at the first effort" and "7 touches in 10 business days"; 2026-12-07 "engagement check gates the slot refill"; 2026-12-06 "Open slots wait for Monday's allocation". Panel voices are simulated, not evidence.

- **71 ranked rows; 45 screened in a call window; master ranking 369 builders.** The sheet didn't change, so the ranking moved only on the live HubSpot exports (fresh today, 6,525 companies and 345 deals).
- **Supply isn't the constraint today; follow-through is.** Both Roughs are full or locked. 13 of 29 Rough builders have no logged attempt, and Mike has 3 Loops overdue on follow-up calls.
- **Rows I expect Ryan to dispute:**
  - **SSC** (Mike's Rough): its plan date is 2026-12-15, in the future. Still unconfirmed. Keenan to confirm.
  - **Hopper Communities and Niblock Homes** (Ben, since 2026-12-01): rank 2 and 8, with nothing logged in 6 business days. Under the Loop rule they aren't late, but they're the oldest untouched slots.
- Nothing I would change in the rules today.

## Ryan's note

**Your step: three Day 3 CEO replies. Ascot Homes (Mike) is 4 business days late; Build Raleigh and America Intownhomes (Mike) are due today.**

- **Mike: 3 Loops overdue** on the Day 5 follow-up call (Ascot, Caruso, RiverWILD). He has 1 logged call this month against 55 emails, the last on 2026-12-01.
- **Ben: 4 engaged builders lock 4 slots** until he answers the Quick check (JR Homes, New Home Inc, Precision, Designer Construction).
- **5 of Mike's and Ben's new Rough builders lost their call sheet** to a loader regression (Impression, Kinger, Raleigh Custom, South Creek, TL Hardin). Fix is for the build thread.
- **Scoreboard:** 1 Project to Capital Review in December (NovaCasa_BellaBrooke_RDU, Ben), still on HOLD. November closed at 3. Engagement rate 20.8% pooled (Ben 24.9%, Mike 16.5%; goal 33%).
- Keenan's sheet hasn't changed since 2026-12-05.

| Rep | Rough | Attempt logged | Overdue 2+ bd | Due today | Not started | Newly engaged (MTD, G2d) |
|---|---|---|---|---|---|---|
| Ben Conte | 14 of 15 (4 locked) | 3 of 10 open-loop builders | 0 | 0 | 7 | 10 |
| Mike Lipman | 15 of 15 | 9 of 15 | 3 | 2 (CEO replies) | 6 | 2 |

**Decisions, in order:**
1. **Loader regression: 5 Rough builders without a call sheet.** A: the build thread makes `load_approved.py` read attached leads too (my pick: the reps need the sheets, and the fix is in one loader). B: take the 5 out of the Roughs. C: leave as is. Would change my mind: if those builders already have live threads, B costs nothing.
2. **Mike's call gap.** A: talk to Mike today, and ask for a Day 1 call on his 6 not-started builders this week (my pick: 1 call in 9 days stalls every Loop at Day 5). B: wait for Friday's numbers.
3. **Ben's 4 locked slots.** A: ask Ben to answer the 4 Quick checks today (my pick: it frees 4 slots once the refill resumes). B: leave them locked.

Next step: [ ] Ryan sends the Ascot Homes CEO reply today (owner Ryan, 2026-12-09).

## Touches due and overdue

Source: HubSpot, 2026-12-09 about 06:40 ET (Scoreboard K1/K2 and the history pull on the Rough company ids, read by `rough.py`); `rough-loop-touches.csv`. Clock: 6 efforts in 10 business days, Day 1 = the first logged attempt (Ryan, 2026-12-08). A missing log counts as not done. Control builders run on the rep's own cadence and are never late.

**Overdue 2 or more business days: Mike Lipman, 3 (all on the Scoreboard's flags with his name)**
- Ascot Homes: Day 3 CEO reply due 2026-12-03, not logged, 4 bd late (Ryan sends it). Day 5 call due 2026-12-07, not logged, 2 bd late. Day 6 Email 2 due 2026-12-08, not logged. No call logged at all.
- Caruso Homes: Day 5 call due 2026-12-07, not logged, 2 bd late. Day 6 Email 2 due 2026-12-08, not logged. The Day 3 email was sent 2026-12-08, 3 bd late.
- RiverWILD: same pattern as Caruso.

**Ben Conte: none overdue.**

**Due today**
- Mike: Build Raleigh and America Intownhomes, Day 3 CEO reply (Ryan sends). Both Day 1s were email only (no call logged).

**Done on pace**
- Ben: Riverway Homes (Day 1 call and Email 1 on 2026-12-07; next Email 2 on 2026-12-14) and Triple A Homes (next is the Day 5 call, 2026-12-10).

**Not started (no attempt logged since entry; not late by the Loop rule)**
- Ben, Loop: Hopper Communities and Niblock Homes (since 2026-12-01), TruForge Homes (2026-12-03), Level Up Contracting (2026-12-07).
- Ben, Control: Impression Homes, Partners in Building, Sangster Investments (2026-12-07).
- Mike, Loop: Kinger Homes, Raleigh Custom Homes, South Creek Construction (2026-12-07).
- Mike, Control: Weaver Homes (2026-12-01; his email sits on another HubSpot record, Ron item 1), SSC, TL Hardin Group (2026-12-07).

**Pull-backs for Ron: none.** No Loop has passed its clock; the earliest ends 2026-12-14.

Chasing a late rep is Ryan's job; no agent messages a rep.

## For each specialist tomorrow
- **Builder Prioritization:** save the lead tabs under the file names `lead_triage.py` reads, so it can use today's snapshot. Keep pulling the HubSpot exports live.
- **Scoreboard:** count Loop lateness from the first attempt (Ryan, 2026-12-08), not from entry. Leave the Day-1 flag to the Strategist's file until the build thread changes ARM-C.
- **Outreach Prep:** append to `hooks.csv` instead of overwriting it. Check the HubSpot company's town before drafting (Impression Homes).
- **Pulls:** save TSVs straight from the tool output, with no retyping.
