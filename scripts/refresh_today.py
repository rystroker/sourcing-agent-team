#!/usr/bin/env python3 -I
"""The one way to republish mid-day (systems plan step 5, "one build, no live patching"; Ryan, 2026-12-09). The apps are
built only from the run's dated sources; a published copy is never edited in place. Rebuild with this, then publish.

    python3 -I scripts/refresh_today.py --date <today>            rebuild + checks; exit 1 if anything fails
    python3 -I scripts/refresh_today.py --date <today> --dry-run  print the steps only

Order (each step reads only what the steps before it wrote, and the newest pull wins):
  1. Scripted pulls, --build only, for each pull whose results are saved under runs/<today>/raw/<pull>/ (the queries
     themselves are run by an agent beforehand: see each script's docstring). A build that cannot run (results missing)
     keeps the file it already has and is reported.
  2. make_launch_sheets.py --date        the Allocation board
  3. make_callsheets_from_picks.py --date --out runs/<today>/call-sheets
  4. scoreboard_page.py, flow_page.py --date   (the Scoreboard and Flow tabs; make_app reads them)
     data_health.py --date
  4a. lib/pii.py --redact-run             phones and emails become tokens in the run's kept files (Kit.who reads them live)
  5. make_app.py --date                   both apps, plus launch/build.json (the build record check_run compares)
  6. check_run.py --date --baseline <the live build's findings>, check_picks.py --date: check_run blocks only on a
     blocking check with a finding the live build did not have; flags never block (rules "checks"; Ryan, 2026-12-10).
Rebuilding the same sources twice gives byte-identical apps. Stdlib only; no connector call."""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (script, raw folder whose plan.json marks a pull planned today)
PULLS = [("pull_company_match.py", "company-match"), ("pull_lead_hubspot.py", "lead-hubspot"), ("pull_rough_activity.py", "rough-activity"),
         ("pull_board_hubspot.py", "board-hubspot"), ("pull_my_projects.py", "my-projects"), ("pull_history.py", "history"),
         ("pull_scoreboard_deals.py", "scoreboard-deals")]   # the Scoreboard's deals and game points (2026-12-15)


BLOCKERS_PATH = os.path.join(ROOT, "reference", "publish-blockers.json")
try:
    BLOCKERS = json.load(open(BLOCKERS_PATH, encoding="utf-8"))["checks"]
except (OSError, ValueError, KeyError):
    BLOCKERS = {}


def blocker_level(check_id):
    """'app', 'lead' or 'stop' from reference/publish-blockers.json; a 'health:<source>' id falls back to 'health:*';
    an unknown id blocks ('app')."""
    e = BLOCKERS.get(check_id) or (BLOCKERS.get("health:*") if str(check_id).startswith("health:") else None)
    return (e or {}).get("level", "app")


def blocker_refresh(check_id):
    """True when this item may stop a Data refresh (registry refresh: true); unknown ids do (fail safe)."""
    e = BLOCKERS.get(check_id) or (BLOCKERS.get("health:*") if str(check_id).startswith("health:") else None)
    return True if e is None else bool(e.get("refresh"))


def steps(date, mode="morning"):
    run = os.path.join(ROOT, "runs", date)
    out = []
    for script, raw in PULLS:
        if os.path.exists(os.path.join(run, "raw", raw, "plan.json")) or os.path.exists(os.path.join(run, "raw", raw, "pulled.json")):
            out.append(("pull", [script, "--build", "--date", date]))
    out += [("build", ["make_launch_sheets.py", "--date", date]),
            ("build", ["make_callsheets_from_picks.py", "--date", date, "--out", os.path.join("runs", date, "call-sheets")]),
            ("build", ["scoreboard_page.py", "--date", date]),   # the Scoreboard and Flow tabs make_app reads
            ("build", ["flow_page.py", "--date", date]),
            ("build", ["data_health.py", "--date", date]),
            ("build", ["decisions.py", "--render", "--date", date]),   # the decisions register: view + rules in force
            ("build", ["projects_funnel.py", "--date", date]),   # one funnel (shadow), read by the GTM tab
            # contact values out of every kept file and page before the apps embed them; pages read them live (2026-12-15)
            ("build", [os.path.join("..", "lib", "pii.py"), "--redact-run", date]),
            ("build", ["make_app.py", "--date", date]),
            # the live build's findings (launch/build-checks.json as last published) are the baseline: no regression
            ("check", ["check_run.py", "--date", date, "--baseline", os.path.join(run, "launch", "build-checks.live.json")]
             + (["--refresh"] if mode == "refresh" else [])),   # refresh: only the 3 dangers block (Ryan, 2026-12-16)
            ("check", ["check_picks.py", "--date", date]),
            # check_run adds its flags to data/open-items.csv; PLAN.md section 12 is rendered from it in the same build, so the
            # MVP gate's "open items" never reads a stale table (Ryan, 2026-12-10)
            ("build", ["open_items.py", "--render"])]
    return out


