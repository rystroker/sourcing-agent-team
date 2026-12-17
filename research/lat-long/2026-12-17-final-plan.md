# Area search (lat/long) in the gates: FINAL plan (room 3 of 3)

Room: Systems Engineer (SE3, data platform reliability, mortgage servicing), Real Estate Data Analyst (RE3, county
records and plat mapping, Southeast and Texas), GTM Strategist (GTM3, scaled a builder-lending team from 2 to 20 reps).
Simulated roles, not people. Read: `plan-r2.md`, `plan-r1.md`, `research/lat-long/2026-12-17-coordinates-for-gates.md`,
`runs/2026-12-17/dryruns/latlong-25/area-search-results.csv`, `data/sheet-2026-12-17/consolidated.csv` (634 rows),
`runs/2026-12-17/gates.json` (807 leads), `scripts/gates.py`, `data/decisions.csv`, `ryan-principles.md` (2026-12-16/17),
and one read-only Elementix `get_coverage` call (NC + GA, 2026-12-17). No repo file changed.

**Recap. Decided:** room 2 was right to start from Keenan's loan check, but built on two wrong facts.
(1) Gate 4 holds nobody today (D-051: no address passes, flagged). (2) The leads the area search can actually free are
the 63 held at "Entity named", and they are mostly plan-filed sites in Charlotte and Wake, not Houston master-plan
sections. So the plan shrinks to: **a loan second opinion from Keenan's sheet (zero calls) + a deed sweep for the
63 Entity-named holds.** **Open:** 4 decisions for Ryan (end of section 2).

## The facts that reshaped room 3 (all checked today, read-only)

| Fact | Number | Source |
|---|---|---|
| Gate 4 (`not_financed`) holds | **0** of 807 (287 pass, 520 flag). 69 pass "NO ADDRESS" under D-051 | `runs/2026-12-17/gates.json` `by_gate` |
| Where leads are held | timely 536 · homebuilder 149 · **entity_named 63** · project 31 · Ready 25 · Pool 3 | same, `step` |
| The 63 Entity-named holds, by county (54 joined to the sheet) | Mecklenburg 29, Wake 12, Orange 3, Durham 2, Harnett 2, Harris 2, Fort Bend 1, Galveston 1 | consolidated.csv |
| …by stage | Plan filed 40, Plat in review 4, Plat recorded 3, other 7. All 54 in a call window; 50 pass the lot-count gate | consolidated.csv + gates.json |
| …already in the 25-lead test | 19 of 63; 7 of those 19 "would qualify more" (37%). **44 untested** | dryrun CSV × gates.json |
| …with a Keenan "loan on the site" reading | 29 of 54; about 7 name a company borrower (rough name-pattern count): a free first lead on who holds the site | consolidated.csv `loan_check_reason` |
| Keenan's site-loan reading vs our passing gate 4 | 123 of 190 joined rows where our gate 4 passes carry Keenan "loan found" or "loan on the site but unsure"; **6 are Ready (4) or Pool (2)** | join on `lead_id`, else `site_code` (approximate: one site can join several builders) |
| Keenan `latest_loan_on = "n/a in county"` | 202 rows in 7 counties, but his site check still finds loans there: 25 "loan found" (Johnston 14, Wake 5, Collin 3, Denton 3) and 33 more "loan on the site" | consolidated.csv |
| Elementix coverage, Wake | **Live**, 1,935,755 docs, latest recording 2026-12-10 | `get_coverage` 2026-12-17 |
| Elementix coverage, Forsyth GA | Live, 416,953 docs, latest 2026-12-10, but only 30,483 AI-extracted (about 7%) | `get_coverage` 2026-12-17 |
| Engine leads passing on the Wake "no mortgage records" rule | 16 | gates.json |
| Outlines > 100 acres | 131 (64 Building homes, 35 Stalled): out of scope anyway | consolidated.csv |

## 1. Final room: what we cut, changed, kept

