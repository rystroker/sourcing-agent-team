### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-12-21T03:18:25; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 11 line(s)
  - Pulls NOT run this session (left to the Strategist): rough-activity, board, my-projects, engagement-rate, scoreboard-deals, history. check_run lists them as BLOCKS.
  - check_run lead_door: 59 NL- lead rows in projects.csv (from the Market Data emit) are on the list without passing the Signal Radar; needs a Strategist decision (commit b91fc73 vs D-082 emit).
  - HubSpot match used data/hubspot/companies-2026-12-11.csv (no newer export); 8 below-floor matches left unsure (Impression Homes adjudication failed: merged id 62362748263 not in that export).
  - Verify facts for 2 leads on verify/todo.csv and held research (2 projects for Elementix) not gathered; contact unlocks not run (no submit_contact_enrichment).
  - No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders.
  - Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it.
  - Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
- Scoreboard (scoreboard.md): 4 line(s)
  - Sunday 2026-12-20 manual run; no run on 12-19. Nothing changed in the Loop since Friday 12-18: Saturday and Sunday are not business days, so the Loop clocks did not advance, and HubSpot shows no touch since Friday evening on any of the 8 builders with a late step (K1/K2 tails re-pulled live from 12-
  - Data gaps found by the pull (generated):
  - Michael Lipman: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
  - Ben Conte: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

Previous run: 2026-12-18.
- Michael Lipman: touches 108 -> 108, replies None -> None, new_builders 16 -> 16, engaged_entered 8 -> 8, submissions 3 -> 3, capital_review 2 -> 2
- Ben Conte: touches 109 -> 110, replies None -> None, new_builders 12 -> 12, engaged_entered 18 -> 18, submissions 4 -> 4, capital_review 4 -> 4
- Call List: 0 builders new to the ranked list (none); 0 left it (none).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-30 to 2026-12-20; Michael Lipman: 69 builders touched, 0 meet 6 touches + 3 calls, 59 with no logged call; Ben Conte: 63 builders touched, 1 meet 6 touches + 3 calls, 41 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-21).
Due now (touches short, inside the window): 112 builders (Michael Lipman: 59; Ben Conte: 53). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Caruso Homes | Ben Conte | 2026-10-19 | today (touch 1 of a new loop) | last touch 2026-10-19, 62 days ago; quiet > 14 days, re-queued |
| 2 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 226 days ago; quiet > 14 days, re-queued |
| 3 | Rockhaven Homes | 488628763 | 2026-07-17 | today (touch 1 of a new loop) | last touch 2026-07-17, 156 days ago; quiet > 14 days, re-queued |
| 4 | Kinger Homes | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 188 days ago; quiet > 14 days, re-queued |
| 5 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 181 days ago; quiet > 14 days, re-queued |
| 6 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 459 days ago; quiet > 14 days, re-queued |
| 7 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 193 days ago; quiet > 14 days, re-queued |
| 8 | SHAIL CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 9 | Impression Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 10 | Riverway Homes | Ben Conte | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 26 days ago; quiet > 14 days, re-queued |
| 11 | Risewell Homes | Ben Conte | 2026-06-29 | today (touch 1 of a new loop) | last touch 2026-06-29, 174 days ago; quiet > 14 days, re-queued |
| 12 | Adeo Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 13 | TruForge Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 14 | Ben Stout Construction | unassigned | none | today (touch 1 of 6) | no touch logged |
| 15 | WEAVER HOMES | Michael Lipman | 2026-07-28 | today (touch 1 of a new loop) | last touch 2026-07-28, 145 days ago; quiet > 14 days, re-queued |
| 16 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 263 days ago; quiet > 14 days, re-queued |
| 17 | SKYLINE HOME BUILDERS | Ben Conte | 2026-11-23 | today (touch 1 of a new loop) | last touch 2026-11-23, 27 days ago; quiet > 14 days, re-queued |
| 18 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 1 of a new loop) | last touch 2026-11-24, 26 days ago; quiet > 14 days, re-queued |
| 19 | TL Hardin Group | Michael Lipman | 2026-12-08 | today (next touch of 6; window closes 2026-12-29) | inside a 15-business-day window |
| 20 | NEW HOME INC LLC | Ben Conte | 2025-08-26 | today (touch 1 of a new loop) | last touch 2025-08-26, 481 days ago; quiet > 14 days, re-queued |
| 21 | Exeter Building Company | unassigned | none | today (touch 1 of 6) | no touch logged |
| 22 | Ascot Homes | Michael Lipman | 2026-06-25 | today (touch 1 of a new loop) | last touch 2026-06-25, 178 days ago; quiet > 14 days, re-queued |
| 23 | Marbella Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 24 | PRECISION CUSTOM HOMES & RENOVATIONS | unassigned | none | today (touch 1 of 6) | no touch logged |
| 25 | Concept 8 Llc | Ben Conte | 2026-12-03 | today (next touch of 6; window closes 2026-12-24) | inside a 15-business-day window |
| 26 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 1 of a new loop) | last touch 2026-11-16, 34 days ago; quiet > 14 days, re-queued |
| 27 | SSC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 28 | Raleigh Custom Homes | unassigned | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 787 days ago; quiet > 14 days, re-queued |
| 29 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |
| 30 | JSJ Builders | Ben Conte | 2026-10-21 | today (touch 1 of a new loop) | last touch 2026-10-21, 60 days ago; quiet > 14 days, re-queued |
| 31 | Family Building Company | Ben Conte | 2026-06-15 | today (touch 1 of a new loop) | last touch 2026-06-15, 188 days ago; quiet > 14 days, re-queued |
| 32 | South Creek Construction | Michael Lipman | none | today (touch 1 of 6) | no touch logged |
| 33 | Marquis Homes / Snyder Hankins Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 34 | America Intownhomes | Michael Lipman | 2026-07-30 | today (touch 1 of a new loop) | last touch 2026-07-30, 143 days ago; quiet > 14 days, re-queued |
| 35 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 509 days ago; quiet > 14 days, re-queued |
| 36 | Speight Built | unassigned | none | today (touch 1 of 6) | no touch logged |
| 37 | Massengill Design-Build | unassigned | none | today (touch 1 of 6) | no touch logged |
| 38 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 159 days ago; quiet > 14 days, re-queued |
| 39 | HOMES BY DICKERSON INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 40 | TRIPLE A HOMES INC | Ben Conte | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 41 | RiverWILD | Michael Lipman | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 42 | Northway Homes | Michael Lipman | 2026-10-17 | today (touch 1 of a new loop) | last touch 2026-10-17, 64 days ago; quiet > 14 days, re-queued |
| 43 | Sangster Investments | unassigned | 2025-01-16 | today (touch 1 of a new loop) | last touch 2025-01-16, 703 days ago; quiet > 14 days, re-queued |
| 44 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 265 days ago; quiet > 14 days, re-queued |
| 45 | McKee Homes | Ben Conte | 2026-05-12 | today (touch 1 of a new loop) | last touch 2026-05-12, 222 days ago; quiet > 14 days, re-queued |
| 46 | Suwanee Preserve | unassigned | none | today (touch 1 of 6) | no touch logged |
| 47 | Sanders Custom Builder | unassigned | none | today (touch 1 of 6) | no touch logged |
| 48 | JR Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 49 | Baker Residential | Michael Lipman | 2026-04-22 | today (touch 1 of a new loop) | last touch 2026-04-22, 242 days ago; quiet > 14 days, re-queued |
| 50 | Homes by Christopher | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 51 | Niblock Homes | Ben Conte | 2026-06-17 | today (touch 1 of a new loop) | last touch 2026-06-17, 186 days ago; quiet > 14 days, re-queued |
| 52 | DESIGNER CONSTRUCTION | unassigned | none | today (touch 1 of 6) | no touch logged |
| 53 | CW-Audubon LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 54 | Scott Lee Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 55 | Cross Custom Homes | Ben Conte | 2025-09-24 | today (touch 1 of a new loop) | last touch 2025-09-24, 452 days ago; quiet > 14 days, re-queued |
| 56 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 57 | Arthur Rutenberg Homes franchise | unassigned | none | today (touch 1 of 6) | no touch logged |
| 58 | NEW HOME INC | Ben Conte | 2026-12-02 | today (next touch of 6; window closes 2026-12-23) | inside a 15-business-day window |
| 59 | HCH SANTA FE LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 60 | Ravenna Homes | 488628763 | 2026-06-23 | today (touch 1 of a new loop) | last touch 2026-06-23, 180 days ago; quiet > 14 days, re-queued |
| 61 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 160 days ago; quiet > 14 days, re-queued |
| 62 | STONEMANOR HOMES | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 263 days ago; quiet > 14 days, re-queued |
| 63 | Stylecraft | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 64 | BUILD RALEIGH, LLC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 65 | Level Up Contracting | unassigned | none | today (touch 1 of 6) | no touch logged |
| 66 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 248 days ago; quiet > 14 days, re-queued |
| 67 | ICG Homes, LLC | Ben Conte | 2025-10-28 | today (touch 1 of a new loop) | last touch 2025-10-28, 418 days ago; quiet > 14 days, re-queued |
| 68 | Upright Builders | unassigned | none | today (touch 1 of 6) | no touch logged |
| 69 | CATES BUILDING INC | 488628763 | none | today (touch 1 of 6) | no touch logged |
| 70 | Raleigh Custom Homes Inc. | Michael Lipman | 2024-10-24 | today (touch 1 of a new loop) | last touch 2024-10-24, 787 days ago; quiet > 14 days, re-queued |
| 71 | Poythress Construction Co., Inc. | unassigned | none | today (touch 1 of 6) | no touch logged |
| 72 | CANNON VILLAGE TMT LP | unassigned | none | today (touch 1 of 6) | no touch logged |
| 73 | LEGACY CUSTOM HOMES INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 74 | Psalms Fine Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 75 | Prespro Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 76 | WARDSON CONSTRUCTION INC | unassigned | none | today (touch 1 of 6) | no touch logged |
| 77 | Victory Builders of America | unassigned | none | today (touch 1 of 6) | no touch logged |
| 78 | Spencer Lane Construction | Ben Conte | 2025-07-28 | today (touch 1 of a new loop) | last touch 2025-07-28, 510 days ago; quiet > 14 days, re-queued |
| 79 | Grand living Homes | Ben Conte | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 160 days ago; quiet > 14 days, re-queued |

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-20, no earlier run to compare; rep feedback rows: 0 |

