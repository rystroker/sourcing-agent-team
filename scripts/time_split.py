#!/usr/bin/env python3 -I
"""Rough vs Corral time per rep, deterministic, no model. Stdlib only.

Usage:  python3 -I scripts/time_split.py --date 2026-11-30
Window: the 5 business days before the run date (the day before the run is the last one).
Activity: the Scoreboard's raw HubSpot pulls (runs/<date>/scoreboard-raw: K1 sent emails, K2 outbound calls). Calls and
emails are counted per logged record. Call minutes only when the K2 pull carries hs_call_duration, else "not on record".
Meetings: HubSpot M1 groups by day with no company, so meetings cannot be placed on a builder: "not on record".
Classes (a record is placed by its company id):
  Rough  = a builder in the rep's rough-state.json (a current slot or one that left), on or after its entry date
  Corral = a builder on research/warm/warm-population.csv (--warm), or that left a Rough by engaging
  Other  = any other company (not placed: HubSpot lifecycle is not joined here)
Share = Rough / (Rough + Corral + Other) of logged activity, against the prospecting share in rules/assumptions.md A14
(55% now, 65% from 2027-04-01, 75% from 2027-07-01). No Rough state (no approved allocation yet) = Rough "not on record".
Writes runs/<date>/time-split.md and time-split.json (--out-dir to redirect).
"""
import argparse, csv, json, os, re, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough as R


def target(today, path):
    """-> (pct, text) from assumptions A14."""
    for ln in open(path, encoding="utf-8"):
        if ln.startswith("| A14"):
            now = int(re.search(r"(\d+)% now", ln).group(1))
            pct = now
            for p, d in re.findall(r"(\d+)% from (\d{4}-\d{2}-\d{2})", ln):
                if today >= date.fromisoformat(d):
                    pct = int(p)
            return pct, f"{pct}% (assumptions A14)"
    return None, "not on record (A14 missing)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--raw", default=None)
    ap.add_argument("--state", default=None, help="default: the run's rough-state.json, else the latest approved earlier one")
    ap.add_argument("--warm", default=os.path.join(ROOT, "research", "warm", "warm-population.csv"))
    ap.add_argument("--assumptions", default=os.path.join(ROOT, "rules", "assumptions.md"))
    a = ap.parse_args()
    today = date.fromisoformat(a.date)
    run = a.run_dir or os.path.join(ROOT, "runs", a.date)
    out = a.out_dir or run
    os.makedirs(out, exist_ok=True)
    start, end = R.sub_bd(today, 5), R.sub_bd(today, 1)
    acts, status = R.load_activity(a.raw or os.path.join(run, "scoreboard-raw"))
    st = None
    if a.state:   # a file named on the command line (dry runs)
        st = json.load(open(a.state, encoding="utf-8")) if os.path.exists(a.state) else None
    else:         # today's view, else the newest approved earlier one, through facts.py (systems plan step 6)
        st = R.F.rough_state(a.date, approved=True) or R.F.rough_state(a.date, exact=False, before=True, approved=True)
    corral_ids = set()
    if os.path.exists(a.warm):
        corral_ids = {r["company_id"] for r in csv.DictReader(open(a.warm, newline="", encoding="utf-8")) if r.get("company_id")}
    tgt, tgt_txt = target(today, a.assumptions)
    res = {"date": a.date, "window": [start.isoformat(), end.isoformat()], "activity_status": status, "target": tgt_txt, "reps": {}}
    for tag, (name, oid) in R.REPS.items():
        rough_map, eng = {}, set()
        if st:
            for s in st["reps"].get(tag, {}).get("slots", []) + st["reps"].get(tag, {}).get("exited", []):
                if s.get("company_id"):
                    ent = s.get("entered") or s.get("loop_start") or s.get("locked_on")   # a locked slot (engaged, check due) has no entered date
                    if ent:
                        rough_map[s["company_id"]] = ent
                    if str(s.get("reason", "")).startswith("engaged") or s.get("status") == "locked":
                        eng.add(s["company_id"])
        c = {k: {"calls": 0, "emails": 0, "minutes": 0.0, "dur_known": False} for k in ("rough", "corral", "other")}
        if acts is not None:
            for e in acts:
                if e["rep"] != tag or not (start <= e["date"] <= end) or e["texted"]:
                    continue
                cid = e["company_id"]
                if st and cid in rough_map and e["date"] >= R.parse_day(rough_map[cid]):
                    k = "rough"
                elif cid in corral_ids or cid in eng:
                    k = "corral"
                else:
                    k = "other"
                c[k]["calls" if e["kind"] == "call" else "emails"] += 1
                if e["kind"] == "call" and e["duration_min"] is not None:
                    c[k]["minutes"] += e["duration_min"]; c[k]["dur_known"] = True
        tot = sum(v["calls"] + v["emails"] for v in c.values())
        r = {"name": name, "counts": c, "total_activities": tot, "rough_share_pct": None, "gap_points": None, "note": ""}
        if acts is None:
            r["note"] = "activity not on record: " + status
        elif status != "ok":
            r["note"] = "activity incomplete: " + status
        elif not st:
            r["note"] = "Rough not on record (no approved allocation yet)"
        elif tot:
            r["rough_share_pct"] = round(100.0 * (c["rough"]["calls"] + c["rough"]["emails"]) / tot)
            if tgt is not None:
                r["gap_points"] = r["rough_share_pct"] - tgt
        else:
            r["note"] = "no logged activity in the window"
        res["reps"][tag] = r
    json.dump(res, open(os.path.join(out, "time-split.json"), "w"), indent=1, sort_keys=True)
    L = [f"## Rough vs Corral time, {a.date}", "",
         f"Window {start} to {end} (5 business days). Prospecting share target {tgt_txt}. Activity: {status}. Meetings: not on record by builder (HubSpot M1 has no company). "
         "Other = logged on companies that are neither in the Rough nor known Corral (lifecycle not joined).", "",
         "| Rep | Rough calls / emails | Corral calls / emails | Other calls / emails | Rough call min | Corral call min | Rough share | vs target |", "|---|---|---|---|---|---|---|---|"]
    for tag, r in res["reps"].items():
        c = r["counts"]
        mins = lambda k: f"{c[k]['minutes']:.0f}" if c[k]["dur_known"] else "not on record"
        share = f"{r['rough_share_pct']}%" if r["rough_share_pct"] is not None else "not on record"
        gap = f"{r['gap_points']:+d} points" if r["gap_points"] is not None else "not on record"
        cell = lambda k: f"{c[k]['calls']} / {c[k]['emails']}" if acts is not None else "not on record"
        L.append(f"| {r['name']} | {cell('rough')} | {cell('corral')} | {cell('other')} | {mins('rough')} | {mins('corral')} | {share} | {gap} |")
        if r["note"]:
            L.append(f"| | {r['note']} | | | | | | |")
    L += ["", "Flag any rep more than 10 points off for two weeks running (Strategist, Friday note); this file holds one window only.", ""]
    open(os.path.join(out, "time-split.md"), "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L[:12]))


if __name__ == "__main__":
    main()
