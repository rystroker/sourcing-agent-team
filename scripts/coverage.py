#!/usr/bin/env python3 -I
"""Coverage count (D-091 rule 5; Ryan, 2026-12-21: "any time new leads are loaded, I need to be able to wake up in the
morning, with each and every one of them processed and run through all gates").

Every row of the gate run is in exactly one state:
  ready      past every check: your approval, the Pool, with a rep, or a HubSpot / contact step that has an owner
  held       stopped at a gate with a reason (the reason is the hold; a later check that did not run is not owed)
  waiting    passed the free gates and waits on a named owner (Ryan's call, Keenan, Trevor and Keenan's rule)
  unrun      passed the free gates and a check never ran: the state this count exists to catch
and every record of the newest Market Data load has a row in the gate run or a labeled drop by the prioritizer.

    python3 -I scripts/coverage.py --date 2026-12-21     writes runs/<date>/coverage.json, prints the count
    python3 -I scripts/coverage.py --test

check_run "coverage" lists every unrun check and every unaccounted record (level "lead": a warning, never a stop of the
publish; the alert ladder reads coverage.json). Until every stage carries market_id (audit leak 8) the load's records
are matched by site code + builder + project name; that line of the count says so.
"""
import argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREE = ("entity_named", "address", "timely", "homebuilder", "project")     # a hold here ends the lead's checks
CHECKS = {"not_financed": "loan screen", "homebuilder": "web / builder check", "theirs": "site-owner check",
          "contact_on_file": "contact check", "paid_lookup": "contact lookup", "hubspot": "HubSpot read-back"}
UNRUN = re.compile(r"\bnot run\b|not checked yet(?!: checked)|not read back yet|no evidence yet|not checked$", re.I)
OWNER = {"loan screen": "Builder Prioritization (Elementix)", "web / builder check": "web lookup worker",
         "site-owner check": "Builder Prioritization (Elementix parcel owner)", "contact check": "HubSpot pull",
         "contact lookup": "Radar release run", "HubSpot read-back": "Radar release run"}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def classify(row):
    """-> (state, detail, [unrun check names]) for one gates.json row."""
    step, G = row.get("step", ""), row.get("gates") or {}
    if step.startswith("held:"):
        k = step.split(": ", 1)[1].split(",")[0].strip()
        why = (G.get(k) or {}).get("why", "")
        if k == "not_financed" and UNRUN.search(why):
            return "unrun", "loan screen", ["loan screen"]
        return "held", k, []
    unrun = []
    for k, name in CHECKS.items():
        g = G.get(k) or {}
        if g.get("result") in ("flag", "held", "wait", "unknown") and UNRUN.search(g.get("why", "")):
            unrun.append(name)
    # a released lead's later steps are "runs after ..." by design; only a real unrun wording counts
    if unrun and step not in ("Pool",):
        return "unrun", ", ".join(unrun), unrun
    if step.startswith("waiting on"):
        return "waiting", step[len("waiting on "):], []
    return "ready", step, []


def load_records(date, root=ROOT):
    """The newest Market Data load on or before date: [(market_id, builder, project, site_code)]."""
    cp, mp = os.path.join(root, "data", "market-data", "changes.csv"), os.path.join(root, "data", "market-data", "market.csv")
    if not (os.path.exists(cp) and os.path.exists(mp)):
        return "", []
    adds = [r for r in csv.DictReader(open(cp, encoding="utf-8")) if r.get("field") == "(record added)" and r.get("date", "") <= date]
    if not adds:
        return "", []
    batch = max(r["date"] for r in adds)
    ids = {r["market_id"] for r in adds if r["date"] == batch}
    return batch, [(r["market_id"], r.get("builder", ""), r.get("project", ""), r.get("site_code", ""))
                   for r in csv.DictReader(open(mp, encoding="utf-8")) if r["market_id"] in ids]


