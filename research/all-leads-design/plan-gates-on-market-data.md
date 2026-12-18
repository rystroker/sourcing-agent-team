# Plan: the gate run reads the Market Data table (2026-12-18)

Ryan: "the Gate run then shoulndt happen until the leads get tot he market data table, no?" Then: "improve your plan from
the lens of a systems engineer and a data engineer, specializing in real estate data".

```
Market data copy ─► MARKET DATA TABLE ─► Gate run ─► LEAD LEDGER ─► MASTER LEADS TABLE ─► All Leads tab
```

Gate rules do not change. Only what the gates read changes.

## What the first plan missed

| # | Lens | Weakness | Improved plan |
|---|---|---|---|
| 1 | Systems | "Run the gates both ways" with no list of what each gate reads | An input contract first: for each of the 7 gates, every field it reads, where it comes from today, and its Market Data column. Gaps listed before any code |
| 2 | Real estate data | A lead was treated as one record | A lead has a triggering filing (the plan or plat that makes it a lead) and, separately, the site's existing project. Their lot counts and dates are never mixed. This is the cause of "36 lots held on 6 of 6" |
| 3 | Real estate data | One generic "stage date" | Each event keeps its own dated field: plan filed, plan approved, plat in review, plat recorded, first lot deed, first permit. The Timely gate reads the event it is about. Estimates stay labeled |
| 4 | Real estate data | Builders matched by name | Builder, the company on the record (often a project LLC) and the parent brand kept as three fields; one stored builder id; no re-matching by name on each run |
| 5 | Real estate data | Location treated as an address | County + parcel number is the join for loan and parcel checks; lat/long carries its basis; an address carries a quality flag (no house number, not at site) |
| 6 | Real estate data | County gaps hard-coded | County coverage as data: which counties have no mortgage records, no permits, no plat dates. A gate reads "cannot be checked here" from that table |
| 7 | Systems | Rewriting the gate engine's inputs | One adapter that builds today's gate input rows from the Market Data table. The gate code is untouched; one setting switches; one setting switches back |
| 8 | Data | "Show every lead that changes" | Every difference is classed: same result; different and explained by a named field; unexplained. The switch needs zero unexplained |
| 9 | Systems | No record of which data a result used | Each ledger row carries the Market Data build it was judged on, so any result can be replayed |
| 10 | Data | No fixed test set | Ryan's labeled rows in `evals/` are the regression set: their gate results must not change unless a named field explains it |
| 11 | Systems | All gates switched at once | Shadow all 7 together; switch one gate at a time, the most data-dependent first (Timely, Project), each with its own before/after |
| 12 | Systems | Two routes left standing | Last step retires the Signal Explorer file as an input, so one route remains |

## Chunks

| # | Chunk | Done when |
|---|---|---|
| 1 | Input contract for the 7 gates + gap list | Every field a gate reads is mapped or named as a gap |
| 2 | Fill the gaps in the Market Data table: filing vs site record, per-event dates, three builder fields, parcel join, county coverage | Schema and dictionary updated; checks pass |
| 3 | Adapter: gate input rows from the Market Data table | Same row shape as today; self-tests |
| 4 | Shadow run: all gates on both inputs, differences classed | Report by gate; eval rows compared |
| 5 | Ryan reads the report | Zero unexplained differences; his go per gate |
| 6 | Switch gate by gate; each ledger row stamped with the Market Data build | Master Leads `--check` and views_agree pass after each |
| 7 | Retire the Signal Explorer file as an input; redraw the map | One route |

Owner of the gate engine: the main trunk. This thread builds on a branch and hands each chunk over.
Out of scope: gate rules and thresholds; the scraper feed; a database.

## Status, 2026-12-18 (MVP: 4 chunks)

| # | Chunk | Status |
|---|---|---|
| 1 | What each gate reads | Done: `gate-input-contract.md`. Three doors, all reading `data/sheet-<date>/` |
| 2 | Adapter | Done: `python3 -I scripts/market_data.py --emit-sheet --date <d>` writes `data/sheet-<d>/` (projects.csv, builders.csv, consolidated.csv, raw/*.json) from the table's own door-checked copy; gate code untouched. Compared with today's folder in a scratch copy: builders.csv identical; projects.csv identical apart from the 35 rows our pipeline adds later; consolidated.csv same 634 rows x 108 columns, 73 cells differ only in how a number is written (188.0 vs 188) |
| 3 | Run the gates both ways, list changed leads; named check: do the 18 lot-count leads clear | Next |
| 4 | Ryan reads the list; switch | — |

Design note: the adapter writes the gate run's files from the same stored copy the table is built from, in the Market Data
build, not by re-deriving them from market.csv's merged columns. Same facts, same build, nothing lost in translation.
