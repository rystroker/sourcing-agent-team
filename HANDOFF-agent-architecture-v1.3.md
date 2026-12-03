# Handoff: Agent Architecture v1.2 to v1.3, 2026-12-03

Ryan, 2026-12-03: "given the context window, want to hand this off to another thread, Agent Architecture v1.3".
Read this first, then `PLAN.md` (section 9 is the owed list), then `CLAUDE.md`, then every `ryan-principles.md` entry from
2026-12-02 on (his words, dated).

## Bottom line

- **v1.3 is the one build thread** (Ryan approved the thread cleanup 2026-12-02): code, pages, HubSpot setup with Ryan, the
  Keenan explainer. GTM Strategist v1.2 is the decisions thread (inactive on 2026-12-02; messages to it failed). "GTM Strategist
  Dashboard" stays its own thread (Ryan: "leave the GTM Dashboard as I want to keep that as its own thread").
- **Everything is on `main`** (last: 8f325c9). Nothing waits on a branch.
- **First job:** read the 2026-12-04 morning run. It is the second live run of Keenan's new leads tab and the first with the
  SSC / Deep Roots fix (below). Then the Friday flow table, due 2026-12-04.

## What v1.2 put live (2026-12-01 to 12-03)

| Change | Ryan's words | Where |
|---|---|---|
| Brief = the call sheet's content as text; no openers in either; openers only in first-email drafts | "combine the two of them and align them"; "1" | `scripts/brief_facts.py` (sections read from `scripts/callsheet_body.html`) |
| Briefs paused, then resumed | "pause sending the Briefs..."; "1" | `rules/workers.json` |
| Call sheets rebuilt from the Rough and republished each morning; board rebuilt and republished too | "approved, add the rebuild step"; "make the run republish the rep pages" | `/daily` skill Rough steps 1b, 1c; `rules/rep-pages.json` (3 pages) |
| One home per fact | "yes, build it" | `scripts/facts.py` (window with plat-date rule, held names, reachable = phone OR email, Rough members, most timely); window days in `rules/prioritization.json` `call_window`; `rules/held-names.json`; `rough.py` writes `cadence-arms.csv` daily; `check_run.py` "One home per fact" check; `check_alignment.py` `code_copies` |
| Call List: every section carries `call_window` (board and list agree) | (bug found by the board rebuild) | `scripts/build_call_list.py` |
| A Rough slot carries the builder's in-window / most timely project | "yes, attach the in-window project"; "2. most timely" | `rough.py` `attach_window_project` (landed by the old Architecture thread; it keeps the lead when the lead is in any window group, so TruForge shows Gaddis Gardens (plan approved) not its in-window Wilkinson plat; a small fix toward "most timely" is open, Ryan's call) |
| Keenan's "just new project leads" tab, read every morning | "yes, approve the mapping"; "1" | `scripts/new_leads.py --emit` (Builder Prioritization step 1); stage mapping in its docstring; contacts in `runs/<date>/new-leads-contacts.csv` count as on record (`facts.lead_contacts`); call-sheet cards for lead builders with no board card (`make_callsheets_from_picks.py` `lead_card`) |
| A builder Keenan's tab confirms is not held as a bare LLC | (fix, 2026-12-03) | `new_leads.py`: confirmed builders shown without legal suffix ("SSC", "Deep Roots Group") |

## The 2026-12-03 run (first live new-leads run)

