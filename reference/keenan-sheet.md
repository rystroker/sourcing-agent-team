# Keenan's sheet: "builders and projects for Ellington"

Google Sheet id `1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o`. Snapshot as of **24 Nov 2026**.
Three tabs: `Projects & land` (2,929 rows x 23 cols), `Builders` (1,493 rows x 26 cols), `Definitions`.
Read with the Sheets connector `get_values`, e.g. range `'Projects & land'!A1:W3000`.

## Where it comes from
County public records (parcels, recorded plats, deeds, building permits and completions)
for the counties loaded, plus recorded mortgages and deeds from Elementix.
Counties covered: Charlotte (10), Houston (5), Raleigh area (9), Austin (Williamson only),
Atlanta (Forsyth only). DFW and Tampa are not loaded.

Known gaps: the sheet itself has no mortgage data for Wake County (Elementix does; Wake is loan-screened since 2026-12-22). Some counties publish few or no
building permits (Chatham, Franklin, York, Union), so stage there is read from sales.

## Projects & land tab (columns A..W, in order)

| Column | Meaning |
|---|---|
| type | `Project (subdivided)`: lots recorded on a plat. `Project (plan filed)`: plan with lot count filed/approved, no plat yet. `Builder land (not subdivided)`: parcel with no lots yet. |
| metro | Metro area (Houston, Charlotte, Raleigh, Austin, Atlanta). |
| county | County. |
| project | Development name (plat/subdivision/plan name; for land, subdivision, else address, else parcel number). |
| builder | Home builder under its parent brand. Matches `Builders.builder`. |
| builder_entity | Company name on the records (often a project LLC). The Elementix / skip-trace key. |
| stage | See stage values. |
| entered_stage_on | Date the project entered its current stage. The dated county record behind the stage. |
| months_in_stage | Months from entered_stage_on to 24 Nov 2026. |
| acres | Project or parcel acres. |
| lots | Lots the builder has in the project. Blank for land. |
| homes_permitted | Lots with a building permit. |
| homes_sold | Lots where the builder has sold the finished home to its first buyer (the sheet's own wording; not a lot sold to another builder). |
| style | subdivision / infill / infill_area. |
| site_code | Permanent site id `S-<county FIPS>-<n>`; plan rows `P-...`. Several projects can share one. |
| parcel_apn | County parcel number (land rows only). |
| address | Street address, blank where unaddressed. |
| lat, lon | Centre of site / parcel. |
| land_use | County land-use code (land rows only). |
| tract_of_site | If parent tract of an existing site, that site's code (land rows). |
| note | Caveats, e.g. `no permits on record; stage from sales`, `entered = latest deed on the parcel`. |
| builder_projects_in_list | Count of this builder's projects on the tab. |

### Stage values and what `entered_stage_on` means

| stage | Meaning | entered_stage_on |
|---|---|---|
| Land, not yet subdivided | Builder owns a 2.5–50 acre parcel, no lots yet. | Latest deed on the parcel. |
| Lots planned or platted, no homes started | Plan filed/approved or plat recorded; no permit or sale yet. Paper and finished lots are not told apart. | Plat recording date (else first lot deed). Plan rows: first filing. |
| Building homes | At least one permit or sale, latest within 12 months, under 95% sold. | First permit or sale. |
| Stalled | Permits/sales exist, none in 12–36 months, under 95% sold. | Last permit or sale + 12 months. |
| Sold out | 95%+ lots sold. | Sale that reached 95%. |
| Built out (inactive 3+ yrs) | No permit/sale in 3+ years, under 95% recorded sold. | Last permit or sale. |

Mapping to the spec: **finished lots / "plat recorded"** = `type = Project (subdivided)` and
`stage = Lots planned or platted, no homes started`. **Land development / "plan filed"** =
`type = Project (plan filed)` (any stage; normally the same stage value). Builder land rows are
"other good fits" at best and never first priority.

## Builders tab (columns A..Z)

builder, metros, builder_type (national/regional/local/unresolved; label only, never used to rank),
counties, projects_10_75, active_10_75, projects_land, projects_lots_planned_platted,
projects_building, projects_stalled, projects_sold_out, projects_built_out_inactive, homes_land,
homes_lots_planned_platted, homes_building, homes_stalled, homes_inventory_total, pct_land,
pct_lots_planned_platted, pct_building, pct_stalled, projects_all, lots_all, first_year, last_year,
**excluded**.

`excluded` blank = in the buy box. Otherwise the reason, one of:
- `very large: 5,000+ new lots since 2016`
- `large, little project debt: balance sheet or corporate lines`
- `company of <brand> (name match; not rolled up in the data)`
- `belongs to <parent>, a <kind> (parent research)`

Any non-blank `excluded` value drops the builder. No exceptions.

## What the sheet's Definitions tab already says (read it before asking Keenan for anything)
- **Known gaps:** the sheet has no mortgage data for Wake County (Elementix does; Wake is loan-screened since 2026-12-22). Some counties publish few or no building permits (Chatham, Franklin, York, Union named),
  so stage there is read from sales; 506 rows carry the note `no permits on record; stage from sales`.
- **Builder land** is parcels of 2.5 to 50 acres owned by a home builder, with no building and not subdivided. Common areas, HOA, exempt,
  commercial and condo land uses are already left out.
- **Dates:** platted rows use the plat recording date, else the first lot deed. Plan rows use the first filing. Land uses the latest deed on the
  parcel, "usually when the builder bought it".
- **Home builder** excludes land developers, land banks, build-to-rent owners and nonprofits. The size band on the sheet is 10 to 75 lots.
- The Builders tab estimates homes on land at 4 homes per acre (`homes_land`).

## Gaps the agents must work around
- `entered_stage_on` on Building-homes rows is the first permit or sale, so "days since the
  plat" cannot be computed for those rows from the sheet; a plat date column per site would
  allow it. Ryan asked Keenan (2026-11-27) to split "Bonding / platting lots" into a bond date
  and a plat date; when the sheet changes, update this file and the `substage` parse.
- Elementix `bounds` boxes miss loans recorded without coordinates (common for tract and lot
  loans); the street-name fallback in the three-part screen catches some of them.
- Only 13 plan-filed rows exist in Houston + Charlotte; any plan sub-stage rule is judged on
  single-digit rows until a filings feed exists.
- Excluded builders are already stripped from the Projects tab (seen 2026-11-27), so the
  `excluded` join is a safety net, not the filter. Nine project builders have no Builders
  row; they are kept and flagged "not on Builders tab".
- No per-project loan column. Prioritization screens each candidate project through
  Elementix (search the `builder_entity`, check mortgages recorded against that entity or
  the parcel) and drops financed projects. Wake County is screened through Elementix like every county (Ryan, 2026-12-22).
- No daily filings feed. "New filing" = a row not present at the previous run.
