# Strategic Dashboard, 2026-12-03 (daily; unattended cloud run)

One row per suggested change. Nothing changes without Ryan's approval. Rows are carried until decided; no new rule row today, so no research subagents, no rule dry run and no `refute.py` run.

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

## Rows

| Row | What | Status 2026-12-03 |
|---|---|---|
| G | Standing approval for the rolling Rough | Approved by Ryan 2026-12-01. Today: 6 slots filled (Ben 4, Mike 2), one of them the refill for JR Homes; 4 stay open. Two more would have filled but are held names (decision 2 on the note). |
| New leads (not a rule) | Keenan's "just new project leads" tab in the morning run | Live today (Ryan, 2026-12-02). 23 leads: 10 pass the gates (9 builders), 2 add a project to a builder already in a Rough, 11 out (`new-leads.md`). 6 of the 9 builders are in a Rough. |
| Supply (not a rule) | Builders with a project in its call window | 32 today (21 yesterday), 26 in a Rough, 6 not placeable (3 held names, 1 not in HubSpot, 2 stale filings). Keenan's levers: counties, plat dates, the 5 to 9 and over 75 lot bands (`PLAN.md` section 2). |
| F | Rough size: 15 per rep, rolling, does not grow | In force (Ryan, 2026-11-28, 2026-12-01). Today 13 and 13 of 15. |
| A | Target 10 Project submissions a month per rep | Approved 2026-11-28. December to date: Ben 1, Michael 0 (D2). |
| B, B3 | The Loop: 6 touches in 15 business days, 3 logged calls | Approved 2026-11-28. Of the 18 day-1 calls due 2026-12-01: 1 logged on time (Mike, Baker Residential), 2 a day late (Ben: New Home Inc, JR Homes), 15 not logged two days on (ARM-C). First engagement: JR Homes, connected call 2026-12-02. |
| B2 | Run the Loop as a split test | Running: 12 loop and 14 control in a Rough today (`cadence-arms.csv`). No read before 120 per arm. Better Path Homes is a HubSpot Customer in the loop arm: a warm builder inside a cold test (Strategist pass). |
| D | Reset of the reps' builders | The owner-to-blank master list (1,298) goes blank tomorrow, Friday 2026-12-04, by default (Ryan, 2026-12-01). Not applied yet. |
| E | Every call logged with a disposition | Final (Ryan, 2026-11-28). Calls logged 2026-12-02: Ben 3, Michael 0 (C1). Check date 2026-12-14. |
| C | Recency window 24 months, revisit trigger `[ ] Approve  [ ] Decline` | Undecided. No calls on 12-to-24-month rows yet. |
| W (trial, not a rule) | Order by call window on the allocation board | Read on 2026-12-29 against reply and submission rates by group. |
| Loan screen | Runs only for a project in its call window; a stopgap until Keenan's system | In force. 11 new checks today, by entity name only: 6 keep, 5 unsure (Niblock, Sangster, Better Path, Olympia & Wright, Durham). `check_rough_screen` findings 0. |
| Worker checks | Every Worker's output checked by code, full mode | Caught two held names in the Rough on the first run; pass after one retry (`checks.md`, first lines above). |

Waiting on data, not rows: Keenan's mortgage-check system and Parent-Builder mapping; the undated plats; a plan-approved date; a re-pull of the Projects and Builders tabs (two days on a copy).

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-01.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-03, no earlier run to compare; rep feedback rows: 0 |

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

Pasted as the file has them. A20 reads 10 to 70 lots; the rule in force is 5 lots or more (Ryan, 2026-11-30): due for a History line. Lines whose revisit is a passed date are marked "due" where the file gives a date.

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

## Rough status per rep, 2026-12-03

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-03 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 13 / 15 | none | 2 (2 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 13 / 15 | JR Homes (engaged: moves to the Corral) | 4 (3 / 1) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-11 to 2026-12-02. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)

### Michael Lipman: refills today

- slot 12: Level Up Contracting (loop; 82 Sumner Ave Townhomes; Charlotte / Cabarrus)
- slot 13: DIO Custom Homes (control; Corinth Church Road Subdivision; Charlotte / Union)

### Ben Conte: refills today

- slot 3: Better Path Homes (loop; Better Path Subdivision (Kerr St NW); Charlotte / Cabarrus)
- slot 11: TruForge Homes (control; Olympia & Wright at Wilkinson (141 Wilkinson Ct SE); Charlotte / Cabarrus)
- slot 12: Sangster Investments (loop; Church Street N Townhomes (unit 5); Charlotte / Cabarrus)
- slot 13: Olympia & Wright Homes (control; Olympia & Wright at Maiden (440 Maiden Ln SW); Charlotte / Cabarrus)

## Rough vs Corral time, 2026-12-03

Window 2026-11-25 to 2026-12-02 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 1 / 6 | 0 / 14 | 0 / 45 | not on record | not on record | 11% | -44 points |
| Ben Conte | 3 / 4 | 0 / 13 | 0 / 22 | not on record | not on record | 17% | -38 points |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.
