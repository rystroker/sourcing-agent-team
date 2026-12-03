# Blind rebuild summary (2026-12-03)

- **Both spec checks hit:** 534 qualifying projects; 1,395 rows (1,386 from builders.csv + 9 new-lead builders).
- **"Priority LOAN IN PLACE" is empty:** no `drop` decision lands on a group-E lead project.
- The spec was enough to build it end to end. 20 judgment calls are logged in `spec-questions.md`. None changed either check.

## Rows per group

| Group | Rows |
|---|---|
| Dated, but no live project of 5+ lots in scope | 868 |
| No date on record | 305 (274 Step 5 rows + 31 lead-project rows) |
| Active Projects in Construction | 89 |
| Probably too late | 81 |
| Not a builder, or not yet mapped to one | 26 |
| Priority UNCLEAR LOAN | 15 |
| Priority Projects | 11 |
| Priority LOAN IN PLACE | 0 |
| **Total** | **1,395** |

## Checks vs spec

| Check | Spec | Rebuild |
|---|---|---|
| Qualifying projects | 534 | 534 (tier 1: 264, tier 3: 35, tier 4a: 235, tier 4b: 0) |
| Board rows | 1,395 | 1,395 |
| From builders.csv | 1,386 | 1,386 |
| New-lead builders | 9 | 9 |

Drops (in-market 7,891 rows): builder_unverified 6, excluded 0, lots 4,255, no tier 2,710, mostly permitted 386.
253 builders have a qualifying project; 1,142 get Step 5 rows.

## What surprised me
- **LOAN IN PLACE is empty.** Of 13 `drop` keys, 9 are lead projects in groups B/C/D, 4 are non-lead projects (e.g. Caruso Homes, America Intownhomes, Hopper Communities lead on other projects).
- **Tier 4b produces nothing.** 17 land rows have a `tract_of_site`, none matches a buy-box site.
- **Drop 2 never fires.** No excluded builder has a row in projects.csv.
- **Rough slots can bury a builder.** Northway Homes is pinned to a no-date project, so it shows "No date on record" though it has a Building lot-by-lot project.
- **The LLC regex catches new-lead builders.** SSC LLC (screened `yes`, confirmed owner-builder) and Deep Roots Group LLC land in "Not a builder".
- 181 rows show `NOT RUN` (builder in loan-screen.csv with blank `loan_screened`); 1,144 rows have a blank loan check.
- Some plat dates are decades old (oldest ~961 months); built as written, they go to "Probably too late".

## Files
- `rebuild.py` — `python3 rebuild.py` writes `rebuilt-board.csv` and prints the checks.
- `rebuilt-board.csv` — the board.
- `spec-questions.md` — ambiguities, readings chosen, rows affected.
