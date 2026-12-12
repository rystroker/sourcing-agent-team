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
