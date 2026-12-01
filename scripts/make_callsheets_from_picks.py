#!/usr/bin/env python3 -I
"""Rebuild Ben's and Mike's call sheets from the approved allocation (Ryan's email "First Focus list for Nov 30th",
2026-11-30 21:07 UTC). Cards come from the allocation board (runs/2026-11-30/launch/allocation.html, Keenan's 30 Nov
sheet), in the order the email lists them. Split-test arm per rules/prioritization.json hand_growth: "alternating Loop /
Control by entry order per rep" (entry order = the email's order; first = Loop). Writes runs/2026-11-30/launch/ben.html,
mike.html and runs/2026-12-01/cadence-arms.csv. Stdlib only."""
import csv, importlib.util, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(ROOT, "runs", "2026-11-30", "launch")
sp = importlib.util.spec_from_file_location("mls", os.path.join(ROOT, "scripts", "make_launch_sheets.py"))
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
PICKS = {
    "Ben Conte": ["NEW HOME INC LLC", "Stoneworks", "JR Homes", "PRECISION CUSTOM HOMES & RENOVATIONS", "Hopper Communities",
                  "Concept 8 Llc", "TRIPLE A HOMES INC", "DESIGNER CONSTRUCTION", "Niblock Homes"],
    "Mike Lipman": ["Ascot Homes", "WEAVER HOMES", "Rock Service Station, LLC", "DURHAM BUILDING CO LLC", "BUILD RALEIGH, LLC",
                    "Massengill Design-Build", "Caruso Homes", "Baker Residential", "RiverWILD", "PresPro Homes & Neighborhoods"]}
BUL = """function bul(){document.querySelectorAll("#file .row>div:last-child").forEach(el=>{if(el.querySelector("div,ul,a,button,b"))return;const parts=el.innerHTML.split(/(?<=[.!?])\\s+(?=[A-Z<])/).map(x=>x.trim()).filter(Boolean);if(parts.length<3)return;el.innerHTML=`<ul style="margin:0;padding-left:18px">${parts.map(x=>`<li>${x}</li>`).join("")}</ul>`})}
const _file=file;file=function(){_file();bul()};
"""
# Ryan 2026-12-01: a bare LLC with no builder behind it is filtered out until it maps to a builder.
DROPPED = {"Rock Service Station, LLC": "bare LLC, no builder found behind it (Ryan, 2026-12-01)"}
ALIAS = {"Mike": ["Michael Lipman", "Michael"]}  # HubSpot names Mike as Michael Lipman
LOOP = "6 attempts in 15 business days, at least 3 logged calls, 2 to 3 business days apart"
s = open(os.path.join(L, "allocation.html"), encoding="utf-8").read()
HEAD = s[:s.index('<div class="top">')]
SHEET_BODY = open(os.path.join(ROOT, "scripts", "callsheet_body.html"), encoding="utf-8").read()
i = s.find("const D=") + 8
D, _ = json.JSONDecoder().raw_decode(s[i:])
by = {r["sheet_builder"]: r for r in D}
# Project addresses: Keenan's sheet (newest snapshot). Plats carry a street address or a point; plans filed carry none,
# so the map link searches the project name in its county (labelled as a search, never as an address).
import glob as _g, urllib.parse as _u
_snap = sorted(_g.glob(os.path.join(ROOT, "data", "sheet-*", "projects.csv")))[-1]
SHEET = {}
for _r in csv.DictReader(open(_snap, encoding="utf-8")):
    SHEET.setdefault((_r["builder"], _r["project"]), _r)
TX = {"Harris", "Montgomery", "Fort Bend", "Brazoria", "Galveston", "Williamson", "Travis", "Hays", "Waller", "Liberty", "Chambers"}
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
    q = f"{project}, {county} County, {st}"
    return f"Not on record (plan filed). Map searches the project name in {county} County, {st}", "https://www.google.com/maps/search/?api=1&query=" + _u.quote(q)
