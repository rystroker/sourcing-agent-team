# Worker output checks, 2026-12-20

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
| One build: published apps match a fresh build | pass | 0 |
| Leads: one file; views agree; no failed gate in the Pool | pass | 0 |
| Leads: every lead has its website fact | pass | 0 |
| Contacts: no tracked file holds a phone or email (lib/pii.py); values live in HubSpot | FAIL | 1 |
| Releases: no Release press left waiting past a run | pass | 0 |
| Contacts: every lookup is in the tracked contact ledger | pass | 0 |
| Standards: events use the lifecycle's stages; field ownership current | FAIL | 94 |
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
| Ledger views: every view's totals equal the Project Ledger's (D-067) | FAIL | 5 |

## Priority dates: every Priority project dated

- Priority project with no date: Giddens Homes · Scofield Farms Phase 2 (group 1)
- Priority project with no date: Evans Coghill Homes · The Childers Subdivision (group 1)

## Contacts: no tracked file holds a phone or email (lib/pii.py); values live in HubSpot

- runs/2026-12-20/raw/my-projects/companies.json: 56 contact value(s), first on line 1 (phone); keep a HubSpot id or a status, or use a fictional fixture (555-01xx, name@x.test)

## Standards: events use the lifecycle's stages; field ownership current

- event qualified:pl:land:26-0084r|HAT GROUP LLC:2026-12-20:e60f9e825: builder_id='n:hat group' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:26-0084r|HAT GROUP LLC:2026-12-20:e60f9e825: project_id='n:hat group|pl:land:26-0084r|HAT GROUP L' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:26-0093r|RPM XCONSTRUCTION LLC:2026-12-20:e60f9e825: builder_id='n:rpm xconstruction' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:26-0093r|RPM XCONSTRUCTION LLC:2026-12-20:e60f9e825: project_id='n:rpm xconstruction|pl:land:26-0093r|RPM' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:aero-country-east|HAT GROUP LLC:2026-12-20:e60f9e825: builder_id='n:hat group' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:aero-country-east|HAT GROUP LLC:2026-12-20:e60f9e825: project_id='n:hat group|pl:land:aero-country-east|HA' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:aero-country-east-addition-phases-4-5-mckinney|HAT GROUP LLC:2026-12-20:e7275e257: builder_id='n:hat group' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:aero-country-east-addition-phases-4-5-mckinney|HAT GROUP LLC:2026-12-20:e7275e257: project_id='n:hat group|pl:land:aero-country-east-ad' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-03913|Shaddock Homes:2026-12-20:e5fcc0726: builder_id='n:shaddock homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-03913|Shaddock Homes:2026-12-20:e5fcc0726: project_id='n:shaddock homes|S-48085-03913' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04352|William Ryan Homes Texas, Inc.:2026-12-20:ea00b253f: builder_id='n:william ryan homes texas' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04352|William Ryan Homes Texas, Inc.:2026-12-20:ea00b253f: project_id='n:william ryan homes texas|S-48085-04352' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04352|Shaddock Homes:2026-12-20:eb4235703: builder_id='n:shaddock homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04352|Shaddock Homes:2026-12-20:eb4235703: project_id='n:shaddock homes|S-48085-04352' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02624|Grand Homes:2026-12-20:e5fcc0726: builder_id='n:grand homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02624|Grand Homes:2026-12-20:e5fcc0726: project_id='n:grand homes|S-48121-02624' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02624|Shaddock Homes:2026-12-20:e64885ee3: builder_id='n:shaddock homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02624|Shaddock Homes:2026-12-20:e64885ee3: project_id='n:shaddock homes|S-48121-02624' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:hills-of-kingswood-6a|HILLS OF KINGSWOOD 6A LLC:2026-12-20:e7275e257: builder_id='n:hills of kingswood 6a' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:hills-of-kingswood-6a|HILLS OF KINGSWOOD 6A LLC:2026-12-20:e7275e257: project_id='n:hills of kingswood 6a|pl:land:hills-of' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:quail-valley-cottages|TEXAS4 LAND LLC:2026-12-20:e7275e257: builder_id='n:texas4 land' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:quail-valley-cottages|TEXAS4 LAND LLC:2026-12-20:e7275e257: project_id='n:texas4 land|pl:land:quail-valley-cotta' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04353|Grand Homes:2026-12-20:eb4235703: builder_id='n:grand homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04353|Grand Homes:2026-12-20:eb4235703: project_id='n:grand homes|S-48085-04353' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04339|William Ryan Homes Texas, Inc.:2026-12-20:eb4235703: builder_id='n:william ryan homes texas' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-04339|William Ryan Homes Texas, Inc.:2026-12-20:eb4235703: project_id='n:william ryan homes texas|S-48085-04339' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02416|William Ryan Homes Texas, Inc.:2026-12-20:eb4235703: builder_id='n:william ryan homes texas' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02416|William Ryan Homes Texas, Inc.:2026-12-20:eb4235703: project_id='n:william ryan homes texas|S-48121-02416' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02429|Risland Homes:2026-12-20:ea00b253f: builder_id='n:risland homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48121-02429|Risland Homes:2026-12-20:ea00b253f: project_id='n:risland homes|S-48121-02429' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-03712|Cadence Homes:2026-12-20:e5fcc0726: builder_id='n:cadence homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48085-03712|Cadence Homes:2026-12-20:e5fcc0726: project_id='n:cadence homes|S-48085-03712' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:wildridge-phase-8|Dream Finders Homes; Lennar:2026-12-20:e7275e257: builder_id='n:dream finders homes lennar' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:wildridge-phase-8|Dream Finders Homes; Lennar:2026-12-20:e7275e257: project_id='n:dream finders homes lennar|pl:land:wil' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02535|WM SUB CTR LP:2026-12-20:e5fcc0726: builder_id='n:wm sub ctr' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02535|WM SUB CTR LP:2026-12-20:e5fcc0726: project_id='n:wm sub ctr|S-48439-02535' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02666|M25 ON THE RAIL LLC:2026-12-20:e5fcc0726: builder_id='n:m25 on the rail' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02666|M25 ON THE RAIL LLC:2026-12-20:e5fcc0726: project_id='n:m25 on the rail|S-48439-02666' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02419|Riverside Homebuilders:2026-12-20:e64885ee3: builder_id='n:riverside homebuilders' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02419|Riverside Homebuilders:2026-12-20:e64885ee3: project_id='n:riverside homebuilders|S-48439-02419' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02300|Shaddock Homes:2026-12-20:e5fcc0726: builder_id='n:shaddock homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02300|Shaddock Homes:2026-12-20:e5fcc0726: project_id='n:shaddock homes|S-48439-02300' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02300|CND-TAVOLO LLC:2026-12-20:e5fcc0726: builder_id='n:cnd tavolo' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:S-48439-02300|CND-TAVOLO LLC:2026-12-20:e5fcc0726: project_id='n:cnd tavolo|S-48439-02300' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:smokey-hill-estates-ph-1|J Veitch Construction:2026-12-20:e7275e257: builder_id='n:j veitch construction' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:smokey-hill-estates-ph-1|J Veitch Construction:2026-12-20:e7275e257: project_id='n:j veitch construction|pl:land:smokey-h' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:stewart-estates-ph-2|Moody Built Homes:2026-12-20:e7275e257: builder_id='n:moody built homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:stewart-estates-ph-2|Moody Built Homes:2026-12-20:e7275e257: project_id='n:moody built homes|pl:land:stewart-esta' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:rockwell-farms-ph-4|Labb Homes:2026-12-20:ed15d205d: builder_id='n:labb homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:rockwell-farms-ph-4|Labb Homes:2026-12-20:ed15d205d: project_id='n:labb homes|pl:land:rockwell-farms-ph-4' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:senators-ridge-ph-4|Bamford & Co:2026-12-20:ed15d205d: builder_id='n:bamford co' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:senators-ridge-ph-4|Bamford & Co:2026-12-20:ed15d205d: project_id='n:bamford co|pl:land:senators-ridge-ph-4' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:courtyards-at-summit-hill-ph-1|Epcon Communities franchisee (not identified):2026-12-20:e7275e257: builder_id='n:epcon communities franchisee' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:courtyards-at-summit-hill-ph-1|Epcon Communities franchisee (not identified):2026-12-20:e7275e257: project_id='n:epcon communities franchisee|pl:land:c' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:naturewalk-at-seven-hills-unit-3-ph-6b|Artisan Built Communities:2026-12-20:e60f9e825: builder_id='n:artisan built communities' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:naturewalk-at-seven-hills-unit-3-ph-6b|Artisan Built Communities:2026-12-20:e60f9e825: project_id='n:artisan built communities|pl:land:natu' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:cash-s-crossing-ph-1|Direct Residential Communities:2026-12-20:ed15d205d: builder_id='n:direct residential communities' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:cash-s-crossing-ph-1|Direct Residential Communities:2026-12-20:ed15d205d: project_id='n:direct residential communities|pl:land' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:travis-club-ph-3a|Riverbend Homes Group; M & H Custom Homes:2026-12-20:ed15d205d: builder_id='n:riverbend homes group m h custom homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:pl:land:travis-club-ph-3a|Riverbend Homes Group; M & H Custom Homes:2026-12-20:ed15d205d: project_id='n:riverbend homes group m h custom homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04273|Grand Homes:2026-12-20:ef0d575fb: builder_id='n:grand homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04273|Grand Homes:2026-12-20:ef0d575fb: project_id='n:grand homes|S-48085-04273' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02529|William Ryan Homes Texas, Inc.:2026-12-20:e5fcc0726: builder_id='n:william ryan homes texas' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02529|William Ryan Homes Texas, Inc.:2026-12-20:e5fcc0726: project_id='n:william ryan homes texas|S-48121-02529' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04353|Shaddock Homes:2026-12-20:ef0d575fb: builder_id='n:shaddock homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04353|Shaddock Homes:2026-12-20:ef0d575fb: project_id='n:shaddock homes|S-48085-04353' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48257-00772|ASTORIA HOMES:2026-12-20:ef0d575fb: builder_id='n:astoria homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48257-00772|ASTORIA HOMES:2026-12-20:ef0d575fb: project_id='n:astoria homes|S-48257-00772' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-13121-00117|BROCK BUILT HOMES LLC:2026-12-20:ef0d575fb: builder_id='n:brock built homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-13121-00117|BROCK BUILT HOMES LLC:2026-12-20:ef0d575fb: project_id='n:brock built homes|S-13121-00117' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-00897|CARDEL FL HOMES LLC:2026-12-20:e5fcc0726: builder_id='n:cardel fl homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-00897|CARDEL FL HOMES LLC:2026-12-20:e5fcc0726: project_id='n:cardel fl homes|S-12057-00897' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-01017|DOMAIN HOMES INC:2026-12-20:ef0d575fb: builder_id='n:domain homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-01017|DOMAIN HOMES INC:2026-12-20:ef0d575fb: project_id='n:domain homes|S-12057-01017' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|TGC Custom Homes:2026-12-20:ef0d575fb: builder_id='n:tgc custom homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|TGC Custom Homes:2026-12-20:ef0d575fb: project_id='n:tgc custom homes|S-48121-02635' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48251-00704|BILTMORE HOMES:2026-12-20:ef0d575fb: builder_id='n:biltmore homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48251-00704|BILTMORE HOMES:2026-12-20:ef0d575fb: project_id='n:biltmore homes|S-48251-00704' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|Malibu Homes:2026-12-20:e5fcc0726: builder_id='n:malibu homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|Malibu Homes:2026-12-20:e5fcc0726: project_id='n:malibu homes|S-48121-02635' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|Brookson Builders:2026-12-20:e5fcc0726: builder_id='n:brookson builders' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02635|Brookson Builders:2026-12-20:e5fcc0726: project_id='n:brookson builders|S-48121-02635' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-13077-00007|DAVID LINDSEY HOMES INC:2026-12-20:e5fcc0726: builder_id='n:david lindsey homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-13077-00007|DAVID LINDSEY HOMES INC:2026-12-20:e5fcc0726: project_id='n:david lindsey homes|S-13077-00007' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-00890|MARONDA HOMES:2026-12-20:ef0d575fb: builder_id='n:maronda homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-12057-00890|MARONDA HOMES:2026-12-20:ef0d575fb: project_id='n:maronda homes|S-12057-00890' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02529|ROCKWELL TX LLC:2026-12-20:e5fcc0726: builder_id='n:rockwell tx' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48121-02529|ROCKWELL TX LLC:2026-12-20:e5fcc0726: project_id='n:rockwell tx|S-48121-02529' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04308|Sumeer Homes:2026-12-20:ef0d575fb: builder_id='n:sumeer homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48085-04308|Sumeer Homes:2026-12-20:ef0d575fb: project_id='n:sumeer homes|S-48085-04308' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48251-00528|AGC CUSTOM HOMES INC:2026-12-20:e5fcc0726: builder_id='n:agc custom homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48251-00528|AGC CUSTOM HOMES INC:2026-12-20:e5fcc0726: project_id='n:agc custom homes|S-48251-00528' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48439-02105|Historymaker Homes:2026-12-20:e5fcc0726: builder_id='n:historymaker homes' (add it to rules/lifecycle.json or fix the writer)
- event qualified:cl:S-48439-02105|Historymaker Homes:2026-12-20:e5fcc0726: project_id='n:historymaker homes|S-48439-02105' (add it to rules/lifecycle.json or fix the writer)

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
- call-list.csv: lead NL-57BBFD28 (South Creek Construction, Bailey's Forest Ph 1 Map 1) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-22B19152 (Marquis Homes / Snyder Hankins Custom Homes, Averette Reserve Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-1A957E00 (Speight Built, 6812 BRIXLEY CIR RALEIGH 27614) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-D42617C3 (RiverWILD, Country Store Meadows Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-1E1D7BFB (Northway Homes, Blacksmith Simple EC plan) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-755C6957 (Scott Lee Homes, Big Pine 2) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-444F8925 (Cross Custom Homes, FULSHEAR ROSE ESTATES) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-BAAB8970 (Arthur Rutenberg Homes franchise, Ferguson Farms Farmhouse Cluster - Future Lot 9) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-7330A68E (NEW HOME INC, Fish Hawk Ranch- Phase 3, Lots 81-88) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)
- call-list.csv: lead NL-B32E8157 (PINNACLE HOMES USA, Providence Road Subdivision) is on the list without passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)

