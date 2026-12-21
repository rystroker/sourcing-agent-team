# Worker output checks, 2026-12-21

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
| Priority dates: every Priority project dated | FAIL | 2 |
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
| Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035) | pass | 0 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | FAIL | 59 |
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

## Priority dates: every Priority project dated

- Priority project with no date: Giddens Homes · Scofield Farms Phase 2 (group 1)
- Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1)

## One build: published apps match a fresh build

- gtm-app.html: differs from what make_app.py builds from today's sources: run scripts/refresh_today.py

## Leads: the Signal Radar is the only door to the Call List

- projects.csv: lead NL-7ADDD948 (Riverway Homes, Estates at Knoll Street replat no 1) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-B8F7951C (Adeo Homes, Braeswood Park Estate) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-C6C9795D (Marbella Homes, Winzer Heights) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-E4602F0C (SKYLINE HOME BUILDERS, Cullen Living) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-424A26FF (Risewell Homes, The Canopies Sec 6) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-7090AEA5 (Gracepoint Homes, Kresston Sec 14) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-F6B39195 (Rockhaven Homes, Etowah Landing Phase 3) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-C1E54791 (Kinger Homes, Towns at Hayden Way) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-B71F8C17 (Four Corners of Charlotte, Hirva Rose) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-E8A694FD (Impression Homes, The Reserve At Smith Circle) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-57BBFD28 (South Creek Construction, Bailey's Forest Ph 1 Map 1) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-96CACF97 (Kinger Homes, Dan Hood Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-BAAB8970 (Arthur Rutenberg Homes franchise, Ferguson Farms Farmhouse Cluster - Future Lot 9) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-1E1D7BFB (Northway Homes, Blacksmith Simple EC plan) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-802299C6 (Partners in Building, Deer Run Estates) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-444F8925 (Cross Custom Homes, FULSHEAR ROSE ESTATES) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-249226CA (TL Hardin Group, TL Hardin) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-1A957E00 (Speight Built, 6812 BRIXLEY CIR RALEIGH 27614) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-22B19152 (Marquis Homes / Snyder Hankins Custom Homes, Averette Reserve Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-14A4808F (Robuck Homes, Summerdale II) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-963E09EF (Family Building Company, Subdivision - Regulated SUB26-0062) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-755C6957 (Scott Lee Homes, Big Pine 2) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-7330A68E (NEW HOME INC, Fish Hawk Ranch- Phase 3, Lots 81-88) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-D42617C3 (RiverWILD, Country Store Meadows Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-38D55749 (JSJ Builders, Earp Farm East Subdivision ( Lots # 1 thru 13 )) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-79FCB5AA (SHAIL CONSTRUCTION, DSLC - Carolina Pines Multi-Family) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-B04F8B64 (Caruso Homes, Green Drive Development) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-58004326 (Raleigh Custom Homes, 2101 RESERVE LN RALEIGH 27606) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-9427132A (Exeter Building Company, ROSEWOOD ESTATES) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-B847A8C4 (SHAIL CONSTRUCTION, Cottages at Wellington) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- projects.csv: lead NL-B32E8157 (PINNACLE HOMES USA, Providence Road Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-B04F8B64 (Caruso Homes, Green Drive Development) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-F6B39195 (Rockhaven Homes, Etowah Landing Phase 3) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-96CACF97 (Kinger Homes, Dan Hood Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-802299C6 (Partners in Building, Deer Run Estates) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-14A4808F (Robuck Homes, Summerdale II) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-B847A8C4 (SHAIL CONSTRUCTION, Cottages at Wellington) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-E8A694FD (Impression Homes, The Reserve At Smith Circle) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-7ADDD948 (Riverway Homes, Estates at Knoll Street replat no 1) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-424A26FF (Risewell Homes, The Canopies Sec 6) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-B8F7951C (Adeo Homes, Braeswood Park Estate) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-7090AEA5 (Gracepoint Homes, Kresston Sec 14) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-E4602F0C (SKYLINE HOME BUILDERS, Cullen Living) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-249226CA (TL Hardin Group, TL Hardin) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-9427132A (Exeter Building Company, ROSEWOOD ESTATES) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-C6C9795D (Marbella Homes, Winzer Heights) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-58004326 (Raleigh Custom Homes, 2101 RESERVE LN RALEIGH 27606) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-38D55749 (JSJ Builders, Earp Farm East Subdivision ( Lots # 1 thru 13 )) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-963E09EF (Family Building Company, Subdivision - Regulated SUB26-0062) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-22B19152 (Marquis Homes / Snyder Hankins Custom Homes, Averette Reserve Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-57BBFD28 (South Creek Construction, Bailey's Forest Ph 1 Map 1) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-1A957E00 (Speight Built, 6812 BRIXLEY CIR RALEIGH 27614) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-D42617C3 (RiverWILD, Country Store Meadows Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-1E1D7BFB (Northway Homes, Blacksmith Simple EC plan) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-755C6957 (Scott Lee Homes, Big Pine 2) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-444F8925 (Cross Custom Homes, FULSHEAR ROSE ESTATES) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-7330A68E (NEW HOME INC, Fish Hawk Ranch- Phase 3, Lots 81-88) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-BAAB8970 (Arthur Rutenberg Homes franchise, Ferguson Farms Farmhouse Cluster - Future Lot 9) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-B32E8157 (PINNACLE HOMES USA, Providence Road Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)

## Ledger views: every view's totals equal the Project Ledger's (D-067)

- Lead gates (Lead gates page): stale, built from the ledger as of 2026-12-21T13:39:34Z; the ledger is at 2026-12-21T14:06:58Z. Rebuild and republish it in the same run (scripts/lead_pages.py)

## Publish gate

Baseline: /home/user/sourcing-agent-team/runs/2026-12-21/launch/build-checks.live.json.

Rule: no_regression; flags never block (blockers, briefs, call_list, card_link, contact_record, county, dates, decisions, elementix, engage, engaged_effort, facts, funnel, gtm, health, held_off, hubspot, hubspot_link, lead_door, leads, ledger_table, loop, meter, not_theirs, note, old_run_write, one_door, one_resolver, one_row, pool_hubspot, pool_link, release_stale, ron, rough, rules, run_status, schema, scoreboard, standards, touches, triage, views_agree, web, web_hold).

- Nothing blocks the publish.
