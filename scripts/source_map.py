#!/usr/bin/env python3
"""Check data/source-map.json (Keenan's tabs -> Signal Explorer Projects tab) against a snapshot. Stdlib only.

Source Repoint plan, chunk 1 (Ryan approved 2026-12-15); the map feeds scripts/ingest_filings.py (Lead Ledger chunk 3).
  --check : every mapped column exists on the tab copy (consolidated.csv); every column of today's projects.csv,
            builders.csv and lead tabs has a map entry; every stage value on the tab and on Projects & land is in
            stage_map with a known step. Exit 1 on any problem.
  --report: counts by kind (all columns, and the columns a consumer script reads), the stage values still waiting on
            Keenan, and row coverage of today's run (candidates, ranking, Call List, held leads). Markdown to stdout.
  --test  : planted cases.

  python3 -I scripts/source_map.py --check  [--date 2026-12-15]
  python3 -I scripts/source_map.py --report [--date 2026-12-15]
"""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, "data", "source-map.json")
# The snapshot writers themselves are not consumers.
NOT_CONSUMERS = {"sheet_json_to_csv.py", "import_consolidated.py", "source_map.py", "ingest_filings.py"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
NUM = re.compile(r"^-?\d+(\.\d+)?$")


def date_or_blank(v):
    m = DATE.match((v or "").strip())
    return m.group(0) if m else ""


def number_or_blank(v):
    v = (v or "").strip().replace(",", "")
    return v if NUM.match(v) else ""


def snapdir(date=None):
    ds = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if not date or d[-10:] <= date)
    return ds[-1] if ds else None


def header(path):
    if path.endswith(".json"):
        j = json.load(open(path, encoding="utf-8"))
        return j[0] if j else []
    with open(path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f), [])


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def targets_today(sd):
    """Columns of today's files that the map must cover: projects, builders, and the lead tabs (held + just new)."""
    lead = []
    for p in (os.path.join(sd, "raw", "tab-held-leads.json"), os.path.join(sd, "new-leads.csv")):
        if os.path.exists(p):
            lead += [c for c in header(p) if c not in lead]
    return {"projects": header(os.path.join(sd, "projects.csv")), "builders": header(os.path.join(sd, "builders.csv")), "leads": lead}


def check(m, tab_cols, today, stage_values):
    """-> list of problems."""
    bad = []
    steps = set(m["steps"])
    for t, fields in m["targets"].items():
        for c, f in fields.items():
            if f["kind"] == "missing":
                if not f.get("owner") or not f.get("stopgap"):
                    bad.append(f"{t}.{c}: missing field needs an owner and a stopgap")
                continue
            if not f.get("column"):
                bad.append(f"{t}.{c}: {f['kind']} field names no column")
            elif f["column"] not in tab_cols:
                bad.append(f"{t}.{c}: column '{f['column']}' is not on the Projects tab copy")
            if f["kind"] == "renamed" and f["column"] == c:
                bad.append(f"{t}.{c}: marked renamed but the column has the same name")
        for c in today.get(t, []):
            if c not in fields:
                bad.append(f"{t}.{c}: column of today's file has no map entry")
    for s in sorted(stage_values):
        e = m["stage_map"].get(s)
        if not e:
            bad.append(f"stage '{s}' is not in stage_map")
        elif e["step"] not in steps:
            bad.append(f"stage '{s}' maps to unknown step '{e['step']}'")
    for t in ("projects", "leads", "builders"):
        if t not in m["routing"]:
            bad.append(f"routing has no '{t}'")
    return bad


def used_columns():
    """Column names a consumer script reads (quoted in its source), the same test the plan's inventory used."""
    q = set()
    for p in glob.glob(os.path.join(ROOT, "scripts", "*.py")) + glob.glob(os.path.join(ROOT, "lib", "*.py")):
        if os.path.basename(p) in NOT_CONSUMERS:
            continue
        q |= set(re.findall(r"['\"]([a-z_0-9]+)['\"]", open(p, encoding="utf-8").read()))
    return q


def load(date):
    sd = snapdir(date)
    if not sd or not os.path.exists(os.path.join(sd, "consolidated.csv")):
        sys.exit(f"no snapshot with consolidated.csv on or before {date or 'today'}")
    m = json.load(open(MAP, encoding="utf-8"))
    tab = rows(os.path.join(sd, "consolidated.csv"))
    stages = {r["stage"] for r in tab if r.get("stage")} | {r["stage"] for r in rows(os.path.join(sd, "projects.csv")) if r.get("stage")}
    return sd, m, tab, stages


