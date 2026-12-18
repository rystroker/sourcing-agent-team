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
COLS = ["lead_id", "source", "source_id", "builder", "builder_id", "project", "site_code", "market", "county", "address",
        "address_note", "lat", "lon", "lots", "stage", "stage_on_source", "filed", "furthest_gate", "status", "held_reason",
        "held_detail", "rep", "loan_check", "loan_source", "loan_checked_on", "loan_note", "elementix", "web", "hubspot_company_id"]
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


LOAN_VALUES = ["Clear", "Loan intel", "Unclear", "Loan in place", "No address", "No data", "No mortgage records", "Not run"]
HELD_REASON = {"entity_named": "No company named", "address": "No location on record", "timely": "Not timely",
               "homebuilder": "Homebuilder not confirmed", "project": "Not a qualifying project", "not_financed": "Loan in place",
               "theirs": "Builder does not own the land", "allocated": "Already with a rep"}
GROUP_RANK = ["held", "waiting", "needs", "ready", "pool", "with a rep before", "with a rep now"]   # later = further along


def loan_value(text):
    """One of LOAN_VALUES for the Not financed gate's wording (the board groups in CLAUDE.md; Ryan, 2026-12-18)."""
    s = (text or "").lower()
    if not s or "not run" in s or "not checked" in s or s.startswith("n/a"):
        return "Not run"
    if "no mortgage records" in s:
        return "No mortgage records"
    if "no address" in s:
        return "No address"
    if "loan intel" in s:
        return "Loan intel"
    if "unclear" in s or "unsure" in s:
        return "Unclear"
    if "drop" in s or "loan in place" in s:
        return "Loan in place"
    if "no data" in s or "no entity" in s:
        return "No data"
    if "clear" in s or "no site-tied loan" in s:
        return "Clear"
    return "Not run"


def held_why(lead, gate_row):
    """(reason code, the gate's own words) for a held lead; ("", "") when it is not held."""
    if lead["group"] != "held":
        return "", ""
    g = (gate_row or {}).get("gates", {})
    k = next((k for k, _ in GATES if g.get(k, {}).get("result") == "held"), "") or (lead.get("step") or "").split(":", 1)[-1].strip()
    return HELD_REASON.get(k, k.replace("_", " ").capitalize()), (g.get(k, {}) or {}).get("why", "")


def _progress(r):
    """How far a row got, for choosing between two rows on one site: its group, then the gate it reached."""
    names = [n for _, n in GATES]
    gate = (r.get("furthest_gate") or "").split(" · ")[0]
    return (GROUP_RANK.index(r["_group"]) if r["_group"] in GROUP_RANK else 0, names.index(gate) if gate in names else len(names))


def merge_same_site(rows):
    """One lead per site code + builder (Ryan, 2026-12-18, "go"): rows that share both are one lead. The row that got
    furthest is kept, blanks filled from the other; both source ids and sources are kept. Rows with no site code are never
    merged. Returns (rows, number of rows folded away)."""
    out, at, folded = [], {}, 0
    for r in rows:
        k = (r["site_code"], r["builder_id"] or r["builder"].lower()) if r["site_code"] and (r["builder_id"] or r["builder"]) else None
        if k is None or k not in at:
            if k is not None:
                at[k] = len(out)
            out.append(r)
            continue
        a, folded = out[at[k]], folded + 1
        win, lose = (r, a) if _progress(r) > _progress(a) else (a, r)
        m = dict(win)
        for c, v in lose.items():
            if not m.get(c):
                m[c] = v
        m["source_id"] = "; ".join(dict.fromkeys(a["source_id"].split("; ") + r["source_id"].split("; ")))
        m["source"] = " + ".join(dict.fromkeys(p for s in (a["source"], r["source"]) for p in s.split(" + ") if p))
        out[at[k]] = m
    return out, folded


def load_ids(home=None):
    """{source id: lead id} from ids.csv: the registry that gives each lead one id for good."""
    p = os.path.join(home or HOME, "ids.csv")
    return {r["source_id"]: r["lead_id"] for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def assign_ids(rows, ids):
    """Set lead_id on every row from the registry; a lead never seen gets the next number (never reused, never renumbered).
    Returns the registry including the new entries."""
    ids = dict(ids)
    n = max([int(v.split("-")[1]) for v in ids.values()] or [0])
    for r in rows:
        parts = [s for s in r["source_id"].split("; ") if s]
        have = sorted({ids[s] for s in parts if s in ids})
        if not have:
            n += 1
            have = [f"L-{n:06d}"]
        r["lead_id"] = have[0]
        for s in parts:
            ids.setdefault(s, have[0])
    return ids


def call_list_value(screened, p_financed, basis):
    """One of LOAN_VALUES for a Call List row's loan screen (loan_screened, p_financed, p_financed_basis)."""
    if screened == "yes":
        return "Loan in place" if p_financed >= 0.85 else "Loan intel" if "loans on" in (basis or "") else "Clear"
    return {"unsure": "Unclear", "no data": "No mortgage records", "no entity": "No data"}.get(screened, "Not run")


def call_list_screens(date):
    """The Call List's loan screens, newest run on or before date: ({(site code, builder): s}, {builder: s}) with
    s = {value, date, note, project}. The Call List screens a builder on its ranked project, so the first map is that
    project's own result and the second only says the builder was screened on another project."""
    by_site, by_builder = {}, {}
    for f in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "call-list.csv"))):
        d = f.split(os.sep)[-2]
        if d > date:
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            s, basis = (r.get("loan_screened") or "").strip(), (r.get("p_financed_basis") or "").strip()
            if s in ("", "no"):
                continue
            try:
                pf = float(r.get("p_financed") or 0)
            except ValueError:
                pf = 0.0
            v = call_list_value(s, pf, basis)
            rec = {"value": v, "date": d, "project": r.get("project", ""),
                   "note": f"Call List loan screen {d}: {s}" + (f"; p_financed {r.get('p_financed')}" if r.get("p_financed") else "") + (f"; {basis}" if basis else "")}
            b = (r.get("builder") or "").strip().lower()
            by_builder[b] = rec
            if r.get("site_code"):
                by_site[(r["site_code"], b)] = rec
    return by_site, by_builder


