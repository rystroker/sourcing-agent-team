# Strategic Dashboard, 2026-12-11 (Friday; daily; unattended cloud run)

One row per suggested change. Nothing changes without Ryan's approval; rows carry until he decides them. No new rule row today, so no research subagents, rule dry run or `refute.py`.

## Blocked / flagged

- Worker checks: see `checks.md` and the first lines of `priorities.md`. Apps built (`launch/app.html`, `launch/gtm-app.html`), not published from this run: the hourly Publisher is the only publisher (`reference/app-threads.md`).
- Rep dashboards not updated: no per-rep dashboard is published (surfaces.md); allocation stands approved (`rules/rough-approved.json`, refill mode "suggest").
- Top items: Mike has 3 Loops 3 to 4 business days late, clocks end Monday. 15 Pool suggestions wait for Ryan's release. 31 HubSpot creates planned, not written. 9 Allocation builders have no HubSpot company.

## Rows

| Row | What | Status 2026-12-11 |
|---|---|---|
| G | Rolling Rough, Pool suggests (Ryan, 2026-12-10 "A: Pool suggests") | Ben 11 of 25 (3 engaged out today: Level Up, Concept 8, Sangster; 3 locked on the Quick check: Level Up, Sangster, JR Homes), Mike 14 of 25. Suggested on the board: Ben 9, Mike 6, waiting for release. `[ ] Release Ben's 9  [ ] Release Mike's 6` |
| Supply (not a rule) | Builders with a project in its call window | 96 ranked, 65 screened (14 unsure), master ranking 395 (143 in window). Keenan's sheet edited 2026-12-10 but its project and lead tabs are cell-for-cell unchanged: 0 new filings. Radar: 41 approved leads loaded (32 Allocation, 9 need a contact) |
| Verify rule | Rule decides, Ryan reviews exceptions (2026-12-09) | Facts for 6 more leads today; 150 still have none, 110 parcel owners unread |
| Contacts | Elementix unlocks, 25 a day, CLEAR / NO ADDRESS first | 4 paid + 4 free re-reads; 7 contacts (2 unverified). 21 slots unused today |
| HubSpot creates | Every paid contact into HubSpot (Ryan, 2026-12-10) | Planned 14 companies + 17 contacts (held 2 + 8). Not written by the unattended run. Blocked on Ron item 17 (owner optional on create) |
| B / B2 | Loop split test | 12 loop, 10 control (`cadence-arms.csv`). Too early to read (needs 120 per arm) |
| Loop pace | 7 touches in 10 business days from the first attempt (Ryan, 2026-12-08; CEO step off since 2026-12-10) | Rep steps overdue 2+ bd: Mike 3 (Caruso, RiverWILD, Ascot), Ben 1 (NEW HOME INC). Pull-backs: none (earliest clocks end 2026-12-14) |
| Engagement rate | Goal 33%, gold 40% | 20.8% pooled (162 of 777; `engagement-rate.json`, HubSpot 2026-12-11) |
| Calls | Calls vs emails, month to date | Ben 17 / 49; Mike 4 / 62 (Scoreboard C1/E1, 2026-12-11) |
| Rough vs Corral time | Target 55% Rough | Mike 27% (-28 points), Ben 49% (-6 points), 2026-12-04 to 2026-12-10 (`time-split.md`) |
| Elementix Priority re-check | 10 queued | All 10 re-screened. Onyx / Fellows Village: unsure → LOAN INTEL (Stellar Bank $2.35M land purchase loan, not construction). Others unchanged |

## Friday: flow table and map taps

| Stage | This run | Last table | Period | Source |
|---|---|---|---|---|
| Builders on Keenan's sheet | 1493 | 1493 | now | data/sheet-2026-12-11/builders.csv |
| With a qualifying project (5+ lots, plat or plan) | 281 | 253 | now | candidates.csv |
| Project in its call window | 65 | 27 | now | call-list.csv call_window |
| …with a direct contact on record | 47 | 27 | now | launch/allocation.html contacts (HubSpot + Keenan's tab) |
| …loan check CLEAR | 46 | 17 | now | call-list.csv loan_screened = yes |
| In a rep's Rough | 22 | 14 | now | rough-state.json |
| Rough builders touched (call or email logged) | 11 | 0 | week of 2026-12-07 | builder-history.csv (HubSpot) |
| Rough builders engaged (reply, connected call, meeting) | 1 | 0 | week of 2026-12-07 | builder-history.csv (HubSpot) |
| Project submissions (New Submission) | 1 | 1 | December to date | scoreboard-data.json D2 (HubSpot) |
| Projects to Capital Review | 2 | 1 | December to date | scoreboard-data.json D1 (HubSpot) |
| Deals (LOI Issued) | 1 | 1 | December to date | scoreboard-data.json D7 (HubSpot) |

**Narrowest stage:** Builders on Keenan's sheet (1493) to With a qualifying project (5+ lots, plat or plan) (281): 19% carry through.

Map opens (shared app `map_opens`): this week (Mon 2026-12-07 to today) 2: Allocation 1, Ben 1, Mike 0; 2 distinct builders. Last week: 0.

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-11, no earlier run to compare; rep feedback rows: 0 |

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

## Rough status per rep, 2026-12-11

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-11 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 14 / 25 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 25 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 11 / 25 | Level Up Contracting (engaged: moves to My Projects), Concept 8 Llc (engaged: moves to My Projects), Sangster Investments (engaged: moves to My Projects) | 0 (0 / 0) | not on record | not on record | the Rough stays at 25 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-19 to 2026-12-10. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)
- rough-lifecycle.csv missing: no lifecycle check today (Engaged or later cannot be seen)
- ben: JR Homes slot locked since 2026-12-09 with no saved Quick check (engage_checks has none): ask ben whether it was answered; if yes, the save failed
- refill suggests, the Pool decides: mike 6; ben 9 suggested on the Allocation Pool, waiting for Ryan's release

### Michael Lipman: refills today

- none

### Ben Conte: refills today

- none

Locked: waiting on Ben Conte's engagement check (Call Sheets tab):
- slot 2: Level Up Contracting (engaged; locked since 2026-12-11)
- slot 8: Sangster Investments (engaged; locked since 2026-12-11)
- slot 13: JR Homes (engaged; locked since 2026-12-09)

## Rough vs Corral time

## Rough vs Corral time, 2026-12-11

Window 2026-12-04 to 2026-12-10 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 3 / 8 | 0 / 8 | 0 / 22 | not on record | not on record | 27% | -28 points |
| Ben Conte | 12 / 12 | 1 / 4 | 0 / 20 | not on record | not on record | 49% | -6 points |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.