| Item (room) | Verdict | Why (one line) |
|---|---|---|
| Keenan's loan columns as a second source for gate 4 (R1) | **Kept, re-aimed** | It unblocks nothing (gate 4 holds 0); its value is safety: it catches site loans our CLEAR / NO ADDRESS / Wake passes missed (6 Ready/Pool today). Flag, never hold |
| "Clear + n/a in county → NO DATA" (R3), n/a-county coverage sweep (R4, room 2 decision 3) | **Cut** | Keenan's site check finds loans in those counties; "n/a" is some other field's state. Ask Keenan what it means (handoff) |
| Wake "no mortgage records" rule | **Changed → decision 3** | Elementix Wake is Live to 2026-12-10, and Keenan reads 18 Wake site loans. The rule is stale |
| Doc read of `loan_url` for "research further" (R2) | **Kept, narrowed** | Only for rows where the two sources disagree (184 "loan on the site"; not the 136 "builder loan elsewhere in the county") and only through the existing four checks |
| Party discovery by deed sweep (room 1 core, R11) | **Kept, re-scoped** | Only for Entity-named holds (63), the one gate an area deed can answer: D-054 itself says "returns when a lot deed records the buyer" |
| Holdout of 30, 12 Houston (R10) | **Changed** | The population is 44 untested Entity-named holds, mostly Charlotte/Wake. Test all 44; no sampling, no stratifying |
| Red flag, section-text match, lot-banker list, takedown counting (R5, R6, C3, C10) | **Cut** (parked) | Built for platted master-plan sections; 3 of 54 held leads are plat recorded. Revisit only if Houston holds grow |
| Distinct-APN construction-loan coverage ÷ lots (R7), area mortgage sweep, `area_loan_kind` typed decision (C6) | **Cut** | No new loan sweep at all. Loans stay with the existing loan screen and D-032 |
| `area_builder_match` typed decision (C8) | **Cut** | Gate 0 only needs "a company is named". The deed grantee/grantor is a recorded fact with a link; gate 2 (homebuilder + web check) already judges whether it is a builder or developer |
| Polygon query fallback, hull, Douglas-Peucker (C17, R12 fallback) | **Cut** | bbox + 30 m, then point-in-polygon in code on the full outline when one exists; else the `outline_acres` box |
| `area_geom.py` checks (R13) | **Kept, minimal** | Inside the classify script: lat/lon in range, ring closed, area > 0. No GEOM_FAR tuning |
| Import `site_outline_geojson` (R2 chunk 2) | **Kept** | Needed for the point-in-polygon filter; one-line change to `import_consolidated.py` DROP |
| Privacy: individuals as `party_kind=individual`, no name; `check_run.py area_privacy` (C14, R19) | **Kept** | Ground rule. The 2026-12-17 dryrun CSV is already name-free in its only commit (`08adb0ce`): no redaction chunk needed |
| Raw store keyed by doc id, facts a pure function of raw + rules hash (C16) | **Kept** | One writer per fact: only the classify script writes `area_*`; never `builder`, `builder_entity`, `lots` (D-050) |
| Frozen fixture for tests (C15) | **Kept** | Built from chunk 2's 44 leads + the 19 already tested |
| HubSpot read-only match of the found company (R16) | **Kept** | Already done by gate `contact_on_file`; no new code, measured only |
| Cutover rule (C23: 40 leads reviewed) | **Changed** | Population is ~63: 3 consecutive shadow runs, every diff explained, every area-named pass hand-checked |
| Recheck 30/90 days (C19) | **Changed** | Entity-named holds only, every 14 days (incremental `dateStart`, 30-day overlap). They return the day a deed records |
| Daily cap 150 calls (R18) | **Changed** | ≤ 60 area calls a day; a full cycle of 63 leads × median 6 ≈ 380 calls, spread over the 14 days |
| Nationals hidden (room 1 decision 2) | **Kept → decision 4, conditional** | Asked only if chunk 2 finds ≥ 3 national builders named on held sites |
| Buyer-financed builds as intel only (R8) | **Kept** | Ground rule 3 already decides it |
| Lift read descriptive until ≥ 150 dealt (R17) | **Kept** | 63 leads cannot show lift |
| Keenan handoff (R22) | **Kept, rewritten** | Three questions: what "n/a in county" means; can a section outline be added; take a weekly disagreement file |

## 2. THE FINAL PLAN

### Goal

Free more in-window projects for reps, safely. Two moves: (1) use Keenan's site-loan reading as a second opinion so a
project with a loan on its site never reaches Ryan's approval looking CLEAR; (2) for the 63 leads held because no company
is named on the filing, read the recorded deeds on the site (Elementix, read-only, no unlocks) and name the company that
owns or buys it, with a dated link. Everything else from rooms 1 and 2 waits until these two show results.

### Diagram

