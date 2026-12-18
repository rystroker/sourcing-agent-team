#!/usr/bin/env python3 -I
"""The Market Data table (Ryan, 2026-12-18: "one aggregated file that represent a cleaned version of Keenan's google
workbook, and no longer need to reference Keenan's file ... call this the Market Data table. This will be updated
regularly as new filiings are scraped"; MVP, "go").

Three files in data/market-data/:
  market.csv   one row per project, land parcel or lead filing on Keenan's workbook, keyed by market_id
  changes.csv  append-only: one row per record added, removed or field changed (never rewritten)
  meta.json    which copy of the workbook was read, its last edit time, the row counts per tab

Read from the newest dated copy of the workbook (data/sheet-<date>/): the Projects & land tab, the Builders tab (joined
on as builder columns) and the two lead tabs (held leads, just new project leads). Nothing is estimated or filled in;
Keenan's own stage label is kept beside the cleaned one. Contact names, phones and emails on the lead tabs are left out
(ground rule 2: they live in HubSpot).

  python3 -I scripts/market_data.py --date 2026-12-18           # build, append the changes
  python3 -I scripts/market_data.py --date 2026-12-18 --check   # counts equal the tabs, keys unique, leads covered
  python3 -I scripts/market_data.py --test
"""
import argparse, csv, glob, hashlib, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import master_leads as ML

HOME = os.path.join(ROOT, "data", "market-data")
COLS = ["market_id", "record_type", "source_tab", "metro", "county", "jurisdiction", "project", "builder", "builder_entity",
        "builder_type", "builder_excluded", "builder_confidence", "builder_basis", "target_fit", "stage", "stage_on_source",
        "stage_date", "stage_date_basis", "first_filed", "plan_filed_on", "plan_approved_on", "plat_review_on", "bond_on",
        "plat_recorded_on", "first_lot_deed_on", "builder_land_date", "lots", "acres", "homes_permitted", "homes_sold", "style",
        "site_code", "parcel_apn", "address", "lat", "lon", "land_use", "tract_of_site", "source_record", "elementix_url", "note"]
CHANGE_COLS = ["recorded_at", "date", "market_id", "field", "old", "new", "by"]
LEAD_TABS = [("tab-held-leads.json", "held leads"), ("tab-just-new-project-leads.json", "just new project leads")]
PII = re.compile(r"@|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
norm = lambda s: re.sub(r"\s+", " ", (s or "").strip())


def stage_word(r, lead=False):
    """One of master_leads.STAGES ("" when the record names none). Read from Keenan's stage and the dated filings."""
    if (r.get("type") or "").startswith("Builder land"):
        return "Land"
    ks = (r.get("stage") or "").lower()
    if not lead:
        if "building" in ks:
            return "Building"
        if "stalled" in ks:
            return "Stalled"
        if "sold" in ks or "built out" in ks:
            return "Sold / built out"
        if "land" in ks:
            return "Land"
    if r.get("plat_recorded_on") or "plat recorded" in ks:
        return "Plat recorded"
    if r.get("plat_review_on") or "plat in review" in ks:
        return "Plat in review"
    if r.get("plan_approved_on") or "plan approved" in ks or "approval implied" in ks:
        return "Plan approved"
    if r.get("plan_filed_on") or r.get("first_filed") or "plan" in ks or "planned" in ks or (r.get("type") or "").endswith("(plan filed)"):
        return "Plan filed"
    return ""


def project_id(r):
    """A Projects & land row's id: a land parcel by its county parcel number, a project by site code + builder + project."""
    if (r.get("type") or "").startswith("Builder land"):
        return f"land:{norm(r.get('county'))}:{norm(r.get('parcel_apn'))}|{norm(r.get('builder'))}"
    return f"{norm(r.get('site_code'))}|{norm(r.get('builder'))}|{norm(r.get('project'))}"


def lead_key(r):
    """A lead-tab row's id: Keenan's own lead_id, else a hash of county + project + builder (the row has no other id)."""
    return norm(r.get("lead_id")) or "lead:" + hashlib.md5("|".join(norm(r.get(k)).lower() for k in ("county", "project", "builder")).encode()).hexdigest()[:10]


def sheet_dir(date):
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??"))
                   if os.path.basename(d)[6:] <= date and os.path.exists(os.path.join(d, "projects.csv")))
    return snaps[-1] if snaps else ""


def _tab(path):
    if not os.path.exists(path):
        return []
    J = json.load(open(path, encoding="utf-8"))
    h = J[0]
    return [r for r in (dict(zip(h, list(x) + [""] * (len(h) - len(x)))) for x in J[1:]) if norm(r.get("project")) or norm(r.get("builder"))]


