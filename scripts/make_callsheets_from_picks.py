#!/usr/bin/env python3 -I
"""Rebuild Ben's and Mike's call sheets from the approved allocation (Ryan's email "First Focus list for Nov 30th",
2026-11-30 21:07 UTC). Cards come from the allocation board (runs/2026-11-30/launch/allocation.html, Keenan's 30 Nov
sheet), in the order the email lists them. Split-test arm per rules/prioritization.json hand_growth: "alternating Loop /
Control by entry order per rep" (entry order = the email's order; first = Loop). Writes runs/2026-11-30/launch/ben.html,
mike.html and (with no Rough state) runs/<run date>/cadence-arms.csv. Stdlib only."""
import copy, csv, glob, importlib.util, json, os, re
import sys as _sys_cs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(ROOT, "runs", "2026-11-30", "launch")
sp = importlib.util.spec_from_file_location("mls", os.path.join(ROOT, "scripts", "make_launch_sheets.py"))
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
_sys_cs.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import team as _team  # rules/team.json: the reps in one place
import registry as _REGM  # one identity: the HubSpot company a card links to (Ryan, 2026-12-09)
_DN = _team.field("display_name")                                   # tag -> name shown on the call sheets
_TO_HS = {r["display_name"]: r["hubspot_name"] for r in _team.reps() if r["display_name"] != r["hubspot_name"]}
PICKS = {
    _DN["ben"]: ["NEW HOME INC LLC", "Stoneworks", "JR Homes", "PRECISION CUSTOM HOMES & RENOVATIONS", "Hopper Communities",
                  "Concept 8 Llc", "TRIPLE A HOMES INC", "DESIGNER CONSTRUCTION", "Niblock Homes"],
    _DN["mike"]: ["Ascot Homes", "WEAVER HOMES", "Rock Service Station, LLC", "DURHAM BUILDING CO LLC", "BUILD RALEIGH, LLC",
                    "Massengill Design-Build", "Caruso Homes", "Baker Residential", "RiverWILD", "PresPro Homes & Neighborhoods"]}
BUL = """function bul(){document.querySelectorAll("#file .row>div:last-child").forEach(el=>{if(el.querySelector("div,ul,a,button,b"))return;const parts=el.innerHTML.split(/(?<=[.!?])\\s+(?=[A-Z<])/).map(x=>x.trim()).filter(Boolean);if(parts.length<3)return;el.innerHTML=`<ul style="margin:0;padding-left:18px">${parts.map(x=>`<li>${x}</li>`).join("")}</ul>`})}
const _file=file;file=function(){_file();bul()};
"""
# Ryan 2026-12-01: a bare LLC with no builder behind it is filtered out until it maps to a builder.
# Held names: one home, scripts/facts.py (rules/prioritization.json filters.held_names + the list sent to Keenan); used for the PICKS fallback.
DROPPED = None
import datetime as _dt0
_t = _dt0.date.today()
WARM_SINCE = _dt0.date(_t.year - (1 if _t.month <= 9 else 0), (_t.month - 9 - 1) % 12 + 1, 1).isoformat()  # 9 months back
PORTAL = "20687613"
ALIAS = {r["first"]: [r["hubspot_name"], r["hubspot_name"].split()[0]] for r in _team.reps() if r["hubspot_name"] != r["display_name"]}  # HubSpot names Mike as Michael Lipman
LOOP = "7 touches in 10 business days from the first attempt: call + email day 1, CEO reply day 3, calls days 5 and 8, emails days 6 and 10"
s = open(os.path.join(L, "allocation.html"), encoding="utf-8").read()
# The page head (styles, the kit) is today's board template, not the 30 Nov file: one component set across the app
# (scripts/ui_kit.py; Ryan, 2026-12-04). The 30 Nov board above still supplies the cards.
HEAD = M.DRAFT[:M.DRAFT.index('<div class="top">')]
_ci = importlib.util.spec_from_file_location("county_info", os.path.join(ROOT, "scripts", "county_info.py"))
CI = importlib.util.module_from_spec(_ci); _ci.loader.exec_module(CI)
SHEET_BODY = open(os.path.join(ROOT, "scripts", "callsheet_body.html"), encoding="utf-8").read()
i = s.find("const D=") + 8
D, _ = json.JSONDecoder().raw_decode(s[i:])
D = _REGM.relink(D)   # the one relink step: the 30 Nov cards carry ids HubSpot merged since (RiverWILD, 2026-12-13)
by = {r["sheet_builder"]: r for r in D}
# Project addresses: Keenan's sheet (newest snapshot). Plats carry a street address or a point; plans filed carry none,
# so the map link searches the project name in its county (labelled as a search, never as an address).
import glob as _g, urllib.parse as _u
_snap = sorted(_g.glob(os.path.join(ROOT, "data", "sheet-*", "projects.csv")))[-1]
SHEET = {}
for _r in csv.DictReader(open(_snap, encoding="utf-8")):
    SHEET.setdefault((_r["builder"], _r["project"]), _r)
TX = {"Harris", "Montgomery", "Fort Bend", "Brazoria", "Galveston", "Williamson", "Travis", "Hays", "Waller", "Liberty", "Chambers"}
# Where a filed plan is, when Keenan's sheet has no address: research/project-locations.csv (Elementix lookups,
# 2026-12-06, each row with its source). Keenan's sheet stays the home; a row here is used only where the sheet has none.
def _project_locations():
    import csv as _c, os as _o
    p = _o.path.join(ROOT, "research", "project-locations.csv")
    return {(r["builder"], r["project"]): r for r in _c.DictReader(open(p, encoding="utf-8"))} if _o.path.exists(p) else {}
PLOC = _project_locations()


def place_of(builder, project, market):
    row = SHEET.get((builder, project), {})
    county = (row.get("county") or (market.split(" / ")[-1] if " / " in market else "")).strip()
    st = "TX" if county in TX else ("SC" if county in ("York", "Lancaster") else ("GA" if county in ("Forsyth", "Cherokee", "Hall") else "NC"))
    addr = (row.get("address") or "").strip()
    lat, lon = (row.get("lat") or "").strip(), (row.get("lon") or "").strip()
    if addr:
        full = addr if re.search(r"\b(NC|SC|TX|GA)\b", addr) else f"{addr}, {county} County, {st}"
        return full, "https://www.google.com/maps/search/?api=1&query=" + _u.quote(full)
    if lat and lon:
        return f"No street address on record; map pin from the county record ({county} County, {st})", f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    loc = PLOC.get((builder, project))
    if loc and loc["kind"] == "address":
        return loc["query"], "https://www.google.com/maps/search/?api=1&query=" + _u.quote(loc["query"])   # source: research/project-locations.csv
    if loc and loc["kind"] == "street":
        return f"Not on record (plan filed). Map searches {loc['query']}", "https://www.google.com/maps/search/?api=1&query=" + _u.quote(loc["query"])
    q = f"{project}, {county} County, {st}"
    return f"Not on record (plan filed). Map searches the project name in {county} County, {st}", "https://www.google.com/maps/search/?api=1&query=" + _u.quote(q)