```
Signal Explorer row (consolidated.csv)
   │
   ├── Move 1: LOAN SECOND OPINION (zero Elementix calls)
   │     our gate 4 = CLEAR / NO ADDRESS / Wake pass
   │     + Keenan "loan found" or "loan on the site but unsure"
   │        └─► UNCLEAR (flag, never hold) ─► four checks on Keenan's loan_url ─► CLEAR / UNCLEAR / LOAN IN PLACE
   │                                                                └─► weekly keenan-feedback-<date>.csv
   │
   └── Move 2: SITE DEED SWEEP (only leads held at Entity named, in call window)
         outline (point-in-polygon) › outline_acres box › 300 m point box
         list_transactions deed, bbox + 30 m, dateStart = first filing − 36 months, scope=count, then ≤ 25 rows
           └─► data/area/raw.csv (key doc_id; individuals = party_kind only)
           └─► area_classify.py ─► data/area/facts.csv: company named on a site deed? which, role, date, link
                 └─► gates.py gate 0 passes, flagged "named by a site deed (Elementix <date>): confirm"
                       └─► gate 2 (homebuilder + web check) and the rest, unchanged
```

### How it works

- **Move 1** is a join in `gates.py` (Signal Radar thread), not a sweep. Precedence for gate 4: our address check ›
  our four-check read of Keenan's `loan_url` › Keenan's own reading. A disagreement never holds a lead; it sets
  UNCLEAR, which puts it in the Allocation board's Priority UNCLEAR group with the lender shown. Lead Verify Triage
  runs the four checks (who, where, still open, kind) on the named document; the result is recorded the usual way
  (lead-loan-checks CSV). Keenan's sheet is never edited; disagreements go to him in a weekly file.
- **Move 2** runs only on leads held at `entity_named` with a call window set. The pull is verbatim (pull-queue pattern,
  `reference/area-pull-queue.json`); the stdlib script classifies. A company counts as "named" when it is grantee or
  grantor of a deed whose point falls on the site (inside the outline, or inside the box when no outline), dated in the
  look-back. Individuals are counted, never named. The company then faces gate 2 like any filing-named company: a land
  investor or national is held there, not let through. No lot count ever comes from deeds (D-050).
- **Rules** live only in `rules/prioritization.json` (`intake.gate_engine.keenan_loan_source`, `intake.area_search`:
  scope, look-back, box sizes, caps, recheck days), each logged with `rules_log.py --add`, Ryan's words and the eval
  score before and after.

### Execution chunks

| # | Chunk | Owner | Depends | Done when | Target |
|---|---|---|---|---|---|
| 1 | **Loan second-opinion dry run + Keenan handoff.** Join Keenan's `loan_check`, `loan_check_reason`, `loan_url` to `gates.json` (lead_id, else site_code + builder); list every lead where our gate 4 passes and Keenan reads a site loan, Ready/Pool first; count the 16 Wake-rule passes with a Keenan Wake site loan. Draft the one-page Keenan handoff (3 questions above) | Main trunk | — | `runs/2026-12-18/dryruns/keenan-loan-join/disagreements.csv` + 5-line note; `research/lat-long/keenan-handoff-2026-12.md` ready for Ryan to forward. No rule changed | 2026-12-18 |
| 2 | **Deed sweep by hand on the 44 untested Entity-named holds.** Deeds only, bbox from outline/acres/point, look-back as above; per lead: company named (yes/no, role, link), calls used, wrong-site risk. Start with the ~7 whose Keenan site loan names a company borrower | Lead Verify Triage | — (runs alongside 1) | `runs/<d>/dryruns/entity-named-deeds/` (individuals as counts only); go/no-go G2 reported in Ryan's format | 2026-12-22 |
| 3 | **Rules + engine, loan side** (after decisions 1 and 3): `keenan_loan_source` and the Wake rule in `rules/prioritization.json`; `gates.py` maps disagreements to UNCLEAR; `--test` cases for each mapping | Signal Radar thread | 1; decisions 1, 3 | `rules_schema.py` and `check_run.py` pass; logged with Ryan's words; gates-diff explains every changed lead; CLAUDE.md "Loan screen" Wake line updated if decision 3 = A | 2026-12-23 |
| 4 | **Four-check reads of the disagreements**, Ready/Pool first, then in-window; weekly `research/lat-long/keenan-feedback-<date>.csv` | Lead Verify Triage | 3 | Every Ready/Pool disagreement read within 1 business day; the rest within 5 | 2026-12-30, then weekly |
| 5 | **Build the deed sweep** (only if G2 = go and decision 2 = A): stop dropping `site_outline_geojson` on import; pull spec `schemas/pulls/area-deeds.csv.json`; `scripts/area_classify.py` (stdlib: bbox, point-in-polygon, minimal geometry checks, roles, privacy); fixture `evals/area-search/` from the 63 leads; `check_run.py area_privacy` | Lead Verify Triage (pull, script) + Main trunk (import) | 2; decision 2 | `area_classify.py --self-test` reproduces the hand results for all 63; deterministic on (raw, rules hash, bounds hash) | 2026-12-31 |
| 6 | **Engine reads area facts at gate 0**, shadow then live | Signal Radar thread | 5 | G3 met; then `intake.area_search.mode = live` logged | shadow 2027-01-04, live 2027-01-07 |
| 7 | **Daily recheck + rep line.** Morning run re-sweeps each Entity-named hold every 14 days (≤ 60 calls/day on the meter). Call sheet / brief line: "Named by a site deed (Elementix, <date>): <company> [link]. Confirm on the call." Rendered by `brief_facts.py`; no opener; no individual's name | Morning run (recheck); Outreach Prep / UX Lead (line) | 6 | No in-window Entity-named hold older than 14 days unswept; UX Lead passes the wording | 2027-01-08 |

