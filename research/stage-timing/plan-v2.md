# Stage-timing research, v2 plan (2026-11-27)

Re-run of the stage-timing audit with the CFO / CEO critique folded in. Nothing runs until Ryan
approves this plan. Keeps what worked in v1: one subagent per source, raw dumps kept out of the
lead's context, scripts in `research/stage-timing/scripts/` (python3 -I, stdlib), every number
with source, date and n, and a row-level recount of every subagent table before it is used.

## What v2 answers that v1 did not

| # | Critique | v2 step | Data available? |
|---|---|---|---|
| 1 | Recorded loan is not "financed"; capacity is the real question | Capacity per builder: lots in inventory vs closings per year, lender count and loans in 24 months | Yes: sheet Builders tab + Elementix deeds and mortgages |
| 2 | Who filed the plan: builder-developer or developer-delivered | Split every plan and plat row by whether the builder entity is the plan/plat party | Partly: Journey Map "Path" for Mecklenburg; Elementix ownership for plats; plan rows need Keenan (intel #4) |
| 3 | Per-lot private money is a lead, not a drop | Classify every loan found (project facility / per-lot bank / per-lot private / unrelated) with lender, amount, lots, maturity | Yes for kind; maturity only if Elementix carries it (intel #8) |
| 4 | Houston got Charlotte's scores | Every table split Houston / Charlotte; Houston plan stages marked "no evidence" where true; MUD and Harris County plat process from Keenan's Definitions tab | Partly; definitions tab yes, Houston plan timing no (intel #5, #9) |
| 5 | Unmatched Houston builders were the rows that mattered | Resolve Robuck, City Choice, Stoneworks, Loomis through related entities, principals, HubSpot legal names, web search | Likely |
| 6 | Permit hazard table never computed | Kaplan-Meier style table from the 625 lots and 72 plats with both dates: P(first permit in next 6 / 12 months given none by month m) | Yes (Drive, re-download) |
| 7 | No rank delta shown | Shadow Call List under proposed scores vs current, in `research/`, top 40 with movers and why | Yes (`scripts/prioritize.py`, read-only use, rules copy in research/) |
| 8 | Artifacts trusted un-audited | Open 10 to 25 of the Mecklenburg loan PDFs: instrument type, recording date vs deed date, future-advance clause, lender, lots covered | Yes (Drive `Mortgage Docs/` zip, 64 MB) |
| 9 | Sales cycle never joined | HubSpot builder deals: create to Funded-Closed and to Lost, by year; first logged touch where available | Yes (`data/hubspot/` cache + connector) |
| 10 | Effort vs stakes | Open with a stakes table: rows touched by each rule (sub-stage scores 13 rows; undated plats 89; loan column all) | Yes (sheet) |
| 11 | False precision | Scores as an ordinal ranking with a band; delta list under the low and high end of each band | Yes |

## Phases

**Phase 0, code only, no model (lead session, ~1 hour).**
- Stakes table from the sheet; Houston / Charlotte split of `sheet-population.md`.
- Read `data/sheet-2026-11-27/definitions.csv` for the sub-stage definitions and what county event feeds each (Houston vs Charlotte).
- Capacity table per builder on the Call List candidates from the Builders tab (lots planned/platted + building unsold vs homes sold; first_year / last_year).
- Shadow Call List: copy of `rules/prioritization.json` with the proposed scores into `research/stage-timing/rules-shadow.json`; run `scripts/prioritize.py` against it (read-only use of the script; if it cannot take a rules path, copy the script into `research/stage-timing/scripts/`). Output `shadow-call-list.md` with rank, date_rank, movers and the component that moved them.

**Phase 1, fan-out (four subagents, sonnet, parallel).**
- Drive: re-download the Journey Map; permit hazard table at plat level (10 to 70 lots) and lot level, by county and by Path where the column is filled; P(any permit ever) with censoring at 2026-10-30. Download the Mortgage Docs zip into its own folder; read 10 to 25 PDFs; one row per instrument (type, recording date, deed date if cited, lender, amount, lots, future advances yes/no, maturity). Write `drive-v2.md`.
- Elementix: (a) entity resolution for the four unmatched builders via `search` on principals, `get_entity_co_occurring_entities`, HubSpot legal names and a web search of the Texas SOS name; (b) loan-kind classification for every loan in `runs/2026-11-27/decisions-loan.csv` and `elementix-sample.csv` (lender type from a fixed private-lender list, multi-lot, amount, maturity field if present); (c) per builder on the candidate list: distinct lenders and loans in 24 months, closings per year from deeds (capacity). Houston and Charlotte reported separately. Write `elementix-v2.md` + CSV.
- HubSpot: builder-deal sales cycle (create to Funded-Closed, create to Lost, by year; counts), lifecycle stage at deal creation where the property history shows it, whether any property records project stage at first touch. One query per metric. Write `hubspot-cycle.md`.
- Artifacts, small: the unread titles that touch the product and the sales flow (Loan Flow steps and owners, How a loan moves at Avenue One, Senior Lending Stack, RTL vs Ground-Up, Homebuilder Finance Footprint, Project-Loan Targets re-read for loan size band). Write `artifacts-v2.md`.

**Phase 2, synthesis (lead session).**
- Recount every subagent table from its row-level CSV before use (this caught the v1 error).
- `findings-v2.md`: stakes table first; Houston and Charlotte apart; ordinal stage ranking with bands and the rank delta under each end; the capacity and loan-kind evidence; the sales-cycle join ("call at stage X because need is Y months out and our cycle is Z weeks").
- `stage-scores-proposal-v2.json`: bands, not points, each with evidence and the rows it moves.
- Rule proposals that need Ryan's yes, flagged as ground-rule changes: (i) loan kind: a per-lot private loan is a flag and a hook, not a drop; (ii) maturity window as a signal, which widens CLAUDE.md rule 3 (mortgage data for p_financed only).
- `critical-intel.md`: the ranked list below, with owner and the question each item unlocks.
- Decisions for Ryan, one per message, with the rows each moves.

**Checks.** Each subagent returns a CSV plus a summary; the lead recomputes the summary from the CSV. Scripts regenerate every table. Nothing under `rules/` or `runs/` is written. Mortgage data is used only to judge whether, when and by what kind of loan a project is financed; the loan-kind and maturity proposals are presented as rule changes, not applied.

**Cost.** v1 spent about 1M subagent tokens; v2 is similar (four subagents, more PDF reading, fewer Elementix calls because the sample is reused).

## Critical intel the data cannot give, ranked by return on effort

| Rank | Intel | Owner | Effort | What it unlocks |
|---|---|---|---|---|
| 1 | Capital product spec: loan size band, product types (A&D, A&C, construction line, lot loans), spec cap, minimum builder volume | Ryan / Gavin, 15-minute conversation | trivial | a "fundable" gate; whether per-lot borrowers are prospects; which stage matches which product |
| 2 | Plat recording date for the 89 undated plat rows in Houston and Charlotte | Keenan (plat index) | low | recency for three quarters of tier 1; today those rows sit at the bottom as "unverified stage" |
| 3 | Legal / borrowing entity names for builders whose record name has no Elementix entity (Robuck, City Choice, Stoneworks, Loomis, plus the full list from the screen) | Ron (HubSpot, SOS lookups) | low | the loan screen for the Houston plan rows; skip tracing |
| 4 | Plan party and tract owner per plan-filed row; whether the builder is a builder-developer | Keenan (from the plan document) | low per row, 13 rows | who needs the A&D money; whether a plan row is a builder lead at all |
| 5 | Houston sub-stage definitions: which Harris County event marks "site work permitted" and "bonding / platting", and whether the infrastructure is MUD-funded | Keenan, 30 minutes | low | whether Charlotte timing transfers; the bonding score for Houston |
| 6 | Stage at first touch, and rep outcome labels on Call List rows (had a lender / needed capital / dead / wrong person) | Ron adds a HubSpot property; reps label 20 rows a week; `evals/call-list-labels.csv` | low per week, needs discipline | the only way the scores ever get calibrated; conversion by stage |
| 7 | Per-project loan column: lender, date, amount, kind | Keenan + Elementix export | medium | replaces the three-part screen; removes "unsure" rows |
| 8 | Maturity date on recorded loans | Elementix (field check, else request) | low to ask, unknown to get | the maturity-window lead list (notes run 11 to 13 months) |
| 9 | Planning-case feed with filing, approval and plat dates (Charlotte land development cases; Houston Planning Commission plat applications) | engineering | high | plan-to-plat conversion and durations; a real "new filing" feed |
| 10 | Avenue One's own funded deals: project stage at first touch and at close, and days between | Ryan / Gavin from deal files | low, 10 to 20 deals | ground truth for the call window from our own book |
