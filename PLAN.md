# The plan (approved by Ryan, 2026-12-01)

One plan for every thread. Ryan, 2026-12-01: "we need to create a plan that allows us to stand up a process while we build
specific modules and/or dashboard that we can hand of to the reps"; then "rewrite the plan around the five, one home per fact first".
Status: approved 2026-12-01 ("yes, approve the plan"). It is the single plan every thread works from. Nothing here changes a
rule; where it proposes one, it says so and waits for Ryan. Changes to this file are made by the Agent Architecture
thread, with Ryan's yes, and dated at the bottom.

## Summary

- **The reps run one process from today**, using what exists. Modules replace manual steps one at a time, and the process does not change when one lands.
- **Each fact has one home and each decision one owner.** Every script, page and thread reads the fact from its home. This comes first.
- **The work follows the constraint.** Today that is supply: 22 of 1,493 builders have a project in its call window. The next module is always the one at the narrowest point.

## 1. One home per fact (first)

Why first: on 2026-12-01 three fixes reached `main` and each needed a second fix. Each time a rule Ryan had set lived in
another thread's code. The call window is written twice, the held names live inside one script, and who is in a Rough
sits in four files.

| Fact | Its one home | Who decides | Who may write it | Today it also lives in |
|---|---|---|---|---|
| What is true about a project (stage, plat date, lots) | Keenan's sheet | Keenan | Keenan | nowhere else; our snapshots are copies |
| What loans are on a project | Keenan's mortgage data (handed off 2026-12-01) | Keenan | Keenan; our stopgap check until his exists | `decisions-loan.csv` per run, `data/decisions-cache.json` |
| Which name is a builder, and its parent | Keenan's parent-builder map | Keenan | Keenan | a list inside `make_launch_sheets.py`; `unmapped-entities.csv` |
| What happened with a builder (calls, emails, replies, owner) | HubSpot | the rep logs; Ron maintains | reps, Ron; agents create records only | `phones.csv`, `board-hubspot.json`, contact lists per run |
| Ryan's decisions | `ryan-principles.md`, his words, dated | Ryan | every thread appends; nobody edits | restated in `CLAUDE.md`, six agent files, the README |
| The rules as numbers (lot band, windows, Rough size) | `rules/prioritization.json` | Ryan | one thread at a time, logged in `rules/CHANGELOG.md` | window lengths written into `window_rank.py` and again into `make_launch_sheets.py` |
| Is a project in its call window | one function, read by every script | Ryan's rule; the Strategist applies it | the build thread | three scripts, two of which disagreed on the date field until today |
| Who is in each rep's Rough | `data/events/funnel.csv` (rough_record events; `runs/<date>/rough-state.json` is the day's view, step 6) | Ryan picks or the refill fills; the Strategist approves | `rough.py`, `load_picks.py`, `rough_remove.py` (they record each change) | `cadence-arms.csv`, `rules/rough-seed.json`, the call sheets |
| The plan | this file | Ryan | the Architecture thread | three threads' handoff notes |

What changes, in order:

| # | Step | Done when |
|---|---|---|
| 1 | One shared piece of code answers three questions for every script: is this project in its window, is this name held, can this builder be reached | The board, the Call List and the refill give the same answer for every builder on a given day; a code check compares them each morning |
| 2 | The window lengths (90 days, 120, 143, 12 months) move into the rules file | No script carries its own copy; the alignment check fails if one returns |
| 3 | Who is in a Rough is written in one place; the call sheets and the arms file are built from it | Changing a pick in one file changes every page |
| 4 | `CLAUDE.md` and the agent files point to a decision instead of restating it, wherever a restatement has gone stale before | The independent contradiction review finds zero (it found 19, then 14, on 2026-12-01) |
| 5 | One owner per module (table in section 6). A thread reads the other threads' new entries in `ryan-principles.md` before it changes `main` | No fix to `main` needs a second fix for a rule already on record |

## 2. The constraint

The flow from the counties online on 2026-12-01 (27 counties, 5 metros):

