# Handoff: Sourcing App v1.2, 2026-12-06

Written because the Sourcing App thread hit its context limit (Ryan, 2026-12-06: "now I need to hand this off to a Sourcing App v1.2").
Read this first, then `CLAUDE.md`, then the newest entries in `.claude/agent-memory/gtm-strategist/ryan-principles.md`.

## Bottom line
- **Ryan said "Yes, ship it" to the Pass clean-up.** The ship is half done; finish it first (steps below).
- Work is on branch `pass-cleanup-2026-12-06` (pushed). `main` has everything else from this thread.
- Run date for the app is still `2026-12-04` (every script takes `--date 2026-12-04`).

## What the Pass change does (built, verified, all 11 checks pass)
- A builder picked "Pass" on Allocation leaves every group; a bottom line counts them (`scripts/make_launch_sheets.py`, `eb()` / `PS=98`).
- The GTM Strategist tab gets a "Friday clean-up: passed builders · N" card (`scripts/make_gtm_app.py`, `passed_section()`), read from
  `runs/<date>/launch/picks-snapshot.json`. Today: 4 (Olympia & Wright, Pinnacle Homes USA, Nest Homes, Better Path).
- The daily skill writes the snapshot from db `picks` before `make_app.py`; on Ryan's Friday word a pass is cleared by setting the pick to "".
- GTM tab colors now come from the kit tokens (no green).
- GTM decision D1 (`runs/2026-12-04/gtm-decisions.json`) no longer recommends the two passed builders (uncommitted edit; commit it).

## Finish the ship (Ryan already said yes)
- [x] 1a2 board HubSpot pull: done 2026-12-06 18:26 UTC. `runs/2026-12-04/raw/board-hubspot/*.tsv` + `launch/board-hubspot.json` written
      (83 builders; WEAVER HOMES not returned by HubSpot). Uncommitted. If more than ~1 hour passes, re-run it (`.claude/skills/daily/SKILL.md` step 1a2).
- [ ] 1a4 Elementix loan refresh for Priority projects (`scripts/board_loan_queue.py --date 2026-12-04`; SKILL.md step 1a4).
- [ ] Re-read db `picks` (ArtifactData list, url below) and rewrite `runs/2026-12-04/launch/picks-snapshot.json` if it changed.
- [ ] Rebuild: `scripts/ui_kit.py --test`, `scoreboard_page.py`, `flow_page.py`, `make_launch_sheets.py`, `make_callsheets_from_picks.py
      --out runs/2026-12-04/call-sheets`, `make_app.py` (all `--date 2026-12-04`). `scripts/check_run.py --date 2026-12-04` and `--test` must pass.
- [ ] Commit on the branch, merge to `main` (`--no-ff`, message cites Ryan 2026-12-06 "Yes, ship it"), push.
- [ ] Publish both apps **in the same response**, omitting `capabilities`:
      shared app `runs/2026-12-04/launch/app.html` → https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz ;
      private GTM app `runs/2026-12-04/launch/gtm-app.html` → https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S (never share this link).
      Read each artifact first if this session hasn't published it.
- [ ] After publishing: ArtifactData `list` on `picks` (shared app) shows the same 26 picks (Ben 11, Mike 11, Pass 4).
- [ ] Tell Ryan in his format (bold answer, ≤5 bullets, one checkbox next step).

## Open with Ryan
- D1 now says fill from SSC, Level Up, Newmark; hold Sangster. Ben has 4 open slots, Mike 3 (refill paused since 2026-12-03, waits on his picks).

## How Ryan works (short)
- First line = bold answer. ≤5 bullets, ≤150 words. Options as A/B/C with a pick. One question at a time. End with one checkbox next step.
- Branch for every change; before/after screenshots; publish and push to `main` only on his yes. Log his words in `ryan-principles.md`.
- Pull HubSpot before any republish. UX Lead gates presentation only. No number that isn't in HubSpot on the Scoreboard or dashboard.

## Where things are
- Component kit: `scripts/ui_kit.py` (tokens, CSS, `Kit` JS, map shapes). Shell: `scripts/make_app.py`; GTM app: `scripts/make_gtm_app.py`.
- Allocation: `scripts/make_launch_sheets.py`. Flow: `scripts/flow_page.py`. Call sheets: `scripts/callsheet_body.html`, `callsheet_shared.py`,
  `make_callsheets_from_picks.py`. Briefs: `scripts/brief_facts.py`. Project locations: `research/project-locations.csv`.
- Map taps: db `map_opens`, count goes in the Friday note only (daily skill).
