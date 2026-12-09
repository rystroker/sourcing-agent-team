# Strategic Dashboard, 2026-12-09 (daily; unattended cloud run)

One row per suggested change. Nothing changes without Ryan's approval. Rows carry until Ryan decides them. No new rule row today, so no research subagents, rule dry run or `refute.py`.

## Blocked / flagged

- **Check, One home per fact: FAIL (5), still failing after the retry.** Impression Homes, Kinger Homes, Raleigh Custom Homes, South Creek Construction and TL Hardin Group are in a Rough but on no call sheet (the loader regression below). Today's call sheets are not to be relied on for these 5. **The apps were not republished** (`check_picks.py` also exits 1: Ben's 4 locked engaged builders are picks with no call sheet card). Reps still see the last published version (`rep-pages.md`).
- Checks that passed (15 of 16; Ron's list failed once on format, then passed): Call List, Scoreboard, briefs, The Rough, Ron's list (first run failed on format; fixed and passed), note and dashboard, HubSpot fresh, Elementix, Priority dates, County notes, Data health, lock step, Engagement checks, Triage, Rules.
- Rep dashboards not updated: no per-rep dashboard is published. Allocation stands approved (`rules/rough-approved.json`), refill paused.
- Same list as `priorities.md`, Blocked / flagged. The top items: 5 Rough builders have no call sheet (loader regression); Keenan's sheet is unchanged since 2026-12-05; Mike has 3 Loops overdue; NovaCasa is on HOLD with no reason; `time_split.py` crashed.

## Rows

| Row | What | Status 2026-12-09 |
|---|---|---|
| G | Standing approval for the rolling Rough | Approved by Ryan 2026-12-01. **Refill paused by Ryan 2026-12-03.** Ben 14 of 15 (4 locked on the engagement check), Mike 15 of 15. No slot filled. `[ ] Approve  [ ] Decline` lifting the pause |
| Loader fix (build, not a rule) | `load_approved.py` reads only the triage rows, which lost attached leads on 2026-12-08 | 5 Rough builders have no card or call sheet, and Riverway shows the wrong project. Decision 1 on the note. `[ ] A fix  [ ] B remove the 5  [ ] C leave` |
| Supply (not a rule) | Builders with a project in its call window | 45 screened in window (71 ranked); master ranking 369. Keenan's sheet is unchanged since 2026-12-05 |
| Radar (not a rule) | Leads sent for a loan check | 10 checked on 2026-12-09, all CLEAR (2 carry land-loan intel). 19 approved earlier: 5 on Allocation, 14 attached to worked builders |
| F | Rough size: 15 per rep, rolling, does not grow | In force (Ryan, 2026-11-28, 2026-12-01) |
| B / B2 | Loop split test | Running: loop 12, control 13 (Scoreboard). Too early to read |
| Loop pace | 6 efforts in 10 business days, from the first attempt (Ryan, 2026-12-08) | Overdue 2+ bd: Mike 3 (Ascot, Caruso, RiverWILD), Ben 0. Not started: Ben 7, Mike 6 |
| Engagement rate | Goal 33%, gold 40% | 20.8% pooled: Ben 24.9% (100 of 402), Mike 16.5% (62 of 375) (`engagement-rate.json`, HubSpot 2026-12-09) |
| Calls | Calls vs emails, month to date | Ben 11 calls / 35 emails; Mike 1 / 55; Mike's last logged call 2026-12-01 (Scoreboard C1/E1/C3) |

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-08.1)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-08.1 | not measurable yet: first run 2026-12-09, no earlier run to compare; rep feedback rows: 0 |
### Ranking logic in force (rules/prioritization.json 2026-12-08.1)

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

# Assumptions register (Strategist-owned; Ryan, 2026-11-28: "Is there a running log of what assumptions that dashboard entails?")

Every number or rule the dashboard, the Rough and the budget math rest on. Type: **Ryan** (his decision or goal),
**measured** (from our data), **benchmark** (external), **estimate** (Strategist's working figure, to be replaced by a measurement).
A change is a new dated line in the History at the bottom; the table shows what is in force. Shown daily on the dashboard
("Rules and assumptions in force").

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

## History
- 2026-11-28: register created with A1-A21. Earlier changes of the same values are in rules/CHANGELOG.md and ryan-principles.md.
- 2026-11-28: A22 added; relationship weight 0.10 -> 0 (Ryan: "Remove the 10% weight for the urgency score").
- 2026-12-01: A2 changed. Rough growth of +5 for logging retired (Ryan: "1", retire it: the Rough is 15, full stop). The daily cap on new builders was retired the same day (rules v2026-12-01.1).


## Rough status per rep

## Rough status per rep, 2026-12-09

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-09 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 15 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 14 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-17 to 2026-12-08. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)
- rough-lifecycle.csv missing: no lifecycle check today (Engaged or later cannot be seen)
- refill paused by Ryan since 2026-12-03: open slots stay open

### Michael Lipman: refills today

- none

### Ben Conte: refills today

- none

Locked: waiting on Ben Conte's engagement check (Call Sheets tab):
- slot 10: JR Homes (engaged; locked since 2026-12-09)
- slot 12: NEW HOME INC LLC (engaged; locked since 2026-12-09)
- slot 13: PRECISION CUSTOM HOMES & RENOVATIONS (engaged; locked since 2026-12-09)
- slot 14: DESIGNER CONSTRUCTION (engaged; locked since 2026-12-09)


## Rough vs Corral time

Not available today: `scripts/time_split.py` crashed on the locked engagement-check slots (KeyError 'entered'). For the build thread.
