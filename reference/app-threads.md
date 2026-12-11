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

One protocol, for every thread:

```
1 sync   git fetch && git merge origin/main         (never build on a stale checkout)
2 change code on a branch; Ryan's yes before it goes to main
3 merge  your change to main and push it BEFORE you publish
4 pull   HubSpot pull queue (scripts/pull_queue.py) if the last pull is over 1 hour old
5 build  python3 -I scripts/refresh_today.py --date <d>   (refuses to build when behind origin/main)
5a fix   run every fix the build prints under "BEFORE YOU PUBLISH" (e.g. due Elementix re-checks, runs/<d>/loan-refresh-queue.csv),
         then rebuild (Ryan, 2026-12-11, D-021: the thread that rebuilds runs the due checks; a Fix line is never left as text)
6 check  READY TO PUBLISH (check_run + check_picks pass); read the picks db before and after
7 publish both apps in one response, from runs/<d>/launch/
8 push   commit runs/<d>/launch/* to main at once, message "republished (vN / vM)"
```

| Situation | Do |
|---|---|
| Publish refused: a newer version is live | `git fetch && git merge origin/main`, rebuild (5), check (6), publish. Never resend the refused build |
| Newer live version not on main | Do not publish over it. Message its thread (send_message) to push first, then rebuild |
| Generated files conflict on merge (`runs/<d>/launch/*`, call sheets) | Take main's copy, then rebuild; never hand-merge generated files |
| `ryan-principles.md` conflicts | Keep both entries (union) |
| Need to rerun `rough.py` mid-day | Don't: it replays from yesterday and drops same-day `rough_remove` changes. If unavoidable, re-apply them |
| Unpushed work in your thread | Push it before another thread publishes; say so in your reply to Ryan |

Threads (Ryan, 2026-12-09, "A": split by concept): **LEADS** (the triage thread: Radar → triage → Verify → Allocation Pool → contacts → HubSpot creates) and **REPS** ("Agent Architecture v1.4": Rough → Loop → call sheets → Scoreboard → HubSpot pulls). They hand off at the Allocation Pool. See `reference/handoff-leads-2026-12-09.md`.

## Mid-day rebuild: pull the app db first (Ryan, 2026-12-11)
A rebuild reads copies of the shared app db. Before any mid-day rebuild: ArtifactData `list` of `engage_checks` and `picks`
to `runs/<today>/launch/engage-checks.json` and `picks.json` (`{"docs": [...]}`), then `rough.py`, `load_picks.py
--released-only --apply` (set `loaded_at` in the db, pinned), `funnel.py --sync`, then `refresh_today.py`. refresh_today
prints this under BEFORE YOU PUBLISH when either copy is older than an hour.
