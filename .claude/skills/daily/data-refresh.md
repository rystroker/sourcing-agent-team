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

Hard rules: never contact anyone; HubSpot read-only in steps 0 to 6; the only writes are the release in step 7, exactly as `release.md` step 4 and ground rule 2 allow; never change `scripts/` or `rules/`; one writer per
app (`reference/app-threads.md`); never `git add -f`. **A failed step stops the publish, never the leads** (Ryan, 2026-12-24, "A"): when a step from 5 on fails, the apps are not
published, but the run still commits and pushes `data` and `runs/<today>` (step 6.3) and still runs the Auto-Pool release
(step 7), so no lead waits on a page. **Any failed step stops the run before publishing** (a lead-status page that fails its own check, step 6.2b, stops that page only): set the lock
doc `blocked` with the step and its first error line, end with `DATA REFRESH NOT PUBLISHED: <step>: <reason>`. After a
stop in steps 2 to 4 (a bad pull or a failed gate run: the data itself is suspect), push nothing to main; never push with `-f`; if the Stop hook asks for a commit, commit to this session's own
branch and push it plainly.

**A stop is loud** (Ryan, 2026-12-15, "a": part 3): on any stop, before the final line, `PushNotification` to Ryan, one line:
"Data refresh stopped at <step>: <reason>. Who fixes it: <owner>. Rep answers and HubSpot data are as of <last publish time>."
The owner is the thread or person the blocking item names (`reference/publish-blockers.json` "owner", or the thread that
last changed the failing file on main per `git log -1 --format=%s -- <file>`). Also `send_message` the MAIN TRUNK THREAD.
Mark every `queued` lock doc (step 0) `blocked` with the same reason. Then release the run queue (section "Last") with `--status blocked`.

## 0. Lock
- `ArtifactData` `list` on the GTM app, collection `data_refreshes`. A doc with `status == "running"` and `started_at`
  under 60 minutes ago = another refresh has it. **Never drop the request** (Ryan, 2026-12-15, "a": part 5): `set` a doc
  `{status: "queued", requested_at: <now UTC>, fired_by: <task text>, behind: <running doc id>}` and end with
  "DATA REFRESH QUEUED behind <doc id>". The running refresh serves it (step 7).
- A `running` doc 60 minutes old or more is dead: mark it `blocked` ("no result after 60 minutes"), alert as for a stop, and
  take the lock.
- **Run queue first** (Ryan, 2026-12-17, "b"; `reference/run-queue.md`): `ArtifactData` `list` GTM `run_queue` with
  `out_dir`, then `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --start --kind refresh --key ""
  --job "refresh:<the new data_refreshes doc id>" --fired-by "<this task's text>"`. Make exactly the `writes` it prints (`batch`, pinned). **TAKE**: go on.
  **QUEUE**: `set` this run's `data_refreshes` doc `{status: "queued", requested_at, fired_by, behind: <holder>}` and end with
  "DATA REFRESH QUEUED behind <holder>" (the holder fires this task when it ends). **DUPLICATE**: (a refresh has no key, so never.) A refused pinned write = another run won: list again and repeat once;
  refused again = treat as QUEUE. If the db refuses the collection itself (an error, not a version conflict), go on
  without the queue and say so in the final line: a queue fault must never stop a run.
- `set` a new doc: `{status: "running", run: <this session id>, started_at: <date -u +%Y-%m-%dT%H:%M:%SZ>, fired_by: <task text>}`.
  If the db refuses the collection, go on without a lock and say so in the final line.
- **Every write to a `data_refreshes` doc goes to both apps** (GTM and Sourcing, same doc id and data; Ryan, 2026-12-16):
  each app's data badge reads its own copy live and shows "Refresh stopped <time>" with the reason, and today's count of
  refreshes published vs started. A failed Sourcing write is noted in the final line, never a stop.

