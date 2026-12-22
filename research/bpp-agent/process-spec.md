# Intended lead process: raw load → Allocation Pool (Part 0 of the deep audit, 2026-12-22)

The reference the audit measures against. Built only from what is in force: CLAUDE.md, `data/decisions.csv` (D-ids) and
`rules/prioritization.json` (rules keys). Where the record sets no owner or no time limit, this file says
**"none on record"**. That gap is itself a finding, and nothing has been invented to fill it.
`scripts/process_audit.py` reads the state codes below (the `SPEC` table in the script mirrors this file).

## States

| Code | State | Enters when | Owner (source) | Max time in state (source) | Must alert when exceeded (source) |
|---|---|---|---|---|---|
| `loaded` | Record in the Market Data table | `market_data.py` adds it (`data/market-data/changes.csv` "(record added)") | Matt, Keenan, Trevor own the load (D-083, D-094) | Gated "at once" on any load (D-094, **not built**); "wake up in the morning with each and every one of them processed" (Ryan, 2026-12-21, D-091) → by the next morning run | none on record (D-091 rule 6 ladder covers only gate rows) |
| `dropped` | Dropped by the prioritizer, with a label (lot band, stage, mostly permitted, excluded) | `prioritize.py` (`candidates.csv` section `dropped`) | rules owner: Ryan (`rules/prioritization.json`) | terminal | — |
| `stopped_labeled` | Stopped before the gates with a label: builder already worked (engaged, in a Rough, lost deal, disqualified, owner left) or not a fit | `leads.py` / `lead_triage.py` (`intake.worked`) | Ryan's rules (`intake.worked`; CLAUDE.md "Engaged and owned by a rep never enters the Rough") | terminal while the label holds | — |
| `gated:held` | Held at a free gate (entity named, address, timely, homebuilder, project) or allocated before | `gates.py` (D-038, D-048 "the one path for every lead") | BPP agent (D-104) for the gate run; rules: Ryan | terminal until the filing changes (D-049 fingerprint); address re-checked after `intake.address_check.recheck_days` (90) | — |
| `gated:waiting` | Passed the free gates; waits on a named owner (site owner "theirs", builder research) | `gates.py` step "waiting on …" | the named owner: site-owner rule Trevor and Keenan (OI-23); research BPP agent (D-104) | none on record | none on record |
| `gated:not_run` | Passed the free gates; a check never ran (loan, web, site owner, contact, HubSpot read-back) | `coverage.py` classify (D-091) | BPP agent (D-104) | 2 gate runs → amber; 24 hours → tell Ryan (D-091 rule 6; `coverage.py` AMBER_RUNS, PUSH_HOURS) | `coverage.json` `ladder` / `alert`; Strategist's note; push (D-091 rule 6) |
| `ready` | Every gate and check passed; ready for Ryan's approval | `gates.py` step "your approval" | Ryan (D-046 / D-048: "approval = Ryan's click only") | none on record (Ryan's pace) | none |
| `needs_contact` | Approved or ready; the free read and the paid lookup found no usable contact (`intake.placement.unlock_terminal`: none_found, no_entity, no_officer, bad_email) | `load_approved.py` / `gates.py` step "Needs contact" | **none on record** (CLAUDE.md: "Still no contact → the Signal Radar 'Needs contact' group, not Allocation") | none on record | none on record |
| `needs_hubspot` | Approved; HubSpot lacks the company, contact or Lead, or they were not read back (D-035) | release run (`release.md` step 4) | release run; Ron (item 17); Ryan for a possible duplicate (release.md) | release runs "at once" on Release, morning run is the backstop (D-035) → by the next morning run | release doc `requested` 30+ minutes (health.md); no per-lead alert on record |
| `pool` | In the Allocation Pool: every gate passed, approved, HubSpot company + contact + Lead read back (D-035, `intake.hubspot_gate.requires`) | `load_approved.py --merge`, `pool.py` | Strategist allocates via Ryan (CLAUDE.md "Allocation") | fills an open Rough slot next morning (CLAUDE.md "The Rough") | none on record |

## Allowed transitions

```
loaded ─► dropped (terminal)
       └► stopped_labeled (terminal while the label holds)
       └► gated:held (until the filing changes) ─► back to gating on a new fingerprint (D-049)
       └► gated:waiting ─► gated:* again when the owner answers
       └► gated:not_run ─► (check runs) ─► gated:held | gated:waiting | ready
ready ─► (Ryan approves) ─► needs_contact | needs_hubspot | pool        (D-035 order: web → loan → paid contact → HubSpot → Pool)
needs_hubspot ─► pool (records read back)
pool ─► Rough slot (rough.py, next morning) | gated:held (a later check fails; D-047 "a builder that fails a gate does not progress")
```

**Not allowed** (the script marks these `illegal`):
1. In the Pool with any gate or check not passed (D-047; D-035).
2. In the Pool without Ryan's approval (D-046/D-048).
3. In the Pool without the HubSpot company, contact and Lead read back (D-035, `intake.hubspot_gate`).
4. A record that passed the prioritizer, or a lead filing, with no gate row and no label. The gate engine is "the one path
   for every lead" (D-048), and D-091 requires "every project that passes the free gates" on the one list.
   Exception, by rule: a builder's other project already building, sold out, or land only (CLAUDE.md: "Projects already
   building are not prioritized"; land is "not dealt to reps until Ryan approves a land opener") is `stopped_labeled`.

## Score this spec implies (Job 1; Ryan, 2026-12-22)

- Checks not run = 0 (`gated:not_run`).
- Every lead that passes every gate is in the Pool: `pool` ÷ (`pool` + `needs_contact` + `needs_hubspot`) = 100%.
  `ready` waits on Ryan by design, so it is not counted as a miss.
- Hand fixes = 0 (Part 2 counts them).

## Gaps in the spec itself (no owner or no limit on record)

| State | Missing |
|---|---|
| `loaded` → gated | the load trigger (D-094) is not built; no alert when a load is not gated by morning |
| `gated:waiting` | no max time and no alert; the site-owner rule sits with Trevor and Keenan (OI-23) |
| `needs_contact` | no owner, no max time, no alert |
| `needs_hubspot` | no per-lead max time or alert; only the release doc is watched |
| `ready` | no max time (by design: Ryan's pace) |
| `pool` | no alert when the Pool cannot fill open Rough slots |
