# Pick release (on demand: the Allocation tab's Release button; the morning run is the backstop)

Ryan, 2026-12-14 (Lead Ledger plan chunk 4b, approved): a Release on the GTM app's Allocation tab loads the released picks
into the reps' Roughs and Call Sheets within about 20 minutes, and republishes both apps. This changes D-014 for pick
releases only (the Radar release run still never publishes).

The button saves `released_at` on each pick (GTM app db, collection `picks`), then a doc in collection `pick_releases`:
`{status: "requested", at, by, builders: [...]}`, then fires the on-demand task "Pick release" with "Pick release doc <id>".
GTM app: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S · Sourcing app: https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz

Hard rules: never contact anyone; HubSpot read-only here (no writes); never change scripts/ or rules/; one writer per app
(`reference/app-threads.md`). A step that fails sets the doc `blocked` with the reason, and nothing is published.

**Every push is a bare push (D-106; enforced by `scripts/tool_guard.py` since 2026-12-24).** `git add`, `git commit`, `git pull`
and `git push` each run as their own Bash call, nothing chained before or after (no `cd`, `&&`, `|`, `;`, `2>&1`, `-u`):
exactly `git push origin main`. A chained push misses the settings allow list and the cloud permission check refuses it
(the 12-24 auto-Pool release of 28 leads stopped this way). Never push to any other branch name the session suggests.

## 0. Anything to do? Take the lock
- `ArtifactData` `list` on the GTM app, collection `pick_releases`. Work the doc named in the task text, plus any doc with
  `status == "requested"` (or `running` with `started_at` over 60 minutes ago). None: end at once (no commit, no message).
- **Run queue first** (Ryan, 2026-12-17, "b"; `reference/run-queue.md`): `ArtifactData` `list` GTM `run_queue` with
  `out_dir`, then `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --start --kind pick --key "<the doc's builders, comma-joined>"
  --job "pick:<doc id>" --fired-by "Pick release doc <doc id>"`. Make exactly the `writes` it prints (`batch`, pinned). **TAKE**: go on.
  **QUEUE**: leave the doc `requested`; end with "PICK RELEASE QUEUED behind <holder>". **DUPLICATE**: set the doc `done`, `result: "same builders as <job>: nothing new"`; end. A refused pinned write = another run won: list again and repeat once;
  refused again = treat as QUEUE. If the db refuses the collection itself (an error, not a version conflict), go on
  without the queue and say so in the final line: a queue fault must never stop a run.
- **Lock:** `update` the newest such doc with `if_version` = the version read: `status: "running"`, `run`: this session's
  id, `started_at` (`date -u +%Y-%m-%dT%H:%M:%SZ`). A failed pinned write = another run has it: stop. Older waiting docs
  are covered by this run; mark them `done` with `result: "covered by <doc id>"` at the end.

## 1. Set up
- `git fetch origin main && git checkout -f -B main origin/main`. Today = `TZ=America/New_York date +%F`.
- If `runs/<today>/rough-state.json` is missing, the morning run has not run today: set the doc `blocked` ("waiting for the
  morning run") and stop. The 6:02 am run loads it.

## 2. Fresh HubSpot (D-021), then the Rough
1. `python3 -I scripts/pull_queue.py --plan --refresh --date <today>`; run each queued SQL verbatim with
   `query_crm_data` (cloud prefix `mcp__HubSpot__`; call `tool_guidance` first); `--harvest --force`; `--build`.
   Spot-check rough-activity: lines in `raw/rough-activity/calls.tsv` − 1 = calls in the built csv.
2. `ArtifactData` `list` GTM `picks` → `runs/<today>/launch/picks.json`; Sourcing `engage_checks` →
   `runs/<today>/launch/engage-checks.json` (both `{"docs":[{id,...}]}`).
3. `python3 -I scripts/rough.py --date <today>` (same-day removals carry from the log).
4. `python3 -I scripts/load_picks.py --date <today> --picks runs/<today>/launch/picks.json --released-only --apply --quote "Released on the Allocation board by Ryan (<released_at>)"`
   (re-applies picks loaded earlier today, then the new ones; a rep-owned engaged builder goes to My Engaged Builders).
5. `ArtifactData` `batch` on GTM `picks`: `loaded_at` (now) on each newly loaded pick, pinned to the version read;
   `skip_reason` on each one refused, as load_picks printed it.
6. Rebuild the triage list, so a loaded builder's filings attach to its record instead of staying on triage (Ryan,
   2026-12-17: release `pr_20261217185501` was blocked by check_run "triage" on 4 filings of 3 just-loaded builders):
   `python3 -I scripts/lead_triage.py --snap <snap in runs/<today>/lead-triage.json> --date <today>`, then
   `python3 -I scripts/leads.py --date <today>`.
7. `python3 -I scripts/funnel.py --sync --date <today>`.

## 3. Build, check, publish
1. `python3 -I scripts/refresh_today.py --date <today>` must end READY. NOT READY: doc `blocked` with its first line; stop.
2. `Artifact` `read` both apps; `python3 -I scripts/publish_ledger.py --check --app gtm|reps --live <saved file> --date <today>`.
   BLOCK (a page newer than main): doc `blocked: another thread published; the 6:02 am run loads it`; stop.
3. Publish `runs/<today>/launch/app.html` to the Sourcing app URL and `gtm-app.html` to the GTM app URL.
4. `publish_ledger.py --record --app reps|gtm --file … --version vN --artifact-version … --thread "Pick release"`.
4b. Lead-status pages (D-074: every lead-status page goes out in the same run as the apps): the same steps as
   the Data refresh, `.claude/skills/daily/data-refresh.md` step 6.2b (`lead_pages.py --build`, read + `publish_ledger.py
   --check --app <key>`, `lead_pages.py --ready`, publish each `PUBLISH` line, `--record ... --thread "Pick release"`).
   A `STOPPED` page stops that page only; name it in the doc's `result`.
5. Commit with `git add -A data runs/<today>`, then `python3 -I lib/pii.py --clean-staged` (never `git add -f`: git-ignored run files hold raw HubSpot pulls and paid contacts; `git ls-files -ci --exclude-standard` must print nothing) "Pick release: <n> loaded (GTM vN / Reps vN)"; push to main
   (retry 4 times; on a non-fast-forward, `git pull --no-rebase origin main` and push again).

## 4. Close
- Doc: `status: "done"`, `done_at`, `result`: one line, e.g. "Loaded 4 to Rough (Ben 2, Mike 2), 1 to Mike's My Engaged
  Builders, 1 skipped (Disqualified)". The Allocation tab shows it under the Release button.
- End with that line and the versions.

## Last: release the run queue (every ending, a stop included)
`ArtifactData` `list` GTM `run_queue` (`out_dir`); `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --finish
--job "pick:<doc id>" --status done|blocked --result "<the doc's result line>"`; make its `writes` (pinned). If it names a next job, do what
its `say` line prints (`fire_trigger` with that text, or `send_message` the main trunk for a merge). A run left holding
the lock blocks every other run for 60 minutes.
