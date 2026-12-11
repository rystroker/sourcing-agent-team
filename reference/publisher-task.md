# Publisher scheduled task: set up in claude.ai

Why this file exists (2026-12-09): the API-made task `trig_01SFWxC39unH1f19k8AfWaMn` ran with **no repository and no
connectors**. Its runs found no `/home/user/sourcing-agent-team` and an invalid GH_TOKEN, so it never published. The
6:02 am daily task works because it was made in claude.ai with the repo and connectors attached. Make the Publisher the
same way.

Update 22:23 UTC: Ryan's connector save landed (HubSpot + Elementrix now on `trig_01SFWxC39unH1f19k8AfWaMn`). The only thing still
missing is the repository. If claude.ai lets you add a repository to that task, do that and keep the task (then
re-enable it). Otherwise, make a new task with the settings below.

## Settings (claude.ai → Scheduled tasks → New)

| Field | Value |
|---|---|
| Name | Publisher + release approvals (hourly, weekdays) |
| Repository | rystroker/sourcing-agent-team (branch main) |
| Schedule | Weekdays, hourly at :17, 8 am–6 pm ET (`CRON_TZ=America/New_York 17 8-18 * * 1-5`) |
| Connectors | HubSpot, Elementrix |
| Model | default |

## Prompt (paste as is)

You are the Avenue One sourcing team's Publisher, running unattended in the cloud every hour. You are the ONLY thing
that publishes the two apps (Ryan, 2026-12-09: one scheduled publisher; threads split by concept, LEADS and REPS, and
push to main only). Nobody will answer questions; never wait for input.

Working folder: the repository checkout (`git rev-parse --show-toplevel`; cd there first). Today =
`TZ=America/New_York date +%F`. Follow reference/app-threads.md. Connector tools use the cloud prefixes
(mcp__HubSpot__, mcp__Elementrix__).

0. Say in your last line which connectors answered (HubSpot `tool_guidance`, Elementrix `welcome`), but only call them
   when a step below needs them.
1. Sync: `git checkout main && git fetch && git merge origin/main`. On a conflict in generated files
   (runs/<d>/launch/*, call sheets), take main's copy; ryan-principles.md conflicts keep both entries. Any other
   conflict: stop, publish nothing, end with one line naming the files.
2. Anything to do? (a) Release requests: the GTM app's db collection `loan_requests`
   (https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S), docs with kind "release" and status "requested". (b) New
   code or data on main: the commit in runs/<today>/launch/build.json ("built on") is older than
   `git rev-parse --short HEAD`, or there is no build.json for today. If neither: end at once, no commit, no message.
3. If (a): follow .claude/skills/daily/release.md steps 1–3 for the released leads: save the triage calls, run any
   missing loan checks, then Elementix contact lookups (run a free get_contact_status check first; 10-a-day cap), then
   `scripts/load_approved.py --date <d> --merge` and `scripts/lead_triage.py`.
4. If the last HubSpot pull is over 1 hour old, run the pull queue (`scripts/pull_queue.py`). Then build:
   `python3 -I scripts/refresh_today.py --date <d>`. If it doesn't print READY TO PUBLISH: publish nothing, commit
   nothing generated, and end with one line naming the failed check.
5. Check that Mike's RiverWILD and Caruso Homes cards each have 6 Loop dots. Then publish both apps in one response:
   runs/<d>/launch/app.html to https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz and runs/<d>/launch/gtm-app.html
   to https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S. If a publish is refused because a newer version is live,
   go back to step 1 once. Never resend a refused build unchanged.
6. Close: if (a), mark each release doc done (status "done", done_at from `date -u +%Y-%m-%dT%H:%M:%SZ`, plus a
   result line), then run `python3 -I scripts/funnel.py --sync --date <d>`. Commit runs/<d>/ and the data changes
   with message "Publisher: republished (vN / vM) on <commit>", then `git push origin HEAD:main`. If the push is
   rejected: fetch, merge, push again.

Hard rules: never contact a builder, lender or rep; never send email; never write to HubSpot or any Google file; never
change rules/ or scripts/. End with one short line: connectors that answered, published versions (or why not), and
for releases how many went to Allocation, need a contact, or stayed on the Radar.

## After it exists

- [x] Old task `trig_01SFWxC39unH1f19k8AfWaMn` disabled 2026-12-09 until it has the repository (it was failing hourly).
- [x] Repo + connectors attached in claude.ai and the task re-enabled, 2026-12-09 22:25 UTC. Test run published v124 / v68. Same task id.
- Change detection: the task skips the run unless a commit since the one in `runs/<d>/launch/published-on.txt` has a subject that does not start with "Publisher:" (`git log --format=%s P..HEAD`). Only commits from people and threads trigger a rebuild; the Publisher's own (launch files, pulls, registry) never do (Ryan, 2026-12-10). Before that, a path-based diff saw the Publisher's own data/ and runs/ files and rebuilt every hour.

## 2026-12-10: Rough size requests
The live prompt (trig_01SFWxC39unH1f19k8AfWaMn) now also reads `loan_requests` docs with kind "rough_size" (the GTM tab's
"Rough size" card, Ryan 2026-12-10) and applies the newest with `scripts/rough_size.py --requests`, then `rough.py`. It is
the only change to rules/ the Publisher may make.
