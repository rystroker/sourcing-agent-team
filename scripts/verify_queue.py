#!/usr/bin/env python3
"""The Verify rule, every morning, on every lead on Leads to Triage (Ryan, 2026-12-09: "Is it setup such that any new
filing that Keenan adds to his worksheet, will run the new logic and flow to the suggested approve?" then "a": a one-time
backfill, then only new or changed leads each morning, no cap).

One store of facts per lead: data/verify/facts.csv (the columns scripts/verify_rule.py reads, plus fingerprint and
gathered_on). A lead needs facts when it has none, or when its fingerprint (stage, date, lots, address, builder on
Keenan's tab) changed since they were gathered.

  python3 -I scripts/verify_queue.py --date D --todo            # runs/D/verify/todo.csv: leads that need facts
  python3 -I scripts/verify_queue.py --date D --merge FILE      # add gathered facts (same columns) to the store
  python3 -I scripts/verify_queue.py --date D --verdicts        # rule over every current lead with facts -> runs/D/verify/verdicts.csv
  python3 -I scripts/verify_queue.py --test
Then scripts/lead_triage.py reads the verdicts (a Verify lead the rule passes moves to Suggest approve).
Stdlib only."""
import argparse, csv, hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "data", "verify", "facts.csv")
FACT_COLS = ["id", "builder", "loan_result", "hs_lifecycle", "hs_owner", "hs_engaged", "hs_lost_deal", "hs_owner_left",
             "builder_role", "product", "stage_is_plan_or_plat", "lots_found", "has_contact", "source"]
COLS = FACT_COLS + ["fingerprint", "gathered_on"]
TODO_COLS = ["id", "builder", "project", "county", "metro", "stage", "date", "lots", "address", "builder_confidence",
             "builder_basis", "target_fit", "phone", "email", "hubspot_id", "suggest", "why"]


def fingerprint(r):
    s = "|".join(str(r.get(k) or "").strip().lower() for k in ("builder", "stage", "date", "lots", "address"))
    return hashlib.md5(s.encode()).hexdigest()[:12]


def leads(date, placed=False):
    """Current triage leads (not yet placed on Allocation or back on the Radar for a contact); placed=True keeps every
    triage lead, so a placed lead's rule verdict is re-decided each run and an approval the gate withdraws is withdrawn."""
    p = os.path.join(ROOT, "runs", date, "lead-triage.json")
    rows = json.load(open(p, encoding="utf-8"))["rows"]
    return [r for r in rows if placed or r.get("placed") not in ("Allocation", "Needs contact")]


def store():
    if not os.path.exists(STORE):
        return {}
    return {r["id"]: r for r in csv.DictReader(open(STORE, encoding="utf-8"))}


def save(S):
    os.makedirs(os.path.dirname(STORE), exist_ok=True)
    w = csv.DictWriter(open(STORE, "w", newline="", encoding="utf-8"), fieldnames=COLS, extrasaction="ignore")
    w.writeheader()
    w.writerows(sorted(S.values(), key=lambda r: r["id"]))


def todo(L, S):
    out = []
    for r in L:
        s = S.get(r["id"])
        if not s:
            out.append((r, "no facts yet"))
        elif s.get("fingerprint") and s["fingerprint"] != fingerprint(r):
            out.append((r, f"changed since {s.get('gathered_on', '')}"))
    return out


def flat(v):
    return "; ".join(map(str, v)) if isinstance(v, list) else ("" if v is None else v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--todo", action="store_true")
    ap.add_argument("--merge")
    ap.add_argument("--verdicts", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    L = leads(a.date)
    by = {r["id"]: r for r in L}
    S = store()
    if a.merge:
        n = 0
        for f in csv.DictReader(open(a.merge, encoding="utf-8")):
            r = by.get(f["id"])
            if r is None:
                continue
            S[f["id"]] = {**{c: f.get(c, "") for c in FACT_COLS}, "fingerprint": fingerprint(r), "gathered_on": a.date}
            n += 1
        save(S)
        print(f"merged {n} fact rows into {os.path.relpath(STORE, ROOT)} ({len(S)} leads with facts)")
    if a.todo:
        T = todo(L, S)
        os.makedirs(os.path.join(ROOT, "runs", a.date, "verify"), exist_ok=True)
        p = os.path.join(ROOT, "runs", a.date, "verify", "todo.csv")
        w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8"), fieldnames=TODO_COLS, extrasaction="ignore")
        w.writeheader()
        for r, why in T:
            w.writerow({**{k: flat(r.get(k)) for k in TODO_COLS}, "why": why})
        print(f"{len(T)} of {len(L)} triage leads need facts -> {os.path.relpath(p, ROOT)}")
    if a.verdicts:
        d = os.path.join(ROOT, "runs", a.date, "verify")
        os.makedirs(d, exist_ok=True)
        fp = os.path.join(d, "facts-today.csv")
        w = csv.DictWriter(open(fp, "w", newline="", encoding="utf-8"), fieldnames=FACT_COLS, extrasaction="ignore")
        w.writeheader()
        have = [S[r["id"]] for r in leads(a.date, placed=True) if r["id"] in S]
        w.writerows(have)
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "verify_rule.py"), "--facts", fp, "--date", a.date,
                        "--out", os.path.join(d, "verdicts.csv")], check=True, stdout=subprocess.DEVNULL)
        print(f"verdicts for {len(have)} of {len(L)} triage leads -> runs/{a.date}/verify/verdicts.csv "
              f"({len(L) - len(have)} still need facts)")


def self_test():
    r = {"id": "x", "builder": "B", "stage": "Plan filed", "date": "2026-12-01", "lots": "10", "address": "1 Main"}
    S = {"x": {"id": "x", "fingerprint": fingerprint(r), "gathered_on": "2026-12-09"}}
    assert todo([r], S) == []
    assert todo([r], {})[0][1] == "no facts yet"
    assert todo([dict(r, stage="Plat recorded")], S)[0][1].startswith("changed")
    print("verify_queue self-test: 3 passed")


if __name__ == "__main__":
    main()
