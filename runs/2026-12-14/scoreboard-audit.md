# Scoreboard audit by the expert team (2026-12-14)

Ryan: "the Goal Card concept can be added to the Scorecard tab. However, first audit the Scoreboard from the lens of
the expert team to improve it". Four reviewers (User Experience Lead, GTM Strategist, measurement, rep experience) read
today's build with the Weekly goal card on top (`runs/2026-12-14/mocks/scoreboard-audit/`). Model output; nothing built.

## Verdicts

| Reviewer | Verdict |
|---|---|
| User Experience Lead | "The page is a log, not a scoreboard": goal and score on the first screen, hygiene folded away |
| GTM Strategist | It shows what the reps logged, not whether projects are on pace to capital |
| Measurement | Do not add the goal card until "engaged" and "started" each have one definition; one rep can show 6, 5, 4 or 0 engagements on the same page |
| Rep experience | Reads as a manager's audit shown to the reps; compare each rep to their own goal, not to each other |

## Build 1: fixes all four agree on (small)

| # | Change | Detail |
|---|---|---|
| 1 | One "engaged" everywhere | a builder's first inbound email, connected call or meeting; never a voicemail or HubSpot's stage alone. The goal card owns the count. Calendar stars and the Rough tile use it or are relabelled "HubSpot stage"; remove "engaged this week" from The Rough |
| 2 | Retire "6 touches in 15 business days, at least 3 calls" | Cadence card and Split test caption still use it; the Loop is 7 touches in 10 business days. Cadence card: cut, or rescore Loop-arm builders with `loop.py` once 10 business days old, lists collapsed |
| 3 | New order | Weekly goal, The score, Needs attention (top 3), Last 2 weeks, The Rough; then a collapsed "Details": Engagement rate, Cadence, Activity logged, Split test, Sources |
| 4 | One submissions target | The score shows Project submissions against the goal card's window; drop "target 20 a month" beside a month-to-date 4; mark December as a partial month on the bars |
| 5 | Ron's items off the main list | "HubSpot fields to check" and "Not tracked yet" move to a "For Ron" block; "Calls vs emails" appears once (Activity) |
| 6 | "Started" means one thing | first outbound logged touch on a builder; relabel the others "slots touched", "companies touched" |
| 7 | Small numbers print as counts | Split test (20 vs 22), time split (20 and 42 touches), quarter cells under 30: counts, no percentages |
| 8 | Wording | "since May 2025 2025"; "Michael" → "Mike" on deal chips; "assumptions A14"; the Split-test note runs together; "Do: log Day 1 calls" sits over Day 5 to 8 lateness |

## Build 2: additions (medium; each needs Ryan's yes)

| # | Add | Why | From |
|---|---|---|---|
| 9 | Pace line: team Project submissions and Capital Review, last 4 weeks, against 20 | is Q1's 20 a month reachable | Strategist |
| 10 | One funnel picture per rep, 4 weeks: started → engaged → submitted → Capital Review → LOI | which step and which rep leaks | Strategist |
| 11 | Open slots on the Rough card (Ben 13 of 25, Mike 20 of 25) | the 7-a-week floor depends on releases | Strategist |
| 12 | Capital Review share per rep, as a cohort (submissions at least 60 days old) | 84% is company-wide and mixes different deals; history is 44% | Strategist, measurement |
| 13 | Each rep against their own goal and own last 4 weeks; a progress bar and named wins on the goal card and The score | side-by-side rank on every card is corrosive | rep experience |
| 14 | Engagement rate as "engaged within 21 days", cohorts at least 21 days old | recent quarters are cut off; tiny cells | measurement |

## Ryan decides

1. Hygiene cards: collapsed on the shared page (UX Lead) or moved to a manager-only view (rep experience).
2. Stars for new engagements (Ryan asked for them 2026-12-07): keep (UX Lead) or drop (rep experience).
3. Cadence card: cut (Strategist) or rescore on the Loop and collapse (measurement, UX Lead).

## Data issues found

- 2 deals have no company link, so per-rep submissions are understated.
- Stage dates can be rewritten after the fact (one deal's dates moved from 11-01 to 12-11), which inflates the 84%.
- Both reps show exactly 53 builders on the Cadence card, which looks capped.

## Build 1 done on the branch (2026-12-14; Ryan: "build it")

`scripts/scoreboard_page.py`: order is Weekly goal, The score, Needs attention (top 3; "More" and "For Ron" folds),
Last 2 weeks, The Rough, then a closed "More detail" fold (Engagement rate, Cadence, Activity logged, Split test).
Page height 5,235 px to 2,880 px. The score's submissions tile reads against the weekly goal (X of 20, 4 weeks), no
"20 a month" target; December marked "month so far". The Rough no longer repeats the engaged count; the calendar's
stars say they count HubSpot's Engaged stage. Split test caption reads the Loop from its one definition (7 touches in
10 business days); the Cadence card says it still measures the earlier cadence. Wording fixes (May 2025, Mike,
A14, Started). Not done in Build 1: the Cadence card is still scored on 6 touches in 15 days (cut or rescore is
Ryan's choice); the calendar stars still use HubSpot's stage; percentages on small samples remain. Screenshot:
`runs/2026-12-14/mocks/scoreboard-build1.png`. Not on main, not published.

## Build 1 reviewed by the UX Lead and the Strategist (2026-12-14)

UX Lead: PASS WITH CHANGES. Strategist: SHIP WITH CHANGES; no unbuilt row blocks shipping. Applied on the branch:
the submissions tile reads "0 of 20 / Ben + Mike · 10 each, Dec 14 to Jan 10 / Day 1 of 28 · previous 4 weeks: 4";
the calendar row is "Reached Engaged stage" and its total says "reached the stage"; the 3 earlier weeks on the goal
card are lighter and the Nov 23 cell reads "not tracked"; "Calls vs emails" shows once, in Activity logged; the two
deals with no company link sit in the "For Ron" fold. Page 2,706 px at desktop width; no sideways overflow at phone
width (phone layout not reviewed by the UX Lead). Open: the Cadence card (Strategist: cut; Ryan to choose); stars
still count HubSpot's stage; Build 2 order per the Strategist: open slots and builders ready to release, funnel
picture per rep, Capital Review share per rep, Rough vs Corral moved up, lead time.
