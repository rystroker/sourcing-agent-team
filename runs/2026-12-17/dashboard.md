# Strategic Dashboard, 2026-12-17 (Thursday; daily; unattended cloud run)

## Blocked / flagged

- No subagent tool in this session: no research subagents, no refute run, no full panel, no UX Lead gate. Every row reads **unchecked** (an unchecked row is never held). No external expert source was added today; each row says so.
- No row changes a ranking rule, weight, threshold or daily cap, so no `strategist_dryrun.py` re-rank applies. Row 2 changes when a Rough slot opens; its effect on today's Rough is counted on the row.
- Decisions register checked (`reference/decisions.md`): D-047 (no single-builder calls: rows 2 and 3 are written as rules), D-028 (owner changes need Ryan's yes), D-035 and D-048 (HubSpot gate; only Ryan's click approves), D-052 / D-053 (one door). No row contradicts a settled decision.
- Full list of the day's flags: `priorities.md`.

## Rows

Ranked by estimated return. Rows 2 and 3 replace yesterday's rows 2 to 4 (single-builder calls), rewritten as rules after D-047.

| # | What | Kind | Recommendation | Estimated return, and how | Evidence (HubSpot + file) | Refuted | Approve / Decline |
|---|---|---|---|---|---|---|---|
| 1 | Supply into the Rough: 9 projects (402 lots) wait in "Ready for your approval" on the Signal Radar; the Pool offers 0 | your click | A: approve and release the 9 today (the Release run creates the HubSpot records and loads the Pool) | 17 of 50 Rough slots are open (Mike 7, Ben 10) with 0 refill suggestions. At 6.7 Project submissions per 100 builders through a completed cadence (ours, observational), 9 builders is about 0.6 submissions a cycle; idle slots produce none | `pool.json` 2026-12-17: 628 projects, offer 0, "your approval" 9; `rough-state.json` 2026-12-17 (Mike 18 of 25, Ben 15 of 25); `hubspot-creates.json` (ready 21 Leads, 10 contacts). External source: none added today | unchecked | [ ] Approve  [ ] Decline |
| 2 | Rule: a Loop past Day 10 with steps not logged gives up its slot by itself | Rough rule | A: the slot opens 2 business days after Day 10; the builder is listed on the note that morning and is eligible again after 2 quiet weeks | Applies today to 4 builders (Mike: Ascot, Caruso, RiverWILD; Ben: NEW HOME INC), next to BUILD RALEIGH and America Intownhomes (Day 9). Frees 4 slots today: Mike 7 to 10 open, Ben 10 to 11. Control-arm builders already leave at 10 business days by rule; Loop-arm builders do not | `rough-loop-touches.csv` 2026-12-17; `rough-status.md` flags; HubSpot rough-activity pull 2026-12-17 (activity through 2026-12-16); CLAUDE.md Cadence ("D10 Email 3; then the slot opens"). External source: none added today | unchecked | [ ] Approve  [ ] Decline |
| 3 | Rule: owner follows the rep the builder responded to | owner rule | A: standing yes. When a Rough builder first engages with the rep working it, set the company owner to that rep if the owner is blank or is a rep with no engagement in 9 months; a deal's owner then matches. Each change is listed on the note the same day | Applies today to 2 builders (Kinger: company Ben, deal Mike, replies to Mike Dec 14 to 16; Robuck: owner blank, connected call and reply with Ben Dec 15). Count only, no rate | company-match pull 2026-12-17 (20360324871 owner Ben; 28686608824 owner blank); My Projects deals pull 2026-12-17 (Kinger_Alderwood_CLT, New Submission 2026-12-15, owner Mike); Ron items 43, 44; D-028. External source: none added today | unchecked | [ ] Approve  [ ] Decline |
| 4 | Mike's Rough share is 29% against the 55% target (Dec 10 to 16); it read 33% for Dec 8 to 14 | watch | No change today; goes on Friday's note as a two-window flag | Not estimated. Mike: 6 calls and 10 emails on Rough builders, 2 and 12 on Corral, 25 emails on other companies. Ben: 58% | `time-split.md` 2026-12-17 (HubSpot calls and emails, 5 business days); `runs/2026-12-15/time-split.md` | unchecked | n/a |

The 6.7 per 100 figure is ours (`runs/2026-11-27/reply-rate-by-touches.md`; research/FINDINGS.md O1, O4), observational: reps chose whom to follow up.

Panel (one line per voice) is on `priorities.md` under Ryan's note. Full panel review: skipped because no row changes how a rule reads public data.

**Learned from calls:** no new rep feedback rows (`evals/rep-feedback.csv`: 0). 15 engagement-check answers on file, none new since 2026-12-15 (`launch/engage-checks.json`). No score change proposed.

**Standing open item:** the 24-month recency window; revisit after 2 weeks of calls on 12 to 24-month rows (CLAUDE.md Open items).

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-10.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-10.2 | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| ? | daily_cap.hand_per_rep_per_loop 15 → 25, and the refill (paused since 2026-12-03) back on mid-day: 10 new builders per rep today | see log (2026-12-10) | no | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| ? | rules/workers.json: Outreach Prep paused (no briefs, no Gmail drafts) until the Loop runs as a HubSpot Sequence | see log (2026-12-10) | no | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |
| ? | `intake.web_presence` (new) and `placement.unlock_order` + "web": a builder with only freemail addresses and no HubSpot company domain is "no website" (scripts/ | see log (2026-12-10) | no | not measurable yet: first run 2026-12-17, no earlier run to compare; rep feedback rows: 0 |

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


## Rules and assumptions in force

### Assumptions in force (`rules/assumptions.md`)

Due for revisit: A1 still reads 15 (the Rough is 25 since 2026-12-10) and A3 still reads the 6-in-15 Loop (the Loop is 7 touches in 10 business days since 2026-12-08); A20 still reads 10 to 70 lots (the buy box is 5+). Each needs a dated History line in an attended session; this run does not edit `rules/`. A8, A10, A11 (monthly) are due. A23 revisits 2026-12-31.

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

### Rough status per rep, 2026-12-17

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-17 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 18 / 25 | Massengill Design-Build (Control window closed (10 business days from the first attempt)), Giddens Homes (engaged: moves to My Projects) | 0 (0 / 0) | not on record | not on record | the Rough stays at 25 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 15 / 25 | PRECISION CUSTOM HOMES & RENOVATIONS (Control window closed (10 business days from the first attempt)) | 0 (0 / 0) | not on record | not on record | the Rough stays at 25 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-25 to 2026-12-16. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)
- rough-lifecycle.csv missing: no lifecycle check today (Engaged or later cannot be seen)
- mike: Ascot Homes is past day 10 with 3 of 6 live Loop steps (still in its slot)
- mike: Caruso Homes is past day 10 with 3 of 6 live Loop steps (still in its slot)
- mike: RiverWILD is past day 10 with 2 of 6 live Loop steps (still in its slot)
- ben: NEW HOME INC LLC is past day 10 with 2 of 6 live Loop steps (still in its slot)
- no ranked candidates (call-list.csv missing or empty): nothing to fill

### Michael Lipman: refills today

- none

Locked: waiting on Michael Lipman's engagement check (Call Sheets tab):
- slot 16: Giddens Homes (engaged; locked since 2026-12-17)

### Ben Conte: refills today

- none


### Rough vs Corral time, 2026-12-17

Window 2026-12-10 to 2026-12-16 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 6 / 10 | 2 / 12 | 0 / 25 | not on record | not on record | 29% | -26 points |
| Ben Conte | 23 / 19 | 0 / 7 | 0 / 24 | not on record | not on record | 58% | +3 points |

Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.

