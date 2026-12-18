#!/usr/bin/env python3 -I
"""The master leads data table (Ryan, 2026-12-18: "a master leads data table that Is the source of truth across all
sources of market data as well as operational data. This table will keep the history of how the data has changed or
moved for the sake of audit"; then "separate the creation of the data table from the data table viewer. first establish
the table").

The table only; no viewer. Three files in data/master-leads/:
  leads.csv    one row per lead on the Project Ledger (ledger_view.leads, D-067), keyed by the ledger's lead id
  changes.csv  append-only: one row per lead added, lead removed or field changed (never rewritten)
  meta.json    the build's date, ledger as-of time, rules hash and row count

Every value is read from a file that already exists (Keenan's sheet through the Signal Explorer file, the gate run, the
ledger, the research files); nothing is estimated or filled in. No phone or email is written (ground rule 2).

  python3 -I scripts/master_leads.py --date 2026-12-18           # build, append the changes
  python3 -I scripts/master_leads.py --date 2026-12-18 --check   # leads.csv equals a fresh build and the ledger's count
  python3 -I scripts/master_leads.py --test
"""
import argparse, csv, datetime as dt, glob, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(ROOT, "data", "master-leads")
COLS = ["lead_id", "builder", "builder_id", "project", "site_code", "market", "county", "address", "address_note", "lat", "lon", "lots", "stage", "stage_on_source",
        "filed", "furthest_gate", "status", "status_group", "rep", "loan_check", "elementix", "web", "hubspot_company_id",
        "sources"]
CHANGE_COLS = ["recorded_at", "date", "lead_id", "field", "old", "new", "by"]
# the ledger's gates in the order the engine runs them; names as on the Lead gates page, no numbers
GATES = [("entity_named", "Company named"), ("address", "Address"), ("timely", "Timely"), ("homebuilder", "Homebuilder"),
         ("project", "Project"), ("not_financed", "Not financed"), ("theirs", "Owns the land"),
         ("contact_on_file", "Contact on file"), ("paid_lookup", "Paid lookup"), ("approval", "Your approval"),
         ("hubspot", "HubSpot")]
GATE_NAME = dict(GATES)
STAGES = ["Land", "Plan filed", "Plan approved", "Plat in review", "Plat recorded", "Building", "Stalled", "Sold / built out"]


def stage_word(raw, sheet_row=None):
    """One of STAGES for a Signal Explorer stage label ("" when it names none). A Projects & land row's label is a type
    ("Project (subdivided)"), so its stage comes from Keenan's own stage and plat date on the sheet row."""
    s, k = (raw or "").lower(), sheet_row or {}
    if s.startswith("project (") or s.startswith("builder land"):
        ks = (k.get("stage") or "").lower()
        if "land" in ks or s.startswith("builder land"):
            return "Land"
        if "building" in ks:
            return "Building"
        if "stalled" in ks:
            return "Stalled"
        if "sold" in ks or "built out" in ks:
            return "Sold / built out"
        if k.get("plat_recorded_on"):
            return "Plat recorded"
        return "Plan filed" if (ks or "plan filed" in s) else ""
    if "review" in s:
        return "Plat in review"
    if "approved" in s:
        return "Plan approved"
    if "plan" in s:
        return "Plan filed"
    if "plat" in s:
        return "Plat recorded"
    return ""


def location(gate_row, sheet_row):
    """(address, note, lat, lon) on record for a lead: the Address gate's finding first (the gate run reads every source), then
    Keenan's sheet row for the site. "" where none is on record; nothing is geocoded or filled in (Ryan, 2026-12-18, "a")."""
    why = (((gate_row or {}).get("gates", {}).get("address", {}) or {}).get("why") or "").strip()
    k = sheet_row or {}
    addr, note, lat, lon = "", "", (k.get("lat") or "").strip(), (k.get("lon") or "").strip()
    m = re.match(r"coordinates only:\s*(-?\d+\.\d+),\s*(-?\d+\.\d+)", why)
    n = re.match(r"no house number:.*?\((.+?)(?:\s*\(no house number\))?\)\s*$", why)
    if m:
        lat, lon = lat or m.group(1), lon or m.group(2)
    elif n:
        addr, note = n.group(1).strip(), "no house number"
    elif why and not why.lower().startswith(("no location", "n/a", "site known")) and re.match(r"\d", why):
        addr, _, flag = why.partition(" · ")
        note = flag.replace("FLAG ", "").strip()
    if not addr and not note and m:
        note = "coordinates only"
    return addr.strip() or (k.get("address") or "").strip(), note, lat, lon


