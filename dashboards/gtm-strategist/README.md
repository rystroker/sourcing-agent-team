# GTM Strategist Dashboard (Ryan's morning view)

**Since 2026-12-04 (Ryan: "go with A, but add the Radar as a Tab that only the GTM Strategist has"):** Ryan's page is a
private copy of the Sourcing app, https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S (only Ryan can open it). Tabs:
Allocation, Call Sheets, Scoreboard, Flow (the same module pages as the shared app, same run), Radar (Builder Stage Radar,
`radar/`, data frozen 24 Nov 2026) and the yellow GTM Strategist button at the far right (his decisions and the HubSpot
Implementation list). Built by `scripts/make_gtm_app.py --date <d>` to `runs/<d>/launch/gtm-app.html`; it imports
make_app.py and never changes the shared app. Republish: Artifact publish of that file to the URL above.
In lock step with the shared app (Ryan, 2026-12-04): make_app.py builds both; /daily step 1a publishes both; check_run.py "Ryan's private app in lock step" fails a run that does not. The Strategist writes runs/<d>/gtm-decisions.json each morning.
The Dashboard artifact below (4DS3Ynxqw8nUVD2kENpnak) is the previous home, kept until Ryan says otherwise.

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
