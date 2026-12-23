# How every thread ships the Sourcing app

Ryan, 2026-12-09: "check all 3 ongoing threads that are attempting to improve the app and make sure all 3 are aligned in
the same way." Several threads change and publish the same two apps (shared app
https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz, Ryan's private app https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S).
Whichever publishes last wins, so a build missing another thread's commit undoes its fix (Mike's Loop dots, twice on
Dec 9). **Since 2026-12-11 (Ryan: "c", then "yes" to delete the hourly Publisher; decision D-014):** there is no
scheduled publisher (its prompt is kept in `reference/publisher-task-retired.md`). The thread that changes main publishes,
with the steps below; the 6:02 am morning run refreshes HubSpot and publishes once a day. Two threads:
LEADS (Radar → triage → Verify → Allocation Pool → contacts → HubSpot creates) and REPS (Rough → Loop → call sheets →
Scoreboard → pulls). They hand off at the Allocation Pool. Handoff: `reference/handoff-leads-2026-12-09.md`.

One protocol, for every thread (since 2026-12-17 steps 3 to 8 belong to the main trunk; see the next section):

```
1 sync   git fetch && git merge origin/main         (never build on a stale checkout)
2 change code on a branch; Ryan's yes before it goes to main
3 merge  your change to main and push it BEFORE you publish
4 pull   oldest HubSpot pull over 2 hours old (D-036)? fire the "Data refresh" run (fire_trigger, reference/data-refresh-task.json)
         and let it publish; it also runs on a schedule. Inside 2 hours, a layout or wording change goes out by the
         on-demand "Format publish" (.claude/skills/daily/format-publish.md, D-077): no pulls, same data,
         refused when any page's data differs. Ryan says "format" (Format publish) or "data" (Data refresh); neither = ask him
5 build  python3 -I scripts/refresh_today.py --date <d>   (refuses to build when behind origin/main)
5a fix   run every fix the build prints under "BEFORE YOU PUBLISH" (e.g. due Elementix re-checks, runs/<d>/loan-refresh-queue.csv),
         then rebuild (Ryan, 2026-12-11, D-021: the thread that rebuilds runs the due checks; a Fix line is never left as text)
6 check  READY TO PUBLISH (check_run + check_picks pass); read the picks db before and after
6a live  Artifact read both apps; python3 -I scripts/publish_ledger.py --check --app gtm|reps --live <saved read file>
         BLOCK = an outside publish is live: port it into code, never publish over it (refresh_today refuses without it)
7 publish both apps in one response, from runs/<d>/launch/ (tool_guard refuses an app publish with a pull over 2 h old,
         a hand-edited build, or an override without Ryan's words: D-036)
7a record python3 -I scripts/publish_ledger.py --record --app gtm|reps --file <published html> --version vN --thread <name>
         (the PostToolUse hook scripts/ledger_hook.py also records it the moment the publish succeeds; Ryan, 2026-12-16)
7b pages every lead-status page in reference/lead-status-pages.json (Lead gates; Gate Tuning when its snapshot changed) from the
         same ledger state, in the same run: python3 -I scripts/lead_pages.py --build / --ready (data-refresh.md 6.2b).
         None is published by hand (D-074); a page that fails its check stops that page only
8 push   commit runs/<d>/launch/* and data/publish-ledger.csv to main at once, message "republished (vN / vM)"
```

## One merger, one decision desk, rep screens once a day (Ryan, 2026-12-17: "2 and 3 and implement the one-merger")
Operations audit (`runs/2026-12-17/ops-audit/`): 15 sessions pushed to main on 2026-12-17, so changes missed the 2-hourly
Data refresh or landed on branches. Three rules, D-060 to D-062:
- **One merger (D-060).** Only the main trunk thread merges and pushes to main. The Daily run, the Data refresh and the
  Pick release and the Radar release (D-066) push their own run files. Every other thread pushes a branch and sends the main trunk one line with
  send_message: branch, what changed, Ryan's words. `scripts/tool_guard.py` refuses a push to main from any other cloud
  session (`.claude/guardrails.json` "main_writers"). The main trunk runs `python3 -I scripts/merge_desk.py --check <branches>`
  (a trial merge that runs the branch's script self-tests, `check_run --test` and today's gate; any failure is HOLD)
  and merges what it says MERGE NOW: in the 15 minutes before the 11:37 AM and 3:37 PM Data refresh, or after the
  5:37 PM one. Release branches and urgent data fixes (a stopped publish, a wrong number live) merge any time.
  Before merging, the main trunk takes the run queue lock (`scripts/run_queue.py --start --kind merge --job merge:<HHMM>`,
  `reference/run-queue.md`) and releases it after the push. A branch's new decisions carry `D-NEW-<tag>`, never a number;
  after the merge the main trunk runs `python3 -I scripts/decisions.py --number` (D-068), and tool_guard refuses
  a push to main while `data/decisions.csv` still has a D-NEW row, so no Data refresh or release builds from a main that moves under it.
