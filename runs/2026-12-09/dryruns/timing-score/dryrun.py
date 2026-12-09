"""Dry run (Ryan, 2026-12-09, "a"): replace the recency factor (newest filing first) with a timing factor read from the
call window placement (scripts/facts.py window()). Weights unchanged. Writes report.md beside this file; touches no rules.
  timing = 1.0 in the window (group 1)
         = 1 - days_to_open/180, floor 0.3, before it opens (group 4)
         = 1 - days_past/365, floor 0, past it (group 2)
         = recency as today for Building homes rows (group 3; no window)
         = 0 otherwise (group 5: no date, stale)"""
import csv, datetime as dt, importlib.util as u, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sp = u.spec_from_file_location("facts", os.path.join(ROOT, "scripts", "facts.py")); F = u.module_from_spec(sp); sp.loader.exec_module(F)
D = "2026-12-09"; T = dt.date.fromisoformat(D)
W = json.load(open(os.path.join(ROOT, "rules", "prioritization.json")))["priority_score"]["weights"]
cand = {r["key"]: r for r in csv.DictReader(open(os.path.join(ROOT, "runs", D, "candidates.csv")))}
mr = list(csv.DictReader(open(os.path.join(ROOT, "runs", D, "master-ranking.csv"))))
plat_on = F.plat_dates()
def timing(r):
    c = cand.get(r["key"])
    if not c: return None, "no candidate row"
    import re
    g, k, v = F.window(c, T, plat_on)
    if g == 3: return None, v                       # Building homes: no window, recency as today
    if g == 5: return 0.0, v                        # no date on record, or over 12 months
    past = re.search(r"(\d+) days past", v)        # the bar's LATE zone: decays from the window's end
    if past: return max(0.0, 1 - int(past.group(1)) / 365), v
    appr = re.search(r"plan approved \S+ \((\d+) days ago\)", v)   # approval was the window's end: LATE since
    if appr: return max(0.0, 1 - int(appr.group(1)) / 365), v
    op = re.search(r"opens (\d{4}-\d{2}-\d{2})", v)
    if op: return max(0.3, 1 - (dt.date.fromisoformat(op.group(1)) - T).days / 180), v
    return 1.0, v                                   # CALL NOW
rows = []
for r in mr:
    if not r.get("score"): continue
    f = lambda x: float(x or 0)
    t, v = timing(r)
    rec = f(r["recency"]); new_t = rec if t is None else t
    s_new = f(r["score"]) - W["recency"] * rec + W["recency"] * new_t
    rows.append(dict(rank=int(r["master_rank"]), builder=r["builder"], status=r["status"][:38], filed=r["filed"], group=r["group"],
                     old=f(r["score"]), recency=rec, timing=round(new_t, 2), new=round(s_new, 3), window=v[:70]))
groups = []
for r in rows:
    if r["group"] not in groups: groups.append(r["group"])
new_order = []
for g in groups:   # the master order keeps its groups; only the score inside a group changes
    new_order += sorted([r for r in rows if r["group"] == g], key=lambda r: -r["new"])
for i, r in enumerate(new_order, 1): r["new_rank"] = i
moved = sorted(rows, key=lambda r: -abs(r["rank"] - r["new_rank"]))
L = [f"# Timing score dry run, {D}", "", f"Rows scored: {len(rows)}. Weights unchanged (recency/timing {W['recency']}).", "",
     "## New top 20", "", "| New | Old | Builder | Status | Filed | Recency | Timing | Window (facts) |", "|---|---|---|---|---|---|---|---|"]
for r in new_order[:20]:
    L.append(f"| {r['new_rank']} | {r['rank']} | {r['builder']} | {r['status']} | {r['filed']} | {r['recency']:.2f} | {r['timing']:.2f} | {r['window']} |")
L += ["", "## Biggest moves", "", "| Builder | Old | New | Timing | Window |", "|---|---|---|---|---|"]
for r in moved[:15]:
    L.append(f"| {r['builder']} | {r['rank']} | {r['new_rank']} | {r['timing']:.2f} | {r['window']} |")
top_old = {r["builder"] for r in rows if r["rank"] <= 30}; top_new = {r["builder"] for r in new_order[:30]}
L += ["", f"Top 30: {len(top_old & top_new)} stay; in: {sorted(top_new - top_old)}; out: {sorted(top_old - top_new)}"]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "report.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L[:30])); print(L[-1])
for r in rows:
    if r["builder"] in ("GFO Home","GARMAN HOMES LLC","STONEMANOR HOMES","Robuck Homes","Sangster Investments"): print("  check:", r["builder"], r["rank"], r["new_rank"], r["timing"], r["window"])
