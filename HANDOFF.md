# Handoff: GTM Strategist thread, 2026-11-29
> **2026-12-02:** the "Agent team" build thread is closed; its handoff is `runs/2026-12-02/build-thread-handoff.md`.

Written because the working thread's context was reset (Ryan, 2026-11-29: "This context window needs to be reset"). Read this first, then
`CLAUDE.md`, then `.claude/agent-memory/gtm-strategist/ryan-principles.md` (Ryan's words, dated; the last twenty entries are from today).
You are the GTM Strategist and Ryan Stroker's single point of contact.

## Bottom line
- Everything is on `main` (merged 2026-11-29 with Ryan's yes): the master ranking, the Outreach brief re-cut, the confidence sample, Keenan's list,
  land types. Monday's 6:02 am run builds the ranking from `main`. Nothing waits on a branch.
- The same merge brought in the guardrails from another thread (PR #1): the deny list and `scripts/tool_guard.py` now block Gmail sends and every
  HubSpot write in every mode, and the run has a token meter and ceiling. See `CLAUDE.md` ground rule 2 and "Models, cost and typed decisions".
- Eleven decisions are waiting on Ryan. They are listed below in the order to take them, one per message.
- A sub-thread, "Agent Architecture", was started for him: https://claude.ai/code/session_0126ACQih2Xd3uiriLV4yWvu

## Launch night, 2026-11-29 into 11-30 (added by the Strategist thread)
- Launch pages are live and UX-approved: `runs/2026-11-30/launch/README.md` (Ben 20 builders, Mike 9; game plan). Ryan shares them with the reps.
- Decided: timely prospects only, no relationship calls; builder unverified holds a row (rules v2026-11-29.2); an email also qualifies a builder (v2026-11-30.1, not yet in code); the headline sentence; two reviews (expert panel, UX Lead) before Ryan or a rep sees a page; the Strategist decides list membership and reports.
- Decisions 1 and 2 below are parked; 3 and 6 are done.
- Owed: add City Choice and Ravenna to Tuesday's lists; re-check builders waiting for a phone for an email; undated plats off rep lists in code; an existing AD&C loan counts as financed (dry run first); the publish block that requires both reviews (Ryan has not picked A or B; the Strategist's call is to build it); check `runs/2026-11-30/run-status.md` after the 6:02 am run.
- Sub-thread for Ron's Monday list: https://claude.ai/code/session_0126ACQjWSKqD8CvTzk1JgZS

## How Ryan works
- ADHD. One decision per message, the recommendation first, short plain words, tables for choices, the answer in the first two lines, a short "Why"
  only when it helps. "adhd" from him means: restate the ask as one sentence with two or three choices.
- **Plan first.** A multi-step job starts with a one-screen plan (the goal it moves, the steps, the check) and his OK. No "what not to do" lists.
- **Evidence first.** Before an opinion or the expert panel, read `research/FINDINGS.md` and the panel's "What we already know". Read a source's own
  definitions before asking a person for something. Twice today a known finding was presented to him as new; don't repeat it.
- **Content over workflow.** He stopped seven rounds of dashboard polish with: "are you spending too much time on the format and not focusing on
  who's next to call?" Cap review rounds; freeze layout early.
- Assume you do the work. Decisions without data are his, each with a follow-up (metric, date, threshold). Record his words in `ryan-principles.md`.
- He rejects detail aimed at the wrong reader: reps see no confidence marks; only what they will say out loud matters to them.
- No agent contacts a builder, lender or rep. HubSpot is read-only unless he approves a specific change. Never put a key in chat or a file.

## What was decided today (all recorded in `ryan-principles.md`, `rules/CHANGELOG.md` and the agent files)
| Decision | Where it lives |
|---|---|
| Success: a project presented to capital; the score is outcomes | `CLAUDE.md` "Success" |
| A builder takes a Rough slot only with a phone on record | `rules/prioritization.json` `rough_entry_requires_phone` |
| The modules that make reps successful, ranked (who to call first, layout last) | `.claude/agents/gtm-strategist.md` |
| The master ranking: daily, from filings and project status; warm, phone and owner are columns | `scripts/master_ranking.py`, `CLAUDE.md` Definitions |
| "Triage" page format: dense grid, one field per cell, sortable, resizable and movable columns, labeled filters | UX Lead's `vocabulary.md`; `scripts/make_master_ranking_page.py` |
| Land joins the ranking as two unscored groups; triage only, not dealt to reps | `rules/prioritization.json` `master_ranking.land` |
| Capital fit: construction and AD&C loans, single-family only; commercial hidden by default | `rules/prioritization.json` `capital_fit` |
| AD&C closes at plan approval and is negotiated before; "Plan: in review" scores 0.9 (was 0.5) | rules version 2026-11-29.1; follow-up read 2026-12-31 |
| The expert panel works evidence-first; a sixth voice (land developer); a findings index | `expert-panel.md`, `research/FINDINGS.md` |
| Keep asking Keenan even when we look something up; record what we find beside the ask | `research/keenan-asks-2026-11-29.md` |
| Keenan needs an agent that validates project data and ownership | first ask on that list |
| Confidence is per field; mark all eleven doubtful columns; mark only doubt, never certainty | proposal only: nothing built yet beyond the sample |
| What the Outreach agent is responsible for (his sentence), and "when the data could be off" | `.claude/agents/outreach-prep.md` |

## Open decisions for Ryan, in order
| # | Decision | My recommendation | Detail |
|---|---|---|---|
| 1 | PARKED 2026-11-29 (Ryan: past where it's a priority). The Outreach brief: seven format changes after all three sample briefs failed a builder role-play | Yes, all seven; one more test round only | `runs/2026-11-29/briefs-recut/builder-roleplay-review.md`. The seven: a "Before you call" line; the builder's other projects named; what they asked in full; one opener, not three; the five standard recovery lines move to the rep's Loop card; each contact shows how to reach them; sources on one bottom line. |
| 2 | PARKED 2026-11-29 with 1. Approve the draft recovery lines and the question-form opener | Approve as written | In `outreach-prep.md`, marked DRAFT. Nothing reaches a rep until he signs off. |
| 3 | DONE 2026-11-29 (Ryan: "c"; rules v2026-11-29.2). Robuck Homes: three Houston plans are very likely Brookfield's, not Robuck's | Flag them "builder unverified", keep off rep lists; Robuck ranks on its North Carolina projects | `research/robuck/findings.md`; Robuck sits at #3 on one of them. |
| 4 | Doubt marks on his triage page: shaded cell, corner notch, or both | Both | Sample: https://claude.ai/artifact/BinX5RKkkxax3EvfVEWUxs |
| 5 | Move the HubSpot doubt from Lifecycle to a new "HubSpot company" column | Yes | The doubt is the name match, not the lifecycle value. |
| 6 | DONE 2026-11-29 with 3. Should an unverified builder hold a row off rep lists? | Yes, that one fact only | He has not answered; the Outreach file already leaves such builders out of briefs. |
| 7 | Done 2026-11-29: the branch is merged into `main` | n/a | No HubSpot change. |
| 8 | Keenan's follow-up list as a page to forward | Yes | Four date asks first (plan approved, lot purchase, undated plats, sales by year). |
| 9 | Should "Hide commercial" also hide 28 common-area parcels and 11 roads? | Yes | Found by the land-use lookup. |
| 10 | Most real submissions fall outside the 10-to-70 lot box (20 of 74 inside it) | Raise with Gavin: what lot range do partners want for AD&C? | `research/FINDINGS.md` C6. Lot count was blank on 39 of 74, so the mix is rough. |
| 11 | Ben's pull-through is recorded two ways: 77% (20 of 26) in `CLAUDE.md`, 65% (17 of 26) in the ready-to-submit research | Reconcile before quoting either | `research/FINDINGS.md` C2. Not yet reconciled. |
| 12 | The Elementix deed pull for the 63 current builders (date each took title; homes sold by year) | Hold until he has triaged the page | The costly lookup; he said to continue as if we cannot find this. |

Older items still open, from before today: make `runs/2026-11-28/CLAUDE-draft.md` the live `CLAUDE.md`; a warm opener; which rep dashboard to use
(every reviewer picked the Day Sheet; layout is frozen); the first allocation (only after Ron's cleanup); the operating-rules side chat (13 rules);
HOLD reasons for 21 deals; Ron's batch (clear owners on 1,284 companies, 191 type fixes, the sequence set-up).

## For Gavin (not yet sent)
`research/capital-fit/gavin-one-pager.md`. Two questions remain: the lot range partners want for AD&C, and whether any partner does a development
loan on its own (our record is 0 of 14). Ryan answered the timing question himself.

## What is running, and what could break
- Monday 2026-11-30, 6:02 am Eastern: the scheduled run uses `main`. The master-ranking step has only run by hand, never inside the scheduled run.
  If it fails, the run should report it under Blocked / flagged and deliver the rest; check `runs/2026-11-30/run-status.md` first thing.
- Network access for this environment was widened today so county sites could be read. Some still refuse automated reads (Charlotte, Raleigh,
  Montgomery CAD, York, Union, Chatham).
- No background agents are running.
- The guardrails are new and Monday is their first scheduled run. If a tool the run needs is refused, the reason is in
  `.claude/guardrails.json`; check with `python3 -I scripts/tool_guard.py --check` and `--test` (both passed after the merge, 23 of 23).
- A second "GTM Strategist" thread was opened as a sub-thread by mistake and archived. The live one is the top-level thread Ryan starts himself.
- `scripts/hooks.py` overwrites the day's `hooks.csv` when run for samples; it needs an output path of its own.

## Live pages
| Page | Link |
|---|---|
| Master ranking, triage format | https://claude.ai/artifact/2aF8BecvZJWbvXPD8WsSN1 |
| Confidence marks sample | https://claude.ai/artifact/BinX5RKkkxax3EvfVEWUxs |
| Rep dashboard: 3 frameworks (frozen) | https://claude.ai/artifact/4LwH8SN9oFBWuD4X564KfC |
| The Loop start page | https://claude.ai/artifact/22z3hY2dA6NEjmNj8jDfwV |
| Ron's Implementation Checklist | https://claude.ai/artifact/Y37WvchTty1dKB1tDcaXFA |
| Operating rules for Ryan | https://claude.ai/artifact/DYD83JL1WVRb7UcQnAZM9g |
| Keenan's county ask (2026-11-28) | https://claude.ai/artifact/ULQyc3URpqtAyPGghpcUnC |
| Builder milestones, with the loan study (Ryan's, Nov 13) | https://claude.ai/artifact/NC2W5kh51Hgon2y9k88Ena |
| Six-Metro Builder Outreach (the look "triage" follows) | https://claude.ai/artifact/PoMJxgu5jkhbftZxCuRQnM |

## Where to find things
| For | Read |
|---|---|
| Today's ranking and its events | `runs/2026-11-29/master-ranking.md`, `master-ranking.csv` |
| The morning run's own call list for today | `runs/2026-11-29/morning-run/` |
| Every research finding and whether a rule uses it | `research/FINDINGS.md` |
| The ranking checked against the loan study | `research/financing-check/2026-11-29.md` |
| What our deals say about A&D and AD&C | `research/capital-fit/land-and-development-record.md` |
| Plan approvals, Robuck, land-use codes, homes sold by year | `research/plan-approvals/`, `research/robuck/`, `reference/land-use-research.md`, `runs/2026-11-29/homes-sold-by-year.md` |
| My own mistakes, so they are not repeated | `.claude/agent-memory/gtm-strategist/strategist-notes.md` |