| Stage | Count |
|---|---|
| Target builders on Keenan's sheet | 1,493 |
| With a qualifying project (5 lots or more, plat or plan) | 218 |
| Project in its call window, by plat or plan date | 22 (13 plans, 9 plats) |
| Already in a rep's Rough | 17 |
| Left to fill a slot | 5 |
| Rough slots, two reps | 30 |

- The narrowest point is timely, reachable builders. Work on rep screens does not widen it.
- Three levers, all Keenan's: more counties; plat dates on the builders that have none (6 of them have recent activity and are one date away); projects of 5 to 9 and over 75 lots, which the sheet does not list yet.
- His scoreboard is one number: builders with a project in its call window, by county, sent weekly.
- A second possible constraint cannot be measured yet: neither rep has logged a call since 2026-10-14.

## 3. Two feedback loops

| Loop | What flows back | State | First step |
|---|---|---|---|
| Rep to list | The call outcome: needed capital, had a lender, timing off, wrong person, not their project | 0 outcomes on record | An outcome field on the Loop sequence Ron is building |
| Capital Team to list | Why a submission was passed on | 142 of 155 lost deals carry no reason | A required reason when a project leaves Capital Review |

Without these, a low share of builders becoming Project submissions cannot be traced to the list, the data or the call.

## 4. A plan that steers itself

- **Every Friday, one table:** the count at each stage from sheet to Deal, this week against last. The narrowest stage gets the next module.
- **One module in build at a time.** It is finished when it is handed over, not when it is written.
- **The handover test, the same for every module:** a walkthrough by someone who did not build it, playing the rep at 9 am from the screen alone; the expert panel on content and the User Experience Lead on layout; a code check that runs every morning; Ryan's OK. Ryan tells the reps; the agents never contact them.

## 5. Delay and failure

- Outcomes arrive late: a reply after the first attempt comes a median of two to three months later (finding O5); created to funded took a median 112 days (finding C7). So each module carries an early signal, a date and a threshold.
- Every step has a named fallback for the morning it breaks. Since 2026-12-02 each Worker's output is checked by code, re-run once on failure, and held back if it fails again.
- Still missing: a watchdog that notices when the morning run itself did not finish (phase 3 of the architecture work).

## 6. The process the reps run today, and what stands behind each step

| Step | Who | How it works today | Module that replaces the manual part | Owner | State |
|---|---|---|---|---|---|
| 1. Who to call | Agents | The Rough: up to 40 per rep (15 until 2026-12-10, 25 until 2026-12-23), refilled from the Allocation Pool on Ryan's release | The Rough and its refill | Architecture thread | Live 2026-12-02 |
| 2. Reach the decision maker | Ron, agents | HubSpot contacts; Ron's lookup list | Contact lookup | Ron's thread | On hold; list with Ron |
| 3. Facts right | Keenan | The sheet; our stopgap loan check | Keenan's data: counties, plat dates, mortgage data, parent-builder map | Keenan | Handed off 2026-12-01 |
| 4. Work the Loop and log it | Rep | Ron's HubSpot sequence | The Loop in HubSpot | Ron | Being built 2026-12-01 |
| 5. See where each Loop stands | Rep | Nothing | Loop status view | not assigned | Not built |
| 6. Know what to say | Agents | A brief and call sheet per builder | The brief, where the rep works | Strategist thread | Built; not in HubSpot |
| 7. From yes to a Project submission | Rep | The three questions; the deal pipeline | Submission facts | not assigned | Not built |
| 8. Read the results and decide | Ryan | Morning note, Scoreboard | Scoreboard led by pull-through; the Friday flow table | Strategist thread | Runs; layout change open |

## 7. Order of work

| # | Work | Why now |
|---|---|---|
| 1 | Section 1, steps 1 to 3: one home for the window, the held names and the Rough | It caused three repeat fixes in one day; everything else builds on it |
| 2 | The weekly number for Keenan, and the note that starts it | It is the constraint; it costs one table |
| 3 | The outcome field on Ron's sequence | Ron is in HubSpot today; adding it later costs a second setup |
| 4 | The Friday flow table | It picks module 5 onward from evidence, not from a list |
| 5 | Loop status view | The one process step with nothing behind it |