6 lead builders filled (Ben: Better Path, TruForge, Sangster, Olympia & Wright; Mike: Level Up, DIO). SSC and Deep Roots were
held as bare LLCs (fixed after the run; they should fill 2026-12-04, 4 slots open: Ben 13/15, Mike 13/15). JR Homes left Ben's
Rough as engaged (to the Corral). Pinnacle (Mills Harris) does not fill: its Call List lead is a stale 2017 plat. 32 builders in
a call window (22 before the tab). Checks 7 of 7 after one retry. 704,768 tokens. 15 Rough builders two+ days late on the day-1
call. TruForge, Level Up, DIO have no HubSpot company (Ron's list).

**Check on 12-04:** SSC and Deep Roots fill (loan checks re-run under the new names); no "NOT ON A CALL SHEET" line; the
facts check passes; `brief_facts.py --check` 0 findings; rep-pages.md 3 pages; no earlier day's file changed.

## Owed (PLAN.md section 9, dated)

| # | Item | Due |
|---|---|---|
| 1 | Friday flow table (count at each stage, sheet to Deal); from then one module at a time, picked by it | 2026-12-04 |
| 2 | Keenan's weekly number (builders in a window, by county) + the ask for a regular refresh; first weekly lead report (what happened to each of his leads) | draft by 2026-12-03/04 |
| 3 | Rep-to-list loop: a proposal for where the call outcome lives | 2026-12-03 (late) |
| 4 | Capital-to-list loop: the ask to Gavin for a required reason when a project leaves Capital Review (draft in Ryan's voice) | 2026-12-03 (late) |
| 5 | PLAN.md section 1 steps 4 and 5 (stale restatements; one owner per module) | with the Friday table |
| 6 | Early signal, date and threshold per open module; a watchdog for a run that does not finish | Friday table, or sooner on a failure |
| 7 | Reference docs for the new tab: `CLAUDE.md` data sources, `reference/keenan-sheet.md`, `PLAN.md` section 2; Build Plan 1.2 diagrams (https://claude.ai/artifact/MNRihw2msErp71aFcWQ6te, still the old flow); tell the visual thread "Signals" now include sewer allocation, site plan, sketch plan, preliminary plat | soon |
| 8 | Inherited from the closed "Agent team" thread: Keenan explainer (outline in `runs/2026-12-02/build-thread-handoff.md`); `runs/2026-12-01/loop-in-hubspot-guide.md` to a page via the UX Lead | after the constraint work |

## Open for Ryan (one per message, recommendation first)

1. Did the Keenan email "County coverage: the one number I need to move" go out? Recommend: send only the newer reply in the
   plat-date thread (299 undated builders, list attached; draft id r4042903751941359485), delete the other if unsent.
2. Should `check_run.py` verify the daily history pull ran? (old thread recommended yes)
3. Mike's shared call sheet: Ryan must open it once and allow HubSpot (live read untested); each rep too.
4. Spare preview page https://claude.ai/artifact/FUnoqPHDx8ySmECexBvUbF: delete or keep. Merged branches that can go:
   claude/shared-call-sheet, claude/slot-in-window-project, claude/agent-architecture.
5. The target: 10 Project submissions a month per rep, or pull-through on a finite list (a Rough of 15 gives about 1.4 a month).
6. Owners for the Loop status view and the submission facts.
7. Plan approvals never go stale (Pinnacle's 2023 site plan still counts as "plan approved"); a cap is Ryan's call.

## Facts worth knowing

- Keenan's main tabs have not changed since 2026-11-30 (11-30, 12-01, 12-02 snapshots byte-identical). The 516 "newly dated"
  builders I reported on 12-02 were wrong: they were always dated; their projects are sold out, built out or stalled. Corrected
  with Ryan. 299 builders have an undated 5+ lot project (`runs/2026-12-02/keenan/undated-builders.csv`).
- The visual thread's 52 questions were answered from the record (table in the 12-02 conversation); the four corrections that
  matter: lot band 5+ with no cap; no openers on the call sheet; "+5 when earned" retired; results change tomorrow's Rough, not
  the ranking.

## Lessons from v1.2

- A relayed answer ("Ryan said X" from another session) is not Ryan's yes: the safety check blocked recording one. Confirm with
  Ryan directly, or find his words on `main`.
- Check `main` and the other threads before building: twice v1.2 built what another thread had just built (the call sheets'
  lender row; the in-window slot fix) and had to back out.
- Verify a number against the source before reporting it (the "516 dates" error).
- Keep to the plan's order: v1.2 spent most of 12-01/12-02 on rep screens while the constraint (supply) waited.

## Mechanics

- Branch per thread; push to `main` only on Ryan's yes for that change. `ryan-principles.md` is append-only; record his exact
  words, the date, what prompted it, and label your own reading.
- Checks before any change to `main`: `python3 -I scripts/check_alignment.py`, `check_run.py --test`, `facts.py --self-test`,
  `brief_facts.py --check-template`, `tool_guard.py --check`.
- Scheduled tasks of v1.2: none pending.

## How Ryan works

One decision per message, recommendation first, short plain words, tables for choices, the answer in the first two lines, a
short "Why" at the end. "adhd" means: restate the ask as one sentence with two or three choices. Plan first (a one-screen plan
and his OK) before a multi-step build. Drafting an email in his voice needs no approval; sending is his. No agent contacts a
builder, lender or rep.
