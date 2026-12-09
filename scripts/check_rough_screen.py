#!/usr/bin/env python3
"""Fail when a builder that could fill a Rough slot has no loan screen (Ryan, 2026-12-01).

    python3 -I scripts/check_rough_screen.py --date 2026-12-01 [--run-dir DIR]

Reads runs/<date>/call-list.csv (and rough-state.json when it holds slots). Exit 1 on a finding. Stdlib only.
"""
import argparse, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); ap.add_argument("--run-dir", default=""); ap.add_argument("--warm-list", default=os.path.join(ROOT, "research", "warm", "warm-ranked.csv"))
a = ap.parse_args()
run = a.run_dir or os.path.join(ROOT, "runs", a.date)
cl = list(csv.DictReader(open(os.path.join(run, "call-list.csv"), newline="", encoding="utf-8")))
if "loan_screened" not in (cl[0] if cl else {}):
    print("call-list.csv has no loan_screened column (built before 2026-12-01): cannot check"); sys.exit(1)
screened = {r["builder"]: r["loan_screened"] for r in cl}
bad = []
# every builder rough.py would take, warm list included, must show a screen on the call list
for c in rough.load_candidates(os.path.join(run, "call-list.csv"), a.warm_list if os.path.exists(a.warm_list) else None):
    if screened.get(c["builder"], "no") in ("no", ""):
        bad.append(f"candidate for a slot, not screened: {c['builder']}")
for r in cl:
    if r["section"] == "ranked" and r["loan_screened"] == "no":
        bad.append(f"ranked, not screened: {r['builder']}")
# the automatic refill takes only builders with a project in its call window (Ryan, 2026-11-30)
win = {r["builder"]: r.get("call_window", "") for r in cl}
if cl and "call_window" in cl[0]:
    for c in rough.load_candidates(os.path.join(run, "call-list.csv"), a.warm_list if os.path.exists(a.warm_list) else None):
        if win.get(c["builder"], "in window") != "in window":
            bad.append(f"candidate for a slot, not in a call window: {c['builder']}")
import facts as _RF   # the Rough through facts.py (systems plan step 6)
st = _RF.rough_state(os.path.basename(run.rstrip(os.sep)))
if st:
    for tag, rep in (st.get("reps") or {}).items():
        for s in rep.get("slots", []):
            if s.get("builder") and screened.get(s["builder"]) == "no":
                bad.append(f"{tag} slot {s.get('slot')}: {s['builder']} not screened")
# a builder in a county with no mortgage records may rank, but only with its flag (Ryan, 2026-12-01)
for r in cl:
    if r["loan_screened"] == "no data" and "no mortgage data" not in r.get("flag", ""):
        bad.append(f"no mortgage data but not flagged: {r['builder']}")
for b in bad: print(b)
n = lambda k: sum(1 for v in screened.values() if v == k)
print(f"rough screen check: {len(bad)} finding(s); {n('yes')} screened, {n('unsure')} screened but unsure, "
      f"{n('no')} not screened, {n('no data')} flagged no mortgage data, {n('')} not applicable")
sys.exit(1 if bad else 0)
