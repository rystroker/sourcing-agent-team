# Launch Monday 2026-11-30

Built Sunday evening at Ryan's ask ("I want the reps to have lists ready for tomorrow AM to start calling").

| Page | Link | Source |
|---|---|---|
| Game plan (Ryan's walkthrough) | https://claude.ai/artifact/7yuHdFryYs5x8bWPoMH8Ra | `game-plan.html` |
| Ben's call sheet (20: 7 warm, 13 in The Rough) | https://claude.ai/artifact/4Rvzwa6wTPMvf29goBZKDb | `ben.html` |
| Mike's call sheet (9: 1 warm, 8 in The Rough) | https://claude.ai/artifact/SEa7re7z2LZ8VCiSpHQsHi | `mike.html` |

Rebuild: `python3 -I scripts/make_launch_sheets.py` (reads `runs/2026-11-28/rep-dashboard/*callsheet*.json` and `fund-lines.json`).
Left out under the builder-in-doubt rule (Ryan, "c"): Clarity Homes, Peachtree Residential. Robuck's Houston plans were never on a rep list.
Checks: every builder has a phone on record; page scripts parse; funding lines checked row by row against the source fields; seven builders whose loans were never screened say "not checked", not "none".
Known gaps: Mike's list is 10 (phone-ready builders are the limit); nine more phone-ready builders on the master ranking are not dealt yet (City Choice, Ravenna, Mcgee Huntley are Chris Hubler's; NEW HOME INC, First America, Niblock, Profile, New Home Inc are Ben's; JW Collection is Mike's).

## Allocation meeting (Ryan, 2026-11-30)
| Page | Link | Source |
|---|---|---|
| The Rough allocation board (160 builders, every builder with a qualifying project, in call-window order; six bands: In the window 3, Just past the window 7, Infill builders 64, Between windows 3, No date on record 40, Probably too late 43; Ben keeps 6, Mike 2) | https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz | `allocation.html` |

Calendar: "The Rough allocation: Ryan, Ben, Mike", Monday 2026-11-30 10:00 to 10:45 am Eastern, on Ryan's calendar with the agenda; no attendees added (an invite is an email to a rep; Ryan adds them).
Pool = builders with a timely project whose owner goes blank (never replied, or no builder engagement since 2026-02-28), plus City Choice, Ravenna and New Home Inc (`extra-rows.json`, HubSpot read 2026-11-30). Not in the pool: First America Homes (company Disqualified), Niblock, Profile, JW Collection (no filing date).
After the meeting Ryan pastes the picks; the sheets are rebuilt from them and owner changes go to Ron (`owner-blank-ben.csv`, `owner-blank-mike.csv`).

Board build (2026-11-30, after Ryan: "let's show all builders, regardless of whether they have contact info"): order and groups from `runs/2026-11-30/dryruns/window-ranking/window-ranking.csv`; headline and time chart from the window-ranking project; 32 builders carry full history (rep call sheets and `extra-rows.json`), 128 carry contacts only from `board-hubspot.json` ("History not pulled yet"). Contact on record: phone 51, email only 11, no contact 13, not in HubSpot 85. The last two bands start collapsed. Not republished until the UX Lead has reviewed it.
