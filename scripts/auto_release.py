#!/usr/bin/env python3
"""Auto-Pool (Ryan, 2026-12-23, Job 1: "all leads that pass through the gates end up in the Allocation pool"; "a process
that the sales manager never has to fix"; "These are fixes that can happen immediately"): the rule approvals and the lead
ids the Data refresh releases by itself.

data/registry/auto-approvals.csv (append-only, one row per lead; this module is its one writer):
  id, builder, approved_on (first day the gate engine put it at "your approval"), released_on (the day a release doc was
  written for it; blank until then).
load_approved.approved_calls records into it and reads it, so a rule approval never flips off when the next gate run moves
the lead past "your approval" (Systems Engineer review, 2026-12-23).

A lead is released at most once by the rule: --ids lists rule-approved leads with no released_on, whose newest gate step is
not "Pool", not held, and that have no HubSpot Lead in data/hubspot-writes.csv. After the refresh writes the release doc,
--mark records released_on, so refresh and release never re-fire each other.

  python3 -I scripts/auto_release.py --date 2026-12-23            # JSON {"on": bool, "ids": [...]}
  python3 -I scripts/auto_release.py --date 2026-12-23 --mark <id> [<id> ...]
  python3 -I scripts/auto_release.py --test
"""
import argparse, csv, json, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
LEDGER = os.path.join(ROOT, "data", "registry", "auto-approvals.csv")
COLS = ["id", "builder", "approved_on", "released_on"]


def on(rules):
    return bool((rules.get("fixes", {}).get("auto_pool") or {}).get("on"))


def ledger(path=None):
    path = path or LEDGER
    if not os.path.exists(path):
        return {}
    return {r["id"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}


def _write(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        for r in rows.values():
            w.writerow({k: r.get(k, "") for k in COLS})


def record(items, path=None):
    """items: (id, builder, day). Adds ids not yet in the ledger; never changes an existing row. Returns the count added."""
    path = path or LEDGER
    L = ledger(path)
    new = 0
    for i, b, d in items:
        if i not in L:
            L[i] = {"id": i, "builder": b, "approved_on": d, "released_on": ""}
            new += 1
    if new:
        _write(L, path)
    return new


def mark(ids, day, path=None):
    path = path or LEDGER
    L = ledger(path)
    for i in ids:
        if i in L and not L[i]["released_on"]:
            L[i]["released_on"] = day
    _write(L, path)


def with_lead():
    p = os.path.join(ROOT, "data", "hubspot-writes.csv")
    if not os.path.exists(p):
        return set()
    return {r["key"] for r in csv.DictReader(open(p, encoding="utf-8")) if (r.get("lead_id") or "").strip()}


def pick(gate_rows, led, have_lead):
    step = {r["id"]: r.get("step", "") for r in gate_rows}
    return sorted(i for i, a in led.items()
                  if not a["released_on"] and i in step and step[i] != "Pool" and not str(step[i]).startswith("held")
                  and i not in have_lead)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--mark", nargs="*")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.csv")
            ok = record([("a", "A", "2026-12-23"), ("b", "B", "2026-12-23"), ("c", "C", "2026-12-23")], p) == 3
            ok &= record([("a", "A", "2026-12-24")], p) == 0 and ledger(p)["a"]["approved_on"] == "2026-12-23"
            g = [{"id": "a", "step": "paid lookup"}, {"id": "b", "step": "Pool"}, {"id": "c", "step": "held: timely"}]
            ok &= pick(g, ledger(p), set()) == ["a"]            # approval survives the step moving on; Pool and held skip
            ok &= pick(g, ledger(p), {"a"}) == []                # a lead with a HubSpot Lead is never released again
            mark(["a"], "2026-12-23", p)
            ok &= pick(g, ledger(p), set()) == []                # released once, never again
            ok &= on({"fixes": {"auto_pool": {"on": True}}}) and not on({})
        print("auto_release self-test " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if a.mark is not None:
        mark(a.mark, a.date)
        print(f"marked {len(a.mark)} released on {a.date}")
        return 0
    rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    if not on(rules):
        print(json.dumps({"on": False, "ids": []}))
        return 0
    import load_approved as LA
    LA.approved_calls(a.date)   # records today's "your approval" leads in the ledger
    gp = os.path.join(ROOT, "runs", a.date, "gates.json")
    rows = json.load(open(gp, encoding="utf-8")).get("rows", []) if os.path.exists(gp) else []
    print(json.dumps({"on": True, "ids": pick(rows, ledger(), with_lead())}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