# HubSpot company each pick maps to, and owner changes made today (runs/2026-12-01/hubspot-writes.csv)
HSNAME, HSOWNER = {}, {}
for _w in csv.DictReader(open(os.path.join(ROOT, "runs", "2026-12-01", "hubspot-writes.csv"), encoding="utf-8")):
    if _w["object"] == "company":
        HSNAME[_w["id"]] = _w["name"]; HSOWNER[_w["id"]] = _w["owner"].replace("Mike Lipman", "Michael Lipman")
    elif _w["object"] == "company owner":
        HSNAME[_w["id"]] = _w["name"]; HSOWNER[_w["id"]] = _w["owner"].split("->")[-1].split("(")[0].strip().replace("Mike Lipman", "Michael Lipman")
    elif _w["object"] == "contact" and "existing" in _w["associated_to"]:
        _m = re.match(r"company (\d+) \(existing (.+)\)", _w["associated_to"])
        if _m: HSNAME.setdefault(_m.group(1), _m.group(2))
arms = []
for rep, names in PICKS.items():
    first = rep.split()[0]
    cards = []
    for pos, n in enumerate(names, 1):
        if n in DROPPED:
            continue  # arms stay as first assigned: entry order in the email
        r = by.get(n)
        if r is None:
            raise SystemExit(f"not on the board: {n}")
        arm = "loop" if pos % 2 else "control"
        c = dict(r)
        c["bucket"] = "Warm" if r.get("kept") == first else "Rough"
        tag = ("Split test: Loop. Work it with the HubSpot sequence: " + LOOP + "." if arm == "loop"
               else "Split test: Control. Work it your own way, and log every attempt.")
        c["heads"] = " ".join(t for t in (tag, r.get("heads") or "") if t)
        c["contacts"] = [k for k in r["contacts"] if k.get("phone") or k.get("email")] or r["contacts"]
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
        c["addr"], c["map"] = place_of(n, r["project"], r.get("market", ""))
        hsid = (r.get("hs") or "").rstrip("/").split("/")[-1]
        if hsid in HSNAME:
            c["hs_name"] = HSNAME[hsid]
        if hsid in HSOWNER:
            c["owner"] = HSOWNER[hsid]
        c["others"] = [dict(o, map=place_of(n, o["name"], r.get("market", ""))[1]) for o in r.get("others", [])]
        cards.append(c)
        hid = (r.get("hs") or "").rstrip("/").split("/")[-1] if r.get("hs") else ""
        arms.append({"date_assigned": "2026-11-30", "rep": rep, "position_in_hand": pos, "board_group": r["group_label"],
                     "builder": n, "project": r["project"], "hubspot_company_id": hid or "not in HubSpot", "arm": arm,
                     "loop_terms": LOOP if arm == "loop" else "what the rep would have done; log every touch",
                     "source": "Ryan's email 'First Focus list for Nov 30th', 2026-11-30 21:07 UTC"})
    cards.sort(key=lambda c: c["bucket"] != "Warm")
    # Ryan 2026-12-01: each project on the call sheet carries everything the allocation board shows, with the call-window
    # chart, the project address with a Google Maps link, and today's contacts and HubSpot company mapping.
    page = HEAD.replace("The Rough Allocation Board", f"{rep}'s Call Sheet") + SHEET_BODY.replace("__REP__", M.esc(rep)).replace("__DATA__", json.dumps(cards).replace("</", "<\\/"))
    open(os.path.join(L, f"{first.lower()}.html"), "w", encoding="utf-8").write(page)
    print(rep, len(cards), "builders;", sum(c["bucket"] == "Warm" for c in cards), "warm")
os.makedirs(os.path.join(ROOT, "runs", "2026-12-01"), exist_ok=True)
with open(os.path.join(ROOT, "runs", "2026-12-01", "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(arms[0])); w.writeheader(); w.writerows(arms)
print("arms:", sum(a["arm"] == "loop" for a in arms), "loop,", sum(a["arm"] == "control" for a in arms), "control")
