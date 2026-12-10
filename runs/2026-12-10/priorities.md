# Priorities, 2026-12-10 (Thursday; unattended cloud run)

## Blocked / flagged

- **Elementix contact file not committed** (Ryan, 2026-12-10: A). The first push was refused for carrying contact details. `lead-contacts-elementix.csv` and today's unlock-log rows stay out of the repo, so tomorrow's run must re-read today's 15 contacts free from Elementix before `load_approved.py`.

- **Worker checks: 22 of 22 pass** (`checks.md`, final run). Note and dashboard failed on the first pass only because they were not written yet. Every check passes: Call List, Scoreboard, briefs, The Rough, Ron's list, One home per fact, HubSpot fresh, Elementix, Priority dates, County notes, Data health, lock step, Engagement checks, Triage, Rules, Rules schema, Funnel log, Pulls, One build, Engaged, HubSpot link.
- **Yesterday's loader fault is cleared:** every Rough builder has a call sheet, and `check_picks.py` reports the picks and the call sheets aligned (Mike 17, Ben 19). One leftover: Kinger Homes (Mike) reads "not briefed: no call sheet yet" beside a brief for "Kinger Development Group (Kinger Homes)", likely the same builder under two names.
- **Apps built, not published from this run.** Since 2026-12-09 the hourly Publisher task is the only publisher (`reference/app-threads.md`). It picks up `runs/2026-12-10/launch/` once this run is on main. Rep dashboards not updated: no per-rep dashboard is published. Allocation stands approved (`rules/rough-approved.json`); refill paused since 2026-12-03.
- Connectors: HubSpot, Google Sheets, Google Drive, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- **Mike Lipman: 3 Loops have a rep step overdue 2+ business days** (Ascot Homes, Caruso Homes, RiverWILD; Day 5 call 3 bd late; Ascot's Day 6 Email 2 2 bd late). All three are on the Scoreboard's flags with Mike's name.
- **Scoreboard corrected:** its first render flagged Baker Residential and Durham Building Co as late. Both are Control-arm builders (own cadence, never late), and the render read yesterday's arms file. The Strategist replaced the two flag lines from today's `rough-state.json`.
- **Rough slots on the wrong HubSpot company:** Impression Homes (Ben) tracks 44952823968, Impression Homes of Fort Worth TX, not the NC builder. Weaver Homes (Mike) tracks 56012774916 (Mars, Pennsylvania), while Mike's work sits on 61859839855 (Fayetteville NC). Both are on Ron's list (items 1 and 15).
- **Both December Capital Review records are dead or parked:** NovaCasa_BellaBrooke_RDU is HOLD with no reason (last modified 2026-12-09). TNGCommunities_CeresChattahoochee_ATL entered Capital Review 2026-12-09 and reads Lost/Dead. For Gavin.
- **Keenan's sheet is unchanged** since 2026-12-05 (Drive last edit 12:41 UTC). Today's snapshot is a copy of 2026-12-09. Owner: Keenan.
- HubSpot company and builder-deal exports for the Call List are copies of 2026-12-09: a 6.5k-row export is too large per query. The lead, phone, board, history, My Projects, Rough activity and Scoreboard pulls were live today.
- Builder Prioritization merged 92 missing loan-decision rows from 2026-12-09 into today's `decisions-loan.csv` by hand (data only; no script edited): `load_approved.py` writes that file first, so `build_call_list` skipped its seed. For the build thread.
- Verify rule: facts were gathered for 15 leads (2 Approve: LEMA Properties, LKI Realty; 13 clear path). 167 leads have no facts yet ("facts not gathered today"). Chapter Investments HTX V is UNCLEAR: two open RBI Private Lending loans on all 16 lots.
- Elementix Priority re-checks: all 14 re-screened, no result changed, none dropped (`decisions-loan.csv`, `loan-clarity.csv`).
- Elementix contact lookups (Ryan, 2026-12-09: loan CLEAR / NO ADDRESS first, up to 25 a day): about 38 of the 107 queued leads examined; 7 free re-reads, 11 paid unlocks (cap 25). 15 leads have a usable phone or email (2 marked unverified: CSC Group, Almont Homes). 22 have none or a wrong-person match; 2 paid jobs (Aeric Oaks, Ultramar) were still running, so re-read them free tomorrow. The lookups finished after `load_approved.py` ran, so these contacts reach the Allocation Pool on tomorrow's run (`lead-contacts-elementix.csv`).
- Outreach Prep: no Rough builder is new (refill paused), so no new draft. Nothing was sent. 25 briefs were re-rendered from today's call sheets. Held as before: Riverway (live thread), SSC (filing date 2026-12-15 is in the future).
- Engagement checks: the shared app's `engage_checks` is empty, so Ben's 3 locked slots stay locked (Riverway Homes, JR Homes, Designer Construction).
- Released picks: none waiting (every released pick already has `loaded_at`).
- `conversion.md`'s Blocked lines are script boilerplate that contradicts today's data ("no calls since 2026-09-21"). Trust the tables. `strategist_status.py`'s next-touch table uses the retired 6-in-15 cadence and HubSpot owners, not the Rough. Use "Touches due and overdue" below.
- 5 HubSpot matches are still unsure (Impression, Skyline, Brandywine, CW Audubon Two, Victory Builders). 26 project builders are missing from Keenan's Builders tab. The eval has 0 labeled rows.
- Skip Tracing is on hold. No new rule row, so no research subagents, no dry run and no `refute.py`.
- Hard rules kept: nobody was contacted and nothing was sent. No HubSpot or Google write. Nothing in `rules/`, `scripts/` or CLAUDE.md was changed. Reads only from the apps' databases.

## Strategist pass on today's Call List

Read against `ryan-principles.md`: 2026-12-08 "the Loop starts at the first effort" and "7 touches in 10 business days"; 2026-12-07 "engagement check gates the slot refill"; 2026-12-09 "Rule decides, you review exceptions".

- **86 ranked, 58 screened, master ranking 386.** Movement came from the Radar (42 approved leads loaded; 34 in the Allocation Pool), not from Keenan, whose sheet hasn't changed.
- **Supply still isn't the constraint; calls are.** Mike logged 3 calls this month against 58 emails, and his Rough share of time is 19% against a 55% target.
- **Rows I expect Ryan to dispute:**
  - **SSC** (Mike): plan date 2026-12-15 is in the future. Unconfirmed.
  - **Impression Homes** (Ben): its HubSpot record is the Fort Worth builder, so any touch Ben logs there is on the wrong company.
- Nothing I would change in the rules today.

## Ryan's note

**Mike's 3 oldest Loops (Ascot, Caruso, RiverWILD) need their Day 5 calls today. Their clocks end 2026-12-14.**

- **Mike:** Day 5 call 3 business days late on all 3. Not one of the 3 has a logged call (Ascot's 12-09 call has no direction, so it doesn't count). 3 calls vs 58 emails this month.
- **Your CEO replies:** 8 read overdue (Ascot, Caruso, RiverWILD 5 bd; NEW HOME INC 4 bd; Triple A 2 bd; Build Raleigh, America Intownhomes, TruForge 1 bd).
- **Ben:** nothing overdue on his side. 3 slots locked until he answers the Quick check.
- **Scoreboard:** 2 Projects to Capital Review in December (+1). Neither is live: NovaCasa is on HOLD and TNG Communities is Lost/Dead. Engagement rate 20.8% (Ben 24.9%, Mike 16.5%; goal 33%).
- **Verify rule:** Verify rule: 42 approved (34 to Allocation, 8 need a contact, 0 stay on the Radar), 15 held, 106 waiting on fixes (`radar-loaded.json`, `verify/verdicts.csv`). Only 7 of the 42 were approved by the rule itself today.
- Keenan's sheet: unchanged since 2026-12-05. Owner Keenan; fix: send the new filings.

| Rep | Rough | Overdue 2+ bd (rep) | CEO reply overdue (Ryan) | Not started | Calls / emails MTD |
|---|---|---|---|---|---|
| Ben Conte | 14 of 15 (3 locked) | 0 | 3 | 7 | 11 / 36 |
| Mike Lipman | 14 of 15 | 3 | 5 | 3 | 3 / 58 |

**Decisions, in order:**
1. **Mike's call gap.** A: talk to Mike today and ask for the 3 Day 5 calls (my pick: 3 calls in 10 days stalls every Loop before Day 10). B: wait for Friday's numbers. Would change my mind: Mike says he calls but doesn't log, which makes it Ron's item 14.
2. **The CEO replies.** A: send the 8 today (my pick: they're your step, and they keep the Loops green). B: drop Day 3 from the Loop until Ron's CEO mailbox (item 7) exists, so the dots stop reading red.
3. **Lift the refill pause?** A: keep it paused until Mike's Loops are back on pace (my pick). B: lift it for Ben only (0 overdue, 1 open slot).

Next step: [ ] Ryan talks to Mike about the Day 5 calls on Ascot, Caruso and RiverWILD (owner Ryan, 2026-12-10).

## Touches due and overdue

Source: HubSpot rough-activity pull, 2026-12-10 about 05:40 ET (calls and emails since 2026-12-01 on every Rough company), read by `rough.py` into `rough-state.json`; `rough-loop-touches.csv` via `rough_kpi.loop_status`. Clock: 7 touches in 10 business days, Day 1 = the first logged attempt (Ryan, 2026-12-08). A missing log counts as not done. Control builders run on the rep's own cadence and are never late.

**Overdue 2+ business days, rep's step: Mike Lipman, 3 (all on the Scoreboard's flags with his name)**
- Ascot Homes: Day 5 call due 2026-12-07, 3 bd late. Day 6 Email 2 due 2026-12-08, 2 bd late. Day 8 call due today. No call logged at all (the 12-09 call has no direction).
- Caruso Homes: Day 5 call due 2026-12-07, 3 bd late. Day 8 call due today. Email 2 was sent 2026-12-08.
- RiverWILD: same as Caruso.

**Overdue, Ryan's Day 3 CEO reply:** Ascot, Caruso, RiverWILD (due 2026-12-03, 5 bd); NEW HOME INC LLC, Ben (due 2026-12-04, 4 bd); TRIPLE A HOMES INC, Ben (due 2026-12-08, 2 bd); BUILD RALEIGH and America Intownhomes, Mike, and TruForge Homes, Ben (due 2026-12-09, 1 bd).

**Overdue 1 business day:** none on a rep's step.

**Due today**
- Ben: TRIPLE A HOMES INC, Day 5 follow-up call.
- Mike: Ascot, Caruso, RiverWILD, Day 8 follow-up call.

**On pace:** Mike: Kinger Homes (Day 1 call and email 2026-12-09). Ben: TruForge Homes (rep steps done; only Ryan's CEO reply is late).

**Not started (no attempt logged; not late by the Loop rule)**
- Ben, Loop: Hopper Communities, Niblock Homes, Level Up Contracting. Ben, Control: Impression Homes, Partners in Building, Sangster Investments, Concept 8.
- Mike, Loop: South Creek Construction. Mike, Control: Weaver Homes (his work is on another HubSpot record; Ron item 1) and SSC.

**Pull-backs for Ron: none.** No Loop has passed its clock. The earliest (Ascot, Caruso, RiverWILD) end 2026-12-14.

Chasing a late rep is Ryan's job; no agent messages a rep.

## For each specialist tomorrow
- **Builder Prioritization:** seed `decisions-loan.csv` from yesterday before `load_approved.py` runs (or ask the build thread to order it), and work down the 167 Verify leads with no facts. Read the loans at the site, not only per-entity counts.
- **Scoreboard:** run after `rough.py`, or read today's `rough-state.json`, so Control-arm builders are never flagged late.
- **Outreach Prep:** read every page of Gmail drafts before deciding a builder has none.
- **Pulls:** keep saving straight from the tool output.

## Script blocks (`strategist_status.py`)

### What moved since the previous run

Previous run: 2026-12-09.
- Michael Lipman: touches 56 -> 61, replies None -> None, new_builders 7 -> 8, engaged_entered 2 -> 2, submissions 0 -> 0, capital_review 0 -> 0
- Ben Conte: touches 46 -> 47, replies None -> None, new_builders 6 -> 6, engaged_entered 10 -> 10, submissions 1 -> 1, capital_review 1 -> 2
- Call List: 0 builders new to the ranked list (none); 3 left it (DSLD Homes, First America Homes, GFO Home).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-23 to 2026-12-10; Michael Lipman: 50 builders touched, 0 meet 6 touches + 3 calls, 47 with no logged call; Ben Conte: 48 builders touched, 0 meet 6 touches + 3 calls, 40 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-15).
Due now (touches short, inside the window): 82 builders (Michael Lipman: 41; Ben Conte: 41). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 216 days ago; quiet > 14 days, re-queued |
| 2 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 52 days ago; quiet > 14 days, re-queued |
| 3 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 178 days ago; quiet > 14 days, re-queued |
| 4 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 449 days ago; quiet > 14 days, re-queued |
| 5 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 6 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 183 days ago; quiet > 14 days, re-queued |
| 7 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 8 | MX4 Real Estate & Investments Group / MX4 Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | CMC Enterprises | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 11 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 12 | Riverway Homes | Ben Conte | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 13 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 171 days ago; quiet > 14 days, re-queued |
| 14 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | Phil Stone Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 16 | LAMCO CUSTOM BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 17 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 18 | Heaven Dream Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 19 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 135 days ago; quiet > 14 days, re-queued |
| 20 | SKYLINE HOME BUILDERS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 21 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 471 days ago; quiet > 14 days, re-queued |
| 22 | City Choice Homes | 488628763 | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 23 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 168 days ago; quiet > 14 days, re-queued |
| 24 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 25 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 26 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 176 days ago; quiet > 14 days, re-queued |
| 27 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 24 days ago; quiet > 14 days, re-queued |
| 29 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 30 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 777 days ago; quiet > 14 days, re-queued |
| 31 | Evans Coghill Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 32 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 50 days ago; quiet > 14 days, re-queued |
| 33 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | CLEAR CONSTRUCTION GROUP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 35 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 178 days ago; quiet > 14 days, re-queued |
| 36 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 133 days ago; quiet > 14 days, re-queued |
| 37 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 38 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 39 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 499 days ago; quiet > 14 days, re-queued |
| 40 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 41 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 149 days ago; quiet > 14 days, re-queued |
| 42 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 43 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 170 days ago; quiet > 14 days, re-queued |
| 44 | RiverWILD | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 170 days ago; quiet > 14 days, re-queued |
| 45 | Tiara Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 46 | Better Path Homes | Ben Conte | 2026-09-28 | today (touch 1 of a new loop) | last touch 2026-09-28, 73 days ago; quiet > 14 days, re-queued |
| 47 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 693 days ago; quiet > 14 days, re-queued |
| 48 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 54 days ago; quiet > 14 days, re-queued |
| 49 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 255 days ago; quiet > 14 days, re-queued |
| 50 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 212 days ago; quiet > 14 days, re-queued |
| 51 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 52 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 253 days ago; quiet > 14 days, re-queued |
| 54 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 232 days ago; quiet > 14 days, re-queued |
| 55 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 56 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 59 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 442 days ago; quiet > 14 days, re-queued |
| 61 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 62 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 63 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 64 | Olympia & Wright Homes | Ben Conte | 2026-02-23 | today (touch 1 of a new loop) | last touch 2026-02-23, 290 days ago; quiet > 14 days, re-queued |
| 65 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 170 days ago; quiet > 14 days, re-queued |
| 67 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 150 days ago; quiet > 14 days, re-queued |
| 68 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 253 days ago; quiet > 14 days, re-queued |
| 69 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 164 days ago; quiet > 14 days, re-queued |
| 70 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 71 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | Rock Service Station, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 238 days ago; quiet > 14 days, re-queued |
| 74 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 408 days ago; quiet > 14 days, re-queued |
| 75 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 77 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 777 days ago; quiet > 14 days, re-queued |
| 78 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 79 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 80 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 81 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 82 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 83 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 84 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 500 days ago; quiet > 14 days, re-queued |
| 85 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 86 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 150 days ago; quiet > 14 days, re-queued |

