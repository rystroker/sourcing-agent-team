# Handoff: Agent Architecture thread, 2026-12-01 (to "Agent Architecture v1.2")

Written because Ryan is starting a new thread (2026-12-01: "prepare for handoff to a new thread. I'll start a new thread
called Agent Architecture v1.2"). Read this first, then `PLAN.md`, then `CLAUDE.md`, then the 2026-12-01 entries in
`.claude/agent-memory/gtm-strategist/ryan-principles.md` (Ryan's words, dated).

## Bottom line

- **The plan is approved and is the single plan for every thread: `PLAN.md`.** Its first work item is one home per fact (section 1, steps 1 to 3).
- **Everything is on `main`.** Nothing waits on a branch. Branch `claude/agent-architecture` equals `main` at handoff.
- **Your first job is tomorrow morning's run (2026-12-02, 6:02 am Eastern):** it is the first with the rolling refill, the full-mode Worker checks and the plat-date fix. Read it and report to Ryan.

## What this thread put live on `main` on 2026-12-01 (rules v2026-12-01.2)

| Change | Ryan's words | Where |
|---|---|---|
| Rough of 15, does not grow; an engagement earns a refill; no daily cap | "reps earn new builders as they successfully engage w new builders in the rough"; "1" three times | `rules/prioritization.json` `daily_cap`; `scripts/rough.py` |
| Rolling refill on; seeded with Ryan's picks (Ben 9, Mike 9 after Rock Service Station came off) | "switch on the rolling refill" | `rules/rough-approved.json`, `rules/rough-seed.json`, `runs/2026-12-01/rough-state.json` |
| A slot fills automatically only from a builder with a project in its call window, a loan check, a phone on record and a name not held | "1"; "yes, merge." | `scripts/rough.py` `load_candidates`; `call-list.csv` columns `loan_screened`, `call_window` |
| The call window reads the plat recorded date, never a lot-deed date | "the date is the plat date" (2026-11-29); "yes, merge." | `scripts/build_call_list.py` `window_group` |
| The loan check runs only when a project is in its window; plats and plans alike; it is a stopgap until Keenan's system | "there's no reason to run a screen unless..."; "1" | `loan_screen.trigger`, `loan_screen.stopgap` |
| Wake County builders eligible, flagged "no mortgage data" | "add the wake county builders to the rough..." | `build_call_list.py` |
| Worker checks in full mode: check, one retry, hold back, lead the note | "why can't you just improve daily..."; "yes" | `scripts/check_run.py`; `/daily` skill; Strategist file step 8c |
| No question-form opener in a brief | "1" | `.claude/agents/outreach-prep.md` |
| County names passed as markets map to their metro (the 12-01 run lost Austin and Atlanta) | found and fixed with the plat-date merge | `scripts/prioritize.py` |
| Shared files aligned to Ryan's decisions; a check that fails when a retired statement returns | phase 1 | `scripts/check_alignment.py`, `reference/alignment.json` |

Checks to run before any change to `main`: `python3 -I scripts/check_alignment.py` (and `--test`), `python3 -I scripts/check_run.py --test`,
`python3 -I scripts/check_rough_screen.py --date <date>`, `python3 -I scripts/check_loan_decisions.py <file>`, `python3 -I scripts/tool_guard.py --check`.

## First job: read the 2026-12-02 run and report

Expected, simulated on 2026-12-01 data: City Choice Homes fills a slot for Ben (10 of 15); Northway Homes and America
Intownhomes for Mike (11 of 15). No undated builder fills a slot. All five metros are on the list. Briefs carry two
openers. `runs/2026-12-02/checks.md` exists and its results lead Blocked / flagged in `priorities.md`; the briefs check is
likely to fail its first pass (five Rough builders had no brief on 12-01) and be re-run once. Report: what filled, what
the checks caught, the token total (12-01 was 654,063), anything broken. A check that is wrong is fixed the same day and
reported in one line (Ryan, 2026-12-01).

## Open work, in the plan's order

| # | Item | State | Needs |
|---|---|---|---|
| 1 | `PLAN.md` section 1, steps 1 to 3: one shared function for "in its window / held / reachable"; window lengths into the rules file; one place for who is in a Rough | Not started. Today the logic is in `build_call_list.py`, `window_rank.py`, `make_launch_sheets.py` and `rough.py` | A one-screen plan and Ryan's OK; `make_launch_sheets.py` belongs to the Strategist thread, so agree the change with it |
| 2 | The weekly number for Keenan and the note that starts it | Numbers ready: 22 builders in a window, 17 in a Rough, 5 left; about 42 new timely builders a month would keep two Roughs turning | Ryan's answer to "draft the note in your voice?" (asked, not answered) |
| 3 | An outcome field on Ron's Loop sequence (rep-to-list feedback) | Not started; Ron is building the sequence on 2026-12-01 | It goes on Ron's page, which the Strategist / Ron thread owns |
| 4 | The Friday flow table (count at each stage, sheet to Deal) | Not started | First one due Friday 2026-12-04 |
| 5 | Loop status view for the reps | Not started; no owner | Its owner (open for Ryan, `PLAN.md` section 8) |

## Open decisions for Ryan (one per message, recommendation first)

1. The target: 10 Project submissions a month per rep, or pull-through on a finite list? A Rough of 15 yields about 1.4 a month at the cold-builder rate.
2. Should the board show a builder under its most timely project? Four builders are in a window only through a second project (Northway, America Intownhomes, City Choice, Ben Stout).
3. Owners for the Loop status view and the submission facts.
4. Phase 1 leftovers, found by the second independent review (14 contradictions; 8 fixed): three wording conflicts inside `rules/prioritization.json` (which loans drop a project; known builders listed as "drop" and "flag"; ranking order described three ways); the Scoreboard does not lead with pull-through; "Engaged" is measured two ways.
5. The unexplained "8-brief cap" on 2026-12-01 (PresPro was skipped for it); find where it comes from.

## The four architecture phases (approved 2026-12-01)

| Phase | State |
|---|---|
| 1. One memory | Files aligned and checked by code; not passed: the second review found contradictions that need Ryan (above). Now `PLAN.md` section 1. |
| 2. Router and Workers | Six Worker checks built and wired in full mode. Not done: the Strategist still runs the scripts itself (244k of 654k tokens on 12-01); `daily.js` is an unrun draft that still calls Skip Tracing; briefs run before the Rough fills, so new fills are briefed only on the retry; `strategist_status.py --section overdue` crashes on the 1st of a month. |
| 3. Watchdog | Not started. Nothing notices when the morning run does not finish. |
| 4. Event triggers | Not started. |

## On hold, do not act without Ryan

- **HubSpot tasks and notes (route A):** "don't create tasks and notes yet." The one-builder test is a reviewed draft on file, `runs/2026-12-01/hubspot-route-a/niblock-test.md`. The guardrail was not widened.
- **Skip Tracing:** on hold (lifted once for 8 builders).
- **The mortgage check** is Keenan's to build; Ryan sent him the "what must be true" page on 2026-12-01 (`research/keenan-handoff-mortgage-check-2026-12-01.md`). Tell an owner what must be true, not how (Ryan, 2026-12-01).

## What went wrong in this thread, so it is not repeated

- **Three fixes reached `main` and each needed a second fix** (the refill ignored Ryan's 19 picks; held names and Rock Service Station; a lot-deed date read as a plat date). Each time a rule Ryan had already set lived in another thread's code or words. Before any change to `main`: `git fetch`, rebase, and read the new entries in `ryan-principles.md`.
- **The first-turn picture was a day stale.** `main` moves many times a day; the Strategist thread works in parallel.
- **A count given to Ryan was wrong (28, then 22).** Check a number against the rule's own definition and against the board before reporting it.
- **A Worker wrote a sentence into a number field and the build crashed.** That is why `check_loan_decisions.py` and `check_run.py` exist.

## Mechanics

- Work on a branch; push to `main` only on Ryan's explicit yes for that change (an automatic check refuses otherwise). `main` is what the 6:02 am run reads.
- `ryan-principles.md` is append-only and conflicts on almost every rebase: keep both sides, in order.
- Record every decision in Ryan's exact words, with the date and what prompted it. Label your own reading as yours.
- Other threads: the GTM Strategist thread (`HANDOFF.md`; it owns the launch pages, the board, the call sheets and Ron's page) and the thread for Ron's list. The cloud routine is `trig_013sR4uCnLvy3KttHrSdJ53f` (weekdays 11:02 UTC).
- No scheduled task of this thread is pending.

## How Ryan works

ADHD. One decision per message, the recommendation first, short plain words, tables for choices, the answer in the first
two lines, a short "Why" only when it helps. "adhd" from him means: restate the ask as one sentence with two or three
choices. Plan first: a one-screen plan (the goal it moves, the steps, the check) and his OK before a multi-step job.
Evidence first: cite a finding from `research/FINDINGS.md` or say "no data on record". He decides rules; under his rules,
who is on a list is the Strategist's call: decide, apply, report in one line. No agent contacts a builder, lender or rep.

## To start v1.2, paste this

> You are the "Agent Architecture v1.2" thread for Avenue One's sourcing agent team, continuing the Agent Architecture
> thread. Read `HANDOFF-agent-architecture.md`, then `PLAN.md`, then `CLAUDE.md`, then the 2026-12-01 entries in
> `.claude/agent-memory/gtm-strategist/ryan-principles.md`. Start from `main`. First turn: read the most recent morning
> run against the "First job" section of the handoff and report to me in one screen, then ask me one question: which
> open item to take first, with your recommendation. Change no files on the first turn.
