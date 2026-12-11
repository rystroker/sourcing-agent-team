# Worker output checks, 2026-12-11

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
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | pass | 0 |
| Every Allocation builder has a HubSpot company | FAIL | 9 |
| Not theirs: no excluded project on any card or board | pass | 0 |

## Priority dates: every Priority project dated

- Priority project with no date: JR Homes · McKee Road Subdivision (group 1)

## Every Allocation builder has a HubSpot company

- Giddens Homes is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- PHAU - LARIAT 108 is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- Famori family is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- LEMA Properties is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- AZ Homes LLC is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- Cotton Oaks Estates LLC is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- W & W Builders is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- Jose Huerta Medina is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- LKI Realty is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- Nothing blocks the publish.