# Their other projects (Ryan, 2026-12-01: a table with unit count, stage and date): every other candidate project of the
# builder on the same 30 Nov sheet the board reads, ordered by call window then date.
import datetime as _dt
_spw = importlib.util.spec_from_file_location("wr", os.path.join(ROOT, "scripts", "window_rank.py"))
WR = importlib.util.module_from_spec(_spw); _spw.loader.exec_module(WR)
CANDS = [r for r in csv.DictReader(open(os.path.join(ROOT, "runs", "2026-11-30", "refresh", "candidates.csv"), encoding="utf-8")) if r["status"] == "candidate"]
_MO = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def _mon(d):
    return f"{_MO[int(d[5:7]) - 1]} {d[:4]}" if re.match(r"\d{4}-\d{2}-\d{2}", d or "") else "no date"
_PLAT_ON = None
# Ryan, 2026-12-10 ("one identity, fixed once"): a project a rep said is not the builder's leaves the card, its lead and
# "Their other projects", from one record (data/registry/not-theirs.csv, scripts/registry.py --not-theirs).
NT = _REGM.not_theirs()
NO_PROJECT = "No qualifying project on record"


def next_in_window(builder):
    """The builder's next qualifying project in its call window (facts.window), not excluded; None when there is none."""
    global _PLAT_ON
    if _PLAT_ON is None:
        _PLAT_ON = WR.F.plat_dates()
    bk, inw = WR.F.bkey(builder), []
    for r in CANDS:
        if WR.F.bkey(r["builder"]) != bk or _REGM.is_not_theirs(builder, r.get("site_code", ""), r["project"], pairs=NT):
            continue
        g, k, _v = WR.F.window(r, M.TODAY, _PLAT_ON)
        if g in WR.F.IN_WINDOW:
            inw.append(((sorted(WR.F.IN_WINDOW).index(g), k), r))
    return min(inw, key=lambda x: x[0])[1] if inw else None


def next_live(builder):
    """Ryan, 2026-12-11 (JR Homes, Riverway, Concept 8 had no stage bar): when no project is in the call window, the
    builder's newest live project on the run's sheet (any window, not marked Not theirs), so the rep still sees its stage."""
    bk, out = WR.F.bkey(builder), []
    for r in CANDS:
        if WR.F.bkey(r["builder"]) != bk or _REGM.is_not_theirs(builder, r.get("site_code", ""), r["project"], pairs=NT):
            continue
        out.append(((r.get("entered_date_iso") or ""), r))
    return max(out, key=lambda x: x[0])[1] if out else None


