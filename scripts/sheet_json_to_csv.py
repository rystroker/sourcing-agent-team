#!/usr/bin/env python3 -I
"""Convert raw get_values JSON parts (data/sheet-<date>/raw/*.json) into CSVs.

Usage: python3 -I scripts/sheet_json_to_csv.py data/sheet-YYYY-MM-DD
Stdlib only. Pads short rows to the header width, checks headers and counts.
"""
import csv, glob, json, os, sys
from collections import Counter

EXPECTED_HEADERS = {
    "projects": ["type","metro","county","project","builder","builder_entity","stage",
                 "entered_stage_on","months_in_stage","acres","lots","homes_permitted",
                 "homes_sold","style","site_code","parcel_apn","address","lat","lon",
                 "land_use","tract_of_site","note","builder_projects_in_list"],
    "builders": ["builder","metros","builder_type","counties","projects_10_75","active_10_75",
                 "projects_land","projects_lots_planned_platted","projects_building",
                 "projects_stalled","projects_sold_out","projects_built_out_inactive",
                 "homes_land","homes_lots_planned_platted","homes_building","homes_stalled",
                 "homes_inventory_total","pct_land","pct_lots_planned_platted","pct_building",
                 "pct_stalled","projects_all","lots_all","first_year","last_year","excluded"],
    "definitions": None,
}

def convert(snapdir, name):
    parts = sorted(glob.glob(os.path.join(snapdir, "raw", f"{name}-*.json")))
    if not parts:
        print(f"{name}: no raw parts found"); return 0
    rows = []
    for i, p in enumerate(parts):
        with open(p, encoding="utf-8") as f:
            v = json.load(f)
        if not isinstance(v, list) or not all(isinstance(r, list) for r in v):
            sys.exit(f"{p}: not an array of arrays")
        print(f"  {os.path.basename(p)}: {len(v)} rows")
        rows.extend(v)
    header = [h.strip() for h in rows[0]]
    exp = EXPECTED_HEADERS.get(name)
    if exp:
        if header != exp:
            print(f"  HEADER MISMATCH for {name}:\n   got {header}\n   exp {exp}")
            sys.exit(2)
        width = len(exp)
    else:
        width = max(len(r) for r in rows)
    out = os.path.join(snapdir, f"{name}.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows[1:]:
            r = [str(c) for c in r]
            if len(r) > width:
                sys.exit(f"{name}: row wider than header: {r[:3]}...")
            w.writerow(r + [""] * (width - len(r)))
    n = len(rows) - 1
    print(f"{name}: wrote {n} data rows -> {out}")
    if name == "projects":
        recs = [dict(zip(header, r + [""] * (width - len(r)))) for r in rows[1:]]
        print("  type values:", dict(Counter(x["type"] for x in recs)))
        print("  stage values:", dict(Counter(x["stage"] for x in recs)))
        print("  metro values:", dict(Counter(x["metro"] for x in recs)))
        keys = Counter(f'{x["site_code"]}|{x["builder"]}' for x in recs)
        dups = sum(1 for k, c in keys.items() if c > 1)
        print(f"  site_code|builder keys: {len(keys)} distinct, {dups} duplicated")
    if name == "builders":
        recs = [dict(zip(header, r + [""] * (width - len(r)))) for r in rows[1:]]
        print("  excluded non-blank:", sum(1 for x in recs if x["excluded"].strip()))
        print("  distinct builders:", len({x["builder"] for x in recs}))
    return n

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = sys.argv[1]
    for name in ("projects", "builders", "definitions"):
        convert(d, name)
