# LEADS thread hand-off, 2026-12-10 (MVP stamp)

The LEADS thread (Radar → triage → Verify → Allocation Pool → contacts → HubSpot) is complete for the MVP. Everything is
on main. REPS (Rough → Loop → call sheets → pulls) takes over at the Allocation Pool, as in `reference/handoff-leads-2026-12-09.md`.

## The morning chain (order lives in `.claude/skills/daily/SKILL.md`)
```
lead_triage → verify_queue --todo / --parcel-todo → (agent: Verify facts, parcel owners) → --merge → --verdicts
  → lead_triage → load_approved → leads.py → unlock_queue → (agent: contact lookups, ≤25/day)
  → release_creates --plan (hubspot_sync) → release.md 2c (intent → duplicate check → write → read back)
  → leads.py → funnel.py --sync
```

## Where each thing lives
| Thing | Home |
|---|---|
| The 6 gates, patterns, contact rules, unlock order, address check | `rules/prioritization.json` `intake.*` (logged in `rules/prioritization-log.csv`) |
| The engine | `scripts/verify_rule.py` (`decide`, `gates`, `theirs`) |
| Every lead, once | `runs/<d>/leads.json` (`scripts/leads.py`); check_run "leads" |
| Facts per lead (Verify + parcel owner) | `data/verify/facts.csv` (`scripts/verify_queue.py`) |
| Builder identity and tied owner entities | `data/registry/builders.csv` |
| HubSpot writes (ids only) | `data/hubspot-writes.csv` (`scripts/hubspot_sync.py`, `scripts/release_creates.py`) |
| Paid contacts | HubSpot only; `runs/*/lead-contacts-elementix.csv` and `runs/*/hubspot-creates.json` are git-ignored (check_run "contacts_git") |

## Open
- Ron item 17 (owner optional on create): then the next run writes 7 companies (Exeter, Skyline, Speight, CLEAR, SHAIL,
  LAMCO, MX4). After that, `git rm --cached` the 3 old `runs/2026-12-0{7,8,9}/lead-contacts-elementix.csv`.
- Ron items 18-20: JR Homes record (Alabama vs NC), Raleigh Custom association, Arthur Rutenberg possible duplicate.
- Keenan: city or APN on NC site addresses (gate 3 NO_SITE on ~10 Pool leads).
- Ryan: two stage phrases; risky-email contacts (5 held); Engaged at intake reads lifecycle; git history holds old contact files.

## Lessons
- Commit before running the parity harness (`git checkout -- runs/ data/` restores to the last commit).
- HubSpot's record creator settings require an owner on companies and contacts; a contact created without one is owned by Ryan.
- Keenan's NC addresses carry no city: `match_address` misses them; the street + county search fallback recovers most.