def furthest_gate(lead, gate_row):
    """The last step the lead reached and its result, e.g. "Timely · held" (Ryan, 2026-12-18)."""
    if lead["group"] == "with a rep now":
        return f"Rep ({lead['rep'] or 'a rep'})"
    if lead["group"] == "with a rep before":
        return "Rep before"
    g = (gate_row or {}).get("gates", {})
    for k, name in GATES:
        if g.get(k, {}).get("result") == "held":
            return f"{name} · held"
    step = lead.get("step") or ""
    if step.startswith("held:"):   # held with no gate marked (e.g. held: allocated)
        k = step.split(":", 1)[1].strip()
        return f"{GATE_NAME.get(k, k.replace('_', ' ').capitalize())} · held"
    if step.startswith("waiting on"):
        first = step[len("waiting on"):].split(",")[0].strip()
        return f"{GATE_NAME.get(first, first.capitalize() or 'Data')} · waiting"
    return {"your approval": "Your approval · waiting", "Needs contact": "Contact on file · needed",
            "Needs HubSpot": "HubSpot · needed", "Pool": "Pool"}.get(step, "")


def build(date):
    """(rows, meta): the table for one date, from the files on disk."""
    import signal_explorer as SE, ledger_view as LV, research_view as RV
    table = SE.load(date)
    leads = LV.leads(date, table)
    gp = os.path.join(ROOT, "runs", date, "gates.json")
    G = {g["id"]: g for g in LV.rows(date, json.load(open(gp, encoding="utf-8")).get("rows", []))} if os.path.exists(gp) else {}
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if os.path.basename(d)[6:] <= date)
    sheet = {}
    for d in reversed(snaps):
        p = os.path.join(d, "projects.csv")
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                sheet.setdefault(r.get("site_code", ""), r)
            break
    res = RV.load(date)
    rows = []
    for L in leads:
        x = table[L["row"]] if L["row"] is not None else {}
        g = G.get(L["id"])
        addr, note, lat, lon = location(g, sheet.get(x.get("site_code") or "\0"))
        loan = ((g or {}).get("gates", {}).get("not_financed", {}) or {}).get("why", "")
        rows.append({"lead_id": L["id"], "builder": L["builder"], "builder_id": L["builder_id"], "project": L["project"],
                     "site_code": x.get("site_code", ""), "market": (x.get("metro") or "").split(" / ")[0], "county": x.get("county", ""), "address": addr, "address_note": note, "lat": lat, "lon": lon,
                     "lots": x.get("lots", ""), "stage": stage_word(x.get("stage"), sheet.get(x.get("site_code") or "\0")),
                     "stage_on_source": x.get("stage", ""), "filed": x.get("filed", ""), "furthest_gate": furthest_gate(L, g),
                     "status": L["status"], "status_group": L["group"], "rep": L["rep"],
                     "loan_check": loan if "loan" in loan.lower() else "",
                     "elementix": res["by_id"].get(L["id"], ""), "web": res["by_builder"].get(L["builder_id"], ""),
                     "hubspot_company_id": x.get("company_id", ""), "sources": x.get("sources", "")})
    for r in rows:
        for k, v in r.items():
            if k not in ("lead_id", "project", "builder") and RV.PII.search(str(v)):   # no phone or email in git
                r[k] = ""
    as_of, rules = LV.stamp(date)
    return rows, {"date": date, "ledger_as_of": as_of, "rules_hash": rules, "leads": len(rows)}


def diff(old, new, date, now, cols=None, key="lead_id", by="master_leads.py", label="lead"):
    """Change rows between two tables (lists of dicts keyed by `key`)."""
    cols = cols or COLS
    O, N = {r[key]: r for r in old}, {r[key]: r for r in new}
    out = []
    mk = lambda i, f, a, b: {"recorded_at": now, "date": date, key: i, "field": f, "old": a, "new": b, "by": by}
    for i, r in N.items():
        if i not in O:
            out.append(mk(i, f"({label} added)", "", f"{r.get('builder', '')} | {r.get('project', '')}"))
            continue
        for f in cols[1:]:
            a, b = O[i].get(f, "") or "", r.get(f, "") or ""
            if a != b:
                out.append(mk(i, f, a, b))
    for i, r in O.items():
        if i not in N:
            out.append(mk(i, f"({label} removed)", f"{r.get('builder', '')} | {r.get('project', '')}", ""))
    return out


