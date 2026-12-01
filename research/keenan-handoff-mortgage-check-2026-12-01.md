# Handoff to Keenan: the mortgage check (draft for Ryan, 2026-12-01)

Status: draft. Ryan sends it or walks Keenan through it; no agent contacts Keenan.

## Bottom line

- **The ask:** build the mortgage check as its own system. For each project: is there an open loan on it, what kind, who lent it, and under which name.
- **Why you:** a loan often sits under a different name than the builder on the sheet (a project LLC, a sister company, a land seller). That is the Parent-Builder mapping you are already building.
- **What we hand over:** the rule Ryan approved, the routine the agents run today, where it fails, and the results on file.

Ryan, 2026-12-01: "the mortage check needs it's own system that Keenan needs to implement / create. there are often multiple names
or entities for which a loan might be outstanding, as a result, this is a more complex routine that needs to be set and optimized.
Keenan is also working on the Parent-Builder mapping so this needs to be handed off to him"

## What the check must answer, per project

| Question | Why the reps need it |
|---|---|
| Is there a recorded loan on this project's own lots? | A project that already has its construction money is not a call |
| What kind: construction, lot or land, or a bank line? | Only construction loans take a project off the list (rule below) |
| Is it still open? | A repaid loan is history, not financing |
| Who is the lender, and how does the builder borrow (per lot, per project)? | One line of intel for the rep's call |
| How sure are we, and what would settle it? | An unsure answer is flagged, never hidden |

## The rule in force (Ryan, 2026-11-28, "construction loans only")

- A project leaves the list only when **open construction loans on its own lots cover three quarters or more of the lots**.
- A lot loan, land loan, AD&C or tract loan, or a bank line never drops a project. It becomes a "loan intel" line for the rep.
- Four checks per loan: who borrowed, where (this project's lots, not just nearby), still open, what kind.
- Mortgage data is used for this and for the rep's intel line only. Never to rank by amount, never as a comparable (ground rule 3).
- When it runs (Ryan, 2026-12-01): only when a project indicates the builder might need financing, i.e. it is in its call window, for plats and plans alike.
- A county with no mortgage records: the builder stays eligible, flagged "no mortgage data" (Ryan, 2026-12-01).

Rule as data: `rules/prioritization.json`, keys `loan_screen` and `loan_match_probability`. Method: `reference/decisions.md`.

## The routine the agents run today (Elementix, three parts)

| Part | What it does |
|---|---|
| A. The entity | Match the sheet's `builder_entity` to an Elementix entity in the state; count its mortgages since the filing date; read them if any |
| B. The site | Look for mortgages and deeds inside a box around the site's map point; or match the address or parcel and read its transactions |
| C. Related entities | List entities that co-occur with the builder; repeat the site check for up to three sister LLCs |

Steps in full: `.claude/agents/builder-prioritization.md`, step 4.

## Where it fails (what your system needs to solve)

| Gap | Seen on | Effect |
|---|---|---|
| **The loan is under another name.** The sheet's entity is a shell or a land seller; the loan sits with an operating LLC or the buyer. | RiverWILD (sheet entity Strickland Hinton LLC sold the land; the $2.0M loan is under RiverWILD Homes LLC). Newmark and Partners in Building on earlier runs ("matched shell" vs "operating LLC"). | The entity check comes back clean when it is not |
| **No entity found.** | JR Homes (closest Elementix name scored 0.32). Stoneworks and City Choice on earlier runs. | Nothing can be checked |
| **Plan rows have no map point, address or parcel.** | Ben Stout, Weaver, America Intownhomes, JR Homes | No site check; a same-county loan cannot be placed on or off the site |
| **The site box can only be searched by entity.** | Triple A, Newmark, Stonemanor | A loan on the site taken by an unknown borrower is invisible |
| **No loan status field.** "Open" means only "no satisfaction on record". | Every row | Still-open is a floor, not a fact |
| **Loan kind is not on the record.** | Stonemanor: 8 loans on a 9-lot plat read as lot loans only from amount, "vacant land" use and the same-day land deed; the documents were not read | A possible drop sits at 0.75 confidence |
| **Records carry a street, not a lot number.** | Stonemanor | Lots covered cannot be counted |
| **Whole counties have no mortgage records.** | Wake (13 builders on the 2026-11-30 list) | No check at all |
| **Research finding L8:** 563 of 694 tract or project loans (81%) have no street address and cannot be tied to a project. | Mecklenburg study | A clean screen cannot prove "unfinanced" |
| **Research finding L7:** national builders borrow off the record. | Mecklenburg study | "No loan" is a floor, not proof |

Findings index: `research/FINDINGS.md` (L1 to L12). Source study: `research/stage-timing/findings.md`, `research/financing-check/`.

## Results on file

| What | Where | Count |
|---|---|---|
| Every loan decision made so far | `runs/2026-12-01/decisions-loan.csv` | 82 rows |
| The 12 run on 2026-12-01 (in-window builders) | `runs/2026-12-01/loan-screens/decisions-loan-12.csv` | 8 cleared, 4 unsure, 0 dropped |
| Stonemanor follow-up | `runs/2026-12-01/loan-screens/stonemanor-followup.csv` | 1 |

Cost of the 12: 78 Elementix lookups and about 250k tokens (about 6 lookups and 21k tokens a builder), plus 5 lookups for the follow-up.

## What the agents need back from your system

One row per project (`site_code` + `builder`), so it joins to the sheet:

| Field | Values |
|---|---|
| decision | keep / drop / unsure |
| confidence | 0 to 1 |
| loan_kind | construction / lot_or_land / bank_line / unsure |
| still_open | yes / no / unknown |
| lots_financed | whole number or blank |
| lenders, dates, amounts | one entry per loan, with what it is tied to |
| names checked | every entity searched, and how each links to the builder (the Parent-Builder mapping) |
| what would settle it | for every unsure row |
| source and date checked | on every row |

The file is checked by code before the list reads it: `scripts/check_loan_decisions.py`.

## Open for Ryan

- Settled 2026-12-01 ("1"): until Keenan's system exists the agents keep their check as a stopgap; its results are provisional.
- Whether Keenan's system also covers the standing ask for a per-project loan column on the sheet (`CLAUDE.md`, Open items).
