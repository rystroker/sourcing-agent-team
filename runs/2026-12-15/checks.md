# Worker output checks, 2026-12-15

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Engaged: the prospect made an effort | pass | 0 |
| HubSpot link: every Rough builder has its company | pass | 0 |
| Builder Prioritization: Call List | pass | 0 |
| Scoreboard | FAIL | 2 |
| Outreach Prep: briefs | pass | 0 |
| The Rough | pass | 0 |
| Strategist: Ron's list | pass | 0 |
| Strategist: note and dashboard | pass | 0 |
| One home per fact: Rough, arms, sheets | pass | 0 |
| HubSpot fresh: history and board pulled today | pass | 0 |
| Elementix: every Priority project loan-screened | pass | 0 |
| Priority dates: every Priority project dated | FAIL | 1 |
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
| Leads: every lead has its website fact | pass | 0 |
| Contacts: paid contacts in HubSpot, never tracked in git | pass | 0 |
| Releases: no Release press left waiting past a run | pass | 0 |
| Contacts: every lookup is in the tracked contact ledger | pass | 0 |
| Standards: events use the lifecycle's stages; field ownership current | FAIL | 8 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | pass | 0 |
| Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035) | pass | 0 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | pass | 0 |
| Decisions register: valid, and its view is generated | pass | 0 |
| Rough meters: the Pool board holds exactly each rep's Rough | pass | 0 |
| Web presence: nobody held without a complete lookup | pass | 0 |
| Pool: one row per builder (registry id) | pass | 0 |
| Rough: every card links a live HubSpot company in its state | pass | 0 |
| Held names: on no Call List, Pool card or create plan | pass | 0 |
| Pool: every card in HubSpot shows its company link | pass | 0 |
| Data health: the age shown matches the oldest pull listed | pass | 0 |
| No script writes into an earlier run's folder | pass | 0 |
| Morning run: run-status says whether the apps were published | pass | 0 |

## Scoreboard

- Needs attention item 'Deals stuck in a stage': kind 'stuck_deal', missing []
- Needs attention item 'Open deals with no next step': kind 'no_next_step', missing []

## Priority dates: every Priority project dated

- Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1)

## Standards: events use the lifecycle's stages; field ownership current

- event Marbella Homes LLC: placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
- event LKI Realty (Troy Knight): placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
- event Phil Stone Homes: placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
- event Tiara Homes: placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
- event JS Development / Envision Homes group (Raleigh): placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
- event WEAVER HOMES: left_rough: outcome='other' (add it to rules/lifecycle.json or fix the writer)
- event DURHAM BUILDING CO LLC: left_rough: outcome='other' (add it to rules/lifecycle.json or fix the writer)
- event Baker Residential: left_rough: outcome='other' (add it to rules/lifecycle.json or fix the writer)

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, touches).

- BLOCKS: scoreboard: 2 new finding(s), e.g. Needs attention item 'Deals stuck in a stage': kind 'stuck_deal', missing []
- BLOCKS: standards: 8 new finding(s), e.g. event Marbella Homes LLC: placed: outcome='Needs HubSpot' (add it to rules/lifecycle.json or fix the writer)