def _read(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def write(rows, meta, home=HOME, now=None):
    """Write leads.csv and meta.json; append the differences to changes.csv. Returns the number of change rows."""
    os.makedirs(home, exist_ok=True)
    lp, cp = os.path.join(home, "leads.csv"), os.path.join(home, "changes.csv")
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ch = diff(_read(lp), rows, meta["date"], now)
    with open(lp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    new = not os.path.exists(cp)
    with open(cp, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, CHANGE_COLS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(ch)
    json.dump(dict(meta, built_at=now, changes=len(ch)), open(os.path.join(home, "meta.json"), "w", encoding="utf-8"), indent=1)
    return len(ch)


def check(date, home=HOME):
    """Problems: the stored table differs from a fresh build, an id repeats, or the count is not the ledger's."""
    rows, meta = build(date)
    stored, bad = _read(os.path.join(home, "leads.csv")), []
    if len({r["lead_id"] for r in stored}) != len(stored):
        bad.append("a lead id repeats in leads.csv")
    if len(stored) != meta["leads"]:
        bad.append(f"leads.csv has {len(stored)} leads, the Project Ledger {meta['leads']}")
    n = len([c for c in diff(stored, rows, date, "")])
    if n:
        bad.append(f"leads.csv is behind the files it is built from: {n} differences (run master_leads.py --date {date})")
    return bad


def self_test():
    ok = 0
    assert stage_word("Plat recorded, in the window: construction loan now") == "Plat recorded" and stage_word("plan filed") == "Plan filed"
    assert stage_word("Plan approved: AD&C loan now") == "Plan approved" and stage_word("Plat in review: construction loan next") == "Plat in review"
    assert stage_word("Project (subdivided)", {"stage": "Building homes", "plat_recorded_on": "2025-01-01"}) == "Building"
    assert stage_word("Project (subdivided)", {"stage": "Lots planned or platted, no homes started", "plat_recorded_on": "2026-01-01"}) == "Plat recorded"
    assert stage_word("Project (subdivided)", {"stage": "Lots planned or platted, no homes started"}) == "Plan filed"
    assert stage_word("Builder land (not subdivided)") == "Land" and stage_word("") == "" and stage_word("Project (subdivided)") == ""
    ok += 1
    G = lambda w: {"gates": {"address": {"result": "pass", "why": w}}}
    assert location(G("6528 T C JESTER BLVD, HOUSTON, TX 77091"), {"lat": "29.8", "lon": "-95.4"}) == ("6528 T C JESTER BLVD, HOUSTON, TX 77091", "", "29.8", "-95.4")
    assert location(G("coordinates only: 35.59577, -78.18756"), None) == ("", "coordinates only", "35.59577", "-78.18756")
    assert location(G("no house number: confirm the site with the builder (BAPTIST GROVE RD FUQUAY-VARINA, NC 27526 (no house number))"), {}) == ("BAPTIST GROVE RD FUQUAY-VARINA, NC 27526", "no house number", "", "")
    assert location(G("no location on record (no street address or lat/long; returns when Keenan adds one)"), {}) == ("", "", "", "")
    assert location(G("4095 MAYHILL CIR, Forsyth County, GA · FLAG address not at site: 7.5 km"), {}) == ("4095 MAYHILL CIR, Forsyth County, GA", "address not at site: 7.5 km", "", "")
    assert location(None, {"address": "12 Oak St", "lat": "1.5", "lon": "2.5"}) == ("12 Oak St", "", "1.5", "2.5")
    ok += 1
    L = lambda **k: dict({"group": "held", "rep": "", "step": ""}, **k)
    assert furthest_gate(L(step="held: timely"), {"gates": {"entity_named": {"result": "pass"}, "timely": {"result": "held"}, "project": {"result": "held"}}}) == "Timely · held"
    assert furthest_gate(L(group="with a rep now", rep="Ben"), None) == "Rep (Ben)" and furthest_gate(L(group="pool", step="Pool"), {}) == "Pool"
    assert furthest_gate(L(group="waiting", step="waiting on homebuilder, theirs"), {"gates": {}}) == "Homebuilder · waiting"
    assert furthest_gate(L(group="ready", step="your approval"), {}) == "Your approval · waiting"
    ok += 1
    a = [{"lead_id": "x1", "builder": "Acme", "project": "Oak", "lots": "10"}, {"lead_id": "x2", "builder": "Zed", "project": "Pine", "lots": ""}]
    b = [{"lead_id": "x1", "builder": "Acme", "project": "Oak", "lots": "12"}, {"lead_id": "x3", "builder": "Cato", "project": "Ash", "lots": "7"}]
    d = diff(a, b, "2026-12-18", "t")
    assert [(c["lead_id"], c["field"], c["old"], c["new"]) for c in d] == [("x1", "lots", "10", "12"), ("x3", "(lead added)", "", "Cato | Ash"), ("x2", "(lead removed)", "Zed | Pine", "")], d
    ok += 1
    with tempfile.TemporaryDirectory() as t:   # the change log only grows; an unchanged build adds nothing
        full = lambda rs: [dict({c: "" for c in COLS}, **r) for r in rs]
        assert write(full(a), {"date": "2026-12-17", "leads": 2}, t, "t1") == 2
        assert write(full(b), {"date": "2026-12-18", "leads": 2}, t, "t2") == 3
        assert write(full(b), {"date": "2026-12-18", "leads": 2}, t, "t3") == 0
        c = _read(os.path.join(t, "changes.csv"))
        assert len(c) == 5 and [x["recorded_at"] for x in c] == ["t1", "t1", "t2", "t2", "t2"] and len(_read(os.path.join(t, "leads.csv"))) == 2
    ok += 1
    print(f"master_leads --test: {ok} passed")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.check:
        bad = check(a.date)
        print("master_leads --check: " + ("; ".join(bad) if bad else "leads.csv equals the Project Ledger's leads and a fresh build"))
        return 1 if bad else 0
    rows, meta = build(a.date)
    n = write(rows, meta)
    print(f"master_leads {a.date}: {len(rows)} leads (Project Ledger as of {meta['ledger_as_of']}, rules {meta['rules_hash']}); {n} change rows appended")
    return 0


if __name__ == "__main__":
    sys.exit(main())
