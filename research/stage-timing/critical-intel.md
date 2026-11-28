# Critical intel the data cannot give (ranked by return on effort, 2026-11-27)

What the v1 and v2 audits could not measure, who can supply it, what it costs, and the decision
each item unlocks. Ranked by return on effort: the top items are conversations or single
columns; the bottom items are engineering.

| Rank | Intel | Owner | Effort | Unlocks | Status after v2 |
|---|---|---|---|---|---|
| 1 | **Capital product spec**: loan size band, product types (AD&C, A&C, construction line, lot loans), term, spec cap, minimum builder volume, 10-70 vs 10-75 lots | Ryan / Gavin, 15 minutes | trivial | a "fundable" gate; whether per-lot private borrowers are prospects (the artifacts say yes); which stage matches which product | not in any artifact (`artifacts-v2.md`); closest is $3-25M, 5-75 homes, asserted |
| 2 | **Plat recording dates for the 87 undated plats** (Houston + Charlotte, 10-70 band) | Keenan, from the plat index | low | recency for 69% of filing-stage rows; today they sit in "unverified stage" | open; 7x the rows the sub-stage question touches |
| 3 | **Legal / borrowing entity names** for builders whose record name has no Elementix entity: Robuck Homes (is the Harris County plat owner really Robuck Homes Inc of NC?), City Choice Homes (project LPs under shared principals), Stoneworks, Loomis, plus the full list from the screen | Ron (HubSpot, SOS) and Keenan (plat owner line) | low | the loan screen for the Houston plan rows; rank 1 today is "unsure" | partly: City Choice LP pattern found; Robuck and Stoneworks unresolved (`elementix-v2.md`) |
| 4 | **Plan party per plan-filed row** (builder-developer or developer) and the tract owner | Keenan, from the plan document, 12 rows | low | who needs the A&D money; whether a plan row is a builder lead at all | open; not derivable |
| 5 | **Houston sub-stage definitions**: which Harris County event marks "site work permitted" and "bonding / platting"; whether infrastructure is MUD-reimbursed; bond date and plat date as separate columns | Keenan, 30 minutes (split already requested by Ryan) | low | whether Charlotte timing transfers; separate bonding and platting scores | open |
| 6 | **Stage at first touch and a true first-touch timestamp on deals**, plus a required Lost reason | Ron adds three HubSpot properties; reps fill them | low per week | the call window from our own book (engaged-to-funded is ~300 d on n 15 + 9 today, back-filled); decision 3 (bonding 1.0) | open; no property exists (`hubspot-cycle.md`) |
| 7 | **Rep outcome labels on Call List rows** (had a lender / needed capital / dead / wrong person), 20 rows a week into `evals/call-list-labels.csv` | reps, Ryan | low, needs discipline | the only way the scores get calibrated; eval score before/after for every rule change | 0 of 40 labelled |
| 8 | **Our own funded deals**: project stage at first touch and at close, days between, for the 31 funded deals | Ryan / Gavin from deal files | low, 31 deals | ground truth for which stage converts | open |
| 9 | **Per-project loan column** (lender, date, amount, kind) on Keenan's sheet | Keenan + Elementix export | medium | replaces the three-part screen; removes "unsure" rows | open (CLAUDE.md open item) |
| 10 | **Maturity dates on recorded loans** populated for Texas | Elementix field test (one call) | low to test | maturity-window lead list (notes run 11-13 months; 29% refinance at maturity) | field documented, untested |
| 11 | **Planning-case feed** with filing, approval and plat dates (Charlotte land-development cases; Houston Planning Commission plat applications) | engineering | high | plan-to-plat conversion and durations (the entitlement kill rate); a real "new filing" feed | open |
| 12 | **Builder-loan dates for Mecklenburg plats** (the 64 MB Mortgage Docs PDFs or an Elementix export keyed to the Journey Map) | Keenan's loan workstream | medium | a loan survival curve instead of the permit proxy | skipped at Ryan's direction |

What the ranking rests on: items 1 to 5 are each under an hour of someone's time and each
changes a rule or a rank today; 6 to 8 are the calibration loop and pay back every week after;
9 to 12 are data builds.