## 8. Open, for Ryan

- **The target.** A Rough of 15 gave about 21 new builders a month per rep (25 from 2026-12-10: about 35), about 1.4 Project submissions at 6.7 per 100 (cold-builder rate; no data yet for picked, timely builders). The approved target is 10 a month per rep. Ryan has since said the list is finite and pull-through is what matters. Which number is the goal?
- ~~**Infill and plan-approved builders.**~~ Decided 2026-12-02: a Rough slot and its card show the builder's most timely project (Ryan: "yes, attach the in-window project"; "2. most timely").
- **Who owns** the Loop status view and the submission facts.

## 9. Status and owed deliverables (2026-12-02)

Ryan, 2026-12-02: "update my owed deliverables for this plan". The honest read first: since the 12-01 handoff most work went into rep
screens (briefs, call-sheet rebuild and republish), which section 2 says come after the constraint.

| Part | State on 2026-12-02 | Owed next, with date |
|---|---|---|
| 2. The constraint | 22 builders in a call window (board and Call List agree). Keenan's sheet has not changed since 11-30 (snapshots 11-30, 12-01, 12-02 identical), so there is no refresh. Reply to Keenan drafted, unsent: dates for 299 builders with an undated 5+ lot project (`runs/2026-12-02/keenan/undated-builders.csv`). Reachable now means phone or email (code on main; live once Builder Prioritization adds `email_on_record`) | Ryan sends the Keenan reply. Weekly number for Keenan (builders in a window, by county) and the ask for a regular refresh: draft by 2026-12-03. The refresh, not dating old plats, is the lever: the 864 dated builders outside scope are sold out, built out or stalled |
| 3. Rep-to-list loop | 0 call outcomes on record. The outcome field did not ride on Ron's sequence (Ron limited to the sequence and skip tracing, 12-01) and has no home | A proposal for its home (the call sheet or HubSpot call disposition), for Ryan's yes: 2026-12-03 |
| 3. Capital-to-list loop | 142 of 155 lost deals carry no reason; nothing asked of Gavin | Draft the ask to Gavin (a required reason when a project leaves Capital Review), in Ryan's voice: 2026-12-03 |
| 4. Plan steers itself | Friday table not built. Several modules were in flight at once (briefs, sheet rebuild and republish, facts, board) | Friday flow table, sheet to Deal: Thursday 2026-12-03 for Friday 2026-12-04. From then on one module in build at a time, picked by the table |
| 1. One home per fact | Landed 2026-12-02 (`scripts/facts.py`; window lengths in rules; held names one list; the Rough state the one record; a morning agreement check). The board and the Call List agree (22). Slots show the most timely project | Step 4 (stale restatements in CLAUDE.md and agent files) and step 5 (one owner per module): with the Friday table |
| 5. Delay and failure | Worker checks with one retry every morning, plus the new agreement check. No module has an early signal, a date and a threshold. No watchdog for a run that does not finish | Signal, date and threshold for each open module: on the Friday table. Watchdog: after the Friday table picks it, or sooner if a morning run fails |

## 10. Systems plan: simple architecture (approved 2026-12-08)

Ryan, 2026-12-08: "how would you improve your plan from the lens of a systems engineer who is hyper focused on simple
architecture to prioritize data organization and systems scaling?" → five steps, approved ("go"). Step 6 added
2026-12-09 (Ryan: "b"). Each step lands on a branch, is proved by `check_run.py`, and merges on Ryan's yes.

```
Keenan's sheet ─┐                                   ┌─► Allocation board ─┐
HubSpot ────────┼─► scripted pulls (4) ─► one id (1)┼─► call sheets ──────┼─► one build (5) ─► published apps
Elementix ──────┘     schemas/pulls/      registry  └─► funnel log (2) ───┘    refresh_today.py
                                          rules (3): parameters only, schema-checked
```