- **One decision desk (D-061).** Threads do not ask Ryan questions. They send them to the main trunk, which puts them on
  one slate ("Decisions waiting", in the dashboard and its reply to Ryan), each in his format, one at a time.
- **No "verify it published" reminders** (Ryan, 2026-12-17, "go"): the Health check (`.claude/skills/daily/health.md`, 7:06,
  11:06, 3:06, 6:06 ET) reads every run's result and the comments, and reports only when something is wrong or new.
- **Rep screens change once a day (D-062).** A change to a rep-facing file (list in "main_writers" "rep_facing") merges
  only after the 5:37 PM Data refresh and goes live with the next morning run. HubSpot data still refreshes all day.

## No hand edits to the Rough or the picks (Ryan, 2026-12-16: "way too much iteration"; one-door plan)
- No thread edits `runs/<d>/rough-state.json`, the funnel log's Rough records or the GTM `picks` db by hand. Slots change
  only through `rough.py`, `load_picks.py` and `rough_remove.py`; a builder that fails a gate does not progress (D-047).
- A Pool or Rough problem is fixed in the code that caused it, never on the one builder (plan: one door, `pool.json`).

## One writer per app (Ryan, 2026-12-14)
The Radar edits at 19:42Z and 19:52Z on Dec 14 came from the Claude chat on the GTM app page itself: it edited and
republished the live page, and never reached git. Rules:
- **Only repo threads publish the apps.** The chat on an app page is for questions. A change Ryan wants goes in as a
  page comment; the owning thread (Radar tab: "Signal Radar optimization"; Reps app and everything else: the trunk
  thread) makes it in git and publishes.
- **Every publish is in `data/publish-ledger.csv`** (app, version, sha256 of the page body, commit, thread). Step 6a reads
  the live page and checks it against the newest row; the 6:17 am check does the same each morning.
- **Status comes from main and today's pulls, never a chat's memory.** Before saying "done" or "blocked", check main.

| Situation | Do |
|---|---|
| Publish refused: a newer version is live | `git fetch && git merge origin/main`, rebuild (5), check (6), publish. Never resend the refused build |
| Newer live version not on main | Do not publish over it. Message its thread (send_message) to push first, then rebuild |
| Generated files conflict on merge (`runs/<d>/launch/*`, call sheets) | Take main's copy, then rebuild; never hand-merge generated files |
| `ryan-principles.md` conflicts | Keep both entries (union) |
| Need to rerun `rough.py` mid-day | Safe since 2026-12-14: `rough.py` carries same-day `rough_remove` events from the funnel log and `load_picks.py --released-only --apply` re-applies picks loaded today. Run the whole Rough block (rough.py, load_picks, funnel.py --sync), then rebuild |
| `refresh_today.py` says NOT READY | Fire the on-demand **Data refresh** run (`.claude/skills/daily/data-refresh.md`, `reference/data-refresh-task.json`), or run its steps. Never grant your own override: `--ack` needs `--ryan-yes "<Ryan's exact words>"`, and check_run fails a build without them (Ryan, 2026-12-15) |
| Unpushed work in your thread | Push it before another thread publishes; say so in your reply to Ryan |

Threads (Ryan, 2026-12-09, "A": split by concept): **LEADS** (the triage thread: Radar → triage → Verify → Allocation Pool → contacts → HubSpot creates) and **REPS** ("Agent Architecture v1.4": Rough → Loop → call sheets → Scoreboard → HubSpot pulls). They hand off at the Allocation Pool. See `reference/handoff-leads-2026-12-09.md`.

## Mid-day rebuild: pull the app db first (Ryan, 2026-12-11)
A rebuild reads copies of the app dbs. Before any mid-day rebuild: ArtifactData `list` of `engage_checks` (Sourcing app) and
`picks` (**GTM app**, https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S; Ryan, 2026-12-14: picks live only there, the Sourcing app mirrors them read-only)
to `runs/<today>/launch/engage-checks.json` and `picks.json` (`{"docs": [...]}`), then `rough.py`, `load_picks.py
--released-only --apply` (set `loaded_at` in the db, pinned), `funnel.py --sync`, then `refresh_today.py`. refresh_today
prints this under BEFORE YOU PUBLISH when either copy is older than an hour.

## Messages between threads (Ryan, 2026-12-23)
"always allow claude to send a message to another session - just make sure that I am able to see that note on both sessions".
- `send_message` to another session never asks for permission (`.claude/settings.json` allow list).
- The receiving session shows the note as its own turn. The sending session shows it too: every reply that sent a message
  quotes it in full (or its key lines if long), with the target thread's name, under "Sent to <thread>".
