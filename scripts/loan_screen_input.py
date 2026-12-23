#!/usr/bin/env python3 -I
"""Write runs/<date>/loan-screen-input.csv: the tier 1-3 ranked candidates the agent must screen
in Elementix, minus keys already decided in data/decisions-cache.json.

    python3 -I scripts/loan_screen_input.py --date 2026-11-27
"""
import argparse, csv, datetime as dt, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def seed_loan_decisions(run_dir):
    """If run_dir has no decisions-loan.csv, copy the most recent earlier run's (never overwrites). Prints one line."""
    import shutil
    dst = os.path.join(run_dir, "decisions-loan.csv")
    if os.path.exists(dst): return
    runs_ = os.path.dirname(os.path.normpath(run_dir)); this = os.path.basename(os.path.normpath(run_dir))
    prev = sorted(d for d in os.listdir(runs_) if d < this and os.path.exists(os.path.join(runs_, d, "decisions-loan.csv")))
    if prev:
        shutil.copyfile(os.path.join(runs_, prev[-1], "decisions-loan.csv"), dst)
        print(f"seeded {os.path.relpath(dst, ROOT)} from runs/{prev[-1]}/decisions-loan.csv (no decisions-loan.csv in today's run dir)")
ap = argparse.ArgumentParser(); ap.add_argument("--date", default=dt.date.today().isoformat())
ap.add_argument("--call-list", default="", help="call-list.csv: screen its ranked + needs-a-person rows instead of tiers 1-3")
ap.add_argument("--run-dir", default=""); ap.add_argument("--out", default="")
ap.add_argument("--method", default="v2", help="cache entries with a lower method version are re-screened")
ap.add_argument("--no-prev", action="store_true", help="do not skip keys already decided in the previous run's decisions-loan.csv")
a = ap.parse_args()
rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
ls = rules["loan_screen"]
cp = os.path.join(ROOT, "data", "decisions-cache.json")
cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
rows = list(csv.DictReader(open(os.path.join(a.run_dir or os.path.join(ROOT, "runs", a.date), "candidates.csv"), newline="", encoding="utf-8")))
if a.call_list:
    # screen every row the call list would rank or hold for a person (any tier), in list order
    cl = list(csv.DictReader(open(a.call_list, newline="", encoding="utf-8")))
    want = [r["key"] for r in cl if r["section"] in ("ranked", "needs a person")]
    bykey = {x["key"]: x for x in rows if x["is_builder_best"] == "1"}
    sel = [bykey[k] for k in want if k in bykey]
else:
    sel = [x for x in rows if x["section"] == "ranked" and x["tier"] in ("1", "2", "3")]
sel = [x for x in sel if x["county"].strip() not in ls["counties_without_mortgage_data"]]
# keys already decided (any decision, unsure included) in the most recent earlier run's decisions-loan.csv at this method
# (script fix 2026-11-28: unsure rows were re-listed every day because the cache holds only keep / drop)
rd_ = a.run_dir or os.path.join(ROOT, "runs", a.date)
seed_loan_decisions(rd_)
prev_done, prev_name = set(), ""
if not a.no_prev:
    runs_ = os.path.join(ROOT, "runs"); this = os.path.basename(os.path.normpath(rd_))
    for d in sorted((d for d in os.listdir(runs_) if d < this and os.path.exists(os.path.join(runs_, d, "decisions-loan.csv"))), reverse=True)[:1]:
        prev_name = d
        for r in csv.DictReader(open(os.path.join(runs_, d, "decisions-loan.csv"), newline="", encoding="utf-8")):
            if (r.get("method") or "v1") >= a.method: prev_done.add(r["key"])
def cached(x):
    c = cache.get(x["key"], {}).get("loan")
    return (bool(c) and c.get("method", "v1") >= a.method) or x["key"] in prev_done
skipped = [x for x in sel if cached(x)]
sel = [x for x in sel if not cached(x)]
import sys; sys.path.insert(0, os.path.join(ROOT, "scripts")); import facts
# read_from = the Elementix dateStart: filing date minus loan_screen.read_from_months_before_filing (D-105)
cols = ["key","tier","builder","builder_entity","metro","county","state","project","site_code","type","entered_date_iso","read_from","lots_n","parcel_apn","address","lat","lon"]
out = a.out or os.path.join(ROOT, "runs", a.date, "loan-screen-input.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
    for x in sel:
        x["read_from"] = facts.loan_read_from(x.get("entered_date_iso") or "")
        x["state"] = ls.get("state_by_county", {}).get(x["county"].strip(), ls["state_by_metro"][x["metro"].strip()])
        w.writerow(x)
print(f"{len(sel)} rows to screen ({len(skipped)} already decided: cache or {prev_name or 'no previous'} decisions-loan.csv) -> {os.path.relpath(out, ROOT)}")