def build(date, src=None):
    """(rows, meta) from the newest copy of Keenan's workbook on or before date."""
    src = src or sheet_dir(date)
    P = list(csv.DictReader(open(os.path.join(src, "projects.csv"), encoding="utf-8")))
    bp = os.path.join(src, "builders.csv")
    B = {norm(b["builder"]).lower(): b for b in csv.DictReader(open(bp, encoding="utf-8"))} if os.path.exists(bp) else {}
    metro_of = {}
    for r in P:
        metro_of.setdefault(norm(r.get("county")).lower(), r.get("metro", ""))
    g = lambda r, k: norm(r.get(k))
    rows, seen, counts = [], {}, {"Projects & land": 0}

    def add(row):
        i = row["market_id"]
        if i in seen:   # two records under one id: tell them apart by the company on the record, then by position
            alt = f"{i}|{row['builder_entity']}" if row["builder_entity"] and f"{i}|{row['builder_entity']}" not in seen else ""
            n = 2
            while not alt or alt in seen:
                alt, n = f"{i}#{n}", n + 1
            row["market_id"] = i = alt
        seen[i] = row
        b = B.get(row["builder"].lower(), {})
        row["builder_type"], row["builder_excluded"] = b.get("builder_type", ""), b.get("excluded", "")
        for k in COLS:
            row.setdefault(k, "")
            if k not in ("market_id", "project", "builder", "builder_entity", "elementix_url") and PII.search(str(row[k])):
                row[k] = ""   # no phone or email in git
        rows.append(row)

    for r in P:
        land = (r.get("type") or "").startswith("Builder land")
        counts["Projects & land"] += 1
        add({"market_id": project_id(r), "record_type": "Land" if land else "Project", "source_tab": "Projects & land",
             "metro": g(r, "metro"), "county": g(r, "county"), "project": g(r, "project"), "builder": g(r, "builder"),
             "builder_entity": g(r, "builder_entity"), "stage": stage_word(r), "stage_on_source": g(r, "stage") or g(r, "type"),
             "stage_date": g(r, "entered_stage_on"), "stage_date_basis": "entered_stage_on" if g(r, "entered_stage_on") else "",
             **{k: g(r, k) for k in ("plat_review_on", "bond_on", "plat_recorded_on", "first_lot_deed_on", "lots", "acres", "homes_permitted",
                                     "homes_sold", "style", "site_code", "parcel_apn", "address", "lat", "lon", "land_use", "tract_of_site", "note")}})
    for f, tab in LEAD_TABS:
        T = _tab(os.path.join(src, "raw", f))
        counts[tab] = len(T)
        for r in T:
            i = lead_key(r)
            if i in seen and seen[i]["record_type"] == "Lead filing":   # the same lead on both lead tabs: one record, both tabs named
                if tab not in seen[i]["source_tab"]:
                    seen[i]["source_tab"] += " + " + tab
                continue
            lots = g(r, "lots")
            add({"market_id": i, "record_type": "Lead filing", "source_tab": tab, "metro": metro_of.get(g(r, "county").lower(), ""),
                 "county": g(r, "county"), "jurisdiction": g(r, "jurisdiction"), "project": g(r, "project"), "builder": g(r, "builder"),
                 "builder_confidence": g(r, "builder_confidence"), "builder_basis": g(r, "builder_basis"), "target_fit": g(r, "target_fit"),
                 "stage": stage_word(r, lead=True), "stage_on_source": g(r, "stage"), "stage_date": g(r, "signal_date"),
                 "stage_date_basis": g(r, "signal_date_basis"), "lots": lots if re.match(r"\d", lots) else "",
                 "address": g(r, "site_address"), "source_record": g(r, "source"),
                 **{k: g(r, k) for k in ("first_filed", "plan_filed_on", "plan_approved_on", "plat_review_on", "plat_recorded_on",
                                         "builder_land_date", "elementix_url")}})
    mp = os.path.join(src, "raw", "meta.json")
    m = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    return rows, {"date": date, "workbook_copy": os.path.relpath(src, ROOT), "workbook_last_edit": m.get("modifiedTime", ""),
                  "records": len(rows), "tab_rows": counts}


