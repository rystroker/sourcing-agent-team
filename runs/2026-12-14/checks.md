# Worker output checks, 2026-12-14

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
| One home per fact: Rough, arms, sheets | FAIL | 2 |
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
| Leads: every lead has its website fact | pass | 0 |
| Contacts: paid contacts in HubSpot, never tracked in git | pass | 0 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | FAIL | 1 |
| Every Allocation builder has a HubSpot company | FAIL | 1 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | pass | 0 |
| Decisions register: valid, and its view is generated | FAIL | 1 |
| Rough meters: the Pool board holds exactly each rep's Rough | FAIL | 5 |
| Web presence: nobody held without a complete lookup | pass | 0 |
| Pool: one row per builder (registry id) | pass | 0 |
| Rough: every card links a live HubSpot company in its state | pass | 0 |
| Held names: on no Call List, Pool card or create plan | pass | 0 |
| Pool: every card in HubSpot shows its company link | pass | 0 |
| Data health: the age shown matches the oldest pull listed | pass | 0 |
| No script writes into an earlier run's folder | pass | 0 |

## One home per fact: Rough, arms, sheets

- Impression Homes is in a Rough but on no call sheet
- CMC Enterprises is in a Rough but on no call sheet

## Every logged touch reaches its Rough card

- mike: South Creek Construction shows 0 touches but 1 are logged since 2026-12-07 (HubSpot record 62247134311; the slot tracks 62247134311)

## Every Allocation builder has a HubSpot company

- LKI Realty is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it

## Decisions register: valid, and its view is generated

- reference/decisions.md differs from the register: run scripts/decisions.py --render

## Rough meters: the Pool board holds exactly each rep's Rough

- Ben: Impression Homes is in the Rough but not counted on the Pool meter
- Ben: SKYLINE HOME BUILDERS is in the Rough but not counted on the Pool meter
- Mike: CMC Enterprises is in the Rough but not counted on the Pool meter
- Mike: SHAIL CONSTRUCTION is in the Rough but not counted on the Pool meter
- Mike: Speight Built is in the Rough but not counted on the Pool meter

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- BLOCKS: facts: 2 new finding(s), e.g. Impression Homes is in a Rough but on no call sheet
- BLOCKS: decisions: 1 new finding(s), e.g. reference/decisions.md differs from the register: run scripts/decisions.py --render
- BLOCKS: meter: 5 new finding(s), e.g. Ben: Impression Homes is in the Rough but not counted on the Pool meter
