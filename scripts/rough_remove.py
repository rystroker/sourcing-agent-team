#!/usr/bin/env python3 -I
"""Take named builders out of a rep's Rough on Ryan's word, keeping the record. Stdlib only, no model.

    python3 -I scripts/rough_remove.py --date 2026-12-03 --builder "TruForge Homes" --builder "DIO Custom Homes" \
        --quote "Ryan's exact words"

Edits runs/<date>/rough-state.json in place (the same day's state, as with Ryan's 2026-12-02 Northway change): each
named builder's slot goes back to open, and the builder is listed in that rep's "removed" list (rep, slot, entered,
removed_on, Ryan's words). Removed is not an exit: the builder can be picked again, by Ryan or by the refill once it is
back on. Ryan's own seed picks are refused unless --allow-seed. Then rough-status.md and cadence-arms.csv are rewritten
from the edited state, so the one home and its mirrors agree.
"""
import argparse, csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough as R
from datetime import date


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--builder", action="append", required=True)
    ap.add_argument("--quote", required=True, help="Ryan's exact words")
    ap.add_argument("--allow-seed", action="store_true")
    ap.add_argument("--why", default="", help="typed reason, e.g. returned_to_pool (Ryan, 2026-12-10: the 20 auto-filled builders go back to the Allocation Pool)")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    p = R.F.rough_view_path(a.date)   # today's view, through facts.py (systems plan step 6)
    st = R.F.rough_state(a.date)
    seed = json.load(open(os.path.join(ROOT, "rules", "rough-seed.json"), encoding="utf-8"))
    seeded = {s["builder"] for r in seed["reps"].values() for s in r.get("slots", []) if s.get("builder")}
    want, done = set(a.builder), set()
    for tag, rep in st["reps"].items():
        for s in rep["slots"]:
            b = s.get("builder")
            if s.get("status") != "filled" or b not in want:
                continue
            if b in seeded and not a.allow_seed:
                sys.exit(f"{b} is one of Ryan's own picks (rules/rough-seed.json); pass --allow-seed only on his word")
            rep.setdefault("removed", []).append({"builder": b, "company_id": s.get("company_id"), "slot": s["slot"],
                                                  "entered": s.get("entered"), "touches": s.get("touches", 0),
                                                  "removed_on": a.date, "by": "Ryan Stroker", "quote": a.quote,
                                                  **({"why": a.why} if a.why else {})})
            n = s["slot"]
            s.clear(); s.update({"slot": n, "status": "open", "vacated_on": a.date})
            done.add(b)
    missing = want - done
    if missing:
        sys.exit("not in any Rough on " + a.date + ": " + ", ".join(sorted(missing)) + " (nothing changed)")
    for tag in st.get("today", {}):
        st["today"][tag]["filled"] = [b for b in st["today"][tag].get("filled", []) if b not in done]
    st.setdefault("flags", []).append(f"removed on Ryan's word ({a.date}): " + ", ".join(sorted(done)))
    json.dump(st, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
    import rough_events as RE   # the change is recorded in the funnel log, the one record (systems plan step 6)
    print(f"{len(RE.record(st, a.date, src=f'runs/{a.date}/rough-state.json (rough_remove.py)'))} Rough changes recorded in data/events/funnel.csv")
    R.write_status(os.path.join(run, "rough-status.md"), st, date.fromisoformat(a.date))
    arms = [{"date_assigned": s.get("entered") or a.date, "rep": R.sb.REPS[t][0] if t in R.sb.REPS else t,
             "position_in_hand": s.get("slot"), "builder": s["builder"], "project": s.get("project", ""),
             "hubspot_company_id": s.get("company_id") or "not in HubSpot", "arm": s.get("arm", ""),
             "refill": "yes" if s.get("refill") else "no", "source": "rough-state.json (rough.py)"}
            for t in st["reps"] for s in st["reps"][t]["slots"] if s.get("status") == "filled"]
    with open(os.path.join(run, "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(arms[0])); w.writeheader(); w.writerows(arms)
    for t, rep in st["reps"].items():
        print(f"  {t}: {sum(1 for s in rep['slots'] if s['status'] == 'filled')}/{rep.get('allowed') or R.F.rough_size()} filled")
    print("removed: " + ", ".join(sorted(done)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