def behind_main():
    """Ryan, 2026-12-09: "check all 3 ongoing threads that are attempting to improve the app and make sure all 3 are aligned
    in the same way". Three threads publish the same two apps; a build that lacks main's newest commit silently undoes
    another thread's fix when it is published (Mike's Loop dots, twice on Dec 9). Returns a reason, or "" when this
    checkout already holds origin/main (reference/app-threads.md)."""
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    f = g("fetch", "-q", "origin", "main")
    if f.returncode:
        return "could not fetch origin/main: " + (f.stderr.strip()[:200] or "no reason given")
    if g("merge-base", "--is-ancestor", "origin/main", "HEAD").returncode:
        return "this checkout is behind origin/main: run `git merge origin/main` (or pull), then rebuild"
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ack", default="", help="publish anyway with due fixes listed; the reason goes into launch/build.json. "
                    "Needs --ryan-yes (D-021 override; Ryan, 2026-12-15)")
    ap.add_argument("--ryan-yes", default="", help="Ryan's exact words approving this override (required with --ack); "
                    "recorded in launch/build.json. Without his words, fire the \"Data refresh\" run instead "
                    "(.claude/skills/daily/data-refresh.md)")
    ap.add_argument("--no-sync-check", action="store_true", help="tests only: skip the origin/main check")
    ap.add_argument("--mode", choices=["morning", "refresh"], default="morning",
                    help="refresh = the Data refresh's own short list (Ryan, 2026-12-16, 'yes, execute all five changes'): only "
                         "bad data, a contact leak or overwriting someone's work stops it; every other item is a warning")
    a = ap.parse_args()
    # Ryan, 2026-12-15 (data freshness): an override is Ryan's call, not the thread's. Threads self-granted --ack on
    # 2026-12-11, -14 and -15 and published 5-hour-old pulls; an --ack now needs his exact words.
    if a.ack and not a.ryan_yes.strip():
        print("REFUSED: --ack needs --ryan-yes \"<Ryan's exact words>\". A thread may not grant its own override (D-021). "
              "For a full refresh, fire the \"Data refresh\" run (.claude/skills/daily/data-refresh.md); nothing built.")
        return 2
    if not a.dry_run and not a.no_sync_check:
        why = behind_main()
        if why:
            print(f"STOPPED before building: {why}. Nothing built; see reference/app-threads.md.")
            return 1
    failed = []
    live = os.path.join(ROOT, "runs", a.date, "launch", "build-checks.json")   # as committed with the last publish; check_run falls back to the newest earlier published build when this is missing
    if not a.dry_run and os.path.exists(live):
        import shutil
        shutil.copyfile(live, live.replace("build-checks.json", "build-checks.live.json"))
    for kind, cmd in steps(a.date, a.mode):
        line = "python3 -I scripts/" + " ".join(cmd)
        if a.dry_run:
            print(line); continue
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", cmd[0])] + cmd[1:], cwd=ROOT,
                           capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or [""])[-1][:160]
        print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {line}\n     {tail}")
        if r.returncode:
            failed.append((kind, cmd[0]))
            if kind == "build":   # a later step would read a half-built run: stop here
                print("\nSTOPPED: a build step failed; nothing to publish.\n" + r.stdout[-1500:] + r.stderr[-1500:])
                return 1
    if a.dry_run:
        return 0
    if failed:
        print("\nNOT READY TO PUBLISH: " + ", ".join(f"{k} {c}" for k, c in failed)
              + " (a pull that failed keeps its earlier file; a failed check means do not publish)")
        return 1
    # Ryan, 2026-12-11 (D-021): a data-health Fix is work for the thread that rebuilds, not text. Every source that is not
    # ok and has a fix Claude can do is printed here, first, so the thread runs it and rebuilds before it publishes.
    try:
        _dh = json.load(open(os.path.join(ROOT, "runs", a.date, "data-health.json"), encoding="utf-8"))["sources"]
        _todo = [("health:" + k, f"{v.get('label', k)}: {v['fix']}") for k, v in _dh.items() if v.get("status") != "ok"
                 and v.get("fix") and "Claude" in str(v.get("owner", ""))]
    except (OSError, ValueError, KeyError):
        _todo = []
    try:   # Web presence (D-020): the day's lookup queue is work too (daily SKILL step 1a6)
        import csv as _csv
        _q = list(_csv.DictReader(open(os.path.join(ROOT, "runs", a.date, "web-lookup-queue.csv"), encoding="utf-8")))
        if _q:
            _todo.append(("web_queue", f"Web presence: look up {len(_q)} builder(s) and record each with scripts/web_lookup.py --record "
                         f"(queue: runs/{a.date}/web-lookup-queue.csv; daily SKILL step 1a6)"))
    except OSError:
        pass
    try:   # Ryan, 2026-12-14 ("a"): Radar leads are looked up before approval (web_lookup.py --lead-queue; daily SKILL 1a6)
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import web_lookup as _WL
        _lq = _WL.lead_queue(a.date)
        if _lq:
            _todo.append(("radar_web", f"Web presence (Radar, before approval): look up {len(_lq)} builder(s): python3 -I scripts/web_lookup.py "
                         f"--lead-queue --date {a.date}, then --record each (daily SKILL step 1a6)"))
    except Exception:
        pass
    # Ryan, 2026-12-11 ("why are they still yellow w no automatic slot opening?"; "the most recent allocations did not make
    # it to the call sheets"): a rebuild reads copies of the app db (Quick check answers, Ryan's picks). A copy older than
    # an hour means saves and releases since then are missing: pull both, then run the Rough block, then rebuild
    import time as _t
    _old = [n for n in ("engage-checks.json", "picks.json")
            if (_t.time() - os.path.getmtime(os.path.join(ROOT, "runs", a.date, "launch", n)) if
                os.path.exists(os.path.join(ROOT, "runs", a.date, "launch", n)) else 1e9) > 3600]
    if _old:
        _todo.insert(0, ("app_db_copy", f"Rep answers and Ryan's releases: {', '.join(_old)} older than 1 hour. ArtifactData list engage_checks and "
                        f"picks to runs/{a.date}/launch/, then rough.py, load_picks.py --released-only --apply (set loaded_at), "
                        "funnel.py --sync (daily SKILL, Rough block)"))
    # Ryan, 2026-12-14 ("Something is wrong with Mike's The Rough"; then "a. alternatively, we can just make sure to run a
    # HubSpot refresh every time a Build is requested"): a mid-day HubSpot pull refreshed the activity files but the Rough
    # (circles, engagements, open slots) stayed at the morning build. The Rough records the content of the activity files
    # it used; when today's files differ (or the HubSpot pull is over an hour old), the build is not ready.
    try:
        import rough as _RO
        _rs = json.load(open(os.path.join(ROOT, "runs", a.date, "rough-state.json"), encoding="utf-8"))
        _now = _RO.inputs_sha256(os.path.join(ROOT, "runs", a.date))
        _was = _rs.get("inputs_sha256")
        if _was is None or _was != _now:
            _chg = sorted(k for k in set(_now) | set(_was or {}) if (_was or {}).get(k) != _now.get(k))
            _todo.insert(0, ("rough_stale", "The Rough is older than today's HubSpot activity (" + (", ".join(_chg) or "no record of its inputs")
                            + "): run the Rough block (ArtifactData list engage_checks and picks to launch/, rough.py, "
                              "load_picks.py --released-only --apply, funnel.py --sync), then rebuild"))
    except (OSError, ValueError, ImportError):
        pass
    # Ryan, 2026-12-14 (outside publishes from the chat on the app page): before publishing, the live pages are read and
    # checked against the publish ledger (scripts/publish_ledger.py). Missing or older than 1 hour = a due step; a
    # BLOCK result = an outside publish is live and must be ported (or overwritten on Ryan's yes, via --ack).
    _lc_p = os.path.join(ROOT, "runs", a.date, "launch", "live-check.json")
    try:
        _lc = json.load(open(_lc_p, encoding="utf-8"))
    except (OSError, ValueError):
        _lc = {}
    # D-074: live-check.json also holds the lead-status pages' checks (gates, tuning); a page's outside publish
    # stops that page only (scripts/lead_pages.py --ready), never the apps, so only the two apps count here
    _lc = {k: v for k, v in _lc.items() if k in ("gtm", "reps")}
    _lc_age = (_t.time() - os.path.getmtime(_lc_p)) if os.path.exists(_lc_p) else 1e9
    _blk = [f"{k}: {v.get('message', '')}" for k, v in _lc.items() if v.get("status") == "block"]
    # Ryan, 2026-12-16 ("go fix the outside-publish problem"): one app's outside publish holds that app only. The other app
    # still publishes (a bulkhead: an edit on Ryan's GTM page never leaves the reps on stale data). launch/build.json
    # "hold" names the held app; tool_guard refuses publishing it until the edit is ported or Ryan says overwrite.
    _held_apps = sorted(k for k, v in _lc.items() if v.get("status") == "block")
    if _blk and len(_held_apps) < len({"gtm", "reps"} & set(_lc) | {"gtm", "reps"}):
        print("\nHOLD (outside publish; this app is not republished, the other one is): " + " | ".join(_blk))
        try:
            _bp = os.path.join(ROOT, "runs", a.date, "launch", "build.json")
            _b = json.load(open(_bp, encoding="utf-8"))
            _b["hold"] = {k: _lc[k].get("message", "") for k in _held_apps}
            json.dump(_b, open(_bp, "w", encoding="utf-8"), indent=1)
        except (OSError, ValueError):
            pass
        _blk = []
    if _blk:
        _todo.insert(0, ("outside_publish", "OUTSIDE PUBLISH LIVE (port it into code first, or --ack with Ryan's yes to overwrite): " + " | ".join(_blk)))
    elif _lc_age > 3600 or not {"gtm", "reps"} <= set(_lc):
        _todo.insert(0, ("live_check", "Live apps: Artifact read both apps, then python3 -I scripts/publish_ledger.py --check --app gtm|reps "
                        f"--live <saved read file> --date {a.date} (catches an outside publish; reference/app-threads.md step 6a)"))
    # Ryan, 2026-12-11 ("didn't we already discuss this problem?"): a printed list was skipped all afternoon. A due fix
    # now blocks the build; the only way past it is --ack "<reason>" --ryan-yes "<his words>", recorded in launch/build.json for the GTM page.
    # Ryan, 2026-12-15 ("we must stop this from happening", "a"): a problem with one lead holds that lead, never the app.
    # Each item is typed in reference/publish-blockers.json: "lead" items are listed and the publish goes ahead (the leads
    # wait at their gate); "app" and "stop" items block. An id missing from the registry blocks (and check_run fails it).
    _held = [(k, m) for k, m in _todo if blocker_level(k) == "lead"]
    _todo = [(k, m) for k, m in _todo if blocker_level(k) != "lead"]
    if a.mode == "refresh":   # the refresh's own list: an item blocks only when the registry marks it refresh: true
        _warn = [(k, m) for k, m in _todo if not blocker_refresh(k)]
        _todo = [(k, m) for k, m in _todo if blocker_refresh(k)]
        if _warn:
            print("\nWARNINGS FOR THE MORNING RUN (refresh mode: these do not stop a Data refresh):\n  - "
                  + "\n  - ".join(f"[{k}] {m}" for k, m in _warn))
            _held += _warn
    if _held:
        print("\nHELD, NOT BLOCKING (these leads wait at their gate; the publish goes ahead):\n  - "
              + "\n  - ".join(f"[{k}] {m}" for k, m in _held))
        try:
            _bp = os.path.join(ROOT, "runs", a.date, "launch", "build.json")
            _b = json.load(open(_bp, encoding="utf-8"))
            _b["held"] = [{"id": k, "what": m} for k, m in _held]
            json.dump(_b, open(_bp, "w", encoding="utf-8"), indent=1)
        except (OSError, ValueError):
            pass
    if _todo:
        print("\nBEFORE YOU PUBLISH (D-021: run these, then rebuild):\n  - " + "\n  - ".join(
            f"[{k}] {m}" + (f" (needs a person: {BLOCKERS.get(k, {}).get('owner')})" if blocker_level(k) == "stop" else "")
            for k, m in _todo))
        if not a.ack:
            print("\nNOT READY TO PUBLISH: D-021 fixes are due (above). Run them and rebuild, or fire the \"Data refresh\" run "
                  "(.claude/skills/daily/data-refresh.md). Only Ryan can override: --ack \"<reason>\" --ryan-yes \"<his words>\".")
            return 1
        try:
            _bp = os.path.join(ROOT, "runs", a.date, "launch", "build.json")
            _b = json.load(open(_bp, encoding="utf-8"))
            _b["d021_ack"] = {"reason": a.ack, "ryan_yes": a.ryan_yes.strip(), "due": [m for _, m in _todo]}
            json.dump(_b, open(_bp, "w", encoding="utf-8"), indent=1)
        except (OSError, ValueError):
            pass
        print(f"\nPUBLISHING WITH DUE FIXES, acknowledged: {a.ack} (Ryan: \"{a.ryan_yes.strip()}\")")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"\nREADY TO PUBLISH: runs/{a.date}/launch/app.html and gtm-app.html (build record: launch/build.json), built on {head}. "
          "Publish now, then record each publish (scripts/publish_ledger.py --record --app gtm|reps --file <published html> "
          "--version vN --thread <name>) and commit data/publish-ledger.csv with the launch files to main at once "
          "(reference/app-threads.md).")
    print(f"THEN THE LEAD PAGES (D-074): python3 -I scripts/lead_pages.py --build --date {a.date}, check each page "
          f"live (publish_ledger.py --check --app <key>), lead_pages.py --ready --date {a.date}, publish each PUBLISH line in the same "
          "run. A page it STOPS is named in the run's last line; the apps still publish.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
