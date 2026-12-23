# Design: one-step approval (Approve is Ryan's only step)

**Status, 2026-12-23:** Ryan said "ok" to the design going ahead (design). Decision 1 (Approve alone launches the chain)
and decision 2 (company-match confidence, 0.85) approved; decisions 3 to 11 open. Nothing is built.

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
| *(new)* `approved:queued` | replaces today's unnamed "approved, not released" wait. Owner: BPP agent (D-104). Target: picked up by the next Data refresh (2 hours on weekdays), else by the next morning run. Alert: 24 hours after approval (Ryan, 2026-12-23 (decision 4, "b"): alert at 24 hours) |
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
| Undo after pickup | None (Ryan, decision 3: "I don't need this functionality right now"). A mistaken lead is handled by Reject or Bad lead later; records are never deleted |
| Undo after a rep has it | The button is disabled: the Rough is changed only through `rough_remove.py` (app-threads "no hand edits") |

## 3. HubSpot company match: a confidence score, the agent picks above 0.85 (Ryan's decision 2)

Ryan, 2026-12-23 (decision 2 of 11; D-NEW-companymatch): "yes, the agent picks when the confidence level its above 85%.
Otherwise it gives the sales manager the functionality to choose between the choices that it presents as the highest
likely options."

**How it works**
- **Candidates:** for each approved lead's builder, every HubSpot company the match finds (registry ids plus a read-only
  name search).
- **Score:** each candidate gets a confidence from 0 to 1, the sum of its signals, capped at 1.
- **Above 0.85:** the agent links automatically. The link is logged in `data/hubspot-writes.csv` with the score and its signals.
- **0.85 or below:** the lead waits in **"needs your pick"**. Ryan sees the top candidates (at most 3, ranked), each with
  its score and the 2 or 3 facts behind it, plus **"create new"**, and chooses with one tap. The tap is stored in
  `data/registry/dupe-verdicts.csv` (same / different), so it trains the score.
- **Ron's Friday list** keeps only merge candidates (two records of one builder). Agents never merge.
- **The threshold** is a rule: `intake.hubspot_gate.company_match.auto_link_min = 0.85` in `rules/prioritization.json`,
  logged with `scripts/rules_log.py` with Ryan's words when built.

| Signal | Adds | Source |
|---|---|---|
| Registry tie (a person chose this record: lookup "chosen", a same verdict, or the rep-owned record already linked) | +0.60 | `data/registry/` |
| Identity match: the company's domain equals the builder's own website from the web check, a contact's email domain does, or an Elementix officer of the builder's entity is a contact on the company | +0.40 | web lookups, HubSpot, Elementix (read-only) |
| Exact normalized name (case, punctuation, carriage returns removed) | +0.35 | HubSpot name |
| Core name (LLC / Inc / Homes / Builders removed) equal, not exact | +0.20 | HubSpot name |
| Same state as the project | +0.30 | HubSpot state; Market Data county |
| Other state | −0.40 | as above |
| Owned by an active rep | +0.15 | HubSpot owner; `rules/team.json` |
| Activity logged in the last 12 months | +0.10 | HubSpot |
| The builder's name appears in the company domain | +0.25 | HubSpot domain |
| Ryan or a rep said "different" for this pair | the candidate is removed | `dupe-verdicts.csv` |

**Calibration on the pairs already labeled** (`research/bpp-agent/calibrate_company_match.py`, output
`company-match-calibration.csv`):
- 17 labeled pairs exist: 11 same / different verdicts, 5 records set aside as wrong, 1 chosen. All are hard,
  ambiguous cases; the 367 unambiguous single matches carry no label.
- Scored without the registry-tie and identity signals (not in that data), 2 pairs pass 0.85. 1 is right (Skyline);
  1 is **wrong**: "Stylecraft" vs Stylecraft Builders TX, the same name in the same state but a different builder.
- **Precision at 0.85 on the hard cases: 1 of 2.** Name, state, owner and activity alone do not tell two same-named
  builders apart.

