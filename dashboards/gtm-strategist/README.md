# GTM Strategist Dashboard (Ryan's morning view)

Page: https://claude.ai/artifact/4DS3Ynxqw8nUVD2kENpnak (a Dashboard artifact, edited through its store with ArtifactData).

**Job (Ryan, 2026-12-04):** Ryan's decision page, with data dates, very simple. Scoreboard and Flow (Avenue One Sourcing app) say how the team is doing; this page says what Ryan approves today.

## Current page (v1.1, 2026-12-04)
- Very top: the Avenue One blue bar, same as the Sourcing app (logo, "Sourcing", tabs). the four tabs match the app in order (Allocation, Call Sheets, Scoreboard and Flow link to the app (https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz) in a new tab); "GTM Strategist" is a light-yellow button at the far right, where the app has its Data health chip (Ryan, 2026-12-04). No Data health chip. Ryan, 2026-12-04: only Ryan has this page's link.
- Then: two lists from the `decisions` dataset (`v1.1/decisions.json`, uploaded as a fixed file):
  - **Your decisions**: only items with a Strategist recommendation; each with data date and source.
  - **HubSpot Implementation**: for Ron or others; Ron works it Fridays 3 pm ET. Status To do / Done / Blocked (who it waits on). Done items drop off the following Friday. An item goes on only after a read-only HubSpot check shows it is not already true.
- Below: the Builder Stage Radar copy, unchanged (data frozen at 24 Nov 2026).
- `v1.1/index.html` is the page's index.html as written 2026-12-04 (store version 8).
- Updating the lists: rewrite `decisions.json`, upload it as an asset, point `datasets/decisions` at the new blob (if_version), delete the old blob. Not yet in the morning run.

## Withdrawn (v1.0, 2026-12-02)
The seven-section build (`strategist_board.py`, the board files here) was withdrawn by Ryan ("I approved it by mistake"). Kept for reference only; not on the page.
