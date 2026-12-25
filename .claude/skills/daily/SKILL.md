---
name: daily
description: 'Morning run of the sourcing team. The GTM Strategist reads yesterday''s results, runs Builder Prioritization, Scoreboard, Skip Tracing and Outreach Prep, and writes today''s priorities, Ron''s HubSpot list, the conversion read and the daily approval dashboard to runs/<today>/.'
argument-hint: '[notes for the Strategist, e.g. "Ryan approved 6-in-15 cadence"]'
context: fork
agent: gtm-strategist
background: false
---

Run the morning cycle for today as described in your "Every morning" section, starting
with step zero (`python3 -I lib/jev_decide.py --doctor --date <today>`) and ending with
the daily dashboard and `usage.md`. Prefer the workflow script `.claude/workflows/daily.js`
once it is marked ready in README.md; until then run the specialists yourself in the stated
order (Skip Tracing stays on hold until its process is in `CLAUDE.md`; Outreach Prep runs only within
`rules/workers.json` `outreach_prep.scope`: since 2026-12-18 that is `call_sheet_drafts` (the suggested email under "Log a
call", built with the call sheets by `scripts/email_drafts.py`); no briefs, no Gmail drafts). After the
specialists, run your scripts first (`scripts/strategist_status.py`,
`strategist_conversion.py`, `strategist_dryrun.py` per rule row, `refute.py`,
`strategist_usage.py`; the table in your agent file) and spend Fable only on the Strategist
pass, the dashboard rows and Ryan's note. Every rule or target row on the dashboard carries a
dry run and the eval score; nothing in `rules/` is edited by you.

**Run queue (Ryan, 2026-12-17, "go", chunk 4; `reference/run-queue.md`).** In the cloud, before the first write to main,
HubSpot or an app: `ArtifactData list` GTM `run_queue` (`out_dir`), then `python3 -I scripts/run_queue.py --dir
<out_dir>/run_queue --start --kind daily --job daily:<today> --fired-by "Daily run <today>"` and make its writes (pinned).
TAKE: go on. QUEUE (a release or merge holds it): wait 5 minutes and list again, at most 6 times, then go on and say so
under Blocked / flagged (the morning run is never skipped). A db fault on `run_queue`: go on without it and say so. At
the very end, after the push, a stop included: `--finish --job daily:<today> --status done|blocked --result "<the
APPS line>"`, make its writes, and do what its `say` line prints. That starts a Data refresh or Release that queued
behind this run, so the morning runs in order instead of by the clock.

**Contact lookups (steps and order only; the rules live in `rules/prioritization.json`: `intake.placement` for who may get an unlock and in what order, `intake.contacts` for the sources, the officer and the confidence labels; the daily cap in `.claude/guardrails.json`).**
1. `python3 -I scripts/leads.py --date <today>` (every lead once: 6 gates, stage, owner, unlock place).
2. `python3 -I scripts/unlock_queue.py --date <today>` (a view of it). Only leads on `runs/<today>/unlock-queue.csv` get a lookup, in its order.
3. For each, before `load_approved.py`: Elementix `search` (entityFilter entity) for the builder's entity → `get_entity_associated_people` → pick the officer per `intake.contacts.officer` → free re-read first (release.md 2b), else `submit_contact_enrichment` (cap and ledger enforced by `scripts/tool_guard.py`) → `get_contact_info`.
4. Write `runs/<today>/lead-contacts-elementix.csv` (id = lead id; `contact_<n>_person_id` = the Elementix person id; source; confidence per `intake.contacts.confidence`). The file is git-ignored: phones and emails never enter the repo. `load_approved.py` sends a lead with no contact anywhere to the Radar "Needs contact" group. No daily cap on unlocks (Ryan, 2026-12-21, "c"): every lead on the queue gets its lookup in the same run; each unlock is on the ledger `data/elementix-unlocks.csv`.
5. The same day, into HubSpot (Ryan, 2026-12-10: "we've already paid for that contact Info, then It should be stored In HubSpot, no matter whether It's assigned or not"): `python3 -I scripts/release_creates.py --plan --date <today>` (the sync, `scripts/hubspot_sync.py`), then release.md 2c for every ready op.

**Rough size (Ryan, 2026-12-10: "Add the functionality to the GTM Strategist to be able to change the size of the
rough").** Before `rough.py`: read the GTM app's db collection `loan_requests` (ArtifactData `list`, url
https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S, out_dir `runs/<today>/raw/loan-requests`). If a doc has kind
"rough_size" and status "requested": `python3 -I scripts/rough_size.py --requests runs/<today>/raw/loan-requests --date <today>`
(it sets rules daily_cap.hand_per_rep_per_loop and logs it), then mark each doc it lists after "MARK DONE:" done (status
"done", done_at, result "the Rough is now N per rep"). The size has one home; every page reads it (facts.rough_size()).
In chat, Ryan's words do the same: `scripts/rough_size.py --set N --quote "<his words>"`.

**Engagement checks (Ryan, 2026-12-07: "the final barrier to a rep freeing up a slot by virtue of a formal engagement";
storage "A").** Before `rough.py`: read the shared app's db collection `engage_checks` (ArtifactData `list`, url
https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz) to `runs/<today>/launch/engage-checks.json` (`{"docs": [...]}`; an empty
list if none). `rough.py` locks the slot of a builder that left for an engagement (from 2026-12-08) and opens it once an
answer is on file. Locked slots stay on the rep's Call Sheet as "Quick check" cards; `check_run.py` fails a slot opened
with no answer. Answers are read, never edited or deleted. **Bad leads (Ryan, 2026-12-18, "a": a lead a rep marks Bad leaves the rep's list, the slot refills, Ryan reviews).**
Right after `rough.py` (with the released picks, before `funnel.py --sync`): `python3 -I scripts/bad_leads.py --remove
--date <today>` takes each pending report's builder out of that rep's Rough through `rough_remove.py` (recorded in the
funnel log, `why` bad_lead); the slot refills at the next morning run. Then `python3 -I scripts/bad_leads.py --md --date
<today>` writes `runs/<today>/bad-leads.md` (Ryan's review list; the count goes in his note). Ryan decides on the GTM tab's
Bad leads card (db `loan_requests`, kind `bad_lead_review`, pulled with the Rough size requests): Agree keeps the builder
held (`facts.held_names()`, so no list or refill takes it); Disagree releases it to the Allocation Pool. An agreed No date / No address / No contact lead is released on its own once the gate run shows that field changed since the report and passing (`bad_leads.data_arrived`). Mark each review
doc done (status "done", done_at). Pending and agreed builders are held names, so check_run fails one still in a Rough.

**Released picks (Ryan, 2026-12-07: "the sales mgr needs the ability to select ben or mike - and show that In the PICK
column, before those picks are released to the CALL SHEETs TAB"; "A": they load at the next update).** Right after
`rough.py` (step 1 of the Rough block): read the **GTM app's** db collection `picks` (ArtifactData `list`, url
https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S; Ryan, 2026-12-14: picks are made and released on the GTM app only, the Sourcing app shows them read-only)
to `runs/<today>/launch/picks.json`, then
`python3 -I scripts/load_picks.py --date <today> --picks runs/<today>/launch/picks.json --released-only --apply --quote "Released on the Allocation board by Ryan (<released_at>)"`.
(D-033: a Release normally loads at once through the on-demand "Pick release" run, `.claude/skills/daily/pick-release.md`; this step is the backstop. First mark any GTM `pick_releases` doc still `requested`, or `running` over 60 minutes, `done` with `result: "loaded in the morning run"` after the load.) Only Ben / Mike picks with `released_at` and no `loaded_at` load; picks not released stay on the board. Then set
`loaded_at` on each loaded pick document (ArtifactData `batch`, pinned to the version read) so it is not loaded twice,
and carry on with the call sheets rebuild (1b). Problems the script prints (no open slot, not on the Call List, held name)
go on Blocked / flagged.

**Radar approvals (Ryan, 2026-12-07: "once they are approved on the radar, kick them automatically to the loan check. Those
that don't clear the loan check, keep them on the radar tab, they don't pass to the allocation tab").** **Backstop first
(Ryan, 2026-12-14, D-029: "Release button launches the run, morning run as backstop"):** before anything else in this
section, run `.claude/skills/daily/release.md` for every release doc still `requested`, or `running` for over 60 minutes
(its lock, order and pushes apply). **HubSpot gate (Ryan, 2026-12-15, D-035):** a lead enters the Pool only when HubSpot
holds its company, a contact and its Lead; `load_approved.py` sends the rest to the Radar's Needs HubSpot group, and the
release runbook's step 4 creates them (owner blank) and loads again. Ryan's note says how many wait and why. Before Builder
Prioritization: read the private app's db (https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S) with `ArtifactData` `list`,
collections `triage` and `loan_requests`, and save the triage docs to `runs/<today>/radar-triage.json`
(`{"pulled","source","docs":[{id, decision, builder, project, at, by, override}]}`). **HubSpot company match (D-108; Ryan, 2026-12-23: "the cutoff for bringing in the manager is 85%"):** `ArtifactData` `list` collection `company_picks`; save `runs/<today>/company-picks-made.json` (`[{builder, choice, name, score, at, by}]`). Run `python3 -I scripts/company_match.py --date <today>`; for each builder it lists, if it has no candidate yet, search HubSpot companies read only by the builder's name (and its core name) and save every hit to `runs/<today>/company-candidates.csv` (columns of `company-match.csv`; no phone or email). Then `python3 -I scripts/company_match.py --date <today> --apply runs/<today>/company-picks-made.json`: it records the sales manager's picks and the agent's own links (above 0.85 with an identity signal) in `data/registry/` and rewrites `company-picks.json`, the Radar's "Pick the HubSpot company". A lead whose pick is still open waits at HubSpot (owner: the sales manager); never link or create its company before the pick. Then
`python3 -I scripts/load_approved.py --date <today> --todo` lists, in order, each approved lead's web presence lookup
(D-030: before the loan check, approvals from 2026-12-14; record through `scripts/web_lookup.py --record`; run `--todo`
again after) and then its loan check. Only a `step == loan` lead (a street address or coordinates; Ryan, 2026-12-07: a plan-stage lead with neither
skips the check and goes to Allocation as "No address" until Keenan adds lat/long) gets the Elementix loan check (four checks; construction loans covering 75%+ of the lots fail
it); write `runs/<today>/lead-loan-checks-<today>.csv` (`id,result,lender,checked_on,note`; result CLEAR, LOAN IN PLACE or
UNCLEAR) and set each matching `loan_requests` doc to `status: "done"` with `result` and `done_at`. Builder Prioritization then
runs `scripts/load_approved.py` (its agent file, step 1). **Before `scripts/lead_triage.py` (Ryan, 2026-12-08: a worked builder's filing "should not happen if done correctly")**: the lead HubSpot pull, by script (Ryan, 2026-12-09, systems plan step 4: "Pulls are scripts with schemas; nothing typed by hand"): through the pull queue (step 1a's method) with `--only lead-hubspot`: one COMPANY query per 150 companies behind the lead tabs (Keenan's `in_hubspot` link, a High match in the Radar's `hubspot_matches.json`, any id the registry holds for the lead's builder); `--harvest` saves each record's `content` string, one per line, to `runs/<today>/raw/lead-hubspot/<name>.jsonl`. Then `--build` validates and writes `runs/<today>/lead-hubspot.json` (schema `schemas/pulls/lead-hubspot.json.json`). Never type or edit a pulled file by hand: if `--build` exits 1, say so in Blocked / flagged and lead_triage.py uses the newest earlier pull. lead_triage.py then attaches worked builders' filings to their record (`lead-attached.json`) instead of the triage list.

**The Verify rule on every lead, every morning (Ryan, 2026-12-09: "Is it setup such that any new filing that Keenan adds ... will run the new logic and flow to the suggested approve?" then "a": no cap, new or changed leads only).** After `lead_triage.py`: `python3 -I scripts/verify_queue.py --date <today> --todo` and `--parcel-todo` (the parcel owner for gate 3; the read steps are in builder-prioritization.md, "Parcel owner") list leads with no facts or whose stage, date, lots, address or builder changed (`runs/<today>/verify/todo.csv`). The Builder Prioritization agent gathers their facts the way `runs/2026-12-09/verify/facts-30.csv` was gathered (Elementix loan check with the four checks, HubSpot read-only, builder role, product, lots, contact; never an unlock) into `runs/<today>/verify/facts-new.csv` and `runs/<today>/lead-loan-checks-<today>-verify.csv`. Then `--merge runs/<today>/verify/facts-new.csv`, `--verdicts` (writes `runs/<today>/verify/verdicts.csv` for every lead with facts), and `lead_triage.py` again: each row shows its verdict as evidence (promote_approve is off since D-046). If Elementix does not answer, the leads stay on the todo with "facts not gathered today" in Blocked / flagged. **One gating process (D-046; Ryan, 2026-12-16: "there should be no more verify rule, there should only be one coordinated gating process").** The Verify rule no longer decides: `intake.verify.auto_decide` and `promote_approve` are off, so no lead is approved or held by a verdict. The gate engine (`scripts/gates.py`) is the only gate; a lead it passes waits in "Ready for your approval" for Ryan's click, and only that click approves, except with fixes.auto_pool on (Ryan, 2026-12-23, Job 1: a lead that passes every gate goes to the Allocation Pool by rule; scripts/auto_release.py), where the rule approves and the Data refresh releases. Verdicts and `data/verify/facts.csv` remain the engine's evidence. After the run, `scripts/lead_triage.py` shows each approved lead's
place on the Radar ("On Allocation" or "Stays on the Radar"). **One door (plan 2026-12-16, agreed by the System Engineer and the GTM Strategist; from 2026-12-17).** Run order: `build_call_list` → the board HubSpot pull → `leads.py` → `gates.py` (Radar leads and every call-list project) → `python3 -I scripts/funnel.py --sync --date <today>` (D-067: the views read the gate results from the ledger) → `python3 -I scripts/pool.py --date <today>` (first writes the Signal Explorer's one project file, `data/signal-explorer/projects.csv` + `runs/<today>/signal-explorer.csv`: Radar leads and the Call List, each project once, allocated current / past / none; then `runs/<today>/pool.json`, one row per project, offer yes/no, only for never-allocated projects; D-053) → `rough.py` → `load_picks.py` → the board. The board offers, the refill suggests and `load_picks` loads only offer=yes projects; check_run `one_door` and `one_resolver` fail anything that reached a Rough another way. Call-list projects are approved on the Radar like any lead (Ryan: "Radar, like all leads"). **Before `funnel.py --sync`, the Rough activity pull (systems plan step 4):** through the pull queue (step 1a's method) with `--only rough-activity`: two queries (calls, emails since 2026-12-01 on every company of a builder dealt to any Rough, by id or exact name), saved to `runs/<today>/raw/rough-activity/<name>.tsv`; then `--build` validates and writes `runs/<today>/rough-activity-hubspot.csv` (schema `schemas/pulls/rough-activity-hubspot.csv.json`), which funnel.py and rough_log.py read. `check_run.py` check "Pulls" fails a run whose pulled file breaks its schema or was planned and not built. Then `python3 -I scripts/leads.py --date <today>` again (after the loader), `python3 -I scripts/gates.py --date <today>` (the gate engine, shadow until each gate's cutover: `runs/<today>/gates.json` and `gates-diff.csv`; `--streak` shows each gate's days with 0 unexplained diffs; Ryan, 2026-12-15, D-038) and `python3 -I scripts/funnel.py --sync --date <today>` (one `qualified` event per project whose step or gates changed), then `python3 -I scripts/pool.py --date <today>` again (D-067: the Signal Explorer and pool.json re-read the ledger, so no view is stale) (Ryan, 2026-12-08, systems plan step 2: one funnel log; appends today's stage changes to `data/events/funnel.csv`, never rewrites a row). Then `python3 -I scripts/progress_log.py --date <today>` (after the loader and after `load_picks.py`)
appends each lead's new step to `data/progress-log.csv`, the Lead journey on the GTM Strategist tab (Ryan, 2026-12-07). If the db cannot be read, say so in Blocked / flagged and load
from the newest earlier `radar-triage.json`.

**The day's lead data comes from the Market Data table (D-082, D-084; Ryan, 2026-12-18: "Disregard Keenan's workbook going forward", then "b").** Do not run `scripts/pull_sheet.md` or `pull_workbook.py`: no Keenan sheet or workbook read. First thing, before `lead_triage.py` and the gate engine: `python3 -I scripts/market_data.py --date <today>`, then `python3 -I scripts/market_data.py --emit-sheet --date <today>` (writes `data/sheet-<today>/` from the table; it refuses to overwrite an existing day's folder), then `lead_triage.py --snap <today> --date <today>`. After the gate engine and `pool.py`, before the app build: `python3 -I scripts/master_leads.py --date <today>`; commit `data/market-data` and `data/master-leads` with the run. New filings arrive only when Keenan's scraper writes into `data/market-data/market.csv` (owners: Matt, Keenan, Trevor). Switch back = skip `--emit-sheet` (scripts fall back to the newest `data/sheet-*`).

**Job 1 scores, after the coverage count** (fix 10; Ryan, 2026-12-23: "add all 6 to the plan"): `python3 -I scripts/process_audit.py --date <today> --score` writes `runs/<today>/job1-score.json`; its `JOB 1` line leads Ryan's note, with the trend vs the baseline and any `fixes` switch turned off (GTM Strategist agent file). It does nothing when rules `fixes.job1_scores.on` is false.

**Coverage count, after every gate run (D-091; Ryan, 2026-12-21: "each and every one of them processed and run through all gates").** After the last `gates.py` of the run: `python3 -I scripts/coverage.py --date <today>` writes `runs/<today>/coverage.json` and prints one line: rows in = ready + held (reason) + waiting (owner) + with a check not run, and the newest Market Data load's records = gated + dropped with a label + with no row. Every "not run" row names the check; the Builder Prioritization and Processing agent is accountable for running it (D-104): run `coverage.py --date <today> --todo` (writes `processing-todo.csv`). **While rules `fixes.processing_step.on` is false** (fix 3 not yet live), run each listed check the same morning as before, then `gates.py` and `coverage.py` again. **When it is on:** when the list holds any check, call the Agent tool with `subagent_type: "builder-prioritization"`, prompt "processing <today>" (also the daily research queue: "Waiting on data" leads in `gates.json` and `verify_queue.py --area-todo`). The agent works every row, reruns `gates.py`, and ends with `coverage.py --report`, which writes `processing-report.json` and the score (checks not run; target 0); `check_run` "processing" lists a todo with no report. Anything still not run leads Blocked / flagged, with the count. `check_run.py` "coverage" lists the same rows (a warning, never a stop). **Alert ladder (D-091 rule 6).** `coverage.json` carries `ladder` and `alert`: a lead whose check is not run for 2 gate runs in a row is `amber` (the Strategist's note to Ryan opens with those rows: lead, check, owner); a check not run for 24 hours, 5 or more leads waiting on one check, a rise of 5 or more not-run rows over the last count, or an overdue loan re-check fills `alert`: tell Ryan at once (push), in one line, with the owner. `python3 -I scripts/coverage.py --date <today> --health` exits 1 when the count is missing or behind today's gate run; the health check runs it. The window ranking is part of the run too: `python3 -I scripts/window_rank.py --date <today> --today <today> --out <today>` after `master_ranking.py` (it was run by hand until 2026-12-21).

**The data push never waits on the publish gate (Ryan, 2026-12-24, "A": one pipeline).** Right after the coverage count,
before `check_run.py`: `git add -A -- data runs/<today>`, `git commit -m "Daily run <today>: data"`, `git push origin
HEAD:main`, each as its own Bash call (D-106). A blocked publish gate then holds the apps only: the day's leads, gates and
Rough are on main for every later run. If this run cannot get that far, the next Data refresh builds the day itself
(`scripts/day_start.py`); nothing waits for this run.

**Rehearsing a change (D-091 rule 6).** On a worktree copy of the newest run, never the main checkout: morning order = `market_data.py`, `lead_triage.py --snap`, `prioritize.py`, `build_call_list.py`, `master_ranking.py`, `window_rank.py`, `leads.py`, `gates.py`, `funnel.py --sync`, `pool.py`, `make_launch_sheets.py`, then `python3 -I lib/pii.py --redact-run <date>` (without it the rebuilt allocation page holds raw contact values and check_run fails), `coverage.py`, `check_run.py --date` and `--test`. Refresh order = the steps of `.claude/skills/daily/data-refresh.md` from step 2 on, as written there (the Call List is not rebuilt in a refresh).

**Held research, every morning (D-076; Ryan, 2026-12-18: "a").** After `gates.py`: `python3 -I scripts/held_research_queue.py --date <today>` writes today's batches (held projects with no Elementix result yet, and builders with no web lookup; caps and order in `rules/prioritization.json` `intake.held_research`) to `runs/<today>/dryruns/held-research/`. One Builder Prioritization worker per batch follows `reference/held-research-brief.md` (read only, never a contact tool) and writes `<batch>-results.csv` beside it. Then `python3 -I scripts/held_research_merge.py --date <today>` (the only writer of the stores the gates read) and `gates.py` again, so a project the research qualifies reaches Ready the same morning. Over the cap, the rest wait for tomorrow; if Elementix does not answer, say so in Blocked / flagged.

**Worker checks (full mode since 2026-12-02; Ryan, 2026-12-01: "yes").** After the specialists, the scripts and `rough.py`
(step 1 of the Rough block below), and before `rep_dashboard_feed.py`, the dashboard push and Ryan's note, run
`python3 -I scripts/check_run.py --date <today>`. If The Rough still fails after its retry, skip the rep dashboard feed and push. It checks every Worker's output by code and
writes `runs/<today>/checks.md`. For each Worker marked FAIL:
1. Run that Worker once more, giving it the findings from `checks.md` as its instructions (for the briefs: only the briefs
   named in the findings, plus any missing ones). For your own outputs (Ron's list, the note), fix them yourself.
2. Run `check_run.py` again. One retry only.
3. What still fails is held back: move a failing brief to `runs/<today>/briefs/held/` (and say in INDEX.md that it is held and
   why); for any other Worker, say in the first line of **Blocked / flagged** which output failed and that it is not to be
   relied on today.
4. The first lines of **Blocked / flagged** in `priorities.md` are the check results: one line per Worker (pass, or FAIL with
   the count and the retry result), then the findings that remain. Never work around a failed check silently, and never
   edit `scripts/check_run.py` during a run: if a check looks wrong, say so on Ryan's note for the Agent Architecture thread.

The Rough and the rep dashboards (after the Scoreboard and the Call List, in this order):
1. `python3 -I scripts/rough.py --date <today>` (systems plan step 6: it starts from the funnel log replayed to yesterday and records each change as a `rough_record` event in `data/events/funnel.csv`, the one record; `rough-state.json` is today's view. Never edit either by hand: Ryan's picks go through `load_picks.py`, removals through `rough_remove.py`, both of which record). It allocates nothing unless the standing `rules/rough-approved.json` (or a one-off `runs/<today>/rough-approved.json`)
   exists (you write it only after Ryan approves an allocation; schema `{"date","approved_by","approved_on"}`). Without it
   the script prints "allocation not approved: no slots filled" and the rest of this block is skipped.
1a. **Every HubSpot pull runs through the pull queue (systems plan step 4; Ryan, 2026-12-09: "Pulls are scripts with
   schemas; nothing typed by hand" and "A, add it on top").** Registry `reference/pull-queue.json`: lead-hubspot,
   rough-activity, history, board, my-projects, engagement-rate. The method, for any `--only` list:
   1. `python3 -I scripts/pull_queue.py --plan --date <today> --only <ids>` runs each pull's own `--plan` and writes
      `runs/<today>/raw/pulls-queue.json`.
   2. A **Haiku** worker runs each queue item whose status is todo with `query_crm_data`, the sql exactly as written,
      `verbosityLevel` LOW, read-only, and copies nothing.
   3. `python3 -I scripts/pull_queue.py --harvest --date <today>` saves each result from this session's transcript (the
      worker's included). Then `--plan` again (My Projects' deals query appears once its companies are in), run, harvest.
      A `PROBLEM` line is a result the script cannot read: report it on **Blocked / flagged**; never type a pulled file.
   4. `python3 -I scripts/pull_queue.py --build --date <today> --only <ids>` runs each pull's `--build` (which validates
      against `schemas/pulls/` where a schema exists).
   Right after `rough.py`, before 1b: `--only history,board,my-projects`. History (Ryan, 2026-12-02: "yes add the daily
   history pull") writes `builder-history.csv` (1b reads it); a failed history pull carries the previous one forward and
   prints "NOT PULLED TODAY: …" (**Blocked / flagged**: "call-sheet history is from <date>"). Board (Ryan, 2026-12-03:
   "that is absolutely critical upon any update of this artifcat / dashboard") writes `launch/board-hubspot.json`; My
   Projects (Ryan, 2026-12-07) its files. A failed board or My Projects build writes nothing, `check_run.py` "HubSpot
   fresh" fails and no page is republished (1c). **The same rule holds for any update outside the morning run:** before
   a call sheet, the board or a dashboard is rebuilt and republished, run 1a and 1a4 again in that session.
   **One build, no live patching (Ryan, 2026-12-09, systems plan step 5).** After the pulls' queries are saved, the only
   way to rebuild mid-day is `python3 -I scripts/refresh_today.py --date <today>`: every scripted pull's `--build`, then
   make_launch_sheets → make_callsheets_from_picks → data_health → make_app, then check_run and check_picks. Publish only
   when it prints "READY TO PUBLISH". Never edit a published or built HTML file (app.html, gtm-app.html, shared.html,
   allocation.html), never copy a published version back into `runs/`, and never patch CSS, JS or a data blob by string
   replacement: change the source or the builder script and rebuild. `make_app.py` writes `launch/build.json` (each app's
   sha256); `check_run.py` "One build" rebuilds both apps in a temp folder and fails when a file differs.
   After the Scoreboard pull, the Scoreboard's 2-week calendar (Ryan, 2026-12-07: "a rolling weekly calendar that shows Mike
   and Ben's accomplishments or efforts"): `python3 -I scripts/pull_calendar.py --plan --date <today>`, run its three
   read-only win queries and save them as `runs/<today>/raw/calendar/wins.json` (shape in the printout), then `--build`. Then re-run `scripts/data_health.py --date <today>` before `make_app.py` (Ryan, 2026-12-06: "a"):
   the page ages the meter's HubSpot time live, so a meter built before the pull shows "Refresh failed"; `check_run.py`
   "Data health" fails until it is rebuilt.
1a4. **Elementix refresh for Priority projects (Ryan, 2026-12-03: "Make sure that Elementix is added to that daily refresh
   when Priority Projects are added").** After the board is built and before it, a call sheet or a dashboard is
   published: `python3 -I scripts/board_loan_queue.py --date <today>` writes `runs/<today>/loan-refresh-queue.csv`, every
   Priority project (the board card's lead project) that needs an Elementix loan check now: new to Priority with no
   screen; loans counted but not read; unsure (re-checked every run); clear but older than 7 days
   (`rules/prioritization.json` `loan_screen.refresh`). Screen each with the four checks (who, where, still open, kind;
   construction loans on 3/4 of the lots drop it), READING the loans, not only counting them; append or replace its row in
   `runs/<today>/decisions-loan.csv` (source "Elementix, checked <today>") and its plain two lines and fix in
   `runs/<today>/loan-clarity.csv`. Then rebuild the board. Wake County is screened like every county (Ryan, 2026-12-22). `check_run.py`
   "Elementix" fails while a Priority project has no usable screen, and nothing is republished (1c). This applies
   whenever Keenan's new leads or a midday update add Priority projects, not only in the morning.
1a6. **Web presence, a check inside gate 2 (Ryan, 2026-12-11: "go to the website, determine that it's a builder, determine
   that it's legitimate, or notify us if there's not a website or it doesn't look legit"; D-020, trial to 2026-12-18).**
   After the board is built: `python3 -I scripts/web_lookup.py --queue --date <today>` lists the Pool builders to look up
   (not allocated, not known to us, no company email, no complete lookup or one older than 30 days; up to 20 a day). For
   each, a `haiku` subagent runs a web search ("<builder> <metro> home builder") and answers three questions with the URL
   it read: own website found? homebuilder? legitimate? A directory listing (Angi, Houzz, BuildZoom, BBB, Zillow, LinkedIn,
   Facebook…; rules `intake.web_presence.not_a_website`) is not a website. Record each answer only through
   `python3 -I scripts/web_lookup.py --record --builder "…" --site yes|no --is-builder yes|no|unknown --legit yes|no|unknown
   --url … --by "…"` (the one writer; never edit `data/registry/web-lookups.csv` by hand). Then rebuild: a builder with any
   "no" and no company email moves to "Needs review: web presence" for Ryan; a search outage leaves it queued, never held.
   `refresh_today.py` lists a non-empty queue under BEFORE YOU PUBLISH (D-021).
   **Radar leads, before approval (Ryan, 2026-12-14, "I thought the web presence was one of the first checks?", then "a"):**
   `python3 -I scripts/web_lookup.py --lead-queue --date <today>` lists every Signal Radar lead not on Allocation with no
   lookup yet (approved first; cap `intake.web_presence.before_approval_cap`, 350). Same search and `--record`, with a
   `sonnet` subagent and two searches each. When no website of its own can be confirmed (a person, a holding LLC, two
   searches found nothing), record `--site unknown`: the Radar shows a yellow yield sign, never a hold. `refresh_today.py`
   lists this queue under BEFORE YOU PUBLISH too.
1a5. **The sourcing app (Ryan, 2026-12-03: "Combine the Call Sheet and the Rough Allocation under one artifact as if this
   was a SAAS application").** After the board (`make_launch_sheets.py --date <today>`) and the call sheets
   (`make_callsheets_from_picks.py --out runs/<today>/call-sheets`) are rebuilt and the checks pass:
   First the goal-comparable engagement rate (Ryan, 2026-12-04: "yes, add the goal-comparable engagement rate"), after
   the Scoreboard has pulled its engagement files: the pull queue (1a's method) with `--only engagement-rate`
   (4 queries); the build writes
   `runs/<today>/engagement-rate.json` (it exits 1 and the tab shows the last good day if a pull is missing). Then
   Then the data health meter (Ryan, 2026-12-04): `python3 -I scripts/data_health.py --date <today>` writes
   `runs/<today>/data-health.json` (thresholds and owners in `rules/data_health.json`); `make_app.py` puts it in the top
   bar. Each source that is behind (Keenan's sheet, county filings) goes at the top of Ryan's note as one line: what,
   owner, fix. A failed refresh of our own (HubSpot, Elementix) fails `check_run.py` "Data health" and nothing is
   republished. Keenan's last edit comes from the sheet pull (`scripts/pull_sheet.md` step 1b).
   `python3 -I scripts/scoreboard_page.py --date <today>` and `python3 -I scripts/flow_page.py --date <today>` (the
   Scoreboard and Flow tabs, Ryan 2026-12-04: "two separate tabs"; Flow shows the newest Friday table), then
   `python3 -I scripts/make_app.py --date <today>` writes `runs/<today>/launch/app.html`: Allocation, Call Sheets,
   Scoreboard and Flow under one top bar.
   **D-014: this run publishes both apps; there is no other publisher (the hourly Publisher was retired 2026-12-11).
   `run-status.md` and the run's final reply start with `APPS PUBLISHED: Reps vN / GTM vM` or
   `APPS NOT PUBLISHED: <reason>` (Ryan, 2026-12-14: the Dec 14 run published nothing and still reported success);
   check_run "run_status" fails a run-status without that first line. Write the line with
   `python3 -I scripts/run_status.py --date <today>` (from data/publish-ledger.csv), or `--not-published "<reason>"`;
   never type it (Ryan, 2026-12-16). The pre-commit hook adds it from the ledger if it is missing.**
   Publish it to the board's URL (https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz), omitting `capabilities` so the
   stored set (db for picks, user, HubSpot search_crm_objects for live call dates) carries forward. The two pages stay
   the one home for their own logic; never edit app.html by hand (check_run "One build" fails a hand edit).
   **Ryan's private copy, in lock step (Ryan, 2026-12-04: "this should be refreshed on the same schedule as the A1
   Sourcing Dashboard. both dashboards should always be in lock step").** `make_app.py` also writes
   `runs/<today>/launch/gtm-app.html` (scripts/make_gtm_app.py: the same four tabs plus Radar and GTM Strategist). Before
   it, the Strategist writes `runs/<today>/gtm-decisions.json` (shape: `dashboards/gtm-strategist/v1.1/decisions.json`):
   Ryan's decisions, only items with a Strategist recommendation, each with data date and source; and the HubSpot
   Implementation list for Ron with status To do / Done / Blocked, each item checked read-only in HubSpot first (already
   true = Done or off; Done items drop the following Friday). Every time app.html is published to the board's URL,
   publish gtm-app.html to https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S in the same response (omit `capabilities`),
   and never one without the other. Then every lead-status page from the same ledger state (Lead gates; D-074:
   `.claude/skills/daily/data-refresh.md` step 6.2b, `scripts/lead_pages.py`); never by hand. The GTM app is private to Ryan: never share it or send its link to a rep. The old call sheet links (https://claude.ai/artifact/SEa7re7z2LZ8VCiSpHQsHi and
   Ben's https://claude.ai/artifact/4Rvzwa6wTPMvf29goBZKDb) are pointer pages to the app's #call-sheets since 2026-12-03
   (Ryan: "yes, point the old link to the app"): never publish a call sheet to them again.
1a3. **Fridays: the flow table (PLAN.md section 4; Ryan, 2026-12-03: "yes, build it for tomorrow").** After the Scoreboard
   and 1b, `python3 -I scripts/flow_table.py --date <today>` writes `runs/<today>/flow-table.md` and `.json`: the count
   at each stage from Keenan's sheet to a Deal, against the last table, and the narrowest stage. Put the table and its
   narrowest stage at the top of Ryan's note. Any day may run it; Friday's is the one that picks the next module.
   **Passed builders (Ryan, 2026-12-06: "If they are PASSed, take them off of the Priority Projects and add to the GTM
   Strategist tab for friday clean up").** Before `make_app.py`, read the GTM app's db collection `picks` (ArtifactData
   `list`, url https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S) and write `runs/<today>/launch/picks-snapshot.json` as {builder: pick}; the GTM Strategist tab lists every
   "Pass" from it. On Ryan's word on Friday, clear a pass by setting that pick to "" in the db (the builder returns to
   Allocation).
   **Fridays, map taps (Ryan, 2026-12-06: "put the count in my Friday note").** Read the shared app's db collection
   `map_opens` (ArtifactData `list`, url https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz, page with `query.cursor`) and
   put one line under the flow table: map opens this Mon-Sun week and last week, by list (Ben, Mike; Allocation taps as
   "Allocation"), and how many distinct builders. Opens only, never a viewer's id or name. Not on the Scoreboard (ground rule 7).
1b. **Call sheets and briefs follow the Rough (Ryan, 2026-12-02: "approved, add the rebuild step").** Right after `rough.py`,
   first rebuild the allocation board on today's data: `python3 -I scripts/make_launch_sheets.py --date <today>` (writes
   `runs/<today>/launch/`; Keenan's new leads appear where they rank), then:
   `python3 -I scripts/make_callsheets_from_picks.py --out runs/<today>/call-sheets` (rebuilds Ben's and Mike's call sheets
   from the newest `rough-state.json`, so builders the refill added today get a sheet; a dated copy, never over an earlier
   day's file), then `python3 -I scripts/make_launch_sheets.py --date <today>` (the allocation board on the newest sheet,
   charted at today, each rep's Rough shown as their picks; writes `runs/<today>/launch/`), then
   `python3 -I scripts/check_picks.py --date <today>` (Ryan, 2026-12-02: the board's picks and the call sheets "always need to
   be aligned"; a difference exits 1 and leads **Blocked / flagged**, and the board is not republished), then, unless `rules/workers.json` has `outreach_prep.paused` true or "briefs" is not in `outreach_prep.scope`, `python3 -I scripts/brief_facts.py
   --sheet runs/<today>/call-sheets/ben.html --sheet runs/<today>/call-sheets/mike.html --out runs/<today>/briefs --rough
   runs/<today>/rough-state.json` (the briefs re-rendered
   from the rebuilt sheets; a builder added today gets its first-email draft from Outreach Prep on the next run). A line
   "NOT ON A CALL SHEET" from the first script goes on Blocked / flagged. Both run before `check_run.py`.
1c. **Republish the rep pages (Ryan, 2026-12-02: "make the run republish the rep pages").** After `check_run.py`, and only if
   The Rough passed (or passed on its retry): for each entry in `rules/rep-pages.json`, call `Artifact` with
   `action: "read"` on its `url` (a short `prompt`; the read is required before a publish), then `Artifact` publish with
   `file_path` = its `file` (with `<today>` filled in) and `url` = its `url`. Never pass `force`: if the publish is refused because the page has a newer
   version, leave it, and say so. Write `runs/<today>/rep-pages.md`: one row per page (rep, url, "republished, version …" or
   "not republished: <reason>"). Any page not republished is a line in **Blocked / flagged** and on Ryan's note ("Ben's
   call sheet not updated today: <reason>"). The sheets are private; publishing keeps whatever sharing Ryan set.
2. `python3 -I scripts/rep_dashboard_feed.py --date <today>` (feed files under `runs/<today>/rep-dashboard/<rep>/`).
3. `python3 -I scripts/time_split.py --date <today>`.
4. Dashboard: add "Assumptions in force" (`rules/assumptions.md`, revisit dates passed marked "due") and "Rough status per
   rep" (paste `rough-status.md`, plus `time-split.md`).
5. Last step, only when `rough-approved.json` exists: for each rep dashboard listed in
   `.claude/agent-memory/user-experience-lead/surfaces.md`, `ArtifactData` `get` each of today / hand / comparables / corral (and stats, when the feed writes it)
   for the rep to read its `version`, then one `batch` with a `set` write per file (`file_path` =
   the feed file, collection = file name, doc_id = rep tag, `if_version` pinned when the doc exists). Never write `messages/`
   or `live/`. A rep's page is a copy of the one template made by `scripts/make_rep_dashboard.py` (see
   `runs/2026-11-28/rep-dashboard/README.md`); the manager view reads `team/summary` in its own database (not yet wired). If the approval file is missing, skip the push and say on Ryan's note: "Rep dashboards not updated: allocation not approved."

Notes from Ryan for this run (may be empty): $ARGUMENTS

When finished, reply with: the path of today's run folder, the Blocked / flagged items
from every agent in one list, the three decisions Ryan needs today with your
recommendation on each, and the headline Scoreboard number.
