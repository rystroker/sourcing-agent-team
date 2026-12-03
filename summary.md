# Summary: blind rebuild, 2026-12-03

- **Qualifying projects: 534** (matches the spec's check).
- **Rows: 1,386** (builders.csv rows with blank `excluded`; 1,493 − 107 excluded).

| Group | Rows |
|---|---|
| Dated, but no live project of 5+ lots in scope | 868 |
| No date on record | 305 (274 with no qualifying project, 31 lead-project) |
| Active Projects in Construction | 89 |
| Probably too late | 77 |
| Not a builder, or not yet mapped to one | 24 |
| Priority UNCLEAR LOAN | 14 |
| Priority Projects | 9 |
| Priority LOAN IN PLACE | 0 |

## Surprises
- **Zero LOAN IN PLACE rows.** 13 projects have `drop`, but none is the lead of a Priority builder. Caruso and Hopper (drops) land in Priority Projects because the drop is on a non-lead key.
- Only 23 Priority rows from 1,386; most builders are Out of scope.
- 20 builders in projects.csv are not in builders.csv; they get no row.
- All 58 plan-filed projects are stage "Lots planned…"; the Building plan-filed path is never used.
- 24 judgment calls logged in `spec-questions.md`. Match against the live board: see `comparison.md` (1,385 of 1,386 shared rows match; 9 board rows missing).
