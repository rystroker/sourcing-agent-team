#!/usr/bin/env python3 -I
"""The Market Data table (Ryan, 2026-12-18: "one aggregated file that represent a cleaned version of Keenan's google
workbook, and no longer need to reference Keenan's file ... call this the Market Data table. This will be updated
regularly as new filiings are scraped"; MVP, "go").

Three files in data/market-data/:
  market.csv   one row per project, land parcel or lead filing on Keenan's workbook, keyed by market_id
  changes.csv  append-only: one row per record added, removed or field changed (never rewritten)
  meta.json    which copy of the workbook was read, its last edit time, the row counts per tab
  builders-without-projects.csv  only the Builders tab rows whose builder has no record in market.csv; a builder
               with a matching project is never in it (its builder columns ride on its records)
  definitions.csv  Keenan's Definitions tab as pulled (saved by the agent that pulls it; text, not records)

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
        "site_code", "parcel_apn", "address", "lat", "lon", "land_use", "tract_of_site", "source_record", "elementix_url", "note",
        # the rest of each tab's own columns (Ryan, 2026-12-18, "a": every column from every tab; contacts stay out)
        "type", "months_in_stage", "plat_source", "size_band", "in_10_75_band", "builder_projects_in_list", "builder_projects_10_75",
        "new_to_our_list", "call_window", "in_hubspot", "data_loaded_on", "call_sheet", "lead_grade", "lead_grade_reason",
        "plan_approved_basis", "plat_pdf_owner"]
P_EXTRA = ["type", "months_in_stage", "plat_source", "size_band", "in_10_75_band", "builder_projects_in_list", "builder_projects_10_75"]
LEAD_EXTRA = ["new_to_our_list", "call_window", "in_hubspot", "data_loaded_on", "call_sheet", "lead_grade", "lead_grade_reason",
              "plan_approved_basis", "plat_pdf_owner"]
BUILDER_COLS = ["metros", "counties", "projects_10_75", "active_10_75", "projects_2_4", "projects_5_9", "projects_76_plus",
                "projects_no_lot_count", "projects_in_list", "projects_land", "projects_lots_planned_platted", "projects_building",
                "projects_stalled", "projects_sold_out", "projects_built_out_inactive", "homes_land", "homes_lots_planned_platted",
                "homes_building", "homes_stalled", "homes_inventory_total", "pct_land", "pct_lots_planned_platted", "pct_building",
                "pct_stalled", "projects_all", "lots_all", "first_year", "last_year"]
# the consolidated projects list: its own columns, joined onto the record it describes (a row no tab carries becomes a record)
CONS_SKIP = {"source_tab", "lead_id", "merged_rows"}
# Keenan's contacts for a lead filing (Ryan, 2026-12-18: kept in the repo; "don't lost them")
CONTACT_COLS = ["contact_1_name", "contact_1_title", "contact_1_phones", "contact_1_emails",
                "contact_2_name", "contact_2_title", "contact_2_phones", "contact_2_emails"]
CONS_COLS = ["also_on", "lead_tier", "loan_check", "loan_check_reason", "research_next", "loan_type", "land_dev_loans_found", "latest_signal",
             "latest_signal_on", "days_since_signal", "signals_last_6mo", "what_comes_next", "new_phase", "already_building", "phase_check",
             "latest_land_deed_on", "land_deed_buyer", "concept_plan_on", "plan_filed_source", "plan_approved_source", "construction_plan_on",
             "grading_permit_on", "stormwater_permit_on", "utility_extension_on", "latest_lot_purchase_on", "lots_bought_last_6mo",
             "site_first_home_permit_on", "site_latest_home_permit_on", "site_home_permits_last_6mo", "site_latest_home_sale_on",
             "site_home_sales_last_6mo", "latest_loan_on", "loan_lender", "loan_borrower", "loans_last_2y", "loan_on", "loan_amount",
             "loan_lender_ex", "loan_borrower_ex", "loan_term_months", "loan_maturity", "loan_url", "builder_loans_in_county_since_2024_06",
             "latest_filing_on", "latest_filing", "latest_filing_url", "filing_url", "expected_but_missing", "location_basis", "outline_acres"]
COLS = COLS + ["builders_" + c for c in BUILDER_COLS] + ["on_consolidated"] + CONS_COLS + CONTACT_COLS
CHANGE_COLS = ["recorded_at", "date", "market_id", "field", "old", "new", "by", "cause"]
LEAD_TABS = [("tab-held-leads.json", "held leads"), ("tab-just-new-project-leads.json", "just new project leads")]
PII = re.compile(r"@|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
norm = lambda s: re.sub(r"\s+", " ", (s or "").strip())
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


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


def projects_tab(src):
    """Keenan's Projects & land rows. projects.csv also carries rows our own pipeline copied in from his lead tabs (their
    note says so); those are left out here, because the lead tabs bring the same filings in under their own ids."""
    raw = sorted(glob.glob(os.path.join(src, "raw", "projects-*.json")))
    if raw:   # the tab as pulled, cell for cell
        V = [x for f in raw for x in json.load(open(f, encoding="utf-8"))]
        h = V[0]
        return [dict(zip(h, list(x) + [""] * (len(h) - len(x)))) for x in V[1:] if x != h]
    P = list(csv.DictReader(open(os.path.join(src, "projects.csv"), encoding="utf-8")))
    ours = ("from Keenan's new project leads tab", "from the new project leads on the lead upload")   # old and new wording (scripts/new_leads.py)
    return [r for r in P if not any(w in (r.get("note") or "") for w in ours)]


def inputs(date, src=None):
    """Keenan's tabs as lists of rows: {P, B, leads: [(tab, rows)], C, defs, copy, edit}. Read from the stored workbook copy
    (data/workbook/<date>/, written by pull_workbook.py after its door checks). src = a folder in the older data/sheet-<date>
    layout, used by the self-test only."""
    if src:
        bp, cp, mp = os.path.join(src, "builders.csv"), os.path.join(src, "consolidated.csv"), os.path.join(src, "raw", "meta.json")
        return {"P": projects_tab(src), "B": list(csv.DictReader(open(bp, encoding="utf-8"))) if os.path.exists(bp) else [],
                "leads": [(tab, _tab(os.path.join(src, "raw", f))) for f, tab in LEAD_TABS],
                "C": list(csv.DictReader(open(cp, encoding="utf-8"))) if os.path.exists(cp) else [], "defs": [],
                "copy": os.path.relpath(src, ROOT), "edit": (json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}).get("modifiedTime", "")}
    import pull_workbook as PW
    d, meta, tabs = PW.load(date)
    if not d:
        raise SystemExit("market_data: no stored copy of the lead data workbook (run scripts/pull_workbook.py first)")
    rows = lambda name: [dict(zip(tabs[name][0], r)) for r in tabs[name][1]]
    return {"P": rows("Projects & land"), "B": rows("Builders"), "leads": [(tab, [r for r in rows(tab) if norm(r.get("project")) or norm(r.get("builder"))]) for _, tab in LEAD_TABS],
            "C": rows("consolidated projects list"), "defs": tabs["Definitions"][1], "copy": os.path.relpath(d, ROOT), "edit": meta.get("workbook_last_edit", "")}


def build(date, src=None):
    """(rows, meta) from the newest stored copy of Keenan's workbook on or before date."""
    I = inputs(date, src)
    P = I["P"]
    B = {norm(b["builder"]).lower(): b for b in I["B"]}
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
        row.update({"builders_" + c: norm(b.get(c)) for c in BUILDER_COLS})
        for k in COLS:
            row.setdefault(k, "")
            if k not in ("market_id", "project", "builder", "builder_entity", "elementix_url") and k not in CONTACT_COLS and PII.search(str(row[k])):
                row[k] = ""   # a phone or email outside the contact columns is not a market fact
        rows.append(row)

    for r in P:
        land = (r.get("type") or "").startswith("Builder land")
        counts["Projects & land"] += 1
        add({"market_id": project_id(r), "record_type": "Land" if land else "Project", "source_tab": "Projects & land",
             "metro": g(r, "metro"), "county": g(r, "county"), "project": g(r, "project"), "builder": g(r, "builder"),
             "builder_entity": g(r, "builder_entity"), "stage": stage_word(r), "stage_on_source": g(r, "stage") or g(r, "type"),
             "stage_date": g(r, "entered_stage_on"), "stage_date_basis": "entered_stage_on" if g(r, "entered_stage_on") else "",
             **{k: g(r, k) for k in P_EXTRA},
             **{k: g(r, k) for k in ("plat_review_on", "bond_on", "plat_recorded_on", "first_lot_deed_on", "lots", "acres", "homes_permitted",
                                     "homes_sold", "style", "site_code", "parcel_apn", "address", "lat", "lon", "land_use", "tract_of_site", "note")}})
    for tab, T in I["leads"]:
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
                 "address": g(r, "site_address"), "source_record": g(r, "source"), **{k: g(r, k) for k in LEAD_EXTRA},
                 **{k: g(r, k) for k in CONTACT_COLS},
                 **{k: g(r, k) for k in ("first_filed", "plan_filed_on", "plan_approved_on", "plat_review_on", "plat_recorded_on",
                                         "builder_land_date", "elementix_url")}})
    C = I["C"]
    by_sbp, by_sb, by_apn, by_bp = {}, {}, {}, {}
    for r in rows:
        by_bp.setdefault((r["builder"].lower(), slug(r["project"])), []).append(r)
        if r["parcel_apn"]:
            by_apn.setdefault((r["parcel_apn"], r["builder"].lower()), []).append(r)
        if r["site_code"]:
            by_sbp.setdefault((r["site_code"], r["builder"].lower(), r["project"].lower()), []).append(r)
            by_sb.setdefault((r["site_code"], r["builder"].lower()), []).append(r)
    counts["consolidated projects list"], joined = len(C), 0
    for c in C:
        ids = [x.strip() for x in (c.get("lead_id") or "").split(";") if x.strip()]
        hit = [seen[i] for i in ids if i in seen]
        if not hit:
            k = (g(c, "site_code"), g(c, "builder").lower())
            a, b_ = by_sbp.get(k + (g(c, "project").lower(),), []), by_sb.get(k, [])
            hit = a if len(a) == 1 else b_ if len(b_) == 1 else []
        if not hit:   # a land parcel by its parcel number, else the builder's only record of that name
            a = by_apn.get((g(c, "parcel_apn"), g(c, "builder").lower()), []) if g(c, "parcel_apn") else []
            b_ = by_bp.get((g(c, "builder").lower(), slug(g(c, "project"))), [])
            hit = a if len(a) == 1 else b_ if len(b_) == 1 else []
        if not hit:   # on the consolidated list only (e.g. its Dallas rows): a record of its own
            add({"market_id": (ids[0] if ids else "cons:" + hashlib.md5("|".join(g(c, k).lower() for k in ("county", "project", "builder")).encode()).hexdigest()[:10]),
                 "record_type": "Lead filing" if not g(c, "site_code") else "Project", "source_tab": "consolidated projects list",
                 "stage": stage_word(c, lead=not g(c, "site_code")), "stage_on_source": g(c, "stage"),
                 "stage_date": g(c, "entered_stage_on") or g(c, "signal_date"), "stage_date_basis": g(c, "signal_date_basis"),
                 "source_record": g(c, "source"), "lots": g(c, "lots") if re.match(r"\d", g(c, "lots")) else "",
                 **{k: g(c, k) for k in COLS if k in c and k not in ("stage", "lots", "note", "source_tab") and not k.startswith("builders_")},
                 "note": g(c, "note")})
            hit = [rows[-1]]
        else:
            joined += 1
        for r in hit:
            r["on_consolidated"] = "yes"
            for k in CONTACT_COLS:   # the consolidated list's contact where the record has none of its own
                if not r.get(k) and g(c, k):
                    r[k] = g(c, k)
            for k in CONS_COLS:
                v = g(c, k)
                r[k] = "" if PII.search(v) and "url" not in k else v
    counts["consolidated joined to a tab record"] = joined
    return rows, {"date": date, "workbook_copy": I["copy"], "workbook_last_edit": I["edit"], "records": len(rows), "tab_rows": counts,
                  "_inputs": I}


