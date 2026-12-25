# Format publish (on demand only: a layout or wording change, live in ~2 minutes, no data pulls)

D-077 (Ryan, 2026-12-18: "When I adjust a format, I don't need to refresh everything"; "a" to "Should I add a
format publish for layout-only changes?"). The Data refresh (`data-refresh.md`) takes ~9 minutes because it re-pulls
HubSpot. A change that only moves pixels or words does not need that: this run rebuilds GTM, Reps and every lead-status
page with main's new code **on the data the last full refresh committed for today**, proves only presentation changed,
and publishes.

**Who runs it (Ryan, 2026-12-18, "b"; D-078):** the main trunk thread runs this runbook itself when Ryan says "format", because routines the trunk creates cannot reach the repo and it cannot start routines Ryan creates. Same lock, same data proof, same publish log; the Format Publish routine (trig_01QuafQ4dAqHvwtXdQpquRYM) stays for Ryan to click if he prefers.

**Which run (Ryan, 2026-12-18: "I'll say "format" and/or "data" to clarify - If you need clarity, you can always ask me"):**

| Ryan says | Run |
|---|---|
| "format" | this Format publish |
| "data" | the full Data refresh (`data-refresh.md`) |
| both | the full Data refresh (it publishes the new format too) |
| neither | the main trunk asks him: A format / B data |

A "format" request whose data differs is refused here (the proof below); the trunk then asks Ryan whether to fire the Data refresh.
GTM app: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S · Sourcing (Reps) app: https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz ·
Lead gates: https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc

Hard rules: never contact anyone; **no HubSpot, Elementix or Sheets call** (not even a read); no ArtifactData write except
the run queue; never change `scripts/` or `rules/`; never `git add -f`; never `--ack`. Any failed step stops the run
before publishing: end with `FORMAT NOT PUBLISHED: <reason>` (after releasing the queue, section "Last"), and
`send_message` the main trunk that line. Nothing is pushed to main after a stop.

**Every push is a bare push (D-106; enforced by `scripts/tool_guard.py` since 2026-12-24).** `git add`, `git commit`, `git pull`
and `git push` each run as their own Bash call, nothing chained before or after (no `cd`, `&&`, `|`, `;`, `2>&1`, `-u`):
exactly `git push origin main`. A chained push misses the settings allow list and the cloud permission check refuses it
(the 12-24 auto-Pool release of 28 leads stopped this way). Never push to any other branch name the session suggests.

## What it reuses (inputs)
The page builders read only files the full refresh wrote **and committed** under `runs/<today>/` and `data/` (pull
outputs, `rough-state.json`, the `launch/picks.json` and `engage-checks.json` copies, gates and ledger files,
`data-health.json`, Keenan's sheet snapshot). Git-ignored files (`call-sheets/*.html`, the built apps, raw contact pulls)
are outputs, rebuilt here; nothing private is read. Checked 2026-12-18: a clean checkout of main rebuilds the refresh's
two apps byte for byte. No data step runs (pulls, `data_health`, `decisions --render`, `projects_funnel`, `rough`, `gates`,
`pool`, `load_picks`); Lead gates is rebuilt with `gates_page.py --format`, which keeps the last build's own time stamp and
comparison (`gates-page-state.json` "compared_to", written by every full build since 2026-12-18).

## How the data proof works
`scripts/publish_ledger.py` `data_print()`: per page, every embedded JSON data block (keys, list lengths and order,
numbers, booleans; each string reduced to the numbers in it, markup stripped) and every number in the visible text. A CSS,
markup or wording change leaves it equal; a changed count, date, amount, row or field does not. The rebuilt page's print is
compared with the **live** page's (the same Artifact read used for the outside-publish check). Also: the build may change
only page files (`PAGE_OUT` in `scripts/format_publish.py`); any other file it touches is restored and the run stops.
Every publish now records `data_sha256` in `data/publish-ledger.csv`.

## 0. Lock (run queue, the same lock as every run)
- `ArtifactData` `list` GTM `run_queue` with `out_dir`, then `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --start
  --kind format --key "" --job "format:<HHMM ET>" --fired-by "<this task's text>"`. Make exactly the `writes` it prints
  (`batch`, pinned). **TAKE**: go on. **QUEUE**: make the write and end with `FORMAT PUBLISH QUEUED behind <holder>` (the holder
  starts it when it ends). A refused pinned write = list again and repeat once; refused again = QUEUE. If the db refuses the
  collection itself, go on without the queue and say so in the final line.

## 1. Set up
- `git fetch origin main && git checkout -f -B main origin/main`. Today = `TZ=America/New_York date +%F`.
- `runs/<today>/data-health.json` missing = no full refresh today: stop, `FORMAT NOT PUBLISHED: needs a full refresh: no refresh today`.

## 2. Build and check (no connector call)
`python3 -I scripts/format_publish.py --build --date <today>` must end `BUILT`. It refuses, in order: a checkout behind
origin/main; a last full refresh (data-health HubSpot time) from another day (no age limit within the day: D-079, Ryan 2026-12-18, "change the 2 hours old restraint"; the data proof is the guard); uncommitted files
under `runs/` or `data/`; a page builder that fails (Lead gates with no "compared_to": needs a full refresh); a build that
changed a data file; `check_run.py --refresh` (no new blocking finding against the live build's), `check_picks.py`, the
Rough built on older activity (rough_stale), Lead gates' counts not the ledger's (views_agree). Any `FORMAT NOT PUBLISHED`
line = stop with that line. D-036's 2 h limit does not apply: tool_guard lets a page through when this run's --check proved its exact file carries the live data (D-079).

## 3. Live reads and the proof
1. `Artifact` `read` each page (GTM, Reps, Lead gates urls above) and note where each saved file is.
2. `python3 -I scripts/format_publish.py --check --date <today> --live gtm=<saved GTM read> --live reps=<saved Reps read> --live gates=<saved Lead gates read>`.
   It runs the outside-publish check (same rule as `publish_ledger.py --check`, writes `launch/live-check.json`) and the data
   proof on each page. `FORMAT NOT PUBLISHED: needs a full refresh: <page> data differs (...)` or `... outside publish live`
   = stop with that line. Otherwise one line per page:
   - `PUBLISH <key>: Artifact publish file_path=<file> url=<url> ...`: publish it in step 4.
   - `SKIP <key>`: the rebuilt page is the live page; nothing to do.
   - `HOLD reps`: a rep-facing file changed since the Reps app's last publish (D-062: rep screens change with the morning run)
     or `HOLD reps`: a rep-facing change (D-062). Not published; name it in the final line.

## 4. Publish, record, push
1. **In one response**, one `Artifact` call per `PUBLISH` line: `action` publish, `file_path` and `url` exactly as printed,
   no `capabilities`, no `icon`, no `edits`. Today that is at most:
   - `file_path: runs/<today>/launch/gtm-app.html`, `url: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S`
   - `file_path: runs/<today>/launch/app.html`, `url: https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz`
   - `file_path: runs/<today>/lead-gates.html`, `url: https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc`
   tool_guard checks each app against `launch/build.json` and D-036, as for a refresh. A refused publish = stop that page; the
   others stand.
2. For each published page: `python3 -I scripts/publish_ledger.py --record --app <key> --file <that file> --version vN
   --artifact-version <id from the publish result> --thread "Format publish"` (the publish hook records an "auto" row too).
3. `git add -A data runs/<today>`, then `python3 -I lib/pii.py --clean-staged`; `git ls-files -ci --exclude-standard` must
   print nothing. Commit "Format publish (GTM vN / Reps vM / Lead gates vK)" (`unchanged` / `held` for the others); push to
   main (retry 4 times; on a non-fast-forward, `git pull --no-rebase origin main`, then push).

## 5. Close
- `send_message` the MAIN TRUNK THREAD and the STYLE & FORMATTING THREAD (ids in `runs/<today>/run-status.md` or
  `list_sessions`): the final line.
- Release the run queue (section "Last"), then end with the one line from
  `python3 -I scripts/format_publish.py --final --date <today>`:
  `FORMAT PUBLISHED: GTM vN / Reps vM / Lead gates vK` (a page not published reads `unchanged`; add `; Reps held: <why>` for a HOLD),
  or `FORMAT NOT PUBLISHED: <reason>`.

## Last: release the run queue (every ending, a stop included)
`ArtifactData` `list` GTM `run_queue` (`out_dir`); `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --finish
--job "format:<HHMM ET>" --status done|blocked --result "<the final FORMAT line>"`; make its `writes` (pinned). If it names a
next job, do what its `say` line prints.

## The task (on demand, no schedule; to be created by the main trunk)
Name "Format publish"; fresh session per fire; no connectors needed. Fired with text such as
"Format publish — fired by <thread>: <what changed>". Stored prompt:

```
You are the "Format publish" run, on demand. Ryan said "format": a layout or wording change is on main and goes live on the last Data refresh's data. Work in the repo rystroker/sourcing-agent-team. Follow .claude/skills/daily/format-publish.md exactly, top to bottom: run queue lock (kind format), set up on origin/main, scripts/format_publish.py --build, Artifact read GTM, Reps and Lead gates, format_publish.py --check, publish each PUBLISH line in one response, record each with publish_ledger.py --record --thread "Format publish", commit and push the run files to main, message the main trunk, release the queue. Make no HubSpot, Elementix or Sheets call, not even a read; never --ack; never contact anyone. If any step refuses (data differs, refresh from another day, an outside publish live), publish nothing and end with "FORMAT NOT PUBLISHED: <reason>"; the main trunk asks Ryan whether to fire the Data refresh. Otherwise end with the one line from format_publish.py --final: "FORMAT PUBLISHED: GTM vN / Reps vM / Lead gates vK".
```
