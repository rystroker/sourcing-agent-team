# Handoff: get the Scoreboard to 8.5+ with all 12 panel personas (2026-12-14)

**Thread name:** Scoreboard to 8.5. **Code word:** SCOREBOARD-8.5.
**From:** the HubSpot Sequence Integration thread (session_0126ACQkvoJwDZAx8GxWHPsg), on Ryan's words: "start a new
thread to continue this effort".

## Ryan's instruction (in his words)
- "I want to improve this such that the panel grades this a an 8.5+ out of 10."
- "Don't come back to me until this scores at least an 8.5 by all".
So: work without asking him, on the branch, until every one of the 12 personas scores 8.5 or more. Then report once.
If after 4 more rounds it is not converging, stop and tell him plainly why (some personas want opposite things).

## Hard limits
- Branch `claude/serene-faraday-06489v` only. Nothing to `main`. Publish nothing (not the GTM app, not the Reps app).
  Other threads publish the apps; see `reference/app-threads.md`.
- HubSpot read-only. No writes of any kind for this work.
- Ground rule 7: every number on the Scoreboard comes from HubSpot (the morning pull's files in `runs/<date>/`).
- Grade honestly: never tell a persona what score to give, never hide a weakness from the brief. A persona's score
  counts only if it read the real screenshot.
- The User Experience Lead gates the final page before Ryan sees it (`.claude/agents/user-experience-lead.md`).
- Ryan: ADHD; bold answer first, at most 5 bullets, tables, one next step (CLAUDE.md "How to talk to Ryan").

## Where things stand
| Round | Build | Average | Range |
|---|---|---|---|
| 1 | build 1 (`runs/2026-12-14/mocks/scoreboard-build1.png`) | 5.6 | 5 to 6 |
| 2 | build 2 (`runs/2026-12-14/mocks/scoreboard-build2.png`) | 6.7 | 6 to 7 |

Round 2 scores: SM1 7, SM2 7, SM3 7, SM4 7, SM5 7, SM6 6, CRO1 6, CRO2 6, CRO3 7, CRO4 7, CRO5 6, CRO6 7.

What still blocks a 9 (round 2, of 12): deal size and days in stage on each named deal (9); a funnel per rep with
stage-to-stage conversion rates (7); a private per-rep view (4); a rep ranking or leader marker (3); a forecast or
verdict on whether the plan is reachable (2); late steps shown twice (2); drop or restate the 84% pull-through (2);
formula and one window for the "what it takes" maths (1); HOLD and Lost reasons (1); names of engaged builders under
the count (1); a daily "yesterday" strip (1); one line "the call today" at the top (1); a coaching topic per rep (1).

## The code
- `scripts/scoreboard_page.py`: `weekly_goal()` (data), `goal()` (first card), `flag()` (Needs attention),
  `outcomes()` (The score), `cal()`, `rough()`, the two `sb-det` folds. Goals: `rules/weekly-goals.json`.
  `scripts/rough_kpi.py` `engaged_this_week(..., effort_only=True)` is the one "engaged" count.
- Render and screenshot (the build writes a generated launch file; restore it afterwards, it must not be committed):
  ```
  python3 -I scripts/scoreboard_page.py --date 2026-12-14
  cp runs/2026-12-14/launch/scoreboard.html <scratch>/scoreboard.html && git checkout -- runs/2026-12-14/launch/scoreboard.html
  node reference/handoffs/scoreboard-panel/screenshot.js <scratch>/scoreboard.html <scratch>/full.png <scratch>/phone.png
  ```
  Then copy the PNG to `runs/2026-12-14/mocks/scoreboard-build<N>.png`. Checks: `python3 -I scripts/loop.py --test`,
  `python3 -I scripts/tool_guard.py --test`, `python3 -I scripts/check_alignment.py`. `check_run.py --test` needs locally
  built call sheets (a gitignored file) and fails in a fresh clone; that is not from this work.
- Decisions and working: `runs/2026-12-14/scoreboard-audit.md`, `runs/2026-12-14/weekly-kpi-ladder.md`,
  newest entries in `.claude/agent-memory/gtm-strategist/ryan-principles.md`.

## Goals in force for the page (Ryan, 2026-12-14)
Headline: new builders engaged, real responses only (a reply, a connected call or a meeting; never a voicemail or
HubSpot's Engaged stage alone), 8 per rep in 4 weeks from 2026-12-14, then 12, then 16. Weekly floor: 7 new builders
started. Score: 10 Project submissions per rep in the same 4 weeks. Capital Review shown only.

## Build 3: what I was about to do (my choices, for Ryan's later review)
| # | Change | Data |
|---|---|---|
| A | Deals: days in current stage, size, HOLD or Lost reason, flag a deal stuck in a stage | `runs/2026-12-14/raw/my-projects/deals.csv` has `entered_current_stage` and `amount` per deal (amount is blank in HubSpot for this month's deals: show "size not on record" and put it in the "For Ron" fold). `number_of_units` / `number_of_lots` exist on deals (`reference/hubspot.md`) but are not in the pull: add them to `DEALS` in `scripts/pull_my_projects.py` through the pull queue, never by hand |
| B | Funnel per rep with real cohort rates: attempted → engaged → submitted → Capital Review, same builders | attempted and engaged since May 2025: `runs/2026-12-14/engagement-rate.json`; submitted per engaged and Capital Review per submission: `runs/2026-11-27/reply-rate-by-touches.md` (dated; say so). No median days per stage on record |
| C | Private per-rep default (a rep opens to their own row); the Team view is the manager's and carries a leader marker | the page cannot know the viewer: default from the URL hash, then the saved choice. My pick over a shared leaderboard |
| D | Late steps once: the table's late chip links to the named list; Needs attention keeps names and "Do:" | |
| E | Forecast and verdict: where these 4 weeks land at the last 4 weeks' pace, and whether the plan is reachable; say that 8 engaged cannot by itself produce 10 submissions (the rest must come from existing relationships) | counts already on the page |
| F | Drop the 84% pull-through tile; the funnel's same-cohort Capital Review rate replaces it | |
| G | Names of builders engaged since Dec 1 under each rep | rough state exits |
| H | Show the formula inline (goal ÷ rate = starts) and name each window | |
| I | One rule-based 1:1 topic per rep in the manager view | |
| J | Last working day's activity per rep, one line | `last_working_day` in `scoreboard-data.json` |
| K | One line at the top: the single most important action today (e.g. 17 open Rough slots) | |

Known conflict: SM4 (freight) wants a public leaderboard; CRO5 (culture) and SM5 (player-coach) want private views.
C is the attempt to satisfy both. If "all 12 at 8.5" proves impossible because of it, say so to Ryan with the scores.

## The panel (simulated personas; fresh subagents each round, `sonnet`, Read tool only)
Round 1 brief: `reference/handoffs/scoreboard-panel/round1-brief.md` (update its "What the page shows" section and the
screenshot path for each new build). Re-score format: `round2-brief.md`. Give each persona its earlier scores and
blockers (below) so it grades against its own complaints. Each prompt starts "Role-play a specific person and review a
page. You are a ..." and ends with the label.

| Label | Persona |
|---|---|
| SM1 · SDR manager, SaaS, 10 reps | runs a 10-person outbound SDR team; lives in activity and conversion dashboards; daily stand-up off one screen; blunt, numbers-first |
| SM2 · Field sales manager, building materials, 5 reps | sells to homebuilders and contractors; relationships and repeat customers; distrusts dashboards that reward activity |
| SM3 · Origination manager, commercial lender, 4 originators | few, large, slow deals; cares about deal quality, what clears credit, time to term sheet |
| SM4 · Inside sales manager, freight brokerage, 12 reps | manages by leaderboard, daily call blocks, public rankings; impatient with nuance |
| SM5 · Player-coach, startup, 2 reps | first-time manager carrying a number; 10 minutes a day; worries about demotivating a 2-person team |
| SM6 · Enterprise sales manager, 6 AEs | weekly pipeline reviews; activity metrics are noise; stage conversion, deal inspection, forecast honesty |
| CRO1 · PE-backed SaaS, board-facing | forecast accuracy, pace to plan, coverage; must roll up to the number promised |
| CRO2 · Specialty finance, construction lending | origination funnel and fallout per stage; speed to term sheet wins |
| CRO3 · RevOps-bred CRO | definitions, denominators, windows; numbers on one page must not contradict |
| CRO4 · Services firm, first sales team of 3 | simplicity; what a tiny team can sustain; allergic to complexity |
| CRO5 · Culture and incentives CRO | what behaviour each metric pays for; against public comparison and goals reps do not control |
| CRO6 · Turnaround operator | capacity maths; is the plan achievable with the headcount shown |

Round 2 blockers by persona (verbatim gist): SM1 funnel with rates vs target; trend arrow and rank; deal size and
days in stage with a stuck flag. SM2 names of engaged builders and what they said; amount and days in stage; funnel
with rates. SM3 size and days in stage with a stuck flag; funnel with conversion, median days and pipeline dollars;
reasons for Lost and HOLD plus a per-rep drill-down. SM4 rank column and leader marker; a daily "yesterday" strip per
rep against pace; one red/amber/green status per rep. SM5 make per-rep pace lines private or coaching prompts; merge
the duplicate late steps; days in stage and size. SM6 funnel with conversion and median days; amount, days in stage,
next step, stuck flag; private per-rep view and a ranking on conversion. CRO1 a Deals row tied to the budget with a
projected month-end and a funnel to Deal; dollars and days in stage; a one-line forecast landing. CRO2 funnel with
rates and a 4-week trend; loan amount, days in stage, aging flag, pipeline dollars by stage; drop or restate the 84%.
CRO3 fix denominators and show the formula in one window; funnel with same-cohort rates and median days; size and days
in stage plus a rep view. CRO4 fold the score's tiles and chart, keep the named deals; late builders once; one line
"the call today". CRO5 private per-rep default; neutral capacity flags, no red on goals reps do not control,
submissions as team context; a coaching trigger with one 1:1 topic. CRO6 a verdict line on whether the plan is
reachable and tie 10 submissions to 8 engaged; forecast to plan, red under 80%; days in stage and size.

## Also open in the parent thread (not this thread's job)
The Cadence card (cut or rescore: Ryan was asked, no answer); the Send module and Ron's setup list
(`reference/handoffs/RON-SEND-MODULE-SETUP.md`); decision 3 on the split test; the question for Justin on what a "deal
sourced" is. A Signal Radar redesign published to the GTM app today is on no pushed branch and is not from this branch.

## Result of this thread (2026-12-14): stopped after 3 more rounds, not converging
| Round | Build | Average | Range |
|---|---|---|---|
| 3 | build 3 | 7.4 | 7 to 8 |
| 4 | build 4 | 7.3 | 6 to 8 |
| 5 | build 5 (`runs/2026-12-14/mocks/scoreboard-build5-*.png`) | 7.4 | 7 to 8 |

Round 5: SM1 7.5, SM2 8, SM3 7, SM4 7, SM5 7.5, SM6 7.5, CRO1 7, CRO2 7.5, CRO3 8, CRO4 7, CRO5 7, CRO6 8.
Why it stopped: flat for three rounds. What still blocks is (1) HubSpot data that is blank or missing (Next step on 13 of 13
open deals, no HOLD reason field, no LOI budget, call notes not pulled, lenders owned as builder relationships), which a
read-only page cannot fill; and (2) personas who want opposite things (SM4: a ranking always on top and daily quotas on
calls; CRO5 and SM5: no ranking, no red; CRO4 and SM5: shorter; SM2, SM3, CRO6: more detail). The page can't satisfy
both sides of these.
Build 5: Today / Pipeline / Relationships views; deal pull `scripts/pull_scoreboard_deals.py` (pull queue
"scoreboard-deals"). UX Lead gate: PASS WITH FIXES; the blocking fix (phone tables clipped) and three others are in.
