# Data refresh (scheduled every 2 hours on weekdays, and on demand: any thread fires it instead of overriding)

Ryan, 2026-12-15 (Data Freshness thread: "create a new thread to attack and solve this data check problem"): the HubSpot
health badge stayed yellow because threads changed the page mid-day, re-pulled one thing and published past
`refresh_today.py`'s NOT READY with a self-granted `--ack`. This run does the whole ~20-minute refresh in one go, so no
thread has a reason to skip it. `--ack` now needs `--ryan-yes "<Ryan's exact words>"`; this run never uses `--ack`.

D-036 (Ryan, 2026-12-15: "within 2 hours Is fine, publish it. The last HubSpot refresh time should always be as of the
last HubSpot refresh"): the apps publish only while the oldest HubSpot pull is at most 2 hours old; tool_guard refuses
any other app publish. The task "Data refresh" (`reference/data-refresh-task.json`) fires on its schedule, or with text
such as "Data refresh — fired by <thread>: <why>". A thread whose pull is over 2 hours old fires it (`fire_trigger`) and
waits for the publish message instead of publishing itself.
GTM app: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S · Sourcing app: https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz

Hard rules: never contact anyone; HubSpot read-only here (no writes); never change `scripts/` or `rules/`; one writer per
app (`reference/app-threads.md`); never `git add -f`. **Any failed step stops the run before publishing**: set the lock
doc `blocked` with the step and its first error line, end with `DATA REFRESH NOT PUBLISHED: <step>: <reason>`. After a
stop, push nothing to main and never push with `-f`; if the Stop hook asks for a commit, commit to this session's own
branch and push it plainly.

## 0. Lock
- `ArtifactData` `list` on the GTM app, collection `data_refreshes`. A doc with `status == "running"` and `started_at`
  under 60 minutes ago = another refresh has it: end at once with "DATA REFRESH SKIPPED: <doc id> is running".
- `set` a new doc: `{status: "running", run: <this session id>, started_at: <date -u +%Y-%m-%dT%H:%M:%SZ>, fired_by: <task text>}`.
  If the db refuses the collection, go on without a lock and say so in the final line.

## 1. Set up
- `git fetch origin main && git checkout -f -B main origin/main`. Today = `TZ=America/New_York date +%F`.
- Weekend (Saturday or Sunday, ET) on a scheduled fire: end at once. A fire with a thread's text runs any day.
- `runs/<today>/rough-state.json` missing = the morning run has not run: `blocked` ("waiting for the 6:02 am run"); stop.

## 2. Full HubSpot refresh (D-021: all or nothing)
1. `python3 -I scripts/pull_queue.py --plan --refresh --date <today>`.
2. Run each queued item with `query_crm_data` (cloud prefix `mcp__HubSpot__`; call `tool_guidance` first), the SQL exactly
   as written, `verbosityLevel` LOW. Copy nothing by hand.
3. `python3 -I scripts/pull_queue.py --harvest --force --date <today>`; `--plan` again (My Projects' deals query appears once
   its companies are in), run, harvest. Any `PROBLEM` line = stop.
4. `python3 -I scripts/pull_queue.py --build --date <today>`. Non-zero = stop.
5. **Spot-check rough-activity:** lines in `calls.tsv` under the rough-activity `raw` folder named in `reference/pull-queue.json`
   (today `runs/<today>/raw/rough-activity/`) minus 1 = rows with `kind == call`
   in `runs/<today>/rough-activity-hubspot.csv` (emails also merge `contact_emails.tsv`, so only calls match one to one).
   A mismatch = stop (a truncated pull). Report the call and email counts in the final line.
6. Scoreboard calendar: `python3 -I scripts/pull_calendar.py --plan --date <today>`, run its read-only queries, save as
   `runs/<today>/raw/calendar/wins.json`, then `--build`.

## 3. Scoreboard
- Run the `scoreboard` agent (sonnet) for `<today>`: the queries in `reference/scoreboard-queries.md` into
  `runs/<today>/scoreboard-raw/`, `scoreboard_build.py`, `scoreboard_render.py`. It must end with `scoreboard-data.json`
  whose `run_date` is today and `generated_at` is now. Then `python3 -I scripts/scoreboard_page.py --date <today>`.

## 4. The Rough block (safe mid-day since 2026-12-14: same-day removals and loads carry)
1. `ArtifactData` `list` GTM `picks` → `runs/<today>/launch/picks.json`; Sourcing `engage_checks` →
   `runs/<today>/launch/engage-checks.json` (both `{"docs":[{id,...}]}`).
2. `python3 -I scripts/rough.py --date <today>`.
3. `python3 -I scripts/load_picks.py --date <today> --picks runs/<today>/launch/picks.json --released-only --apply --quote "Released on the Allocation board by Ryan (<released_at>)"`
   (re-applies picks loaded earlier today). Set `loaded_at` in GTM `picks` for any newly loaded pick, pinned to the version read.
4. `python3 -I scripts/funnel.py --sync --date <today>`.

## 5. Build and check
1. `python3 -I scripts/refresh_today.py --date <today>` must end **READY TO PUBLISH**, with no `--ack`. NOT READY: run each
   line it prints under BEFORE YOU PUBLISH that this runbook covers, rebuild once; still NOT READY = stop.
2. `Artifact` `read` both apps; `python3 -I scripts/publish_ledger.py --check --app gtm --live <saved file> --date <today>`
   and the same for `--app reps`. BLOCK (an outside publish is live) = stop: never publish over it.
3. Confirm `runs/<today>/data-health.json` → `sources.hubspot.status == "ok"` and its headline reads "Last refresh <time> ET"
   with a time from this run. Otherwise stop.

## 6. Publish, record, push
1. Publish `runs/<today>/launch/app.html` to the Sourcing app URL and `gtm-app.html` to the GTM app URL, in one response
   (omit `capabilities`).
2. `python3 -I scripts/publish_ledger.py --record --app reps|gtm --file … --version vN --artifact-version … --thread "Data refresh"`.
3. `git add -A data runs/<today>`, then `python3 -I lib/pii.py --clean-staged` (any phone or email becomes a token; never a blocked commit); `git ls-files -ci --exclude-standard` must print nothing. Commit
   "Data refresh: full HubSpot refresh (GTM vN / Reps vM)"; push to main (retry 4 times; on a non-fast-forward,
   `git pull --no-rebase origin main`, then push).

## 7. Close
- Lock doc: `status: "done"`, `done_at`, `result`: "Badge green: oldest pull <time> ET (GTM vN / Reps vM)".
- `send_message` the MAIN TRUNK THREAD, the Signal Radar optimization thread, "Scoreboard to 8.5" and the STYLE &
  FORMATTING THREAD (session ids in the latest `runs/<today>/run-status.md`, or `list_sessions`): one line, the versions.
- End with `DATA REFRESH PUBLISHED: GTM vN / Reps vM, oldest pull <time> ET`.