```
1 Keenan join ──► decisions 1, 3 ──► 3 rules+engine ──► 4 four-check reads (weekly to Keenan)
2 hand sweep (44) ── G2 go + decision 2 ──► 5 build ──► 6 shadow ─G3─► live ──► 7 recheck + rep line
```

Fastest value: chunks 1 → 3 put a true loan reading on the 6 Ready/Pool leads before Ryan approves them, with zero
Elementix calls, inside a week.

### Go / no-go gates

| Gate | When | Go if | If no-go |
|---|---|---|---|
| G1 | after chunk 1 | Always goes to Ryan as decision 1 with the count; no threshold (it is a safety check, cost 0) | — |
| G2 | after chunk 2 (2026-12-22) | ≥ 11 of 44 (25%) get a company named on a site deed with a link, AND 0 wrong-site on re-check of every named one, AND median ≤ 6 MCP calls per lead (cap 12) | Stop Move 2. The deed sweep stays a hand tool for Lead Verify Triage; chunks 5–7 are dropped. Report in 3 lines |
| G3 | shadow, 2027-01-04 to 01-06 | 3 consecutive runs, every gates-diff row explained, every area-named pass hand-checked correct | Stay in shadow; fix; re-run |

### Measures (first read 2027-01-08, review 2027-01-31)

| Measure | Target | Source |
|---|---|---|
| Ready/Pool leads with an unread Keenan site-loan disagreement | 0 after 1 business day | `disagreements.csv` vs lead-loan-checks |
| CLEAR later found financed (site construction loan) | ≤ 5% | lead-loan-checks + `engage_checks` |
| Keenan vs our reading agreement, rows both read | report; < 85% → review with Keenan | `keenan-feedback-<date>.csv` |
| Entity-named holds released by a site deed | ≥ 25% of those swept | `data/area/facts.csv` + gates.json |
| …of those, reaching Ready (passing gate 2 and the rest) | report by 01-08; ≥ 5 by 01-31 | gates.json |
| Wrong company on hand check | 0 | `evals/area-search/handcheck-<date>.csv` |
| Elementix calls per lead swept | median ≤ 6, cap 12; ≤ 60 a day | session meter + `data/area/calls.csv` |
| Project submissions from area-released builders | descriptive only until ≥ 150 dealt | HubSpot, Scoreboard |
| Individuals' names in any area file in git | 0 | `check_run.py area_privacy` |

### Decisions for Ryan (repeatable patterns only; one at a time, in this order)

1. **When Keenan's sheet shows a loan on a project's site and our check says CLEAR (or no address).**
   A: the project shows UNCLEAR (flag, never a hold) until the loan is read with the four checks; disagreements go to
   Keenan weekly. B: show his reading as a loan-intel line only; our CLEAR stands. C: ignore his reading.
   **Room's pick: A.** It is a dated county record via Keenan's sheet (ground rule 4), costs 0 calls, and 6 Ready/Pool
   leads carry such a reading today.
