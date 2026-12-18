# Shadow run: the gate run on the Market Data build (2026-12-18)

Ryan (relayed by the main trunk, 2026-12-18): "switch the Radar to the Master Leads table now" ("B"); then "I want to merge and publish asap".

**Result: 0 of 799 leads change. The switch changes the route, not a single gate result.**

Two scratch copies of the repo at today's `main`, same date (2026-12-18), same code:
- **Old route:** `data/sheet-2026-12-18/` as it is (earlier pulls).
- **New route:** the same folder written by `python3 -I scripts/market_data.py --emit-sheet` from the Market Data build
  (the stored, door-checked copy; the 35 rows our own loader had added to `projects.csv` are carried over).
Then, in each: `lead_triage.py --snap 2026-12-18 --date 2026-12-18`, `leads.py --date`, `gates.py --date`.

| Output | Old route | New route |
|---|---|---|
| `lead-triage.json` (the Radar's lead list) | 306 rows | byte-identical |
| `leads.json` | 419 leads: Worked 113, Not a fit 143, Checking 162, Ready 0, Needs contact 1 | byte-identical |
| `gates.json` rows | 799 | 799, every step and every gate result equal |

| Gate | pass | held | flag | Old = new |
|---|---|---|---|---|
| Company named | 741 | 58 | 0 | yes |
| Address | 731 | 68 | 0 | yes |
| Timely | 280 | 519 | 0 | yes |
| Homebuilder | 367 | 262 | 170 | yes |
| Project | 576 | 211 | 12 | yes |
| Not financed | 367 | 399 | 33 | yes |
| Owns the land | 544 | 3 | 252 | yes |
| Contact on file | 354 | 0 | 445 | yes |

| Step | Leads (both routes) |
|---|---|
| held: timely | 489 |
| held: homebuilder | 137 |
| held: entity_named | 58 |
| held: address | 55 |
| held: project | 33 |
| held: allocated | 9 |
| waiting / your approval / other | 18 |

A second check wrote a new day's folder (`data/sheet-2026-12-19/`) with `--emit-sheet` and ran the same three steps on
it: again 0 of 799 leads changed, and its `projects.csv` holds the same 7,903 rows as today's (7,868 from the tab + 35 carried).

## What did change, and is not from the switch

Re-running the gates now (either route) differs from the gate run committed this morning on 22 leads. That is today's
code changes on `main` (the held-gate fixes), not the data route: for example `pi_raleigh:2573986` "already building: 2 of 2"
now passes Timely as "plan approved 2026-06-29"; `pi:10009978` and `pi:1674966` move from held: timely to "your approval".
Of the 18 leads held on a lot count that was not their own, 13 now pass Timely and 5 are still held, on both routes.

## Lead counts

The Radar's lead list stays at 306 (419 before worked builders are attached), not 906: it is the lead filings from the two
lead lists. The Master Leads table's 906 also holds Call List and Projects & land leads and leads with a rep; those enter the
gate run through its other two doors and are already among the 799. Nothing was redefined.

## What is fed from the Market Data build, and what is not

| Input | Fed from the Market Data build? |
|---|---|
| Projects & land, Builders (Call List door, Projects & land door) | yes: `projects.csv`, `builders.csv` |
| The two lead lists (Radar door) | yes: `raw/new-leads-00.json`, `raw/tab-held-leads.json`, `raw/tab-just-new-project-leads.json` |
| Consolidated list | yes: `consolidated.csv`, through the existing `import_consolidated.py` |
| Elementix facts, web lookups, HubSpot pulls, the rep's Quick check, our plat-date file, held names | no: not market data; unchanged |

## To switch (runbook, the main trunk's files)

Each morning and each refresh, after `market_data.py --date <today>` and before `lead_triage.py`:
`python3 -I scripts/market_data.py --emit-sheet --date <today>` (it refuses to overwrite a day's folder), then
`lead_triage.py --snap <today> --date <today>`. To switch back: do not run `--emit-sheet`; every script falls back to the
newest existing `data/sheet-*` folder.
