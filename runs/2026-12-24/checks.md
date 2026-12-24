# Worker output checks, 2026-12-24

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
| One build: published apps match a fresh build | FAIL | 1 |
| Leads: one file; views agree; no failed gate in the Pool | pass | 0 |
| Leads: every lead has its website fact | pass | 0 |
| Contacts: no tracked file holds a phone or email (lib/pii.py); values live in HubSpot | pass | 0 |
| Releases: no Release press left waiting past a run | pass | 0 |
| Contacts: every lookup is in the tracked contact ledger | pass | 0 |
| Standards: events use the lifecycle's stages; field ownership current | pass | 0 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | pass | 0 |
| Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035) | FAIL | 3 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | FAIL | 2 |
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
| Overrides: a build past due fixes carries Ryan's words | pass | 0 |
| Publish blockers: each typed, and each blocking one cleared by a Data refresh step | pass | 0 |
| One door: every Rough slot and callable Pool row comes through the gate engine (pool.json) | pass | 0 |
| One resolver: each slot holds the HubSpot company the Project Ledger gives its builder at entry | pass | 0 |
| Ledger: every project in the Builder Signal Master Data Table is on the Project Ledger | pass | 0 |
| Ledger views: every view's totals equal the Project Ledger's (D-067) | FAIL | 1 |
| Coverage: every lead that passes the free gates has every check run, or a named reason (D-091) | FAIL | 2 |
| Sheet snapshot: every row of Keenan's workbook copy is in the day's snapshot the gates read | pass | 0 |
| Processing: the agent worked today's check list and named why and who for every check still not run (D-104) | pass | 0 |

## Priority dates: every Priority project dated

- Priority project with no date: Giddens Homes · Scofield Farms Phase 2 (group 1.5)

## One build: published apps match a fresh build

- gtm-app.html: differs from what make_app.py builds from today's sources: run scripts/refresh_today.py

## Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035)

- Malibu Homes is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- Brookson Builders is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- Newland Communities is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it

## Leads: the Signal Radar is the only door to the Call List

- call-list.csv: lead NL-9599FAA8 (Bridgeport Homes, ATLANTIS HOMEBUYERS LLC (MIN/A)) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-14880E32 (AZ Homes, MDA Development) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)

## Ledger views: every view's totals equal the Project Ledger's (D-067)

- Lead gates: not built from today's ledger (Lead gates page not recorded); run python3 -I scripts/gates_page.py --date 2026-12-24 and publish runs/2026-12-24/lead-gates.html to https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc

## Coverage: every lead that passes the free gates has every check run, or a named reason (D-091)

- Keystone Custom Homes (Evans Coghill Homes) · Mayes Meadows Ph 2 (Sub-Infra/BMP) (pi:1674735): HubSpot read-back not run; owner: Builder Prioritization and Processing (HubSpot read-back, at the release)
- Plattner Custom Builders · Giordano (pi:1674966): HubSpot read-back not run; owner: Builder Prioritization and Processing (HubSpot read-back, at the release)

## Publish gate

Baseline: 2026-12-23 (a build published that day, per the ledger).

Rule: no_regression; flags never block (county, coverage, dates, hubspot_link, processing, touches, views_agree).

- BLOCKS: pool_hubspot: 3 new finding(s), e.g. Malibu Homes is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it
- BLOCKS: lead_door: 2 new finding(s), e.g. call-list.csv: lead NL-9599FAA8 (Bridgeport Homes, ATLANTIS HOMEBUYERS LLC (MIN/A)) is on the list without passing the Signal Radar (not loaded to Allocation by
