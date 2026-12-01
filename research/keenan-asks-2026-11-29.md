# Follow-up list for Keenan (2026-11-29, revised)

Revised after Ryan asked what we are asking for versus what the sheet already gives. Each ask was re-read against the sheet's own
Definitions tab (`data/sheet-2026-11-27/definitions.csv`) and its rows. Two asks came off; four got narrower.

| # | What we need | What the sheet already supplies | What is actually missing | Ask? |
|---|---|---|---|---|
| 1 | When a plan was approved | Plan rows carry the first filing date and, in the note, the plan's current step (in review, site work permitted, bonding). The definition says a plan row is "filed or approved" without saying which. | The approval date. | **Yes** |
| 2 | The date the builder took title to its lots | For platted rows the date is "the plat recording date (else the first lot deed)". So the lot deed is already in his data, used only as a fallback. | Both dates side by side: plat recorded, and the builder's first lot deed. | **Yes** |
| 3 | Dates on undated plats | 121 of the 158 platted, no-homes rows have no date at all. | The plat date (or the lot deed) for those rows. Checked 2026-11-30: no sent email to Keenan about plat dates is in Ryan's Gmail (the 2026-11-28 county ask was a page, and a 2026-11-27 draft to Keenan was never sent). A Gmail draft to Keenan was created 2026-11-30 for Ryan to send ("Plat dates missing on the builders sheet"); a scheduled check watches for his reply and for new dates on the sheet. Sent by Ryan 2026-11-30 02:08 UTC as a reply in the "Charolette Builder list / inventory" thread (cc Deeba Goyal, Trevor Barran); verified in his sent mail. | **Sent 2026-11-30; reply watched** |
| 4 | Homes sold by year | One total per project; first and last year of activity per builder. His stage rules use sale dates, so the dates exist. | Sales counted by year (2024, 2025, 2026). | **Yes** |
| 5 | What the land-use codes mean | The raw county code on every land row. The definition says commercial, common-area, HOA, exempt and condo land is already left out, so he holds a mapping. | The mapping he used. And a check: 43 parcels still carry a code that reads commercial (Harris "C2 - Real, Vacant Commercial" 32) and 11 read as roads (Forsyth). | **Yes, narrower** |
| 6 | Who filed the three Houston plans listed under Robuck Homes? | The entity on each row: "Robuck Homes" on the three Harris County plans (P-48201-00253, -00259, -00202); "Robuck Homes Triangle, LLC" on every North Carolina row. Checked 2026-11-29 (`research/robuck/findings.md`): Elementix has no Texas entity named Robuck Homes; the North Carolina company is registered in Raleigh with no Texas registration; Midline is a Brookfield Residential master plan. | The applicant on those three plans. They are probably a different company. Robuck ranks #3 on one of them, Midline Sec 14. | **Yes, specific** |
| 7 | Why permits are fewer than sales | Already explained: the Definitions tab lists it as a known gap, and 506 rows carry the note "no permits on record; stage from sales". | Only the 356 projects that show some permits but more sales than permits (Montgomery 73, Harris 66, Mecklenburg 48, Williamson 46). Is permit coverage partial there? | **Minor** |
| 8 | Whether "homes sold" includes lots sold to another builder | Already answered: "Lots where the builder has sold the finished home to its first buyer." | Nothing. | **Dropped** |

## Handoff added 2026-12-01: the mortgage check (Ryan)
"the mortage check needs it's own system that Keenan needs to implement / create ... Keenan is also working on the Parent-Builder
mapping so this needs to be handed off to him." Ryan the same day: tell him "what must be true" for it to be complete, not how; he owns the data. The handoff says what must be true, with real cases as the test:
`research/keenan-handoff-mortgage-check-2026-12-01.md`. Ryan sent it to Keenan by email on 2026-12-01 ("email sent"); awaiting his reply on what is missing or unrealistic and when a first pass could be ready.

## First ask: an agent that validates project data and ownership (Ryan, 2026-11-29)
"this tells me that Keenan is going to need to create an Agent who's job it is to validate project data and ownership."

What today's checks showed it would have caught:
- **Ownership:** three Houston plans are listed under Robuck Homes, a Raleigh builder with no Texas company; the Houston Planning Commission agenda names Brookfield Properties on one of them. A free test on the sheet itself catches this: the row's metro and county are not among the builder's own on the Builders tab. That test flags 30 rows across 13 builders (27 land parcels and these 3 plans).
- **Land that should not be there:** 88 parcels carry a county code that reads commercial (49), common area or greenbelt (28) or road (11), although the Definitions tab says such land is left out.
- **Dates:** 119 of 300 platted rows on the ranking have no date; a plan row's date is its first filing, with no approval date.
- **Permits:** 356 projects show some permits but more sales than permits.

What the agent would do, for each row before it reaches the sheet: confirm the builder against the county's own record (applicant, owner or permit holder); confirm the land is single-family and buildable; state which date is on the row (plat, lot deed or filing); and mark each fact with how sure it is and where it came from.

## Standing assumption (Ryan, 2026-11-29)
"run this in the background as a check, but I want to continue assuming we can't find this info. add it to the list to follow up w Keenan on,
including what we uncover." Every ask below stays an ask for Keenan. Our own lookups run in the background as a check; whatever they turn up
is recorded here beside the ask, so Keenan sees what we already know and can confirm or correct it.

