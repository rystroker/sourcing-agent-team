# Notes for the build session

Processed 2026-11-28 by the build session: the loan rule (option 1), the delegated daily cap, the
Project / Deal terms, the engaged rule, allocation, Hubler's builders, the unmapped owner and the
Elementix caveats are now in `rules/`, the agent files, `reference/decisions.md`, `CLAUDE.md` and
`TASKS.md`. Scoreboard and Strategist items were sent to those sessions. Still open:

## Script fixes (made 2026-11-28; proof in `runs/2026-11-28/dryruns/script-fixes/`)
Test: re-ran the 11-28 pipeline (`--markets Houston,Charlotte,Raleigh,Austin,Atlanta --cap 16`, run-dir `runs/2026-11-28`) with the old and new
`build_call_list.py` into scratch folders: 0 cells differ except the new column, which equals the hand-made `new_since_2026-11-27` column in every row.
(The rules' cap is now 5, so the 11-28 list needs `--cap 16` to reproduce.)
1. DONE `build_call_list.py`: the "loan screen not run" gate is re-applied in score order after the sort; an unscreened row goes to Needs a person and
   the next screened row backfills; an assertion fails the run if one is ranked. Case the old code got wrong: `--cap 25`, David Patterson Homes
   (no loan decision, date rank 34) was ranked #24 on score; the new code holds him and Blackburn Group in Needs a person (`cap25-old/` vs `cap25-new/`).
2. DONE `build_call_list.py`: `new_since_<previous run date>` column in the csv and the md table, from the most recent earlier
   `runs/<date>/call-list.csv`: `no, was #N` / `no, was next up|unverified stage|stale filing|needs a person` / `new market (not on the MM-DD list)` / `yes`.
3. DONE `loan_screen_input.py`: skips keys already in the previous run's `decisions-loan.csv` at the current method, unsure ones included
   (`--no-prev` turns it off). On 11-28 inputs: 7 rows listed before, 3 now; the 4 dropped are the unsure Robuck, Stoneworks, City Choice and Newmark from 11-27.
   Seeding is automatic: if `runs/<today>/decisions-loan.csv` is missing, `loan_screen_input.py` and `build_call_list.py` copy the latest earlier run's file and print a line (never overwrite). Proof: scratch dir seeded from 11-28 gives a call-list.csv and decisions.csv byte-identical to the 11-28 dry run.
4. DONE `match_hubspot.py`: all tiers are the default (`--tier123-only` restores the old behaviour, `--all-tiers` is a no-op).
5. DONE adjudicated flag: `decisions-hubspot.csv` has an `adjudicated` column; new `scripts/adjudicate_hubspot.py` records a hand-checked match
   and fills the company fields and the drop from the dumps (no blanking by hand); `match_hubspot.py` keeps `adjudicated=yes` rows (matched by builder) on a re-run.
6. NOT DONE (wording only, no effect on ranks): the generic "bank line in metro: ...: ask about the line" label reused for other loan intel.

## Data and process
- `hs_lastmodifieddate` is bulk-touched nightly; never use it as an incremental filter.
- For Ron: RiverWild has two company records in Clayton NC; "Legacy Custom Homes" has two records;
  Windstone Crossing Inc may be Windstone Construction (Troutman NC); Victory Builders of America matches
  none of three Victory Builders records.
- For Keenan: `NEW HOME INC LLC` and `New Home Inc` are one builder; Johnston County plats are undated (20 of
  25 project rows); Suwanee Preserve's plat date vs a Feb 2026 lot loan on 17 of 21 lots; the plat grantor
  name per site would let the loan screen find entities for Robuck, Stoneworks and City Choice.
- Proposals still with Ryan via the Strategist: P2 (pre-filing loans) is superseded by the loan-instrument
  reading; P3 (cap) is settled by the delegation (5 a day for the team).

## From the Scoreboard session (2026-11-28): Project / Deal wording and the Deals line
Done at the Strategist's request (Ryan, 2026-11-28): the Scoreboard says "Project submissions" and "Projects delivered to the Capital Team"; a new
**Deals** line on the Headline counts Builder Deal Pipeline records entering LOI Issued (`hs_v2_date_entered_1158225589`) this month, per rep and in total,
queries D7 and D8 in `reference/scoreboard-queries.md`; the 10 Project submissions a month per rep target is shown under the new-builders table. Tested on
real HubSpot data (October 6 and November 3, both matching the row list). Not yet run on a full Scoreboard run: D7 and D8 must be pulled with the other
queries in the next run, or the Deals line shows "not logged". For CLAUDE.md: the sentence about the Scoreboard target ("target: not approved") still
applies only to the volume target and the Capital Review count, not to Project submissions.
