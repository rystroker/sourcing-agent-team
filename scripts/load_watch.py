#!/usr/bin/env python3 -I
"""Load watch: every time Keenan uploads new leads, the whole machine starts (Ryan, 2026-12-23: "any time Keenan uploads
new leads, thats the beginning of the entire process. The Builder Priortization and Processing Agent needs to determine
a way such that any time that happens, so begins our entire machine"; D-094 "any load starts the full chain at once,
any day").

A load = the records market_data.py added to the Market Data table on one date (data/market-data/changes.csv rows
"(record added)"). A load is DONE when every record in it has a gate row or a labeled stop (the lead trace,
scripts/process_audit.py, one definition). Anything else is PENDING, and the first run that sees it starts the chain.

    python3 -I scripts/load_watch.py --date 2026-12-23          report; exit 2 when a load is pending, else 0
    python3 -I scripts/load_watch.py --date 2026-12-23 --json   the same as JSON (for runbooks and the health check)
    python3 -I scripts/load_watch.py --date 2026-12-23 --write  also the load receipt runs/<d>/load-watch.json (Step 0 tab)
    python3 -I scripts/load_watch.py --date D --sheet-gap   exit 2 when the day's snapshot lacks rows of Keenan's workbook copy
  python3 -I scripts/load_watch.py --date D --rebuild-sheet   rebuild that snapshot (import_consolidated.py --tab the copy)
  python3 -I scripts/load_watch.py --test

Who calls it (research/bpp-agent/design-load-trigger.md):
  1 Keenan's session, right after market_data.py adds records: it fires the Data refresh in load mode (fire_trigger).
  2 Every scheduled run (morning run, each Data refresh, each health check) runs it first: a pending load = run the
    load chain now. This catches a load whose session did not fire the refresh.
  3 The health check alerts when a load is still pending 2 hours after it landed.
Read-only, except --write (the receipt, one writer). Stdlib only."""
import argparse, collections, csv, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
CHANGES = os.path.join(ROOT, "data", "market-data", "changes.csv")
DONE_STATES = None   # every state of the trace except these two counts as reached (a gate row or a labeled stop)
NOT_REACHED = ("never_gated", "no_row")
LOOKBACK_DAYS = 14   # older loads are history; process_audit's daily score still counts every never-gated record
ALERT_HOURS = 2


def loads(changes=CHANGES):
    """{load date: {"records": set(market_id), "landed_at": first recorded_at}} from the added-record rows."""
    out = collections.OrderedDict()
    if not os.path.exists(changes):
        return out
    for r in csv.DictReader(open(changes, encoding="utf-8")):
        if r.get("field") != "(record added)":
            continue
        L = out.setdefault(r["date"], {"records": set(), "landed_at": r.get("recorded_at", "")})
        L["records"].add(r["market_id"])
        if r.get("recorded_at", "") and r["recorded_at"] < (L["landed_at"] or "9"):
            L["landed_at"] = r["recorded_at"]
    return out


# The receipt's lines, in the app's words (Step 0 tab): trace state -> line
BUCKET = {"pool": "In the Allocation Pool", "allocated": "Allocated to a rep", "needs_hubspot": "Approved, waiting on HubSpot",
          "ready": "Ready for your approval", "gated:waiting": "Waiting on data", "gated:not_run": "Waiting on a check",
          "needs_contact": "Waiting on a contact", "gated:held": "Held at a gate", "dropped": "Outside the buy box",
          "stopped_labeled": "Already worked or not a fit", "never_gated": "Not through the gates yet", "no_row": "Not through the gates yet"}
ORDER = ["In the Allocation Pool", "Allocated to a rep", "Approved, waiting on HubSpot", "Ready for your approval", "Waiting on a check",
         "Waiting on data", "Waiting on a contact", "Held at a gate", "Outside the buy box", "Already worked or not a fit",
         "Not through the gates yet"]


def reason(t):
    """One plain reason for a record: why it is held, dropped or not through yet (from the trace row)."""
    st = t.get("state", "no_row")
    if st in NOT_REACHED:
        return "no builder named" if not (t.get("builder") or "").strip() else "not read by the gate run yet"
    if st == "gated:held":
        return (t.get("stopped_at") or "a gate") + ": " + (t.get("why") or "")[:90]
    if st == "dropped":
        return (t.get("status_why") or "").replace("_", " ")
    return ""


def sheet_built_at(date, root=ROOT):
    """When the day's sheet folder (what the gate run reads) was written: data/sheet-<d>/raw/meta.json pulled_at, or ""."""
    p = os.path.join(root, "data", "sheet-" + date, "raw", "meta.json")
    try:
        return json.load(open(p, encoding="utf-8")).get("pulled_at", "") or ""
    except (OSError, ValueError):
        return ""


def due(S, built_at):
    """The loads the load chain should run for now: pending, and landed after the day's sheet folder was written (the
    12-23 cause: the morning folder predates the upload). Once the folder is rewritten a still-pending load is not due
    again (no re-fire loop, Systems Engineer 2026-12-23); it stays on the alarm with its reasons."""
    return [s for s in S if s["pending"] and s["landed_at"] and (not built_at or s["landed_at"] > built_at)]


