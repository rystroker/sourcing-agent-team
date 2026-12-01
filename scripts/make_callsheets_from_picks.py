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
LOOP = "6 attempts in 15 business days, at least 3 logged calls, 2 to 3 business days apart"
s = open(os.path.join(L, "allocation.html"), encoding="utf-8").read()
i = s.find("const D=") + 8
D, _ = json.JSONDecoder().raw_decode(s[i:])
by = {r["sheet_builder"]: r for r in D}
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
            t = re.sub(rf"\b{first}'s\b", "your", t or "")
            t = re.sub(rf"^{first}\b(?! Stout)", "You", t)
            t = re.sub(rf"\b{first}\b(?! Stout)", "you", t)
            # UX Lead 2026-12-01: sentence starts capitalised, "attempt" not "touch", no orphan "him", no internal source names
            t = re.sub(r"\btouch\b", "attempt", t).replace(" Check with him before calling.", "").replace("Check with him before calling.", "")
            t = t.replace("via Elementix", "from public records")
            return re.sub(r"(^|[.!?]\s+)(you|your)\b", lambda m: m.group(1) + m.group(2).capitalize(), t)
        c["note"], c["heads"] = you(c.get("note")), you(c["heads"])
        for k in ("spoke", "attempt"):
            if c.get(k):
                c[k] = dict(c[k], gist=you(c[k].get("gist")), who=re.sub(rf"\b{first}\b", "you", c[k].get("who", "") or ""))
        cards.append(c)
        hid = (r.get("hs") or "").rstrip("/").split("/")[-1] if r.get("hs") else ""
        arms.append({"date_assigned": "2026-11-30", "rep": rep, "position_in_hand": pos, "board_group": r["group_label"],
                     "builder": n, "project": r["project"], "hubspot_company_id": hid or "not in HubSpot", "arm": arm,
                     "loop_terms": LOOP if arm == "loop" else "what the rep would have done; log every touch",
                     "source": "Ryan's email 'First Focus list for Nov 30th', 2026-11-30 21:07 UTC"})
    cards.sort(key=lambda c: c["bucket"] != "Warm")
    page = M.TEMPLATE.replace("__REP__", M.esc(rep)).replace("__DATA__", json.dumps(cards).replace("</", "<\\/"))
    # Ryan 2026-11-30: copy longer than two sentences is bullets
    page = page.replace("list();file();\n</script>", BUL + "list();file();\n</script>")
    page = page.replace("county records (30 Nov)", "county records (Keenan's sheet, 30 Nov)")
    open(os.path.join(L, f"{first.lower()}.html"), "w", encoding="utf-8").write(page)
    print(rep, len(cards), "builders;", sum(c["bucket"] == "Warm" for c in cards), "warm")
os.makedirs(os.path.join(ROOT, "runs", "2026-12-01"), exist_ok=True)
with open(os.path.join(ROOT, "runs", "2026-12-01", "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(arms[0])); w.writeheader(); w.writerows(arms)
print("arms:", sum(a["arm"] == "loop" for a in arms), "loop,", sum(a["arm"] == "control" for a in arms), "control")
