#!/usr/bin/env python3 -I
"""Which leads may get a paid Elementix contact unlock today (Ryan, 2026-12-09: "Buy contacts only leads that have their
loan check cleared (except for land deals currently that don't have an address - until keenan gives us APN etc, Then
Option B" = up to 25 a day). Rules: rules/prioritization.json placement.unlock_loan_results and
the daily cap has one home, .claude/guardrails.json capped.Elementix.per_day, enforced by scripts/tool_guard.py.

A lead is on the queue only when all of these hold:
  - it is a live lead (not held by our checks, not already worked);
  - no phone or email on Keenan's tab, in HubSpot or from an earlier Elementix lookup;
  - its loan check result is one of placement.unlock_loan_results (CLEAR, or NO ADDRESS: a plan-stage lead with no
    address until Keenan adds the APN or lat/long).
Before any unlock, the free re-read still runs first (release.md 2b): get_contact_status, then get_contact_info.

    python3 -I scripts/unlock_queue.py --date 2026-12-10      writes runs/<date>/unlock-queue.csv, prints the count
    python3 -I scripts/unlock_queue.py --test
Stdlib only."""
import argparse, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402  one home: a contact already in HubSpot (facts.in_hubspot)
P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
PL = P["intake"]["placement"]
COLS = ["order", "id", "builder", "project", "metro", "window", "loan", "suggest", "why"]


def newest(pattern, date):
    c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern))) if p.split(os.sep)[-2] <= date]
    return c[-1] if c else None


def facts_loans():
    p = os.path.join(ROOT, "data", "verify", "facts.csv")
    return {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def found_contacts(date):
    ids = set()
    for p in glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv")):
        if p.split(os.sep)[-2] <= date:
            ids |= {r["id"] for r in csv.DictReader(open(p, encoding="utf-8")) if F.has_contact(r)}
    return ids


def queue(rows, facts, have, allowed, in_hs=lambda r: False, web=lambda r: "unknown"):
    out = []
    for r in rows:
        if r.get("suggest") == "Hold" or r.get("placed") == "Allocation":
            continue
        if r.get("phone") or r.get("email") or r["id"] in have or in_hs(r):
            continue
        f = facts.get(r["id"], {})
        if (f.get("has_contact") or "").strip().lower() in ("yes", "true", "1"):
            continue
        loan = r.get("loan") if r.get("loan") not in ("", "Not run", None) else (f.get("loan_result") or "Not run")
        if loan not in allowed:
            continue
        out.append({"id": r["id"], "builder": r.get("builder", ""), "project": r.get("project", ""), "metro": r.get("metro", ""),
                    "window": r.get("window", ""), "_order": int(r.get("order") or 9), "_web": F.web_last(web(r)), "loan": loan, "suggest": r.get("suggest", ""),
                    "why": "no contact on record; loan " + loan + {"NO ADDRESS": " (no address: plan stage, waiting on Keenan's APN)",
                                                                   "NO DATA": " (Wake County: no mortgage records; last in line)"}.get(loan, "")})
    # the list's order is the priority (Ryan, 2026-12-09: "we would deprioritize no data"): CLEAR, NO ADDRESS, then NO DATA
    # web: a builder with no website (only freemail, no company domain) sorts last inside its loan and window group
    # (Ryan, 2026-12-10; rules intake.web_presence: a fact that lowers rank, never a gate)
    by = {"loan": lambda x: allowed.index(x["loan"]), "window": lambda x: x["_order"], "web": lambda x: x["_web"], "builder": lambda x: x["builder"]}
    out.sort(key=lambda x: tuple(by[k](x) for k in PL.get("unlock_order", ["loan", "window", "builder"])))   # rules intake.placement
    for i, x in enumerate(out, 1):
        x.pop("_order", None); x.pop("_web", None)
        x["order"] = i
    return out


def self_test():
    rows = [{"id": "a", "suggest": "Verify", "loan": "CLEAR", "phone": False, "email": False},
            {"id": "b", "suggest": "Verify", "loan": "NO ADDRESS", "phone": False, "email": False},
            {"id": "c", "suggest": "Verify", "loan": "UNCLEAR", "phone": False, "email": False},
            {"id": "d", "suggest": "Hold", "loan": "CLEAR", "phone": False, "email": False},
            {"id": "e", "suggest": "Verify", "loan": "CLEAR", "phone": True, "email": False},
            {"id": "f", "suggest": "Verify", "loan": "Not run", "phone": False, "email": False},
            {"id": "g", "suggest": "Verify", "loan": "Not run", "phone": False, "email": False}]
    rows.append({"id": "h", "suggest": "Verify", "loan": "NO DATA", "phone": False, "email": False})
    q = queue(rows, {"g": {"loan_result": "CLEAR"}}, set(), ["CLEAR", "NO ADDRESS", "NO DATA"])
    got = [x["id"] for x in q]
    assert got == ["a", "g", "b", "h"], got
    two = [{"id": i, "builder": i, "suggest": "Verify", "loan": "CLEAR", "order": 1} for i in ("nw", "ok", "un")]
    q = queue(two, {}, set(), ["CLEAR"], web=lambda r: {"nw": "no", "ok": "yes"}.get(r["id"], "unknown"))
    assert [x["id"] for x in q] == ["ok", "un", "nw"] or "web" not in PL.get("unlock_order", []), [x["id"] for x in q]
    assert "_web" not in q[0]
    print("unlock_queue self-test: 2 passed (only loan-cleared or no-address leads without a contact; no website sorts last in its group)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    # a view of runs/<date>/leads.json (scripts/leads.py, which calls queue() above: the rule's one home)
    lp = os.path.join(ROOT, "runs", a.date, "leads.json")
    if not os.path.exists(lp):
        print(f"no runs/{a.date}/leads.json: run scripts/leads.py --date {a.date} first"); return 1
    q = sorted((x["unlock_row"] for x in json.load(open(lp, encoding="utf-8"))["leads"] if x.get("unlock")), key=lambda r: r["order"])
    d = os.path.join(ROOT, "runs", a.date)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "unlock-queue.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(q)
    n = json.load(open(os.path.join(ROOT, ".claude", "guardrails.json"), encoding="utf-8"))["capped"]["Elementix"]["per_day"]
    print(f"{len(q)} leads may get a contact unlock (loan {' or '.join(PL['unlock_loan_results'])}, no contact anywhere); "
          f"up to {n} unlocks today; runs/{a.date}/unlock-queue.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
