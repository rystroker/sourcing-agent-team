# Master Leads columns: overlaps and the optimized set (analysis only, no build)

Ryan, 2026-12-23: "Assume the Master Leads Table now has those extra 20 columns. Have the Builder Prioritization and
Processing agent, and the GTM Strategist and the Data Engineer determine if any of those columns overlap and can or should
be optimized." His rule: "The Master Lead File is the source of truth for all fields shown in tabs 3 & 4."

Inputs:
- the existing 39 columns of `data/master-leads/leads.csv` (`scripts/master_leads.py` COLS; 978 leads on 12-23);
- the columns proposed by `research/tab34-audit/summary.md`: about 20 named groups, 31 columns when each is counted;
- the timing record already approved (`design-timing.md`).

Panel:
- **this agent:** owner of the gate and check results;
- **GTM Strategist:** what tabs 3 and 4 must show reps and Ryan;
- **data engineer:** one writer per column, the right grain.

## Before → after

| | Columns |
|---|---|
| Existing Master Leads | 39 (31 lead fields + 8 Keenan contact fields, D-083) |
| Proposed additions (each counted) | 31 |
| **Before** (39 + 31) | **70** |
| Existing columns merged or moved out | −5 (`market_stage`, `stage_on_source`, `loan_source`, `elementix`, `web`) |
| Proposed: added to the lead table | +11 |
| Proposed: derived when a page is built (no column) | 9 |
| Proposed: kept per builder in `data/registry/` | 6 |
| Proposed: in a loan-check table, one row per check | 5 |
| **After: Master Leads (lead-level)** | **45** (39 − 5 + 11) |
| **After: plus a loan-check table and builder fields in the registry** | 6 builder-level + a loan table of 10 columns |

## 1. Overlaps found

