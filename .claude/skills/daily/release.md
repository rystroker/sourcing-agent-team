# Release approvals (hourly, weekdays 8 am–6 pm ET)

Ryan, 2026-12-09: "lets just have a Approval Release button on that Signal Radar page". The button queues a release in
Ryan's private app db (https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S), collection `loan_requests`, a doc with
`kind: "release"`, `status: "requested"`, `ids` (approved lead ids), `at`. This runbook moves those leads to Allocation.
Call sheets do not change here: they change only in the morning run ("there's a difference between the sales manager
moving leads to the allocation page, and then the call sheets updating").

## 0. Is there anything to do? (stop here if not)
`ArtifactData` `list` on the GTM app, collection `loan_requests`. If no doc has `kind == "release"` and
`status == "requested"`, end the session at once: no other tool calls, no commit, no message.

## 1. Set up
- `git pull --ff-only origin main`. Today = US Eastern date. Read CLAUDE.md ground rules (no contact with anyone,
  HubSpot read-only, Gmail drafts only, every fact sourced).
- `ArtifactData` `list` collection `triage`; save `runs/<today>/radar-triage.json` as the daily SKILL describes
  (`{"pulled","source","docs":[{id, decision, builder, project, at, by}]}`).
- If `runs/<today>/lead-triage.json` is missing, run `python3 -I scripts/lead_triage.py --snap <newest lead snapshot> --date <today>`.

## 2. Loan check, then contacts (the daily SKILL's "Radar approvals" steps, for the released ids only)
- Each released lead with no result in `runs/*/lead-loan-checks*.csv` and an address or "lat, long": the Elementix
  loan check (four checks; open construction loans covering 75%+ of the lots → LOAN IN PLACE). Append to
  `runs/<today>/lead-loan-checks-<today>.csv` (`id,result,lender,checked_on,note`). No address → skipped (NO ADDRESS).
- A released lead with no phone or email on Keenan's tab or in HubSpot: Elementix contact lookup, within the 10-a-day
  cap enforced by `scripts/tool_guard.py`; write `runs/<today>/lead-contacts-elementix.csv`.

## 3. Load and rebuild Allocation
- `python3 -I scripts/load_approved.py --date <today> --merge` (merges only the loaded builders into today's files).
- Then rebuild the triage list so the Radar knows which leads were placed (Ryan, 2026-12-09: the page kept offering
  released leads as "Goes to Allocation on the next load"): `python3 -I scripts/lead_triage.py --snap <snap in runs/<today>/lead-triage.json> --date <today>`.
- Timestamps written to the db (`done_at`) come from the clock (`date -u +%Y-%m-%dT%H:%M:%SZ`), never typed by hand.
- Rebuild, the one way (systems plan step 5, "one build, no live patching"): `python3 -I scripts/refresh_today.py --date <today>`.
  It re-runs the saved pulls' builds, then make_launch_sheets → make_callsheets_from_picks → data_health → make_app, then
  `check_run.py` and `check_picks.py`. Picks are unchanged, so call sheets carry the same builders. Never edit a built or
  published HTML file. If it does not print "READY TO PUBLISH", do not publish: set the release doc to
  `status: "blocked"` with `result` naming the failure, commit, stop.

## 4. Publish and close
- Publish `runs/<today>/launch/app.html` to https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz and
  `runs/<today>/launch/gtm-app.html` to https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S (omit `capabilities`).
- `ArtifactData` `update` each requested release doc: `status: "done"`, `done_at` (ISO), `result` like
  "6 to Allocation · 3 need a contact · 1 stays (loan in place)" from `runs/<today>/radar-loaded.json`.
  Set each covered per-lead `loan_requests` doc to `status: "done"` with `result` and `done_at` too.
- `python3 -I scripts/funnel.py --sync --date <today>`.
- Commit `runs/<today>/`, `data/sheet-<today>/projects.csv` and `data/events/funnel.csv` to main with message
  "Release <time> ET: N to Allocation" and push (the same paths the morning run pushes).
