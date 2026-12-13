# Worker output checks, 2026-12-11

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Engaged: the prospect made an effort | pass | 0 |
| HubSpot link: every Rough builder has its company | FAIL | 4 |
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
| Data health: our refreshes ran | FAIL | 1 |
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
| Every logged touch reaches its Rough card | pass | 0 |
| Every Allocation builder has a HubSpot company | FAIL | 1 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | pass | 0 |
| Decisions register: valid, and its view is generated | pass | 0 |
| Rough meters: the Pool board holds exactly each rep's Rough | pass | 0 |
| Web presence: nobody held without a complete lookup | pass | 0 |
| Pool: one row per builder (registry id) | pass | 0 |
| Rough: every card links a live HubSpot company in its state | FAIL | 2 |
| Held names: on no Call List, Pool card or create plan | pass | 0 |
| Pool: every card in HubSpot shows its company link | pass | 0 |
| Data health: the age shown matches the oldest pull listed | pass | 0 |

## HubSpot link: every Rough builder has its company

- ben: SKYLINE HOME BUILDERS has no HubSpot company; run scripts/pull_company_match.py and rough.py
- mike: Exeter Building Company has no HubSpot company; run scripts/pull_company_match.py and rough.py
- mike: SHAIL CONSTRUCTION has no HubSpot company; run scripts/pull_company_match.py and rough.py
- mike: Speight Built has no HubSpot company; run scripts/pull_company_match.py and rough.py

## Data health: our refreshes ran

- HubSpot refresh failed: Oldest pull: Scoreboard, 2:05 PM ET (32 h ago)

## Every Allocation builder has a HubSpot company

- LKI Realty is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it

## Rough: every card links a live HubSpot company in its state

- app.html: a card carries merged-away HubSpot 31952098156 (now 62362749024)
- gtm-app.html: a card carries merged-away HubSpot 31952098156 (now 62362749024)

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- BLOCKS: health: 1 new finding(s), e.g. HubSpot refresh failed: Oldest pull: Scoreboard, 2:05 PM ET (32 h ago)
- BLOCKS: card_link: 2 new finding(s), e.g. app.html: a card carries merged-away HubSpot 31952098156 (now 62362749024)
