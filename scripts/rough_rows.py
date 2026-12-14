#!/usr/bin/env python3 -I
"""Every Rough slot's project row is in today's candidates.csv (Ryan, 2026-12-14: the morning run held both apps).

A builder dealt from the Radar (an NL- lead) has its project row only in the candidates of the day it was loaded. On a
later day the board said "Out of scope: no live project" and the call sheet showed no card (Speight Built, Skyline Home
Builders, Evans Coghill Homes, loaded 2026-12-11). carry(date) appends to runs/<date>/candidates.csv, once, the row of
each filled Rough slot that is missing, taken from the newest earlier run that has it (key = site_code|builder, else
builder + project). Only today's file is written; earlier runs are read. Every reader of candidates.csv (the board,
the call sheets, the funnel) then sees the same rows.

    python3 -I scripts/rough_rows.py --date D      (make_launch_sheets.py also calls carry() first)
    python3 -I scripts/rough_rows.py --test
Stdlib only."""
import argparse, csv, glob, json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = "carried: Rough slot project (rough_rows.py)"


def _keys(r):
    sc, b, p = (r.get("site_code") or "").strip(), (r.get("builder") or "").strip(), (r.get("project") or "").strip()
    return {k for k in ((f"{sc}|{b}" if sc else ""), f"bp:{b}|{p}") if k and k != "bp:|"}


def carry(date, root=ROOT):
    """-> list of builders whose row was carried into runs/<date>/candidates.csv."""
    run = os.path.join(root, "runs", date)
    cp, sp = os.path.join(run, "candidates.csv"), os.path.join(run, "rough-state.json")
    if not (os.path.exists(cp) and os.path.exists(sp)):
        return []
    rows = list(csv.DictReader(open(cp, encoding="utf-8")))
    if not rows:
        return []
    cols = list(rows[0])
    have = set().union(*(_keys(r) for r in rows))
    want = {}
    for rep in (json.load(open(sp, encoding="utf-8")).get("reps") or {}).values():
        for s in rep.get("slots") or []:
            if s.get("status") not in ("filled", "locked") or not s.get("builder"):
                continue
            k = {x for x in ((s.get("key") or ""), f"bp:{s['builder']}|{s.get('project') or ''}") if x}
            if not (k & have):
                want[frozenset(k)] = s["builder"]
    added = []
    for old in sorted(glob.glob(os.path.join(root, "runs", "*", "candidates.csv")), reverse=True):
        if not want:
            break
        if os.path.basename(os.path.dirname(old)) >= date:
            continue
        for r in csv.DictReader(open(old, encoding="utf-8")):
            hit = next((k for k in want if k & _keys(r)), None)
            if hit:
                r = {c: r.get(c, "") for c in cols}
                if "flags" in r:
                    r["flags"] = ((r["flags"] + "; ") if r["flags"] else "") + NOTE + f" from {os.path.basename(os.path.dirname(old))}"
                rows.append(r); added.append(want.pop(hit))
    if added:
        with open(cp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    carry_loans(date, root)
    return added


def carry_loans(date, root=ROOT):
    """A carried project keeps its loan screen: its decisions-loan.csv row comes from the newest earlier run that has it,
    when today's file has none (the screen keeps its own checked date, so the re-check clock still runs). -> keys."""
    run = os.path.join(root, "runs", date)
    cp, dp = os.path.join(run, "candidates.csv"), os.path.join(run, "decisions-loan.csv")
    if not (os.path.exists(cp) and os.path.exists(dp)):
        return []
    carried = {(r.get("key") or "").strip() for r in csv.DictReader(open(cp, encoding="utf-8")) if NOTE in (r.get("flags") or "")}
    dl = list(csv.DictReader(open(dp, encoding="utf-8")))
    if not dl:
        return []
    cols = list(dl[0])
    need = carried - {(r.get("key") or "").strip() for r in dl} - {""}
    got = []
    for old in sorted(glob.glob(os.path.join(root, "runs", "*", "decisions-loan.csv")), reverse=True):
        if not need:
            break
        if os.path.basename(os.path.dirname(old)) >= date:
            continue
        for r in csv.DictReader(open(old, encoding="utf-8")):
            k = (r.get("key") or "").strip()
            if k in need:
                dl.append({c: r.get(c, "") for c in cols}); need.discard(k); got.append(k)
    if got:
        with open(dp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(dl)
    return got


def self_test():
    root = tempfile.mkdtemp()
    cols = ["key", "builder", "project", "site_code", "status", "flags"]
    def put(d, rows):
        os.makedirs(os.path.join(root, "runs", d), exist_ok=True)
        with open(os.path.join(root, "runs", d, "candidates.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    put("2026-12-11", [{"key": "NL-1|Speight Built", "builder": "Speight Built", "project": "Brixley", "site_code": "NL-1", "status": "ranked", "flags": ""}])
    put("2026-12-14", [{"key": "S-9|Other", "builder": "Other", "project": "X", "site_code": "S-9", "status": "ranked", "flags": ""}])
    for d_, rs_ in (("2026-12-11", [{"key": "NL-1|Speight Built", "decision": "CLEAR"}]), ("2026-12-14", [{"key": "S-9|Other", "decision": "CLEAR"}])):
        with open(os.path.join(root, "runs", d_, "decisions-loan.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["key", "decision"]); w.writeheader(); w.writerows(rs_)
    json.dump({"reps": {"mike": {"slots": [{"status": "filled", "builder": "Speight Built", "project": "Brixley", "key": "NL-1|Speight Built"},
                                           {"status": "filled", "builder": "Other", "project": "X", "key": "S-9|Other"},
                                           {"status": "open"}]}}},
              open(os.path.join(root, "runs", "2026-12-14", "rough-state.json"), "w"))
    old = open(os.path.join(root, "runs", "2026-12-11", "candidates.csv")).read()
    a1 = carry("2026-12-14", root)
    a2 = carry("2026-12-14", root)   # idempotent
    rows = list(csv.DictReader(open(os.path.join(root, "runs", "2026-12-14", "candidates.csv"))))
    ok = [a1 == ["Speight Built"], a2 == [], len(rows) == 2, NOTE in rows[-1]["flags"],
          open(os.path.join(root, "runs", "2026-12-11", "candidates.csv")).read() == old,   # the old run untouched
          "NL-1|Speight Built" in open(os.path.join(root, "runs", "2026-12-14", "decisions-loan.csv")).read()]   # its screen came too
    print("rough_rows self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    got = carry(a.date)
    print(f"rough rows: {len(got)} carried into runs/{a.date}/candidates.csv" + (f" ({', '.join(got)})" if got else ""))