2. **A company named on a recorded deed on the site, when the filing names no company** (asked after G2, with the
   chunk 2 numbers). A: it passes the Entity-named gate, flagged "named by a site deed: confirm"; gate 2 still decides
   builder or developer. B: only a lot deed dated after the filing counts (D-054's literal wording). C: no; the filing
   only. **Room's pick: A.** Gate 2 and the web check already stop land investors; B would miss plan-filed sites, which
   are 40 of the 54 held.
3. **Wake County loan rule.** A: retire "Wake has no mortgage records"; Wake runs the same loan check as every county
   (16 leads pass on the old rule today). B: keep it. **Room's pick: A.** Elementix shows Wake Live to 2026-12-10
   (1.9M documents) and Keenan's check reads 18 Wake site loans. Changes the CLAUDE.md Loan screen line.
4. **National builder named on a held site** (asked only if chunk 2 finds ≥ 3). A: "Not a target: national builder",
   hidden like commercial; the developer selling it lots passes labeled Developer (D-055). B: treat like any builder.
   **Room's pick: A.** A national is not our borrower.

Dropped from earlier rooms' lists: red flag (room 2 decision 4), lot bankers (room 2 decision 2), n/a-county coverage
(room 2 decision 3), buyer-financed builds (room 1 decision 4: ground rule 3 already decides).

- [ ] Main trunk: chunk 1, Keenan loan join + handoff draft (2026-12-18)
- [ ] Lead Verify Triage: chunk 2, deed sweep on the 44 untested Entity-named holds (2026-12-22)
- [ ] Ryan: decision 1, after chunk 1's count (2026-12-18)

## 3. Corrections (wrong facts or ids in rooms 1 and 2)

| # | Earlier claim | Correct | Checked in |
|---|---|---|---|
| 1 | Room 2: "Gate 4 sees only our address check, so 'no address' holds 75 leads"; measure "≥ 50% of the 75 resolved"; "moves leads this week" | Gate 4 holds 0 of 807. D-051 (2026-12-16) passes no-address leads flagged: 69 pass "NO ADDRESS" at gate 4, 16 read "n/a" at gate 5. Keenan's check is a safety add, not an unblock | `gates.json` by_gate; `scripts/gates.py` lines 82–88 |
| 2 | Room 2 R3/R4: "Keenan's loan source is n/a in 7 counties (202 rows); a clear there is absence of evidence" | `latest_loan_on = n/a in county` does not stop his site check: 25 "loan found" and 33 "loan on the site" in those counties. Meaning of the field: ask Keenan | consolidated.csv |
| 3 | CLAUDE.md "Wake County has no mortgage records"; room 1 C13 | Elementix Wake: Live, 1,935,755 docs, latest 2026-12-10 | `get_coverage` 2026-12-17 |
| 4 | Room 1: "Forsyth GA has no Elementix coverage" | Live, 416,953 docs, latest 2026-12-10; only about 7% AI-extracted, so parties/amounts are thin. Coverage is thin extraction, not none | `get_coverage` 2026-12-17 |
| 5 | Room 2: holdout 12 Houston, "Houston is where the money is" for party discovery | Entity-named holds: Mecklenburg 29, Wake 12, Houston-area 4 (of 54 joined); 40 are Plan filed, 3 Plat recorded | consolidated.csv × gates.json |
| 6 | Room 2 R2: "346 research-further rows already name the candidate loan" | 300 of 346 have `loan_url`; 184 are "loan on the site but unsure", 136 are builder loans elsewhere in the county (not the site), 26 have no location | consolidated.csv |
| 7 | Brief / room 2: D-056 = "allocated projects skip Ready" | D-056 = an undone approval is recorded "Retracted". "A project allocated to a rep now or before is never re-queued" is **D-053** | `data/decisions.csv` |
| 8 | "The ledger is the source of truth" cited as a decision | No D-id. It is Ryan's 2026-12-17 principle ("the ledger is the source of truth - it should be the source of truth"); nearest rows D-052, D-053. Cite the principle and date, or record it as a D-row on Ryan's yes | `ryan-principles.md` 2026-12-17 |
| 9 | Rooms 1–2: the 2026-12-17 dryrun CSV needs redaction | It holds no names, and its only commit (`08adb0ce`) is the redacted one | `git log` on the folder |
| 10 | Room 2: "Elementix MCP returned a Wake loan, so MCP coverage ≠ Keenan's coverage" | Keenan's own sheet shows the same Wake loan (pi_raleigh:1454113, Town Bank $4.2M, "loan on the site but unsure"); the sources agree; the "n/a" field misled | consolidated.csv |
| 11 | Engine size | The engine has 807 leads (pl 268, cl 225, pi 210, pi_raleigh 96, 8 other); the sheet has 634 rows, of which 518 join | gates.json |

## Go/no-go G2 result (2026-12-17): NO-GO
Deed sweep on the 44 untested "Entity named" holds (runs/2026-12-17/dryruns/entity-named-deeds/results.csv):
2 name a company on a site deed (both Lennar Carolinas LLC, a national builder: Shaw Ridge III, Courtyards at Oak
Grove II), 21 no company tied to the site, 21 no location at all (now held at the Address gate, D-058). Target was
≥ 11 of 44. Median 2 calls per searched lead. Chunks 5–7 (build the sweep for gate 0) are not started.
