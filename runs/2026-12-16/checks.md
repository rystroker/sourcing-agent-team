# Worker output checks, 2026-12-16

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Engaged: the prospect made an effort | pass | 0 |
| HubSpot link: every Rough builder has its company | FAIL | 2 |
| Builder Prioritization: Call List | pass | 0 |
| Scoreboard | pass | 0 |
| Outreach Prep: briefs | pass | 0 |
| The Rough | pass | 0 |
| Strategist: Ron's list | pass | 0 |
| Strategist: note and dashboard | pass | 0 |
| One home per fact: Rough, arms, sheets | pass | 0 |
| HubSpot fresh: history and board pulled today | pass | 0 |
| Elementix: every Priority project loan-screened | FAIL | 1 |
| Priority dates: every Priority project dated | FAIL | 2 |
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
| Contacts: no tracked file holds a phone or email (lib/pii.py); values live in HubSpot | pass | 0 |
| Releases: no Release press left waiting past a run | pass | 0 |
| Contacts: every lookup is in the tracked contact ledger | pass | 0 |
| Standards: events use the lifecycle's stages; field ownership current | FAIL | 3 |
| The Loop: one definition, one function | pass | 0 |
| Every logged touch reaches its Rough card | FAIL | 1 |
| Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035) | pass | 0 |
| Not theirs: no excluded project on any card or board | pass | 0 |
| Leads: the Signal Radar is the only door to the Call List | pass | 0 |
| Decisions register: valid, and its view is generated | pass | 0 |
| Rough meters: the Pool board holds exactly each rep's Rough | pass | 0 |
| Web presence: nobody held without a complete lookup | pass | 0 |
| Pool: one row per builder (registry id) | FAIL | 2 |
| Rough: every card links a live HubSpot company in its state | FAIL | 1 |
| Held names: on no Call List, Pool card or create plan | pass | 0 |
| Pool: every card in HubSpot shows its company link | FAIL | 162 |
| Data health: the age shown matches the oldest pull listed | pass | 0 |
| No script writes into an earlier run's folder | pass | 0 |
| Morning run: run-status says whether the apps were published | pass | 0 |
| Overrides: a build past due fixes carries Ryan's words | pass | 0 |
| Publish blockers: each typed, and each blocking one cleared by a Data refresh step | pass | 0 |

## HubSpot link: every Rough builder has its company

- ben: Silver Hill Homes has no HubSpot company; run scripts/pull_company_match.py and rough.py
- mike: DURHAM BUILDING CO LLC has no HubSpot company; run scripts/pull_company_match.py and rough.py

## Elementix: every Priority project loan-screened

- Priority project with no usable Elementix screen: Silver Hill Homes · Yellowstone Farm (new to Priority: no Elementix screen on record)

## Priority dates: every Priority project dated

- Priority project with no date: PINNACLE HOMES USA · Providence Road Subdivision (group 1)
- Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1)

## Data health: our refreshes ran

- Elementix refresh failed: 1 Priority project not checked

## Standards: events use the lifecycle's stages; field ownership current

- event order: rough for TRIPLE A HOMES INC on 2026-12-16 with none of ['released', 'placed', 'qualified', 'attached', 'triage'] before it
- event order: rough for Baker Residential on 2026-12-16 with none of ['released', 'placed', 'qualified', 'attached', 'triage'] before it
- event order: rough for WEAVER HOMES on 2026-12-16 with none of ['released', 'placed', 'qualified', 'attached', 'triage'] before it

## Every logged touch reaches its Rough card

- ben: TRIPLE A HOMES INC shows 0 touches but 4 are logged since 2026-12-16 (HubSpot record 25182864790; the slot tracks 25182864790)

## Pool: one row per builder (registry id)

- NEW HOME INC and NEW HOME INC LLC are one builder (B74410a88) but two rows on the Pool
- Pinnacle Homes USA and PINNACLE HOMES USA are one builder (B18ca9524) but two rows on the Pool

## Rough: every card links a live HubSpot company in its state

- mike: WEAVER HOMES links HubSpot 56012774916 (PA); its NC record is 61859839855

## Pool: every card in HubSpot shows its company link

