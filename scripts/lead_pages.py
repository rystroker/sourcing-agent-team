#!/usr/bin/env python3 -I
"""Lead-status pages: rebuilt from the funnel ledger and published in the same run as the apps (D-074).

Ryan, 2026-12-17: "The ledger should update all related lead status artifacts". Until now only the two apps were rebuilt
and published by the Data refresh; the Lead gates page was published by hand and went stale (it showed the 2:52 PM build
hours later). The pages are listed once, as data, in reference/lead-status-pages.json (key, artifact URL, builder, file,
the ledger views it shows, live or a dated snapshot). Every run that publishes the apps runs this after them:

    python3 -I scripts/lead_pages.py --build --date D
        runs each live page's builder (never gates_page --rebuild: that re-runs gates.py and moves the ledger under the
        apps), then checks each page's recorded views (runs/D/ledger-views.json) were built from the ledger state the
        apps were: same as_of, same totals (ledger_view.compare). Writes runs/D/launch/lead-pages.json.
    (then: Artifact read each page it lists; publish_ledger.py --check --app <key> --live <saved read> --date D)
    python3 -I scripts/lead_pages.py --ready --date D
        one line per page: PUBLISH <key>: Artifact publish file_path=<file> url=<url>, SKIP (an unchanged snapshot), or
        STOPPED <key>: <reason> (a failed build, a stale or wrong view, or an outside publish live). A stopped page stops
        that page only; the last line names every stopped page for the run's final line.
    python3 -I scripts/lead_pages.py --plan --date D       the list, with each page's commands
    python3 -I scripts/lead_pages.py --test
The apps' own publish stays with refresh_today.py and tool_guard; here they are checked, never published.
Stdlib only."""
import argparse, csv, datetime as dt, json, os, shlex, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ledger_view as LV
import publish_ledger as PL

PAGES_FILE = os.path.join(ROOT, "reference", "lead-status-pages.json")


def load(path=None):
    return json.load(open(path or PAGES_FILE, encoding="utf-8"))["pages"]


def fill(s, date):
    return (s or "").replace("<d>", date)


def view_problems(page, date, run_dir, T, shown):
    """Why a page's views are not today's ledger state ([] = they are)."""
    out = []
    for v in page.get("views") or []:
        vt = shown.get(v)
        if vt is None:
            out.append(f"{v} not recorded")
            continue
        if vt.get("as_of") and T["as_of"] and vt["as_of"] != T["as_of"]:
            out.append(f"{v} built from the ledger as of {vt['as_of']}, ledger at {T['as_of']}")
            continue
        out += [f"{v}: {k} {json.dumps(a, sort_keys=True)[:80]} vs ledger {json.dumps(b, sort_keys=True)[:80]}" for k, a, b in LV.compare(vt, T)]
    return out


def build(date, run_dir=None, pages=None, events=None, path=None, run=True, ledger=None):
    """{key: {status: ready|stopped|skip|app, why, file, url}}; writes runs/<d>/launch/lead-pages.json."""
    d = run_dir or os.path.join(ROOT, "runs", date)
    pages = load() if pages is None else pages
    res = {}
    for p in pages:
        f = fill(p["file"], date)
        r = {"name": p["name"], "url": p["url"], "file": f, "kind": p.get("kind", "page")}
        if not p.get("live"):   # a dated research snapshot: published only when its file changed since its last publish
            fp = os.path.join(ROOT, f)
            ref = PL.last(p["key"], ledger or PL.LEDGER)
            if not os.path.exists(fp):
                r.update(status="stopped", why=f"snapshot file {f} missing")
            elif ref and ref.get("sha256") == PL.digest(open(fp, encoding="utf-8").read()):
                r.update(status="skip", why=f"snapshot of {p.get('snapshot_of', '?')} unchanged since {ref['version']}")
            else:
                r.update(status="ready", why=f"snapshot of {p.get('snapshot_of', '?')} changed since its last publish")
            res[p["key"]] = r
            continue
        if run and p.get("kind") != "app" and p.get("build"):
            cmd = shlex.split(fill(p["build"], date))
            if cmd[:1] == ["python3"]:
                cmd[0] = sys.executable
            pr = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if pr.returncode != 0:
                err = (pr.stderr.strip().splitlines() or pr.stdout.strip().splitlines() or ["exit " + str(pr.returncode)])[-1]
                res[p["key"]] = {**r, "status": "stopped", "why": f"build failed: {err[:200]}"}
                continue
        res[p["key"]] = {**r, "status": "app" if p.get("kind") == "app" else "ready", "why": ""}
    T = LV.all_totals(date, d, events, path)   # every lead, with a rep included (Ryan, 2026-12-18)
    vp = os.path.join(d, LV.VIEWS_FILE)
    shown = json.load(open(vp, encoding="utf-8")) if os.path.exists(vp) else {}
    for p in pages:
        r = res[p["key"]]
        if not p.get("live") or r["status"] == "stopped":
            continue
        bad = view_problems(p, date, d, T, shown)
        if bad and r["status"] == "app":
            r["why"] = "WARN (the apps publish under refresh_today): " + "; ".join(bad)
        elif bad:
            r.update(status="stopped", why="; ".join(bad))
    out = os.path.join(d, "launch", "lead-pages.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"date": date, "ledger_as_of": T["as_of"], "built_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "pages": res}, open(out, "w", encoding="utf-8"), indent=1)
    return res