| # | Step | What it means | Status |
|---|---|---|---|
| 1 | One identity | One builder_id per builder (`data/registry/builders.csv`); every join goes through it | Done 2026-12-08 |
| 2 | One funnel event log | Every stage change and touch appended once to `data/events/funnel.csv` | Done 2026-12-09 |
| 3 | Lean validated rules | `rules/prioritization.json` parameters only; reps in `rules/team.json`; both schema-checked | Done 2026-12-09 |
| 4 | Scripted pulls | Every HubSpot pull is `--plan` / run read-only / `--build`, validated against `schemas/pulls/`; nothing typed by hand. Results saved by `scripts/pull_queue.py` from the session transcript, never copied (add-on, Ryan 2026-12-09: "A, add it on top") | Done 2026-12-09 |
| 5 | One build | Apps built only from dated sources; `refresh_today.py` is the one mid-day path; check_run "One build" fails a hand edit | Done 2026-12-09 |
| 6 | Retire `rough-state.json` as a record | The funnel log is the only record of who is in a Rough and why they left; `rough-state.json` is the day's view, rebuilt from it | Done 2026-12-09 |

**Step 6 in chunks** (25 scripts read `rough-state.json`; 4 went through `scripts/facts.py`). Done 2026-12-09, all three:
1. **One reader.** Every script reads the Rough through `facts.py` (`rough_state`, `rough_history`); only rough.py, load_picks.py and rough_remove.py write the view, and check_run reads the run folder it checks. Proof: every output unchanged.
2. **One writer.** `rough.py` appends each slot change (entry, arm, exit and why, held slot, callback) to the funnel log, and `facts.py` derives the Rough from it. Proof: check_run "funnel" parity (state vs funnel) shows no difference for 5 morning runs.
3. **Retire as a record.** `rough.py` starts from the funnel log replayed to yesterday (`scripts/rough_events.py`), never from an earlier `rough-state.json`; each change to a slot, exit, removal or rep setting is one `rough_record` event. The file stays as the day's view (25 readers, like the apps in step 5) and check_run "funnel" fails when it differs from the log. Proof: every Rough view since 2026-12-01 replays exactly; today's rough.py output identical; funnel events identical (281 of 281).

## 11. The target lead process (adopted 2026-12-09)

Ryan, 2026-12-09: "deeply analyze the process to date ... as a GTM RevOps expert" → three approaches ranked → "First establish
the optimal process" → "A yes". Builder-first, trigger-driven, verify once; the filing pipeline cleanup sits under it.

```
0 Builder universe (verify once, monthly)  Keenan Builders tab + Elementix company + HubSpot -> one builder id
1 Triggers (dated, sourced)                 plat recorded, plan filed/approved (Keenan); lot purchase deed, construction loan paid off (Elementix)
2 Qualify the project (automatic, same day) buy box, timing window, lots tied to this builder, not already financed
3 Reach (contact order, once per builder)   HubSpot -> Keenan -> Elementix free re-read -> unlock (cap) -> Needs contact
4 Approve (exceptions only)                 rule passes -> Allocation Pool; Ryan decides only what the rule cannot
5 Engage                                    the Loop, opener names the trigger
6 Convert                                   Quick check -> Project submission -> Capital Review
7 Learn (weekly)                            trigger -> engaged -> submitted by trigger type and source; Keenan's weekly number
```

**Qualified = 6 gates, every one proven (Ryan, 2026-12-09: "a").** Unknown is a fail, never a pass. The gates run in this order, free checks first, paid last; a lead is reported at its first miss (Ryan, 2026-12-11: "the order Is Important", then "a").

| Gate | Passes only if | Proof |
|---|---|---|
| Timely | in or near the call window, not already building | filing date + permit count |
| Real homebuilder | builds homes for sale; not a land developer, vendor or nonprofit | registry + Elementix company |
| Real project | 5+ single-family lots, named, plan or plat | Keenan's filing |
| Not financed | open construction loans cover under 75% of the lots | Elementix loan check |
| Truly theirs | the parcel owner or deed matches the builder | two sources: Keenan + Elementix deed / parcel owner |
| Reachable | a deliverable email or working phone for a decision maker | contact order, confidence "verified" |

