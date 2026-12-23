# Design: one-step approval (Approve is Ryan's only step)

Ryan, 2026-12-23: "have the agent design the one-step approval process". On the Signal Radar he presses Approve on each
lead, then "Release N approvals to Allocation": "these have all been Approved… why am I being asked to release". DESIGN
ONLY: nothing here is built. Measured against `research/bpp-agent/process-spec.md`.

## 1. Current vs proposed

```
CURRENT                                                   PROPOSED
ready ──Approve (triage doc)──► approved, idle            ready ──Approve (triage doc)──► approved:queued
        (no state in the spec; no owner; waits                     owner: BPP agent · limit: 2 hours on weekdays
         for a second press)                                       (next Data refresh), else the next morning run
   ──Release N (loan_requests kind release)──►                ──picked up automatically (§2)──► processing
   release run: web → loan → paid contact →                       same D-035 chain, unchanged order
   HubSpot company/contact/Lead → read-back                         │
   → load_approved --merge → Pool → fires refresh                   ├─► pool                        (every record read back)
        │                                                           ├─► needs_hubspot:<reason>      owner · deadline · alert (§5)
        ├─► pool                                                    ├─► gated:held (web or loan re-check failed after approval)
        ├─► needs_hubspot (no owner, no limit)                      └─► ready again                 (Ryan pressed undo in time)
        └─► needs_contact (no owner, no limit)
```

