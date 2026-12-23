# Worker output checks, 2026-12-23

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
| One home per fact: Rough, arms, sheets | FAIL | 6 |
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
| Funnel log: the one record; the Rough view and Rough log match it | FAIL | 12 |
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
| Overrides: a build past due fixes carries Ryan's words | pass | 0 |
| Publish blockers: each typed, and each blocking one cleared by a Data refresh step | pass | 0 |
| One door: every Rough slot and callable Pool row comes through the gate engine (pool.json) | pass | 0 |
| One resolver: each slot holds the HubSpot company the Project Ledger gives its builder at entry | pass | 0 |
| Ledger: every project in the Builder Signal Master Data Table is on the Project Ledger | pass | 0 |
| Ledger views: every view's totals equal the Project Ledger's (D-067) | FAIL | 1 |
| Coverage: every lead that passes the free gates has every check run, or a named reason (D-091) | FAIL | 34 |

## One home per fact: Rough, arms, sheets

- Arthur Rutenberg Homes franchise (ben's Rough) is a held name
- Evans Coghill Homes (ben's Rough) is a held name
- PINNACLE HOMES USA (ben's Rough) is a held name
- Niblock Homes (ben's Rough) is a held name
- Risewell Homes (ben's Rough) is a held name
- SSC (mike's Rough) is a held name

## Priority dates: every Priority project dated

- Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1)
- Priority project with no date: Giddens Homes · Scofield Farms Phase 2 (group 1.5)

## Funnel log: the one record; the Rough view and Rough log match it

- Rough log: SSC (mike, 2026-12-07, slot) is in rough-state.json but not in the funnel log
- Rough log: Niblock Homes (ben, 2026-12-01, slot) is in rough-state.json but not in the funnel log
- Rough log: PINNACLE HOMES USA (ben, 2026-12-16, slot) is in rough-state.json but not in the funnel log
- Rough log: Arthur Rutenberg Homes franchise (ben, 2026-12-11, slot) is in rough-state.json but not in the funnel log
- Rough log: Risewell Homes (ben, 2026-12-17, slot) is in rough-state.json but not in the funnel log
- Rough log: Evans Coghill Homes (ben, 2026-12-11, slot) is in rough-state.json but not in the funnel log
- Rough log: PINNACLE HOMES USA (ben, 2026-12-16, removed) is in the funnel log but not in rough-state.json
- Rough log: Arthur Rutenberg Homes franchise (ben, 2026-12-11, removed) is in the funnel log but not in rough-state.json
- Rough log: Risewell Homes (ben, 2026-12-17, removed) is in the funnel log but not in rough-state.json
- Rough log: Niblock Homes (ben, 2026-12-01, removed) is in the funnel log but not in rough-state.json
- Rough log: Evans Coghill Homes (ben, 2026-12-11, removed) is in the funnel log but not in rough-state.json
- Rough log: SSC (mike, 2026-12-07, removed) is in the funnel log but not in rough-state.json

## One build: published apps match a fresh build

- gtm-app.html: differs from what make_app.py builds from today's sources: run scripts/refresh_today.py

## Ledger views: every view's totals equal the Project Ledger's (D-067)

- Lead gates (Lead gates page): stale, built from the ledger as of 2026-12-23T12:43:57Z; the ledger is at 2026-12-23T14:44:14Z. Rebuild and republish it in the same run (scripts/lead_pages.py)

## Coverage: every lead that passes the free gates has every check run, or a named reason (D-091)

- Keystone Custom Homes (Evans Coghill Homes) · Mayes Meadows Ph 2 (Sub-Infra/BMP) (pi:1674735): HubSpot read-back not run; owner: Builder Prioritization and Processing (HubSpot read-back, at the release)
- Plattner Custom Builders · Giordano (pi:1674966): HubSpot read-back not run; owner: Builder Prioritization and Processing (HubSpot read-back, at the release)
- Market Data record jax_dec23:351556401:amco-group-llc (AMCO GROUP LLC · Main Street Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:248578737:artisan-builder-group-llc (Artisan Builder Group LLC · Eden Butler Estates), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:287949377:ashley-homes (Ashley Homes · St. Augustine Shores Unit 7), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:248577249:cortez-pointe-inc (Cortez Pointe Inc · Aveline Trail), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:299752241:dostie-homes-llc (Dostie Homes LLC · EverRange (Parcels 26B/18)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:335655329:intact-construction-management-group-llc (Intact Construction Management Group LLC · Holland Walk Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:240359489:new-atlantic-builders-inc (New Atlantic Builders Inc · Kingsley Estates), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:299752241:providence-construction-co (Providence Construction Co · EverRange (Parcels 26B/18)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:279908625:riverside-homes-of-north-florida (Riverside Homes of North Florida · EverRange (fka Ranger Station)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:299752241:riverside-homes-of-north-florida (Riverside Homes of North Florida · EverRange (Parcels 26B/18)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:279729527:seda-construction (SEDA Construction · Southwind Plantation Phase 2), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:246735217:seda-construction (SEDA Construction · Sandy Lake Preserve (fka Steven Pass / Nassauville SD)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:237417729:ici-homes (ICI Homes · Seven Pines), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:332075681:no-builder (no builder · Richardson Townhomes; Firestone Townhomes), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:240359489:corner-lot-development-group-llc (Corner Lot Development Group LLC · Barnwell Estates), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:282231825:freedom-development-group-llc (Freedom Development Group LLC · Olive's Walk Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:314573265:moss-investments-of-jax-llc (MOSS INVESTMENTS OF JAX LLC · Moss Pointe Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:296359585:semanik-investment-corp (Semanik Investment Corp · Woodridge Phase II), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:232643361:no-builder (no builder · EverRange (Parcels 18 & 20)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:351556305:no-builder (no builder · Lofton Creek Reserve), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:263283841:no-builder (no builder · James Point Townhomes), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:306177281:no-builder (no builder · Natures Pass Single Family Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:295644881:no-builder (no builder · Saratoga Springs Ph 1B/1C; Peter's Creek), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:240032033:214-farm-llc (214 FARM LLC · PDP5 / Honey Branch Farms / RiverPointe), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:233424017:435-clark-road-holdings-llc (435 Clark Road Holdings LLC · Clark Road Townhomes), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:290097201:peter-okonkwo (Peter Okonkwo · Knotah Road Residential Subdivision), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:248579105:ponce-landing-of-st-aug-beach (Ponce Landing of St Aug Beach · 812 A1A Beach Blvd Townhomes), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:232330481:rls-wildlight-llc (RLS Wildlight LLC · Wildlight), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:248564481:no-builder (no builder · Ward's Creek - Bocage), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:311713633:no-builder (no builder · Ortega River Townhome Development), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:299752241:ici-homes (ICI Homes · EverRange (Parcels 26B/18)), load of 2026-12-23: no row in the gate run and no labeled drop
- Market Data record jax_dec23:248565921:ici-homes (ICI Homes · SilverLeaf), load of 2026-12-23: no row in the gate run and no labeled drop

## Publish gate

Baseline: /home/user/sourcing-agent-team/runs/2026-12-23/launch/build-checks.live.json.

Rule: no_regression; flags never block (blockers, briefs, call_list, card_link, contact_record, county, coverage, dates, decisions, elementix, engage, engaged_effort, facts, funnel, gtm, health, held_off, hubspot, hubspot_link, lead_door, leads, ledger_table, loop, meter, not_theirs, note, old_run_write, one_door, one_resolver, one_row, pool_hubspot, pool_link, release_stale, ron, rough, rules, run_status, schema, scoreboard, standards, touches, triage, views_agree, web, web_hold).

- Nothing blocks the publish.
