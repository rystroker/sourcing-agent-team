#!/usr/bin/env python3 -I
"""The Elementix refresh queue for the board's Priority projects (Ryan, 2026-12-03: "Make sure that Elementix is added
to that daily refresh when Priority Projects are added"). Rule: rules/prioritization.json loan_screen.refresh.

    python3 -I scripts/board_loan_queue.py --date 2026-12-03 [--check]

Reads the run's board (runs/<date>/launch/allocation.html: each Priority card's lead project key) and the loan screen
(runs/<date>/decisions-loan.csv). Writes runs/<date>/loan-refresh-queue.csv: every Priority project that needs an
Elementix check now, and why. --check exits 1 while a Priority project has no usable screen (new, or counted but not
read); unsure and stale-clear rows are listed for re-checking but do not fail. Stdlib only; no connector call.
"""
import argparse, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
LS = RULES["loan_screen"]
RF = LS["refresh"]["value"]
NO_DATA = set(LS["counties_without_mortgage_data"])
SHALLOW = re.compile(r"rows not read|not placed", re.I)


def board(run):
    p = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(p):
        return []
    s = open(p, encoding="utf-8").read()
    i = s.find("const D=")
    return json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else []


def checked_on(d):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", d.get("source") or "")
    return dt.date.fromisoformat(m.group(1)) if m else None


def queue(date, run=None):
    today = dt.date.fromisoformat(date)
    run = run or os.path.join(ROOT, "runs", date)
    dp = os.path.join(run, "decisions-loan.csv")
    dl = {r["key"].strip(): r for r in csv.DictReader(open(dp, encoding="utf-8"))} if os.path.exists(dp) else {}
    cp = os.path.join(run, "candidates.csv")
    county = {r["key"]: r["county"].strip() for r in csv.DictReader(open(cp, encoding="utf-8"))} if os.path.exists(cp) else {}
    out = []
    for c in board(run):
        if c.get("band") not in (1, 1.3, 1.4, 1.5, 1.6):
            continue
        k = (c.get("key") or "").strip()
        if county.get(k) in NO_DATA:
            continue
        d = dl.get(k)
        why, blocking = "", False
        if not d:
            why, blocking = "new to Priority: no Elementix screen on record", True
        elif RF.get("shallow_is_unscreened") and d.get("decision") == "unsure" and SHALLOW.search(d.get("reason") or "") \
                and not (d.get("mortgage_detail") or "").strip():
            why, blocking = "loans counted but not read", True
        else:
            on = checked_on(d)
            age = (today - on).days if on else None
            if d.get("decision") == "unsure" and (age is None or age >= RF["unsure_recheck_days"]):
                why = f"unsure: re-check every {RF['unsure_recheck_days']} day(s); last checked {on or 'not on record'}"
            elif d.get("decision") in ("keep", "drop") and (age is None or age >= RF["clear_recheck_days"]):
                why = f"last checked {on or 'not on record'}: re-check after {RF['clear_recheck_days']} days"
        if why:
            out.append({"builder": c["sheet_builder"], "key": k, "project": c.get("project", ""), "group": c.get("group_label", ""),
                        "county": county.get(k, ""), "why": why, "blocking": "yes" if blocking else "no"})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    q = queue(a.date)
    p = os.path.join(ROOT, "runs", a.date, "loan-refresh-queue.csv")
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["builder", "key", "project", "group", "county", "why", "blocking"])
        w.writeheader()
        w.writerows(q)
    nb = sum(r["blocking"] == "yes" for r in q)
    print(f"{len(q)} Priority project(s) to check in Elementix ({nb} with no usable screen); {os.path.relpath(p, ROOT)}")
    for r in q:
        print(f"  {r['builder']} · {r['project']} · {r['why']}")
    return 1 if (a.check and nb) else 0


if __name__ == "__main__":
    sys.exit(main())