- NEW HOME INC: in HubSpot but its Pool card shows no company link
- Raleigh Custom Homes Inc.: in HubSpot but its Pool card shows no company link
- Three Six Builders: in HubSpot but its Pool card shows no company link
- Toledo Builders: in HubSpot but its Pool card shows no company link
- Better Path Homes: in HubSpot but its Pool card shows no company link
- Shannon Homes  Design Build: in HubSpot but its Pool card shows no company link
- BLUESTONE BUILDERS LLC: in HubSpot but its Pool card shows no company link
- Southern Heritage Homes: in HubSpot but its Pool card shows no company link
- BRAELYNN HOMES LLC: in HubSpot but its Pool card shows no company link
- Tricoast Homes: in HubSpot but its Pool card shows no company link
- Cape Companies: in HubSpot but its Pool card shows no company link
- WESTWOOD HOMES: in HubSpot but its Pool card shows no company link
- Fischer Homes: in HubSpot but its Pool card shows no company link
- Modern Rising, Inc.: in HubSpot but its Pool card shows no company link
- DSM BUILDERS INC: in HubSpot but its Pool card shows no company link
- Jporleans: in HubSpot but its Pool card shows no company link
- Aplin Homes: in HubSpot but its Pool card shows no company link
- MATT BALDWIN HOMES LLC: in HubSpot but its Pool card shows no company link
- Southwyck Homes: in HubSpot but its Pool card shows no company link
- Eagle Point Homes: in HubSpot but its Pool card shows no company link
- New Tradition Homes: in HubSpot but its Pool card shows no company link
- OCTAVE BUILT MAJORS ROAD LLC: in HubSpot but its Pool card shows no company link
- BROOKSTONE HOMES: in HubSpot but its Pool card shows no company link
- ROYAL OAKS HOMES, LLC: in HubSpot but its Pool card shows no company link
- Monte Hewett Homes: in HubSpot but its Pool card shows no company link
- Kerley Family Homes: in HubSpot but its Pool card shows no company link
- O'Dwyer Homes: in HubSpot but its Pool card shows no company link
- DAVIS BUILDERS INC: in HubSpot but its Pool card shows no company link
- Jim Chapman Communities: in HubSpot but its Pool card shows no company link
- Paran Homes: in HubSpot but its Pool card shows no company link
- SR Homes: in HubSpot but its Pool card shows no company link
- Saussy Burbank Homes Gc Llc: in HubSpot but its Pool card shows no company link
- DALTON BUILDING GROUP, LLC: in HubSpot but its Pool card shows no company link
- S S HOMES: in HubSpot but its Pool card shows no company link
- Veranda Homes: in HubSpot but its Pool card shows no company link
- Caldwell Homes (Caldwell Companies): in HubSpot but its Pool card shows no company link
- Shenandoah Homes: in HubSpot but its Pool card shows no company link
- Empire  Homes: in HubSpot but its Pool card shows no company link
- Starter Homes of Texas: in HubSpot but its Pool card shows no company link
- ExperienceOne Homes: in HubSpot but its Pool card shows no company link
- Pelican Builders: in HubSpot but its Pool card shows no company link
- Blue Heel Homes: in HubSpot but its Pool card shows no company link
- Harrisburg Homes: in HubSpot but its Pool card shows no company link
- Princeton Classic Homes: in HubSpot but its Pool card shows no company link
- Signature Home Builders: in HubSpot but its Pool card shows no company link
- Vista Homes: in HubSpot but its Pool card shows no company link
- Olympia & Wright Homes: in HubSpot but its Pool card shows no company link
- Richmond American Homes: in HubSpot but its Pool card shows no company link
- HEARTHSTONE LUXURY HOMES LLC: in HubSpot but its Pool card shows no company link
- DARRYL D EVANS INC: in HubSpot but its Pool card shows no company link
- On Top Building Company LLC: in HubSpot but its Pool card shows no company link
- Legacy Building Co., Llc: in HubSpot but its Pool card shows no company link
- Thayer Homes: in HubSpot but its Pool card shows no company link
- Grandfather Homes: in HubSpot but its Pool card shows no company link
- Corinth Residential: in HubSpot but its Pool card shows no company link
- K HOVANANIAN HOUSTON II LLC: in HubSpot but its Pool card shows no company link
- Prosperity Builders: in HubSpot but its Pool card shows no company link
- ENTERRA HOMES: in HubSpot but its Pool card shows no company link
- Greenwood Homes: in HubSpot but its Pool card shows no company link
- BLISS HOMES LLC: in HubSpot but its Pool card shows no company link
- cmh homes: in HubSpot but its Pool card shows no company link
- Elm Street Builders, Llc: in HubSpot but its Pool card shows no company link
- Debo Homes: in HubSpot but its Pool card shows no company link
- Speight Built, Llc: in HubSpot but its Pool card shows no company link
- Frontier Custom Builders: in HubSpot but its Pool card shows no company link
- RIVERBROOKE CUSTOM HOMES: in HubSpot but its Pool card shows no company link
- Jesselton Builder: in HubSpot but its Pool card shows no company link
- WAGONER HOMES INC: in HubSpot but its Pool card shows no company link
- Weaver Homes: in HubSpot but its Pool card shows no company link
- Red Door Homes Of Central Carolina, Inc.: in HubSpot but its Pool card shows no company link
- fairview builders: in HubSpot but its Pool card shows no company link
- Ash Creek Homes: in HubSpot but its Pool card shows no company link
- Alan Simonini Homes: in HubSpot but its Pool card shows no company link
- Deluxeton Homes: in HubSpot but its Pool card shows no company link
- ROYALTY HOMES INC: in HubSpot but its Pool card shows no company link
- SHAIL CONSTRUCTION LLC: in HubSpot but its Pool card shows no company link
- Herzog Homes: in HubSpot but its Pool card shows no company link
- Paramount Homes: in HubSpot but its Pool card shows no company link
- Design Tech Homes: in HubSpot but its Pool card shows no company link
- roma homes: in HubSpot but its Pool card shows no company link
- Blue Heron Homes: in HubSpot but its Pool card shows no company link
- SKYLINE HOME BUILDERS LLC: in HubSpot but its Pool card shows no company link
- Image Custom Homes: in HubSpot but its Pool card shows no company link
- Tilson homes: in HubSpot but its Pool card shows no company link
- Victory Builders LLC: in HubSpot but its Pool card shows no company link
- Carolina Elite Builders: in HubSpot but its Pool card shows no company link
- ZENITH HOMES: in HubSpot but its Pool card shows no company link
- INDUS OAK HOMES LLC: in HubSpot but its Pool card shows no company link
- NOVA CASA HOMES LLC: in HubSpot but its Pool card shows no company link
- AG Custom Homes LLC: in HubSpot but its Pool card shows no company link
- REGENCY HOMES INC: in HubSpot but its Pool card shows no company link
- Cimarron Homes: in HubSpot but its Pool card shows no company link
- GRAY WOLF HOMES: in HubSpot but its Pool card shows no company link
- WATERMARK HOMES INC: in HubSpot but its Pool card shows no company link
- Traton Homes: in HubSpot but its Pool card shows no company link
- Mendoza Home Builders: in HubSpot but its Pool card shows no company link
- Williams Homes: in HubSpot but its Pool card shows no company link
- Kickerillo Companies: in HubSpot but its Pool card shows no company link
- Royal Texan Homes LLC: in HubSpot but its Pool card shows no company link
- Hornet Homes: in HubSpot but its Pool card shows no company link
- TMD RESIDENTIAL PROPERTIES LLC: in HubSpot but its Pool card shows no company link
- Caledonia Builders, LLC: in HubSpot but its Pool card shows no company link
- JEFF PAUL CUSTOM HOMES LLC: in HubSpot but its Pool card shows no company link
- Slate building Group: in HubSpot but its Pool card shows no company link
- Remington Homes: in HubSpot but its Pool card shows no company link
- Skyline Home Builders: in HubSpot but its Pool card shows no company link
- ALTA VISTA HOMES: in HubSpot but its Pool card shows no company link
- ARRIVE HOMES: in HubSpot but its Pool card shows no company link
- Sinacori Builders: in HubSpot but its Pool card shows no company link
- Enterra Homes: in HubSpot but its Pool card shows no company link
- TRI POINT HOMES TEXAS INC: in HubSpot but its Pool card shows no company link
- Bishard Homes: in HubSpot but its Pool card shows no company link
- AV Homes: in HubSpot but its Pool card shows no company link
- ENVISION HOMES, LLC: in HubSpot but its Pool card shows no company link
- Gray Wolf Homes: in HubSpot but its Pool card shows no company link
- VALUEBUILD HOMES: in HubSpot but its Pool card shows no company link
- Oracle City Homes: in HubSpot but its Pool card shows no company link
- Element Homes: in HubSpot but its Pool card shows no company link
- Alfran Consulting LLC: in HubSpot but its Pool card shows no company link
- GARAN BUILDERS INC: in HubSpot but its Pool card shows no company link
- America's Home Place Inc.: in HubSpot but its Pool card shows no company link
- Group Three Builders: in HubSpot but its Pool card shows no company link
- A. Sydes Construction: in HubSpot but its Pool card shows no company link
- J. Hunter Homes: in HubSpot but its Pool card shows no company link
- HHHunt Homes: in HubSpot but its Pool card shows no company link
- Level Homes: in HubSpot but its Pool card shows no company link
- Prominence Homes: in HubSpot but its Pool card shows no company link
- MONDEL HOMES INC: in HubSpot but its Pool card shows no company link
- Jordan's Construction: in HubSpot but its Pool card shows no company link
- DISAMA CONSTRUCTION & DEVELOPMENT LLC: in HubSpot but its Pool card shows no company link
- BUILT RIGHT HOMES: in HubSpot but its Pool card shows no company link
- NOVAK BROTHERS LLC: in HubSpot but its Pool card shows no company link
- Beacon Builders: in HubSpot but its Pool card shows no company link
- JIM GENTRY BUILDER LLC: in HubSpot but its Pool card shows no company link
- Jeff Lindsey Communities: in HubSpot but its Pool card shows no company link
- WADE JURNEY HOMES INC: in HubSpot but its Pool card shows no company link
- COMFORT HOMES: in HubSpot but its Pool card shows no company link
- URBAN LOFTS TOWNHOMES XIX INC: in HubSpot but its Pool card shows no company link
- COMMUNITY DEVELOPMENT GROUP INC: in HubSpot but its Pool card shows no company link
- Cole Klein Builders LLC: in HubSpot but its Pool card shows no company link
- LONG LAKES LTD: in HubSpot but its Pool card shows no company link
- LEGION CUSTOM HOMES LLC: in HubSpot but its Pool card shows no company link
- D R HOTON TEXAS LTD: in HubSpot but its Pool card shows no company link
- Sierra Classic Homes: in HubSpot but its Pool card shows no company link
- Glenwood Homes: in HubSpot but its Pool card shows no company link
- PRIDE HOMES INC: in HubSpot but its Pool card shows no company link
- WES PEOPLES HOMES LLC: in HubSpot but its Pool card shows no company link
- Forino: in HubSpot but its Pool card shows no company link
- GRAND VIEW BUILDERS: in HubSpot but its Pool card shows no company link
- Gateway Homes: in HubSpot but its Pool card shows no company link
- First Texas Homes: in HubSpot but its Pool card shows no company link
- Wade jurney Homes: in HubSpot but its Pool card shows no company link
- BILL CLARK HOMES: in HubSpot but its Pool card shows no company link
- Faircloth Homes: in HubSpot but its Pool card shows no company link
- STAFFORD CUSTOM HOMES: in HubSpot but its Pool card shows no company link
- C/O The Sterling Group: in HubSpot but its Pool card shows no company link
- UnionMain Homes: in HubSpot but its Pool card shows no company link
- LANDMARK CUSTOM HOMES LLC: in HubSpot but its Pool card shows no company link
- LAMCO CUSTOM BUILDERS LLC: in HubSpot but its Pool card shows no company link
- CUMBERLAND HOMES INC: in HubSpot but its Pool card shows no company link
- CMC Homes: in HubSpot but its Pool card shows no company link
- CLEAR CONSTRUCTION GROUP LLC: in HubSpot but its Pool card shows no company link

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, touches).

- BLOCKS: standards: 3 new finding(s), e.g. event order: rough for TRIPLE A HOMES INC on 2026-12-16 with none of ['released', 'placed', 'qualified', 'attached', 'triage'] before it
- BLOCKS: one_row: 1 new finding(s), e.g. Pinnacle Homes USA and PINNACLE HOMES USA are one builder (B18ca9524) but two rows on the Pool
- BLOCKS: card_link: 1 new finding(s), e.g. mike: WEAVER HOMES links HubSpot 56012774916 (PA); its NC record is 61859839855
