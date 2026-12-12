# Justin's 2027 plan, worked backwards to the top of the funnel (2026-12-12)

Source: "Avenue One Firm Budget Model - 2027" (Sheet `1ofQUlUdwnIyitpYTs2a4tUqB228GUfuh3u7kMqQ4iZ0`), tabs `Funnel`,
`Sourcing`, `Pipeline Inputs`, read 2026-12-12. Our rates: `runs/2026-11-27/reply-rate-by-touches.md` (cold builders,
May 2025 to Nov 2026). Our supply: `runs/2026-12-11/master-ranking.csv`. Nothing here is estimated beyond the
arithmetic shown.

## What the model says

| Model input (tab) | Q1-27 | Q2-27 | Q3-27 | Q4-27 | FY2027 |
|---|---|---|---|---|---|
| Deals sourced per month (Funnel, Sourcing) | 20 | 45 | 55 | 60 | 540 |
| Effective sourcers (Sourcing) | 3, then 5 from March | 5 | 6 | 6 | 6 at year end |
| Capacity per effective sourcer (Sourcing: capacity ÷ effective sourcers) | 10 a month | 10 | 10 | 10 | |
| Sourcers on payroll (Sourcing) | 5 | 5, then 6 | 6 | 6, then 7 | 7 |

Other model inputs: 2 planned hires in January, each effective after 2 months; 2 more automatic hires (May, November).
Blended conversion of a sourced deal to a closed loan: 30.5% by count (Funnel). Average sourced deal $14.6M.

## Worked backwards with our measured rates (cold builders)

| Step | Rate | Source |
|---|---|---|
| Builder touched → replied, today's follow-up | 23% | CLAUDE.md volume math |
| Builder touched → replied, if every builder gets 4+ touches | 39.8% | reply-rate-by-touches.md |
| Engaged → Project submission | 16.8% (34 of 202) | same |
| Builders a month for 10 submissions | 150 with full follow-up; 257 at today's behaviour | same |

| | Q1-27 | Q2-27 | Q3-27 | Q4-27 | FY2027 |
|---|---|---|---|---|---|
| Deals sourced per month (model) | 20 | 45 | 55 | 60 | 540 |
| New builders to touch per month, full follow-up (15 per submission) | 300 | 675 | 825 | 900 | 8,100 |
| New builders to touch per month, today's behaviour (25.7 per submission) | 514 | 1,157 | 1,414 | 1,542 | 13,878 |
| Per effective sourcer per month (full follow-up) | 150 | 150 | 150 | 150 | |

## Where we are

| Measure | Today | Source |
|---|---|---|
| Sourcing reps | 2 (Ben, Mike); the model starts 2027 with 3 effective | CLAUDE.md People; Sourcing tab |
| New builders per rep per month | about 21 (Rough of 25, rolling) | CLAUDE.md Split test row; not re-counted in HubSpot |
| Project submissions, December to date | Ben 1, Mike 0 | runs/2026-12-11/scoreboard.md |
| Capital Review entries, 2026 | 64 in 12 months to date (about 5 a month) | same, D1 by month |
| Builders with a qualifying project on record, all five markets | 381 | master-ranking.csv, 2026-12-11 |

## Gaps

1. **Volume per rep: about 7x.** The model needs 10 submissions per sourcer a month. At cold rates that is 150 new
   builders a month each; reps work about 21.
2. **Supply: the year needs 8,100 or more cold builders; 381 are on the ranked list.** At cold rates the plan cannot be
   met from the current list. It needs a much higher submission rate from gated builders (the list is now filtered to
   builders with a timely project, which the cold history was not), more than one project per builder, new filings each
   month, more markets, or submissions from existing relationships (left out of the cold rates on purpose).
3. **Headcount.** The model has 3 effective sourcers in January and 5 from March. We have 2.
4. **Definition.** The Funnel tab converts a "deal sourced" to a closed loan at 30.5%. Pipeline Inputs gives New
   Submission 14% and Capital Review 40%. So a "deal sourced" in the model converts about twice as well as our New
   Submissions. If the model means a Capital Review-quality project, 540 of those is about 1,227 submissions at 44%.
   Ask Justin which stage "deal sourced" is.
5. **What would make 21 builders a month enough:** 10 ÷ 21 = 48% of new builders becoming a submission, against 3.9%
   (today) to 6.7% (full follow-up) measured on cold builders.

## Not known

- The submission rate of the gated list (builders with a timely project). No outcomes yet.
- How many submissions come from existing relationships (the Corral) versus the Rough.
- New qualifying filings per month in the five markets (no daily filings feed yet).

## Panel corrections (2026-12-12; three reviewers: Strategist, measurement, budget-model analyst; model output)

