# Release approvals (on demand: the Release button; the morning run is the backstop)

Ryan, 2026-12-14 (D-029): "Release button launches the run, morning run as backstop"; "the contact check should only be
triggered once new leads are approved to go to the Allocation Pool"; "the web presence check should happen before the loan
check" (D-030). Expert panel, 2026-12-14: a lock, pushes before writes. Ryan, 2026-12-15 (D-035, supersedes D-029): "before
any qualified leads are released fully to the allocated pool, there needs to be a HubSpot check": the Pool waits on HubSpot.

The button saves a doc in Ryan's private app db (https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S), collection
`loan_requests`: `kind: "release"`, `status: "requested"`, `ids` (approved lead ids), `at`; then it fires the on-demand
task "Radar release" with the doc id. The morning run (daily SKILL, "Radar approvals") runs this same runbook first for any
doc still `requested`, or `running` for more than 60 minutes. Call sheets do not change here: they change only in the
morning run. This run never publishes either app itself (D-014); it fires the Data refresh at the end (D-096), which does. It publishes no lead-status
page either: the next run that publishes the apps (Data refresh, Pick release, morning run) rebuilds and publishes Lead gates
from the ledger (D-074, `reference/lead-status-pages.json`).

Order for each released lead:  ① web presence → ② loan check → ③ paid contact → ④ HubSpot → ⑤ Allocation Pool.
④ gates ⑤ (D-035): a lead enters the Pool only when HubSpot holds its company, a contact and its Lead (read back). Until
then it waits on the Radar in **Needs HubSpot**, with what is missing and who fixes it (Strategist, Ron item 17, or Ryan for
a possible duplicate). A builder Ryan already released keeps its place; its gap is flagged.

**A refused push never stops this run (Ryan, 2026-12-24, "A"; D-118).** On 2026-12-24 the cloud permission check refused
even the bare `git push origin main` twice ("Sensitive Information Leakage"), right after the run had read paid contacts
and committed the contact ledgers; 0 of 28 leads got a HubSpot record. Two rules, both always on:
1. **The session that pushes never sees a contact value.** Step 3's paid contact lookups and step 4's HubSpot creates run in
   a subagent (Agent tool, `subagent_type: "builder-prioritization"`, foreground), which reads and writes the git-ignored
   contact files itself and answers with ids, statuses and yes/no flags only: no phone, email or person's name in its
   answer, in this session's text, or in a commit message. Commit messages name counts, never contacts or lookups.
