# Asks for Keenan, checked against what his sheet already supplies (2026-11-29, revised)

Revised after Ryan asked what we are asking for versus what the sheet already gives. Each ask was re-read against the sheet's own
Definitions tab (`data/sheet-2026-11-27/definitions.csv`) and its rows. Two asks came off; four got narrower.

| # | What we need | What the sheet already supplies | What is actually missing | Ask? |
|---|---|---|---|---|
| 1 | When a plan was approved | Plan rows carry the first filing date and, in the note, the plan's current step (in review, site work permitted, bonding). The definition says a plan row is "filed or approved" without saying which. | The approval date. | **Yes** |
| 2 | The date the builder took title to its lots | For platted rows the date is "the plat recording date (else the first lot deed)". So the lot deed is already in his data, used only as a fallback. | Both dates side by side: plat recorded, and the builder's first lot deed. | **Yes** |
| 3 | Dates on undated plats | 121 of the 158 platted, no-homes rows have no date at all. | The plat date (or the lot deed) for those rows. Already asked on 2026-11-28. | **Yes, already sent** |
| 4 | Homes sold by year | One total per project; first and last year of activity per builder. His stage rules use sale dates, so the dates exist. | Sales counted by year (2024, 2025, 2026). | **Yes** |
| 5 | What the land-use codes mean | The raw county code on every land row. The definition says commercial, common-area, HOA, exempt and condo land is already left out, so he holds a mapping. | The mapping he used. And a check: 43 parcels still carry a code that reads commercial (Harris "C2 - Real, Vacant Commercial" 32) and 11 read as roads (Forsyth). | **Yes, narrower** |
| 6 | Who filed the three Houston plans listed under Robuck Homes? | The entity on each row: "Robuck Homes" on the three Harris County plans (P-48201-00253, -00259, -00202); "Robuck Homes Triangle, LLC" on every North Carolina row. Checked 2026-11-29 (`research/robuck/findings.md`): Elementix has no Texas entity named Robuck Homes; the North Carolina company is registered in Raleigh with no Texas registration; Midline is a Brookfield Residential master plan. | The applicant on those three plans. They are probably a different company. Robuck ranks #3 on one of them, Midline Sec 14. | **Yes, specific** |
| 7 | Why permits are fewer than sales | Already explained: the Definitions tab lists it as a known gap, and 506 rows carry the note "no permits on record; stage from sales". | Only the 356 projects that show some permits but more sales than permits (Montgomery 73, Harris 66, Mecklenburg 48, Williamson 46). Is permit coverage partial there? | **Minor** |
| 8 | Whether "homes sold" includes lots sold to another builder | Already answered: "Lots where the builder has sold the finished home to its first buyer." | Nothing. | **Dropped** |

Why two of these were asked at all: they were written from our shortened copy of his definitions (`reference/keenan-sheet.md`), which
had lost the words "finished home" and the known-gaps note. That copy is corrected.
