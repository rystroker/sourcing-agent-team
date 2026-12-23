# Design: one timing per lead (fix plan item; design only until Ryan approves the fix plan)

Ryan approved the timing plan as a fix-plan item (2026-12-23, via the trunk). Audit F34: the Signal Radar Timeline was
blank on 16 of 22 Signal Explorer / Call List leads whose Timely gate had passed with a timing, and all 16 said
"Development". Root cause RC7: timing was computed twice, by the gate and by the page, from different inputs.

**Already on the branch** (Ryan, 2026-12-23: "go ahead and fix the timeline"; commits 8fee0d3e and 152d2ad9, sent to the
trunk to merge):
- `facts.financing_need` and `facts.need_step` hold one formula.
- `gates.py` writes a row `timing`.
- The Radar's `timeline()` reads it.

That covers steps 1 and 3 in part, and step 2 for the Radar only. The gaps this design closes are in the "Built?" column.

| # | Step | Built? |
|---|---|---|
| 1 | The Timely gate writes ONE timing record per lead | partly: label, date, need_on, kind, basis. Missing: est./recorded flag, source dates, computed_at, rules version |
| 2 | Every page and the trace read that record; no page recomputes | Radar only, and `timeline()` still falls back to its own calculation |
| 3 | One function in `facts.py`, used by the gate and reports | yes (`financing_need`, `need_step`) |
| 4 | Recomputed every run; never older than today's run | the gate runs every refresh; no age check on pages |
| 5 | No usable date → the cell says why; the lead goes on the data-gap queue | no: 3 leads still show "—" |
| 6 | Golden cases run on every build | no |
| 7 | check_run contradiction check fails the build | no |

## 1. The timing record (defined once, in process-spec.md)

Written by the Timely gate on every gate row as `timing`:

| Field | Meaning | Example (Sutton Fields East Ph 2) |
|---|---|---|
| `days` | days from the run date to the financing need (negative = past) | −27 |
| `need_on` | the estimated date financing is needed | 2026-11-25 |
| `kind` | Construction (a plat or lot purchase) or Development (a plan), from the stage the gate used | Construction |
| `step` | the dated step it is timed from | Plat recorded |
| `step_on` | that step's date | 2026-07-28 |
| `step_basis` | recorded (a dated county record) or est. (extrapolated per ground rule 4, with its basis) | recorded |
| `source` | where the date came from: Keenan's Market Data field name, the plat-date file, or Elementix lot purchase | Market Data `plat_recorded_on` |
| `basis` | one sentence for the hover | "plat recorded 2026-07-28 + 120 days (typical first permit) = 2026-11-25" |
| `why_none` | set only when no date is usable; what is missing | "lots bought 2026-10-15, no plat date" |
| `computed_at` | the gate run's `built_at` | 2026-12-23T12:41:00Z |
| `rules` | the rules hash the gate ran under | `rules_hash` of that run |

A line in `process-spec.md` ("Timing") makes this the only timing a page may show.

## 2. Every page reads the record; nothing recomputes

Readers:
- the Signal Radar Timeline and type label (`make_gtm_app`);
- the Allocation Pool card;
- the Call Sheets' stage line (`make_launch_sheets.py`, `brief_facts.py`, rep-facing, so it merges after the 5:37 PM refresh, D-062);
- `scripts/process_audit.py`.

`make_gtm_app.timeline()`'s own calculation is deleted, not kept as a fallback. With no record, the cell shows the
gate's `why_none`.

## 3. One function

`facts.financing_need(step, step_on)` and `facts.need_step(row, today, plat_on)`, already on the branch, extended with
the est./recorded flag and the source field. The gate calls them. No other script carries the call-window medians: the
alignment check fails if one returns.

## 4. Recomputed every run, never stale on a page

The gate runs in every Data refresh and the morning run, so `days` is recomputed each time. A page refuses a timing
whose `computed_at` is not from today's gate run. `refresh_today.py` lists it under BEFORE YOU PUBLISH, as it does for
other stale inputs.

## 5. No usable date: say why, and queue the gap

- The cell shows `why_none` ("lots bought 2026-10-15, no plat date"; "plan approved, approval date not on record"),
  never "—".
- The lead goes on `processing-todo.csv` as check "timing data", owner Keenan's feed (data-gap queue), with the field
  that is missing.
- Today: 3 such leads (Grand Homes, Cates, Dickerson, all lots bought), plus every held "no date on record" lead.

## 6. Golden cases (from the 2026-12-22 gate run; run on every build)

| Lead | Expected step | Expected days (12-22) | Kind |
|---|---|---|---|
| `pl:S-48121-02620` First Texas · Sutton Fields East Ph 2 | Plat recorded 2026-07-28 | −27 | Construction |
| `pl:S-48491-00134` GFO Home · Lariat Secs | plat, gate "13 days past first permit" | −13 | Construction |
| `pi:11529161` Lariat Section 12A (Radar lead) | as its lead row | −13 | Construction |
| `pl:S-48121-02416` William Ryan · Tradition Central Ph 3B | plat, gate "88 days to first permit" | +88 | Construction |
| `pl:S-48085-04339` William Ryan · Ten Mile Creek Ph 2 | Plat recorded 2026-07-28 | −27 | Construction |
| `pl:land:stewart-estates-ph-2` Moody · Stewart Estates Ph 2 | Plat recorded 2026-04-03 | −143 | Construction |
| `cl:S-13015-00006` KM Homes · Heritage River | none: lots bought 2026-08-19, no plat date | no days; why_none says so | Construction |
| `pl:S-48121-02624` Grand Homes · Grand Oaks Ph 1A | none: lots bought 2026-10-15 | no days; why_none | Construction |
| `pi:10017471` CEDA · White Oak Terrace replat | plat, gate "66 days to first permit" | +66 | Construction |
| `pl:S-37101-10008` Archer's Park Ph 2 (no-date lead) | none: "no date on record" | no days; why_none; on the data-gap queue | — |

Each case also asserts that the Radar row, the trace row and the gate row carry the same record. Days are pinned to the
2026-12-22 run date in the test fixture, so the cases do not drift.

## 7. check_run "timing": contradictions fail the build

The build fails when any of these holds:
- the gate passed Timely with a dated step, but a page shows no days or no kind;
- a page's kind disagrees with the gate's step (a plat or lot purchase shown as Development);
- a page shows days that differ from the record's;
- a lead has no `timing` record and no `why_none`.

Level "app": it stops the publish, because a wrong Timeline misleads Ryan's approval.

## Tests before go (worktree, D-091 rule 6)

1. The golden cases pass. Planting a wrong kind in one case fails check_run "timing".
2. Rebuild the Radar, Pool and Call Sheets on a copy of the day's run: zero rows where any page differs from the gate
   record. Zero "—" cells.
3. Gate steps are identical to main's on every row (timing is added, no gate decision changes). The 12-22 rehearsal
   already showed 0 differences on 871 rows.
4. `process_audit.py` trace carries the record and `days_filing_to_sheet` (design-one-step-approval §15).
