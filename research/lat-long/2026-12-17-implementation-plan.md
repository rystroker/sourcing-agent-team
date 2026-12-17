# Area search (lat/long) in the gates: implementation and execution plan

Ryan, 2026-12-17: "a. but refine the implementation. how would the systems engineer, a real estate data analyst and
the gtm strategist create an implementation and execution plan. Send them into a room and force them to think through
every step and strategy". Evidence: the 25-lead test (`2026-12-17-coordinates-for-gates.md`,
`runs/2026-12-17/dryruns/latlong-25/area-search-results.csv`): 6 firm, 3 partial, 3 hidden loans, 2 builder red
flags, 16 no help. The three voices are simulated roles, not people. The real estate data analyst is a new voice, not
yet on the expert panel.

## The room: where they started, where they disagreed, what they settled

| Question | Systems engineer | Real estate data analyst | GTM Strategist | Settled |
|---|---|---|---|---|
| What is the site area? | One geometry per project, from one source | A box around a point catches neighbours (16 of 25 no help); use the parcel outline | Fix the 16 first: they're the waste | Site polygon from `site_outline_geojson` (simplified to ≤100 points). Fallback: a box from `outline_acres`. A filing point or geocoded address gets a small box, marked low confidence |
| Who reads Elementix? | A script, not a model: same answer every day | Classifying lot vs land vs home sales needs rules, not guesses | Cost per lead matters | An agent pull copies raw rows (like the parcel pull: no judgment). A stdlib script classifies with written rules. Two steps, two files |
| What do we keep? | Keys, counts, links; nothing personal in git | Individual buyers matter only as counts | — | Company names and Elementix links only. Individuals are counted ("7 sales to individuals"), never named |
| When is a builder "on site"? | One rule, testable | ≥3 sales of new homes or lots to individuals by a company = builder. ≥3 lot or land sales to companies = developer. A company buying lots from a developer = builder taking down lots | Developers pass (D-055) | Analyst's thresholds, in rules `intake.area_search` |
| What is "open" for a loan? | Data says null = open | Null `loanStatus` only means no satisfaction recorded; check maturity too | — | Open = no satisfaction and maturity not passed. Kind from loan purpose plus amount vs deed price. Unreadable = UNCLEAR |
| Named builder absent from its site | A fact, not a verdict | Absent from all deeds AND other builders selling = strong sign of the wrong builder | Protect reps: Risewell and Gracepoint are already in the Pool | Flag first ("named builder not seen on site"), shown on the Lead gates page and the rep's brief. Hold only if Ryan chooses (decision 1) |
| County coverage | Never read "no data" as "no loan" | Forsyth GA returned 0 even unfiltered | — | Coverage check per county first (`get_coverage`). No coverage = n/a, never CLEAR |
| National builders found on site (NVR, D.R. Horton) | — | They're the real buyers on many plats | Not our buyer of capital; regional and local builders are | Label "national builder". Ryan decides whether they pass (decision 2) |
| Where does it run? | Same recorder as today; the engine decides | — | Daily, new or changed only | Fact columns merged through `verify_queue --merge`; the gate engine reads them. One-time backlog, then only new or changed leads |

## How it works (one lead)

```
Signal Explorer row ─► site area (polygon › acres box › point box) ─► Elementix: count, then rows
   deeds since first filing − 36 months · business mortgages · satisfactions
        │
        ▼  area_pull.csv (raw: doc id, date, type, company parties, amounts, purpose, status, link)
classify (script, rules intake.area_search)
        │
        ▼  area facts: area_owner · area_builder · area_builder_role · area_loan_result ·
           area_named_present · area_confidence · area_checked_on · area_bounds_hash
verify_queue --merge ─► gates.py reads them:
   gate 0 Entity named   passes when area_owner or area_builder is a company
   gate 2 Homebuilder     area_builder_role counts as one signal; named builder absent = flag
   gate 4 Not financed    area_loan_result when there's no address or no exact parcel
   gate 5 Theirs          area_owner tied to the builder through the registry
```

## Execution plan

| # | Chunk | Owner | Depends on | Done when |
|---|---|---|---|---|
| 1 | Import `site_outline_geojson` (geometry only) and simplify it to ≤100 points | Main trunk (import_consolidated.py) | — | 597 rows carry a polygon or a box; self-test passes |
| 2 | `rules intake.area_search` + schema: thresholds, look-back, page caps, coverage list | Signal Radar (rules owner) | Ryan's decisions 1–2 | Logged with rules_log, Ryan's words |
| 3 | Pull spec `schemas/pulls/area-pull.csv.json` + agent step (copies rows, no judgment) | Lead Verify Triage | 1 | Pull reproduces the 25-lead test |
| 4 | `scripts/area_classify.py` (stdlib): raw rows → area facts; self-test built from the 25 | Lead Verify Triage | 3 | The 25 classify as in the test file |
| 5 | Engine reads area facts (gates 0, 2, 4, 5), shadow mode, gates-diff | Signal Radar | 2, 4 | Diffs explained 3 days in a row (cutover rule) |
| 6 | Backlog: ~160 leads with coordinates and an open gap; Pool leads first | Lead Verify Triage | 3, 4 | All 160 have area facts |
| 7 | Daily: new or changed leads only (fingerprint + bounds hash) | Morning run | 5 | Waiting on data stays near 0 |
| 8 | Brief line for reps: owner, "builder seen selling lots here", red flag | Outreach Prep / UX Lead | 5 | Shown on the call sheet |

Order of the backlog (Strategist): (1) leads already in the Pool or a Rough, red-flag check first (Risewell,
Gracepoint), so no rep calls the wrong builder; (2) the 63 held at "Entity named": the biggest unlock; (3) the 75 "no
address" loan checks; (4) "no exact parcel" parcel checks.

## Measures (checked 2026-12-31)

| Measure | Target | Source |
|---|---|---|
| Leads moved past a gate per 100 area searches | ≥ 20 (test: 9 of 25) | gates-diff |
| Builder-on-site precision, by a hand check of 20 | ≥ 90% | evals/ |
| Red flags a rep or HubSpot confirms wrong | ≥ 1 of 2 known | rep feedback |
| Elementix calls per lead | ≤ 8 | session meter |

## Decisions for Ryan (one at a time)

1. Named builder not seen on its site, with other builders selling there: flag only, or hold?
2. National builders found on site (NVR, D.R. Horton, Lennar): pass, flag, or hold?
3. Start with chunk 1 (import the polygons) now?
