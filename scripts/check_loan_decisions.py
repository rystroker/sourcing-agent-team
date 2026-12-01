#!/usr/bin/env python3
"""Check a loan-screen decisions file before the Call List build reads it (a Worker's output is checked by code).

    python3 -I scripts/check_loan_decisions.py runs/<date>/decisions-loan.csv [more files]

Exit 1 on any finding. Stdlib only; reads, never writes.
"""
import csv, sys
NEED = ["key", "builder", "decision", "confidence", "reason", "source", "method"]
bad = []
for p in sys.argv[1:]:
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
    for c in NEED:
        if rows and c not in rows[0]:
            bad.append(f"{p}: missing column {c}")
    seen = set()
    for n, r in enumerate(rows, 2):
        w = f"{p}:{n} {r.get('builder', '?')}"
        if r.get("key") in seen: bad.append(f"{w}: duplicate key")
        seen.add(r.get("key"))
        if "|" not in (r.get("key") or ""): bad.append(f"{w}: key is not site_code|builder")
        if r.get("decision") not in ("keep", "drop", "unsure"): bad.append(f"{w}: decision '{r.get('decision')}'")
        try:
            assert 0 <= float(r.get("confidence") or "x") <= 1
        except (ValueError, AssertionError):
            bad.append(f"{w}: confidence '{r.get('confidence')}' is not a number from 0 to 1")
        v = (r.get("lots_financed") or "").strip()   # build_call_list.py does int() on it
        if v and not v.isdigit(): bad.append(f"{w}: lots_financed must be a whole number or blank, got '{v[:50]}'")
        bf = (r.get("bank_facilities") or "").strip().lower()   # any other text becomes a "bank line in metro" flag for the rep
        if bf.startswith(("not checked", "unknown", "tbd")): bad.append(f"{w}: bank_facilities '{bf[:40]}' is not a facility; leave it blank")
        if (r.get("loan_kind") or "") not in ("", "construction", "lot_or_land", "bank_line", "unsure"): bad.append(f"{w}: loan_kind '{r.get('loan_kind')}'")
        if (r.get("still_open") or "") not in ("", "yes", "no", "unknown"): bad.append(f"{w}: still_open '{r.get('still_open')}'")
        if r.get("decision") == "drop" and not (r.get("mortgage_detail") or "").strip(): bad.append(f"{w}: a drop with no mortgage_detail")
        if not (r.get("reason") or "").strip(): bad.append(f"{w}: no reason")
    print(f"{p}: {len(rows)} rows")
for b in bad: print(b)
print(f"loan decisions check: {len(bad)} finding(s)")
sys.exit(1 if bad else 0)
