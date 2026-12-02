# Strategic Dashboard, 2026-12-02 (daily; unattended cloud run)

One row per suggested change. Nothing changes without Ryan's approval. Rows are carried until decided; no new rule row today, so no research subagents, no dry run and no `refute.py` run.

## Blocked / flagged

- Check, Builder Prioritization: Call List: pass
- Check, Scoreboard: pass
- Check, Outreach Prep: briefs: pass
- Check, The Rough: pass
- Check, Strategist: Ron's list: pass
- Check, Strategist: note and dashboard: pass
- Check note: the first check run failed only because Ron's list and this note were not yet written; they were then written and the check re-run (results above). One finding was mine: I told Outreach Prep to save its email-draft record inside `briefs/`, where the check reads every file as a brief; the record now sits at `runs/2026-12-02/email-drafts.md`. The check was right.
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered. Jev doctor ok (jev-1.14.0).
- Rep call sheets republished to their existing links after the checks passed (`rep-pages.md`).
- **Ben's call sheet is private to its owner in the republish result, so Ben may not be able to open it;** Mike's is shared with the organization. This run did not change sharing. Ryan to check.
- Seen on the republished call sheets (published as built, nothing edited; for the Strategist thread that owns them): every time chart is labelled "TODAY · Nov 30"; the three builders added today (City Choice, Northway, America Intownhomes) each show a different project from their Rough slot, with no history, lender table or similar deal; Northway's card tells the rep to ask Ryan for a HOLD reason before calling; PresPro's chart reads "Probably too late"; Caruso's card does not carry the doubt over who holds Copia Pines; Weaver's HubSpot link points to 57101861239, which HubSpot did not return today.
- **Ben Conte: nothing logged on any of his 9 Rough builders since they were assigned** (0 emails, 0 calls; ARM-E, ARM-C). The Loop day-1 call (due 2026-12-01) is one day late on 17 of 18 builders; only Baker Residential has it (Mike, voicemail). Any still unlogged tomorrow is two days late and goes on the Scoreboard flags with the rep's name.
- **Weaver Homes has three HubSpot ids.** Mike's 2026-12-01 email is on 61859839855; the Rough tracks 57101861239, which HubSpot did not return today; the Call List matches 56012774916. The split test scores Weaver as untouched until Ron merges them (Ron's list, line 1).
- **NovaCasa_BellaBrooke_RDU (Ben) entered New Submission, Capital Review and LOI Issued all on 2026-12-01.** It is the whole December headline. For Gavin: confirm the stage dates before it counts.
- Builders in doubt inside the Rough (carried; Outreach Prep's check today): Caruso Homes (Copia Pines reads as a Beazer community; no email draft; Mike emailed Caruso on 2026-12-01), Triple A (county file names another developer), Baker Residential (townhome listings), Hopper (project not confirmed), JR Homes (not confirmed that the Georgia owner runs the NC company), Weaver (its project name also sits under Ben Stout), Durham Building Co (Garman tie unconfirmed), PresPro (past its window). Triple A and Baker still have yesterday's unsent drafts in Ryan's Gmail.
- NEW HOME INC LLC now reads 3 - Working in HubSpot (yesterday's note said Disqualified). Read live today; the change is not explained by anything on file.
- Call List: HubSpot company, deal and status exports are again copies of 2026-11-30 (a live export of about 6,500 companies did not fit the run; live counts differ: Engaged 88 against 78, Pipeline 71 against 69, Working 1,143 against 1,149; `data/hubspot/export-2026-12-02.md`). Phones were read live. 7 HubSpot matches stay unsure (Jev below its gate). 19 Wake County builders flagged "no mortgage data". Eval has 0 labeled rows. The "Already in a rep's Rough" section was added by hand by the specialist: the script has none.
- Scoreboard: pre-window first-touch sets (B2, B3, B5), C3 for Ben and the engagement RP and MP sets were carried from 2026-12-01, not re-pulled; rows before 2026-11-30 in the other files are carried too. The specialist hit its turn limit once and was resumed. Yesterday's "0 builders touched" was a missing header row in its own files (fixed: Michael 34, Ben 36 in the window).
- Rep dashboard database push skipped: the registry (`surfaces.md`) lists only the template and drafts with sample data; no per-rep dashboard is published. The feed files were written (`rep-dashboard/`); comparables were skipped (no comparables.csv today).
- Keenan's sheet: 7,869 and 1,494 grid rows, last rows match the snapshot. Nothing is new since 2026-11-30.
- Callbacks and the cadence arm cannot be measured: the company properties do not exist (Ron's list, line 2).
- Skip Tracing on hold (Ryan, 2026-11-27). Three builders entered a Rough today and get their first-email draft on the next run (Ryan, 2026-12-02).
- No new rule row on the dashboard, so no research subagents, no dry run and no `refute.py` run. `conversion.md`: `reply-rate-by-touches.json` is absent.
- `rules/assumptions.md` A20 still reads 10 to 70 lots (the rule is 5 or more since 2026-11-30); it needs a History line in an attended session. This run edits nothing in `rules/`.

## Rows

| Row | What | Status 2026-12-02 |
|---|---|---|
| G | Standing approval for the rolling Rough | Approved by Ryan 2026-12-01 ("switch on the rolling refill"). First refill ran today: 3 slots filled (Mike 2, Ben 1); 9 stay open because no in-window builder is left to place. |
| Supply (not a rule) | Builders with a project in its call window | 21 on today's Call List, 19 in a Rough, 2 not placeable (one not in HubSpot, one held as a bare LLC). Keenan's levers: counties, plat dates, the 5 to 9 and over 75 lot bands (`PLAN.md` section 2). |
| F | Rough size: 15 per rep, rolling, does not grow | In force (Ryan, 2026-11-28, 2026-12-01). Today 10 and 11 of 15. |
| A | Target 10 Project submissions a month per rep | Approved 2026-11-28. December to date: Ben 1, Michael 0 (D2). |
| B, B3 | The Loop: 6 touches in 15 business days, 3 logged calls | Approved 2026-11-28. Day 1 was 2026-12-01: 1 of 18 day-1 calls logged (ARM-C); 7 of 18 builders have an email (ARM-E), all Mike's. |
| B2 | Run the Loop as a split test | Running: 9 loop and 9 control measurable since 2026-12-01, plus 3 entered today (1 loop, 2 control). No read before 120 per arm. |
| D | Reset of the reps' builders | The owner-to-blank master list (1,298) goes blank Friday 2026-12-04 by default (Ryan, 2026-12-01). Not applied yet. |
| E | Every call logged with a disposition | Final (Ryan, 2026-11-28). 1 call logged on 2026-12-01 (Michael, Baker Residential, voicemail); Ben's last is 2026-10-14 (C1). Check date 2026-12-14. |
| C | Recency window 24 months, revisit trigger `[ ] Approve  [ ] Decline` | Undecided. No calls on 12-to-24-month rows yet. |
| W (trial, not a rule) | Order by call window on the allocation board | Read on 2026-12-29 against reply and submission rates by group. |
| Loan screen | Runs only for a project in its call window; a stopgap until Keenan's system | In force. 0 new screens needed today; 48 decided, 2 dropped as recorded loans; `check_rough_screen` findings 0 (specialist's check). |
| Worker checks | Every Worker's output checked by code, full mode | First full-mode day. Results in the first lines above (`checks.md`). |

Waiting on data, not rows: Keenan's mortgage-check system and Parent-Builder mapping; the undated plats; a plan-approved date.

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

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

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-12-01.2)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-28.1 | v2026-11-28.1, approved by Ryan | yes (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-29.2 | cadence Option A (no rules/prioritization.json change; no ranking effect: the cadence sets next-touch dates, not ranks) | seeded (spec) (2026-11-28) | yes, in rules 2026-12-01.2 | not measurable yet: first run 2026-12-02, no earlier run to compare; rep feedback rows: 0 |

## Assumptions in force (`rules/assumptions.md`)

No revisit date has passed (the earliest dated one is A23, 2026-12-31). A20 still reads 10 to 70 lots; the rule in force is 5 lots or more (Ryan, 2026-11-30) and the line needs a History entry in an attended session.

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

## Rough status per rep, 2026-12-02

Approved by Ryan Stroker (2026-12-01). Activity: ok. Only activity dated before 2026-12-02 counts; a slot vacated on day N refills on day N+1.

| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |
|---|---|---|---|---|---|---|
| Michael Lipman | 11 / 15 | none | 2 (1 / 1) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |
| Ben Conte | 10 / 15 | none | 1 (1 / 0) | not on record | not on record | the Rough stays at 15 (growth retired by Ryan, 2026-12-01); logging shown as hygiene |

Window for the growth check: 2026-11-10 to 2026-12-01. Ceiling 115 (rules daily_cap.hand_ceiling).
Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.

**Flags:**
- mike: callbacks not on record (CB1 pull missing or capped)
- ben: callbacks not on record (CB1 pull missing or capped)

### Michael Lipman: refills today

- slot 3: Northway Homes (loop; Northway at Kentberry; Charlotte / Mecklenburg)
- slot 11: America Intownhomes (control; Mid Lane Reserve; Houston / Harris)

### Ben Conte: refills today

- slot 10: City Choice Homes (control; Tanglewood Manor; Houston / Harris)

## Rough vs Corral time, 2026-12-02

Window 2026-11-24 to 2026-12-01 (5 business days). Prospecting share target 55% (assumptions A14). Activity: ok. Meetings: not on record by builder (HubSpot M1 has no company). Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).

| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |
|---|---|---|---|---|---|---|---|
| Michael Lipman | 1 / 6 | 0 / 15 | 0 / 52 | not on record | not on record | 9% | -46 points |
| Ben Conte | 0 / 0 | 0 / 14 | 0 / 28 | not on record | not on record | 0% | -55 points |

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
