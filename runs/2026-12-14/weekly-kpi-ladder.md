# Weekly KPI for the reps: the ladder and the panel's review (2026-12-14)

Ryan: "I need to establish a weekly KPI for the sales team to let them know what their goal is for each week."
Not decided. Not published to reps. Four reviewers (Strategist, measurement, rep experience, budget analyst); model
output. Funnel inputs: `runs/2026-12-12/justin-plan-top-of-funnel.md`.

## First draft (reviewed): per rep per week

12 new builders started → 4 engaged → 2 to 3 Project submissions.

## What the panel found

| # | Finding | From |
|---|---|---|
| 1 | The numbers do not chain: 12 × 33% = 4 engaged, but 4 × 16.8% = 0.7 submissions, not 2 to 3. 2.3 a week needs 19% of started builders to submit, 2 to 5 times what we measured. The rest must come from existing relationships (share not measured) | measurement, Strategist |
| 2 | A weekly outcome goal is a coin flip: a rep exactly on target for 2.3 submissions gets 1 or fewer in 33% of weeks; on target for 4 engaged gets 2 or fewer in 24% of weeks. Over 4 weeks (target 10) an on-target rep falls to 4 or fewer only 3% of the time | measurement |
| 3 | This week's results come from builders started weeks or months ago (70% of replies at touch 1; the rest 60 to 100 days later) | measurement |
| 4 | Reps control only the first rung. 12 / 4 / 2 to 3 against today's 5 / 1 / 0 is dead on arrival; ramp it (about 7, then 9, then 12) | rep experience, Strategist |
| 5 | 12 starts a week is a shared number: it needs all 25 slots to turn over every 10 days and about 12 picks released per rep a week. At 24 a week across both reps the 381 ranked builders last about 16 weeks | Strategist |
| 6 | Outcome quotas invite weak submissions; show the share reaching Capital Review (goal over 80%, history 44%) beside them | rep experience, measurement |
| 7 | Add a Corral line: contact every builder in Active Projects each week | rep experience, Strategist |
| 8 | 2 to 3 submissions a week ties to Justin's model (10 a sourcer a month = 2.3 a week) only if "deal sourced" = Project submission. If it is a Capital Review-quality project, the model implies about 6 to 7 submissions a rep a week at the model's headcount. Downside / upside: 1.9 / 2.8. No per-rep quota found in the bonus tabs (partly read) | budget analyst |
| 9 | Headline disagreement: rep-experience and measurement reviewers want a weekly goal on what the rep controls, outcomes over 4 weeks; the Strategist wants Project submissions as the headline (outcomes are the score) with a ramp (1 in week 1) | — |

## Revised ladder (for Ryan's decision)

| Line | Goal | Window | Green / yellow / red | Counted in HubSpot as |
|---|---|---|---|---|
| New builders started | 7 (weeks 1 to 2), 9 (weeks 3 to 4), then 12 | this week | steady state: 10+ / 7 to 9 / under 7 | the rep's first logged call or sent email on a builder released to their Rough |
| Loops finished on pace | 80% (placeholder; Ryan to set) | builders started 2 weeks ago | 80%+ / 60 to 79% / under 60% | `scripts/loop.py` plays; emails only until calls are logged |
| Active Projects contacted (Corral) | all | this week | — | a logged call or email on each builder in Active Projects (D-024) |
| Engaged within 21 days | 33% | rolling 4 weeks | 28%+ / 20 to 27% / under 20% | `facts.efforts()`; never the lifecycle stage |
| Project submissions | 10 | rolling 4 weeks | 8+ / 5 to 7 / 4 or fewer | deal entering New Submission, one per builder and site |
| Share reaching Capital Review | over 80% | rolling 8 weeks, shown only | 80%+ / 60 to 79% / under 60% | stage-entry date (Gavin to confirm the dates) |

Guards: exclude auto-replies and bounces from "engaged"; one submission per builder and `site_code`; ZZZ-TEST
excluded; week = Monday to Sunday ET.