def report(date):
    sd, m, tab, stages = load(date)
    used = used_columns()
    L = [f"# Source map report ({os.path.basename(sd)})", "", "| Target | Columns | exact | renamed | derived | missing |",
         "|---|---|---|---|---|---|"]
    tot = {"all": [0] * 5, "used": [0] * 5}
    kinds = ["exact", "renamed", "derived", "missing"]
    for scope in ("all", "used"):
        for t, fields in m["targets"].items():
            fs = {c: f for c, f in fields.items() if scope == "all" or c in used}
            n = [len(fs)] + [sum(1 for f in fs.values() if f["kind"] == k) for k in kinds]
            tot[scope] = [a + b for a, b in zip(tot[scope], n)]
            L.append(f"| {t} ({scope}) | " + " | ".join(map(str, n)) + " |")
        L.append(f"| **total ({scope})** | " + " | ".join(f"**{x}**" for x in tot[scope]) + " |")
    wait = {s: e for s, e in m["stage_map"].items() if e["needs_keenan"]}
    L += ["", f"Stage values waiting on Keenan: {len(wait)} of {len(m['stage_map'])}", ""]
    L += [f"- {s} -> {e['step']}: {e.get('note', '')}" for s, e in sorted(wait.items())]
    unseen = sorted(set(m["stage_map"]) - stages)
    if unseen:
        L += ["", "Mapped stage values not on today's tabs (kept for the next snapshot): " + "; ".join(unseen)]
    # Row coverage of today's run, by the plan's keys.
    keys = {(r["site_code"], r["builder"]) for r in tab}
    sites = {r["site_code"] for r in tab if r["site_code"]}
    ids = {r["lead_id"] for r in tab if r.get("lead_id")}
    blds = {r["builder"] for r in tab}
    run = os.path.join(ROOT, "runs", os.path.basename(sd)[6:])
    L += ["", "| Today's run | Rows | On the Projects tab | Share |", "|---|---|---|---|"]

    def cov(label, items, hit):
        n, h = len(items), sum(1 for x in items if hit(x))
        L.append(f"| {label} | {n} | {h} | {round(100 * h / n) if n else 0}% |")
    p = os.path.join(run, "candidates.csv")
    if os.path.exists(p):
        cov("Ranking candidates", [r for r in rows(p) if r.get("status") == "candidate"],
            lambda r: (r["site_code"], r["builder"]) in keys or r["site_code"] in sites)
    p = os.path.join(run, "master-ranking.csv")
    if os.path.exists(p):
        cov("Ranked builders", rows(p), lambda r: r["builder"] in blds)
    p = os.path.join(run, "call-list.csv")
    if os.path.exists(p):
        cov("Call List rows", rows(p), lambda r: r.get("builder") in blds)
    p = os.path.join(sd, "raw", "tab-held-leads.json")
    if os.path.exists(p):
        j = json.load(open(p, encoding="utf-8"))
        held = [dict(zip(j[0], x)) for x in j[1:]]
        cov("Held leads", held, lambda r: r.get("lead_id") in ids)
    print("\n".join(L))


def run_check(date):
    sd, m, tab, stages = load(date)
    bad = check(m, set(tab[0]) if tab else set(), targets_today(sd), stages)
    print("\n".join(bad) or f"source map: {sum(len(v) for v in m['targets'].values())} fields and {len(m['stage_map'])} stage values "
          f"cover {os.path.basename(sd)}")
    return 1 if bad else 0


def selftest():
    ok = []
    m = {"steps": ["A", "B"], "routing": {"projects": {}, "leads": {}, "builders": {}},
         "stage_map": {"Plan filed": {"step": "A", "needs_keenan": False}},
         "targets": {"projects": {"lots": {"kind": "derived", "column": "lots", "rule": "number_or_blank"},
                                  "x": {"kind": "missing", "column": None, "rule": "fallback_tab", "owner": "Keenan", "stopgap": "old tab"}},
                     "leads": {"site_address": {"kind": "renamed", "column": "address", "rule": "copy"}}, "builders": {}}}
    tab = {"lots", "address"}
    ok.append(("clean map passes", check(m, tab, {"projects": ["lots", "x"]}, {"Plan filed"}) == []))
    ok.append(("unknown stage fails", any("not in stage_map" in b for b in check(m, tab, {}, {"Plan filed", "Mystery"}))))
    ok.append(("column missing from the tab fails", any("not on the Projects tab" in b for b in check(m, {"lots"}, {}, set()))))
    ok.append(("today's column with no entry fails", any("no map entry" in b for b in check(m, tab, {"projects": ["lots", "acres"]}, set()))))
    m2 = json.loads(json.dumps(m)); m2["targets"]["projects"]["x"].pop("owner")
    ok.append(("missing field without an owner fails", any("owner" in b for b in check(m2, tab, {}, set()))))
    m3 = json.loads(json.dumps(m)); m3["stage_map"]["Plan filed"]["step"] = "Z"
    ok.append(("unknown step fails", any("unknown step" in b for b in check(m3, tab, {}, {"Plan filed"}))))
    ok.append(("date_or_blank drops status text", date_or_blank("not yet") == "" and date_or_blank("2026-07-14") == "2026-07-14"))
    ok.append(("number_or_blank drops text", number_or_blank("not on record") == "" and number_or_blank("24") == "24"))
    for name, good in ok:
        print(("PASS " if good else "FAIL ") + name)
    print(f"source_map self-test: {sum(g for _, g in ok)} passed, {sum(not g for _, g in ok)} failed")
    return 0 if all(g for _, g in ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--date")
    a = ap.parse_args()
    if a.test:
        sys.exit(selftest())
    if a.report:
        report(a.date)
        sys.exit(0)
    sys.exit(run_check(a.date))
