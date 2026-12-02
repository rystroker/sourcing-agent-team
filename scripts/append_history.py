#!/usr/bin/env python3 -I
"""Add HubSpot history (emails, calls, meetings on the company) for builders the rolling refill added to a Rough after
runs/2026-12-02/builder-history.csv was built. Reads runs/<date>/raw/refill/ (search results saved from the HubSpot
connector), appends rows for the named builders only, never duplicates an id. Stdlib only.
Usage: python3 -I scripts/append_history.py 2026-12-02"""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = sys.argv[1]
RAW = os.path.join(ROOT, "runs", DATE, "raw", "refill")
OUT = os.path.join(ROOT, "runs", DATE, "builder-history.csv")
CO = {"36267256757": "City Choice Homes", "29285186464": "Northway Homes", "59044887659": "America Intownhomes"}
OWN = {"81820750": "Michael Lipman", "404745642": "Ben Conte", "488628763": "Christopher Hubler", "551358022": "Audley Clarke",
       "85613306": "Daniele Colbertaldo", "522778524": "Ryan Stroker", "476339788": "Michael MacNeil", "476339787": "Reezaan Bharwani",
       "209839906": "Russell Schmidt", "209826715": "Umang Shah", "201271298": "Kyle Beyer"}
rows = []
# Northway emails, newest 200 (search result saved as JSON)
for r in json.load(open(os.path.join(RAW, "emails-northway.json"), encoding="utf-8"))["results"]:
    p = r["properties"]
    rows.append({"builder": "Northway Homes", "company_id": "29285186464", "date": p["hs_timestamp"][:10], "kind": "email",
                 "direction": "in" if p.get("hs_email_direction") == "INCOMING_EMAIL" else "out",
                 "who": OWN.get(p.get("hubspot_owner_id") or "", ""), "what": p.get("hs_email_subject") or "", "outcome": "", "id": str(r["id"])})
for r in csv.DictReader(open(os.path.join(RAW, "emails-extra.tsv"), encoding="utf-8"), delimiter="\t"):
    rows.append({"builder": CO[r["company"]], "company_id": r["company"], "date": r["date"], "kind": "email", "direction": "in" if r["dir"] == "i" else "out",
                 "who": OWN.get(r["owner"], ""), "what": r["subject"], "outcome": "", "id": r["id"]})
for r in csv.DictReader(open(os.path.join(RAW, "calls-meetings.tsv"), encoding="utf-8"), delimiter="\t"):
    rows.append({"builder": CO[r["company"]], "company_id": r["company"], "date": r["date"], "kind": r["kind"], "direction": r["dir"],
                 "who": OWN.get(r["owner"], ""), "what": r["what"], "outcome": r["outcome"], "id": r["id"]})
have = list(csv.DictReader(open(OUT, encoding="utf-8")))
seen = {(h["builder"], h["id"]) for h in have}
new = [r for r in rows if (r["builder"], r["id"]) not in seen]
new.sort(key=lambda r: r["date"], reverse=True)
with open(OUT, "a", newline="", encoding="utf-8") as f:
    csv.DictWriter(f, fieldnames=list(have[0])).writerows(new)
from collections import Counter
print("appended", len(new), dict(Counter(r["builder"] for r in new)))
