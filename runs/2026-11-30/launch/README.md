# Launch Monday 2026-11-30

Built Sunday evening at Ryan's ask ("I want the reps to have lists ready for tomorrow AM to start calling").

| Page | Link | Source |
|---|---|---|
| Game plan (Ryan's walkthrough) | https://claude.ai/artifact/7yuHdFryYs5x8bWPoMH8Ra | `game-plan.html` |
| Ben's call sheet (22: 15 warm, 7 Rough) | https://claude.ai/artifact/4Rvzwa6wTPMvf29goBZKDb | `ben.html` |
| Mike's call sheet (10: 4 warm, 6 Rough) | https://claude.ai/artifact/SEa7re7z2LZ8VCiSpHQsHi | `mike.html` |

Rebuild: `python3 -I scripts/make_launch_sheets.py` (reads `runs/2026-11-28/rep-dashboard/*callsheet*.json` and `fund-lines.json`).
Left out under the builder-in-doubt rule (Ryan, "c"): Clarity Homes, Peachtree Residential. Robuck's Houston plans were never on a rep list.
Checks: every builder has a phone on record; page scripts parse; funding lines checked row by row against the source fields; seven builders whose loans were never screened say "not checked", not "none".
Known gaps: Mike's list is 10 (phone-ready builders are the limit); nine more phone-ready builders on the master ranking are not dealt yet (City Choice, Ravenna, Mcgee Huntley are Chris Hubler's; NEW HOME INC, First America, Niblock, Profile, New Home Inc are Ben's; JW Collection is Mike's).