Before reps see it: pull the last 4 weeks of each line per rep from HubSpot for a baseline; get Justin's answer on
what a "deal sourced" is.

## Decided (Ryan, 2026-12-14: "yes")

Headline goal = **new builders engaged**, a count per rep read over 4 weeks: 8 in the first 4 weeks, then 12, then 16.
Weekly floor = new builders started (7, then 9, then 12). Project submissions = the score, 10 over 4 weeks. Capital
Review share shown only. An engagement counts only when the builder responded and the rep answered the Quick check on
a real project. Not yet published to reps; baseline pull and the rep card come first.

## Baseline: the last 4 full weeks (2026-11-16 to 2026-12-13)

Source: the 2026-12-14 morning Scoreboard pull on `main` (`runs/2026-12-14/scoreboard-data.json`,
`scoreboard-engagement.json`, `engagement-rate.json`). No new HubSpot query was run. Weeks are Monday to Sunday.

| Per rep, 4 weeks | Ben | Mike | How it is counted |
|---|---|---|---|
| New builders started | 24 (8, 5, 6, 5) | 11 (0, 3, 5, 3) | first logged outbound touch in the rep's history (`new_builders`) |
| New builders started, never-engaged builders only | 18 | 9 | `engagement-rate.json` first touches (drops builders who had engaged before) |
| **Newly engaged, strict** | **2** | **2** | first-ever incoming email or logged meeting from a Homebuilder, any history; connected calls not counted (`scoreboard-engagement.json`) |
| Entered HubSpot's Engaged stage | 16 (1, 1, 8, 6) | 7 (0, 3, 2, 2) | lifecycle stage; a workflow can set it on a voicemail, so it is shown, never trusted alone (CLAUDE.md) |
| Connected calls | 5 | 0 | `call_replies_connected` |
| Outbound calls logged | 18 | 4 | all in the last 2 weeks; none logged in the 2 weeks before |
| Project submissions | 2 | 2 | deal entering New Submission |
| Capital Review entries | 3 | 2 | stage-entry date |

Reading: the headline KPI (new builders engaged, builder responded + Quick check answered) has no exact history. Its
closest baseline is the strict count, 2 per rep in 4 weeks, plus any connected calls on new builders (not split out).
A first goal of 8 in 4 weeks is about 4 times that baseline. The Engaged-stage count (16 and 7) is not a usable
baseline. Submissions run at 2 per rep per 4 weeks against a goal of 10.

## First goal set (Ryan, 2026-12-14: "set the first goal at 5")

New builders engaged, per rep: **5 in the first 4 weeks** (baseline about 2), then 8, 12 and 16. The weekly floor
(new builders started: 7, then 9, then 12) and the 4-week score (10 Project submissions) are unchanged.

## Past 3 weeks on the card, and what they show (2026-12-14)

Ryan: "are you able to show the past 3 weeks?" The card now lists the 3 weeks before the goal from the Scoreboard's
own weekly history. By the card's count (Rough builders who replied, had a connected call, met, or reached Engaged in
HubSpot; the Rough began 2026-12-01): Ben 2 (week of Nov 30) and 4 (week of Dec 7); Mike 0 and 0. That is a wider
count than the strict baseline above (2 each in 4 weeks: first-ever reply or meeting only). On the card's count Ben
engaged 6 in the last 2 weeks, so 5 in 4 weeks is below his recent pace; Mike is at 0. One of Ben's 6 is marked
"engaged (HubSpot lifecycle)", which a voicemail workflow can set.

## Count and goal changed (Ryan, 2026-12-14: "yes")

The weekly goal counts only a real response (a reply, a connected call or a meeting). HubSpot's Engaged stage alone
does not count until Ron fixes the workflow that sets it on a voicemail (OI-04). First goal: **8 in 4 weeks**, then 12,
then 16 (replaces 5). On this count the two weeks before the goal were Ben 1 and 4, Mike 0 and 0.