def builders_without_projects(rows, B, home=HOME):
    """Write builders-without-projects.csv: the Builders tab rows whose builder has no record in the table. A builder with a
    matching project is never here: its builder columns already ride on each of its records (Ryan, 2026-12-18: "there should
    be no builders in this file if there are projects matching them"). Returns the number written."""
    if not B:
        return 0
    have = {r["builder"].lower() for r in rows}
    out = [b for b in B if norm(b.get("builder")).lower() not in have]
    os.makedirs(home, exist_ok=True)
    with open(os.path.join(home, "builders-without-projects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(B[0]) if B else ["builder"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    old = os.path.join(home, "builders.csv")
    if os.path.exists(old):
        os.remove(old)
    return len(out)


def _read(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def write(rows, meta, home=HOME, now=None):
    import datetime as dt
    os.makedirs(home, exist_ok=True)
    mp, cp = os.path.join(home, "market.csv"), os.path.join(home, "changes.csv")
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    I = meta.pop("_inputs", None)
    meta["source_stamp"] = f"{meta.get('workbook_copy', '')}|{meta.get('workbook_last_edit', '')}"
    ch = ML.diff(_read(mp), rows, meta["date"], now, cols=COLS, key="market_id", by="market_data.py", label="record",
                 cause=ML.cause_of(home, meta["source_stamp"]))
    if I is not None:   # the two side files, from the same copy of the workbook
        builders_without_projects(rows, I["B"], home)
        if I["defs"]:
            with open(os.path.join(home, "definitions.csv"), "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["a", "b", "c"])
                w.writerows(I["defs"])
    with open(mp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    ML.append_changes(cp, CHANGE_COLS, ch)
    json.dump(dict(meta, built_at=now, changes=len(ch)), open(os.path.join(home, "meta.json"), "w", encoding="utf-8"), indent=1)
    return len(ch)


def lead_match(lead, M, by_sb, by_site, by_bp=None):
    """The market_id for one Master Leads row, or "": its own id (a lead filing), else site code + builder (+ project when
    a site holds several of that builder's projects), else the only record on the site."""
    i = lead.get("source_id") or lead["lead_id"]   # the id the source gave it; lead_id is the Master Leads id
    parts = [p.strip() for p in i.split(";")]
    for part in parts:
        if part in M:
            return part
    m = next((x for x in (re.match(r"(?:pl|cl):(?:land:)?([^|]*)\|(.*)$", p) for p in parts) if x), None)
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
    I = meta.pop("_inputs")
    for tab in ("held leads", "just new project leads", "consolidated projects list"):   # every tab row is a record or joined onto one
        if tab != "consolidated projects list" and not any(tab in r["source_tab"] for r in stored) and meta["tab_rows"].get(tab):
            bad.append(f"no record in market.csv comes from the {tab} tab")
    want = meta["tab_rows"]["Projects & land"]
    got = sum(1 for r in stored if r["source_tab"] == "Projects & land")
    cols = set(stored[0]) if stored else set()
    if os.path.exists(SCHEMA) and [c["name"] for c in json.load(open(SCHEMA, encoding="utf-8"))["columns"]] != COLS:
        bad.append("schemas/market_data.schema.json is behind the table's columns (run market_data.py --dictionary)")
    if stored and any(r["stage"] and r["stage"] not in ML.STAGES for r in stored):
        bad.append("a stage value is not one of the 8 stage words")
    for name, have in (("Projects & land", set(I["P"][0]) if I["P"] else set()),):
        gone = sorted(c for c in have if c not in cols and c not in ("stage", "entered_stage_on", "builder_type", "excluded"))
        if gone:
            bad.append(f"{name} columns not in market.csv: {', '.join(gone)}")
    if got != want:
        bad.append(f"market.csv holds {got} Projects & land records, the tab {want}")
    n = len(ML.diff(stored, rows, date, "", cols=COLS, key="market_id"))
    if n:
        bad.append(f"market.csv is behind the workbook copy: {n} differences (run market_data.py --date {date})")
    leads = _read(os.path.join(ML.HOME, "leads.csv"))
    have = {r["market_id"] for r in stored}
    if leads and "market_id" in leads[0]:   # the link Master Leads stored, not a fresh match by name
        miss = [l["lead_id"] for l in leads if l["market_id"] not in have]
        if miss:
            bad.append(f"{len(miss)} Master Leads rows point at a market_id that is not in market.csv")
    else:
        miss = [i for i, m in coverage(stored, leads).items() if not m]
    return bad, {"records": len(stored), "leads": len(leads), "leads_found": len(leads) - len(miss), "leads_not_found": miss}


def emit_sheet(date, force=False):
    """Write the folder the gate run reads (data/sheet-<date>/) from the same stored, door-checked copy this table is
    built from, so the gates and the Market Data table read one version of the market facts, in one build (Ryan,
    2026-12-18: "the Gate run then shoulndt happen until the leads get tot he market data table"). The tabs go out in the
    intake layout (raw/*.json and projects.csv, builders.csv, cell for cell); the pipeline's own import_consolidated.py
    then writes consolidated.csv from the consolidated tab, unchanged. Returns the folder."""
    import pull_workbook as PW, subprocess
    d, meta, tabs = PW.load(date)
    if not d:
        raise SystemExit("market_data --emit-sheet: no stored copy of the workbook")
    out = os.path.join(ROOT, "data", "sheet-" + date)   # the converters write here by date
    if os.path.exists(os.path.join(out, "projects.csv")) and not force:
        raise SystemExit(f"market_data --emit-sheet: {os.path.relpath(out, ROOT)} exists; a day's folder is never overwritten (pass --force to rewrite it)")
    # rows our own pipeline added to the newest earlier folder's projects.csv (approved Radar leads the loader wrote in; they
    # are not on the Projects & land tab) are carried into the new folder, so the Call List keeps them
    prev = sorted(d_ for d_ in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if os.path.basename(d_)[6:] <= date and os.path.exists(os.path.join(d_, "projects.csv")))
    carried = []
    if prev:
        head = tabs["Projects & land"][0]
        on_tab = {tuple(r) for r in tabs["Projects & land"][1]}
        old = list(csv.DictReader(open(os.path.join(prev[-1], "projects.csv"), encoding="utf-8")))
        if old and list(old[0]) == head:
            carried = [[r[c] for c in head] for r in old if tuple(r[c] for c in head) not in on_tab]
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    vals = lambda name: [tabs[name][0]] + tabs[name][1]
    for f, name in (("projects-00.json", "Projects & land"), ("builders-00.json", "Builders"), ("new-leads-00.json", "just new project leads"),
                    ("tab-just-new-project-leads.json", "just new project leads"), ("tab-held-leads.json", "held leads")):
        json.dump(vals(name), open(os.path.join(out, "raw", f), "w", encoding="utf-8"), ensure_ascii=False)
    mm = os.path.join(HOME, "meta.json")
    built = json.load(open(mm, encoding="utf-8")).get("built_at", "") if os.path.exists(mm) else ""
    json.dump({"modifiedTime": meta.get("workbook_last_edit", ""), "pulled_at": built,
               "source": f"written by scripts/market_data.py --emit-sheet from {os.path.relpath(d, ROOT)} (the Market Data table's own copy; market.csv built {built})",
               "pipeline_rows_carried": len(carried), "carried_from": os.path.relpath(prev[-1], ROOT) if prev else ""},
              open(os.path.join(out, "raw", "meta.json"), "w", encoding="utf-8"), indent=1)
    S = os.path.join(ROOT, "scripts")
    for f, name in (("projects.csv", "Projects & land"), ("builders.csv", "Builders")):   # the two tabs as CSV, cell for cell
        with open(os.path.join(out, f), "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(vals(name) + (carried if f == "projects.csv" else []))
    subprocess.run([sys.executable, "-I", os.path.join(S, "import_consolidated.py"), "--date", date,
                    "--tab", os.path.join(d, PW.TABS["consolidated projects list"] + ".csv")], check=True, capture_output=True, cwd=ROOT)
    return out


SCHEMA = os.path.join(ROOT, "schemas", "market_data.schema.json")
OURS = {"market_id": "the record's id: site code + builder + project, a land parcel's county + parcel number, or Keenan's lead_id",
        "record_type": "Project, Land or Lead filing", "source_tab": "the tab(s) of Keenan's workbook the record came from",
        "stage": "Keenan's stage and dated filings, in the 8 stage words", "stage_on_source": "Keenan's own stage wording",
        "stage_date": "entered_stage_on (Projects & land) or signal_date (lead tabs)", "stage_date_basis": "which of the two, or Keenan's signal_date_basis",
        "metro": "Keenan's metro; for a lead filing, the metro of its county", "source_record": "Keenan's `source` column on a lead tab",
        "on_consolidated": "yes when the consolidated projects list has a row for this record"}


def column_origin(c):
    """Where a market.csv column comes from: (tab(s) of Keenan's workbook or 'this table', Keenan's column name)."""
    if c in OURS:
        return "this table (derived)", OURS[c]
    if c.startswith("builders_"):
        return "Builders", c[len("builders_"):]
    if c in ("builder_type", "builder_excluded"):
        return "Builders", {"builder_excluded": "excluded"}.get(c, c)
    if c in CONS_COLS:
        return "consolidated projects list", c
    if c in CONTACT_COLS:
        return "held leads / just new project leads / consolidated projects list", c
    if c in LEAD_EXTRA or c in ("jurisdiction", "builder_confidence", "builder_basis", "target_fit", "first_filed", "plan_filed_on", "plan_approved_on",
                                "builder_land_date", "elementix_url"):
        return "held leads / just new project leads", c
    if c in ("plat_review_on", "plat_recorded_on", "lots", "address", "county", "project", "builder"):
        return "Projects & land / lead tabs", "site_address on a lead tab" if c == "address" else c
    return "Projects & land", c


def schema():
    """The table's schema as data: one entry per column with its origin. Written to schemas/market_data.schema.json."""
    kind = lambda c: "date" if re.search(r"(_on|_date)$", c) and c not in ("also_on", "builder_land_date") else \
        "number" if c in ("lat", "lon", "acres", "lots", "homes_permitted", "homes_sold") else "text"
    return {"table": "data/market-data/market.csv", "key": "market_id",
            "note": "Keenan's workbook, cleaned: one record per project, land parcel or lead filing. Contacts and site outlines are never kept. "
                    "A date or number column can hold Keenan's own words on a lead filing (\"not yet\", \"unknown\"); they are kept as written.",
            "columns": [{"name": c, "from_tab": column_origin(c)[0], "keenan_column": column_origin(c)[1], "type": kind(c),
                         **({"allowed": ML.STAGES} if c == "stage" else {})} for c in COLS]}


def dictionary(home=HOME, out=None):
    """Write the Market Data dictionary from the schema, the stored table and Keenan's own Definitions tab."""
    import collections
    S = json.load(open(SCHEMA, encoding="utf-8"))
    rows, meta = _read(os.path.join(home, "market.csv")), json.load(open(os.path.join(home, "meta.json"), encoding="utf-8"))
    defs = {}
    for r in _read(os.path.join(home, "definitions.csv")):
        if r.get("a") and r.get("b") and re.match(r"[a-z0-9_]+$", r["a"]):
            defs.setdefault(r["a"], r["b"] + (" " + r["c"] if r.get("c") else ""))
    n = len(rows)
    fill = lambda c: sum(1 for r in rows if r.get(c))
    o = ["# Market Data table: data dictionary\n\n",
         f"Generated by `scripts/market_data.py --dictionary` from `schemas/market_data.schema.json`, `data/market-data/market.csv` and the lead data definitions: "
         f"**{n:,} records, {len(S['columns'])} columns**, key `market_id`.\n\n",
         f"Workbook copy `{meta.get('workbook_copy')}`, last edited {meta.get('workbook_last_edit')}. Rows per tab: "
         + "; ".join(f"{k} {v}" for k, v in meta.get("tab_rows", {}).items()) + ".\n\n",
         "Record types: " + "; ".join(f"{k} {v:,}" for k, v in collections.Counter(r["record_type"] for r in rows).most_common()) + ".\n\n"]
    by = collections.OrderedDict()
    for c in S["columns"]:
        by.setdefault(c["from_tab"], []).append(c)
    for tab, cs in by.items():
        o.append(f"## From: {tab} ({len(cs)} columns)\n\n| Column | Lead data column | What it means | Filled |\n|---|---|---|---|\n")
        for c in cs:
            what = defs.get(c["keenan_column"], "") if tab != "this table (derived)" else c["keenan_column"]
            o.append(f"| `{c['name']}` | {'' if tab == 'this table (derived)' else '`' + c['keenan_column'] + '`'} | {what.replace('|', '/')[:220]} | {fill(c['name']):,} |\n")
        o.append("\n")
    k = collections.Counter(r["stage"] or "(none)" for r in rows)
    o.append("## Stage values\n\n| Stage | Records |\n|---|---|\n" + "".join(f"| {s} | {k[s]:,} |\n" for s in ML.STAGES + ["(none)"] if k[s]) + "\n")
    out = out or os.path.join(ROOT, "research", "all-leads-design", "market-data-dictionary.md")
    import facts as F   # column notes come from schemas/ (unchanged); the document reads in the words in force
    open(out, "w", encoding="utf-8").write(F.plain_words("".join(o)))
    return out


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
        assert rows[0]["type"] == "Project (subdivided)" and "builders_metros" in rows[0]
        with open(os.path.join(t, "consolidated.csv"), "w", newline="") as f:   # one row joins Oak's record, one is on this list only
            csv.writer(f).writerows([["lead_id", "site_code", "builder", "project", "county", "stage", "loan_check", "contact_1_name", "plan_filed_on"],
                                     ["pi:9", "", "Zed", "Pine", "Wake", "Plan filed", "CLEAR", "Pat Doe", ""],
                                     ["", "", "Dallas Co", "Elm Park", "Dallas", "Plan filed", "", "", "2026-10-01"]])
        rows, meta = build("2026-12-18", t)
        assert meta["tab_rows"] == {"Projects & land": 3, "held leads": 1, "just new project leads": 2, "consolidated projects list": 2,
                                    "consolidated joined to a tab record": 1}, meta
        z9, dl = next(r for r in rows if r["market_id"] == "pi:9"), rows[-1]
        assert z9["loan_check"] == "CLEAR" and z9["on_consolidated"] == "yes" and z9["contact_1_name"] == "Pat Doe" and z9["contact_1_phones"] == ph
        assert dl["source_tab"] == "consolidated projects list" and dl["builder"] == "Dallas Co" and dl["stage"] == "Plan filed" and len(rows) == 6
        rows = rows[:5]
        z = next(r for r in rows if r["market_id"] == "pi:9")
        assert z["source_tab"] == "held leads + just new project leads" and z["lots"] == "" and z["metro"] == "Raleigh" and z["stage"] == "Plan filed"
        assert rows[0]["builder_type"] == "regional" and rows[4]["source_record"] == ""   # a phone in a non-contact column is still dropped
        ok += 1
        with open(os.path.join(t, "builders.csv"), "a", newline="") as f:
            csv.writer(f).writerow(["Lonely Homes", "local", "left out"])
        assert builders_without_projects(rows, list(csv.DictReader(open(os.path.join(t, "builders.csv")))), t) == 1 and [b["builder"] for b in _read(os.path.join(t, "builders-without-projects.csv"))] == ["Lonely Homes"]
        assert write(rows, meta, t, "t1") == 5 and write(rows, meta, t, "t2") == 0
        rows[0]["lots"] = "14"
        assert write(rows, meta, t, "t3") == 1 and _read(os.path.join(t, "changes.csv"))[-1]["old"] == "12"
        ok += 1
        cov = coverage(rows, [{"lead_id": "pi:9"}, {"lead_id": "pl:S-1|Acme", "site_code": "S-1", "builder": "Acme", "project": "Oak"},
                              {"lead_id": "cl:S-7|Nobody", "site_code": "S-7", "builder": "Nobody", "project": ""}])
        assert cov == {"pi:9": "pi:9", "pl:S-1|Acme": "S-1|Acme|Oak", "cl:S-7|Nobody": ""}, cov
        assert coverage(rows, [{"lead_id": "pl:land:12-elm|Acme", "builder": "Acme", "project": "12 Elm"}]) == {"pl:land:12-elm|Acme": "land:Wake:99|Acme"}
        ok += 1
    assert column_origin("builders_metros") == ("Builders", "metros") and column_origin("loan_lender")[0] == "consolidated projects list"
    assert column_origin("homes_sold") == ("Projects & land", "homes_sold") and column_origin("market_id")[0] == "this table (derived)"
    S = schema()
    assert [c["name"] for c in S["columns"]] == COLS and all(c["from_tab"] for c in S["columns"])
    ok += 1
    print(f"market_data --test: {ok} passed")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--dictionary", action="store_true", help="write the schema file and the data dictionary")
    ap.add_argument("--emit-sheet", action="store_true", help="write data/sheet-<date>/ (what the gate run reads) from the table's own copy")
    ap.add_argument("--force", action="store_true", help="with --emit-sheet: rewrite a folder that exists")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.emit_sheet:
        print("market_data --emit-sheet: " + os.path.relpath(emit_sheet(a.date, a.force), ROOT))
        return 0
    if a.dictionary:
        json.dump(schema(), open(SCHEMA, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("market_data --dictionary: schemas/market_data.schema.json, " + os.path.relpath(dictionary(), ROOT))
        return 0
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
    # Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process". An upload is records
    # added today; the next Data refresh runs the load chain for it (scripts/load_watch.py --due, data-refresh.md step 2)
    added = sum(1 for r in csv.DictReader(open(os.path.join(ROOT, "data", "market-data", "changes.csv"), encoding="utf-8"))
                if r.get("field") == "(record added)" and r.get("date") == (a.date or "")) if a.date else 0
    if added:
        print(f"LOAD {a.date}: {added} records added today. The next Data refresh gates them (load mode); "
              "to start it now, fire the Data refresh (reference/data-refresh-task.json) with \"Data refresh: upload " + a.date + "\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
