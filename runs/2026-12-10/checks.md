# Worker output checks, 2026-12-10

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Engaged: the prospect made an effort | pass | 0 |
| HubSpot link: every Rough builder has its company | pass | 0 |
| Builder Prioritization: Call List | pass | 0 |
| Scoreboard | pass | 0 |
| Outreach Prep: briefs | pass | 0 |
| The Rough | pass | 0 |
| Strategist: Ron's list | pass | 0 |
| Strategist: note and dashboard | pass | 0 |
| One home per fact: Rough, arms, sheets | pass | 0 |
| HubSpot fresh: history and board pulled today | pass | 0 |
| Elementix: every Priority project loan-screened | pass | 0 |
| Priority dates: every Priority project dated | pass | 0 |
| County notes: every fact sourced, under 90 days old | pass | 0 |
| Data health: our refreshes ran | pass | 0 |
| Ryan's private app in lock step | pass | 0 |
| Engagement checks: no slot opens without the rep's answer | pass | 0 |
| Triage: no lead from a builder already worked | pass | 0 |
| Rules: one home, every change logged | pass | 0 |
| Rules schema: types, required keys, ranges | pass | 0 |
| Funnel log: the one record; the Rough view and Rough log match it | pass | 0 |
| Pulls: every pulled file matches its schema | pass | 0 |
| One build: published apps match a fresh build | pass | 0 |
| Leads: one file; views agree; no failed gate in the Pool | pass | 0 |
| Contacts: paid contacts in HubSpot, never tracked in git | pass | 0 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | FAIL | 2 |
| Every Allocation builder has a HubSpot company | pass | 0 |

## Every logged touch reaches its Rough card

- ben: Concept 8 Llc shows 0 touches but 2 are logged since 2026-12-01 (HubSpot record 39089794103; the slot tracks 29863267955)
- mike: WEAVER HOMES shows 0 touches but 3 are logged since 2026-12-01 (HubSpot record 61859839855; the slot tracks 56012774916)

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- Nothing blocks the publish.