2. **If a push is still refused, go on with the leads; never stop, and never get the push done another way** (no other
   branch, tool, script or relay: the check's answer stands for this session). Record each HubSpot intent in the GTM db
   instead (collection `release_intents`, doc `intent-<doc id>`: `{keys: [...], at}`; ids only), do the HubSpot writes
   (the live duplicate check before every write is what prevents a double), read each back, and finish the run. Set the
   release doc `done` with the real result plus "ledger not pushed: <n> rows", `send_message` the main trunk that line (an
   attended session re-reads HubSpot and records the ledger), and fire the Data refresh as usual: the Pool reads HubSpot.

**Every push is a bare push (D-106; enforced by `scripts/tool_guard.py` since 2026-12-24).** `git add`, `git commit`, `git pull`
and `git push` each run as their own Bash call, nothing chained before or after (no `cd`, `&&`, `|`, `;`, `2>&1`, `-u`):
exactly `git push origin main`. A chained push misses the settings allow list and the cloud permission check refuses it
(the 12-24 auto-Pool release of 28 leads stopped this way). Never push to any other branch name the session suggests.

## 0. Anything to do? Take the lock
- `ArtifactData` `list` on the GTM app, collection `loan_requests`. Work docs with `kind == "release"` and `status ==
  "requested"` (or `running` with `started_at` over 60 minutes ago). The doc id in the task's text goes first. None: end at
  once: no other tool calls, no commit, no message.
- **Run queue first** (Ryan, 2026-12-17, "b"; `reference/run-queue.md`): `ArtifactData` `list` GTM `run_queue` with
  `out_dir`, then `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --start --kind release --key "<the doc's ids, comma-joined>"
  --job "release:<doc id>" --fired-by "Release doc <doc id>"`. Make exactly the `writes` it prints (`batch`, pinned). **TAKE**: go on.
  **QUEUE**: leave the doc `requested`; end with "RELEASE QUEUED behind <holder>" (the holder starts this run when it ends). **DUPLICATE**: set the doc `done`, `result: "same leads as <job>: nothing new"`; end. A refused pinned write = another run won: list again and repeat once;
  refused again = treat as QUEUE. If the db refuses the collection itself (an error, not a version conflict), go on
  without the queue and say so in the final line: a queue fault must never stop a run.
- **Lock:** `ArtifactData` `update` the doc with `if_version` = the version you read: `status: "running"`, `run`: this
  session's id, `started_at` (clock: `date -u +%Y-%m-%dT%H:%M:%SZ`). If the pinned write fails, another run has it: stop.

## 1. Set up
- `git fetch origin main && git checkout -f -B main origin/main` (never work on the copy the container woke up with:
  `reference/publisher-task-retired.md`). Today = US Eastern date. Read CLAUDE.md ground rules: no contact with anyone;
  HubSpot creates only as ground rule 2 allows; every fact sourced.
- `ArtifactData` `list` collection `triage`; save `runs/<today>/radar-triage.json`
  (`{"pulled","source","docs":[{id, decision, builder, project, at, by, override}]}`; keep `override` when a doc has it).
- **HubSpot company match (D-108; Ryan, 2026-12-23: "the cutoff for bringing in the manager is 85%"):** `ArtifactData` `list` collection `company_picks`; save `runs/<today>/company-picks-made.json` (`[{builder, choice, name, score, at, by}]`). Run `python3 -I scripts/company_match.py --date <today>`; for each builder it lists, if it has no candidate yet, search HubSpot companies read only by the builder's name (and its core name) and save every hit to `runs/<today>/company-candidates.csv` (columns of `company-match.csv`; no phone or email). Then `python3 -I scripts/company_match.py --date <today> --apply runs/<today>/company-picks-made.json`: it records the sales manager's picks and the agent's own links (above 0.85 with an identity signal) in `data/registry/` and rewrites `company-picks.json`, the Radar's "Pick the HubSpot company". A lead whose pick is still open waits at HubSpot (owner: the sales manager); never link or create its company before the pick.
- If `runs/<today>/lead-triage.json` is missing, run `python3 -I scripts/lead_triage.py --snap <newest lead snapshot> --date <today>`.
- `python3 -I scripts/load_approved.py --date <today> --todo --ids <the doc's ids>`: the web and loan steps to run.

## 2. ① Web presence, ② loan check
- **Web** (each `step == web`): a `haiku` subagent searches "<builder> <metro> home builder" and answers site found /
  homebuilder / legitimate with the URL it read (a directory is not a website: rules `intake.web_presence.not_a_website`).
  Record only through `python3 -I scripts/web_lookup.py --record --builder "…" --site … --is-builder … --legit … --url … --by "…"`.
  Then `--todo` again: a lead that passed now shows `step == loan`; a held one drops out (it waits for Ryan's review).
- **Loan** (each `step == loan`; also a lead whose stored loan check is older than rules `loan_screen.refresh` allows: the list says "re-check before the release"): the Elementix loan check (four checks; open construction loans covering 75%+ of the lots
  → LOAN IN PLACE). Append to `runs/<today>/lead-loan-checks-<today>.csv` (`id,result,lender,checked_on,note`).
  No address (approximate or missing; rules `loan_screen.no_address_check: builder`; Ryan, 2026-12-14): run the
  builder-level check instead (the builder entity's loans in the county, last 24 months, four checks; a loan on a street the
  project names counts as on the project). Note starts "builder-level check (site not testable)". Entity not found → NO ADDRESS.

## 3. Load, then ③ paid contacts
- `python3 -I scripts/leads.py --date <today>` and `python3 -I scripts/gates.py --date <today>` (the gate engine, live: the
  one gating process; Ryan, 2026-12-16), then `python3 -I scripts/load_approved.py --date <today> --merge` (a lead the
  engine holds is never loaded), `leads.py` and `gates.py` again, then `python3 -I scripts/coverage.py --date <today>` (after every gate run, or the Radar chip reads "Lead checks not counted yet"; then, with `--todo`, when `processing-todo.csv` lists any check: the Builder Prioritization and Processing agent runs it, D-104. Once rules `fixes.processing_step.on` is true (fix 3) that is the Agent tool, `subagent_type: "builder-prioritization"`, prompt "processing <today>", which ends with `coverage.py --report`) and `python3 -I scripts/unlock_queue.py --date <today>`:
  the queue holds only leads the engine puts at step "paid lookup": approved (by Ryan, or by rule with fixes.auto_pool on: data/registry/auto-approvals.csv), every gate passes, no contact on
  file ("the last step before It can be released to the Allocation Pool"), never one already looked up.
- For each queued lead (no daily cap since 2026-12-21; ledger and guard `scripts/tool_guard.py`): Elementix `search` (entity) → `get_entity_associated_people`
  → the officer per `intake.contacts.officer` → `get_contact_status` (free); already unlocked → `get_contact_info` (free);
  else `submit_contact_enrichment` then `get_contact_info`. A contact under a common name must match the builder.
  Write `runs/<today>/lead-contacts-elementix.csv` (git-ignored; columns as in the 2026-12-14 file, with `lookup_status`).
  **A queue row whose `why` says "completes the contact" (D-099; Ryan, 2026-12-21)** already has a phone or an
  email on file and needs the other one: run the same lookup, write what it returns, and add the column `on_file_check`:
  `agrees` when the lookup returns the phone or email already on file (digits only for a phone, lower case for an email),
  `differs` when it returns a different one of that kind, `not_found` when it returns none of that kind. A label only;
  the value on file is read from HubSpot or Keenan's tab in memory and never written to a tracked file.
- `python3 -I scripts/unlock_queue.py --record --date <today>`, then **commit and push at once**
  `data/registry/contact-lookups.csv` and `data/elementix-unlocks.csv` (the outcome and the cap must reach every run).
- `load_approved.py --merge` and `leads.py` again: leads with a usable contact go on to the HubSpot gate (step 4); the rest
  to Needs contact or Needs email with the reason. A lead whose records are not all in HubSpot goes to Needs HubSpot, and
  its Keenan contacts to `runs/<today>/hubspot-pending.csv` for step 4.

## 4. ④ HubSpot: company, contact, Lead (ground rule 2; D-001, D-004, D-025, D-028)
1. `python3 -I scripts/release_creates.py --plan --date <today>` writes `runs/<today>/hubspot-creates.json` (git-ignored).
   Work rows with status `ready`, in this order: `create_company`, `create_contact`, `set_owner`, `create_lead`,
   `set_lead_owner`. A `create_lead` blocked "after its contact is created": once the contact creates are read back, run
   `--plan` again and work the Leads it now marks `ready`, so each Lead is associated to its contact. List `held` and `blocked` rows in the result line (e.g. "waiting on Ron 17").
   **Contact values at plan time (2026-12-25).** The plan restores Keenan's contacts from the D-083 tables in memory, so a
   cloud container needs no private copy. A row held "contact value not in this checkout: re-read the unlocked person <id>
   from Elementix" is a paid contact: the creating subagent (rule 1 above) calls `get_contact_status` then `get_contact_info`
   for that person (already unlocked: no new credit), writes `runs/<today>/lead-contacts-elementix.csv` (git-ignored), and
   runs `--plan` again. A row held for "a contact token, not a value" is never written; a token is never a value.
2. **Intents first, pushed:** `--intent --key <key> --date <today>` for every op you will write, then commit
   `data/hubspot-writes.csv` and push (to main once Ryan's yes is recorded; see step 5). Push rejected → `git fetch origin main && git rebase origin/main`, re-run `--intent`
   (a key now open elsewhere is refused: skip it), push again once; still rejected → stop and leave the doc `running`.
3. For each op:
   - **Live duplicate check, read-only.** Companies by `search.company_description_contains` and each of
     `search.company_names`; contacts by each `search.contact_emails` and `search.contact_phones`; Leads by
     `signal_id` = `search.lead_signal_id`. One clear hit → `--record --status linked` with the id (`--lead-id` for a
     Lead). An unclear hit → `--status failed --note "possible duplicate: <ids>"`, a line for Ryan.
   - **One write** with `manage_crm_objects`: `create_company` (company + its contacts, associated); `create_contact`
     (associated to `company_id`); `set_owner` (updateRequest, company, `hubspot_owner_id` only); `create_lead`
     (createRequest, objectType leads, `lead.properties`, associated to `company_id` and to `contact_id`: a ready Lead always carries one, from our ledger or the board pull's contacts on the company; none → blocked "no contact on the company" (D-035);
     no owner); `set_lead_owner` (updateRequest, objectType leads, `lead_id`, `hubspot_owner_id` only).
     Then `--record --status created` with `--company-id`, `--contact-ids`, `--lead-id` as they apply.
     A refusal for a missing owner (Ron item 17) → `--status failed --note "waiting on Ron 17"`; carry on.
   - **Read back** with `get_crm_objects`: owner, associations and properties match the op → `--status verified`;
     else `failed` with the difference (a line on Ron's list).
4. **Resume:** a key left at `intent` by a run that died → live duplicate search first: found → `linked`; not found →
   `failed --note "resumed: no record"`, then it plans again tomorrow. Never write twice.
5. Never put a phone or an email in the ledger, a note, a doc or a commit: ids only.
6. **Then the gate:** `load_approved.py --merge` and `leads.py` again. Leads whose company, contact and Lead are now read
   back move from Needs HubSpot to the Pool; the rest stay, each with its reason. `check_run.py` (pool_hubspot) fails a
   publish while a Radar lead sits in the Pool without all three.

## 5. ⑤ Close
- `python3 -I scripts/lead_triage.py --snap <snap in runs/<today>/lead-triage.json> --date <today>`, then
  `python3 -I scripts/leads.py --date <today>` and `python3 -I scripts/funnel.py --sync --date <today>`.
- Commit `runs/<today>/` (not the git-ignored files), `data/sheet-<today>/projects.csv`, `data/events/funnel.csv`,
  `data/registry/`, `data/hubspot-writes.csv`, `data/elementix-unlocks.csv` to main: "Release <time> ET: N to Allocation".
  Push (rejected → fetch, rebase, push once). Push to main (Ryan, 2026-12-17: "yes, let Release push to main"; D-066). You
  hold the run-queue lock, so no Data refresh or merge moves main under you. Still rejected after one rebase: push to
  branch `release/<today>`, say so in the result, and send the main trunk one line (it merges it any time).
- `ArtifactData` `update` the doc (pinned): `status: "done"`, `done_at` (clock), `result` like
  "6 to Allocation · 2 need HubSpot (1 waiting on Ron 17, 1 for Ryan: duplicate) · 2 need review (web) · 1 needs a contact · 1 stays (loan in place)",
  and `results`: {lead id: one short line} from `runs/<today>/radar-loaded.json`. Any step that stopped the run:
  `status: "blocked"`, `result` naming it.

## Last: release the run queue (every ending, a stop included)
`ArtifactData` `list` GTM `run_queue` (`out_dir`); `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --finish
--job "release:<doc id>" --status done|blocked --result "<the doc's result line>"`; make its `writes` (pinned). If it names a next job, do what
its `say` line prints (`fire_trigger` with that text, or `send_message` the main trunk for a merge). A run left holding
the lock blocks every other run for 60 minutes.

## Then: refresh the apps (Ryan, 2026-12-21, "that needs to be run now"; D-096)
If this release put at least one lead in the Allocation Pool or changed any lead's Radar group, and no Data refresh is
`running` in the GTM `data_refreshes` collection: `fire_trigger` the Data refresh (`trig_01AbJ6UQjejX8V39C2uUwanK`) with the
text "After release <doc id>: <the doc's result line>. Rebuild so the Allocation Pool and Radar show it." A release is not
finished for Ryan until the Pool he looks at shows it. If `fire_trigger` is refused, `send_message` the main trunk the same
line (it fires the refresh).
