#!/usr/bin/env python3 -I
"""Format publish: a layout or wording change goes live in ~2 minutes on the last Data refresh's data (D-077).

Ryan, 2026-12-18 ("a", after "When I adjust a format, I don't need to refresh everything"): no HubSpot, Elementix or
Sheets call. The pages (GTM, Reps, Lead gates) are rebuilt with main's new code from the files the last full refresh
committed for today, and published only when a proof says nothing but presentation changed. Ryan, 2026-12-18: "I'll say
"format" and/or "data" to clarify": "format" = this run; "data" or both = the full Data refresh; neither = ask him.
Runbook: .claude/skills/daily/format-publish.md.

Inputs (what the builders read): every file the full refresh wrote and committed under runs/<d>/ and data/ (the pulls'
outputs, rough-state, picks/engage-checks copies, gates and ledger files, data-health). Nothing is re-pulled and nothing
git ignores is read: a rebuild from a clean checkout of main gives the refresh's pages (2026-12-18: byte-identical apps).
Builders that are not page builders (pulls, data_health, decisions --render, projects_funnel, rough, gates) never run.

    python3 -I scripts/format_publish.py --plan  --date D
    python3 -I scripts/format_publish.py --build --date D
        1 fresh   the last full refresh (data-health.json HubSpot time) is today (ET) and at most 2.5 h old; the apps
                  also keep D-036's limit (guardrails publish_gate max_age_hours, 2 h; tool_guard enforces it)
        2 clean   no uncommitted change under runs/<d>/ or data/ (the inputs are main's)
        3 build   the page builders only (STEPS), Lead gates with gates_page.py --format (its own stamps, same comparison)
        4 inputs  any file the build changed that is not a page output (PAGE_OUT) = data moved: restored, then refused
        5 checks  check_run --refresh against the live build's findings, check_picks, the Rough's inputs unchanged
                  (rough_stale), Lead gates' counts equal the ledger's (lead_pages views_agree)
        writes runs/<d>/launch/format-publish.json (each page's file, body hash and data print)
    (then: Artifact read each page; save it)
    python3 -I scripts/format_publish.py --check --date D --live gtm=<file> --live reps=<file> --live gates=<file>
        per page: outside publish (publish_ledger --check, same rule) = stop; the rebuilt page's data print differs from the
        live page's = "needs a full refresh: <page> data differs"; same body as live = SKIP; a rep-facing file changed since
        the Reps app's last publish = HOLD Reps (D-062: rep screens change with the morning run). Prints PUBLISH lines.
    python3 -I scripts/format_publish.py --final --date D     the one closing line, from the ledger
    python3 -I scripts/format_publish.py --test
Stdlib only; no connector call; never publishes.
"""
import hashlib, argparse, datetime as dt, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import publish_ledger as PL  # noqa: E402

FRESH_HOURS = None         # Ryan, 2026-12-18: "change the 2 hours old restraint" (D-079): no age limit; the data proof (live = rebuilt) is the guard
THREAD = "Format publish"  # the ledger's thread for this run
PAGES = ("gtm", "reps", "gates")
NAMES = {"gtm": "GTM", "reps": "Reps", "gates": "Lead gates"}
# the page builders refresh_today.py runs, in its order, minus every data step (pulls, data_health, decisions --render,
# projects_funnel): same inputs, new code
STEPS = [["make_launch_sheets.py", "--date", "{d}"],
         ["make_callsheets_from_picks.py", "--date", "{d}", "--out", os.path.join("runs", "{d}", "call-sheets")],
         ["scoreboard_page.py", "--date", "{d}"],
         ["flow_page.py", "--date", "{d}"],
         [os.path.join("..", "lib", "pii.py"), "--redact-run", "{d}"],   # module pages carry tokens, as in the refresh
         ["make_app.py", "--date", "{d}"],
         ["gates_page.py", "--date", "{d}", "--format"]]
# files a page build may change: the pages themselves and the build's own records. Anything else changing = data moved
PAGE_OUT = re.compile(r"^runs/[0-9-]{10}/(?:[^/]+\.html|launch/[^/]+\.html|call-sheets/.+|rep-dashboard/[^/]+\.html|checks\.md|"
                      r"launch/(?:build|build-checks|build-checks\.live|live-check|lead-pages|format-publish)\.json)$")
