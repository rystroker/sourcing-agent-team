# Plan: HubSpot sequence tasks that complete themselves (revised 2026-12-11, v3)

**Status:** plan only. Nothing here is built. v2 merged three reviews (systems, HubSpot, risk and rep experience) of
the first plan; v3 adds the four-reviewer panel's second round (section "Panel round 2"; all four: ship with changes). Verified facts and the enroll steps: `reference/hubspot-sequence-enroll.md`. HubSpot behaviour marked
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
| 2 | **Enroll at the first logged effort, not when the builder enters the Rough** (option X below) | HubSpot's timers count from the enrollment moment, so enrolling right after the first effort keeps them within the job's lag of Ryan's rule (an effort logged Friday evening and enrolled Monday shifts every date) | merge (new) |
| 3 | Tick "Continue without completing task" on every step **(test)** | a call that is never logged cannot freeze the sequence; our job only tidies the task list | HubSpot, risk |
| 4 | Match touches by builder (company); use the enrolled contact only to find its tasks | a call logged on another contact at the builder still counts | systems |
| 5 | Plan file + narrowed guard: a completion or an enrollment is allowed only for ids in the script-written plan file; capped per run | today any agent can complete any task, and direct API calls are not inspected | systems, risk |
| 6 | Re-read each task right before the write; skip if not open or the contact is no longer enrolled; log task id + matched activity id; skip ids already logged | races, double runs, audit trail | systems, HubSpot, risk |
| 7 | Run hourly on weekdays in work hours (code decides; the agent step runs only when the plan file is not empty) | a rep who logs at 10:05 sees the task close within the hour, so nobody ticks by hand | risk, systems |
| 8 | The Call Sheet stays the rep's list; HubSpot tasks are the mirror. Dot hover names the task state. A reply may NOT unenroll the contact (only a reply to a sequence email is documented, and ours are manual task emails): the job flags replied builders for a manual unenroll in the UI (rep or Ron) | one to-do list; a builder who replied must not keep getting tasks | risk |
| 9 | Leave the Day 2 CEO to-do alone until that step is live | `live: false` in the Loop today | systems |
| 10 | `ZZZ-TEST` prefix excluded in every pull and count, with a check | test records are typed Homebuilder | risk |

**Option X vs Y (Ryan decides):**

| | When a builder is enrolled | Day 2 timing | Cost |
|---|---|---|---|
| **X (pick)** | when the rep's first effort is logged | HubSpot counts from enrollment = first effort + the job's lag | no HubSpot task exists before the first effort (the Call Sheet shows "not started"); needs a standing yes from Ryan to enroll Loop-arm builders in a rep's Rough |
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

## Panel round 2 (2026-12-11): required changes before Stage 1 is called done

Four reviewers (systems, HubSpot, risk and rep experience, experiment design). Model output; file references unchecked.

| # | Change | Why | Blocks |
|---|---|---|---|
| 1 | The guard is weaker than v2 said: the hook matcher does not cover Bash, and the guard fails open on an error. Add Bash to the matcher, fail closed for HubSpot shapes, and treat a curl pattern check as a speed bump only. The real boundary is the key's scopes and where the key lives: an enroll-only key for the job, none for general sessions, or its own environment | a direct API call is not inspected today | Stage 1 |
| 2 | Hard caps in the guard, not the planner: enrollments per run and per day (e.g. 5 and 10), objects per completion call; a kill-switch file | worst failure = a bug enrolling dozens of wrong contacts; unenroll is UI-only | Stage 1 |
| 3 | Plan file is tamper-evident: the script writes the plan and its hash to the ledger in the same run; the guard checks the hash | an agent can write any file | Stage 1 |
| 4 | Enroll trigger: Loop arm only, first effort by that rep after the builder entered their Rough; never old history, never Control, never an engaged builder. Idempotent: ledger key enroll:<contact>:<sequence>, read existing enrollments first, a 4xx = blocked, not retry | stops bulk and double enrollment | Stage 2 |
| 5 | Write the standing-yes scope in ryan-principles.md if Ryan gives one, so "no enrollment without Ryan's yes" and the practice agree | rule and practice must match | Stage 2 |
| 6 | The done half of Day 1 closes in the same run as the enrollment | the rep must not see an open task for work already done | Stage 2 |
| 7 | Rule for a call task whose call is never logged (skip or close when its day passes), and a weekly cleanup of stale open tasks (Ron) | tasks pile up and reps learn to ignore the list | Stage 3 |
| 8 | Split test: record arm, rep, draw and entry date for every builder at entry (Control too); analyse all assigned builders; freeze the Loop timing and the Day 1 rule before the first real enrollment and tag `loop_version`; outcome = engaged within 21 days of assignment; touch counts are process measures only; tasks are part of the Loop treatment unless Control gets them | enrolling at first effort conditions on behaviour after assignment; tasks are a second treatment; auto-closing changes logging | Stage 3, 4 |
| 9 | Stage 3 is mechanics only (no effect read at n = 3). Stage 4 gates for its first 4 weeks: 2% or fewer wrong completions; a task closes within 1 hour for 95% of logged activity | honest thresholds | Stage 3, 4 |

