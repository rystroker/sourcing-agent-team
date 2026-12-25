# Health check + app comments (weekdays 7:06 AM, 11:06 AM, 3:06 PM, 6:06 PM ET, into the main trunk thread)

Ryan, 2026-12-17 ("go", run queue chunk 3; ops audit `runs/2026-12-17/ops-audit/`): one scheduled check replaces the
6:17 AM publish check (task disabled, not deleted), the hourly comment sweep (this task, rescheduled) and every one-off
"verify it published" reminder. It runs in the main trunk thread, which is not the publisher (the Data refresh is), so the
check stays independent. 11:06 and 3:06 come just before the merge windows; 6:06 after the 5:37 PM Data refresh.
Read-only except the comment replies in step 5. Never publish, never fire a refresh to "fix" a check here without
saying so: an alert goes to Ryan on the one decision slate (D-061).

**From 2026-12-25 (D-118, one pipeline):** every Data refresh runs sections 2 and 3's queue, coverage and upload checks
itself and reports them (data-refresh.md "Health, in this run"). This task is needed at 7:06 AM (the morning run's
publish and the live pages) and for app comments; the 11:06, 3:06 and 6:06 runs can be switched off once two refreshes in a
row have carried a health line.

## 1. Set up
`git fetch origin main`; today = `TZ=America/New_York date +%F`. GTM app https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S,
Sourcing app https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz.

## 2. The run queue
`ArtifactData list` GTM `run_queue` with `out_dir`; `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --health`.
ALERT lines: a lock held 30+ minutes, a job queued 15+ minutes, a job blocked today. A queued job with the lock free will
never start by itself (2026-12-21: a paid-lookup release sat queued 71 minutes): the alert line names the `fire_trigger`
to run; fire it in this check and say so in the report.

## 3. Runs and publishes
- `ArtifactData list` GTM `data_refreshes`: today's docs. Alert on a `blocked` doc newer than the last `done`, or (8 AM to
  6 PM) no `done` refresh in the last 2.5 hours.
- **Coverage (D-091 rule 6):** `python3 -I scripts/coverage.py --date <today> --health` on `origin/main`'s run folder: exit 1
  = alert ("the coverage count did not run" or "is behind the gate run"). Then read `runs/<today>/coverage.json`: any
  `alert` line, or any `ladder.push` row, is an alert to Ryan with the lead, the check and its owner; `ladder.amber` rows
  go in the report.
- Uploads (Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process"):
  `python3 -I scripts/load_watch.py --date <today>`. An upload line marked `OVERDUE` (not through the gates 2 hours after
  it landed; the first table build of 2026-12-18 is not an upload) = alert, naming the upload date, the count not through
  and the hours since it landed; who fixes it: the BPP agent (load mode in the next Data refresh, or fire it now).
- `loan_requests` (kind release) and `pick_releases`: alert on `requested` 30+ minutes or `blocked` today.
- `git log origin/main -1 --format=%ci` vs the newest `data/publish-ledger.csv` row's commit: main has non-run commits
  newer than the last publish = "merged, not live yet" (name the commits; the next Data refresh publishes them).
- **7:06 only** (the old 6:17 check): `runs/<today>/run-status.md` on main, first non-heading line ("APPS PUBLISHED" or
  "APPS NOT PUBLISHED: <reason>"); `Artifact read` both apps and `python3 -I scripts/publish_ledger.py --check --app gtm|reps
  --live <saved read file> --date <today>`. A BLOCK = someone changed a live page outside git.

- **Morning preview** (every check, 7:06 on): read the newest `runs/<date>/launch/morning-preview.json` on main
  (`check_run.py --refresh` writes it: the findings the full 5:30 AM gate would block on, baseline rule applied). A
  non-empty `would_block` = ALERT "Will block the 5:30 AM publish: <checks>" so the main trunk fixes it the evening
  before. Without today's baseline the 5:30 run uses the newest earlier published build's `build-checks.json`.

## 4. App comments (was the hourly sweep; Ryan, 2026-12-16, "c")
`ArtifactComments` read on both apps. For each comment by Ryan newer than the last check that no Claude reply answers:
make the change in code on a branch, run the checks, and merge it in the next merge window (D-060; rep-facing files after
5:37 PM, D-062). Reply on the thread: what changed, and when it goes live. If ArtifactComments is not available, say
"comments not checked" in the report.

## 5. Report
Nothing to report (no alert, no new comment): say nothing to Ryan. Otherwise one message in his format: bold first line,
at most 5 bullets (alert, source, who fixes it), one next step. Questions for Ryan go on the decision slate (D-061).