FILES = {"gtm": "runs/{d}/launch/gtm-app.html", "reps": "runs/{d}/launch/app.html", "gates": "runs/{d}/lead-gates.html"}


def _now():
    return dt.datetime.now(dt.timezone.utc)


def et_day(t):
    try:
        from zoneinfo import ZoneInfo
        return t.astimezone(ZoneInfo("America/New_York")).date().isoformat()
    except Exception:
        return (t - dt.timedelta(hours=5)).date().isoformat()


def _guard():
    try:
        return json.load(open(os.path.join(ROOT, ".claude", "guardrails.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def fresh(date, health, now=None):
    """(ok, why, apps_ok): the last full refresh's HubSpot time is today (ET) and inside FRESH_HOURS; apps_ok adds D-036."""
    now = now or _now()
    h = ((health or {}).get("sources") or {}).get("hubspot") or {}
    try:
        at = dt.datetime.fromisoformat(str(h.get("at")).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False, "no HubSpot refresh time in data-health.json: needs a full refresh", False
    age = (now - at).total_seconds() / 3600
    if et_day(at) != date or et_day(now) != date:
        return False, f"the last full refresh is from {et_day(at)}, not today ({et_day(now)}): needs a full refresh", False
    if h.get("status") == "fail":
        return False, "the last full refresh failed (data-health HubSpot fail): needs a full refresh", False
    # D-079 (Ryan, 2026-12-18, "change the 2 hours old restraint"): a format publish republishes the live page's own data,
    # so the data's age is not a reason to refuse; the data proof in check() is. D-036's 2 h limit still binds data publishes.
    return True, f"last full refresh {age:.1f} h old (no age limit for a format publish, D-079)", True


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def changed(date):
    """Paths under runs/<d>/ and data/ that differ from HEAD (modified, deleted or new), repo-relative."""
    r = git("status", "--porcelain", "--untracked-files=all", "--", f"runs/{date}", "data")
    return sorted(l[3:].split(" -> ")[-1].strip('"') for l in r.stdout.splitlines() if l.strip())


def moved_inputs(paths):
    return [p for p in paths if not PAGE_OUT.match(p)]


def rep_facing_changed(since_commit):
    """Rep-facing files (guardrails main_writers rep_facing) changed between the Reps app's last publish and HEAD."""
    files = (_guard().get("main_writers") or {}).get("rep_facing") or []
    if not since_commit or not files:
        return []
    r = git("diff", "--name-only", since_commit, "HEAD", "--", *files)
    return r.stdout.split() if r.returncode == 0 else files   # unknown commit: assume changed (safe side)


def state_path(date):
    return os.path.join(ROOT, "runs", date, "launch", "format-publish.json")


def build(date, sync=True):
    """Steps 1-5. Returns (ok, lines)."""
    out = []
    stop = lambda why: (False, out + [f"FORMAT NOT PUBLISHED: {why}"])
    run = os.path.join(ROOT, "runs", date)
    if sync:
        import refresh_today as RT
        why = RT.behind_main()
        if why:
            return stop(why)
    try:
        health = json.load(open(os.path.join(run, "data-health.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return stop(f"runs/{date}/data-health.json missing: no full refresh today; needs a full refresh")
    ok, why, apps_ok = fresh(date, health)
    if not ok:
        return stop(why)
    out.append(f"ok   fresh: {why}" + ("" if apps_ok else " (over D-036's 2 h for the apps: only Lead gates can publish)"))
    dirty = changed(date)
    if dirty:
        return stop("uncommitted files under runs/ or data/ (the inputs must be main's): " + ", ".join(dirty[:5]))
    live = os.path.join(run, "launch", "build-checks.json")
    if os.path.exists(live):
        shutil.copyfile(live, live.replace("build-checks.json", "build-checks.live.json"))
    for cmd in STEPS:
        c = [x.replace("{d}", date) for x in cmd]
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", c[0])] + c[1:], cwd=ROOT, capture_output=True, text=True)
        tail = ((r.stdout.strip() or r.stderr.strip()).splitlines() or [""])[-1][:160]
        out.append(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {' '.join(c)}\n     {tail}")
        if r.returncode:
            git("checkout", "--", f"runs/{date}", "data")
            return stop(f"{c[0]} failed: {tail}" + (" (needs a full refresh)" if "needs a full refresh" in tail else ""))
    moved = moved_inputs(changed(date))
    if moved:
        git("checkout", "--", *[p for p in moved if git("ls-files", "--error-unmatch", p).returncode == 0])
        return stop("needs a full refresh: the build changed data files " + ", ".join(moved[:5]) + " (restored)")
    out.append("ok   inputs: no data file changed (only pages and build records)")
    checks = [["check_run.py", "--date", date, "--refresh", "--baseline", os.path.join(run, "launch", "build-checks.live.json")],
              ["check_picks.py", "--date", date]]
    for c in checks:
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", c[0])] + c[1:], cwd=ROOT, capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or [""])[-1][:200]
        out.append(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {' '.join(c[:1])}: {tail}")
        if r.returncode:
            return stop(f"{c[0]}: {tail}")
    try:
        import rough as RO
        rs = json.load(open(os.path.join(run, "rough-state.json"), encoding="utf-8"))
        if rs.get("inputs_sha256") != RO.inputs_sha256(run):
            return stop("needs a full refresh: the Rough is older than today's HubSpot activity (rough_stale)")
        out.append("ok   rough: built on today's activity files")
    except (OSError, ValueError, ImportError) as e:
        return stop(f"rough-state.json unreadable ({type(e).__name__}): needs a full refresh")
    import lead_pages as LP
    res = LP.build(date, run=False)
    g = res.get("gates") or {}
    if g.get("status") == "stopped":
        return stop(f"Lead gates view is not the ledger's: {g.get('why', '')[:200]}")
    out.append("ok   views_agree: Lead gates counts are the ledger's" + (f"; GTM {res['gtm']['why'][:120]}" if (res.get("gtm") or {}).get("why") else ""))
    st = {"date": date, "built_utc": _now().strftime("%Y-%m-%dT%H:%M:%SZ"), "head": git("rev-parse", "--short", "HEAD").stdout.strip(),
          "apps_fresh": apps_ok, "pages": {}}
    for k in PAGES:
        f = FILES[k].replace("{d}", date)
        t = open(os.path.join(ROOT, f), encoding="utf-8").read()
        p = PL.data_print(t)
        raw = hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest()   # the exact file tool_guard sees (D-079)
        st["pages"][k] = {"file": f, "sha256": PL.digest(t), "file_sha256": raw, "data_sha256": PL.data_digest(printed=p), "print": p}
    json.dump(st, open(state_path(date), "w", encoding="utf-8"), indent=0)
    out.append(f"BUILT: next, Artifact read {', '.join(PAGES)} (urls in reference/lead-status-pages.json), save each, then "
               f"format_publish.py --check --date {date} --live gtm=<file> --live reps=<file> --live gates=<file>")
    return True, out


def check(date, lives, st=None, ledger=None):
    """(lines, publish keys). lives = {key: saved live read}."""
    ledger = ledger or PL.LEDGER
    st = st or json.load(open(state_path(date), encoding="utf-8"))
    urls = PL.APPS
    lines, pub, results = [], [], {}
    for k in PAGES:
        if k not in lives:
            return [f"FORMAT NOT PUBLISHED: no live read of {NAMES[k]} (Artifact read {urls[k]}, save it, pass --live {k}=<file>)"], []
        s, msg, h = PL.check(k, lives[k], ledger)
        results[k] = {"status": s, "message": msg, "live_sha256": h, "checked_utc": _now().strftime("%Y-%m-%dT%H:%M:%SZ")}
        if s == "block":
            PL.write_status(date, results) if st.get("write_status", True) else None
            return [f"FORMAT NOT PUBLISHED: {NAMES[k]}: outside publish live; port it into code first (no format publish over it)"], []
        livep = PL.data_print(open(lives[k], encoding="utf-8").read())
        diff = PL.data_diff(livep, st["pages"][k]["print"])
        if diff:
            return [f"FORMAT NOT PUBLISHED: needs a full refresh: {NAMES[k]} data differs ({diff})"], []
        st["pages"][k]["data_match_live"] = True   # tool_guard lets this exact file past D-036's age limit (D-079)
    if st.get("write_status", True):
        PL.write_status(date, results)
        st["verified_utc"] = _now().strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump(st, open(state_path(date), "w", encoding="utf-8"), indent=0)
    for k in PAGES:
        p = st["pages"][k]
        if p["sha256"] == results[k]["live_sha256"]:
            lines.append(f"SKIP {k}: the rebuilt page is the live page (no change)")
            continue
        if k in ("gtm", "reps") and not st.get("apps_fresh", True):
            lines.append(f"HOLD {k}: the oldest HubSpot pull is over D-036's 2 h; tool_guard refuses the app (fire the Data refresh)")
            continue
        if k == "reps":
            ref = PL.last("reps", ledger) or {}
            rf = rep_facing_changed(ref.get("commit", ""))
            if rf:
                lines.append(f"HOLD reps: rep-facing change since the Reps app's last publish ({', '.join(rf[:3])}); D-062: it goes live with the morning run")
                continue
        pub.append(k)
        lines.append(f"PUBLISH {k}: Artifact publish file_path={p['file']} url={urls[k]}  then publish_ledger.py --record --app {k} "
                     f"--file {p['file']} --version vN --artifact-version <id> --thread \"{THREAD}\"")
    lines.append("READY: data unchanged on every page; publish the PUBLISH lines in one response" if pub
                 else "FORMAT NOT PUBLISHED: nothing to publish (every page is live already or held)")
    return lines, pub


def final(date, ledger=None):
    rs = [r for r in PL.rows(ledger or PL.LEDGER) if r.get("thread") == THREAD and r.get("time_utc", "").startswith(date)]
    got = {}
    for r in rs:
        got[r["app"]] = r["version"]
    if not got:
        return "FORMAT NOT PUBLISHED: no Format publish recorded today in data/publish-ledger.csv"
    return "FORMAT PUBLISHED: " + " / ".join(f"{NAMES[k]} {got.get(k, 'unchanged')}" for k in PAGES)


def plan(date):
    print(f"Format publish for {date} (no connector call; the last full refresh's committed files):")
    for c in STEPS:
        print("  python3 -I scripts/" + " ".join(x.replace("{d}", date) for x in c))
    print("  then check_run --refresh, check_picks, rough_stale, lead_pages views_agree; then --check with the live reads")


def self_test():
    ok = []
    D = "2026-12-18"
    t = lambda h, m=0: dt.datetime(2026, 12, 18, h, m, tzinfo=dt.timezone.utc)
    H = lambda at: {"sources": {"hubspot": {"at": at, "status": "ok"}}}
    ok.append(("refresh 1 h old passes", fresh(D, H("2026-12-18T16:00:00Z"), t(17))[0]))
    r = fresh(D, H("2026-12-18T14:00:00Z"), t(16, 45))
    ok.append(("2.75 h old still passes: no age limit for a format publish (D-079)", r[0] and r[2]))
    r = fresh(D, H("2026-12-17T21:00:00Z"), t(15))
    ok.append(("refresh from another day refused", not r[0] and "not today" in r[1]))
    r = fresh(D, H("2026-12-18T14:00:00Z"), t(16, 15))
    ok.append(("2.25 h: every page may go; the data proof guards it (D-079)", r[0] and r[2]))
    ok.append(("a page output may change", not moved_inputs([f"runs/{D}/launch/gtm-app.html", f"runs/{D}/lead-gates.html",
                                                             f"runs/{D}/launch/build.json", f"runs/{D}/call-sheets/shared.html"])))
    ok.append(("a data file may not", moved_inputs([f"runs/{D}/rough-state.json", f"runs/{D}/ledger-views.json", "data/publish-ledger.csv"])
               == [f"runs/{D}/rough-state.json", f"runs/{D}/ledger-views.json", "data/publish-ledger.csv"]))
    big = json.dumps({"rows": [{"builder": "A Homes", "lots": 12, "stage": "plat 3 months old", "pad": "z" * 220}]})
    page = '<style>.c{color:#111}</style><h1>Leads</h1><p>Total <b>12</b></p><script>const D=' + big + ';go()</script>'
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "ledger.csv")

        def setup(new_page):
            live = os.path.join(d, "live.html")
            open(live, "w", encoding="utf-8").write(page)
            for k in PAGES:
                PL.record(k, live, "v1", "Data refresh", path=led, commit="HEAD")
            st = {"apps_fresh": True, "write_status": False, "pages": {k: {"file": f"f-{k}", "sha256": PL.digest(new_page),
                  "print": PL.data_print(new_page)} for k in PAGES}}
            return {k: live for k in PAGES}, st
        css = page.replace("color:#111", "color:#222;margin:4px 8px").replace("<h1>Leads</h1>", '<h1 class="k-h1">All leads</h1>')
        L, P = check(D, *setup(css), ledger=led)
        ok.append(("a CSS-only change passes and publishes", P == ["gtm", "reps", "gates"] and L[-1].startswith("READY")))
        wording = page.replace('"plat 3 months old"', '"plat filed 3 months ago"')
        ok.append(("a wording change inside the data passes", check(D, *setup(wording), ledger=led)[1] == ["gtm", "reps", "gates"]))
        data = page.replace('"lots": 12', '"lots": 14')
        L, P = check(D, *setup(data), ledger=led)
        ok.append(("a data change is refused", not P and L[0].startswith("FORMAT NOT PUBLISHED: needs a full refresh: GTM data differs")))
        shown = page.replace("<b>12</b>", "<b>13</b>")
        ok.append(("a changed shown count is refused", "data differs" in check(D, *setup(shown), ledger=led)[0][0]))
        L, P = check(D, *setup(page), ledger=led)
        ok.append(("an unchanged page is skipped", not P and all(x.startswith("SKIP") for x in L[:3])))
        lv, st = setup(css)
        open(lv["gtm"], "w", encoding="utf-8").write(page.replace("Total", "Edited in chat"))
        ok.append(("an outside publish stops it", "outside publish live" in check(D, lv, st, ledger=led)[0][0]))
        lv, st = setup(css)
        st["apps_fresh"] = False
        L, P = check(D, lv, st, ledger=led)
        ok.append(("over D-036 only Lead gates publishes", P == ["gates"] and any(x.startswith("HOLD gtm") for x in L)))
        PL.record("gtm", lv["gtm"], "v185", THREAD, path=led, commit="x")
        ok.append(("the closing line names the versions", final(_now().strftime("%Y-%m-%d"), led)
                   == "FORMAT PUBLISHED: GTM v185 / Reps unchanged / Lead gates unchanged"))
    ok.append(("every page has a file and a url", all(k in PL.APPS and k in FILES for k in PAGES)))
    for n, g in ok:
        print(("PASS " if g else "FAIL ") + n)
    print(f"format_publish self-test: {sum(g for _, g in ok)} of {len(ok)} passed")
    return 0 if all(g for _, g in ok) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date")
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("plan", "build", "check", "final", "test"):
        g.add_argument("--" + f, action="store_true")
    ap.add_argument("--live", action="append", default=[], help="key=<saved Artifact read file>")
    ap.add_argument("--no-sync-check", action="store_true", help="tests only: skip the origin/main check")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if not a.date:
        ap.error("--date is required")
    if a.plan:
        plan(a.date)
        return 0
    if a.build:
        good, lines = build(a.date, sync=not a.no_sync_check)
        print("\n".join(lines))
        return 0 if good else 1
    if a.check:
        lives = dict(x.split("=", 1) for x in a.live if "=" in x)
        if not os.path.exists(state_path(a.date)):
            print(f"FORMAT NOT PUBLISHED: no format build for {a.date} (run --build first)")
            return 1
        lines, pub = check(a.date, lives)
        print("\n".join(lines))
        return 0 if pub else 1
    print(final(a.date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
