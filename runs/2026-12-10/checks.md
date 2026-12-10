# Worker output checks, 2026-12-10

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Engaged: the prospect made an effort | pass | 0 |
| HubSpot link: every Rough builder has its company | FAIL | 1 |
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
| Triage: no lead from a builder already worked | FAIL | 10 |
| Rules: one home, every change logged | pass | 0 |
| Rules schema: types, required keys, ranges | pass | 0 |
| Funnel log: the one record; the Rough view and Rough log match it | pass | 0 |
| Pulls: every pulled file matches its schema | pass | 0 |
| One build: published apps match a fresh build | pass | 0 |
| Leads: one file; views agree; no failed gate in the Pool | pass | 0 |
| Contacts: paid contacts in HubSpot, never tracked in git | pass | 0 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | pass | 0 |
| Every Allocation builder has a HubSpot company | pass | 0 |

## HubSpot link: every Rough builder has its company

- mike: CMC Enterprises has no HubSpot company; run scripts/pull_company_match.py and rough.py

## Triage: no lead from a builder already worked

- Cross Custom Homes (pi:11500627): already worked (company in a Rough) but on the triage list
- Cross Custom Homes (pi:6724566): already worked (company in a Rough) but on the triage list
- Scott Lee Homes (pi_raleigh:2502283): already worked (company in a Rough) but on the triage list
- Four Corners of Charlotte (pi:1650362): already worked (company in a Rough) but on the triage list
- Arthur Rutenberg Homes franchise (Monterey Bay Construction) (pi:1676257): already worked (company in a Rough) but on the triage list
- Four Corners of Charlotte (pi:4934347): already worked (company in a Rough) but on the triage list
- Family Building Company (pi_raleigh:19399255): already worked (company in a Rough) but on the triage list
- Four Corners of Charlotte (pi:1650056): already worked (company in a Rough) but on the triage list
- Four Corners of Charlotte (pi:1650531): already worked (company in a Rough) but on the triage list
- Four Corners of Charlotte (pi:1650092): already worked (company in a Rough) but on the triage list

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- BLOCKS: triage: 10 new finding(s), e.g. Cross Custom Homes (pi:11500627): already worked (company in a Rough) but on the triage list
