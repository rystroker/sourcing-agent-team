#!/usr/bin/env python3 -I
"""Record a hand-checked HubSpot match in runs/<date>/decisions-hubspot.csv without blanking fields by hand.

    python3 -I scripts/adjudicate_hubspot.py --date 2026-11-28 --builder "Pacesetter Homes" \
        --decision match --confidence 0.9 --company-id 39337849150 --why "Pacesetter Homes Texas, Pflugerville TX"
    python3 -I scripts/adjudicate_hubspot.py --date 2026-11-28 --builder "Cannon Village TMT LP" \
        --decision "no match" --confidence 0.8 --why "candidates share only a generic word"

For "match" it looks the company up in the newest data/hubspot/companies-*.csv and fills name, lifecycle, owner,
last-contacted, open deals and the drop (engaged-or-later or open deal) exactly as match_hubspot.py does; for
"no match" / "unsure" it blanks the company fields and the drop. Sets adjudicated=yes and writes
"adjudicated by agent: <why>" into reason. match_hubspot.py keeps adjudicated rows on a re-run. No HubSpot
calls; stdlib only.
"""
import argparse, csv, datetime as dt, glob, json, os
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--date", default=dt.date.today().isoformat())
ap.add_argument("--builder", required=True); ap.add_argument("--decision", required=True, choices=["match", "no match", "unsure"])
ap.add_argument("--confidence", required=True, type=float); ap.add_argument("--why", required=True)
ap.add_argument("--company-id", default="")
ap.add_argument("--companies", default=""); ap.add_argument("--deals", default="")
a = ap.parse_args()
rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8")); hs = rules["hubspot"]
path = os.path.join(ROOT, "runs", a.date, "decisions-hubspot.csv")
rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
cols = list(rows[0].keys()) if rows else []
if "adjudicated" not in cols: cols.append("adjudicated")
hit_rows = [r for r in rows if r["builder"] == a.builder]
if not hit_rows: raise SystemExit(f"no row for builder {a.builder!r} in {path}")
comp_path = a.companies or sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "companies-*.csv")))[-1]
deal_path = a.deals or (sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "builder-deals-*.csv"))) or [""])[-1]
fields = ["hubspot_company_id", "hubspot_name", "lifecyclestage", "lifecycle_label", "owner", "notes_last_contacted", "open_deals", "drop"]
vals = {k: "" for k in fields}
if a.decision == "match":
    if not a.company_id: raise SystemExit("--company-id is required for a match")
    c = next((c for c in csv.DictReader(open(comp_path, newline="", encoding="utf-8")) if c["hs_object_id"] == a.company_id), None)
    if not c: raise SystemExit(f"company {a.company_id} not in {comp_path}")
    od = defaultdict(list)
    for d in (csv.DictReader(open(deal_path, newline="", encoding="utf-8")) if deal_path else []):
        if d["dealstage"] not in hs["closed_deal_stages"] and d.get("company_id"): od[d["company_id"]].append(f'{d["dealname"]} (stage {d["dealstage"]})')
    st = c["lifecyclestage"]
    vals.update(hubspot_company_id=c["hs_object_id"], hubspot_name=" ".join(c["name"].split()), lifecyclestage=st,
                lifecycle_label=hs["lifecycle_labels"].get(st, st) if st else "", owner=hs["owners"].get(c["hubspot_owner_id"], c["hubspot_owner_id"]),
                notes_last_contacted=c.get("notes_last_contacted", ""), open_deals=" | ".join(od.get(c["hs_object_id"], [])),
                drop="hubspot_engaged_or_later" if st in hs["engaged_or_later"] else ("hubspot_open_deal" if od.get(c["hs_object_id"]) else ""))
for r in hit_rows:
    r.update(vals); r["decision"] = a.decision; r["confidence"] = a.confidence
    r["reason"] = f"adjudicated by agent: {a.why}"; r["adjudicated"] = "yes"
with open(path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
print(f"adjudicated {len(hit_rows)} row(s) for {a.builder}: {a.decision} {a.confidence}" + (f" -> {vals['hubspot_name']} ({vals['lifecycle_label']}), drop={vals['drop'] or 'none'}" if a.decision == "match" else ""))
