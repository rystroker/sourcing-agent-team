# Panel brief: gate cleanup proposals (2026-12-17)

Asked by Ryan: "run the systems engineers suggested improvements by the expert panel".
Mock: https://claude.ai/artifact/7KuFgkc1XtA16w7oQ6zt1L (not in force). Nothing here is applied.

## Today's facts (runs/2026-12-17/gates.json, 808 leads; pool.json, 894 projects)
- Gate order (rules/prioritization.json intake.gate_engine.steps): entity_named, timely, homebuilder, project,
  not_financed, theirs, contact_on_file, approval, paid_lookup, hubspot, owner_set, enrolled. Outcomes: pass / flag (passes, noted) / held.
- First gate holding each lead: timely 537, homebuilder 148, entity_named 63, project 31, waiting on approval 29.
- Per gate on all 808: entity_named held 63; timely held 537; homebuilder held 269 / flag 169; project held 212 / flag 12;
  not_financed pass 289 / flag 519 (444 of the 519 = "loan screen not run"; the screen runs only in the call window);
  theirs held 4 / flag 254; contact_on_file flag 450.
- Top Timely holds: not in a call window 119; infill, no filing in its window 89; already building (permits) 58; stalled on county record 50; already building (Keenan's tab) 49.
- Homebuilder holds: builder not confirmed after research 81; no website found 50.
- pool.json: offer_yes 0; holds incl. "your approval" 9 (projects) vs gates.json 29 waiting (leads).
- rules/priority-framework.md (99 lines) is read by scripts/strategist_status.py only, not by the ranking scripts.
- Holds such as "returns when the filing changes" (D-049) carry no re-check date.

## Rules in force that bear on this
- CLAUDE.md ground rule 3 / D-032: p_financed can only lower or drop a row; a site-tied construction loan >= 0.85 drops it;
  a project leaves the list only when open construction loans on its own lots cover >= 75%. Lot, land, A&D loans and bank lines are flags.
- Loan screen runs only when a project is in its call window; unscreened rows cannot fill a Rough slot (check_rough_screen.py).
- D-047 no single-builder calls; D-048 gate engine is the only path; D-052/D-053 one door, one table; D-054 Entity named first gate;
  D-055 developers pass as Developer; D-035 no lead enters the Pool until HubSpot holds company, contact and Lead.
- Theirs gate = parcel owner tied to the builder (land developer may hold the lots).

## The six proposals (systems engineer)
1. Count projects only: one number on every page (no lead counts).
2. Signal Explorer is the one source of project facts; the Project ledger (data/events/funnel.csv) only logs history.
3. Timely goes first (it holds 537 of 808; Entity named, first today, holds 63).
4. Not financed, Theirs and Contact on file stop being gates and become flags on the rep's card (12 steps -> 9).
5. Ranking settings live only in rules/prioritization.json; priority-framework.md explains, drives nothing.
6. Every held project gets a re-check date (returns on the date or on a new filing).

## Standing findings (expert-panel.md "What we already know"; research/FINDINGS.md)
- Builder loan records with the builder's lot deed (91% of purchase loans within 14 days). research/stage-timing/findings.md s1.
- Builder-recorded plat 72 of 103: construction loan median 120 days after plat. Developer-recorded 31 of 103: loan with takedown, median 31.7 weeks after plat.
- 25 of 54 tract loans recorded before the plat. 61% of unsold builder lots have no loan anywhere ("no loan" is a floor).
- Permit counts missing by county: sold > permitted on 862 of 2,102 platted projects.
