# Plan: HubSpot sequence tasks that complete themselves (revised 2026-12-11, v2)

**Status:** plan only. Nothing here is built. Merges three reviews (systems, HubSpot, risk and rep experience) of the
first plan. Verified facts and the enroll steps: `reference/hubspot-sequence-enroll.md`. HubSpot behaviour marked
**(test)** is unproven until Stage 0 shows it.

## Goal and Ryan's rules

- Reps never tick a task in HubSpot. The system completes a sequence task when the matching call or email is logged.
- Day 1 = a call and Email 1, either order: first logged effort = yellow dot, both = green, never late.
- Every later step counts from the rep's first logged effort.
- No agent contacts a builder; every sequence step is a manual task; no enrollment without Ryan's yes.

## Design

```
                       rep logs a call / sends an email in HubSpot
                                        │
HubSpot pull (pull_queue) ──► scripts/loop.py  = the ONE matcher (dots, plays)
                                        │
                     scripts/sequence_tasks.py (no model) writes a PLAN FILE:
                       · enroll:   builders whose first effort is logged and who are not enrolled
                       · complete: the task of every step loop.py marks done
                                        │
             agent applies ONLY the plan file (guard checks every id against it)
                                        │
                  re-read each task ─► write ─► read back ─► log by id
```

| # | Design choice | Why | From |
|---|---|---|---|
| 1 | `loop.py` is the only matcher. The job completes the task of each step `loop.py` marks done; a call task closes only on a logged call, an email task only on a logged rep email | dots and tasks can never disagree | systems, risk |
| 2 | **Enroll at the first logged effort, not when the builder enters the Rough** (option X below) | HubSpot's own timers then count from the first effort, which is Ryan's rule, without depending on our job | merge (new) |
| 3 | Tick "Continue without completing task" on every step **(test)** | a call that is never logged cannot freeze the sequence; our job only tidies the task list | HubSpot, risk |
| 4 | Match touches by builder (company); use the enrolled contact only to find its tasks | a call logged on another contact at the builder still counts | systems |
| 5 | Plan file + narrowed guard: a completion or an enrollment is allowed only for ids in the script-written plan file; capped per run | today any agent can complete any task, and direct API calls are not inspected | systems, risk |
| 6 | Re-read each task right before the write; skip if not open or the contact is no longer enrolled; log task id + matched activity id; skip ids already logged | races, double runs, audit trail | systems, HubSpot, risk |
| 7 | Run hourly on weekdays in work hours (code decides; the agent step runs only when the plan file is not empty) | a rep who logs at 10:05 sees the task close within the hour, so nobody ticks by hand | risk, systems |
| 8 | The Call Sheet stays the rep's list; HubSpot tasks are the mirror. Dot hover names the task state; "replied, leaves the Loop" when a reply unenrolls | one to-do list, no surprise when tasks vanish | risk |
| 9 | Leave the Day 2 CEO to-do alone until that step is live | `live: false` in the Loop today | systems |
| 10 | `ZZZ-TEST` prefix excluded in every pull and count, with a check | test records are typed Homebuilder | risk |

**Option X vs Y (Ryan decides):**

| | When a builder is enrolled | Day 2 timing | Cost |
|---|---|---|---|
| **X (pick)** | when the rep's first effort is logged | HubSpot counts from the first effort by itself | no HubSpot task exists before the first effort (the Call Sheet shows "not started"); needs a standing yes from Ryan to enroll Loop-arm builders in a rep's Rough |
| Y | when the builder enters the Rough | counts from enrollment, or waits for our job to complete Day 1 | either breaks "counts from the first effort" or forces the job to close the open half of Day 1 |

## Stages

| Stage | What | Pass when | Who |
|---|---|---|---|
| 0 | Tests on the ZZZ-TEST contact (list below) | every row has a written result in the runbook | agent reads; Ryan for UI steps |
| 1 | Harden: plan-file guard for completions and enrollments, guard on direct API calls, per-run cap, ZZZ-TEST exclusion, ledger columns | `tool_guard.py --test` covers each; a completion outside the plan file is refused | agent; Ryan's yes |
| 2 | Build `sequence_tasks.py` + pull entry + run-gate check (planned / applied / skipped / mismatches); dry run on a week of real history and compare with the dots | 0 disagreements between plan file and `loop.py`; self-tests pass | agent |
| 3 | Brief Ben, Mike and Ron. One rep, 3 builders, 5 completions a run | a week with 0 wrong completions, 0 hand ticks, 0 automatic sends | Ryan, Ben, Ron |
| 4 | Both reps, Loop arm only; note the split-test effect (only Loop builders get tasks) | Ryan's yes after the Stage 3 read | Ryan |

## Stage 0 tests (ZZZ-TEST contact 269742126255, enrollment 3986568109)

- [ ] Mon 2026-12-14: with Email 1 still open, did the Day 2 task appear? (settles the default "pause")
- [ ] Read one sequence task with all its properties: which field names its sequence, enrollment and step?
- [ ] Complete the Email 1 task through the connector: does the next step appear, and when is it due?
- [ ] Ryan ticks "Continue without completing task" on TEST-A steps (UI); re-enroll a second test contact; do steps appear on their days with nothing completed?
- [ ] Send Email 1 from inside the task: does the task close by itself, and is an EMAIL logged?
- [ ] Reply from the test inbox: does the contact unenroll, and what happens to open tasks?
- [ ] Enroll with a rep's userId and inbox (one rep, test contact): works or refused?
- [ ] Which enroll endpoint is current (the v4 path with userId worked; the docs show a newer one)?

## Note to reps (draft, for the UX Lead)

You will see a task for each Loop step in HubSpot. Do not tick them. When you log a call or send an email in HubSpot,
the task closes by itself within the hour. If you did the work but did not log it, the task stays open and your Call
Sheet dot stays grey or red. Log every call.

## Decisions for Ryan

1. Option X (enroll at first effort) or Y. 2. Standing yes to enroll Loop-arm builders in a rep's Rough, or a yes per
batch. 3. Hourly runs in work hours. 4. The service key stays on the daily-run environment behind the new guard, or
moves to its own environment. 5. Rollback: a wrong completion is reopened by Ron (agents cannot reopen).