def count(date, root=ROOT, run=None):
    run = run or os.path.join(root, "runs", date)
    gp = os.path.join(run, "gates.json")
    if not os.path.exists(gp):
        return {"date": date, "ran": False, "why": "no gates.json: the gate run did not run"}
    rows = json.load(open(gp, encoding="utf-8")).get("rows", [])
    out = {"date": date, "ran": True, "rows": len(rows), "states": collections.Counter(), "held": collections.Counter(),
           "waiting": collections.Counter(), "unrun_by_check": collections.Counter(), "unrun": [], "load": {}}
    for r in rows:
        st, det, un = classify(r)
        out["states"][st] += 1
        if st == "held":
            out["held"][det] += 1
        elif st == "waiting":
            out["waiting"][det] += 1
        elif st == "unrun":
            for u in un:
                out["unrun_by_check"][u] += 1
            out["unrun"].append({"id": r.get("id", ""), "builder": r.get("builder", ""), "project": r.get("project", ""),
                                 "checks": un, "owner": "; ".join(sorted({OWNER.get(u, "") for u in un}))})
    batch, recs = load_records(date, root)
    if recs:
        by_name = collections.defaultdict(list)
        for r in rows:
            by_name[(norm(r.get("builder")), norm(r.get("project")))].append(r)
        proj = {norm(r.get("project")) for r in rows}
        cand = {}
        cp = os.path.join(run, "candidates.csv")
        if os.path.exists(cp):
            for c in csv.DictReader(open(cp, encoding="utf-8")):
                cand[(norm(c.get("builder")), norm(c.get("project")))] = c.get("drop_reason") or c.get("status") or ""
        gated = dropped = 0
        missing = []
        for mid, b, p, sc in recs:
            if by_name.get((norm(b), norm(p))) or (not norm(b) and norm(p) in proj):
                gated += 1
            elif cand.get((norm(b), norm(p))):
                dropped += 1
            else:
                missing.append({"market_id": mid, "builder": b, "project": p})
        out["load"] = {"batch": batch, "records": len(recs), "gated": gated, "dropped_with_a_label": dropped, "no_row": missing,
                       "matched_by": "site code + builder + project name (market_id is not carried yet)"}
    for k in ("states", "held", "waiting", "unrun_by_check"):
        out[k] = dict(out[k])
    return out


def findings(date, root=ROOT, run=None):
    c = count(date, root, run)
    if not c.get("ran"):
        return [f"coverage: {c['why']}"]
    bad = [f"{u['builder'] or '(no builder)'} · {u['project']} ({u['id']}): {', '.join(u['checks'])} not run; owner: {u['owner']}" for u in c["unrun"]]
    for m in (c.get("load") or {}).get("no_row", []):
        bad.append(f"Market Data record {m['market_id']} ({m['builder'] or 'no builder'} · {m['project']}), load of {c['load']['batch']}: "
                   "no row in the gate run and no labeled drop")
    return bad


def line(c):
    if not c.get("ran"):
        return f"COVERAGE {c['date']}: NOT RUN ({c['why']})"
    s, n = c["states"], len(c["unrun"])
    head = f"COVERAGE {c['date']}: {c['rows']} in = {s.get('ready', 0)} ready + {s.get('held', 0)} held (reason) + {s.get('waiting', 0)} waiting (owner) + {n} with a check not run"
    L = c.get("load") or {}
    if L:
        head += f" · load of {L['batch']}: {L['records']} records = {L['gated']} gated + {L['dropped_with_a_label']} dropped with a label + {len(L['no_row'])} with no row"
    return head


def self_test():
    G = lambda **k: {"result": "pass", "why": "ok", **k}
    base = {k: G() for k in ("entity_named", "address", "timely", "homebuilder", "project", "not_financed", "theirs", "contact_on_file")}
    row = lambda step, **g: {"id": "x", "builder": "B", "project": "P", "step": step, "gates": {**base, **g}}
    assert classify(row("your approval"))[0] == "ready"
    assert classify(row("held: timely", not_financed=G(result="held", why="loan screen not run (it runs in the call window)")))[0] == "held", \
        "held at a free gate: a later check that did not run is not owed"
    assert classify(row("held: not_financed", not_financed=G(result="held", why="loan screen not run (held until screened)"))) == ("unrun", "loan screen", ["loan screen"])
    assert classify(row("waiting on theirs", theirs=G(result="flag", why="address check not run yet")))[0] == "unrun", "a waiting row with an unrun check is unrun"
    assert classify(row("waiting on theirs", theirs=G(result="flag", why="parcel owner X not tied to the builder")))[0] == "waiting"
    assert classify(row("waiting on homebuilder", homebuilder=G(result="flag", why="web not checked yet: checked: no website of its own confirmed")))[0] == "waiting", \
        "a web check that ran and was inconclusive is a call for a person, not an unrun check"
    assert classify(row("waiting on homebuilder", homebuilder=G(result="flag", why="web not checked yet: not checked yet")))[0] == "unrun"
    assert classify(row("Needs HubSpot", hubspot=G(result="flag", why="Needs HubSpot: not read back yet")))[0] == "unrun"
    print("coverage self-test: 8 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    c = count(a.date)
    c["line"] = line(c)
    json.dump(c, open(os.path.join(ROOT, "runs", a.date, "coverage.json"), "w", encoding="utf-8"), indent=1)
    print(c["line"])
    for u in c.get("unrun", [])[:40]:
        print(f"  not run: {u['builder'] or '(no builder)'} · {u['project']}: {', '.join(u['checks'])} (owner: {u['owner']})")
    for m in (c.get("load") or {}).get("no_row", []):
        print(f"  no row: {m['market_id']} {m['builder'] or '(no builder)'} · {m['project']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