**So, design (keeps Ryan's 0.85):**
- **Auto-link** also requires an identity signal, either a registry tie or an identity match. A candidate with only
  name, state and activity signals goes to Ryan's pick, whatever its score. That rule would have sent Stylecraft to
  Ryan.
- **Before auto-link goes on:** with no shadow run (decision 5), the labels come from Ryan's live picks and the
  existing verdicts. Precision at 0.85 is reported on at least 50 labeled pairs. Auto-link stays off until precision is 0.95 or higher.
  The 0.95 bar is a proposed target; Ryan sets it.

**Failure state:** `needs_hubspot:your_pick`, owner Ryan, shown in the 8:00 AM digest (§16). Alert in the Strategist's
note after 2 digests unanswered.

**Precondition** (from the audit, RC5): the company match must cover every approved lead's builder and every gate-run
builder, not only the 346 "actionable" ones (`pull_company_match.py`). A failed pull must stop the step and say so
(audit F33).

**Tests:**
- Rerun the calibration on the live labels (Ryan's picks): precision at 0.85 is reported, with Stylecraft-type cases routed to the pick.
- The 4 leads waiting on Ryan today (JS Development / Envision, Marquis, William Ryan x2) each show their top 3 with scores.
- Grand Homes ("Grand Homes\r", 14 contacts) scores above 0.85 only once its registry tie exists.

### Decisions touched

| Decision | Today | Change | Needs Ryan's re-approval |
|---|---|---|---|
| D-029 / D-035 `leads.release_chain` | Approve then press Release; a possible duplicate waits for Ryan's link-or-new | Approve alone launches the chain | **approved 2026-12-23** (D-NEW-onestep) |
| D-096 `process.publishing` | a release fires the Data refresh | unchanged in substance ("a processing run fires the refresh"); wording only | no (wording) |
| D-053 `intake.one_file` | "its Release creates its HubSpot Lead" | "its approval creates…" | no (wording) |
| D-066 `operations.release_to_main` | release pushes to main | the same for the renamed routine, each git command alone (D-106) | no |
| D-046 / D-048 approval = Ryan's click only | unchanged; the click now does everything | — | no |
| D-070, D-097, D-098, D-099 paid lookups before approval | unchanged | — | no |
| D-028 owner changes only on Ryan's yes | unchanged (Leads and companies are created owner blank) | — | no |
| D-104 BPP accountable for every check | extends to "approved:queued" until Pool or a named reason | — | no (in scope) |
| Company-match confidence, auto-link above 0.85 | not written | `intake.hubspot_gate.company_match.auto_link_min` 0.85; below it, Ryan picks from the top 3 | **approved 2026-12-23** (D-NEW-companymatch) |
| Undo after records exist | not defined | not built; on the Later list (decision 3) | answered: "not now" |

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
| `approved:queued` | BPP agent | target: the next refresh (2 hours on weekdays), else the next morning run | at 24 hours: health check line, the Strategist's note and a push to Ryan (decision 4, "b") |
| `processing` (run died) | BPP agent | 60 minutes (run-queue lock limit) | run-queue `--health` (exists) |
| `needs_hubspot:write_refused` (Ron item 17, permission) | Ron | his next Friday list | Monday health line if still open |
| `needs_hubspot:readback_mismatch` | BPP agent, then Ron | next processing run; then the Friday list | as above |
| `needs_hubspot:conflict` (R6) | Ron | that Friday 3 PM ET | Monday health line; Ryan only if 2 Fridays pass |
| `needs_contact` after approval | BPP agent | next processing run (reads the linked company's HubSpot contacts) | after 2 runs: health line, owner Ryan (keep or drop) |
| `gated:held` after a re-check | terminal, with its reason | — | — |

Job 1 scores (`scripts/process_audit.py`) then read:
- **Approved → Pool:** approved leads reaching the Pool by the next refresh (target), and approved leads still out of the Pool after 24 hours with no named reason (alert; target 0).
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

---

# Additions approved by Ryan, 2026-12-23 (still design only)

Expert panel additions ("a", 9 items: sections 7 to 15) and the sales-manager changes ("add all 5 sales manager changes
to the design": sections 16 to 20). Each section says how it works and how it is tested.

## 7. One writer per transition (systems engineer)

| Transition | Only writer | Everyone else |
|---|---|---|
| ready → approved:queued | the Approve button (app db `triage` doc: decision, at, by) | reads it |
| approved → HubSpot company, contact, Lead | the Approval processing routine (BPP agent), through `release_creates.py` | read-only |
| any lead state (queued / processing / pool / needs_hubspot:<reason>) | `load_approved.py --merge` inside the processing run, recorded as funnel `placed` events | views read the funnel log (D-067) |

The Approve button never moves a lead or writes HubSpot. This also closes audit RC7: the gate run and the funnel log
today disagree on Keystone and Plattner.

**Test:** on the worktree, after a processing run, every approved lead has exactly one current state in the funnel log,
and that state equals `gates.json` step (zero disagreements). Grep shows no other script writes `placed` events.

## 8. Idempotency key = the Lead's `signal_id` (systems engineer)

- Every write carries the project's `signal_id` (one per project, already unique on HubSpot Leads; D-035):
  - intent row: `data/hubspot-writes.csv`, key `AO-<builder id>-<site code>` plus `signal_id`;
  - company and contact ops: keyed to that `signal_id`'s builder.
- Before each write, a live duplicate check runs on Leads by `signal_id`, on companies by R1–R6, and on contacts by
  email and phone. A hit links; it never creates.

**Test:** run the processing plan twice on the same queue: the second plan has 0 creates. Plant an intent left by a dead
run: the resume path finds the record and marks it linked.

## 9. Undo semantics (systems engineer; Ryan's decision 3)

Ryan, 2026-12-23 (decision 3): "Decision 3 is a complicated decision - I don't need this functionality right now".

| When Ryan presses undo | Result |
|---|---|
| before pickup (inside the 15-minute window) | the decision is cancelled; nothing was written; lead back to `ready` |
| after pickup (the processing run has started or HubSpot records exist) | **no undo.** The button reads "Approved ✓ (processing)" and cannot be pressed. A mistaken lead is handled later by Reject (§19) or the rep's Bad lead button (D-085). HubSpot records are never deleted (ground rule 2) |

"Undo after records exist" is on the Later list below.

**Test:** two replayed triage exports. Undo before pickup: the run plans 0 writes. Undo pressed after pickup: the
built page shows the button disabled, and the run's plan is unchanged.

## 10. SLA: approval → Pool, alert at 24 hours (systems engineer; Ryan's decision 4)

Ryan, 2026-12-23 (decision 4, A 2 hours / B 24 hours): "b".

- **Target:** an approved lead reaches the Pool by the next Data refresh: 2 hours on weekdays (refreshes every 2 hours
  from 7:37 AM to 5:37 PM ET). An approval after 5:37 PM or on a weekend: by the next morning run or the Sunday prep refresh.
- **Measured** by `scripts/process_audit.py`: approval time (`triage.at`) to the first funnel `placed: Allocation` event.
- **Alert at 24 hours:** an approved lead still not in the Pool 24 hours after approval, with no named reason and owner
  (§5), goes to the health check, the Strategist's note and a push to Ryan. Missing the 2-hour target alone is only
  reported in the daily score, not alerted.
- **Job 1 score:**
  - share of approvals in the Pool by the next refresh (target 100%);
  - count of approvals out of the Pool past 24 hours with no named reason (target 0).
  - Leads waiting with a named reason and owner are counted apart.

**Test:** replay 12-17 to 12-22 approvals through the trace script. The 9 approved leads short of the Pool show as past
24 hours (alert) with their reasons. A lead approved 3 hours ago is a missed target in the score but raises no alert.

## 11. Cutover: switch right away (systems engineer; Ryan's decision 5)

Ryan, 2026-12-23 (decision 5, A after a clean 2-day shadow / B switch right away): "b".

- **No shadow run.** Once built, the new path is rehearsed on a worktree of the day's run (D-091 rule 6: the 7 tests
  in §6, HubSpot read-only). Then it merges, and the Release button is removed in the same merge.
- **Watching the first live runs:** the 24-hour alert (§10, decision 4) and the Job 1 scores (approvals in the Pool by
  the next refresh; past 24 hours with no named reason, target 0).
- **The company-match auto-link** still waits for its precision bar (§3, decision 12). Until then every match at or
  below the bar, or without an identity signal, goes to Ryan's pick.

**Test:** the worktree rehearsal itself. A failure in any of the 7 tests is a hold.

## 12. Approvals shown best first (GTM Strategist)

- **Order:** the urgency score, the same one the master ranking uses (`rules/prioritization.json` `priority_score`:
  recency, stage, call window; `scripts/master_ranking.py`; 24-month window). Each lead keeps its `order` from
  `leads.py`; ties go to the earliest filing date.
- **Where:** the Signal Radar's "Ready for your approval" list and the daily digest (§16). Warm, phone and owner stay
  columns, never inputs (CLAUDE.md "Master ranking").

**Test:** for today's ready list, the order on the page equals `master_ranking.csv` rank order for the same builders
(zero inversions).

## 13. Pool supply count, no alert for now (GTM Strategist; Ryan's decision 6)

Ryan, 2026-12-23 (decision 6): "b for now". No alert. The Job 1 report keeps the count, ready-to-allocate leads vs
open Rough slots (today 15 vs 43), as a number only. The alert is on the Later list.

## 14. Auto-approve: later, only with Ryan's yes, off by default (GTM Strategist)

- **"Clean" means all of these:**
  - loan check CLEAR (not NO DATA, NO ADDRESS, LOAN INTEL or UNCLEAR);
  - a contact on file that is verified (2 sources, or a lookup that "agrees" per D-099);
  - homebuilder gate passed without a FLAG (not the D-101 flagged pass);
  - no flag on any gate;
  - in its call window;
  - not a possible HubSpot duplicate (R1–R5 resolves it).
- **Rule:** `intake.auto_approve` in `rules/prioritization.json`: `{"on": false, "requires": [the list above],
  "review_after": …}`, logged with `rules_log.py`. With it on, clean leads are approved by rule and Ryan reviews only
  the flagged ones.
- **Follow-up plan** (CLAUDE.md "decisions without data"):
  - **metric:** the share of auto-approved leads a rep marks Bad lead, vs Ryan's own approvals (§20);
  - **date:** 2 weeks after it is turned on;
  - **threshold:** turned off if the Bad-lead share is over Ryan's own by more than 5 points, or any auto-approved lead
    is LOAN IN PLACE on re-check.

**Test:** with the rule off, nothing changes (plan identical). With it on in the worktree only, list which of today's
ready leads would auto-approve; Ryan reviews that list before any go.

## 15. Days from filing to a rep's call sheet, per lead (GTM Strategist)

- **Where:** a new column in `scripts/process_audit.py`'s trace, `days_filing_to_sheet`. It runs from the project's
  filing date (`first_filed` or the stage date the timely gate uses) to the first funnel event that puts the builder on
  a rep's call sheet (`rough_record: slot`). Blank until then, with `days_so_far`.
- **Shown:** median and the slowest 10 in the trace totals and the Job 1 report. Each leg is split out (filing → load,
  load → ready, ready → approved, approved → Pool, Pool → sheet), so the slow step is named.

**Test:** the trace self-test gets a planted lead with known dates; the column and each leg compute to the expected days.

## 16. One daily approval window (sales manager)

- One digest a day at 8:00 AM ET (after the 7:37 refresh), phone-friendly: one page on the GTM app with the new leads
  ready for approval, best first (§12), each with the four facts (§17) and Approve / Reject.
- Leads that become ready during the day wait for the next digest. An urgent one (a plat recorded inside the call window
  start) is marked, not pushed separately.
- No push notification per lead. The digest is one push.

**Test:** UX Lead review on a phone-size render. The digest built from 12-22 data lists exactly the leads in `ready`.

## 17. Four deciding facts per lead (sales manager)

| Fact | Source | Example |
|---|---|---|
| Project + stage | Signal Explorer / Keenan's sheet, dated | "Sutton Fields East Ph 2 · plat recorded 2026-10-29" |
| Call window | `facts.window` | "in window, 52 days to first permit" |
| Loan status | loan check result, dated | "CLEAR (checked 12-22)" |
| Contact quality | contact confidence (CLAUDE.md: verified / likely / unverified) | "verified: phone + email" |

Everything else (gate detail, sources) is one tap away. No mortgage amounts, and no fact without its source (ground rules 3 and 4).

**Test:** UX Lead and user panel review. Every fact on 10 sample cards traces to its source row.

## 18. Approve = deal to a rep (sales manager)

- **Change:** Approve also places the lead in the next open Rough slot, by the allocation rules:
  - the builder's owning rep if it has one;
  - else the rep with more open slots;
  - then market order (`rules/team.json`);
  - the Loop / Control arm by entry order (split test).
- The digest shows the proposed rep before the tap, and Ryan can switch it (override). This removes the second human
  step (Pool → Rough allocation).
- **Writers:** the Approval processing run deals through `rough.py` / `load_picks.py` after the lead is in the Pool, the
  only door (app-threads "no hand edits"). The 15-minute undo window applies to the deal too.
- **Rep screens:** a deal shows on the rep's call sheet at the next morning run (D-062). HubSpot company owner is set
  per D-028 (owner changes only on Ryan's yes: the Approve tap is that yes, recorded with his words on the doc).

Decisions it changes, all for Ryan's re-approval:

| Decision / rule | Today | With §18 |
|---|---|---|
| CLAUDE.md "Allocation: only the Strategist approves an allocation (via Ryan)" | Ryan picks from the Pool, separately | the Approve tap is the allocation; the Strategist's rule proposes the rep |
| D-102 `rough.size` "open slots fill only from builders Ryan releases on the Allocation Pool" | a separate pick | filled by the approval itself |
| D-048 / D-053 the Pool door (`pool.json`, allocated = none) | Pool is a holding list Ryan picks from | the Pool becomes a pass-through; it holds only leads waiting for a slot (no open slot) |
| D-028 owner changes on Ryan's yes | a separate yes | the Approve tap counts as the yes for the dealt rep |
| D-062 rep screens change once a day | unchanged | — |

**Test:** in the worktree, approve 5 ready leads against 12-22's Roughs. Each lands in the rep the rule names, with the
arm alternating. With no open slot, the lead stays in the Pool with "waiting for a slot". An override in the triage doc
wins.

## 19. One-tap reject reason (sales manager)

- **Reject** replaces Hold, with one reason tap: too late / too early, not a builder, wrong size, already financed,
  already working with us, bad data, other (with a note). These are the same words as the rep's Bad lead reasons
  (D-085) where they overlap.
- Saved on the `triage` doc. A rejected lead leaves the list until its filing changes (D-049 fingerprint).
- **Job 2:** a weekly count of reasons against the gate that should have caught it (too late → timely; not a builder →
  homebuilder). The gate with the most rejects is the first candidate to tighten, which is Ryan's call (rules change only
  with his approval).

**Test:** replay the 6 current Hold docs with planted reasons; the Job 2 table maps each to its gate.

## 20. Approval scorecard after 2 weeks (sales manager)

- **Cohorts:** approvals grouped by week. For each cohort:
  - share engaged (CLAUDE.md definition: a reply, connected call or meeting, `facts.efforts()`);
  - share marked Bad lead by the rep (D-085);
  - share still not touched.
- **Read:** first at 2 weeks, then weekly. Auto-approved leads (§14) form their own cohort.
- **Where:** the GTM tab and the Job 3 report. Only HubSpot numbers (ground rule 7).

**Test:** build the 12-08 to 12-21 cohorts from the funnel log and HubSpot pulls already on main. Every number traces
to a query.

---

## Decisions Ryan must approve (complete list, one at a time)

| # | Decision | Changes |
|---|---|---|
| 1 | Approve alone launches the chain; the Release button goes (D-029 / D-035 re-worded). **Ryan, 2026-12-23: "yes, approve alone launches the chain"** (D-NEW-onestep) | §1, §2 |
| 2 | Company match by confidence: the agent links above 0.85, else Ryan picks from the top 3. **Ryan, 2026-12-23: "yes, the agent picks when the confidence level its above 85%..."** (D-NEW-companymatch) | §3 |
| 3 | Undo after HubSpot records exist. **Ryan, 2026-12-23: "Decision 3 is a complicated decision - I don't need this functionality right now"**: no undo after pickup; on the Later list | §9 |
| 4 | SLA approval → Pool. **Ryan, 2026-12-23: "b"**: the target stays the next refresh; the alert fires at 24 hours, not 2 | §10, §5 |
| 5 | Cutover. **Ryan, 2026-12-23: "b"**: switch right away once built and rehearsed on a worktree; no shadow run | §11 |
| 6 | Pool supply alert. **Ryan, 2026-12-23: "b for now"**: no alert; count kept in the Job 1 report; on the Later list | §13 |
| 7 | Auto-approve: **not now, on the Later list** (Ryan: "approve all", sheet 7-12) | §14 |
| 8 | **The 4 facts on the existing Ready list, best first; no digest or push** ("approve all") | §16, §17 |
| 9 | **Approve = deal to a rep: owning rep first, else the rep with more open slots; shown before the tap; Ryan can switch** ("approve all"; D-NEW-dealonapprove) | §18 |
| 10 | **Reject replaces Hold, reason optional** ("approve all"; D-NEW-rejectreason) | §19 |
| 11 | Approval scorecard: **report only, no alert** ("approve all") | §20 |

Wording only, no re-approval: D-096, D-053's "Release" word, D-066 (routine renamed). In scope already: §7 one writer,
§8 idempotency key, §12 order, §15 days-to-sheet (audit and reporting).

| 12 | Company-match auto-link **only above 0.85 AND with an identity match**, from day 1; else Ryan's pick from the top 3; weekly wrong-link check ("approve all"; D-NEW-companymatch) | §3 |

**All 12 decided (2026-12-23).** Ryan approved the fix plan the same day ("approve all", including the GO).

## Later (not in this build)

| Item | Why later |
|---|---|
| Undo after HubSpot records exist (records kept, lead back to ready, re-approval reuses them) | Ryan, 2026-12-23: "Decision 3 is a complicated decision - I don't need this functionality right now" |
| Pool supply alert (§13) | Ryan, 2026-12-23 (decision 6): "b for now" |
| Shadow run before cutover | Ryan, 2026-12-23 (decision 5): "b", switch right away |
| Auto-approve (§14) | not written now (Ryan, "approve all" on recommendation 7); revisit with the approval scorecard |
| 8:00 AM digest and push (§16) | recommendation 8: the 4 facts go on the existing Ready list instead |
