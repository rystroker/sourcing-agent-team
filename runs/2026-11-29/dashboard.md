# Strategic dashboard, 2026-11-29

One row per suggested change. New today: row F (loop size). Rows A to E and B2, B3 are carried from `runs/2026-11-27/dashboard.md` and `runs/2026-11-28/dashboard-row-B3.md` with today's status; their full text is not repeated or edited (dated records). Nothing below is in force until Ryan ticks Approve. No allocation was made today and no `cadence-arms.csv` was written.

## Blocked / flagged

- Split test not started: the cleanup of owned accounts is not finished, and no allocation is approved.
- Jev doctor ok (jev-1.14.0). `refute` is in shadow: no row is held by it.
- Row F reuses external sources read on 2026-11-27 instead of three new research subagents (unattended Sunday run; no new web research was started). Marked on the row.
- Eval: not labeled yet (40 rows in `evals/call-list-labels.csv`, 0 labeled; rep feedback rows: 0).

## Rows

### F. Loop size: 15 prospects per rep at a time, rolling   `[ ] Approve  [ ] Decline`

**What Ryan must decide.** One thing: confirm that 15 active prospects per rep, rolling, is the size the first allocation uses. Ryan said it on 2026-11-28 ("I think we start even at 15 and keep the focus high"; then "This should be steady", `ryan-principles.md`, "The Rough starts at 15" and "The Rough is rolling"), and it is already in `rules/prioritization.json` (`daily_cap.hand_per_rep_per_loop` 15, version 2026-11-28.1). This row is the Strategist's determination Ryan asked for on 2026-11-28 ("the GTM Specialist needs to determine how many prospects should fall into one loop"). It changes no rule. The allocation itself is a separate approval, after the cleanup.

**Recommendation: approve 15, and look again at the growth step at the first growth check.** 15 is right for the start; the growth step of 5 is too slow to reach the target (arithmetic below), and that step is mine to set under the delegation, so I will report on it at the first check, not ask.

**What one loop holds.** 15 cold builders per rep, each with a project on record, each worked through 6 touches in 15 business days (at least 3 logged calls). When one leaves (replies, is disqualified, gets a callback date, or finishes its 6 touches) the next ranked builder fills the slot the next morning. Warm builders with a project come first and sit beside the 15 (Ryan, 2026-11-28).

**Estimated return, and how.** New builders a month per rep = slots x 21 business days / 15-day loop, if every builder runs the full loop (builders that reply leave sooner, so this is the floor).

| Slots per rep | New builders a month per rep | Project submissions a month at today's 3.9 per 100 | At 6.7 per 100 (completed loop) |
|---|---|---|---|
| today's pace, no loop | about 13 (Michael 5, Ben 24 this month) | 0.5 | 0.9 |
| 15 (start) | 21 | 0.8 | 1.4 |
| 25 (the earlier setting) | 35 | 1.4 | 2.3 |
| 40 | 56 | 2.2 | 3.8 |
| 107 (what 10 a month needs) | 150 | 5.9 | 10.0 |

Rates: 34 submissions from 871 cold builders = 3.9 per 100; 39.8% cumulative reply x 16.8% submissions per engaged = 6.7 per 100 (`runs/2026-11-27/reply-rate-by-touches.md`, pooled, HubSpot, 2025-05-01 to 2026-11-27). This month's new builders worked: Michael 5, Ben 24 (`runs/2026-11-29/scoreboard.md`, B1 to B5).

**Why 15 and not more, from HubSpot.**
- Follow-up is the gap, not volume. 319 of 729 builders that did not reply to the first touch never got a second one (Ben 22%, Michael 63%), and of builders first touched since 2026-08-29 only 4 of 28 got a second touch (`reply-rate-by-touches.md`, Follow-up). A full loop on 15 is 90 touches per 15 business days per rep, 6 a day; the reps logged 83 and 100 touches in all of November (`scoreboard.md`).
- Calls are not logged. 0 outbound calls logged by either rep this month; last logged call Michael 2026-09-21, Ben 2026-10-14 (`scoreboard.md`, C1). The loop needs 3 logged calls per builder, 45 per rep per loop. A small group makes that checkable.
- Reps also hold relationships. Ben has 23 Engaged builders and Michael 11 (`scoreboard.md`, G2), and 26 warm builders with a project were identified on 2026-11-28 (Ben 17, Michael 9; `ryan-principles.md`, "Cleanup and one-time launch efforts"). Prospecting share of time is set at 55% (A14).
- Replies come early: 71 to 78% of repliers answer within 14 days of the first outreach (`runs/2026-11-27/builder-assignment-strategy.md`), so a 15-business-day loop per builder is long enough and a rolling slot does not sit idle.

**What 15 costs.**
- The target of 10 Project submissions a month per rep is not reachable from cold prospecting at 15: 1.4 a month at the completed-loop rate. The rest has to come from warm builders with a project and the Corral, which is where Ryan put the first focus.
- Growth by 5 per 15-business-day check takes 19 checks, about 13 months, to reach 107 slots. If the first two checks are passed cleanly I will raise the step (my call under the delegation, reported on the note).
- The split test needs about 460 builders (232 per arm). At 21 a month per rep and two reps that is about 11 months; the 2026-11-28 figure of about 6 months assumed 35 a month per rep.
- Supply is the next limit, not the reps. Today 63 builders are dealable (5 ranked, 58 next up; `runs/2026-11-29/call-list.md`). Two reps at 15 take 30 at the start and leave 33; at about 2 refills a business day that is about 16 business days of refills. The 50 undated rows (Unverified stage) would add to it once Keenan dates them.

