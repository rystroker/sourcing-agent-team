# Notes for the build session

Processed 2026-11-28 by the build session: the loan rule (option 1), the delegated daily cap, the
Project / Deal terms, the engaged rule, allocation, Hubler's builders, the unmapped owner and the
Elementix caveats are now in `rules/`, the agent files, `reference/decisions.md`, `CLAUDE.md` and
`TASKS.md`. Scoreboard and Strategist items were sent to those sessions. Still open:

## Script fixes (not yet made; `scripts/`)
1. `build_call_list.py`: the "loan screen not run" gate runs on date order, the final rank on score; with
   a larger `--cap` an unscreened row can be promoted. Add an assertion after the score sort.
2. `match_hubspot.py` skips tier 4 unless `--all-tiers`; make it the default or say so in the agent file.
3. `loan_screen_input.py` re-lists yesterday's unsure rows every day; skip keys already in the previous
   day's `decisions-loan.csv` at the current method.
4. A "new since yesterday" column belongs in `build_call_list.py` (compare with the previous run's
   `call-list.csv`); the 2026-11-28 run added it by hand.
5. Adjudicated HubSpot matches need `drop` and company fields blanked by hand; add an "adjudicated" flag.
6. The generic "bank line in metro: ...: ask about the line" label is reused for other loan intel; the new
   "loan intel:" flag covers kinds the guard blocks.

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