def ready(date, run_dir=None):
    """Lines to act on: build results plus each page's live check (launch/live-check.json, publish_ledger --check)."""
    d = run_dir or os.path.join(ROOT, "runs", date)
    st = json.load(open(os.path.join(d, "launch", "lead-pages.json"), encoding="utf-8"))
    lcp = os.path.join(d, "launch", "live-check.json")
    lc = json.load(open(lcp, encoding="utf-8")) if os.path.exists(lcp) else {}
    lines, stopped = [], []
    for k, r in st["pages"].items():
        if r["status"] == "app":
            lines.append(f"APP {k}: published with the apps (refresh_today, step 6.1)" + (f"; {r['why']}" if r["why"] else ""))
            continue
        if r["status"] == "skip":
            lines.append(f"SKIP {k}: {r['why']}")
            continue
        if r["status"] == "ready":
            c = lc.get(k) or {}
            if c.get("status") == "block":
                r = {**r, "status": "stopped", "why": "outside publish live: " + c.get("message", "")[:160]}
            elif not c:
                r = {**r, "status": "stopped", "why": f"no live check: Artifact read {r['url']}, then publish_ledger.py --check --app {k}"}
        if r["status"] == "stopped":
            stopped.append(f"{r['name']}: {r['why']}")
            lines.append(f"STOPPED {k}: {r['why']}")
        else:
            lines.append(f"PUBLISH {k}: Artifact publish file_path={r['file']} url={r['url']}  "
                         f"then publish_ledger.py --record --app {k} --file {r['file']} --version vN --thread \"<run>\"")
    lines.append("LEAD PAGES: " + ("all ready" if not stopped else "stopped " + " | ".join(stopped)))
    return lines, stopped


def plan(date, pages=None):
    for p in pages or load():
        print(f"{p['key']:7} {p['name']} ({'live' if p.get('live') else 'snapshot of ' + p.get('snapshot_of', '?')}) -> {p['url']}\n"
              f"        build: {fill(p.get('build'), date) or '(none: a dated snapshot)'}\n        file:  {fill(p['file'], date)}\n"
              f"        views: {', '.join(p.get('views') or []) or '-'}")


