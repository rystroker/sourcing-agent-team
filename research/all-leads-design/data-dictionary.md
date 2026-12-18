# All Leads: data dictionary (proposal, 2026-12-18)

One row = one lead on the Project Ledger (`data/events/funnel.csv`, D-067). Blank is never shown: "not on record" / "not run" (ground rule 4).

## Row columns

| Column | Means | Values | Source |
|---|---|---|---|
| Builder | who builds the project | name on Keenan's sheet or the lead tab | ledger lead (builder, builder_id) |
| Project | the project = site code + builder | name | ledger lead; Keenan's sheet |
| Market | metro | Houston, Charlotte, Raleigh, Austin, Atlanta… | Signal Explorer file (metro) |
| Lots | home lots on the plan or plat | number · "not on record" | Keenan's sheet / plat |
| Stage | where the land is | Land · Plan filed · Plan approved · Plat in review · Plat recorded · Building · Stalled · Sold/built out | Keenan's stage + plat date, mapped (design §3) |
| Filed | date the project reached its stage | date · "date (est.)" · "not on record" | Keenan's sheet; est. = first filing + county median |
| Furthest gate | last step reached + result | Company named · Address · Timely · Homebuilder · Project · Not financed · Owns the land · Contact on file · Paid lookup · Your approval · HubSpot · Pool · Rep (name); each "· held / flagged / waiting" | ledger gate path (gates.json) |
| Status | where it stands today | Held: <gate> · Waiting on data · Ready for your approval · Needs contact · Needs HubSpot · In the Pool · With <rep> now · With a rep before (<rep>) | `ledger_view.lead_status` |

Every column sorts. Default: Filed, newest first; est. by its estimate; "not on record" last (Ryan, 2026-12-18).

## Record fields (open under the row; each line = fact · source · date)

| Group | Fields | Source |
|---|---|---|
| Where it stands | status, next step + who, the one fix that moves it | ledger, gates.json |
| Gate path | each gate: ✓ pass / ⚑ flag / ✕ held / ○ not run + why | gates.json |
| Project | site code, stage + date (est. basis), lots, acres, plat review / bond / plat recorded / first lot deed dates, land use | Keenan's sheet snapshot |
| Builder | entity, homebuilder evidence (homes sold, lots bought), website, other qualifying projects, Call List rank | Elementix results, web-lookups.csv, master-ranking |
| Land / parcel | address or "coordinates only", APN, parcel owner + since, tie to builder | Elementix parcel, data/verify/facts.csv |
| Financing intel | loan check (CLEAR / UNCLEAR / LOAN IN PLACE / LOAN INTEL / not run), lender, kind, date, p_financed | decisions-loan.csv, loan-out (D-032: never ranks, never an opener) |
| Contact readiness | on file (HubSpot) · lookup found · lookup found no one · none; confidence; HubSpot company id | HubSpot pull, unlock log. **No phone or email** |
| Rep & HubSpot | rep, allocated on, rep status, Quick check answers | HubSpot, engage_checks |
| Research history | each Elementix / web / loan run: date, asked, found | research files |
| Ledger history | every event: date, step change, actor, rules hash | funnel.csv |
| Provenance | Source (Radar · Projects & land · Call List · Radar + Call List), lead ids | Signal Explorer file |

## Filters

Status group · Furthest gate · Stage · Market · Source · Intel (loan / Elementix / web / rep check / none) · search.

## Ties to the ledger

Header: "N leads = Project Ledger N · as of <time> · rules <hash>". check_run `views_agree` compares each Status group with the ledger; a mismatch shows a red line on the tab (D-067: warns, never blocks).
