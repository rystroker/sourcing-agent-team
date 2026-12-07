# Strategic Dashboard, 2026-12-07 (daily; unattended cloud run)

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
- Check, Priority dates: pass
- Check, Data health: pass
- Check, Ryan's private app in lock step: pass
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

## Rows

| Row | What | Status 2026-12-07 |
|---|---|---|
| G | Standing approval for the rolling Rough | Approved by Ryan 2026-12-01; **refill paused by Ryan 2026-12-03**. No slot filled: Ben 5 of 15, Mike 9 of 15. Decision 1 on the note. `[ ] Approve  [ ] Decline` lifting the pause |
| Supply (not a rule) | Builders with a project in its call window | 27 (27 on 2026-12-04). 14 in a Rough; 3 loan-clear wait (SSC, Newmark, Level Up); Sangster unsure. Keenan's sheet unchanged since 2026-12-01 |
| New leads (not a rule) | Keenan's lead tabs | 122 new, 297 held (last edit 2026-12-05). 23 live on Allocation; 99 wait on the Radar. Suggested Approve 19, Verify 92, Hold 308. None triaged |
| Flow table (not a rule) | Count at each stage, sheet to Deal | Narrowest stage: qualifying project (253) to call window (27), 11%. Same as 2026-12-04 (`flow-table.md`) |
| F | Rough size: 15 per rep, rolling, does not grow | In force (Ryan, 2026-11-28, 2026-12-01). Today 5 and 9 of 15 |
| B / B2 | Loop split test | Running: 9 loop, 5 control (`cadence-arms.csv`). 2 calls logged on Rough builders since 2026-12-01: too few to read |
| Engagement rate | Goal 33%, gold 40% | 20.7% (161 of 776): Ben 24.9% (100 of 402), Mike 16.3% (61 of 374) (`engagement-rate.json`, HubSpot, 2026-12-07; no new touches or replies in the 2026-12-05 to 12-07 pulls) |

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-01.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-07, no earlier run to compare; rep feedback rows: 0 |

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

## Rough status per rep, 2026-12-07

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-07 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 9 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 5 / 15 | none | 0 (0 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-13 to 2026-12-04. Ceiling 115 (rules daily_cap.hand_ceiling).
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


## Rough vs Corral time, 2026-12-07

Window 2026-11-30 to 2026-12-04 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 1 / 6 | 0 / 14 | 0 / 40 | not on record | not on record | 11% | -44 points |
| Ben Conte | 6 / 10 | 1 / 17 | 0 / 23 | not on record | not on record | 28% | -27 points |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.