## Ledger views: every view's totals equal the Project Ledger's (D-067)

- Lead gates: not built from today's ledger (Lead gates page not recorded); run python3 -I scripts/gates_page.py --date 2026-12-20 and publish runs/2026-12-20/lead-gates.html to https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc
- GTM app (GTM gate feedback): stale, built from the ledger as of 2026-12-21T03:26:26Z; the ledger is at 2026-12-21T04:59:42Z. Rebuild and republish it in the same run (scripts/lead_pages.py)
- GTM app (Held view): stale, built from the ledger as of 2026-12-21T03:26:26Z; the ledger is at 2026-12-21T04:59:42Z. Rebuild and republish it in the same run (scripts/lead_pages.py)
- GTM app (Signal Explorer tabs): stale, built from the ledger as of 2026-12-21T03:26:26Z; the ledger is at 2026-12-21T04:59:42Z. Rebuild and republish it in the same run (scripts/lead_pages.py)
- GTM app (Signal Radar): stale, built from the ledger as of 2026-12-21T03:26:26Z; the ledger is at 2026-12-21T04:59:42Z. Rebuild and republish it in the same run (scripts/lead_pages.py)

## Publish gate

Baseline: 2026-12-18 (a build published that day, per the ledger).

Rule: no_regression; flags never block (county, dates, hubspot_link, touches, views_agree).

- BLOCKS: pii_tracked: 1 new finding(s), e.g. runs/2026-12-20/raw/my-projects/companies.json: 56 contact value(s), first on line 1 (phone); keep a HubSpot id or a status, or use a fictional fixture (555-01x
- BLOCKS: standards: 94 new finding(s), e.g. event qualified:pl:land:26-0084r|HAT GROUP LLC:2026-12-20:e60f9e825: builder_id='n:hat group' (add it to rules/lifecycle.json or fix the writer)
- BLOCKS: lead_door: 59 new finding(s), e.g. projects.csv: lead NL-7ADDD948 (Riverway Homes, Estates at Knoll Street replat no 1) is on the list without passing the Signal Radar (not loaded to Allocation b
