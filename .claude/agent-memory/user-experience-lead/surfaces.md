# User-facing surfaces (registry)

| Surface | For | Artifact | Source | Status |
|---|---|---|---|---|
| The Loop: start here | reps | https://claude.ai/artifact/22z3hY2dA6NEjmNj8jDfwV | runs/2026-11-28/loop-start.html | draft for Ryan |
| The Loop (explainer) | reps | https://claude.ai/artifact/P3kByiFnYRdfVLvrgdVuym | runs/2026-11-28/loop-page.html | draft for Ryan (call logging, row E, open) |
| The Loop: every path (the map, the index) | reps | https://claude.ai/artifact/79eJhp6utDWzT6EJMtpGZ7 | runs/2026-11-28/loop-map.html | draft for Ryan |
| Loop emails (defaults) | reps | https://claude.ai/artifact/5cTTpHWve51cP6koESj4Aq | runs/2026-11-28/loop-email-templates.html | draft for Ryan |
| Ben's dashboard | Ben | https://claude.ai/artifact/SQNJN6FwPUVT3wrmFFJAsH | runs/2026-11-28/rep-dashboard/ben.html | draft, sample data (My Rough, Why it's a diamond) |
| Comparable deals: dry run | Ryan | https://claude.ai/artifact/AHh4V5oRLa15epZxUqVVeD | runs/2026-11-28/comparables/comparables.html | review |
| Ron's Implementation Checklist | Ron | https://claude.ai/artifact/Y37WvchTty1dKB1tDcaXFA | runs/2026-11-28/loop-sequence-build-sheet.html | draft for Ryan |

## Gate check 2026-11-28: "The Rough" sweep (all pages republished to the same URLs, all keep the Draft for Ryan banner)
Changed: start page (Rough band is now the headline), explainer (+ link back to start, and loop-explainer-draft.md), every path (index label, links to start and details), Ben's dashboard (My Rough, "Why it's a diamond"), Ron's checklist and Loop emails (internal "hand dealt" -> "Rough set"; no builder-facing email text touched).
Check: vocabulary pass (no hand/tranche/dealt left in text; code keys hand/ben unchanged); look unchanged; 390 and 1100px, light and dark, no horizontal scroll; no pasting added; db rules unchanged, no data written.
| Voice | Line |
|---|---|
| New rep | Pass: the start page says what a Rough is and when the next one comes, in the first screen. |
| Seasoned rep | Pass: no new clicks; one extra line per builder row. |
| Sales manager | Pass: one name for the 25 across every page; no change to what he sees on progress. |
| Admin (Ron) | Pass: nothing to paste; wording only. |
| Systems coordination | Flag: "Why it's a diamond" shows the loan part only if the row carries `noLoan:true`; today's `hand/ben` rows have no loan-screen field, so it is omitted. The daily run must write `noLoan` from the loan screen to show it. |