## 1. Set up
- `git fetch origin main && git checkout -f -B main origin/main`. Today = `TZ=America/New_York date +%F`.
- Weekend (Saturday or Sunday, ET) on a scheduled fire: end at once. A fire with a thread's text runs any day.
- **No run waits for another run** (Ryan, 2026-12-24, "A": one pipeline; the 12-24 morning run was blocked, pushed nothing,
  and every refresh stopped here for a day). `runs/<today>/rough-state.json` missing: run
  `python3 -I scripts/day_start.py --date <today>` (code only: the day's base from the newest data) and go on. Put its
  `DAY START` line in the final line. Stop only if it exits 1.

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
   `runs/<today>/launch/engage-checks.json` (both `{"docs":[{id,...}]}`). Note this time (UTC) as the **app db read time**.
2. **Load mode first** (Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process";
   switch rules `fixes.load_trigger.on`; design `research/bpp-agent/design-load-trigger.md`). When the switch is on, run
   `python3 -I scripts/load_watch.py --date <today> --due`. Exit 2 = an upload landed after the day's sheet folder was
   written: run `python3 -I scripts/market_data.py --date <today>`, `python3 -I scripts/market_data.py --emit-sheet --force --date <today>`,
   `python3 -I scripts/lead_triage.py --snap <today> --date <today>` and `python3 -I scripts/prioritize.py --date <today>`
   (candidates only; the Call List is not rebuilt, rep screens change once a day, D-062), then go on with this step as
   written (leads, gates, Processing, funnel). Put its `LOAD DUE` line in the final line. **Snapshot check, whatever the switch** (trunk, 2026-12-23: Keenan's 33 sat outside the gates because the day's snapshot was built before his rows were copied in): run `python3 -I scripts/load_watch.py --date <today> --sheet-gap`; exit 2 = the snapshot the gates read lacks rows of the stored workbook copy: run `python3 -I scripts/load_watch.py --date <today> --rebuild-sheet` (must end "every workbook row is in the snapshot"), then `lead_triage.py --snap <today> --date <today>` and `prioritize.py --date <today>` (candidates only, D-062) before going on. Put its `SHEET GAP` line in the final line; `check_run` "sheet_snapshot" stops the refresh while a gap remains. Whatever the switch, run
   `python3 -I scripts/load_watch.py --date <today> --write` after `funnel.py --sync` (the Step 0 tab reads
   `runs/<today>/load-watch.json`) and commit it with the run.
   Then `python3 -I scripts/leads.py --date <today>` first (2026-12-21: without it the gate run reads the morning's leads.json, so a
   loan, parcel-owner or builder check merged into `data/verify/facts.csv` during the day never reaches the gates until the
   next morning; Bridgeport Homes and BP Acquisition Co stayed "not run" on GTM v210 for this reason), then
   `python3 -I scripts/gates.py --date <today>`, then the company match as in release.md step 1 (`company_picks` pulled, read-only HubSpot name search for builders with no candidate, `company_match.py --date <today> --apply runs/<today>/company-picks-made.json`; D-108), `python3 -I scripts/unlock_queue.py --date <today>`, then `python3 -I scripts/coverage.py --date <today> --todo` (D-091: one line, rows in = ready + held + waiting + with a check not run; it writes `processing-todo.csv`). **Processing (D-104), a step, not a note** (fix 3, switch rules `fixes.processing_step.on`; while it is false, send the agent "processing <today>" as before and name any row still not run in the final line): when the switch is on and it prints `PROCESSING <today>: N check(s)` with N > 0, call the Agent tool with `subagent_type: "builder-prioritization"` and the prompt "processing <today>: work runs/<today>/processing-todo.csv per your Processing section and end with coverage.py --report" (foreground: the gate run below reads what it records). The to-do includes held leads whose Elementix or web search has not run ("held search", Ryan 2026-12-23: "run every Elementix and web search first"; counted only while the switch is on). It ends by writing `processing-report.json`; `check_run` "processing" lists a todo with no report for it. Put its `SCORE` line (checks not run = K) and each row still not run, why and who it waits on, in the final line of the refresh. Then `python3 -I scripts/process_audit.py --date <today> --score` (the Job 1 scores, fix 10: put its `JOB 1` line in the final line of the refresh; it does nothing when rules `fixes.job1_scores.on` is false), `python3 -I scripts/funnel.py --sync --date <today>` (D-067: every view reads the gate results back from the ledger) and `python3 -I scripts/pool.py --date <today>` (one door: the Signal Explorer's one project file, then pool.json, after the HubSpot pull, before the Rough; D-053), then `python3 -I scripts/rough.py --date <today>`. Then `python3 -I scripts/market_data.py --date <today>` and `python3 -I scripts/master_leads.py --date <today>` (D-080: Market Data feeds the Master Leads table the All Leads tab shows; commit `data/market-data` and `data/master-leads` with the run). No Keenan sheet or workbook read (D-082). If `data/sheet-<today>/` does not exist yet, run `python3 -I scripts/market_data.py --emit-sheet --date <today>` before `lead_triage.py` (D-084).
3. `python3 -I scripts/load_picks.py --date <today> --picks runs/<today>/launch/picks.json --released-only --apply --quote "Released on the Allocation board by Ryan (<released_at>)"`
   (re-applies picks loaded earlier today). Set `loaded_at` in GTM `picks` for any newly loaded pick, pinned to the version read.
   **A waiting Pick release is served here** (Ryan, 2026-12-24, "A": one pipeline; on 12-24 a queued pick release sat 7
   hours for its own run): `ArtifactData` `list` GTM `pick_releases`; every doc still `requested`, or `running` with
   `started_at` over 60 minutes ago, whose builders this step just loaded, is set `done` (pinned), `result: "loaded by the
   Data refresh <this lock doc id>"`. The on-demand "Pick release" task stays the fast path; nothing waits for it.
4. `python3 -I scripts/funnel.py --sync --date <today>`.

## 5. Build and check
1. `python3 -I scripts/refresh_today.py --date <today> --mode refresh` must end **READY TO PUBLISH**, with no `--ack`.
   Refresh mode is this run's own short list (Ryan, 2026-12-16): only bad data, a contact leak or overwriting someone's
   work stops it (`reference/publish-blockers.json` refresh: true and refresh_blocks); lines under **WARNINGS FOR THE
   MORNING RUN** never stop it. NOT READY: run each
   line it prints under BEFORE YOU PUBLISH that this runbook covers, rebuild once; still NOT READY = stop. Lines under
   **HELD, NOT BLOCKING** are leads waiting at their gate (`reference/publish-blockers.json` level "lead"): never a reason
   to stop; list their count in the final line.
2. **Cheap check first, no page read** (2026-12-24: the GTM app is too large for a run to read): get each app's live
   version id from its metadata only (`mcp__claude-artifacts__get_artifact` with the app URL; field `version`) and run
   `python3 -I scripts/publish_ledger.py --check --app gtm --live-version <id> --date <today>` (and `--app reps`). PASS =
   nobody published since our last publish; go on. On exit 3 ("READ NEEDED"), or when this session has no tool that returns
   the version id without the page: `Artifact` `read` that app, save it, and run
   `python3 -I scripts/publish_ledger.py --check --app <app> --live <saved file> --date <today>`, then `refresh_today.py --mode refresh` once more so it sees the check. BLOCK on **one**
   app (an outside publish is live) holds that app only (Ryan, 2026-12-16): refresh_today prints **HOLD** and writes it to
   `launch/build.json`; publish the other app, never the held one (tool_guard refuses it), and put
   "<app> held: outside edit, <version>" in the lock doc's `result` and the final line, with an alert as for a stop.
   BLOCK on both apps = stop.
3. Confirm `runs/<today>/data-health.json` → `sources.hubspot.status == "ok"` and its headline reads "Last refresh <time> ET"
   with a time from this run. Otherwise stop.

## 6. Publish, record, push
1. Publish `runs/<today>/launch/app.html` to the Sourcing app URL and `gtm-app.html` to the GTM app URL, in one response
   (omit `capabilities`); skip an app under HOLD (step 5.2). The publish hook (`scripts/ledger_hook.py`) records each
   publish in the ledger at once; step 2 adds the version number.
2. `python3 -I scripts/publish_ledger.py --record --app reps|gtm --file … --version vN --artifact-version … --thread "Data refresh"`.
   **At once, write what was published into this run's lock doc** (both apps' `data_refreshes` copies): `published: {gtm:
   {version, artifact_version, sha256, data_sha256, time_utc}, reps: {...}, gates: {...}}`, the values of the ledger rows just
   recorded. The db write does not depend on the push. A later run whose live-version check (step 5.2) does not match the
   ledger looks here first: a matching `artifact_version` is our own publish whose push was refused, and it records the row
   itself with `--record --sha256 …` (the line the check prints) instead of stopping as an outside publish (2026-12-25: the
   11:37 AM refresh published, its push was refused, and the ledger was fixed by hand 3.5 hours later).
2b. **Every lead-status page, from the same ledger state** (D-074; Ryan, 2026-12-17: "The ledger should update
   all related lead status artifacts"). The list is `reference/lead-status-pages.json` (GTM, Reps, Lead gates; Gate Tuning
   is a dated research snapshot, republished only when its file changes). None is published by hand.
   1. `python3 -I scripts/lead_pages.py --build --date <today>`: runs each page's builder (Lead gates:
      `gates_page.py --date <today>`, never `--rebuild`, which moves the ledger past the apps) and checks each page's
      totals and as_of equal the ledger's.
   2. For each page it marks READY: the cheap check as in step 5.2 (`--check --app <key> --live-version <id>`; keys:
      `gates`, `tuning`); only on exit 3, `Artifact` `read` its url, save it, then `--check --app <key> --live <saved file>`.
   3. `python3 -I scripts/lead_pages.py --ready --date <today>`. For each `PUBLISH <key>` line, in one response:
      `Artifact` publish, `file_path` and `url` exactly as printed, omit `capabilities` and `icon`; today that is
      `file_path: runs/<today>/lead-gates.html`, `url: https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc` (and, only when
      printed, `file_path: research/gate-tuning/gate-tuning.html`, `url: https://claude.ai/artifact/SQU3wpgx4QrYLjUwbE1yBu`).
   4. `python3 -I scripts/publish_ledger.py --record --app <key> --file <that file> --version vN --artifact-version … --thread "Data refresh"`.
   A `STOPPED <key>` line (failed build, view not the ledger's, or an outside publish live) stops **that page only**: the
   apps and other pages still publish, no alert beyond the final line, which names it ("Lead gates stopped: <reason>").
3. One commit, one push, each git command alone (Ryan, 2026-12-22: "A and drop the sensitive data gate. Remove that. We
   will add back in at a later date"; D-106). Five refresh pushes in a row (7:37 AM to 3:37 PM) were refused by the
   cloud permission check as "Sensitive Information Leakage", the 3:37 one with the lead tables already left out. Each
   refused call chained git with other commands (`&&`, `|`). `git add`, `git commit`, `git pull` and `git push` are on the
   allow list in `.claude/settings.json`, so run each as **its own Bash call**, with nothing chained before or after it:
   a. `git add -A -- data runs/<today>` (the Master Leads and Market Data tables included again; the split is dropped).
   b. `git ls-files -ci --exclude-standard` must print nothing (never `git add -f`).
   c. `git commit -m "Data refresh: full HubSpot refresh (GTM vN / Reps vM)"`. The pre-commit hook still tokenizes contact
      values; it never blocks.
   d. `git push origin main`. On a non-fast-forward, `git pull --no-rebase origin main` as its own call, then push again;
      retry network errors 4 times.
   If the push is still refused (the cloud permission check, not a git error), do not retry it another way: write "push
   refused" in the lock doc's `result` and the final line, and go on to step 7. The main trunk then records the live
   pages from a read (publish_ledger.py --record), and tells Ryan.

## 7. Close
- Lock doc: `status: "done"`, `done_at`, `result`: "Badge green: oldest pull <time> ET (GTM vN / Reps vM)".
- **Serve the queue** (part 5): `list` `data_refreshes` again. Each `queued` doc whose `requested_at` is before this run's
  app db read time is served: mark it `done`, `result` "served by <this doc id>". If any `queued` doc is newer, run steps 2
  to 7 once more (a new lock doc, `fired_by` "queued: <their fired_by>"), then serve them the same way. At most one extra pass.
- Count today's lock docs: published (`done`) vs all; put "<n> of <m> refreshes published today" in the final line.
- `send_message` the MAIN TRUNK THREAD, the Signal Radar optimization thread, "Scoreboard to 8.5" and the STYLE &
  FORMATTING THREAD (session ids in the latest `runs/<today>/run-status.md`, or `list_sessions`): one line, the versions.
- Release the run queue (section "Last" below), then:
- **Auto-Pool release, in this same run** (Ryan, 2026-12-23, Job 1: "all leads that pass through the gates end up in the
  Allocation pool"; `fixes.auto_pool`; Ryan, 2026-12-24, "A": one pipeline, no hand-off to another session: a release fired
  as its own run sat for hours on 12-24). `python3 -I scripts/auto_release.py --date <today>`. If `on` and `ids` is not
  empty: write one GTM `loan_requests` doc `release-<now ISO>` (`kind: "release"`, `status: "requested"`, `ids`, `at`,
  `by: "rule:auto_pool"`, `via: "auto"`), then **run `.claude/skills/daily/release.md` yourself, here, for that doc** (its
  lock, order, HubSpot creates under ground rule 2 with intent, duplicate check and read-back, and its push), then
  `python3 -I scripts/auto_release.py --date <today> --mark <the ids>` and commit and push
  `data/registry/auto-approvals.csv`. Then run steps 4 to 6 of this runbook once more (no new HubSpot pull needed when the
  oldest pull is still under 2 hours old) so the Pool Ryan sees shows the release; release.md's own "Then: refresh the
  apps" is skipped (this run is the refresh). Also work any other release doc still `requested` the same way. Only if this
  session lacks the HubSpot write tool or the Elementix tools: `fire_trigger` "Radar release"
  (trig_01PX8Ri9rQxuCCpvc3YueEqq) with "Release doc <that id>" as before, and say "release handed off" in the final line.
  After a refused push of this run, still release (the release pushes its own files); list a refused push in the final line.
  Put "auto-Pool: <n> released, <k> in the Pool" in the final line.
- **Needs HubSpot is worked every refresh, release doc or not** (trunk, 2026-12-24: with `auto_release` ids empty, 7 approved
  leads sat in Needs HubSpot with create ops already `ready` and no run to do them). After the auto-Pool step, run
  `python3 -I scripts/release_creates.py --plan --date <today>`. (a) A lead the gates show "found by the paid lookup" whose
  company or contact op is missing from the plan (the paid contact file lived in an earlier run's container): have the
  subagent of release.md rule 1 read it again with `get_contact_status` / `get_contact_info` (free once unlocked) into
  `runs/<today>/lead-contacts-elementix.csv`, then `--plan` again. (b) If any `create_company`, `create_contact` or
  `create_lead` row is `ready`: work them exactly as release.md step 4 (intent, live duplicate check, one write, read-back),
  then `load_approved.py --merge`, `leads.py`, `gates.py`, `funnel.py --sync`, `pool.py`, commit and push the ledgers, and
  rebuild and publish as after a release. `set_owner` and `set_lead_owner` rows are not worked here (allocation: the Pick
  release). `held` rows are named in the final line with their reason (the sales manager's company pick, a possible duplicate).
- **Health, in this run** (Ryan, 2026-12-23: "you've got multiple scheduled tasks run that end up confusing this entire
  effort"; 2026-12-24, "A": one pipeline). Before the final line, read-only: `python3 -I scripts/run_queue.py --dir
  <out_dir>/run_queue --health` (after the `run_queue` list of section "Last"), `python3 -I scripts/coverage.py --date <today>
  --health`, `python3 -I scripts/load_watch.py --date <today>`. Put every ALERT or OVERDUE line in the message to the main
  trunk and in the lock doc's `result`; none = add "health ok" to the final line. This run already knows what it published
  and what it released, so the separate mid-day health checks (11:06, 3:06, 6:06) only repeat it; the 7:06 check of the
  morning run and the app comments stay with `health.md`.
- End with `DATA REFRESH PUBLISHED: GTM vN / Reps vM / Lead gates vK, oldest pull <time> ET, <h> leads held, <n> of <m> published today`,
  plus `; <page> stopped: <reason>` for each page `lead_pages.py --ready` stopped (its last line).

## Last: release the run queue (every ending, a stop included)
`ArtifactData` `list` GTM `run_queue` (`out_dir`); `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --finish
--job "refresh:<data_refreshes doc id>" --status done|blocked --result "<the final DATA REFRESH line>"`; make its `writes` (pinned). If it names a next job, do what
its `say` line prints (`fire_trigger` with that text, or `send_message` the main trunk for a merge). A run left holding
the lock blocks every other run for 60 minutes.
