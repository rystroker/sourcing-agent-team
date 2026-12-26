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
COLS = ["lead_id", "source", "source_id", "market_id", "builder", "builder_id", "project", "site_code", "market", "county", "address",
        "address_note", "lat", "lon", "lots", "stage", "stage_on_source", "market_stage", "filed", "furthest_gate", "status", "held_reason",
        "held_detail", "rep", "loan_check", "loan_source", "loan_checked_on", "loan_note", "elementix", "web", "hubspot_company_id",
        "contact_1_name", "contact_1_title", "contact_1_phones", "contact_1_emails",
        "contact_2_name", "contact_2_title", "contact_2_phones", "contact_2_emails"]
CONTACT_COLS = COLS[-8:]   # Keenan's contacts for the lead, from its Market Data record (Ryan, 2026-12-18: kept in the repo)
CHANGE_COLS = ["recorded_at", "date", "lead_id", "field", "old", "new", "by", "cause"]
# Master Leads foundation (Ryan, 2026-12-23: "C but start right now"; research/bpp-agent/master-leads-columns.md). Behind
# rules fixes.master_leads_foundation: while it is off the table, its schema and its change log are exactly as before.
FOUNDATION_COLS = ["timing_step", "timing_step_on", "timing_basis", "need_on", "kind", "flags", "hubspot_contact_id",
                   "contact_quality", "homes_permitted", "homes_sold", "loan_record_id"]
FOUNDATION_CHANGE_COLS = ["writer", "rules"]
LOAN_COLS = ["loan_record_id", "subject", "checked_on", "source", "result", "kind", "still_open", "lots_financed", "lender",
             "confidence", "note"]