def others_of(builder, lead, market):
    global _PLAT_ON
    if _PLAT_ON is None:
        _PLAT_ON = WR.F.plat_dates()
    out = []
    for r in CANDS:
        if r["builder"] != builder or r["project"] == lead:
            continue
        if _REGM.is_not_theirs(builder, r.get("site_code", ""), r["project"], pairs=NT):
            continue   # a rep said this project is not the builder's (data/registry/not-theirs.csv; Ryan, 2026-12-10)
        lots = WR.num(r.get("lots_n")) or WR.num(r.get("lots")) or 0
        d = (r.get("entered_date_iso") or "").strip()
        if "plan filed" not in r["type"] and r["stage"].strip() != "Building homes" and _PLAT_ON:
            d = _PLAT_ON.get((r.get("site_code", "").strip(), r["builder"].strip()), "")   # plat date only, never a deed date
        if "plan filed" in r["type"]:
            lab = WR.F.stage_label(r, M.TODAY, _PLAT_ON)   # one home (Ryan 2026-12-03): the latest dated step
            stage, _, when = lab.partition(" · ")
        elif r["stage"].strip() == "Building homes":
            st = max(WR.num(r.get("homes_permitted")) or 0, WR.num(r.get("homes_sold")) or 0)
            stage, when = f"Building: {st} of {lots} started", ("Plat recorded " + _mon(d)) if d else "no date"
        else:
            lab = WR.F.stage_label(r, M.TODAY, _PLAT_ON)
            stage, when = ("Platted, no homes started", "Plat recorded " + _mon(d)) if d else (lab.split(" · ")[0], lab.split(" · ")[1])
        g, k, v = WR.F.window(r, M.TODAY, _PLAT_ON)   # plat-date rule (facts.py)
        v = re.sub(r"\d{4}-\d{2}-\d{2}", lambda m: _mon(m.group(0)), v)
        out.append({"name": re.sub(r"\s*(\\n|\n)\s*", " ", r["project"]), "lots": lots, "stage": stage, "date": when, "window": v, "_g": (g, k),
                    "map": place_of(builder, r["project"], market)[1]})
    out.sort(key=lambda o: o.pop("_g"))
    # a new filing from this builder (Keenan's lead tabs) joins its card, not the triage list (Ryan, 2026-12-08:
    # scripts/lead_triage.py attaches it at intake)
    seen = {re.sub(r"[^a-z0-9]+", " ", o["name"].lower()).strip() for o in out}
    for x in ATTACHED.get(re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", builder).lower()).strip(), []):
        k = re.sub(r"[^a-z0-9]+", " ", (x.get("project") or "").lower()).strip()
        if k and k not in seen and x.get("project") != lead and not _REGM.is_not_theirs(builder, x.get("site_code", ""), x.get("project", ""), pairs=NT):
            seen.add(k)
            out.append({"name": x["project"], "lots": WR.num(x.get("lots")) or 0, "stage": x.get("stage") or "",
                        "date": x.get("date_label") or "", "window": f"New filing on Keenan's lead tabs ({x.get('window') or 'window not set'})",
                        "map": place_of(builder, x["project"], market)[1]})
    return out


def _attached():
    import glob as _g2
    ps = [p for p in sorted(_g2.glob(os.path.join(ROOT, "runs", "*", "lead-attached.json"))) if p.split(os.sep)[-2] <= M.TODAY.isoformat()] if hasattr(M.TODAY, "isoformat") else []
    out = {}
    if ps:
        for x in json.load(open(ps[-1], encoding="utf-8")).get("rows", []):
            if x.get("where") in ("rough", "call sheet"):
                out.setdefault(re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", x.get("builder") or "").lower()).strip(), []).append(x)
    return out
# Ryan 2026-12-02 ("1, 2, 3, 5 and 6 - build them"): every logged attempt and reply (runs/2026-12-02/builder-history.csv,
# HubSpot calls, emails and meetings on the company) and how the builder funds today (runs/2026-12-02/builder-lenders.csv,
# Elementix recorded mortgages since 2024-12-01; outreach intel under ground rule 3b).
HIST, LEND = {}, {}
_hp = (sorted(_g.glob(os.path.join(ROOT, "runs", "*", "builder-history.csv"))) or [os.path.join(ROOT, "runs", "2026-12-02", "builder-history.csv")])[-1]  # newest pull
if os.path.exists(_hp):
    for _h in csv.DictReader(open(_hp, encoding="utf-8")):
        HIST.setdefault(WR.F.bkey(_h["builder"], _h.get("company_id")), []).append({k: _h[k] for k in ("date", "kind", "direction", "who", "what", "outcome")})
_lp2 = (sorted(_g.glob(os.path.join(ROOT, "runs", "*", "builder-lenders.csv"))) or [os.path.join(ROOT, "runs", "2026-12-02", "builder-lenders.csv")])[-1]  # newest pull
if os.path.exists(_lp2):
    for _l in csv.DictReader(open(_lp2, encoding="utf-8")):
        import re as _re
        _part = _re.search(r"\((\d+ most recent of \d+)\)", _l.get("source", ""))
        LEND.setdefault(WR.F.bkey(_l["builder"]) + "#meta", {"entity": _l["entity_matched"], "partial": _part.group(1) if _part else ""})
        if _l["lender"].strip().lower() == "not on record":
            LEND.setdefault(WR.F.bkey(_l["builder"]), [])
            continue
        LEND.setdefault(WR.F.bkey(_l["builder"]), []).append({k: _l.get(k, "") for k in ("lender", "loan_count", "total_amount", "latest_date", "latest_amount", "counties", "still_open_count")})
# Deals like this one (Ryan, 2026-12-01): scripts/deal_comps.py -> runs/2026-12-01/comparables/call-sheet-comps.csv
COMPS, IMPLIED = {}, {}
# Lender on each similar deal (Ryan, 2026-12-02: "add the lender who offered the terms or the LOI"): HubSpot "buyer/lender"
# first (the lender on the terms); else the deal's "Capital Showed" or its associated lender companies, labelled as such.
_lp = os.path.join(ROOT, "runs", "2026-12-01", "comparables", "raw", "deal-lenders.json")
LENDERS = json.load(open(_lp, encoding="utf-8")) if os.path.exists(_lp) else {}
def lender_of(did):
    if did in LENDERS.get("buyerlender", {}):
        return LENDERS["buyerlender"][did], "terms"
    sh = LENDERS.get("capital_showed", {}).get(did) or LENDERS.get("associated_lenders", {}).get(did)
    return (sh, "linked") if sh else ("not on record", "")
_cp = os.path.join(ROOT, "runs", "2026-12-01", "comparables", "call-sheet-comps.csv")
if os.path.exists(_cp):
    for _c in csv.DictReader(open(_cp, encoding="utf-8")):
        _k = (_c["builder"], _c["project"])
        IMPLIED[_k] = int(float(_c["implied_loan"] or 0))
        if _c.get("rank") and _c["rank"] != "0":
            _place = (f"{_c['deal_city']}, {_c['deal_state']}" if _c["deal_city"] else (_c["deal_market"] or _c["deal_state"]))
            _prod = {"Construction Loan": "construction loan", "Land Development Loan (A&D)": "land development loan",
                     "Acquisition, Development, and Construction Loan (AD&C)": "AD&C loan"}.get(_c["product"], _c["product"].lower())
            _units = int(float(_c["deal_units"])) if _c["deal_units"] else None
            _lost = _c["current_stage"] in ("Lost/Dead", "HOLD")
            _art = "an" if _prod[:1].lower() in "aeiou" else "a"
            _where = _c["deal_city"] or (f"the {_c['deal_market']} area" if _c["deal_market"] else _c["deal_state"])
            _an = lambda n: "an" if (str(n).startswith("8") or n in (11, 18) or 11000 <= n < 12000 or 18000 <= n < 19000) else "a"
            _say = (f"We {'put terms on' if _lost else 'recently structured'} {_art} {_prod} for a builder on "
                    + (f"{_an(_units)} {_units}-home project" if _units and _units > 1 else "a project") + f" in {_where}.")
            COMPS.setdefault(_k, []).append({
                "id": _c["deal_id"], "name": _c["deal_name"], "url": f"https://app.hubspot.com/contacts/{PORTAL}/record/0-3/{_c['deal_id']}",
                "units": _units or "not on record", "place": _place, "market": _c["deal_market"], "product": _prod,
                "stage": _c["current_stage"], "loi": _c["loi_date"], "loan": int(float(_c["loan_amount"])) if _c["loan_amount"] else None,
                "why": _c["why"], "flags": _c["flags"], "say": _say,
                "lender": lender_of(_c["deal_id"])[0], "lender_kind": lender_of(_c["deal_id"])[1]})
# UX Lead gate, 2026-12-01 (must-fixes on both sheets)
KNOWN_FUNDER = {"Stoneworks": "Center Street", "Baker Residential": "3rd Coast Bank", "Ascot Homes": "First Bank (not tied to this project)"}
FIX = {  # stale or garbled lines on the board card, restated for the rep who now has the builder
    "Northway Homes": {"note": "The last financing exchange is the May 2026 loan tape and line terms."},  # HOLD line is already in heads
    "Caruso Homes": {"note": "The CFO's email was addressed to you. He invited a call on a build-to-rent project."},
    "Massengill Design-Build": {"note": "Blake Massengill was added to HubSpot on 2026-12-01 under the company 'Robert Massengill' (Massengill Design-Build); you are now the owner. His phone is the company main line: a direct line is still needed."},
}
def polish(c, name):
    for k, v in FIX.get(name, {}).items():
        c[k] = v
    if c.get("spoke") and name == "Stoneworks":
        c["spoke"] = dict(c["spoke"], who="Eyal Alhadeff (President & Partner) and Oren Uziel")
    for k in ("spoke", "attempt"):
        if c.get(k):
            c[k] = dict(c[k], gist=re.sub(r"\byou recommends\b", "you recommend", c[k]["gist"]))
    if "Wake" in (c.get("market") or "") and "no mortgage data" not in (c.get("fund") or "").lower():
        c["fund"] = re.sub(r"^Loans not checked for this project\. Ask how they fund it\.$", "No mortgage data for Wake County. Ask how they fund it.", c["fund"])
        c["fund"] = re.sub(r"^Loans not checked for this project\.", "No mortgage data for Wake County.", c["fund"])
    c["note"] = (c.get("note") or "").replace(" cannot be loan-screened", ": mortgage check not possible")
    # UX Lead gate 2026-12-02: instruction wording restated as facts (Ryan: "don't tell them what to say")
    FACTS = (("; confirm he runs the NC company.", "; not confirmed that he runs the NC company."), (": confirm he runs the NC company.", "; not confirmed that he runs the NC company."),
             ("Georgia area code, confirm it reaches NC.", "Georgia area code; not confirmed to reach NC."),
             ("Confirm the project on the call.", "Which project this is: not confirmed."),
             (": ask Ryan for the reason before calling.", "."),
             ("get it from Gavin before calling, or tell him we owe him an answer.", "it sits with Gavin's team."),
             (": check whether this is a Garman Homes company before calling.", "; whether this is a Garman Homes company is not confirmed."),
             (": confirm the Garman tie before the first call.", "; the Garman tie is not confirmed."))
    for _f in ("heads", "note", "fund"):
        _v = c.get(_f) or ""
        for _a, _b in FACTS:
            _v = _v.replace(_a, _b)
        _v = re.sub(r"[;,]\s*ask how they fund it\.", ".", _v)
        c[_f] = _v
    # Ryan 2026-12-02: "don't tell them what to say" - facts only, no instructions
    for _a, _b in (("Loans not checked for this project. Ask how they fund it.", "Loans on this project itself: not checked."),
                   ("No mortgage data for Wake County. Ask how they fund it.", "Loans on this project itself: no mortgage data for Wake County."),
                   ("Loans not checked for this project.", "Loans on this project itself: not checked."),
                   ("No mortgage data for Wake County.", "Loans on this project itself: no mortgage data for Wake County.")):
        if c.get("fund", "").startswith(_a):
            c["fund"] = _b + c["fund"][len(_a):]
            break
    # a contact's title holds the title only; the source note moves to "Know this"
    extra = []
    for k in c["contacts"]:
        t = k.get("title") or ""
        if ";" in t:
            head, rest = t.split(";", 1)
            k["title"] = head.strip()
            extra.append(f"{k['name']}: {rest.strip().rstrip('.')}.")
    if extra:
        c["note"] = " ".join(x for x in [c.get("note", "")] + extra if x).replace("Elementix contact lookup", "public records").replace("from Elementix", "from public records")
    # "Get on this call to submit": drop what the card already shows
    must = list(c.get("must") or [])
    if not c["addr"].startswith(("Not on record", "No street")):
        must = [m for m in must if m != "street address"]
    if name in KNOWN_FUNDER:
        must = [m if m != "who funds them today" else f"who funds them today (confirm: {KNOWN_FUNDER[name]})" for m in must]
    c["must"] = must
    for _f in ("heads", "note"):  # second pass: source notes moved in from contact titles above
        for _a, _b in FACTS:
            c[_f] = (c.get(_f) or "").replace(_a, _b)
    c["map_label"] = "Open in Google Maps" if not c["addr"].startswith("Not on record") else "Search Google Maps"
# HubSpot company each pick maps to, and owner changes made today (runs/2026-12-01/hubspot-writes.csv)
HSNAME, HSOWNER = {}, {}
for _w in csv.DictReader(open(os.path.join(ROOT, "runs", "2026-12-01", "hubspot-writes.csv"), encoding="utf-8")):
    if _w["object"] == "company":
        HSNAME[_w["id"]] = _w["name"]; HSOWNER[_w["id"]] = _TO_HS.get(_w["owner"], _w["owner"])
    elif _w["object"] == "company owner":
        HSNAME[_w["id"]] = _w["name"]; HSOWNER[_w["id"]] = _w["owner"].split("->")[-1].split("(")[0].strip()
        HSOWNER[_w["id"]] = _TO_HS.get(HSOWNER[_w["id"]], HSOWNER[_w["id"]])
    elif _w["object"] == "contact" and "existing" in _w["associated_to"]:
        _m = re.match(r"company (\d+) \(existing (.+)\)", _w["associated_to"])
        if _m: HSNAME.setdefault(_m.group(1), _m.group(2))
# Ryan 2026-12-02 ("1", via the Agent Architecture thread): call sheets are built from who is in each Rough
# (runs/<date>/rough-state.json, newest), so builders the rolling refill adds get a call sheet, and so a brief.
# The hard-coded PICKS stay only as the fallback when no Rough state exists.
REPS = _team.field("display_name", "page")
_st = WR.F.rough_state(exact=False)   # the newest Rough view, through facts.py (systems plan step 6)
_states = [WR.F.rough_view_path(_st["date"])] if _st else []
HANDS, STATE_SRC = {}, ""
if _states:
    STATE_SRC = os.path.relpath(_states[-1], ROOT)
    for _k, _rep in REPS.items():
        _slots = [sl for sl in (_st.get("reps", {}).get(_k, {}).get("slots") or []) if sl.get("builder") and sl.get("status") in ("filled", "locked")]
        HANDS[_rep] = [(sl.get("slot"), sl["builder"], "lock" if sl.get("status") == "locked" else (sl.get("arm") or ""), sl.get("project") or "") for sl in sorted(_slots, key=lambda x: x.get("slot") or 0)]
if not HANDS:
    HANDS = {rep: [(pos, n, "loop" if pos % 2 else "control", "") for pos, n in enumerate(names, 1) if not WR.F.is_held(n)] for rep, names in PICKS.items()}
    STATE_SRC = "PICKS (Ryan's 2026-11-30 email)"
print("hands from", STATE_SRC)
# Ryan 2026-12-02 (morning run, rep-pages.md): a card shows the Rough slot's own project, and every chart is drawn at the
# run's date, not the 2026-11-30 board's. Project facts come from the run's candidates.csv (Keenan's sheet as screened that morning).
RUN_DATE = _dt.date.fromisoformat(_st["date"]) if _states and _st.get("date") else _dt.date.today()
_EFF = WR.F.efforts(RUN_DATE.isoformat())                      # the prospect's efforts (Ryan, 2026-12-09)
_EFF_SINCE = (RUN_DATE - _dt.timedelta(days=273)).isoformat()  # inside 9 months
M.TODAY = RUN_DATE
ATTACHED = _attached()   # new filings from builders already worked (scripts/lead_triage.py)
_cp_today = os.path.join(ROOT, "runs", RUN_DATE.isoformat(), "candidates.csv")
_cands_today = list(csv.DictReader(open(_cp_today, encoding="utf-8"))) if os.path.exists(_cp_today) else []
if _cands_today:
    CANDS = [r for r in _cands_today if r["status"] == "candidate"]
CAND_BY = {(r["builder"], r["project"]): r for r in (_cands_today or CANDS)}
CAND_KEY = {r.get("key"): r for r in (_cands_today or CANDS) if r.get("key")}   # two projects can share a name (Deer Run Estates)
AREAS = json.load(open(os.path.join(L, "areas.json"), encoding="utf-8")) if os.path.exists(os.path.join(L, "areas.json")) else {}
for _k, _v in (json.load(open(os.path.join(L, "areas-local.json"), encoding="utf-8")) if os.path.exists(os.path.join(L, "areas-local.json")) else {}).items():
    if _k in AREAS and _v.get("area") and _v.get("confidence") != "low":   # same overlay as the board (Ryan, 2026-11-29)
        AREAS[_k]["area"], AREAS[_k]["source"] = _v["area"], _v.get("source", "")
_SUBST = {}
for _r in csv.DictReader(open(_snap, encoding="utf-8")):
    _m = re.search(r"lead stage:\s*([^;]+)", _r.get("note") or "")
    _SUBST[_r["site_code"].strip() + "|" + _r["builder"].strip()] = _m.group(1).strip() if _m else ""
BANDS = {1: "In the window", 2: "Just past the window, nothing started", 3: "Active Projects in Construction",
         4: "Between windows · plan approved, plat next", 5: "No date on record", 6: "Probably too late", 7: "Not a builder, or not yet mapped to one"}
NO_FUND = "Loans not checked for this project. Ask how they fund it."
def project_fields(b, r):
    """The board's per-project card fields (make_launch_sheets.py), for one candidate row, at RUN_DATE."""
    global _PLAT_ON
    if _PLAT_ON is None:
        _PLAT_ON = WR.F.plat_dates()
    lots = str(WR.num(r.get("lots_n")) or WR.num(r.get("lots")) or "")
    x = {"builder": b, "project": r["project"], "type": "plan filed" if "plan filed" in r["type"] else "plat recorded",
         "stage": r["stage"].strip(), "filed": (r.get("entered_date_iso") or "").strip() or "not on record", "lots": lots,
         "market": f'{r["metro"]} / {r["county"]}', "key": r["key"]}
    ar = dict(AREAS.get(r["key"]) or {})
    ar.update({"county": r["county"].strip(), "homes_permitted": r.get("homes_permitted", ""), "homes_sold": r.get("homes_sold", ""),
               "substage": _SUBST.get(r["key"], "")})
    ar["area"] = ar.get("area") or (r["county"].strip() + " County")
    h1, h2, ask = M.headline(x, ar)
    g, _k, v = WR.F.window(r, RUN_DATE, _PLAT_ON)
    band = (1 if g in (1, 2, 4) else g) if g < 5 else (5 if v.startswith("no date") else 6)
    n_ = lambda s: int(float(s)) if str(s or "").strip().replace(".", "", 1).isdigit() else None
    _lots, _hp, _hs = n_(lots), n_(r.get("homes_permitted")), n_(r.get("homes_sold"))
    def _md(s):
        try:
            return M.UI.date(str(s).strip()[:7])   # one date formatter (scripts/ui_kit.py)
        except ValueError:
            return "no date"
    if x["stage"] == "Building homes":
        stage = f"Building · {max(_hp or 0, _hs or 0)} of {_lots} lots" if _lots else f"Building · {max(_hp or 0, _hs or 0)} lots"
    else:   # one home for the label (facts.stage_label, Ryan 2026-12-03)
        stage = WR.F.stage_label(dict(r, substage=ar["substage"] or r.get("substage", "")), RUN_DATE, _PLAT_ON)
    return {"hl4": M.hl4(r, x, ar, RUN_DATE, _PLAT_ON),
            "project": r["project"], "market": x["market"], "lots": _lots if _lots is not None else "", "h1": h1, "h2": h2, "ask": ask,
            "chart": M.time_chart(x, ar), "band": band, "group_label": BANDS[band], "verdict": v, "stage_short": stage,
            **M.stage_cols(r, RUN_DATE, _PLAT_ON), "ll": _ll(r),   # Ryan, 2026-12-06: the list's stage tag and month count, the map's X
            "county_info": CI.info(r.get("county", ""), WR.F.latest_step(dict(r, substage=ar["substage"] or r.get("substage", "")), _PLAT_ON)[0])}   # Ryan, 2026-12-07: county recorder notes, grey box at the bottom
def _ll(r):
    try:
        return [round(float(r["lat"]), 5), round(float(r["lon"]), 5)] if (r.get("lat") or "").strip() and (r.get("lon") or "").strip() else None
    except (ValueError, KeyError):
        return None


# Keenan's "just new project leads" tab (Ryan, 2026-12-02: live): a builder that came in through it has no card on the
# allocation board, so its card is built from the run's candidates.csv and the tab's named contacts.
_LEADC = WR.F.lead_contact_rows()[0]   # per builder, the newest snapshot that has its contacts (Ryan, 2026-12-11)


def lead_card(n, slot_project):
    rows = _LEADC.get(n)
    if not rows:
        return None
    row = CAND_BY.get((n, slot_project)) or next((v for (b, _p), v in CAND_BY.items() if b == n), None)
    if row is None:
        return None
    contacts, seen = [], set()
    for lr in rows:
        for i in ("1", "2"):
            nm = (lr.get(f"contact_{i}_name") or "").strip()
            if not nm or nm in seen:
                continue
            seen.add(nm)
            ph = (lr.get(f"contact_{i}_phones") or "").split(";")[0].strip()
            em = (lr.get(f"contact_{i}_emails") or "").split(";")[0].strip()
            contacts.append({"name": nm, "title": (lr.get(f"contact_{i}_title") or "").strip(), "phone": ph, "email": em})
    base = {"sheet_builder": n, "builder": n, "contacts": contacts, "spoke": None, "attempt": None, "heads": "",
            "note": "New lead from Keenan's new project leads tab. How the builder was confirmed: " + (rows[0].get("builder_basis") or "not on record")
                    + (" An email marked (risky) is unverified." if any("risky" in (lr.get("contact_1_emails", "") + lr.get("contact_2_emails", "")) for lr in rows) else ""),
            "must": [], "fund": NO_FUND, "hist": False, "kept": "", "was": "", "last_outreach": "", "owner": "", "hs": "",
            "others": [], "more": 0, "history": [], "contact_tag": "phone" if any(k["phone"] for k in contacts) else "email"}
    base.update(project_fields(n, row))
    return base


MISSING = []
arms = []
BUILD_FLAGS = WR.F.builder_flags(RUN_DATE.isoformat())   # passed without proof they build homes (runs/<date>/gates.json)
# Ryan 2026-12-04: the list is "who to call next" by loop status (most overdue first), with a Rough summary and My Projects
# above the builder detail. One home for those numbers: scripts/rough_kpi.py (the Scoreboard reads the same helper).
_spk = importlib.util.spec_from_file_location("rough_kpi", os.path.join(ROOT, "scripts", "rough_kpi.py"))
RK = importlib.util.module_from_spec(_spk); _spk.loader.exec_module(RK)
_RUN_DIR = os.path.join(ROOT, "runs", RUN_DATE.isoformat())
_lp = os.path.join(_RUN_DIR, "rough-lifecycle.csv")   # HubSpot lifecycle of the Rough companies (scripts/rough.py reads it too)
LIFE = {row["company_id"]: row["lifecyclestage"] for row in csv.DictReader(open(_lp, encoding="utf-8"))} if os.path.exists(_lp) else {}
_dh = os.path.join(_RUN_DIR, "decisions-hubspot.csv")   # the day's HubSpot company match also carries the lifecycle (2026-12-14)
if os.path.exists(_dh):
    for _row in csv.DictReader(open(_dh, encoding="utf-8")):
        if _row.get("hubspot_company_id") and _row.get("lifecyclestage"):
            LIFE.setdefault(_row["hubspot_company_id"], _row["lifecyclestage"])
_MR_ID, _MR_NAME, _MR_KEY = RK.master(_RUN_DIR)
SLOTS = {(k, sl["builder"]): sl for k in REPS for sl in ((_st.get("reps", {}).get(k, {}) or {}).get("slots") or [])
         if sl.get("status") in ("filled", "locked") and sl.get("builder")} if _states else {}
MINE = RK.my_projects(_RUN_DIR, RUN_DATE) or {}


def drop_nt_project(d, stage_key="project_stage"):
    """A My Projects row or an engagement-check row whose project a rep said is not the builder's: show the builder's next
    qualifying in-window project instead, else NO_PROJECT (Ryan, 2026-12-10). Mutates d; returns it."""
    if not d or not _REGM.is_not_theirs(d.get("builder", ""), d.get("site_code", ""), d.get("project", ""),
                                        str(d.get("company_id") or "") or None, pairs=NT):
        return d
    alt = next_in_window(d.get("builder", "")) or next_live(d.get("builder", ""))
    if alt:
        d.update({"project": alt["project"], "site_code": alt.get("site_code", ""), "lots": str(WR.num(alt.get("lots_n")) or WR.num(alt.get("lots")) or ""),
                  stage_key: "plan filed" if "plan filed" in alt.get("type", "") else "plat recorded"})
    else:
        d.update({"project": NO_PROJECT, "site_code": "", "lots": "", stage_key: ""})
    return d


for _rows in MINE.values():
    for _m in _rows:
        drop_nt_project(_m)
EXTRA = {k: {"rough": RK.summary(_st, k, RUN_DATE) if _states else {"cap": json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["daily_cap"]["hand_per_rep_per_loop"], "engaged": []}, "mine": MINE.get(k, []),
             "mine_pulled": bool(MINE),
             # Ryan, 2026-12-07 (engagement check): slots locked until the rep answers the check (scripts/rough.py)
             "checks": [{"builder": sl.get("builder", ""), "company_id": str(sl.get("company_id") or ""), "project": sl.get("project", ""),
                         "lots": sl.get("lots", ""), "stage": sl.get("type", ""), "slot": sl.get("slot"), "locked_on": sl.get("locked_on", "")}
                        for sl in (((_st.get("reps", {}).get(k, {}) or {}).get("slots") or []) if _states else []) if sl.get("status") == "locked"],
             "paused": bool((json.load(open(os.path.join(ROOT, "rules", "rough-approved.json"), encoding="utf-8")).get("refill_paused") or {}).get("value"))} for k in REPS}
for _ex in EXTRA.values():
    for _ck in _ex["checks"]:
        drop_nt_project(_ck, "stage")
        _ck.pop("site_code", None)
_sps = importlib.util.spec_from_file_location("css_", os.path.join(ROOT, "scripts", "callsheet_shared.py"))
CSS_ = importlib.util.module_from_spec(_sps); _sps.loader.exec_module(CSS_)
# Suggested email under "Log a call" (Ryan, 2026-12-18: "turn the outreach prep back on to focus on this task"):
# scripts/email_drafts.py builds it from the card; an Outreach Prep rewrite (runs/<date>/email-drafts.json) is used only
# when it passes the same check. Off when rules/workers.json says outreach_prep.paused or drafts are not in its scope.
_spe = importlib.util.spec_from_file_location("email_drafts", os.path.join(ROOT, "scripts", "email_drafts.py"))
ED = importlib.util.module_from_spec(_spe); _spe.loader.exec_module(ED)
_W = (json.load(open(os.path.join(ROOT, "rules", "workers.json"), encoding="utf-8")).get("outreach_prep") or {})
DRAFTS_ON = not _W.get("paused") and "call_sheet_drafts" in (_W.get("scope") or [])
_ED_OVER = ED.overrides(os.path.join(ROOT, "runs", RUN_DATE.isoformat())) if DRAFTS_ON else {}
def _prior_entry(tag, builder, entered, history, days=14):
    """The rep's previous time with this builder when it ended within `days` before this entry: {entered, left_on, why,
    attempts: [{date, kind, outcome}]} from the logged HubSpot history between the two; None otherwise."""
    if not (_st and entered):
        return None
    rep_ = (_st.get("reps") or {}).get(tag) or {}
    k = WR.F.bkey(builder)
    best = None
    for lst in ("exited", "removed"):
        for s in rep_.get(lst) or []:
            left = str(s.get("left_on") or s.get("removed_on") or "")[:10]
            if WR.F.bkey(s.get("builder") or "") != k or not left or left > entered:
                continue
            try:
                gap = (_dt.date.fromisoformat(entered) - _dt.date.fromisoformat(left)).days
            except ValueError:
                continue
            if gap <= days and (not best or left > best["left_on"]):
                best = {"entered": str(s.get("entered") or "")[:10], "left_on": left,
                        "why": s.get("reason") or s.get("why") or ("removed" if lst == "removed" else "")}
    if not best:
        return None
    best["attempts"] = [{"date": h["date"][:10], "kind": h["kind"], "outcome": h.get("outcome") or ""}
                        for h in history if h.get("direction") == "out" and best["entered"] <= h["date"][:10] <= best["left_on"]]
    return best if best["attempts"] else None


def _draft(card, first):
    return ED.for_card(card, first, RUN_DATE, _ED_OVER) if DRAFTS_ON else None
SHARED = {}  # rep key -> (name, cards written about the rep by name), for the one shared page
for rep, hand in HANDS.items():
    first = rep.split()[0]
    cards, shared_cards, mine_cards = [], [], []
    # Ryan, 2026-12-06: "the my projects section should mirror the Action Now section template with all of the project Into
    # appearing on the right panel": each My Projects builder gets the same card as a Rough builder (shared page only)
    MYROW = {m["builder"]: m for m in MINE.get(first.lower(), [])}
    # one identity (scripts/registry.py): a slot, a My Projects row and a board card can spell one builder three ways
    # ("NEW HOME INC LLC" / "New Home Inc"); they meet on builder_id
    _byk = {WR.F.bkey(k): v for k, v in by.items()}
    _byg = lambda nm: by.get(nm) or _byk.get(WR.F.bkey(nm))
    _myk = {WR.F.bkey(k) for k in MYROW}
    for pos, n, arm, slot_project in list(hand) + [(0, b_, "mine", MYROW[b_].get("project") or None) for b_ in MYROW if _byg(b_) or lead_card(b_, MYROW[b_].get("project") or None)]:   # a builder newer than the 30 Nov board keeps its lead card (Level Up, 2026-12-11)
        if arm == "lock" and WR.F.bkey(n) in _myk and _byg(n):
            continue   # shown once, in My Engaged Builders, with the check (Ryan, 2026-12-08)
        r = _byg(n) or lead_card(n, slot_project)   # a builder from Keenan's new leads tab has no board card yet
        if r is None:
            MISSING.append((rep, n))  # in the Rough but not on the allocation board: no card data to show
            continue
        c = dict(r)
        # Ryan, 2026-12-09: "the missing HubSpot IDs Is problematic, It tells me that the seamless Integration does not
        # work." The card links to the company the registry and the daily lookup hold (scripts/pull_company_match.py),
        # the rep's own record first, never one marked wrong; not the id frozen on the board card.
        _cur = (c.get("hs") or "").rstrip("/").split("/")[-1]
        _mk = (c.get("market") or "").split(" / ")
        _best = _REGM.best_company(n, _cur if _cur.isdigit() else None, owner_id=_team.field("owner_id").get(first.lower(), ""),
                                   state=WR.F.state_of(_mk[0], _mk[1] if len(_mk) > 1 else ""))
        if _best and _best != _cur:
            c["hs"] = f"https://app.hubspot.com/contacts/20687613/company/{_best}"
        elif not _best and _cur.isdigit() and _REGM.is_wrong_company(n, _cur):
            c["hs"] = ""   # a person said this record is another company (JR Homes of Alabama, 2026-12-10): no link
        _sl = SLOTS.get((first.lower(), n)) or {}
        # Ryan, 2026-12-11 (JR Homes: McKee Road is the project Ben was dealt and called on): a builder still holding a
        # Rough slot, filled or locked for its Quick check, shows the slot's own project, never the board's higher-ranked one
        _row = CAND_KEY.get(_sl.get("key")) if _sl.get("key") in CAND_KEY else CAND_BY.get((n, _sl.get("project") or slot_project or r["project"]))
        if _row:
            if _row["project"] != r["project"]:
                c["fund"] = NO_FUND   # the board's funding line was for its own lead project
            c.update(project_fields(n, _row))
        elif slot_project and slot_project != r["project"] and arm != "mine":
            MISSING.append((rep, f"{n} / {slot_project} (slot project not in the run's candidates; card shows {r['project']})"))
        _none = False
        if _REGM.is_not_theirs(n, (c.get("key") or "").split("|")[0], c.get("project", ""), pairs=NT):
            # the slot's project is not the builder's: the next qualifying in-window project, else none on record
            _alt = next_in_window(n) or next_live(n)
            c["fund"] = NO_FUND
            if _alt:
                c.update(project_fields(n, _alt))
            else:
                _none = True
                c.update({"project": NO_PROJECT, "key": "", "lots": "", "h1": NO_PROJECT, "h2": "", "ask": "", "chart": "",
                          "hl4": "", "verdict": "", "stage_short": "No live project", "stage_name": "No live project", "ll": None,
                          "county_info": "", "type": "", "stage": "", "filed": ""})
        c["bucket"] = "Warm" if r.get("kept") == first else "Rough"
        # Ryan 2026-12-01: "remove "Loop" or "Control". instead, just put "New" if the account is not warm." The arm stays
        # in cadence-arms.csv and the sequence enrollment; the rep sees New or Warm (builder engagement inside 9 months).
        c["heads"] = r.get("heads") or ""
        _sd = ((r.get("spoke") or {}).get("date") or "")[:10]
        c["rel"] = "warm" if _sd and _sd >= WARM_SINCE else "new"
        c["contacts"] = [k for k in r["contacts"] if k.get("phone") or k.get("email")] or r["contacts"]
        _pre = copy.deepcopy({k: c.get(k) for k in ("note", "heads", "spoke", "attempt")})  # before "you": the shared sheet names the rep
        def you(t):
            for _al in ALIAS.get(first, []):
                t = re.sub(rf"\b{_al}\b", first, t or "")
            t = re.sub(rf"\b{re.escape(rep)}\b", first, t or "")  # "Ben Conte" -> "Ben" first, so it becomes "you", not "you Conte"
            t = re.sub(rf"\b{first}'s\b", "your", t)
            t = re.sub(rf"^{first}\b(?! Stout)", "You", t)
            t = re.sub(rf"\b{first}\b(?! Stout)", "you", t)
            # UX Lead 2026-12-01: sentence starts capitalised, "attempt" not "touch", no orphan "him", no internal source names
            t = re.sub(r"\btouch\b", "attempt", t).replace(" Check with him before calling.", "").replace("Check with him before calling.", "")
            t = t.replace("via Elementix", "from public records")
            return re.sub(r"(^|[.!?]\s+)(you|your)\b", lambda m: m.group(1) + m.group(2).capitalize(), t)
        c["note"], c["heads"] = you(c.get("note")), you(c["heads"])
        for k in ("spoke", "attempt"):
            if c.get(k):
                c[k] = dict(c[k], gist=you(c[k].get("gist")), who=re.sub(rf"\b{first}\b", "you", re.sub(rf"\b({'|'.join([re.escape(rep)] + ALIAS.get(first, []))})\b", first, c[k].get("who", "") or "")))
        c["arm"] = arm
        if arm == "lock":   # engaged, waiting on the rep's engagement check (Ryan, 2026-12-08: "B")
            c["lock"] = True
        if arm == "mine" and any(h[1] == n and h[2] == "lock" for h in hand):
            c["lock"] = True   # the same builder's lock card is skipped below; its My Engaged card asks the check
        c["addr"], c["map"] = ("Not on record", "") if _none else place_of(n, c["project"], c.get("market", ""))
        hsid = (c.get("hs") or "").rstrip("/").split("/")[-1]
        if hsid in HSNAME:
            c["hs_name"] = HSNAME[hsid]
        elif hsid:
            c["hs_name"] = next((x["company_name"] for x in _REGM.load_lookup() if x.get("company_id") == hsid), c.get("hs_name", ""))
        if hsid in HSOWNER:
            c["owner"] = HSOWNER[hsid]
        # The shared call sheet (scripts/callsheet_shared.py) is read by every rep, so its card names the rep
        # where this one says "you" (Ryan, 2026-12-02: one shared artifact with a switch).
        def named(t, _f=first, _r=rep):
            t = re.sub(rf"\b({'|'.join([re.escape(_r)] + ALIAS.get(_f, []))})\b", _f, t or "")
            t = re.sub(r"\btouch\b", "attempt", t).replace(" Check with him before calling.", "").replace("Check with him before calling.", "")
            return t.replace("via Elementix", "from public records")
        def unyou(t, _f=first):  # per-builder fixes are written to the rep; restate them about the rep
            t = re.sub(r"\byou are\b", _f + " is", t or "")
            t = re.sub(r"\b[Yy]our\b", _f + "'s", t)
            return re.sub(r"\b[Yy]ou\b", _f, t)
        _bf = BUILD_FLAGS.get(WR.F.bkey(n))
        if _bf:   # the key exists only on a flagged card: every other card is unchanged
            c["build_check"] = CSS_.build_check(_bf)
        sc = copy.deepcopy(c)
        sc["note"], sc["heads"] = named(_pre["note"]), named(_pre["heads"])
        for k in ("spoke", "attempt"):
            sc[k] = dict(_pre[k], gist=named(_pre[k].get("gist")), who=named(_pre[k].get("who"))) if _pre.get(k) else _pre.get(k)
        polish(c, n)
        polish(sc, n)
        for k in FIX.get(n, {}):
            if isinstance(sc.get(k), str):
                sc[k] = unyou(sc[k])
        _bk = WR.F.bkey(n, c.get("hubspot_company_id") or c.get("hsid"))   # one identity: the registry's builder_id
        c["history"] = HIST.get(_bk, [])
        c["lenders"] = LEND.get(_bk)
        c["lend_meta"] = LEND.get(_bk + "#meta")
        c["comps"] = COMPS.get((n, c["project"]), [])
        c["implied"] = IMPLIED.get((n, c["project"]))
        c["others"] = others_of(n, c["project"], c.get("market", ""))
        c["more"] = 0
        if arm != "mine":
            cards.append(c)
        sc.update({k: c[k] for k in ("history", "lenders", "lend_meta", "comps", "implied", "others", "more")})
        sc["hsid"] = hsid if hsid.isdigit() else ""
        # Web presence (Ryan, 2026-12-11, leads call: "these shouldn't be Gmails"): a contact on a personal or ISP address at
        # a builder with a company domain carries "personal email: ask for the company email" on the rep's card
        WR.F.mark_personal_emails(sc.get("contacts"), WR.F.web_presence(n, sc["hsid"] or None, RUN_DATE.isoformat())[0])
        # the prospect's last effort inside 9 months (facts.efforts; Ryan, 2026-12-09: a voicemail is not an engagement)
        _eff = [d for d in _EFF.get(WR.F.bkey(n, sc["hsid"] or None), []) if d >= _EFF_SINCE]
        sc["effort"] = c["effort"] = _eff[-1] if _eff else ""
        sc["snap"] = CSS_.snapshot(sc["history"])
        _slot = SLOTS.get((first.lower(), n)) or {}
        # Ryan, 2026-12-06: the call sheet shows the HubSpot lifecycle stage and only this sequence's attempts
        sc["life"] = LIFE.get(sc["hsid"], "")
        # Our loan check, shown and graded in the Quick check (Ryan, 2026-12-08): the board's, else the Rough slot's screen
        _fl = str(_slot.get("flag") or "").lower()
        sc["loan_check"] = r.get("loan_check") or ("CLEAR" if _slot.get("noLoan") else "NO DATA" if "no mortgage data" in _fl
                           else "UNCLEAR" if "loan screen unsure" in _fl else "LOAN INTEL" if "bank line" in _fl else "not screened")
        if c.get("lock"):
            sc["lock"] = True
        sc["entered"] = _slot.get("entered", "")
        # Mike, 2026-12-21 (Baker Residential): "I made outreach and called ... it's not coming through". A builder dealt
        # again to the same rep within 14 days of leaving starts a new Loop at 0 touches; the card names the attempts from
        # that earlier time in the list, so the rep sees them and the suggested email continues from them.
        sc["prior"] = _prior_entry(first.lower(), n, sc["entered"], sc.get("history") or [])
        sc["loop"] = RK.loop_status(_slot, RUN_DATE) if _slot else {"group": "later", "days_late": 0, "next_label": "", "next_due": ""}
        sc["rank"] = RK.rank_of(_slot or n, _MR_NAME, _MR_KEY)
        if arm == "mine":
            sc.update({"my": True, "myp": MYROW.get(n, {}), "loop": {"group": "mine", "days_late": 0, "next_label": "", "next_due": ""}})
            _ms = (MYROW.get(n) or {}).get("snap") or {}   # the My Projects pull carries the latest call and email dates
            sc["snap"] = {k: max((sc.get("snap") or {}).get(k) or "", _ms.get(k) or "") for k in sorted(set(sc.get("snap") or {}) | set(_ms))}   # sorted: a set's order changes run to run (one build, byte-identical)
            sc["draft"] = _draft(sc, first)
            mine_cards.append(sc)
            continue
        sc["draft"] = _draft(sc, first)
        shared_cards.append(sc)
        hid = (r.get("hs") or "").rstrip("/").split("/")[-1] if r.get("hs") else ""
        arms.append({"date_assigned": "2026-11-30", "rep": rep, "position_in_hand": pos, "board_group": r["group_label"],
                     "builder": n, "project": c["project"], "hubspot_company_id": hid or "not in HubSpot", "arm": arm,
                     "loop_terms": LOOP if arm == "loop" else "what the rep would have done; log every touch",
                     "source": "Ryan's email 'First Focus list for Nov 30th', 2026-11-30 21:07 UTC"})
    cards.sort(key=lambda c: c["bucket"] != "Warm")
    # who to call next (Ryan, 2026-12-04): overdue first (most days late), due today, not started, later; ties by rank
    shared_cards.sort(key=lambda c: (RK.GROUPS.index(c["loop"]["group"]), -int(c["loop"].get("days_late") or 0), c["rank"]))
    SHARED[first.lower()] = (rep, shared_cards + mine_cards)
    # Ryan 2026-12-01: each project on the call sheet carries everything the allocation board shows, with the call-window
    # chart, the project address with a Google Maps link, and today's contacts and HubSpot company mapping.
    page = HEAD.replace("The Rough Allocation Board", f"{rep}'s Call Sheet") + SHEET_BODY.replace("__REP__", M.esc(rep)).replace("__DATA__", json.dumps(cards).replace("</", "<\\/"))
    # --out DIR (the morning run: runs/<today>/call-sheets): a dated copy, so no earlier day's file is overwritten
    _out = _sys_cs.argv[_sys_cs.argv.index("--out") + 1] if "--out" in _sys_cs.argv else L
    os.makedirs(_out, exist_ok=True)
    open(os.path.join(_out, f"{first.lower()}.html"), "w", encoding="utf-8").write(page)
    print(rep, len(cards), "builders;", sum(c["bucket"] == "Warm" for c in cards), "warm")
# The shared call sheet: every rep on one page, Mike first (it lives on what was Mike's link), and the page Ben's old
# link shows. The per-rep files above stay: the briefs step reads its cards from them.
def _pulled_at():
    """'HubSpot as of' = when today's board HubSpot pull was made (runs/<date>/launch/board-hubspot.json), not when the page
    was built: true, and the same on every rebuild of one day's sources (systems plan step 5). No pull today: build time."""
    p_ = os.path.join(ROOT, "runs", RUN_DATE.isoformat(), "launch", "board-hubspot.json")
    try:
        b_ = json.load(open(p_, encoding="utf-8"))
        if b_.get("_date") == RUN_DATE.isoformat() and b_.get("_pulled_at"):
            return _dt.datetime.fromisoformat(b_["_pulled_at"].replace("Z", "+00:00"))
    except (OSError, ValueError):
        pass
    return None


_out = _sys_cs.argv[_sys_cs.argv.index("--out") + 1] if "--out" in _sys_cs.argv else L
_order = [k for k in ("mike", "ben") if k in SHARED] + [k for k in SHARED if k not in ("mike", "ben")]
if _order:
    open(os.path.join(_out, "shared.html"), "w", encoding="utf-8").write(
        CSS_.build(HEAD, SHEET_BODY, [(k, SHARED[k][0], SHARED[k][1]) for k in _order], now=_pulled_at(), extra=EXTRA))
    _pages = {p_["rep"]: p_["url"] for p_ in json.load(open(os.path.join(ROOT, "rules", "rep-pages.json"), encoding="utf-8"))["pages"]}
    if _DN["mike"] in _pages and "ben" in SHARED:
        open(os.path.join(_out, "ben-moved.html"), "w", encoding="utf-8").write(CSS_.moved(HEAD, _DN["ben"], _pages[_DN["mike"]]))
    print("shared call sheet:", ", ".join(f"{SHARED[k][0]} {len(SHARED[k][1])}" for k in _order))
if STATE_SRC.startswith("PICKS"):  # no Rough state yet: the arms record goes in today's run, never an earlier one
    # (CLAUDE.md: "Yesterday's files are never overwritten"; this wrote runs/2026-12-01 until 2026-12-13)
    _arms_dir = os.path.join(ROOT, "runs", RUN_DATE.isoformat())
    os.makedirs(_arms_dir, exist_ok=True)
    with open(os.path.join(_arms_dir, "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(arms[0])); w.writeheader(); w.writerows(arms)
print("arms:", sum(a["arm"] == "loop" for a in arms), "loop,", sum(a["arm"] == "control" for a in arms), "control")
for _rep, _n in MISSING:
    print(f"NOT ON A CALL SHEET: {_n} ({_rep}'s Rough) has no card on the allocation board")