def status(date, trace_rows=None, changes=CHANGES, now=None):
    """[{load, landed_at, records, reached, pending: [market_id...], overdue}] for loads in the lookback window."""
    if trace_rows is None:
        import process_audit as PA
        trace_rows, _ = PA.trace(PA.load(date))
    state = {r.get("market_id"): r.get("state") for r in trace_rows if r.get("market_id")}
    rows = {r.get("market_id"): r for r in trace_rows if r.get("market_id")}
    now = now or dt.datetime.now(dt.timezone.utc)
    d0 = dt.date.fromisoformat(date) - dt.timedelta(days=LOOKBACK_DAYS)
    out = []
    for day, L in loads(changes).items():
        if day < d0.isoformat() or day > date:
            continue
        pend = sorted(i for i in L["records"] if state.get(i, "no_row") in NOT_REACHED)
        try:
            age_h = (now - dt.datetime.fromisoformat(L["landed_at"].replace("Z", "+00:00"))).total_seconds() / 3600
        except ValueError:
            age_h = None
        lines = collections.Counter(BUCKET.get(state.get(i, "no_row"), "Not through the gates yet") for i in L["records"])
        why = collections.Counter(reason(rows.get(i) or {"state": "no_row", "builder": "?"}) for i in L["records"])
        out.append({"load": day, "landed_at": L["landed_at"], "records": len(L["records"]), "reached": len(L["records"]) - len(pend),
                    "pending": pend, "overdue": bool(pend) and age_h is not None and age_h > ALERT_HOURS,
                    "lines": {k: lines[k] for k in ORDER if lines.get(k)},
                    "reasons": [{"reason": k, "records": n} for k, n in why.most_common(8) if k]})
    return out


def _key(project, builder):
    """The snapshot's own row key (import_consolidated.dedupe: project + builder, case and spacing ignored)."""
    import re
    n = lambda v: re.sub(r"\s+", " ", (v or "").strip().lower())
    return n(project), n(builder)


def workbook_copy(date, root=ROOT):
    """The newest stored copy of Keenan's consolidated tab on or before date ("" when none)."""
    import glob
    ds = sorted(d for d in glob.glob(os.path.join(root, "data", "workbook", "????-??-??"))
                if os.path.basename(d) <= date and os.path.exists(os.path.join(d, "consolidated-projects-list.csv")))
    return os.path.join(ds[-1], "consolidated-projects-list.csv") if ds else ""


def sheet_gap(date, root=ROOT, workbook=None):
    """Rows of the newest stored workbook copy's consolidated tab (on or before date) that the day's snapshot
    data/sheet-<date>/consolidated.csv does not hold. The gate engine reads only the snapshot, so a row here never reaches
    the gates (12-23: the snapshot was built before Keenan's 32 Jacksonville rows were copied in; 0 of 33 gated).
    None when there is no snapshot or no workbook copy (emit-sheet writes the snapshot then)."""
    sp = os.path.join(root, "data", "sheet-" + date, "consolidated.csv")
    workbook = workbook if workbook is not None else workbook_copy(date, root)
    if not (os.path.exists(sp) and workbook and os.path.exists(workbook)):
        return None
    have = {_key(r.get("project"), r.get("builder")) for r in csv.DictReader(open(sp, encoding="utf-8"))}
    return [{"source_tab": r.get("source_tab", ""), "site_code": r.get("site_code", ""), "builder": r.get("builder", ""),
             "project": r.get("project", "")}
            for r in csv.DictReader(open(workbook, encoding="utf-8")) if _key(r.get("project"), r.get("builder")) not in have]