| # | Correction | Detail |
|---|---|---|
| 1 | Lead with levers, not one gap number | Ryan asked what to do. Per rep per month: builders worked × engagement × submissions per engaged. Today's Rough at the 33% goal: 21 × 33% × 16.8% = **1.2 submissions a month, against 10** |
| 2 | 8,100 is a range and a ceiling | 34 of 202 is plausibly 12 to 23%; the year needs roughly 5,400 to 12,400 cold builders. The gated list's own rate is not measured yet |
| 3 | Drop "closes twice as well as New Submission" | The model's 30.5% is a product-weighted target (45/35/25/15% at a 10/45/35/10% mix). Pipeline Inputs' 14% and 40% are stage odds that are then scaled by size. Weighted by mix, Capital Review is about 30%: a "deal sourced" looks closest to a Capital Review-quality project (the analyst's inference; the model never names the stage). If so, 540 deals is about 1,225 submissions |
| 4 | Headcount | Control tab: "Sourcers today (already effective) — Michael, Benjamin and the Head of Sales". The model's 3 includes a Head of Sales not yet hired. Q1's 20 a month is 2 reps × 10; Q2's 45 needs 5 effective, so hires start in January |
| 5 | "10 per sourcer" is a staffing ratio | Control tab: Base 10, Downside 8, Upside 12, "Decided: 10". The 20/45/55/60 ramp is typed in, not derived. The model does not say whether the 10 includes relationship or referral deals |
| 6 | Lead time | Replies to follow-ups come a median of 60 to 100 days after the first touch. Builders must be touched about 3 months before the deals are due; January's 20 needed touching in Q4 2026 |
| 7 | Rough ceiling | 25 slots × 21 business days ÷ 10-day Loop = about 52 new builders a rep a month at most. Even the best case in the grid below is about 8 times that |
| 8 | Supply compare was not like for like | 8,100 is a year's flow; 381 is a standing list that refills with new filings. 540 from 381 builders is 1.4 submissions per builder |
| 9 | The Corral was left out | Existing relationships get 45% of rep time (A14) and re-engage at 43.9% (A17, observational). Split 2026 submissions Rough vs Corral before sizing the Rough's share of 540 |
| 10 | Existing pipeline | The model carries $28.4M of weighted closings from open deals, all in Jan to Mar 2027; Q1 sourcing mainly feeds Q2 and later |

Builders needed per month = deals per month ÷ (engagement × submissions per engaged). Cells: for 20 deals / for 60 deals.

| Engagement | 17% submit | 25% submit | 35% submit |
|---|---|---|---|
| 20% | 588 / 1,765 | 400 / 1,200 | 286 / 857 |
| 33% | 356 / 1,070 | 242 / 727 | 173 / 519 |
| 40% | 294 / 882 | 200 / 600 | 143 / 429 |

First action (Strategist): measure the gated Rough since 2026-11-30 in HubSpot (attempted, engaged, submissions) and
split 2026 submissions Rough vs Corral. Questions for Justin: which HubSpot stage is a "deal sourced"; does "10 per
sourcer" include relationship and referral deals; was the ramp set from the $1.6B closed target.

## Reconciled with the outside analysis (2026-12-12)

Outside analysis (artifact "2027 Top-of-Funnel Goals", built on the Monthly Builder Funnel): 833 new builders reached
→ 262 replied (31%) → 90 first deals (10.8%); 55% of deals from new builders, 45% from builders with a prior deal;
about 3,159 new builders to reach in 2027. HubSpot count (subagent, `reconcile-first-deals.md`): 93 Homebuilder
companies with a first deal in May 2025 to Oct 2026; 163 deals by New Submission date; 76 repeat. The 833 is not
confirmed (first-ever touches could not be counted exactly; email alone suggests at least 878).

The two rates measure different things. Ours (3.9%) is three reps' own cold builders, with 327 of 1,198 touched
builders dropped for earlier replies (the warmest), and a deal counted only if it entered New Submission after that
rep's first touch. Theirs (10.8%) is any rep, any builder, any first deal. All 34 of our submissions had a logged
reply, so "deals with no logged reply" is not what our count was missing. Deal create dates are partly import
batches (46 in Sep 2025, 28 in Jun 2026), so first-deal timing is loose. Both rates come from lists that were not
gated on a timely project.

Planning range, new builders to reach per month = deals × share from new builders ÷ yield:

| | Optimistic (55% new, 10.8%) | Middle (55% to 80% new, 6.7%) | Stress (80% new, 3.9%) | Capacity at about 52 a rep |
|---|---|---|---|---|
| Q1-27 (20 deals a month) | 102 | 164 to 239 | 410 | 156 (3 reps); 104 with today's 2 |
| Q4-27 (60 deals a month) | 306 | 493 to 716 | 1,231 | 312 (6 reps) |

Not safe to plan on (measurement reviewer): the 45% from existing builders rests on a 20% a month yield per builder
worked that the outside analysis itself labels an assumption (one departed rep's book ran 22%; the team's is 5 to 6%).
At 5.5%, Q4's 27 existing-builder deals need 491 builders worked a month, not 135.

The one count that narrows the range most: builders first touched May 2025 to Jun 2026, any rep; how many had their
first-ever pipeline deal within 120 days of that touch; split by whether a reply was logged first.
