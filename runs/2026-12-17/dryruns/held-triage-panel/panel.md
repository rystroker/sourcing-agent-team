# Expert panel: Held at a gate view (2026-12-17)

Panel: 7 of 7 "agree with changes"; 0 disagree. Brief: brief.md (same folder). Voices: Builder CFO, Regional investment banker,
Builder CEO, Municipal filings officer, Land developer, Sales manager, Systems engineer (Sonnet, read-only).

| # | Suggestion | Voices | Kind | Effort |
|---|---|---|---|---|
| 1 | Show every failing gate per project ("also fails: …") and a per-group "clears alone" count; sort groups by it. Timely holds 537: 168 also fail a later gate (project 129, homebuilder 58); Stalled 28 of 75, old plat 23 of 40 | 7 of 7 | view | S |
| 2 | "Passed every gate" (9) is your approval click, not a rule change: own label, top of page | 5 of 7 | view | S |
| 3 | Split "Stays held" (473, 70%) into Final (not SF, under 5 lots, Forsyth case types, held name) and Returns-when (no company named, builder not confirmed, infill, out of window) with the trigger; merge the 3 "already building" groups (113) | 5 of 7 | view | S |
| 4 | "Already building" uses permit counts, a floor (sold > permitted on 862 of 2,102 platted projects, research/permits/permits-vs-sold.md); 3 of 5 permitted is finished lots (FINDINGS L10). Show lots remaining; apply "Building counts only under half permitted" | 4 of 7 | view now; rule check | M |
| 5 | Stalled (62): no data on record that stalled projects need capital; A&D 0 of 14 funded (FINDINGS C1). Research first (lot owner, deed and loan activity), then a rule question | 4 of 7 | relabel to research | S |
| 6 | Old plats (24) and past-window (15): split 12–18 vs >18 months (0 of 37 start after month 18, FINDINGS L4) and builder- vs developer-platted (developer takedown median 31.7 weeks, L2) | 3 of 7 | view, then rule question | M |
| 7 | "Web says not a homebuilder; Keenan says builder" (9) is a source conflict, not Keenan data | 4 of 7 | relabel | S |
| 8 | Columns: Entity type (Builder/Developer/Unknown, D-055), loan state (443 held rows never loan-screened), county | 3 of 7 | view | S |
| 9 | Trend vs yesterday per group (gates-diff.csv exists); export per Keenan group; time-to-clear | 2 of 7 | view | M |
| 10 | Yes/No per rule-change group with projected adds, logged to ryan-principles and rules_log | 1 of 7 | process | M |
| 11 | Systems: gates.py emits a reason code (regex on prose is unguarded); one source table (16 gate rows not in it); view hook in Keenan's app.js instead of string patches; held_groups in the daily run with a check_run guard (held + passed + left out = gate rows, Other = 0) | 1 of 7 | engineering | M |