def self_test():
    import tempfile
    ok = True
    def t(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    p = os.path.join(tempfile.mkdtemp(), "changes.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["recorded_at", "date", "market_id", "field", "old", "new", "by", "cause"])
        w.writerow(["2026-12-20T10:00:00Z", "2026-12-20", "a", "(record added)", "", "", "market_data.py", ""])
        w.writerow(["2026-12-23T15:00:00Z", "2026-12-23", "b", "(record added)", "", "", "market_data.py", ""])
        w.writerow(["2026-12-23T15:00:00Z", "2026-12-23", "c", "(record added)", "", "", "market_data.py", ""])
        w.writerow(["2026-12-23T16:00:00Z", "2026-12-23", "a", "lots", "1", "2", "market_data.py", ""])
    tr = [{"market_id": "a", "state": "gated:held"}, {"market_id": "b", "state": "dropped"}, {"market_id": "c", "state": "no_row"}]
    now = dt.datetime(2026, 12, 23, 18, 0, tzinfo=dt.timezone.utc)
    S = {s["load"]: s for s in status("2026-12-23", tr, p, now)}
    t("a field change is not a load", S["2026-12-23"]["records"] == 2)
    t("gated and labeled drop count as reached", S["2026-12-20"]["pending"] == [] and S["2026-12-23"]["reached"] == 1)
    t("a record with no row is pending", S["2026-12-23"]["pending"] == ["c"])
    t("pending over 2 hours is overdue", S["2026-12-23"]["overdue"] and not S["2026-12-20"]["overdue"])
    t("receipt lines in the app's words", S["2026-12-23"]["lines"] == {"Outside the buy box": 1, "Not through the gates yet": 1})
    t("due: landed after the sheet folder", [x["load"] for x in due(list(S.values()), "2026-12-23T10:00:00Z")] == ["2026-12-23"])
    t("not due once the folder is rewritten", due(list(S.values()), "2026-12-23T16:00:00Z") == [])
    t("a load after the run date is not read", status("2026-12-21", tr, p, now)[0]["load"] == "2026-12-20" and len(status("2026-12-21", tr, p, now)) == 1)
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "data", "sheet-2026-12-23")); os.makedirs(os.path.join(d, "data", "workbook", "2026-12-23"))
    hdr = ["source_tab", "site_code", "project", "builder"]
    with open(os.path.join(d, "data", "workbook", "2026-12-23", "consolidated-projects-list.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([hdr, ["Houston", "S1", "Oak Park", "Acme Homes"], ["Houston", "", "oak  park", "ACME HOMES"],
                                 ["Jacksonville (2026-12-23)", "", "Pine Ridge", "Beta Homes"]])
    with open(os.path.join(d, "data", "sheet-2026-12-23", "consolidated.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([hdr, ["Houston", "S1", "Oak Park", "Acme Homes"]])
    g = sheet_gap("2026-12-23", d)
    t("sheet gap: a workbook row the snapshot lacks is listed; a merged duplicate is not", [x["project"] for x in g] == ["Pine Ridge"])
    t("sheet gap: none before the snapshot exists", sheet_gap("2026-12-22", d) is None)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--write", action="store_true", help="write the load receipt runs/<date>/load-watch.json")
    ap.add_argument("--due", action="store_true", help="exit 2 only when the load chain should run now (see due())")
    ap.add_argument("--rebuild-sheet", action="store_true", help="rebuild data/sheet-<date>/consolidated.csv from the stored workbook copy, then report the gap")
    ap.add_argument("--sheet-gap", action="store_true", help="exit 2 when the day's snapshot lacks rows of the workbook copy (rebuild it with --rebuild-sheet)")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if self_test() else 1)
    if a.rebuild_sheet:   # the snapshot from the stored workbook copy, the same import the morning ran (only consolidated.csv)
        import subprocess
        wb = workbook_copy(a.date)
        if not wb or not os.path.exists(os.path.join(ROOT, "data", "sheet-" + a.date)):
            sys.exit(f"rebuild-sheet {a.date}: no workbook copy or no snapshot folder (run market_data.py --emit-sheet --date {a.date})")
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "import_consolidated.py"), "--date", a.date, "--tab", wb], check=True)
    G = sheet_gap(a.date)
    if a.sheet_gap or a.rebuild_sheet:
        print(f"SHEET GAP {a.date}: {len(G)} row(s) of the workbook copy are not in data/sheet-{a.date}/consolidated.csv "
              f"(e.g. {', '.join((x['builder'] or '?') + ' · ' + x['project'] for x in G[:3])}): run load_watch.py --date {a.date} --rebuild-sheet"
              if G else f"sheet {a.date}: every workbook row is in the snapshot" if G is not None else f"sheet {a.date}: no snapshot or no workbook copy yet")
        sys.exit(2 if G else 0)
    S = status(a.date)
    pend = [s for s in S if s["pending"]]
    built = sheet_built_at(a.date)
    D = due(S, built)
    if a.write:
        d = os.path.join(ROOT, "runs", a.date)
        os.makedirs(d, exist_ok=True)
        json.dump({"date": a.date, "built_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "alert_hours": ALERT_HOURS, "loads": [dict(s, pending=len(s["pending"])) for s in S],
                   "pending_loads": len(pend), "overdue": any(s["overdue"] for s in S), "sheet_built_at": built,
                   "due": [s["load"] for s in D], "sheet_gap": len(G) if G is not None else None},
                  open(os.path.join(d, "load-watch.json"), "w", encoding="utf-8"), indent=1)
    if a.json:
        print(json.dumps({"date": a.date, "loads": [dict(s, pending=len(s["pending"]), pending_ids=s["pending"][:50]) for s in S],
                          "pending_loads": len(pend), "overdue": any(s["overdue"] for s in S)}, indent=1))
    else:
        for s in S:
            mark = "PENDING" + (" (OVERDUE, > 2 h)" if s["overdue"] else "") if s["pending"] else "done"
            print(f"load {s['load']} (landed {s['landed_at'] or 'n/r'}): {s['reached']} of {s['records']} reached the gates · {mark}")
        print(("LOAD DUE: " + ", ".join(s["load"] for s in D) + f" landed after the sheet folder (written {built or 'never'}): "
               "run the load chain (data-refresh.md step 2, load mode)") if D else
              ("pending, not due (sheet folder already rewritten; on the alarm): " + ", ".join(s["load"] for s in pend)) if pend else "no load pending")
    sys.exit(2 if (D if a.due else pend) else 0)


if __name__ == "__main__":
    main()
