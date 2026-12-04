# Strategic Dashboard, 2026-12-04 (daily; unattended cloud run)

One row per suggested change. Nothing changes without Ryan's approval. Rows are carried until decided; no new rule row today, so no research subagents, no rule dry run and no `refute.py` run.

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

## Rows

| Row | What | Status 2026-12-04 |
|---|---|---|
| G | Standing approval for the rolling Rough | Approved by Ryan 2026-12-01; **refill paused by Ryan 2026-12-03** until he sets the lists with Ben and Mike. Today no slot filled: Ben 11 of 15, Mike 12 of 15. Decision 2 on the note. |
| Flow table (not a rule) | Count at each stage, sheet to Deal, every Friday | First table today (`flow-table.md`). Narrowest stage: qualifying project (253) to call window (27), 11%. |
| New leads (not a rule) | Keenan's "just new project leads" tab in the morning run | Read live: 23 leads, unchanged since 2026-12-03 (`new-leads.md`). |
| Supply (not a rule) | Builders with a project in its call window | 27 today (32 on yesterday's morning list; the dated-step rule of 2026-12-03 accounts for the drop). 21 in a Rough; 6 wait for Ryan's picks (SSC, Level Up, Olympia & Wright, Newmark, Better Path, Sangster). |
| F | Rough size: 15 per rep, rolling, does not grow | In force (Ryan, 2026-11-28, 2026-12-01). Today 11 and 12 of 15. |
| A | Target 10 Project submissions a month per rep | Approved 2026-11-28. December to date: Ben 1, Michael 0 (D2). Ben's one is on HOLD today (D3). |
| B, B3 | The Loop: 6 touches in 15 business days, 3 logged calls | Approved 2026-11-28. 16 of 23 Rough builders are two or more business days late on the day-1 call (Ben 7, Mike 9); 4 builders have any call logged (history pull). No new engagement since JR Homes on 2026-12-02. |
| B2 | Run the Loop as a split test | Running: 12 loop and 11 control in a Rough today (`cadence-arms.csv`). No read before 120 per arm. JR Homes, engaged 2026-12-02, sits in the control arm after Ryan's pick: a warm builder inside a cold test. |
| D | Reset of the reps' builders | The owner-to-blank master list (1,298) was due to go blank today by default (Ryan, 2026-12-01). Not applied by this run; decision 3 on the note. |
| E | Every call logged with a disposition | Final (Ryan, 2026-11-28). Calls logged 2026-12-03: Ben 1, Michael 0 (C1). Check date 2026-12-14. |
| C | Recency window 24 months, revisit trigger `[ ] Approve  [ ] Decline` | Undecided. No calls on 12-to-24-month rows yet. |
| W (trial, not a rule) | Order by call window on the allocation board | Read on 2026-12-29 against reply and submission rates by group. |
| Loan screen | Runs only for a project in its call window; a stopgap until Keenan's system | In force. Board today: 20 Priority Projects (clear), 7 Priority UNCLEAR LOAN, 0 LOAN IN PLACE. 4 re-checked in Elementix today, none changed (`loan-clarity.csv`). A stronger check for Building projects is Ryan's open decision (panel, 2026-12-03). |
| Worker checks | Every Worker's output checked by code, full mode | See the first lines above (`checks.md`). |

Waiting on data, not rows: Keenan's mortgage-check system and Parent-Builder mapping; the undated plats; a plan-approved date; a re-pull of the Projects and Builders tabs (three days on a copy).

| Score proposals learned from calls | none yet: no outcome has been captured | this section, once fields ship |

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-01.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-04, no earlier run to compare; rep feedback rows: 0 |

### Ranking logic in force (rules/prioritization.json 2026-12-01.2)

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



## Assumptions in force (`rules/assumptions.md`)

Pasted as the file has them. A20 reads 10 to 70 lots; the rule in force is 5 lots or more (Ryan, 2026-11-30): due for a History line. A23's revisit date is 2026-12-31, not yet due.

| # | Assumption | Value in force | Type | Source | Set | Revisit |
|---|---|---|---|---|---|---|
| A1 | Rough size | 15 active builders per rep, rolling (refill next morning) | Ryan | ryan-principles 2026-11-28 | 2026-11-28 | each rep's growth check |
| A2 | Rough growth | None: the Rough stays at 15. Calls logged and plays on time are shown as hygiene and earn no slots | Ryan | ryan-principles 2026-12-01; rules/prioritization.json daily_cap.growth_retired | 2026-12-01 | when Ryan reviews pull-through |
| A3 | The Loop | 6 touches in 15 business days, 3+ logged calls, 2-3 days apart; reply window days 15-20 | Ryan | CLAUDE.md Cadence | 2026-11-28 | 4 weeks of logged loops |
| A4 | Split test | Loop / Control alternating at entry; ends ~460 builders; no read before 120 per arm | Ryan | dashboard B2 | 2026-11-28 | 120 per arm |
| A5 | Gate | Only builders with a project worth calling about on record are dealt, warm or cold | Ryan | CLAUDE.md Warm builders first | 2026-11-28 | n/a |
| A6 | Order | Warm with a project first, then cold with a project (the Rough) | Ryan | CLAUDE.md | 2026-11-28 | warm count dry run |
| A7 | Engagement rate goal | 33% expected, 40% gold standard (engaged / attempted) | Ryan | CLAUDE.md | 2026-11-28 | quarterly |
| A8 | Engagement rate today | 23% (202 of 871 rep-builder pairs, first attempt 2025-05-01 to 2026-11-27, no time limit) | measured | runs/2026-11-27/reply-rate-by-touches.md | 2026-11-27 | monthly |
| A9 | Submission -> Capital Review goal | above 80% | Ryan | CLAUDE.md | 2026-11-28 | monthly |
| A10 | Submission -> Capital Review today | 44% cold pooled; 66% company 2026; 77% Ben's deals | measured | CLAUDE.md Volume target | 2026-11-27 | monthly |
| A11 | Engaged -> Project submission | 16.8% (34 of 202, cold builders) | measured | reply-rate-by-touches.md | 2026-11-27 | monthly |
| A12 | Monthly target | 10 Project submissions per rep | Ryan | CLAUDE.md | 2026-11-28 | with the budget |
| A13 | 2027 budget | 540 Project submissions: 20 / 45 / 55 / 60 a month by quarter | external (Justin's model, via spec v9) | spec v9 | 2026-11-27 | re-read the model before relying on it |
| A14 | Prospecting share of a rep's time | 55% now, 65% from 2027-04-01, 75% from 2027-07-01 (ceiling) | Ryan | ryan-principles 2026-11-28 | 2026-11-28 | quarterly, against measured Rough vs Corral time |
| A15 | Attempts a rep can make at 60% share | ~50 a day (25 calls + 25 emails) | estimate, from benchmark | Bridge Group 2025 SDR median ~85 calls+emails a day | 2026-11-28 | after 4 weeks of logged calls |
| A16 | Capacity per rep | ~9.2 / ~10.8 / ~12.5 Project submissions a month at 33% (55/65/75% share) | estimate (A11 x A7 x A15) | Strategist | 2026-11-28 | after first quarter |
| A17 | Re-engagement of warm builders | 43.9% (144 of 328) vs 18.9% cold, ~2-month window; observational, overstates lift | measured | research/supply/findings.md | 2026-11-28 | first warm loops |
| A18 | Recency window | 24 months | Ryan | CLAUDE.md | 2026-11-27 | after 2 weeks of calls on 12-24-month rows |
| A19 | Loan screen | off the list only when open construction loans cover 75%+ of the project's lots | Ryan | CLAUDE.md | 2026-11-28 | first rep outcomes |
| A20 | Buy box | 10 to 70 lots (10-75 in the Ellington artifact: open) | Ryan (open) | CLAUDE.md | 2026-11-27 | Ryan to settle |
| A21 | Ready-to-deal supply | 63 ranked or Next up; 113 with the 50 undated | measured | runs/2026-11-28/call-list.md; research/supply | 2026-11-28 | daily |

| A22 | Urgency score weights | recency 0.444, stage need 0.278, unfinanced 0.222, lots in play 0.056; relationship 0 | Ryan | rules/prioritization.json | 2026-11-28 | first rep outcomes |
| A23 | Stage value for a plan in review | 0.9 (was 0.5): the AD&C loan is negotiated while the plan is in review and closes at approval | Ryan | rules/prioritization.json | 2026-11-29 | 2026-12-31: of builders called while in review, share choosing a development lender; under 1 in 4 returns it to 0.5 |


## Rough status per rep

## Rough status per rep, 2026-12-04

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-04 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 12 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 11 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-12 to 2026-12-03. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)
- refill paused by Ryan since 2026-12-03: open slots stay open

### Michael Lipman: refills today

- none

### Ben Conte: refills today

- none

## Rough vs Corral time, 2026-12-04

Window 2026-11-27 to 2026-12-03 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 1 / 7 | 0 / 15 | 0 / 41 | not on record | not on record | 12% | -43 points |
| Ben Conte | 4 / 7 | 0 / 13 | 0 / 21 | not on record | not on record | 24% | -31 points |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.
