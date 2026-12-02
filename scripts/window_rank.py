#!/usr/bin/env python3 -I
"""Dry run: rank builders by where they sit in their call window, beside today's master ranking.

Ryan, 2026-11-30: "given these visual call windows, it makes me question the logic of the ranking." A dry run only:
it changes no rule and no list. Reads runs/<date>/candidates.csv (every candidate project) and master-ranking.csv
(today's order, warm, phone, owner); writes runs/<out>/dryruns/window-ranking/window-ranking.csv and .md.

    python3 -I scripts/window_rank.py --date 2026-11-29 --out 2026-11-30 --today 2026-11-30

Call window = the 90 days (Ryan's assumption) before the typical close:
  plat recorded, no homes started: typical first permit = plat + 120 days (39 builder-platted projects of 10 to 70 lots)
  plan filed, plans in review:     typical approval     = filing + 143 days (Charlotte; no n on record)
  building started:                open from the first permit or sale while under half the lots have a permit or sale
Stdlib only.
"""
import argparse, csv, datetime as dt, json, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu
_sf = _ilu.spec_from_file_location("facts", os.path.join(ROOT, "scripts", "facts.py"))
F = _ilu.module_from_spec(_sf); _sf.loader.exec_module(F)
# One home (PLAN.md section 1, 2026-12-02): the window lengths are rules/prioritization.json `call_window`, the logic
# is scripts/facts.py. These names stay for the scripts that import them from here.
PLAT_TO_PERMIT, PLAN_TO_APPROVAL, LEAD, STALE = F.PLAT_TO_PERMIT, F.PLAN_TO_APPROVAL, F.LEAD, F.STALE
GROUPS = F.GROUPS
place = F.place


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    return F.num(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--out", required=True); ap.add_argument("--today", required=True)
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today)
    run = os.path.join(ROOT, "runs", a.date)
    rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    unverified = {u["key"] for u in rules.get("builder_unverified", {}).get("rows", [])}
    old = {r["builder"]: r for r in rd(os.path.join(run, "master-ranking.csv")) if not r["group"].startswith("land")}
    best = {}
    for r in rd(os.path.join(run, "candidates.csv")):
        if r["status"] != "candidate" or r["key"] in unverified:
            continue
        g, k, v = place(r, today)
        cur = best.get(r["builder"])
        if cur is None or (g, k) < (cur[0], cur[1]):
            best[r["builder"]] = (g, k, v, r)
    rows = sorted(best.items(), key=lambda kv: (kv[1][0], kv[1][1], kv[0].lower()))
    out = []
    for i, (b, (g, k, v, r)) in enumerate(rows, 1):
        o = old.get(b, {})
        orank = num(o.get("master_rank"))
        out.append({"window_rank": i, "today_rank": orank if orank is not None else "", "move": (orank - i) if orank else "",
                    "builder": b, "market": f'{r["metro"]} / {r["county"]}', "project": r["project"], "group": GROUPS[g],
                    "verdict": v, "lots": r["lots"], "warm": o.get("warm", ""), "phone_on_record": o.get("phone_on_record", ""),
                    "today_lead_project": o.get("lead_project", ""), "key": r["key"]})
    od = os.path.join(ROOT, "runs", a.out, "dryruns", "window-ranking")
    os.makedirs(od, exist_ok=True)
    with open(os.path.join(od, "window-ranking.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    cnt = Counter(x["group"] for x in out)
    call = [x for x in out if x["phone_on_record"] == "yes"]
    L = [f"# Dry run: ranking by call window ({a.today})", "",
         "Nothing is changed by this file. It re-orders today's master ranking by where each builder sits in its call window.", "",
         "## Builders per group", "", "| Group | Builders | With a phone on record |", "|---|---|---|"]
    for g in GROUPS.values():
        L.append(f"| {g} | {cnt.get(g, 0)} | {sum(1 for x in call if x['group'] == g)} |")
    def table(rs, n):
        t = ["| Window rank | Today | Builder | Project | Group | Where it sits | Phone |", "|---|---|---|---|---|---|---|"]
        for x in rs[:n]:
            t.append(f"| {x['window_rank']} | {x['today_rank'] or 'not ranked'} | {x['builder']} | {x['project']} | {x['group']} | {x['verdict']} | {x['phone_on_record'] or 'not checked'} |")
        return t
    L += ["", "## Top 40 by window", ""] + table(out, 40)
    movers = sorted([x for x in out if x["move"] != ""], key=lambda x: x["move"])
    L += ["", "## Biggest drops (ranked high today, outside a window)", ""] + table(movers, 12)
    L += ["", "## Biggest rises", ""] + table(movers[::-1], 12)
    lead_changed = [x for x in out if x["today_lead_project"] and x["today_lead_project"] != x["project"]]
    L += ["", f"Lead project changes for {len(lead_changed)} builders (the project with the best window, not the highest score)."]
    with open(os.path.join(od, "window-ranking.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"{len(out)} builders; " + "; ".join(f"{g}: {cnt.get(g, 0)}" for g in GROUPS.values()))
    print(f"lead project changes: {len(lead_changed)}; wrote {od}")


if __name__ == "__main__":
    main()