## What we have uncovered ourselves so far

| Ask | What our own check found | Source | Status |
|---|---|---|---|
| 1. Plan approvals | Re-run 2026-11-29 with the county sites reachable. No subdivision plan is confirmed approved. **Midline Sec 14:** on the Houston Planning Commission agenda of 2026-10-29 as application 2026-1679, a preliminary replat, 54 lots on 26.5 acres (matches the sheet); the developer named is Brookfield Properties; the outcome of that meeting was not found. **Northway at Kentberry:** rezoning RZP-2025-088 was approved by Charlotte City Council on 2026-02-16, petitioner Northway Homes LLC, 2.619 acres at 227 and 277 Kentberry Dr; the sheet shows 3.54 acres and 11 lots, so the same site is not confirmed, and no subdivision plan was found. Sam Newell, Hollis Road, Brigman Crossing and Powell Cottage Court: not found (Charlotte and Raleigh sites refused automated reads). | `research/plan-approvals/2026-11-29.md` | Checked; four of six still not found |
| 5. Land-use codes | 462 of 811 parcels now translated: 326 from codes that spell out their meaning, and 136 more (28 codes) from the counties' own published lists (Fort Bend, Brazoria, Galveston, Iredell; Williamson from the label on its public property records). Found on the way: Williamson code C7, on 24 parcels, means "Commonly Owned Area Or Greenbelt"; 28 parcels in all read as common area, 49 as commercial or industrial, 11 as roads, although the sheet says such land is left out. Still unknown: 272 parcels (Montgomery 87, Mecklenburg 42, Harnett 42, York 40, and smaller counties) plus 77 with no code. To confirm: Galveston publishes two tables; we read its state-category table (C1 = vacant platted lots). | `reference/land-use-types.csv`, `reference/land-use-types-additions.csv`, `reference/land-use-research.md` | Checked; 349 parcels still need his mapping |
| 6. Robuck's Houston plans | Elementix has no Texas entity named Robuck Homes. The North Carolina builder is Robuck Homes Triangle LLC, Raleigh, formed 2004, no Texas registration. Midline is a Brookfield Residential master plan and does not name Robuck. The sheet's Builders tab lists Robuck as Raleigh only. The Houston Planning Commission agenda of 2026-10-29 names Brookfield Properties as the developer of Midline Sec 14 and does not name Robuck on any Midline section. Read: the builder on these three rows is very likely wrong. | `research/robuck/findings.md` | Checked; needs Keenan to name the applicant |
| 4. Homes sold by year | Deeba's Mecklenburg file gives it for two ranked builders by exact name: Northway Homes 75 / 122 / 50 and Copper Builders 1 / 16 / 20 (2024 / 2025 / 2026, closings through about Oct 2026). | `runs/2026-11-29/homes-sold-by-year.md` | Mecklenburg only |
| 2. Date the builder took title | Not looked up. Our research gives the pattern only: 72 of 103 2024 Mecklenburg plats were recorded by the builder itself; for the other 31 the lot purchase came a median 31.7 weeks after the plat. | `research/stage-timing/findings.md` | Not started (the Elementix deed pull is on hold) |

Why two of these were asked at all: they were written from our shortened copy of his definitions (`reference/keenan-sheet.md`), which
had lost the words "finished home" and the known-gaps note. That copy is corrected.

## 2026-11-30 9:31 Keenan reply
- Read Ryan's asks as about the Charlotte inventory sheet (1bWgk5…); confirmed the Ellington sheet shows only 10-75 unit projects by design. No answers yet on plat dates, sizes, plan count, bonding split.
- Clarifying reply saved as a draft in Ryan's Gmail (r-3175629976991333528), not sent.
- Parent Builder Names thread: Keenan will book a group meeting on the HubSpot name map and de-duplication. Matching the 579 out-of-scope builders waits for it.
- 11:36am ET: Keenan is working on it; asked about single-unit rows. Ryan (1:39pm): floor at 2+ units. 1:40pm: Keenan agreed.
- 1:41pm ET check: sheet unchanged (2,929 rows; undated plats Gaston 29/29, Cabarrus 33/33, Johnston 20/21, Mecklenburg 6/6, Wake 5/5, Forsyth 4/4, Harris 11/17, Montgomery 7/13).
- 1:54pm ET: Keenan "Ok now its updated". Snapshot data/sheet-2026-11-30 (7,868 project rows, 2+ lots; new columns plat_review_on, bond_on, plat_recorded_on, plat_source, first_lot_deed_on, size_band). Platted no-homes rows with a plat date: Cabarrus 46/49, Harris 28/30, Mecklenburg 15/19, Montgomery 23/38, Wake 16/22, Johnston 31/91, Gaston 0/74 (Gaston plats only from Dec 2024), Franklin, York, Union, Lancaster, Lincoln none.
- Board rebuilt on it (runs/2026-11-30/refresh/; window dry run backed up in dryruns/window-ranking-sheet-11-24). Plat rows dated by plat_recorded_on only; 61 rows whose only date is a review, bond or lot deed read "no date". 41 rows' dates moved to the real plat date.