| Proposed | Overlaps with | Finding |
|---|---|---|
| `latest_step`, `latest_step_date` | existing `stage`, `filed`; `market_stage`; `stage_on_source` | Four columns already describe the stage. `market_stage` equals `stage` except where the gate re-staged; `stage_on_source` is the raw label. The step the gate timed from belongs to the timing record |
| `date_is_est`, `est_basis` | the approved timing record (`step_basis`, `basis`) | Same facts. One record, written by the Timely gate |
| `call_window_group`, `window_verdict`, `window_opens`, `window_closes` | the timing record (`step`, `step_on`, `need_on`, `days`) | All four are computed from the step date plus the rules medians: derive, don't store |
| `loan_decision`, `loan_confidence`, `loan_found`, `loan_meaning`, `loan_settle`, lenders / `mortgage_detail`, loan check detail | existing `loan_check`, `loan_note`, `loan_source`, `loan_checked_on`, `elementix` | One check can find several loans. Detail is per check, not per lead: it goes to a loan-check table keyed by lead id |
| "Entity match" | `loan_check` values | A value, not a column: add ENTITY MATCH to `loan_check`'s allowed values |
| `hubspot_owner`, `hubspot_name` | existing `hubspot_company_id`; `data/registry/hubspot-lookup.csv` (owner_id, company_name) | These describe the company, so they are builder-level and already in the registry. Join on `hubspot_company_id` |
| HubSpot contact ids, `has_phone`, `has_email` | the 8 Keenan contact columns; HubSpot | Contacts belong to the company. The lead keeps its one primary contact (the Lead's association) and a quality grade (CLAUDE.md: verified / likely / unverified); `has_phone` / `has_email` come from the grade |
| `web_flag`, `web_url` | existing `web` (filled per builder) | The web check is per builder (`data/registry/web-lookups.csv`). Move it there and join |
| `entity_flag`, `homebuilder_flag` | existing `furthest_gate`, `status`, `held_reason`, `held_detail` | A held gate is already in `held_reason`; a pass with a FLAG is not stored anywhere. One `flags` column holds every flagged pass |
| `builder_display`, `builder_notes`, funding intel (builder lenders) | `builder`, `builder_id`; registry `builders.csv` (name, aliases) | Builder-level: registry |
| `state`, `area` | `market`, `county` | Derived (`facts.state_of`, metro and county) |
| `homes_permitted`, `homes_sold` | none in Master Leads (they are in Market Data) | Keep: lead-level facts from Keenan's feed |

Also among the existing columns: `furthest_gate` and `status` say the same thing two ways ("Timely · held" / "Held: 1
Timely"). The page can build `status` from `furthest_gate`, `held_reason` and `rep`. Keep both until tabs 3 and 4 read
Master Leads, then retire `status` (a view label).

## 2. The optimized set

| Proposed column(s) | Action | Where |
|---|---|---|
| `latest_step`, `latest_step_date`, `date_is_est`, `est_basis` | **merge** into the timing record | lead table: `timing_step`, `timing_step_on`, `timing_basis` (recorded / est. + basis), `need_on`, `kind` (+5) |
| `call_window_group`, `window_verdict`, `window_opens`, `window_closes` | **derive** from the timing record and the rules medians | view (4) |
| `state`, `area` | **derive** from market and county | view (2) |
| `has_phone`, `has_email` | **derive** from `contact_quality` | view (2) |
| `homebuilder_flag` + `entity_flag` | **merge** into one `flags` column | lead table (+1) |
| HubSpot contact ids | keep the primary one | lead table `hubspot_contact_id` (+1), plus `contact_quality` (+1) |
| `homes_permitted`, `homes_sold` | **add** | lead table (+2) |
| loan detail: `loan_decision`, `loan_confidence`, found / meaning / settle, lenders / `mortgage_detail` | **move** to a loan-check table (one row per check) | `data/master-leads/loan-checks.csv` (5 proposed columns + key, lead_id, checked_on, source, note) |
| loan check link | **add** | lead table `loan_record_id` (+1) |
| `hubspot_owner`, `hubspot_name`, `web_url`, `web_flag`, `builder_display`, `builder_notes`, funding intel | **move** to builder level | `data/registry/` (6 builder fields: 4 already there; new: `builder_notes`, funding intel derived from the loan-check table) |
| "Entity match" | **value** | `loan_check` allowed values |
| existing `market_stage`, `stage_on_source` | **merge**: `stage` stays the source fact | dropped |
| existing `loan_source`, `elementix` | **move** to the loan-check table (`source`, `note`) | dropped from the lead table |
| existing `web` | **move** to builder level | dropped from the lead table |

Lead table adds (11): `timing_step`, `timing_step_on`, `timing_basis`, `need_on`, `kind`, `flags`, `hubspot_contact_id`,
`contact_quality`, `homes_permitted`, `homes_sold`, `loan_record_id`.

## 3. Each kept column: definition, its one writer, readers, grain

Readers: tab 3 = Allocation (`allocation.html`); tab 4 = Call Sheets (`make_launch_sheets.py`, `brief_facts.py`).

| Column | Definition | One writer | Readers | Grain |
|---|---|---|---|---|
| `stage`, `filed` | the stage and its date as Keenan's feed records them | `master_leads.py` from Market Data | tabs 3, 4 | lead |
| `timing_step`, `timing_step_on`, `timing_basis`, `need_on`, `kind` | the dated step the Timely gate timed from, recorded or est. with basis, the financing need date, Construction / Development | Timely gate (`gates.py` via `facts.financing_need`), copied by `master_leads.py` | Radar, tabs 3, 4, trace | lead |
| `furthest_gate`, `held_reason`, `held_detail` | where the lead stopped and why | gate run (`gates.py`) | Radar, tab 3 | lead |
| `flags` | every gate passed with a FLAG ("homebuilder: no website found"; "address: coordinates only") | gate run | tabs 3, 4 | lead |
| `rep` | the rep whose Rough holds the lead | funnel log (`rough.py`) | tabs 3, 4 | lead |
| `loan_check`, `loan_checked_on`, `loan_record_id` | the latest loan-check result code (incl. ENTITY MATCH), its date, its row in the loan table | Elementix loan check (BPP agent → `verify_queue --merge` / `decisions-loan.csv`) | tabs 3, 4 | lead |
| `hubspot_company_id` | the company the lead belongs to | company match (`pull_company_match.py`, registry) | tabs 3, 4 | lead (copied from builder) |
| `hubspot_contact_id`, `contact_quality` | the Lead's primary HubSpot contact; verified / likely / unverified / none | release (processing) read-back / contact check | tabs 3, 4 | lead |
| `homes_permitted`, `homes_sold` | permits and sales on the site, from the county | `master_leads.py` from Market Data | tab 4 | lead |
| `contact_1_*`, `contact_2_*` (8) | Keenan's contacts, kept in git per D-083 (Matt, Keenan, Trevor own it) | `master_leads.py` from Market Data | not shown (HubSpot is shown) | lead |
| loan-check table: `lead_id`, `checked_on`, `decision`, `confidence`, `found`, `meaning`, `settle`, `lenders`, `source`, `note` | one row per loan check | Elementix loan check | tabs 3, 4 (one line), Ryan's drill-down | loan check |
| registry: display name, HubSpot owner and name, web URL and verdict, builder notes, funding intel | per builder | company match; web check; notes by Ryan or reps; funding intel built from the loan table | tabs 3, 4 by join on `builder_id` | builder |

## Panel notes

- **Data engineer.** Grain decides it. Four builder-level and loan-level groups sit in the lead table today or in the
  proposal, so the same builder's owner or web verdict would be copied onto 10 leads and drift. One writer per column
  means the gate writes gate results, the check writes check results, and `master_leads.py` only copies.
- **GTM Strategist.** Tabs 3 and 4 need, per lead:
  - stage and date (est. marked);
  - the Timeline (days and kind);
  - the loan line;
  - contact quality;
  - why it ranks or is held.

  Owner, web and funding intel are builder context: one line from the registry is enough.
- **This agent.** The timing, flags and loan columns are written by the checks this agent owns (D-104), so a page can
  never show a value the gate did not produce (audit RC7).

## Decisions this needs

None of Ryan's (structure only), with one exception: dropping `status` once tabs 3 and 4 read Master Leads changes a
column Ryan may read. That is flagged for the build.

## Approved design additions (Ryan, 2026-12-23: "add all 6 to the design"; "keep in mind that the GTM Strategist may need certain histories of metrics")

Design only. It builds after fix 1, per the fix plan, each part behind a `fixes` switch, one live per day.

| # | Addition | How it works | Test before go |
|---|---|---|---|
| 1 | **Every write is an event in the changes log** | `data/master-leads/changes.csv` (columns exist: recorded_at, date, lead_id, field, old, new, by, cause) gains `rules` (the rules hash of the run) and `writer` (the script or check, e.g. `gates.py:timely`). Append-only: rows are never edited or deleted | a rebuild that changes 3 fields appends exactly 3 rows; an edit to an old row fails check_run |
| 2 | **"As of" read** | `master_leads.py --as-of <date>` replays the changes log up to that date and rebuilds the table as it stood. Funnel and conversion read for any day, with no stored copies | the rebuild as of 12-23 equals the 12-23 table, field for field |
| 3 | **Daily metrics table** | `data/metrics/daily.csv`, one row per date × metric: Job 1 scores, funnel counts by stage, filing → call sheet days (median and slowest), checks not run, Pool supply count, with the rules version. Each value is stored as computed that day, so a trend stays true after a rule changes. Written once a day by the morning run; a re-run that day replaces only that day's rows | the 12-23 row equals `job1-baseline-2026-12-23.json`; a planted rules change does not alter yesterday's stored values |
| 4 | **Loan checks in their own append-only table** | `data/master-leads/loan-checks.csv`: one row per check (loan_record_id, lead_id, checked_on, source, result, kind, lender, confidence, still_open, lots_financed, note). The lead row holds `loan_check`, `loan_checked_on` and `loan_record_id` of the latest check. Serves D-032 use (c), learning: loan dates and kinds kept to calibrate the call window | two checks on one lead give two rows; the lead row points at the newer one |
| 5 | **Column-ownership map** | `schemas/master_leads.schema.json` gains `owner` per column (its one writer, e.g. `timing_*` → `gates.py:timely`; `loan_*` → the loan check; `rep` → `rough.py`). check_run "ml_owner" fails the build when a changes-log row for a column names another writer | a planted write to `timing_step` by `master_leads.py` alone fails the check |
| 6 | **Builder-level and loan fields are joined when a page is built, never copied** | pages join the registry (by `builder_id`) and the loan table (by `loan_record_id`). No builder or loan detail field exists on a lead row | a page build with the registry and loan table present shows the same values as today's sources; grep shows no builder field in `leads.csv` |

**For Ryan later:** retire `status`. It repeats `furthest_gate` ("Held: 1 Timely" vs "Timely · held"); a page can build it
from `furthest_gate`, `held_reason` and `rep`. Ask once tabs 3 and 4 read Master Leads.