Only all six at "verified" go to the Pool automatically; "likely" is an exception. Precision is measured by the rep's
Quick check ("project right?") on every first conversation plus a 10-lead weekly sample; target 90%+, auto-approve pauses
after two weeks under 80%; every miss is traced to its pattern and fixed by rule. Exceptions are worked as patterns, each
with one playbook decided once (facts not gathered, builder unknown, no contact, wrong timing, not home-building, lots
unknown, loan unclear). The "truly theirs" gate is the Signal Radar address check (option A: parcel owner matches the builder).

**The sales manager's workflow (Ryan, 2026-12-09: "a", auto-approve with undo).** Daily, about 10 minutes on one screen:
morning digest (new triggers, leads auto-approved to the Pool with an undo, open slots) -> exception patterns -> allocation
(the Strategist proposes, Ryan confirms) -> reps (late Loop steps, Quick checks waiting, CEO replies due). Weekly, Friday,
about 30 minutes: results by trigger and source, Keenan's note and Ron's list, rule proposals with evidence.

Every lead has one owner, one next step and a deadline. Open, needs Ryan before it is built: ground rule 3 widened for the
loan-payoff trigger (adopting the process says yes in principle; the CLAUDE.md wording comes to him for a yes); the target
(10 submissions a month per rep vs about 42 new builders a month from two Roughs of 15).

## 12. MVP, stamped 2026-12-10

Ryan, 2026-12-10: "I want to tidyup all of my ongoing efforts and stamp the MVP. What's outstanding?" Git tag
`mvp-2026-12-10` on main. Section 9 (2026-12-02) is superseded by this section.

**Stamped:** gate GREEN at commit `aa8d16f` (2026-12-10 22:2x UTC, `runs/2026-12-10/mvp-check.md`): 30 self-tests, 29 checks,
2 rep saves. The cloud can't push tags (403), so the tag is set from Ryan's Mac:
`git fetch origin && git tag -a mvp-2026-12-10 aa8d16f -m "MVP 2026-12-10" && git push origin mvp-2026-12-10`.

**Live on main**

| Part | What runs | Where |
|---|---|---|
| One identity | one builder_id per builder; Elementix owner entities tied to builders | `data/registry/builders.csv`, `scripts/registry.py` |
| One funnel log | every stage change, touch and Rough record; one `qualified` event per lead change; weekly precision | `data/events/funnel.csv`, `scripts/funnel.py` |
| Rules as data | ranking, intake gates, patterns, contacts, placement, address check; logged and schema-checked | `rules/prioritization.json`, `rules/prioritization-log.csv` |
| Scripted pulls | HubSpot pulls and the parcel-owner pull validated against schemas | `schemas/pulls/`, `scripts/pulls.py` |
| One build | apps built only from dated sources; the morning run publishes both apps, and the thread that changes main publishes (D-014; no hourly Publisher) | `scripts/refresh_today.py`, `reference/app-threads.md` |
| The Rough | replayed from the funnel log each morning | `scripts/rough.py`, `scripts/rough_events.py` |
| Lead engine | 6 gates per lead (gate 3 = parcel owner, holds on fail), one stage list, one lead file, unlock queue as a view | `scripts/verify_rule.py`, `scripts/leads.py`, `runs/<d>/leads.json` |
| Paid contacts | every contact we pay Elementix for goes to HubSpot; the release sets the owner; the repo holds ids only | `scripts/hubspot_sync.py`, `data/hubspot-writes.csv` |
| Guards | tool guard (no sends, HubSpot creates and owner-only updates, every unlock logged, no daily cap), check_run (25 checks, each proven by a planted error) | `scripts/tool_guard.py`, `scripts/check_run.py` |

**Open after the stamp**

<!-- open-items:start (generated by scripts/open_items.py from data/open-items.csv) -->

30 open, 15 done. Register: `data/open-items.csv`.

