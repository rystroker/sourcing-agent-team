# Rebuild vs. live board (artifact, 2026-12-03)

## Bottom line
- **1,385 of the 1,386 shared builders match** on group, stage name and months. Lots and lead project match on all but one.
- **The spec is close, but not yet enough to hand off.** Four gaps below. Two of them change rows.
- Qualifying projects: 534 on both.

## Counts
| Group | Rebuild | Board | Gap |
|---|---|---|---|
| Dated, but no live project of 5+ lots in scope | 868 | 868 | 0 |
| No date on record | 305 | 305 | 0 |
| Active Projects in Construction | 89 | 89 | 0 |
| Probably too late | 77 | 81 | +4 new-leads builders |
| Not a builder, or not yet mapped to one | 24 | 26 | +2 new-leads builders |
| Priority UNCLEAR LOAN | 14 | 15 | +1 new-leads builder |
| Priority Projects | 9 | 11 | +2 new-leads builders |
| Priority LOAN IN PLACE | 0 | 0 | 0 |
| **Total** | **1,386** | **1,395** | **+9** |

## Spec gaps found
| # | Gap | Spec section | Rows | Fix to the spec |
|---|---|---|---|---|
| 1 | 9 new-leads builders (keys `NL-…`) have qualifying projects but no `builders.csv` row. The board shows them; the spec says "one row per builder on Keenan's sheet". | Bottom line, Output | 9 | Say: every builder with a qualifying project gets a row, even if absent from `builders.csv`. |
| 2 | Lead tie-break. Scott Lee Homes: two no-date platted projects tie on (9,0). The board picks Big Pine 2 (12 lots, `entered_stage_on` 2025-05-20); the spec's "newest step date, then most lots" picks Kamdon Ranch Ph 2B (18 lots). The board breaks the tie on `entered_stage_on`, which Step 2 forbids as a plat date. | Step 3 | 1 | Name the tie-break date column explicitly (`entered_stage_on`, even when not the step date). |
| 3 | `loan_check` filled on 225 non-Priority rows on the board; the contract says Priority only. | Output | 225 | Either the board or the contract changes. Ryan's call. |
| 4 | Step 5 rows: the board puts text in `lead_project` ("no live project of 5 or more lots" / "no live project (sold out, built out or stalled)"); the spec says blank. | Step 5 | 1,142 | Add the two texts and the rule that picks between them, or blank them on the board. |

## Not gaps
- Zero LOAN IN PLACE rows on the board too. The 13 `drop` decisions sit on non-Priority leads or non-lead projects.
- All 24 judgment calls in `spec-questions.md` other than the above produced matching rows.