def foundation_on(root=None):
    try:
        R_ = json.load(open(os.path.join(root or ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return bool(((R_.get("fixes") or {}).get("master_leads_foundation") or {}).get("on"))


def active_cols(on=None):
    return COLS + FOUNDATION_COLS if (foundation_on() if on is None else on) else COLS


def owners(schema=None):
    """{column: its one writer} from schemas/master_leads.schema.json (the column-ownership map)."""
    S = schema or json.load(open(SCHEMA, encoding="utf-8"))
    return {c["name"]: c.get("owner", "") for c in S["columns"]}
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
        m["_primary"] = win.get("_primary") or win["source_id"]   # the row that was kept: its filing is the lead's market record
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


# Market columns: what the project is. Owned by the Market Data table (data/market-data/market.csv); everything else on a
# lead (is it a lead, where it stands, what we learned) is owned by the Lead Ledger, the gate run, HubSpot and the research
# files. Master Leads column -> Market Data column.
# Ryan, 2026-12-18 ("a"): the plain facts come from Market Data; Stage and Site code stay ours (our own reading and our own
# codes), with Keenan's stage beside ours as market_stage.
MARKET_COLS = {"project": "project", "market": "metro", "county": "county", "address": "address", "lat": "lat", "lon": "lon",
               "lots": "lots", "filed": "stage_date"}
ROUTES = ("signal-explorer", "market-data")


def route_setting(home=None):
    """Where the market columns are read from: data/master-leads/settings.json {"market_columns_from": ...}. One setting
    switches the table between the earlier route (the Signal Explorer file) and the Market Data table."""
    p = os.path.join(home or HOME, "settings.json")
    v = json.load(open(p, encoding="utf-8")).get("market_columns_from") if os.path.exists(p) else None
    return v if v in ROUTES else "signal-explorer"


def link_market(rows, market, stored, date):
    """Each lead's Market Data record: ({lead_id: {market_id, linked_on, how}}, [exceptions]). A link already stored is
    kept while its record still exists, so a lead is matched once, not by name on every build. A lead with no record, or
    whose name fits several parcels, is listed as an exception with the reason."""
    import market_data as MD
    M = {r["market_id"]: r for r in market}
    by_bp = {}
    for r in market:
        by_bp.setdefault((r["builder"].lower(), MD.slug(r["project"])), []).append(r)
    found = MD.coverage(market, rows)
    links, exc = {}, []
    for r in rows:
        i, old = r["lead_id"], stored.get(r["lead_id"])
        if old and old["market_id"] in M:
            links[i] = old
            if old.get("how", "").startswith("newest of"):
                exc.append({"lead_id": i, "source_id": r["source_id"], "builder": r["builder"], "project": r["project"],
                            "kind": "several parcels share this name", "detail": old["how"] + ": " + old["market_id"]})
            continue
        m, how = found.get(i, ""), "matched by id or site + builder"
        parts = [s for s in r["source_id"].split("; ") if s]
        if len(parts) > 1:   # two source rows folded into one lead: the record of the row that was kept (the filing that makes it a lead)
            first = [s for s in (r.get("_primary") or "").split("; ") if s] + parts
            c = [x for x in (MD.coverage(market, [dict(r, source_id=s)]).get(i, "") for s in dict.fromkeys(first)) if x]
            if c:
                m = c[0]
        if not m:
            c = by_bp.get(((r["builder"] or "").strip().lower(), MD.slug(r["project"])), [])
            if len(c) > 1:   # several land parcels under one name: the newest deed stands for the lead; all are named
                c = sorted(c, key=lambda x: (x["stage_date"], x["market_id"]), reverse=True)
                m, how = c[0]["market_id"], f"newest of {len(c)} parcels with this name"
                exc.append({"lead_id": i, "source_id": r["source_id"], "builder": r["builder"], "project": r["project"],
                            "kind": "several parcels share this name", "detail": how + ": " + "; ".join(x["market_id"] for x in c)})
        if m:
            links[i] = {"market_id": m, "linked_on": date, "how": how}
        else:
            exc.append({"lead_id": i, "source_id": r["source_id"], "builder": r["builder"], "project": r["project"],
                        "kind": "not in Market Data", "detail": "no record by id, site + builder, or builder + project name"})
    return links, exc


def apply_market(rows, links, market):
    """Set each linked lead's market columns from its Market Data record: the record's value when it has one, else the
    value we already hold (a lot count or location our own research found is never lost). market_stage = Keenan's stage."""
    M = {r["market_id"]: r for r in market}
    for r in rows:
        m = M.get((links.get(r["lead_id"]) or {}).get("market_id", "")) or {}
        for k, mk in MARKET_COLS.items():
            v = m.get(mk, "")
            if k == "filed" and not re.match(r"\d{4}-\d{2}(-\d{2})?$", v):   # Keenan sometimes writes words here ("Land purchase 2/26"): not a date
                v = ""
            if k in ("lots", "lat", "lon") and not re.match(r"-?\d+(\.\d+)?$", v):
                v = ""
            r[k] = v or r.get(k, "")
        r["market_stage"] = m.get("stage", "")
    return rows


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


def build(date, ids=None, route=None, home=None):
    """(rows, meta): the table for one date, from the files on disk. ids = the id registry (load_ids); route = where the
    market columns come from (route_setting when not given)."""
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
    meta = {"date": date, "ledger_as_of": as_of, "rules_hash": rules, "leads": len(rows), "ledger_leads": ledger_n,
            "merged_same_site": folded, "_ids": reg}
    import market_data as MD
    mm = os.path.join(MD.HOME, "meta.json")
    market = MD._read(os.path.join(MD.HOME, "market.csv"))
    route = route or route_setting(home)
    if market:   # the link to the Market Data table, stored once per lead
        lp = os.path.join(home or HOME, "market-links.csv")
        stored = {r["lead_id"]: r for r in _read(lp)}
        links, exc = link_market(rows, market, stored, date)
        mmeta = json.load(open(mm, encoding="utf-8")) if os.path.exists(mm) else {}
        for r in rows:
            r["market_id"] = (links.get(r["lead_id"]) or {}).get("market_id", "")
        meta.update(_links=links, _exceptions=exc, market_built_at=mmeta.get("built_at", ""), market_workbook_edit=mmeta.get("workbook_last_edit", ""))
        if route == "market-data":
            import pull_workbook as PW
            newest = PW.load(date)[1].get("workbook_last_edit", "")
            if newest and newest != mmeta.get("workbook_last_edit"):   # never build on a Market Data table older than the workbook copy
                raise SystemExit(f"master_leads: the Market Data table was built from the workbook as of {mmeta.get('workbook_last_edit')}, "
                                 f"the stored copy is as of {newest}: run scripts/market_data.py --date {date} first")
            apply_market(rows, links, market)
    elif route == "market-data":
        raise SystemExit("master_leads: market_columns_from is market-data but data/market-data/market.csv is missing")
    else:
        for r in rows:
            r["market_id"] = ""
    M = {r["market_id"]: r for r in market}
    for r in rows:
        r.pop("_primary", None)
    for r in rows:   # Keenan's stage beside ours, and his contacts, whichever route the plain facts take
        m = M.get(r.get("market_id", "")) or {}
        r["market_stage"] = m.get("stage", "")
        for k in CONTACT_COLS:
            r[k] = m.get(k, "")
    meta["market_columns_from"] = route
    if foundation_on():
        fill_foundation(rows, G, M, loan_records(date))
    return rows, meta


def _first(sid, G):
    for i in (sid or "").split("; "):
        if i in G:
            return G[i]
    return None


CONTACT_WORD = {"a HubSpot contact": "HubSpot contact", "a phone on file": "phone on file (lead upload)",
                "a deliverable email on file": "email on file (lead upload)", "found by the paid lookup (Elementix)": "paid lookup found one"}


def fill_foundation(rows, G, M, records):
    """The foundation columns, copied from their one writer's output (never computed here): the gate run's timing record
    and flags (gates.py), the contact check's result, Keenan's Market Data facts, the latest loan-check record."""
    latest = {}
    for r in records:
        if r["subject"] not in latest or (r["checked_on"], r["loan_record_id"]) > (latest[r["subject"]]["checked_on"], latest[r["subject"]]["loan_record_id"]):
            latest[r["subject"]] = r
    for r in rows:
        g = _first(r.get("source_id", ""), G) or {}
        t = g.get("timing") or {}
        r["timing_step"], r["timing_step_on"] = t.get("label", ""), t.get("date", "")
        r["timing_basis"] = ("est." if "est" in (t.get("label") or "").lower() else "recorded") if t.get("date") else ""
        r["need_on"], r["kind"] = t.get("need_on", ""), t.get("kind", "")
        G_ = g.get("gates") or {}
        r["flags"] = " | ".join(f"{k}: {(v.get('why') or '')[:80]}" for k, v in G_.items()
                                if v.get("result") == "flag" or str(v.get("why", "")).startswith("FLAG"))
        cw = ((G_.get("contact_on_file") or {}).get("why") or "")
        r["contact_quality"] = CONTACT_WORD.get(cw, "none on file" if cw.startswith("none on file") else ("every email flagged" if cw == "every email flagged" else ""))
        r["hubspot_contact_id"] = ""   # written by the release (processing) read-back once it records contact ids per Lead
        m = M.get(r.get("market_id", "")) or {}
        r["homes_permitted"], r["homes_sold"] = m.get("homes_permitted", ""), m.get("homes_sold", "")
        keys = [i for i in (r.get("source_id") or "").split("; ") if i]
        if r.get("site_code"):
            keys.append(f"{r['site_code']}|{r.get('builder', '')}")
        hit = [latest[k] for k in keys if k in latest]
        r["loan_record_id"] = max(hit, key=lambda x: (x["checked_on"], x["loan_record_id"]))["loan_record_id"] if hit else ""


def loan_records(date, root=None):
    """Every loan check on record up to date, one row per check (append-only table data/master-leads/loan-checks.csv):
    Radar leads from runs/*/lead-loan-checks-*.csv, board rows from runs/*/decisions-loan.csv (a row carried from an
    earlier day is the same check, dated the first day it appears). D-032 use (c): kept to learn loan timing."""
    import hashlib
    root = root or ROOT
    seen, out = set(), []
    def add(subject, d, src, result, kind="", still="", lots="", lender="", conf="", note=""):
        body = "|".join([subject, result, kind, still, lots, lender, note[:200]])
        rid = "LC-" + hashlib.sha1(body.encode()).hexdigest()[:10]
        if rid in seen:
            return
        seen.add(rid)
        out.append({"loan_record_id": rid, "subject": subject, "checked_on": d, "source": src, "result": result, "kind": kind,
                    "still_open": still, "lots_financed": lots, "lender": lender, "confidence": conf, "note": note[:200]})
    files = sorted(glob.glob(os.path.join(root, "runs", "*", "lead-loan-checks-*.csv")) + glob.glob(os.path.join(root, "runs", "*", "decisions-loan.csv")),
                   key=lambda f: (f.split(os.sep)[-2], f))
    for f in files:
        d = f.split(os.sep)[-2]
        if d > date:
            continue
        rel = os.path.relpath(f, root)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if os.path.basename(f) == "decisions-loan.csv":
                if r.get("key"):
                    add(r["key"], d, rel, (r.get("status_code") or r.get("decision") or "").strip(), (r.get("loan_kind") or "").strip(),
                        (r.get("still_open") or "").strip(), (r.get("lots_financed") or "").strip(), "", (r.get("confidence") or "").strip(),
                        (r.get("reason") or "").strip())
            elif r.get("id"):
                add(r["id"], (r.get("checked_on") or d)[:10], rel, (r.get("result") or "").strip(), lender=(r.get("lender") or "").strip(),
                    note=(r.get("note") or "").strip())
    return out


CAUSES = ("source changed", "table rebuilt", "column added")


def diff(old, new, date, now, cols=None, key="lead_id", by="master_leads.py", label="lead", cause="", owner=None, rules=""):
    """Change rows between two tables (lists of dicts keyed by `key`). cause says why the rows differ: the source changed,
    or the table was rebuilt from the same source by changed code or rules. A column new to the table is one row
    ("column added"), not one per record."""
    cols = cols or COLS
    O, N = {r[key]: r for r in old}, {r[key]: r for r in new}
    out = []
    mk = lambda i, f, a, b, c=None: dict({"recorded_at": now, "date": date, key: i, "field": f, "old": a, "new": b, "by": by,
                                          "cause": cause if c is None else c},
                                         **({"writer": owner.get(f, by), "rules": rules} if owner is not None else {}))
    fresh = [f for f in cols[1:] if old and f not in old[0]]
    for f in fresh:
        out.append(mk("*", f, "", f"(column added; filled on {sum(1 for r in new if r.get(f))} of {len(new)})", "column added"))
    for i, r in N.items():
        if i not in O:
            out.append(mk(i, f"({label} added)", "", f"{r.get('builder', '')} | {r.get('project', '')}"))
            continue
        for f in cols[1:]:
            if f in fresh:
                continue
            a, b = O[i].get(f, "") or "", r.get(f, "") or ""
            if a != b:
                out.append(mk(i, f, a, b))
    for i, r in O.items():
        if i not in N:
            out.append(mk(i, f"({label} removed)", f"{r.get('builder', '')} | {r.get('project', '')}", ""))
    return out


def append_changes(path, change_cols, rows):
    """Append to an audit log. A log written before rows carried a cause gets the column added (blank) once; no row is changed."""
    have = _read(path)
    if have and set(change_cols) - set(have[0]):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, change_cols, lineterminator="\n", restval="")
            w.writeheader()
            w.writerows(have)
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, change_cols, lineterminator="\n", restval="")
        if new:
            w.writeheader()
        w.writerows(rows)


def cause_of(home, stamp):
    """"source changed" when this build read a different source state than the stored one did, else "table rebuilt"."""
    p = os.path.join(home, "meta.json")
    prev = json.load(open(p, encoding="utf-8")).get("source_stamp") if os.path.exists(p) else None
    return "source changed" if prev != stamp else "table rebuilt"


def _read(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def write(rows, meta, home=HOME, now=None):
    """Write leads.csv and meta.json; append the differences to changes.csv. Returns the number of change rows."""
    os.makedirs(home, exist_ok=True)
    lp, cp = os.path.join(home, "leads.csv"), os.path.join(home, "changes.csv")
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg = meta.pop("_ids", None)
    links, exc = meta.pop("_links", None), meta.pop("_exceptions", None)
    if links is not None:
        with open(os.path.join(home, "market-links.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["lead_id", "market_id", "linked_on", "how"])
            for i in sorted(links):
                w.writerow([i, links[i]["market_id"], links[i].get("linked_on", ""), links[i].get("how", "")])
        with open(os.path.join(home, "exceptions.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["lead_id", "source_id", "builder", "project", "kind", "detail"], lineterminator="\n")
            w.writeheader()
            w.writerows(exc)
        meta["market_exceptions"] = len(exc)
    old = _read(lp)
    if old and "source_id" not in old[0] and reg:   # the table before leads had their own id: its lead_id was the source id
        old = [dict(r, source_id=r["lead_id"], source=r.get("sources", ""), lead_id=reg.get(r["lead_id"].split("; ")[0], r["lead_id"])) for r in old]
    meta["source_stamp"] = "|".join(str(meta.get(k, "")) for k in ("ledger_as_of", "rules_hash", "market_built_at"))
    on = foundation_on()
    cols = active_cols(on)
    ch = diff(old, rows, meta["date"], now, cols=cols, cause=cause_of(home, meta["source_stamp"]),
              owner=owners() if on else None, rules=meta.get("rules_hash", ""))
    if on:   # the loan-check table only grows: a check, once recorded, is never edited or removed
        lp_ = os.path.join(home, "loan-checks.csv")
        have = {r["loan_record_id"] for r in _read(lp_)}
        fresh = [r for r in loan_records(meta["date"]) if r["loan_record_id"] not in have]
        newf = not os.path.exists(lp_)
        with open(lp_, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, LOAN_COLS, lineterminator="\n")
            if newf:
                w.writeheader()
            w.writerows(fresh)
        meta["loan_checks_added"] = len(fresh)
    if reg is not None:   # the registry only grows: an id, once given, stays with its source ids
        had = load_ids(home)
        first = {r["source_id"]: r["first_seen"] for r in _read(os.path.join(home, "ids.csv"))}
        with open(os.path.join(home, "ids.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["lead_id", "source_id", "first_seen"])
            for s, i in sorted({**reg, **had}.items(), key=lambda kv: (kv[1], kv[0])):
                w.writerow([i, s, first.get(s, meta["date"])])
    with open(lp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    append_changes(cp, CHANGE_COLS + (FOUNDATION_CHANGE_COLS if on else []), ch)
    json.dump(dict(meta, built_at=now, changes=len(ch)), open(os.path.join(home, "meta.json"), "w", encoding="utf-8"), indent=1)
    return len(ch)


def check(date, home=HOME):
    """Problems: the stored table differs from a fresh build, an id repeats or is missing, a site + builder repeats, a
    loan value is off the list, or the count is not the ledger's less the same-site rows folded together."""
    rows, meta = build(date)
    stored, bad = _read(os.path.join(home, "leads.csv")), []
    known = {(e["lead_id"], e["kind"]) for e in _read(os.path.join(home, "exceptions.csv"))}
    fresh = [e for e in meta.get("_exceptions") or [] if (e["lead_id"], e["kind"]) not in known]
    if fresh:   # a lead with no Market Data record that nobody has seen yet
        bad.append(f"{len(fresh)} new lead(s) with no clean Market Data record (e.g. {fresh[0]['lead_id']} {fresh[0]['builder']}: {fresh[0]['kind']}); run master_leads.py to list them")
    if meta.get("_links") is not None and any(not r.get("market_id") for r in stored) and len([r for r in stored if not r.get("market_id")]) != sum(1 for e in _read(os.path.join(home, "exceptions.csv")) if e["kind"].startswith("not on")):
        bad.append("a lead has no market_id and is not on the exceptions list")
    if len({r["lead_id"] for r in stored}) != len(stored) or any(not re.match(r"L-\d{6}$", r["lead_id"]) for r in stored):
        bad.append("a lead id repeats or is missing in leads.csv")
    sb = [(r["site_code"], r["builder_id"] or r["builder"].lower()) for r in stored if r["site_code"] and (r["builder_id"] or r["builder"])]
    if len(set(sb)) != len(sb):
        bad.append("two leads share a site code + builder")
    bad += schema_problems(stored)
    if len(stored) + meta["merged_same_site"] != meta["ledger_leads"]:
        bad.append(f"leads.csv has {len(stored)} leads + {meta['merged_same_site']} folded, the Project Ledger {meta['ledger_leads']}")
    n = len([c for c in diff(stored, rows, date, "", cols=active_cols())])
    if foundation_on():
        bad += ownership_problems(home)
    if n:
        bad.append(f"leads.csv is behind the files it is built from: {n} differences (run master_leads.py --date {date})")
    return bad


SCHEMA = os.path.join(ROOT, "schemas", "master_leads.schema.json")


def ownership_problems(home=HOME, schema=None):
    """The column-ownership map (Ryan, 2026-12-23: "add all 6 to the design"): every column has one writer, every change
    row that names a writer names that column's owner, and the change log and loan-check table only grow (compared with
    the committed copies)."""
    import subprocess
    O, bad = owners(schema), []
    for r in _read(os.path.join(home, "changes.csv")):
        w, f = (r.get("writer") or "").strip(), r.get("field", "")
        if w and f in O and w != O[f]:
            bad.append(f"changes.csv: {f} written by {w!r}, its owner is {O[f]!r}")
            break
    for name in ("changes.csv", "loan-checks.csv"):
        p = os.path.join(home, name)
        rel = os.path.relpath(p, ROOT)
        old = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, text=True)
        if old.returncode == 0 and os.path.exists(p):
            cur = open(p, encoding="utf-8").read()
            o = old.stdout
            # a header that gained columns is allowed (rows below it unchanged); otherwise the old file must be a prefix
            ob, cb = o.split("\n", 1)[1] if "\n" in o else "", cur.split("\n", 1)[1] if "\n" in cur else ""
            if not cur.startswith(o) and not cb.startswith(_strip_cols(ob, o, cur)):
                bad.append(f"{name}: a committed row was changed or removed (append-only)")
    return bad


def _strip_cols(old_body, old, cur):
    """The committed rows as they read once new columns were appended to the header (blank values added at the end)."""
    oh, ch = old.split("\n", 1)[0].split(","), cur.split("\n", 1)[0].split(",")
    extra = len(ch) - len(oh)
    if extra <= 0 or ch[:len(oh)] != oh:
        return old_body
    return "".join(l + "," * extra + "\n" for l in old_body.splitlines())


def schema_problems(rows, schema=None):
    """Problems against schemas/master_leads.schema.json: a column the schema lacks or the table lacks, a value off a
    column's list, a date or number that is not one."""
    S = schema or json.load(open(SCHEMA, encoding="utf-8"))
    on = foundation_on()
    cols_ = [c for c in S["columns"] if on or not c.get("foundation")]
    names, want = [c["name"] for c in cols_], active_cols(on)
    bad = []
    if names != want:
        bad.append("schema columns differ from the table's: " + ", ".join(sorted(set(names) ^ set(want)) or ["order"]))
    for c in cols_:
        vals = [r.get(c["name"], "") for r in rows if r.get(c["name"], "") != ""]
        if not c.get("owner"):
            bad.append(f"{c['name']}: no owner")
        if c.get("allowed"):
            off = sorted({v for v in vals if v not in c["allowed"]})
            if off:
                bad.append(f"{c['name']}: value not on the list: {off[0]!r}" + (f" (+{len(off) - 1} more)" if len(off) > 1 else ""))
        if c["type"] == "date":
            off = [v for v in vals if not re.match(r"\d{4}-\d{2}(-\d{2})?$", v)]
            if off:
                bad.append(f"{c['name']}: {len(off)} values are not dates (e.g. {off[0]!r})")
        if c["type"] == "number":
            off = [v for v in vals if not re.match(r"-?\d+(\.\d+)?$", v)]
            if off:
                bad.append(f"{c['name']}: {len(off)} values are not numbers (e.g. {off[0]!r})")
    return bad


def dictionary(home=HOME, out=None):
    """Write the data dictionary from the schema and the stored table: per column its owner, source, fill count and options."""
    import collections
    S = json.load(open(SCHEMA, encoding="utf-8"))
    rows = _read(os.path.join(home, "leads.csv"))
    meta = json.load(open(os.path.join(home, "meta.json"), encoding="utf-8"))
    n = len(rows)
    L = lambda i: (chr(65 + i) if i < 26 else "A" + chr(65 + i - 26))
    o = ["# Master Leads table: data dictionary\n\n",
         f"Generated by `scripts/master_leads.py --dictionary` from `schemas/master_leads.schema.json` and `data/master-leads/leads.csv`: "
         f"**{n} leads, {len(S['columns'])} columns**, key `lead_id`. Blank = not on record / not run.\n\n",
         f"Ledger as of {meta.get('ledger_as_of')} · rules {meta.get('rules_hash')} · market columns from {meta.get('market_columns_from')} "
         f"(lead data as of {meta.get('market_workbook_edit')}) · {meta.get('ledger_leads')} ledger rows, {meta.get('merged_same_site')} folded.\n\n",
         "| Col | Column | Owner | Filled |\n|---|---|---|---|\n"]
    fill = lambda c: sum(1 for r in rows if r.get(c))
    for i, c in enumerate(S["columns"]):
        o.append(f"| {L(i)} | {c['label']} (`{c['name']}`) | {c['owner']} | {fill(c['name'])} |\n")
    o.append("\n---\n\n")
    for i, c in enumerate(S["columns"]):
        k = collections.Counter(r.get(c["name"], "") or "(blank)" for r in rows)
        o.append(f"## {L(i)}. {c['label']} (`{c['name']}`)\n**Owner:** {c['owner']}\n\n**Source:** {c['source']}\n\n**Filled:** {fill(c['name'])} of {n}\n\n")
        if re.search(r"_(phones|emails)$", c["name"]):
            o.append("Values are in the table, not shown in this document.\n\n")
        elif c.get("allowed") or len(k) <= 20:
            order = (c.get("allowed") or []) + [v for v, _ in k.most_common() if v not in (c.get("allowed") or [])]
            o.append("| Option | Leads |\n|---|---|\n" + "".join(f"| {v} | {k[v]} |\n" for v in order if k[v]) + "\n")
        else:
            if re.search(r"_(phones|emails)$", c["name"]):
                o.append("Values are in the table, not shown in this document.\n\n")
            else:
                ex = next((r[c["name"]] for r in rows if r.get(c["name"])), "")
                o.append(f"**Example:** `{ex[:110]}`\n\n")
    out = out or os.path.join(ROOT, "research", "all-leads-design", "data-dictionary.md")
    import facts as F   # schema labels and sources keep their wording in schemas/; the document reads in the words in force
    open(out, "w", encoding="utf-8").write(F.plain_words("".join(o)))
    return out


def shadow(date, home=HOME):
    """The differences the switch to the Market Data table would make: one row per lead and market column whose value
    changes. Writes shadow-diff.csv; changes nothing else. Returns (rows, counts by column)."""
    cur, _ = build(date, route="signal-explorer", home=home)
    new, _ = build(date, route="market-data", home=home)
    N = {r["lead_id"]: r for r in new}
    out = []
    for r in cur:
        n = N[r["lead_id"]]
        for k in MARKET_COLS:
            a, b = r.get(k, "") or "", n.get(k, "") or ""
            if a != b:
                kind = "gains a value" if not a else "loses its value" if not b else "same when case and spaces are ignored" if re.sub(r"\W+", "", a).lower() == re.sub(r"\W+", "", b).lower() else "changes"
                out.append({"lead_id": r["lead_id"], "builder": r["builder"], "project": r["project"], "status": r["status"], "market_id": n.get("market_id", ""),
                            "column": k, "now": a, "from_market_data": b, "kind": kind})
    with open(os.path.join(home, "shadow-diff.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["lead_id", "builder", "project", "status", "market_id", "column", "now", "from_market_data", "kind"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    return out, len(cur)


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
    assert location(G("no location on record (no street address or lat/long; returns when a lead upload carries one)"), {}) == ("", "", "", "")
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
    assert [(c["lead_id"], c["field"], c["old"], c["new"]) for c in d if c["cause"] != "column added"] == [("x1", "lots", "10", "12"), ("x3", "(lead added)", "", "Cato | Ash"), ("x2", "(lead removed)", "Zed | Pine", "")], d
    ok += 1
    d2 = diff([{"lead_id": "x1", "builder": "Acme"}], [{"lead_id": "x1", "builder": "Acme", "lots": "9"}], "d", "t", cols=["lead_id", "builder", "lots"], cause="table rebuilt")
    assert [(c["lead_id"], c["field"], c["cause"]) for c in d2] == [("*", "lots", "column added")] and "1 of 1" in d2[0]["new"], d2   # one row, not one per lead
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
    mk = [{"market_id": "S-1|Acme|Oak", "record_type": "Project", "project": "Oak Hill", "metro": "Raleigh", "county": "Wake", "address": "", "lat": "35.1", "lon": "-78.6",
           "lots": "40", "stage": "Building", "stage_date": "2026-03-01", "builder": "Acme", "site_code": "S-1"}]
    rows = [{"lead_id": "L-000001", "project": "OAK HILL", "market": "Raleigh", "county": "", "address": "12 Oak St", "lat": "", "lon": "", "lots": "38", "filed": "",
             "stage": "Plat recorded", "site_code": "NL-1"},
            {"lead_id": "L-000002", "project": "Pine", "market": "", "county": "", "address": "", "lat": "", "lon": "", "lots": "7", "filed": "", "stage": "Plan filed", "site_code": ""}]
    apply_market(rows, {"L-000001": {"market_id": "S-1|Acme|Oak"}}, mk)
    a, b = rows
    assert (a["project"], a["county"], a["lots"], a["filed"], a["lat"]) == ("Oak Hill", "Wake", "40", "2026-03-01", "35.1")   # Market Data's value where it has one
    assert a["address"] == "12 Oak St" and a["stage"] == "Plat recorded" and a["site_code"] == "NL-1" and a["market_stage"] == "Building"   # ours kept; Keenan's stage beside it
    assert b["lots"] == "7" and b["project"] == "Pine" and b["market_stage"] == ""   # no record: nothing lost, nothing invented
    ok += 1
    S = {"columns": [{"name": c, "label": c, "owner": "x", "source": "", "type": "date" if c == "filed" else "text",
                      **({"allowed": LOAN_VALUES} if c == "loan_check" else {})} for c in COLS]}
    assert schema_problems([{"lead_id": "L-000001", "filed": "2026-03-01", "loan_check": "Clear"}], S) == []
    sp = schema_problems([{"lead_id": "L-000001", "filed": "next spring", "loan_check": "fine"}], dict(S, columns=S["columns"][:-1]))
    assert any("schema columns differ" in m for m in sp) and any("not dates" in m for m in sp) and any("not on the list" in m for m in sp), sp
    assert schema_problems(_read(os.path.join(HOME, "leads.csv"))[:0]) == [], "the schema file and COLS agree"
    ok += 1
    print(f"master_leads --test: {ok} passed")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--shadow", action="store_true", help="list what the switch to the Market Data table would change; write nothing else")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--dictionary", action="store_true", help="write the data dictionary from the schema and the stored table")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.dictionary:
        print("master_leads --dictionary: " + os.path.relpath(dictionary(), ROOT))
        return 0
    if a.shadow:
        import collections
        out, n = shadow(a.date)
        c = collections.Counter((x["column"], x["kind"]) for x in out)
        print(f"master_leads --shadow {a.date}: {len({x['lead_id'] for x in out})} of {n} leads would change in at least one market column -> data/master-leads/shadow-diff.csv")
        for (k, kind), v in sorted(c.items()):
            print(f"  {k}: {kind} {v}")
        return 0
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
