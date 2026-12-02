# GTM Strategist Dashboard (Ryan's morning view)

Page: https://claude.ai/artifact/4DS3Ynxqw8nUVD2kENpnak (a Dashboard artifact; these files are the copies of its page).
Content approved by Ryan 2026-12-02 (`ryan-principles.md`, "GTM Strategist Dashboard content approved"); steps 1-4 built 2026-12-02.

- Data: `runs/<date>/strategist-board.json` from `scripts/strategist_board.py`, uploaded as one file; nine datasets
  (`board_*`) read its parts through loaders. HubSpot deal counts (`hs_deals`) are a live query read with the viewer's access.
- Daily refresh (step 5, not wired yet; needs Ryan's OK and the Architecture thread, `daily.js` is theirs):
  build the board file, run `--check`, upload it to the artifact, point the nine `board_*` datasets at the new file, delete the old file.

**Withdrawn 2026-12-02** (Ryan: "I approved it by mistake"). The page is back to the Radar copy; these files are kept for reference only and are not on the page.