**Dry run** (`runs/2026-11-29/dryruns/loop-15-two-reps/`, `scripts/strategist_dryrun.py --cap 30`, five markets; a dry run, not an allocation). Filling 30 slots brings 25 builders from Next up into the ranked table, Hopper Communities at #6 through PRECISION CUSTOM HOMES & RENOVATIONS at #30; ranks 1 to 5 do not move; nothing is dropped. Eval before and after: not labeled yet (40 rows, 0 labeled).

**Evidence, external** (reused from 2026-11-27; no new research today). For: Gusto's CRO at SaaStr, a small book sized to what the rep produces (70 in the worked example), stalled accounts pulled back, no over-assigning (https://www.saastr.com/high-velocity-techniques-to-maximize-sales-with-gusto/). Against: Prospeo, 75 to 125 active accounts per SDR, unsourced (https://prospeo.io/s/sdr-metrics); Apollo citing MarketBetter 2026, 20 to 40 accounts a month for enterprise SDRs, 50 to 100 mid-market (https://www.apollo.io/insights/how-do-revops-teams-set-outbound-activity-benchmarks-for-sdr-quota-planning): 21 a month sits at the very bottom. **Refuted (shadow): 1 of 3, status "shadow: would be mixed"** (`refutations.csv`, F).

**Panel (one line per voice; simulated viewpoints, not evidence).** Builder CFO: no view on size; agrees. Investment banker: fewer builders worked properly beats many touched once; agrees. Builder CEO: a builder takes the third call, not the first email; agrees with 6 touches on few. Filings officer: 50 undated rows cap the supply; agrees, asks for the dates. Sales manager: 15 keeps tact and logging high; agrees, and wants warm builders first. Full panel review skipped: size and cadence only, no public data in the rule.

**What would change my mind.** After the first 15 business days: if both reps log every call and keep 90% of steps on time, 15 is too small and I raise it faster than 5; if fewer than half the loop steps are logged, the size is not the problem and it stays at 15.

### Carried rows, status today

| Row | What | Status 2026-11-29 |
|---|---|---|
| A | Target 10 Project submissions a month per rep; size delegated | Approved 2026-11-28. Size now 15 rolling (row F). Not started: no allocation. |
| B, B3 | The loop: 6 touches in 15 business days, 3 logged calls (Option A) | Approved 2026-11-28. Not started: no allocation. |
| B2 | Run the loop as a split test | Approved 2026-11-28. Not started: no `cadence-arms.csv`, no arm scored. |
| D | Reset of the reps' builders | Rule changed by Ryan 2026-11-28 (owned only with a deal or project). In progress, not finished: see Ryan's note in `priorities.md`. |
| E | Every call logged with a disposition | Final per the Loop explainer (Ryan, 2026-11-28). Measured today: 0 calls logged this month by either rep (`scoreboard.md`). |
| C | Recency window 24 months, revisit trigger | Undecided `[ ] Approve  [ ] Decline`. No calls on 12-to-24-month rows yet. |

Waiting on data, not rows: audit #2 (Keenan to restore 20 large builders' rows), audit #3 (deed sample), audit #14 (needs Ryan as a ground rule 3 change).

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Ranking logic in force (rules/prioritization.json 2026-11-28.1)

`rules/priority-framework.md` in two lines: a builder needs outside capital at two county filings, the plan (A&D money soon) and the plat (construction loan now, our product), so recency and stage need carry 0.65 of one urgency-first score (recency 0.40, stage_need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05). `p_financed` is the graded chance the lead project already has its loan, from the three-part Elementix screen; only a site-tied loan at or above 0.85 drops a row, and every other doubt is a flag plus a Clean-up line.

**stage_need** (how soon the loan is needed; 1.0 = finished lots, construction loan now)

| Stage key | Score | Evidence |
|---|---|---|
| plan_review | 0.5 | least likely financed, loan 12-18 months out |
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

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-11-28.1)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-11-28.1 | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |
| ? | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | see log (2026-11-28) | no | not measurable yet: first run 2026-11-29, no earlier run to compare; rep feedback rows: 0 |

## Assumptions in force (`rules/assumptions.md`)

No revisit date has passed. Note on A1 to A4: none is running yet, because no allocation is approved.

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

## Rough status per rep

## Rough status per rep, 2026-11-29

allocation not approved: no slots filled. (no rough-approved.json for 2026-11-29.) The Strategist writes `rough-approved.json` only after Ryan approves an allocation.

## Rough vs Corral time, 2026-11-29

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

## Check

Row F: what changes, what Ryan decides, return with its arithmetic, HubSpot numbers with file and query id, external sources for and against (reused, said so), refuted count from `refutations.csv` (1 of 3, shadow, not held), dry run with files, eval before and after (not labeled yet), panel line, Approve / Decline. Carried rows are not edited. No number is estimated; rates are from the 2026-11-27 pull and say so.