def _read(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def write(rows, meta, home=HOME, now=None):
    import datetime as dt
    os.makedirs(home, exist_ok=True)
    mp, cp = os.path.join(home, "market.csv"), os.path.join(home, "changes.csv")
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ch = ML.diff(_read(mp), rows, meta["date"], now, cols=COLS, key="market_id", by="market_data.py", label="record")
    with open(mp, "w", newline="", encoding="utf-8") as f:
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


slug = lambda s: re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def lead_match(lead, M, by_sb, by_site, by_bp=None):
    """The market_id for one Master Leads row, or "": its own id (a lead filing), else site code + builder (+ project when
    a site holds several of that builder's projects), else the only record on the site."""
    i = lead["lead_id"]
    for part in [p.strip() for p in i.split(";")]:
        if part in M:
            return part
    m = re.match(r"(?:pl|cl):(?:land:)?([^|]*)\|(.*)$", i)
    site, b = (lead.get("site_code") or (m.group(1) if m else "")), norm(lead.get("builder") or (m.group(2) if m else "")).lower()
    c = by_sb.get((site, b), [])
    if len(c) > 1:
        p = norm(lead.get("project")).lower()
        c = [x for x in c if norm(M[x]["project"]).lower() == p] or c[:1]
    if c:
        return c[0]
    s = by_site.get(site, [])
    if site and len(s) == 1:
        return s[0]
    n = (by_bp or {}).get((b, slug(lead.get("project") or site)), [])   # no site code (land, a hand-added lead): builder + project name
    return n[0] if len(n) == 1 else ""


def coverage(rows, leads):
    M = {r["market_id"]: r for r in rows}
    by_sb, by_site = {}, {}
    for r in rows:
        if r["site_code"]:
            by_sb.setdefault((r["site_code"], r["builder"].lower()), []).append(r["market_id"])
            by_site.setdefault(r["site_code"], []).append(r["market_id"])
    by_bp = {}
    for r in rows:
        by_bp.setdefault((r["builder"].lower(), slug(r["project"])), []).append(r["market_id"])
    return {l["lead_id"]: lead_match(l, M, by_sb, by_site, by_bp) for l in leads}


def check(date, home=HOME):
    rows, meta = build(date)
    stored, bad = _read(os.path.join(home, "market.csv")), []
    if len({r["market_id"] for r in stored}) != len(stored):
        bad.append("a market_id repeats in market.csv")
    want = meta["tab_rows"]["Projects & land"]
    got = sum(1 for r in stored if r["source_tab"] == "Projects & land")
    if got != want:
        bad.append(f"market.csv holds {got} Projects & land records, the tab {want}")
    n = len(ML.diff(stored, rows, date, "", cols=COLS, key="market_id"))
    if n:
        bad.append(f"market.csv is behind the workbook copy: {n} differences (run market_data.py --date {date})")
    leads = _read(os.path.join(ML.HOME, "leads.csv"))
    miss = [i for i, m in coverage(stored, leads).items() if not m]
    return bad, {"records": len(stored), "leads": len(leads), "leads_found": len(leads) - len(miss), "leads_not_found": miss}


def self_test():
    ok = 0
    assert stage_word({"type": "Builder land (not subdivided)"}) == "Land" and stage_word({"stage": "Building homes", "plat_recorded_on": "2025-01-01"}) == "Building"
    assert stage_word({"stage": "Lots planned or platted, no homes started", "plat_recorded_on": "2026-01-01"}) == "Plat recorded"
    assert stage_word({"stage": "Lots planned or platted, no homes started"}) == "Plan filed" and stage_word({"stage": "Sold out"}) == "Sold / built out"
    assert stage_word({"stage": "Site work / approval implied"}, lead=True) == "Plan approved" and stage_word({"stage": "On hearing agenda (plan filed)"}, lead=True) == "Plan filed"
    assert stage_word({"stage": "Administrative Review"}, lead=True) == "" and stage_word({"stage": "x", "plat_review_on": "2026-05-01"}, lead=True) == "Plat in review"
    ok += 1
    assert project_id({"type": "Project (subdivided)", "site_code": "S-1", "builder": "Acme  Homes", "project": "Oak"}) == "S-1|Acme Homes|Oak"
    assert project_id({"type": "Builder land (not subdivided)", "county": "Wake", "parcel_apn": "12", "builder": "Acme"}) == "land:Wake:12|Acme"
    assert lead_key({"lead_id": "pi:7"}) == "pi:7" and lead_key({"county": "Wake", "project": "Oak", "builder": "Acme"}) == lead_key({"county": "wake", "project": " Oak", "builder": "ACME"})
    ok += 1
    with tempfile.TemporaryDirectory() as t:   # a tiny workbook copy: duplicate ids split, contacts dropped, a lead on both tabs once
        os.makedirs(os.path.join(t, "raw"))
        pc = ["type", "metro", "county", "project", "builder", "builder_entity", "stage", "entered_stage_on", "site_code", "parcel_apn", "lots"]
        with open(os.path.join(t, "projects.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerows([pc, ["Project (subdivided)", "Raleigh", "Wake", "Oak", "Acme", "ACME LLC", "Building homes", "2026-01-02", "S-1", "", "12"],
                         ["Project (subdivided)", "Raleigh", "Wake", "Oak", "Acme", "OAK DEV LLC", "Stalled", "2025-01-02", "S-1", "", "30"],
                         ["Builder land (not subdivided)", "Raleigh", "Wake", "12 Elm", "Acme", "", "Land, not yet subdivided", "", "", "99", ""]])
        with open(os.path.join(t, "builders.csv"), "w", newline="") as f:
            csv.writer(f).writerows([["builder", "builder_type", "excluded"], ["Acme", "regional", ""]])
        ph = "-".join(["919", "555", "0100"])
        h = ["county", "project", "builder", "stage", "signal_date", "lots", "lead_id", "contact_1_phones", "source"]
        json.dump([h, ["Wake", "Pine", "Zed", "Plan filed", "2026-11-01", "unknown", "pi:9", ph, "agenda"], ["", "", "", "", "", "", "", "", ""]], open(os.path.join(t, "raw", "tab-held-leads.json"), "w"))
        json.dump([h, ["Wake", "Pine", "Zed", "Plan filed", "2026-11-01", "8", "pi:9", ph, "agenda"], ["Wake", "Ash", "Cato", "Plat recorded", "", "6", "", "", "call " + ph]], open(os.path.join(t, "raw", "tab-just-new-project-leads.json"), "w"))
        rows, meta = build("2026-12-18", t)
        ids = [r["market_id"] for r in rows]
        assert ids[:3] == ["S-1|Acme|Oak", "S-1|Acme|Oak|OAK DEV LLC", "land:Wake:99|Acme"] and len(set(ids)) == 5, ids
        assert meta["tab_rows"] == {"Projects & land": 3, "held leads": 1, "just new project leads": 2}, meta
        z = next(r for r in rows if r["market_id"] == "pi:9")
        assert z["source_tab"] == "held leads + just new project leads" and z["lots"] == "" and z["metro"] == "Raleigh" and z["stage"] == "Plan filed"
        assert rows[0]["builder_type"] == "regional" and not any(ph in str(v) for r in rows for v in r.values()) and rows[4]["source_record"] == ""
        ok += 1
        assert write(rows, meta, t, "t1") == 5 and write(rows, meta, t, "t2") == 0
        rows[0]["lots"] = "14"
        assert write(rows, meta, t, "t3") == 1 and _read(os.path.join(t, "changes.csv"))[-1]["old"] == "12"
        ok += 1
        cov = coverage(rows, [{"lead_id": "pi:9"}, {"lead_id": "pl:S-1|Acme", "site_code": "S-1", "builder": "Acme", "project": "Oak"},
                              {"lead_id": "cl:S-7|Nobody", "site_code": "S-7", "builder": "Nobody", "project": ""}])
        assert cov == {"pi:9": "pi:9", "pl:S-1|Acme": "S-1|Acme|Oak", "cl:S-7|Nobody": ""}, cov
        assert coverage(rows, [{"lead_id": "pl:land:12-elm|Acme", "builder": "Acme", "project": "12 Elm"}]) == {"pl:land:12-elm|Acme": "land:Wake:99|Acme"}
        ok += 1
    print(f"market_data --test: {ok} passed")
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
        bad, cov = check(a.date)
        print(f"market_data --check: {cov['records']} records; {cov['leads_found']} of {cov['leads']} Master Leads rows found in the Market Data table"
              + ("; " + "; ".join(bad) if bad else "; counts equal the workbook copy, no id repeats"))
        if cov["leads_not_found"]:
            print("  not found: " + ", ".join(cov["leads_not_found"][:12]) + (" …" if len(cov["leads_not_found"]) > 12 else ""))
        return 1 if bad else 0
    rows, meta = build(a.date)
    n = write(rows, meta)
    print(f"market_data {a.date}: {len(rows)} records from {meta['workbook_copy']} (workbook last edited {meta['workbook_last_edit']}); "
          f"tabs {meta['tab_rows']}; {n} change rows appended")
    return 0


if __name__ == "__main__":
    sys.exit(main())