### Ranking logic in force (rules/prioritization.json 2026-12-10.2)

`rules/priority-framework.md` in two lines: a builder needs outside capital at two county filings, the plan (A&D money soon) and the plat (construction loan now, our product), so recency and stage need carry 0.65 of one urgency-first score (recency 0.40, stage_need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05). `p_financed` is the graded chance the lead project already has its loan, from the three-part Elementix screen; only a site-tied loan at or above 0.85 drops a row, and every other doubt is a flag plus a Clean-up line.

**stage_need** (how soon the loan is needed; 1.0 = finished lots, construction loan now)

| Stage key | Score | Evidence |
|---|---|---|
| plan_review | 0.9 | least likely financed, loan 12-18 months out |
| plan_sitework | 0.7 | A&D money already placed, construction loan 8-12 months out |
| plan_bonding | 0.9 | plat follows the bond by about 3 weeks |
| plat | 1.0 | loan 3-7 months after the plat; our product |
| plat_started | 0.8 | financed at the same rate as untouched plats (21% vs 18%), a lender visible on some lots |
| building | 0.25 | Ryan: started homes don't likely flag capital needed (research had 0.4) |
| plan | 0.7 | generic plan score when the sub-stage is not on the sheet |

Source line: Researched 2026-11-27 (research/stage-timing/findings.md; Mecklenburg records 390 plats, 31 artifacts, 79-project Elementix sample): plat 1.0 (loan 3-7 months after the plat, our product); plan_bonding 0.9 (plat follows the bond by ~3 weeks); plat_started 0.8 (financed at the same rate as untouched plats, 21% vs 18%, but a lender is visible on some lots); plan_sitework 0.7 (A&D money already placed, construction loan 8-12 months out); plan_review 0.5 (least likely financed, loan 12-18 months out); building 0.25 (Ryan: started homes don't likely flag capital needed; research had 0.4). These are

**p_financed priors** (probability the lead project already has its loan, before the age term and the screen evidence)

| Stage key | Prior | Age weight (added over the horizon) | Horizon days |
|---|---|---|---|
| plan | 0.1 | +0.3 | 730 |
| plat | 0.15 | +0.5 | 365 |
| building | 0.4 | +0.4 | 365 |
| plat_started | 0.25 | +0.45 | 365 |
| plan_review | 0.05 | +0.25 | 730 |
| plan_sitework | 0.2 | +0.35 | 730 |
| plan_bonding | 0.15 | +0.4 | 730 |

Other terms: site-tied loan 0.95 (drop at 0.85); not screened / entity not found 0.5; no site check 0.35; unsure evidence 0.6; ceiling without a site tie 0.85; per-lot loans 0.3 + 0.5 x share of lots financed; bank facility: no floor (flag only).
Evidence lines: A plan-filed project has not started the work that needs capital, so it starts low and ages slowly. A recorded plat means horizontal is paid for and the construction loan is next; those are typically recorded within months, so age counts faster. A Building-homes project already has permits, so it starts high. Without a site-level check, nothing above 0.85 can be claimed either way; a drop needs a  Age horizon: Ryan 2026-11-27 (in the stage-research session): permit hazard on 72 Mecklenburg plats of 10-70 lots: 32% get a first permit within 6 months, 10% in months 6-12, 0 of 37 after month 18, so a plat's financing age-curve is a year, not two; plan stages keep 730 days (the construction loan is further out).

Recency window: 24 months on tiers [1, 3, 4]; older filings go to the bottom flagged "stale filing" (Ryan 2026-11-27: stays until outreach on 12-to-24-month rows says otherwise).

### Closed loop (standing section; locked by Ryan 2026-11-27)

The capture is Keenan's to build, in Avenue OS or HubSpot (`research/stage-timing/build-plan.md`): before the call the money picture, after the call one outcome tick (needed capital / had a lender / timing off / wrong person / dead) plus stage at first touch, filing date and a required lost reason. Agents build no interim columns.

| Measure | Value | Source |
|---|---|---|
| Rows called this week, per rep | not available | Keenan's after-call fields, not shipped |
| Rows with an outcome, per rep (closed-loop rate) | not available | same |
| Days from call to outcome, per rep | not available | same |
| Outcomes by stage (needed capital / had a lender / timing off / wrong person / dead) | not available | same |
| Rep feedback rows in evals/rep-feedback.csv (field shape only) | 0 | evals/rep-feedback.csv |
| Score proposals learned from calls | none yet: no outcome has been captured | this section, once fields ship |