| process-spec state | Change |
|---|---|
| `ready` | unchanged (Ryan's pace) |
| *(new)* `approved:queued` | replaces today's unnamed "approved, not released" wait. Owner: BPP agent (D-104). Limit: picked up within 2 hours on weekdays (the next Data refresh), else by the next morning run. Alert: past 2 refreshes |
| *(removed)* release | the Release button, the `loan_requests` doc of kind `release` and Ryan's second press go away |
| `needs_hubspot` | split by reason, each with an owner, a deadline and an alert (§5) |
| `needs_contact` after approval | should not happen: the paid lookup already runs before approval (D-070, D-097, D-098). A case that slips through (e.g. Keystone) is owned by the BPP agent, which reads the contacts on the linked HubSpot company first |
| `pool` | unchanged: entered only with the company, contact and Lead read back (D-035) |

## 2. Mechanics

| Question | Design |
|---|---|
| Where the queue lives | Already exists: the GTM app db `triage` collection, one doc per lead with `decision: "Approve"`, `at`, `by`. No new store. The queue is every Approve doc whose lead is not yet in `pool`, not held, and not allocated, derived each run by `load_approved.py --todo` from `radar-triage.json`, as the release run does today |
| Who consumes it | The existing **Radar release** routine (`trig_01PX8Ri9…`), renamed **Approval processing**. It is the one routine allowed to write to HubSpot under ground rule 2. The Data refresh and the morning run are read-only on HubSpot by their own instructions, so they **fire** it, never write themselves |
| When | (a) **On Approve:** the app fires the routine at most once every 15 minutes (debounce). That gives Ryan a 15-minute window to undo, and one run per burst of clicks. (b) **Backstop:** every Data refresh (step 4, after the gate run) and the morning run fire it when the queue is non-empty and no processing run is running. (c) The run-queue lock (`run_queue.py`, kind `release`) keeps one processing run at a time. A second fire while one runs is QUEUE, and an identical one is DUPLICATE, as today |
| What replaces the release run | Nothing new: `release.md` steps 1 to 5 stay (web, loan, paid contact for anything missed, HubSpot intents, live duplicate check, one write, read-back, `load_approved --merge`, close). Changes: (i) the input is the triage queue, not a release doc's `ids`; (ii) step 0 takes the run-queue lock with key `approvals`, not a doc lock; (iii) the result goes to a new `approval_runs` doc (status, per-lead result line) that the Radar shows under each lead; (iv) it still ends by firing the Data refresh (D-096) |
| Idempotency | Already built for the release and kept: an intent row in `data/hubspot-writes.csv` before every write, pushed first; a live duplicate search before every create; `signal_id` unique per Lead; read-back after every write; resume of a dead run's intents by a duplicate search first ("never write twice", release.md step 4.4). A second run on the same queue plans zero new writes. `load_approved --merge` is idempotent |
| Approval mid-run | The run snapshots `triage` at start (`radar-triage.json` `pulled`). An Approve after that waits for the next run; the debounce fires it 15 minutes later |
| Undo before pickup | The doc's decision is cleared and the lead returns to `ready`. Nothing was written |
| Undo after HubSpot records exist | Records are never deleted or merged (ground rule 2). The lead leaves the Pool and returns to `ready`, shown as "HubSpot records kept: approve again to reuse them". A later Approve links them (duplicate check finds them) instead of creating new ones |
| Undo after a rep has it | The button is disabled: the Rough is changed only through `rough_remove.py` (app-threads "no hand edits") |

## 3. HubSpot duplicates: a written company-match rule

Today a "possible duplicate" waits on the Radar for Ryan's link-or-new call (D-035, release.md step 4.3). On 2026-12-22:
JS Development / Envision since 12-17; Marquis Homes & Co and William Ryan Homes Texas x2 since 12-21. Proposed rule,
applied in order, first match wins. It records `linked_by_rule: R<n>` in `data/hubspot-writes.csv`:

| # | Rule | Action |
|---|---|---|
| R1 | The registry already ties the builder to one company (`registry.best_company`: a "chosen" lookup row, the rep-owned record, latest activity) | link |
| R2 | Exactly one company whose normalized name equals the builder's (case, punctuation, LLC / Inc / Co, trailing whitespace and carriage returns removed: "Grand Homes\r" = "Grand Homes") in the project's state | link |
| R3 | Two or more R2 hits in the state, exactly one owned by an active rep | link to the rep's record; the others go on Ron's Friday list as merge candidates (no merge by agents) |
| R4 | Two or more R2 hits, no rep owner, one with contacts and logged activity, the rest empty | link to the active one; the others go on Ron's list |
| R5 | A name hit only in another state | link when its domain or a contact's email domain matches the lead's; else create a new company and add a Ron line ("possible cross-state twin") |
| R6 | True conflict: hits owned by two different active reps; a hit whose domain or officer contradicts the lead; a name shared by different builders (the registry's held names) | the lead waits in `needs_hubspot:conflict`, owner Ron, on his Friday list, deadline that Friday 3 PM ET |

Precondition (from the audit, RC5): the company match must cover every approved lead's builder and every gate-run builder,
not only the 346 "actionable" ones (`pull_company_match.py`). Its failed pulls must stop the step and say so (audit F33).

### Decisions touched

| Decision | Today | Change | Needs Ryan's re-approval |
|---|---|---|---|
| D-029 / D-035 `leads.release_chain` | Approve then press Release; a possible duplicate waits for Ryan's link-or-new | Approve alone launches the chain; duplicates follow R1–R6, only R6 conflicts wait (on Ron's list) | **yes** |
| D-096 `process.publishing` | a release fires the Data refresh | unchanged in substance ("a processing run fires the refresh"); wording only | no (wording) |
| D-053 `intake.one_file` | "its Release creates its HubSpot Lead" | "its approval creates…" | no (wording) |
| D-066 `operations.release_to_main` | release pushes to main | the same for the renamed routine, each git command alone (D-106) | no |
| D-046 / D-048 approval = Ryan's click only | unchanged; the click now does everything | — | no |
| D-070, D-097, D-098, D-099 paid lookups before approval | unchanged | — | no |
| D-028 owner changes only on Ryan's yes | unchanged (Leads and companies are created owner blank) | — | no |
| D-104 BPP accountable for every check | extends to "approved:queued" until Pool or a named reason | — | no (in scope) |
| R1–R6 company-match rule | not written | new rule in `rules/prioritization.json` (`intake.hubspot_gate.company_match`), logged via `rules_log.py` | **yes** (new rule) |
| Undo after records exist (records kept, lead back to ready) | not defined | new | **yes** |

## 4. Guardrails kept

- HubSpot writes only as ground rule 2 allows: create company, contact and Lead after a duplicate check; owner blank; never
  delete or merge; owner changes only on Ryan's yes (D-028). Only the processing routine writes; the refresh and morning
  run stay read-only and only fire it.
- `tool_guard.py` and the settings deny list are unchanged. Every write has its intent row first.
- Paid Elementix lookups stay before approval (D-070, D-097, D-098, D-099), logged by `tool_guard.py`. The processing run
  buys only what an approved lead still lacks, as today.
- Nothing contacts a builder, lender or rep. No email is sent.

## 5. Failure states: owner, maximum time, alert, and the Job 1 score

| State | Owner | Maximum time | Alert when exceeded |
|---|---|---|---|
| `approved:queued` | BPP agent | 2 hours on weekdays; next morning run otherwise | health check line; the Strategist's note; push to Ryan after 24 h (as the D-091 ladder does) |
| `processing` (run died) | BPP agent | 60 minutes (run-queue lock limit) | run-queue `--health` (exists) |
| `needs_hubspot:write_refused` (Ron item 17, permission) | Ron | his next Friday list | Monday health line if still open |
| `needs_hubspot:readback_mismatch` | BPP agent, then Ron | next processing run; then the Friday list | as above |
| `needs_hubspot:conflict` (R6) | Ron | that Friday 3 PM ET | Monday health line; Ryan only if 2 Fridays pass |
| `needs_contact` after approval | BPP agent | next processing run (reads the linked company's HubSpot contacts) | after 2 runs: health line, owner Ryan (keep or drop) |
| `gated:held` after a re-check | terminal, with its reason | — | — |

Job 1 scores (`scripts/process_audit.py`) then read:
- **Approved → Pool:** approved leads in the Pool ÷ approved leads past their maximum time. Target: 100% within limits.
- **Checks not run:** unchanged.
- **Hand fixes:** a Release press no longer exists to count. Any hand create or hand ledger record still counts.

## 6. Risks, and what a worktree rehearsal must show before go

| Risk | Mitigation | Rehearsal test (worktree copy of today's run, HubSpot read-only, no writes) |
|---|---|---|
| A stray click creates HubSpot records with no second look | 15-minute debounce before pickup; the button reads "Approved: processing in 15 min (press to undo)" | replay a triage export with approve, then undo inside the window: the run plans zero writes for it |
| Duplicate companies from a looser match | R1–R6 run against the registry and a read-only HubSpot search; R6 never creates | run R1–R6 offline on the 4 leads waiting on Ryan and on Grand Homes / Shaddock: show the record each would pick and why; Ryan checks the 4 |
| Two runs write at once | run-queue lock (kind `release`, key `approvals`) | fire twice in a row on the copy: the second ends QUEUE or DUPLICATE |
| Re-run writes twice | intent ledger + live duplicate check | `release_creates.py --plan` twice on the same queue: the second plan has zero `ready` creates |
| A refresh tries to write HubSpot | refresh only fires the routine; `tool_guard` already denies HubSpot writes outside the rule | check the refresh runbook diff names no write tool |
| The fire from the app fails silently | backstop: every refresh and morning run fires when the queue is non-empty; `approved:queued` alert at 2 refreshes | simulate a missed fire: the next refresh's backstop line lists the queue |
| Ryan approves a lead that later fails a re-check | it returns to the Radar held, with the reason; no records created before the check | include a lead whose stored loan check is stale: it is re-checked before any write |

Go only when all seven tests pass on the copy, the UX Lead passes the Radar change, and Ryan approves the three decisions
marked **yes** in §3.