**X or Y after round 2:** systems X; HubSpot X; risk and rep experience X (after changes 1, 2, 4); experiment design Y
is cleaner, X acceptable with change 8. A third option (Z: a Day 1 sequence at entry, a second sequence at first
effort) was raised and not preferred: it doubles sequences and unenrollments.

**Added Stage 0 tests:** log a call and an email first, then enroll (the X path); reply to that earlier email; enroll on
a Friday evening; enroll twice; a contact with no email; a connected call (does it unenroll?); confirm TEST-A has no
automatic send step. Several need a second test contact, and same-company unenroll needs two contacts at one company.

**Note to reps under X (draft):** HubSpot tasks start after you first call or email a builder. Make that first touch
from your Call Sheet. Then you will see tasks for the next steps. Do not tick them. When you log a call or send an
email in HubSpot, the matching task closes by itself within the hour. If you did not log it, the task stays open and
your Call Sheet dot stays grey or red. Log every call.

## Decided 2026-12-12 and the send-timing paths

Ryan: the rep sends Email 1 from the Call Sheet; that click is the approval to send and enroll (Loop-arm builder, the
rep's own Rough, daily cap). "Sent" within the hour is accepted for the pilot; improve the timing next. Email 1 is not
editable at launch and carries no comparable sentence (UX Lead and Strategist; Ryan has not confirmed this one).
This replaces "enroll at the first logged effort" (option X): Email 1 is the sequence's first step, so the send is
the enrollment.

| Path | How the click reaches HubSpot | "Sent" appears | Needs | State |
|---|---|---|---|---|
| 1 | click saves a request in the app db; a scheduled job enrolls through the API | within the hour | our job, the service key | buildable now |
| 2 | click sets one field on the contact through the rep's own HubSpot connector (the page's `mcp` capability); a HubSpot workflow enrolls the contact when the field is set | seconds to a few minutes (estimate) | Sales Enterprise (the account has the seat type; per rep unverified); Ron builds one field and one workflow; each rep's HubSpot connector connected in Claude | unverified: the workflow action, its sender setting, its delay |
| 3 | click wakes a cloud Claude task that enrolls through the API | about 1 to 2 minutes (estimate) | each rep's Claude Code access | unverified |
| 4 | an always-on service holds the key | seconds | a backend (Keenan's Avenue OS) | not ours to build |

Pick: path 2 as the target, path 1 as the pilot fallback. Path 2 keeps every write inside the rep's own HubSpot
access and needs no key on our side for the send.

## Panel round 3 (2026-12-12): the send-from-Call-Sheet design

All four reviewers: agree with changes. Model output; HubSpot points come from public docs or are assumptions, none tested.

| # | Change | From | Blocks |
|---|---|---|---|
| 1 | The HubSpot workflow checks the limits itself on HubSpot data (Loop arm, the contact's owner is that rep, not already enrolled, no reply). The page's checks are advisory; our tool guard never sees a click made through the rep's own connector | systems, risk | first real builder |
| 2 | The trigger field carries a one-time value (rep + time or a token), is write-once, and re-enrollment is off; Ron restricts who can edit the field. A field set by hand must be refused (test it) | systems, risk | first real builder |
| 3 | Sender = a specific user per rep (or one workflow per rep), not "contact owner"; confirm each rep holds a Sales seat and a connected inbox. Docs: the workflow action needs Sales or Service Hub Enterprise; if the sender is over the daily send limit the contact silently skips | HubSpot | path 2 test |
| 4 | Personalisation: HubSpot's docs warn against placeholder tokens in workflow-enrolled sequences (they cannot be filled before enrollment). Whether ordinary contact and company property tokens (e.g. Filing to mention) are safe, and what an empty one sends, is untested. Block Send when any value is empty; the preview must equal the sent text | HubSpot, risk | first real builder |
| 5 | A read-back path: the card shows Queued, then Sent only once HubSpot confirms, or Failed after a timeout (about 30 minutes) | systems | pilot |
| 6 | The daily cap lives in HubSpot (send limit) or the workflow, not only in the page | risk | first real builder |
| 7 | Pilot on path 1 (hourly job, no unverified workflow dependency); path 2 is the target once its tests pass | systems | pilot |
| 8 | Write ground rules 1 and 2 and the decisions register, and brief Ron, Ben and Mike, before the first real builder | risk | first real builder |
| 9 | Docs: step 1 of a sequence runs immediately on enrollment, whatever the send window; a reply to a sequence email unenrolls (switch on); one sequence per contact at a time | HubSpot | (facts) |

Path 2 tests on a test contact: set the field through the connector and time the email; enroll on a Friday evening;
enroll with an empty value and read the email; check the sent email is logged on the contact and the company and that a
reply unenrolls.

**Decision 3 designs (experiment reviewer):** A bundled two-arm test "Loop system vs own cadence" (about 360 builders,
verdict near month 9, mechanics at 4 weeks); B three arms separating the tool from the timing (540 or more, month 13
or later); C no randomised test, compare to the 20.7% baseline (about 2 months, cannot show cause). Freeze the email
text, timing, Day 1 rule, outcome (engaged within 21 days of entry) and the assignment rule; change only at 4-week
boundaries with a `loop_version` tag. Open: may Control reps copy the fixed Email 1 text?