def loan_dates(date):
    """{lead source id or "site|builder": the date its loan check was run}, from the files the checks wrote."""
    out = {}
    fp = os.path.join(ROOT, "data", "verify", "facts.csv")
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp, encoding="utf-8")):
            if r.get("loan_result") and (r.get("gathered_on") or "") <= date:
                out[r["id"]] = r["gathered_on"]
    for f in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "decisions-loan.csv"))):
        d = f.split(os.sep)[-2]
        if d <= date:
            for r in csv.DictReader(open(f, encoding="utf-8")):
                if r.get("key"):
                    out[r["key"]] = d
    return out


def build(date, ids=None):
    """(rows, meta): the table for one date, from the files on disk. ids = the id registry (load_ids)."""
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
    LD = loan_dates(date)
    CS, CB = call_list_screens(date)
    rows = []
    for L in leads:
        x = table[L["row"]] if L["row"] is not None else {}
        g = G.get(L["id"])
        addr, note, lat, lon = location(g, sheet.get(x.get("site_code") or "\0"))
        loan = ((g or {}).get("gates", {}).get("not_financed", {}) or {}).get("why", "")
        reason, detail = held_why(L, g)
        lv = loan_value(loan)
        src = "Gate run" if lv != "Not run" else ""
        when = (LD.get(L["id"]) or LD.get(f"{x.get('site_code', '')}|{L['builder']}", "")) if src else ""
        if not src:   # no result in the gate run: the Call List's screen of this same project, else a note that the builder was screened elsewhere
            b = (L["builder"] or "").strip().lower()
            cs = CS.get((x.get("site_code", ""), b)) if x.get("site_code") else None
            if cs and cs["value"] != "Not run":
                lv, src, when, loan = cs["value"], "Call List", cs["date"], cs["note"]
            elif b in CB:
                loan = (loan + " · " if loan else "") + f"this project not screened; the builder was screened on another project ({CB[b]['project']}): {CB[b]['note']}"
        rows.append({"lead_id": "", "source": x.get("sources", ""), "source_id": L["id"], "_group": L["group"],
                     "held_reason": reason, "held_detail": detail, "loan_source": src, "loan_checked_on": when,
                     "loan_note": loan, "builder": L["builder"], "builder_id": L["builder_id"], "project": L["project"],
                     "site_code": x.get("site_code", ""), "market": (x.get("metro") or "").split(" / ")[0], "county": x.get("county", ""), "address": addr, "address_note": note, "lat": lat, "lon": lon,
                     "lots": x.get("lots", ""), "stage": stage_word(x.get("stage"), sheet.get(x.get("site_code") or "\0")),
                     "stage_on_source": x.get("stage", ""), "filed": x.get("filed", ""), "furthest_gate": furthest_gate(L, g),
                     "status": L["status"], "rep": L["rep"], "loan_check": lv,
                     "elementix": res["by_id"].get(L["id"], ""), "web": res["by_builder"].get(L["builder_id"], ""),
                     "hubspot_company_id": x.get("company_id", "")})
    for r in rows:
        for k, v in r.items():
            if k not in ("lead_id", "source_id", "project", "builder") and RV.PII.search(str(v)):   # no phone or email in git
                r[k] = ""
    for r in rows:   # a source's own words for "nothing here" are a blank in the table (the viewer says "not on record")
        for k in ("filed", "lots", "county", "address", "site_code", "market", "lat", "lon"):
            if str(r.get(k, "")).strip().lower() in ("not on record", "unknown", "n/a", "—", "-", "none"):
                r[k] = ""
    ledger_n = len(rows)
    rows, folded = merge_same_site(rows)
    reg = assign_ids(rows, load_ids() if ids is None else ids)
    for r in rows:
        r.pop("_group", None)
    as_of, rules = LV.stamp(date)
    return rows, {"date": date, "ledger_as_of": as_of, "rules_hash": rules, "leads": len(rows), "ledger_leads": ledger_n,
                  "merged_same_site": folded, "_ids": reg}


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
    reg = meta.pop("_ids", None)
    old = _read(lp)
    if old and "source_id" not in old[0] and reg:   # the table before leads had their own id: its lead_id was the source id
        old = [dict(r, source_id=r["lead_id"], source=r.get("sources", ""), lead_id=reg.get(r["lead_id"].split("; ")[0], r["lead_id"])) for r in old]
    ch = diff(old, rows, meta["date"], now)
    if reg is not None:   # the registry only grows: an id, once given, stays with its source ids
        had = load_ids(home)
        first = {r["source_id"]: r["first_seen"] for r in _read(os.path.join(home, "ids.csv"))}
        with open(os.path.join(home, "ids.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["lead_id", "source_id", "first_seen"])
            for s, i in sorted({**reg, **had}.items(), key=lambda kv: (kv[1], kv[0])):
                w.writerow([i, s, first.get(s, meta["date"])])
    with open(lp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n", extrasaction="ignore")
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
    """Problems: the stored table differs from a fresh build, an id repeats or is missing, a site + builder repeats, a
    loan value is off the list, or the count is not the ledger's less the same-site rows folded together."""
    rows, meta = build(date)
    stored, bad = _read(os.path.join(home, "leads.csv")), []
    if len({r["lead_id"] for r in stored}) != len(stored) or any(not re.match(r"L-\d{6}$", r["lead_id"]) for r in stored):
        bad.append("a lead id repeats or is missing in leads.csv")
    sb = [(r["site_code"], r["builder_id"] or r["builder"].lower()) for r in stored if r["site_code"] and (r["builder_id"] or r["builder"])]
    if len(set(sb)) != len(sb):
        bad.append("two leads share a site code + builder")
    if any(r["loan_check"] not in LOAN_VALUES for r in stored):
        bad.append("a loan_check value is not on the list")
    if len(stored) + meta["merged_same_site"] != meta["ledger_leads"]:
        bad.append(f"leads.csv has {len(stored)} leads + {meta['merged_same_site']} folded, the Project Ledger {meta['ledger_leads']}")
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
    assert [loan_value(s) for s in ("loan check CLEAR", "map area: loan check CLEAR", "loan screen: no site-tied loan", "LOAN INTEL: lot loan found",
                                    "UNCLEAR: a loan on or near the site", "loan screen: unsure", "loan check drop", "NO ADDRESS: no loan check possible",
                                    "loan screen: no data", "loan screen: no entity", "no mortgage records (Wake County)", "loan screen not run (held)",
                                    "loan check not checked", "")] == ["Clear", "Clear", "Clear", "Loan intel", "Unclear", "Unclear", "Loan in place", "No address", "No data",
                                                                     "No data", "No mortgage records", "Not run", "Not run", "Not run"]
    ok += 1
    assert held_why({"group": "held", "step": "held: timely"}, {"gates": {"timely": {"result": "held", "why": "past the window"}}}) == ("Not timely", "past the window")
    assert held_why({"group": "pool", "step": "Pool"}, {}) == ("", "") and held_why({"group": "held", "step": "held: allocated"}, None) == ("Already with a rep", "")
    ok += 1
    R = lambda sid, site, grp, gate, **k: dict({"source_id": sid, "source": k.pop("src", "Radar"), "site_code": site, "builder_id": "B1", "builder": "Acme",
                                               "_group": grp, "furthest_gate": gate, "lots": "", "lead_id": ""}, **k)
    m, n = merge_same_site([R("pi:1", "S-1", "held", "Project · held"), R("cl:S-1|Acme", "S-1", "held", "Timely · held", src="Call List", lots="12"),
                            R("pi:2", "", "held", "Timely · held"), R("pi:3", "", "held", "Timely · held")])
    assert n == 1 and len(m) == 3 and m[0]["source_id"] == "pi:1; cl:S-1|Acme" and m[0]["source"] == "Radar + Call List"
    assert m[0]["furthest_gate"] == "Project · held" and m[0]["lots"] == "12"   # the row that got furthest wins; blanks filled
    ids = assign_ids(m, {"cl:S-1|Acme": "L-000007"})
    assert [r["lead_id"] for r in m] == ["L-000007", "L-000008", "L-000009"] and ids["pi:1"] == "L-000007"
    again = assign_ids([R("pi:3", "", "held", "x"), R("pi:9", "", "held", "x")], ids)   # an id stays; a new lead takes the next number
    assert again["pi:3"] == "L-000009" and again["pi:9"] == "L-000010"
    ok += 1
    assert [call_list_value(*a) for a in (("yes", 0.09, "prior 0.3 for plat"), ("yes", 0.9, "site-tied loan"), ("yes", 0.3, "per-lot loans on 2 of 9 lots"),
                                          ("unsure", 0.6, ""), ("no data", 0.5, ""), ("no entity", 0.5, ""), ("no", 0.5, ""), ("", 0.5, ""))] == \
        ["Clear", "Loan in place", "Loan intel", "Unclear", "No mortgage records", "No data", "Not run", "Not run"]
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