def self_test():
    sig = "timely+ homebuilder+ approval."
    ev = [{"ts": "2026-12-17", "stage": "qualified", "builder": "B", "project": "P", "rule_version": "h",
           "event_id": "qualified:L1:2026-12-17:e1",
           "detail": json.dumps({"engine": {"id": "L1", "step": "your approval", "sig": sig}, "as_of": "2026-12-17T10:00:00Z"})}]
    with tempfile.TemporaryDirectory() as d:
        snap = os.path.join(d, "snap.html")
        open(snap, "w").write("<p>snapshot</p>")
        led = os.path.join(d, "ledger.csv")
        pages = [{"key": "gtm", "name": "GTM app", "kind": "app", "live": True, "url": "u1", "file": "x", "views": ["Radar"]},
                 {"key": "gates", "name": "Lead gates", "kind": "page", "live": True, "url": "u2", "file": "runs/<d>/g.html",
                  "build": "python3 -c pass", "views": ["Lead gates page"]},
                 {"key": "bad", "name": "Broken page", "kind": "page", "live": True, "url": "u3", "file": "b",
                  "build": "python3 -c \"raise SystemExit('boom')\"", "views": []},
                 {"key": "tuning", "name": "Gate Tuning", "kind": "snapshot", "live": False, "url": "u4", "file": os.path.relpath(snap, ROOT),
                  "snapshot_of": "2026-12-17", "views": []}]
        LV.record("2026-12-17", "Radar", {"ready": 1, "as_of": "2026-12-17T10:00:00Z"}, d)
        LV.record("2026-12-17", "Lead gates page", {"projects": 1, "ready": 1, "as_of": "2026-12-17T10:00:00Z"}, d)
        r = build("2026-12-17", d, pages, ev, ledger=led)
        assert r["gtm"]["status"] == "app" and not r["gtm"]["why"], r["gtm"]
        assert r["gates"]["status"] == "ready", r["gates"]
        assert r["bad"]["status"] == "stopped" and "boom" in r["bad"]["why"], r["bad"]
        assert r["tuning"]["status"] == "ready", "a snapshot never published goes up once"
        PL.record("tuning", snap, "v12", "test", path=led, commit="x")
        assert build("2026-12-17", d, pages, ev, ledger=led)["tuning"]["status"] == "skip", "an unchanged snapshot is not republished"
        # plant: the page was built from an older ledger state, and another shows a total the ledger does not hold
        LV.record("2026-12-17", "Lead gates page", {"projects": 1, "ready": 1, "as_of": "2026-12-16T10:00:00Z"}, d)
        LV.record("2026-12-17", "Radar", {"ready": 5, "as_of": "2026-12-17T10:00:00Z"}, d)
        r = build("2026-12-17", d, pages, ev, ledger=led)
        assert r["gates"]["status"] == "stopped" and "as of 2026-12-16" in r["gates"]["why"], r["gates"]
        assert r["gtm"]["status"] == "app" and r["gtm"]["why"].startswith("WARN") and "ready 5" in r["gtm"]["why"], r["gtm"]
        # plant: the GTM app's Signal Explorer tab counts (Held, All Leads, All Builders) differ from the ledger
        pages[0]["views"] = ["Radar", "Signal Explorer tabs"]
        # (Ryan, 2026-12-18: All Leads = every lead, with a rep included, and its status breakdown)
        st = {k: 0 for k in LV.LEAD_GROUPS}
        LV.record("2026-12-17", "Signal Explorer tabs", {"leads": 2, "lead_builders": 0, "held": 1, "lead_status": dict(st, held=1),
                                                         "as_of": "2026-12-17T10:00:00Z"}, d)
        w = build("2026-12-17", d, pages, ev, ledger=led)["gtm"]["why"]
        assert all(f"Signal Explorer tabs: {k}" in w for k in ("leads 2", "held 1", "lead_status")) and "lead_builders" not in w, w
        # a lead with a rep (the day's table) counts in All Leads though it never ran the gates
        with open(os.path.join(d, "signal-explorer.csv"), "w", newline="") as f:
            cw = csv.DictWriter(f, fieldnames=["approve_id", "builder", "allocated", "rep", "step"]); cw.writeheader()
            cw.writerow({"approve_id": "L1", "builder": "B", "allocated": "none", "step": "your approval"})
            cw.writerow({"approve_id": "L7", "builder": "C", "allocated": "current", "rep": "ben"})
        ev.append({"ts": "2026-12-10", "stage": "qualified", "event_id": "qualified:L7:2026-12-10", "outcome": "Worked", "detail": "{}"})
        LV.record("2026-12-17", "Signal Explorer tabs", {"leads": 2, "lead_builders": 0, "held": 0, "lead_status": dict(st, ready=1, **{"with a rep now": 1}),
                                                         "as_of": "2026-12-17T10:00:00Z"}, d)
        LV.record("2026-12-17", "Radar", {"ready": 1, "as_of": "2026-12-17T10:00:00Z"}, d)
        assert not build("2026-12-17", d, pages, ev, ledger=led)["gtm"]["why"], "tab counts equal to the ledger pass"
        # ready: a page with no live check, or with an outside publish live, stops; others publish
        LV.record("2026-12-17", "Lead gates page", {"projects": 1, "ready": 1, "as_of": "2026-12-17T10:00:00Z"}, d)
        build("2026-12-17", d, pages, ev, ledger=led)
        L, S = ready("2026-12-17", d)
        assert any(x.startswith("STOPPED gates: no live check") for x in L) and any("Broken page" in s for s in S), L
        json.dump({"gates": {"status": "pass"}}, open(os.path.join(d, "launch", "live-check.json"), "w"))
        L, S = ready("2026-12-17", d)
        assert any(x.startswith("PUBLISH gates: Artifact publish file_path=runs/2026-12-17/g.html url=u2") for x in L), L
        assert any(x.startswith("SKIP tuning") for x in L) and L[-1].startswith("LEAD PAGES: stopped Broken page"), L
        json.dump({"gates": {"status": "block", "message": "OUTSIDE PUBLISH FOUND"}}, open(os.path.join(d, "launch", "live-check.json"), "w"))
        assert any(x.startswith("STOPPED gates: outside publish live") for x in ready("2026-12-17", d)[0])
    keys = [p["key"] for p in load()]
    assert {"gtm", "reps", "gates", "tuning"} <= set(keys) and set(keys) <= set(PL.APPS), keys
    print("lead_pages self-test: 14 passed")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date"); ap.add_argument("--build", action="store_true"); ap.add_argument("--ready", action="store_true")
    ap.add_argument("--plan", action="store_true"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if not a.date:
        ap.error("--date is required")
    if a.plan:
        plan(a.date)
        return 0
    if a.build:
        for k, r in build(a.date).items():
            print(f"{r['status'].upper():8} {k}: {r['why'] or r['file']}")
        print("Next: Artifact read each page marked READY (url above, in reference/lead-status-pages.json), then "
              f"publish_ledger.py --check --app <key> --live <saved read> --date {a.date}, then lead_pages.py --ready --date {a.date}")
        return 0
    if a.ready:
        lines, _ = ready(a.date)
        print("\n".join(lines))
        return 0
    ap.error("one of --build, --ready, --plan, --test")


if __name__ == "__main__":
    sys.exit(main() or 0)