| Id | Owner | Item | Unblocks |
|---|---|---|---|
| OI-01 | Ron | Item 17 (URGENT): owner optional on create for companies and contacts | 7 company creates (Exeter, Skyline, Speight, CLEAR, SHAIL, LAMCO, MX4); untracking the 3 old contact files |
| OI-02 | Ron | Items 18-20: JR Homes company 31650454351 is JR Homes of Alabama LLC (contact 269267259247 may be wrong); Raleigh Custom contact 31527 association; Arthur Rutenberg possible duplicate 91894833997 | right company on cards |
| OI-03 | Ron | Item 7: a CEO mailbox or property that tells Ryan's Day 3 reply apart from a rep email | the Loop's CEO reply step (rules loop step 3 live=false until then) |
| OI-04 | Ron | Voicemail sets Engaged: workflow New - 4. Lifecycle Stage - Engaged (flow 1853068182) | true Engaged counts; engagement rate |
| OI-05 | Ron | Lifecycle resets to Working: Precision, New Home, Ascot, Massengill, Newmark | Engaged counts |
| OI-06 | Ron | Concept 8 merge; Raleigh Custom Homes DQ reason; Impression and Weaver Rough slots on the wrong company (items 1, 15) | right company on cards |
| OI-21 | Ron | Build The Loop as a HubSpot Sequence per rep (6 tasks: D1 call + Email 1, D5 call, D6 Email 2, D8 call, D10 Email 3), spec scripts/hubspot_sequences.md | reps approve steps instead of tracking them by hand (Outreach Alignment 2026-12-10) |
| OI-07 | Keenan | City or APN on NC site addresses | gate 3 on ~10 NO_SITE Pool leads |
| OI-08 | Keenan | Closed-loop capture (money picture, one-tick outcome, lost reason) | retire the interim engage_checks store |
| OI-09 | Keenan | The weekly number by county | county refresh cadence |
| OI-10 | Gavin | A required reason when a project leaves Capital Review; confirm Capital Review stage dates | Capital Review as a target |
| OI-11 | Ryan | Two stage phrases: 'Sketch plan approved'; 'Preliminary plat approved; construction plans in town review' | stage mapping for those leads |
| OI-12 | Ryan | 5 contacts held for risky emails (AISLA, Videlle, Hayden Marshburn, Phil Stone, W & W): A phone only / B hold / C both flagged | those 5 leads' contacts |
| OI-13 | Ryan | Engaged at intake reads HubSpot lifecycle; the target (PLAN.md section 8); git history holds old contact files; email opens on Call Sheets | lead intake; data hygiene |
| OI-14 | Ryan | Next trust-audit step: voicemail Engaged count / Wrong info button / provenance map | rep trust in the cards |
| OI-15 | Ryan | Riverway Homes (wrong address and lots) holds a locked slot in Ben's Rough: keep or release | 1 slot for Ben |
| OI-16 | Ryan | Delete the old remote branches on GitHub (the cloud can't); list generated by scripts/branch_report.py in reference/branches-to-delete-2026-12-10.txt | a clean branch list |
| OI-24 | Ryan | Add the sensitive-data check back on Data refresh pushes (dropped 2026-12-22, D-106: 'We will add back in at a later date') | a data-leak check on what the refresh commits |
| OI-17 | Ben | Re-enter the Quick check for JR Homes and Designer Construction | 2 locked slots; the MVP gate's rep save |
| OI-18 | Ben | New Home Inc: Day 8 call to Dallas Poulk; Email 3 by Dec 15 | New Home's Loop |
| FLAG-dates | REPS | Priority dates: every Priority project dated: 2 finding(s), e.g. Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1) | a true card for the reps |
| FLAG-elementix | REPS | Elementix: every Priority project loan-screened: 3 finding(s), e.g. Priority project with no usable Elementix screen: Dostie Homes LLC · EverRange (Parcels 26B/18) (new to Priority: no Elementix screen on rec | a true card for the reps |
| FLAG-facts | REPS | One home per fact: Rough, arms, sheets: 6 finding(s), e.g. Arthur Rutenberg Homes franchise (ben's Rough) is a held name | a true card for the reps |
| FLAG-funnel | REPS | Funnel log: the one record; the Rough view and Rough log match it: 12 finding(s), e.g. Rough log: Arthur Rutenberg Homes franchise (ben, 2026-12-11, slot) is in rough-state.json but not in the funnel log | a true card for the reps |
| FLAG-health | REPS | Data health: our refreshes ran: 1 finding(s), e.g. Elementix refresh failed: 3 Priority projects not checked | a true card for the reps |
| FLAG-ledger_table | REPS | Ledger: every project in the Builder Signal Master Data Table is on the Project Ledger: 1 finding(s), e.g. Ledger: 10 project(s) current on the Project Ledger are not in today's gate run, e.g. cl:S-48491-00258/Risewell Homes; pi:10314658; pi:11528 | a true card for the reps |
| FLAG-views_agree | REPS | Ledger views: every view's totals equal the Project Ledger's (D-067): 2 finding(s), e.g. Signal Explorer: projects 1057 vs ledger 1058 | a true card for the reps |
| OI-19 | REPS | Untrack runs/2026-12-0{7,8,9}/lead-contacts-elementix.csv once OI-01 lands and the 7 companies are written; give paid contacts a home outside git | contacts out of the repo |
| OI-20 | REPS | Builder Coverage Guide: retake the 2 small pictures dropped on 2026-12-22 (an Answered row and a Leaving row in My Engaged Builders / the Rough) once a rep has both on Call Sheets; guide refreshed to the Dec 22 build (version 1797969498-bb2c) | the guide's 'What happens after you log a call' section with pictures again |
| OI-23 | Trevor, Keenan | Homebuilder evidence rule: when the web check finds no website of the builder's own, should county deed evidence decide the homebuilder gate (3+ homes sold to individuals since 2023 = builder; a lot seller = Developer; investor or unknown = held)? And should a parcel owned by someone other than the builder hold the lead? Ryan, 2026-12-21: "That's a decision for Trevor and Keenan" | 12 Radar leads waiting on homebuilder and 9 waiting on theirs (evidence gathered 2026-12-21) |

<!-- open-items:end -->

**Tag when** (REPS, 2026-12-10): the Publisher's first 12-10 build is live (it carries the Quick check Saves fix and the Loop as data), and one real Quick check save is seen in `engage_checks`.

## Change log
- 2026-12-01: written and approved (Ryan: "yes, approve the plan and prepare for handoff to a new thread").
- 2026-12-02: section 9 added (status and owed deliverables, Ryan: "update my owed deliverables for this plan"); section 8 infill item decided ("most timely").
- 2026-12-09: section 10 added: the systems plan (steps 1 to 5 done) and step 6, retire rough-state.json, in 3 chunks (Ryan: "b").
- 2026-12-09: step 6 done (Ryan: "a - you don't need my approval to finish this out. continue until completed"): the funnel log is the one record of the Rough; rough-state.json is its daily view.
- 2026-12-09: section 11 added: the target lead process, builder-first and trigger-driven (Ryan: "A yes").
- 2026-12-09: section 11: qualified = 6 proven gates, two sources for the builder-project tie; exceptions as patterns (Ryan: "a").
- 2026-12-11: section 11: the 6 gates run in a fixed order (Timely, Real homebuilder, Real project, Not financed, Truly theirs, Reachable); first miss reported; the 5-gate "Fit" grouping retired (Ryan: "the order Is Important", "a").
- 2026-12-11: the Signal Radar is the only door for a lead onto the Call List (Ryan: "leads should NOT make It to the call list without first going through the signal radar door"); new_leads.py --emit no longer adds lead rows; check_run "lead_door".
- 2026-12-09: section 11: the sales manager workflow, auto-approve to the Pool with undo (Ryan: "a").
- 2026-12-10: section 12 added: the MVP stamp, what is live and what is open (Ryan: "I want to tidyup all of my ongoing efforts and stamp the MVP").
