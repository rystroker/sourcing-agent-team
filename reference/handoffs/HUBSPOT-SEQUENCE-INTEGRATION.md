# Handoff: HubSpot Sequence Integration (2026-12-11)

**Thread name:** HubSpot Sequence Integration. **Code word:** SEQ-INTEGRATION.
**Run it as:** a Local session on `~/Desktop/ClaudeGTM` (Claude in Chrome on, HubSpot signed in). `git pull --ff-only origin main` first, then fetch this branch for this file.

## Recap
- **Decided (Ryan):** TEST-A-Land Development (HubSpot sequence **325798224**, account 20687613, private, owner Ryan, **0 enrollments**) is a clone of "The Loop: Land development" (325678518). New Loop timing, TEST-A only: D1 call + Email 1, **D2 CEO reply (optional, Ryan sends; no pause, no priority, no queue because CEO send does not work yet)**, **D3 follow-up call**, D6 Email 2, D8 call, D10 Email 3. All steps manual tasks, business days on, original 325678518 untouched. Logged in `.claude/agent-memory/gtm-strategist/ryan-principles.md` (branch `claude/sleepy-curie-9ya02f`).
- **Ryan:** "first we need to understand how this will actually be implemented and integrated into our system", "this will need to be tested", "this plan needs to be rock solid", "we need enroll contacts into sequences".
- **Open:** (1) Draft a ground-rule 2 line for browser-agent UI writes (only on Ryan's explicit yes; sequences only; never Send or Enroll without a yes; each logged in `data/hubspot-writes.csv`) and log the TEST-A edits retroactively: Ryan has not answered A/B. (2) Whether the new timing becomes the real Loop (CLAUDE.md Cadence row, spec) or stays TEST-A only. (3) Never enroll anyone without a fresh yes from Ryan.

## What exists in the repo
`rules/prioritization.json` "loop" is the one definition. `scripts/loop.py` computes plays and circles from logged HubSpot touches. `scripts/hubspot_sequences.py` (+ `.md`) builds, diffs and applies per-rep sequences, enrollments and the four Loop company fields; it is OFF and every endpoint is UNVERIFIED. Today it emits 6 live steps (CEO reply `live: false`, day 3; call day 5). `--test` fails if spec and Loop disagree.

## Expert panel findings (5 read-only reviews; model output, unverified unless marked)
**Systems:** old D3/D5 hard-coded in `scripts/callsheet_shared.py:639` and :645, `make_callsheets_from_picks.py:34`, `strategist_board.py:189`, `rough.py:32,64,692`, `CLAUDE.md:206`, `hubspot_sequences.md:9-16`, `rules/rough-seed.json`; `check_run.py:756` catches only one literal; `loop.py:177-181` clean-loop test fails after the change; Email 2 window opens after D3 so a D4/D5 email fills early; flipping the CEO step live later recolors builders mid-loop; "optional" has no field (`live:false` = off; schema has additionalProperties false); sequence code drops non-live steps (6 vs TEST-A's 7) and writes `delay_business_days: day` while HubSpot delays are likely relative to the previous step. `reference/alignment.json` has no Loop-timing entries.
**HubSpot/enrollment:** only contacts enroll (primary contact of Loop-arm builders; Control never); tasks go to the enrolling user; needs a Sales seat and a connected personal inbox; "enroll on behalf of others" is a beta needing Super Admin; UI bulk max 50 per batch, 3 emails a minute; workflow "Enroll in sequence" needs Enterprise; docs conflict on whether a service or private-app token can enroll or needs `userId`; sequences CAN be created/edited via API per the docs; a contact is in one sequence at a time; unenroll on reply (contact or whole company); due 5 pm; whether completing a manual task logs EMAIL/CALL is UNVERIFIED. Sources: developers.hubspot.com automation-sequences-v4 guide; knowledge.hubspot.com sequences articles.
**Experiment design:** 2-week Ben pilot = smoke test only; 20%->33% needs ~180 builders per arm (~9 months at 2 reps); "no worse than Control" is untestable without a margin; pre-register (engaged within 21 days, ITT, stratify by rep, seeded random assignment), freeze rules and CEO step off, re-baseline the "1 reply in 20" thresholds.
**Risk/UX:** no written rule covers browser-agent UI writes (deny list and `tool_guard.py` cover connector tools only); 3 of 4 email templates are shared with the original (clone before wording edits); test contact must be internal, tagged ZZ-TEST, excluded from counts, never deleted by agents; the optional CEO task needs a named owner (Ryan); add a rep rule: skipped tasks stay overdue, the sequence continues.

## The plan
| Stage | What | Pass when | Owner |
|---|---|---|---|
| 0 | Verify: Hub tier, seats, connected inboxes, on-behalf beta, can the token enroll | written answers | Ron, Ryan |
| 1 | Branch only: change the Loop rule (D2 CEO optional, D3 call) via `scripts/rules_log.py --add` with Ryan's words and eval score; generate the call-sheet timeline from the rules; fix every hard-coded Day 3/5; add tests (CEO-off D2 call fills D3, CEO-on case, weekend/holiday, loop.py vs hubspot_sequences agree); add alignment patterns | `loop.py --test`, `hubspot_sequences.py --test`, `check_run.py`, `rules_schema.py` pass; grep for old timing clean outside runs/research/memory; old-vs-new plays diff explained | agent, Ryan's yes before `main` |
| 2 | Enroll ONE internal test contact in TEST-A (needs Ryan's fresh yes): due dates vs `loop.py`, business days, skipped task, EMAIL/CALL logging, unenroll on reply, double enroll, no-email contact, on-behalf enroll | dates match; engagements log | Ryan, Ron |
| 3 | One rep (Ben), one real builder, after Stage 2 shows which enroll path works | circles match tasks; 0 automatic sends | Ben, Ron |
| 4 | Smoke test 2 weeks (mechanics only), then the pre-registered real test | n per arm reached | Ryan |

## Rules for this thread
No agent contacts a builder, lender or rep. No enrollment, no sends, no HubSpot write without Ryan's yes for that change (browser edits included). Nothing to `main` without Ryan's yes. Treat subagent reports as unverified model output. Reply format: bold answer first, <=5 bullets, options A/B/C with a pick, end with ONE next step.

## First task
Ask Ryan the one open question (the UI-writes rule: A draft it, B hold), then start Stage 0/1 as he directs.
