# Handoff: the Leads thread (2026-12-09)

Ryan, 2026-12-09: split threads by concept, not task. Two threads plus one publisher:
- **LEADS** (the triage thread): Radar → triage → Verify → Allocation Pool → contacts → HubSpot creates.
- **REPS** (Agent Architecture): Rough → Loop → call sheets → Scoreboard → HubSpot pulls.

The Verify / Allocation Pool thread stops here ("A": the triage thread continues as LEADS).
The handoff point between the two threads is the Allocation Pool: LEADS fills it, REPS draws from it.

## What the Verify / Allocation Pool thread built (all on main)

| Piece | Where | Rule (Ryan's words in `ryan-principles.md`) |
|---|---|---|
| Timing gate | `verify_rule.timing_of()`, `intake.verify.timing_gate {pass_groups:[1,2,4]}` | Rule approves only in or near the call window. Too late → Reconsider TOO_LATE. No date → Clear path NO_DATE (Keenan dates the filing) |
| Hard stops | `verify_rule.hard_stop()` | Not-a-builder name pattern; project name not home-building (`not_a_home_project_patterns`). Keenan's grades and notes are never read (Ryan: "Keenan only supplies data, no logic") |
| Contact is not a Verify hold | `verify_rule.decide()` | NO_CONTACT is a flag. Order: loan check → Elementix contact → Pool or Needs contact |
| Bad contact info | `load_approved.bad_contact()` | An Elementix contact whose emails are all flagged (risky, unknown, employer) is not validated. The lead goes to Needs contact, "needs analysis" |
| Leaving the Pool | `load_approved.py` (withdrawn) | Any lead that leaves the Pool (rule withdrawal, bad contact) comes off the board on the next load |
| Verdicts cover placed leads | `verify_queue.py --verdicts` | A placed lead is re-decided every run, so an approval the rule withdraws is withdrawn |
| Loan result from facts | `load_approved.loan_results()` | Reads `data/verify/facts.csv` when no lead-loan-check row exists |
| HubSpot create on release v2 | `scripts/release_creates.py`, run book `.claude/skills/daily/release.md` §2c | Ledger first (`data/hubspot-writes.csv`: intent → created/linked → verified/failed). Key = registry id ("AO key" in the company description). Live duplicate search. One-call create. Read-back. Inputs from data files. Only deliverable emails in the email field |
| Free contact re-reads | `release.md` §2b | Run `get_contact_status` before any unlock. Keenan unlocked many people on 2026-12-04 |
| "Allocation Pool" name | `make_app.py` | Ryan's comment on the app |

## Open (for LEADS)

- [ ] **Needs contact queue**, 2026-12-10, after the 10-a-day cap resets:
  - Giddens: no people on the entity; try Giddens Development Inc.
  - JS Development: Joshua Swindell, 1 credit.
  - Mangum: no entity; check the parcel owner.
  - R & A: current principal unknown.
  - Details in `runs/2026-12-09/needs-contact-queue.csv`.
- [ ] **Bad contact info, needs analysis:** W & W, Videlle (Famori), Hayden Marshburn, AISLA. Every phone is a mobile at 0.95+ confidence; every email is risky.
- [ ] **Phil Stone:** phone only. Elementix has 2 deliverable emails at 0.6 confidence, not saved.
- [ ] **Ryan's A/B/C, pending:** contacts with no deliverable email at HubSpot create (`contacts_held`).
- [ ] **SSC** (62247277493): created this morning with 0 contacts. Ledger status `failed`.
- [ ] **Address-check file** `runs/<d>/address-checks.csv` doesn't exist. Every platted builder is blocked from a HubSpot create until it does.
- [ ] **Backfill batch 2:** 13 leads have no loan check (Elementix lookups were declined). 166–176 triage leads have no facts; most are in Held.
- [ ] The hourly "Release approvals" task has no connectors. Ryan adds Elementrix and HubSpot in claude.ai.
