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
