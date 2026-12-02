# Strategic dashboard, 2026-11-30

One row per suggested change. No new row today; rows are carried from `runs/2026-11-29/dashboard.md` (row F in full there) and earlier, with today's status. Their text is not repeated or edited (dated records). Nothing is in force until Ryan ticks Approve. No allocation was made today and no `cadence-arms.csv` was written.

## Blocked / flagged

- Rep dashboards not updated: allocation not approved.
- Jev doctor ok (jev-1.14.0). `refute` is in shadow: no row is held by it. No new finding today, so `refute.py` was not run and no research subagents were started.
- No rule row today, so no dry run. The call-window ranking trial has its dry run in `dryruns/window-ranking/` (attended session, 2026-11-30).
- Eval: not labeled yet (40 rows in `evals/call-list-labels.csv`, 0 labeled; rep feedback rows: 0).
- A20 below still reads "10 to 70 lots"; Ryan settled 5 lots or more with no upper limit on 2026-11-30 (rules v2026-11-30.2). The register needs a dated History line (attended session; this run edits nothing in `rules/`).

## Rows

| Row | What | Status 2026-11-30 |
|---|---|---|
| F | Loop size: 15 prospects per rep, rolling `[ ] Approve  [ ] Decline` | Waiting for Ryan's tick since 2026-11-29. Ryan's 2026-11-30 proposal (an allocation meeting, up to 15 picks each) uses the same number. Refuted (shadow): 1 of 3, "shadow: would be mixed" (`runs/2026-11-29/refutations.csv`). |
| A | Target 10 Project submissions a month per rep; size delegated | Approved 2026-11-28. Month to date: Michael 5, Ben 1 (D4). |
| B, B3 | The Loop: 6 touches in 15 business days, 3 logged calls | Approved 2026-11-28. Launch sheets start today (Ben 20, Mike 9); 0 calls logged this month. |
| B2 | Run the Loop as a split test | Approved 2026-11-28. Not started: no `cadence-arms.csv`, no arm scored. |
| D | Reset of the reps' builders | In progress, not finished: Homebuilder-tagged still owned Ben 746, Michael 753, Hubler 346 (unchanged). New rule 2026-11-30: a reply makes an owner; nine quiet months blanks it (20 owner-blank lines on Ron's list). |
| E | Every call logged with a disposition | Final (Ryan, 2026-11-28). Measured today: 0 calls logged this month by either rep. |
| C | Recency window 24 months, revisit trigger `[ ] Approve  [ ] Decline` | Undecided. No calls on 12-to-24-month rows yet. |
| W (trial, not a rule) | Order by call window on the allocation board | Ryan said "ok" to the dry run on 2026-11-30; read against reply and submission rates by group on 2026-12-29. The Call List still uses the approved urgency score. |

Waiting on data, not rows: Keenan to widen the Projects tab (5 lots or more, no upper limit), date the undated plats, and name the filer on Robuck's Houston plans; audit #3 (deed sample); audit #14 (needs Ryan as a ground rule 3 change).

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Ranking logic in force (rules/prioritization.json 2026-11-30.2)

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

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-11-30.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | see log (2026-11-28) | yes, in rules 2026-11-30.2 | not measurable yet: first run 2026-11-30, no earlier run to compare; rep feedback rows: 0 |

## Assumptions in force (`rules/assumptions.md`)

No revisit date has passed. A1 to A4 are not running: no allocation is approved.

| # | Assumption | Value in force | Type | Source | Set | Revisit |
|---|---|---|---|---|---|---|
| A1 | Rough size | 15 active builders per rep, rolling (refill next morning) | Ryan | ryan-principles 2026-11-28 | 2026-11-28 | each rep's growth check |
| A2 | Rough growth | +5 slots when, over the rep's last 15 business days, every call logged and 90%+ plays on time; never shrinks except by Ryan; ceiling ~115 | Strategist (delegated) | rules/prioritization.json hand_growth | 2026-11-28 | after first 2 checks |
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

## Rough status per rep, 2026-11-30

allocation not approved: no slots filled. (no rough-approved.json for 2026-11-30.) The Strategist writes `rough-approved.json` only after Ryan approves an allocation.

## Rough vs Corral time, 2026-11-30

Window 2026-11-20 to 2026-11-27 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 0 / 0 | 0 / 8 | 0 / 42 | not on record | not on record | not on record | not on record |
| | Rough not on record (no approved allocation yet) | | | | | | |
| Ben Conte | 0 / 0 | 0 / 10 | 0 / 14 | not on record | not on record | not on record | not on record |
| | Rough not on record (no approved allocation yet) | | | | | | |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.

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
