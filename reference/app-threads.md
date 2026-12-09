# How every thread ships the Sourcing app

Ryan, 2026-12-09: "check all 3 ongoing threads that are attempting to improve the app and make sure all 3 are aligned in
the same way." Several threads change and publish the same two apps (shared app
https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz, Ryan's private app https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S).
Whichever publishes last wins, so a build missing another thread's commit undoes its fix (Mike's Loop dots, twice on
Dec 9). **Since 2026-12-09 (Ryan: "Do this for me", after choosing one scheduled publisher and threads split by concept):**
threads do steps 1-3 and 8 only and never publish. The hourly task "Publisher + release approvals (hourly, weekdays)"
(`trig_01SFWxC39unH1f19k8AfWaMn`) is the only publisher. It runs steps 1 and 4-8 whenever main changed since its last publish (`runs/<d>/launch/published-on.txt`)
or a release is requested. To get a fix live sooner, fire that task; don't publish from a thread. Two threads:
LEADS (Radar → triage → Verify → Allocation Pool → contacts → HubSpot creates) and REPS (Rough → Loop → call sheets →
Scoreboard → pulls). They hand off at the Allocation Pool. Handoff: `reference/handoff-leads-2026-12-09.md`.

One protocol, for every thread:

```
1 sync   git fetch && git merge origin/main         (never build on a stale checkout)
2 change code on a branch; Ryan's yes before it goes to main
3 merge  your change to main and push it BEFORE you publish
4 pull   HubSpot pull queue (scripts/pull_queue.py) if the last pull is over 1 hour old
5 build  python3 -I scripts/refresh_today.py --date <d>   (refuses to build when behind origin/main)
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
