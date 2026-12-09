# Trust audit: Builder Coverage app (from Ryan's Dec 9 feedback)

## Context
Ryan, 2026-12-09: "use this feedback to plan a thorough audit given these Issues". Five issues reported in one day, one pattern: **the app trusted a name, an id, an address or a HubSpot stage without checking it.**

| Issue (Ryan, Dec 9) | What was trusted | Confirmed cause (HubSpot / files, read-only) |
|---|---|---|
| Riverway: address + 17 lots not the builder's; rep confused the builder | builder inferred "from our data" (parcel owner on other plan) | Lead pi:10020720; 2 other Riverway leads in ZIP 77080 already proven wrong from the plat PDF |
| JR Homes: headline Chateau, Ben called on McKee | top-ranked project = headline | Keenan's new lead (14 lots) outranked McKee (6); Lakefront Woods rolled into JR Homes but entity is William R Homes |
| TruForge: calls "not recorded" | company id set once, at Rough entry | HubSpot company 62139887013 (created Dec 4) holds Ben's 2 Dec 7 calls; Rough record has no id; 7 more Dec 7 builders same |
| Precision shown Engaged | HubSpot lifecycle | Workflow "New - 4. Lifecycle Stage - Engaged" set it 7 min after a "Left voicemail" call |
| Ben's Quick check answers missing | page said it saved | `engage_checks` collection empty |

Outcome: every builder a rep or Ryan can act on is checked on 8 points, problems are fixed by the right owner, and each check becomes a guard that fails the morning build instead of a rep finding it.

## Scope
About 70 builders: both Roughs (Ben 10, Mike 15), My Engaged Builders, Allocation Priority groups, Radar leads approved or sent to Allocation. Read-only throughout: no HubSpot write, no Elementix unlock, no message to anyone.

## The 8 checks
| # | Check | Pass when | How (reuse) |
|---|---|---|---|
| 1 | Identity | sheet builder, filing's legal entity and HubSpot company agree (or a mapped related LLC) | `data/sheet-*/projects.csv` builder vs builder_entity; Elementix `search`/`get_entity`; `scripts/match_hubspot.py` name match |
| 2 | Location | address is a real parcel, owned by the builder entity or related LLC, map point inside the county | Elementix `match_address` + `get_address_ownership` (count first); `reference/geo/county-shapes.json` |
| 3 | Lots and stage | lot count and stage match the filing source | Keenan's source column (plat tracker / case no.) vs card |
| 4 | Headline project | headline = project dealt on (`rough-state.json` key/site_code); every "other project" passes check 1 | `scripts/make_callsheets_from_picks.py` (`M.headline`), rough-state |
| 5 | HubSpot link | every card has the right company id; no duplicates | HubSpot company search by name/domain for blank ids; `scripts/pull_board_hubspot.py` pattern |
| 6 | Engagement truth | Engaged only with a logged reply, Connected call or meeting; list workflow-set lifecycles | HubSpot `crm_property_history` (lifecyclestage), calls/emails/meetings; dispositions in `scripts/pull_history.py` |
| 7 | Activity capture | Call Sheets' last action and loop dots equal HubSpot's calls/emails on the company | HubSpot calls/emails vs `runs/<d>/rough-loop-touches.csv`, build |
| 8 | Saves | every Save lands in the shared store (`engage_checks`, `picks`, triage) | ArtifactData read; ask Ben what the button said; one test save only on Ryan's yes |

## Steps
1. **Audit list** — new `scripts/audit_trust.py --plan --date <d>`: collects the ~70 builders from rough-state, board, My Engaged, Radar approved; writes `runs/<d>/audit/plan.json` with the HubSpot queries (pull-queue pattern, `scripts/pulls.py`).
2. **Run checks** — HubSpot one query per metric (saved TSVs under `runs/<d>/audit/raw/`); Elementix per address, count first; `audit_trust.py --build` grades pass / fail / unsure per check.
3. **Report** — `runs/<d>/audit/report.md` + `.csv`: one row per builder × 8 checks, severity (Critical = rep would call about the wrong builder/project; High = wrong status or lost touches; Low = cosmetic). Headline table for Ryan: counts by check and severity.
4. **Fix list by owner** — us (code: headline rule, daily id re-match, Engaged needs a logged connection, Radar address/identity check), Keenan (wrong builder roll-ups, addresses), Ron (lifecycle workflow, Precision back to Working, merges), reps (Quick check). Each fix needs Ryan's yes; HubSpot changes go on Ron's Friday list.
5. **Guards** — each check added to `scripts/check_run.py` (pattern: existing `check_*` functions + `CHECKS` list + self-test plant), so a failure blocks the morning build.

## Files
- New: `scripts/audit_trust.py`, `schemas/pulls/audit-*.json`, `runs/2026-12-09/audit/`.
- Later (fixes, after Ryan's yes): `scripts/make_callsheets_from_picks.py` (headline), `scripts/rough.py` (Engaged rule, id re-match), `scripts/load_approved.py` + `scripts/lead_triage.py` (Radar address/identity check), `scripts/check_run.py` (guards), `CLAUDE.md` Definitions (Engaged).
- Record: `.claude/agent-memory/gtm-strategist/ryan-principles.md` (Ryan's Dec 9 words and findings; draft entries are already written on branch `claude/address-check-2026-12-09`).

## Verification
- Known cases must fail their check: Riverway (1,2,3), JR Homes (4, and 1 for Lakefront), TruForge (5,7), Precision (6), Ben's answers (8). If any passes, the check is wrong.
- `python3 -I scripts/audit_trust.py --test` plants each known failure and confirms it is caught.
- `python3 -I scripts/check_run.py --test` passes with the new guards; `--date <today>` shows the guards failing on today's known problems until fixed.
- Spot-check 5 random "pass" builders by hand in HubSpot and Elementix.

## Deliverable to Ryan
One screen: findings by check and severity (table), the critical builders by name, the fix list with owners as checkboxes, then one decision at a time on fixes.

## Revised 2026-12-09 (Ryan: "double check this plan, how would you Improve It" → "go")
1. Same-day pass first: checks 1, 4, 5 on every card on both Call Sheets (done Dec 9: `scripts/audit_trust.py`, `runs/2026-12-09/audit/quick.md`).
2. Provenance map: every fact on a card (builder, project, address, lots, stage, Engaged, last action): source, refresh, verified or not.
3. Check 6 across all HubSpot: every company set Engaged by workflow "New - 4. Lifecycle Stage - Engaged" with no logged reply, Connected call or meeting; effect on the 20.7% engagement rate.
4. Saves first among the full checks: why engage_checks is empty; page shows "Saved ✓" only after a read-back.
5. Reps as detectors: a one-tap "Wrong info" flag on each card; ask Ben and Mike for other wrong cards.
6. Measure and repeat: error rate per check now; re-run Fridays with the guide update; sample 30 of Keenan's 253 builders for wrong attribution.
Also: check 3 is "unsure, ask Keenan" where no plat PDF is open; add a non-builder check (lenders in rep lists, e.g. Mandrake Capital Partners).
