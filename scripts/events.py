#!/usr/bin/env python3 -I
"""The event contract for the funnel log (Lead Ledger plan, chunk 1; Ryan, 2026-12-14: "a ledger that tracks a leads
journey from raw lead to qualified lead, with time stamps, HubSpot integrations", then "improve this from a lens of a
systems engineer who is focused on architecture and data standardization").

Every row of data/events/funnel.csv must name a stage and outcome from rules/lifecycle.json, carry keys (never names)
and come in a legal order. This file checks that; funnel.py calls validate() on every append once rules/lifecycle.json
"enforce_from" is set (chunk 2, after the one-time migration). Until then the log is reported, not blocked.

  python3 -I scripts/events.py --report     # violations in the log today, by kind, with examples
  python3 -I scripts/events.py --test
Stdlib only.
"""
import argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIFE = os.path.join(ROOT, "rules", "lifecycle.json")
SCHEMA = os.path.join(ROOT, "schemas", "events", "funnel.schema.json")
LOG = os.path.join(ROOT, "data", "events", "funnel.csv")


def lifecycle(path=LIFE):
    return json.load(open(path, encoding="utf-8"))


def schema(path=SCHEMA):
    return json.load(open(path, encoding="utf-8"))


def validate(e, life=None, sch=None, version=None):
    """-> [(kind, message)] for one event dict; [] when it meets the contract. The version is the row's schema_version
    (1 when absent) unless given."""
    life, sch = life or lifecycle(), sch or schema()
    if version is None:
        version = int(e.get("schema_version") or 1) if str(e.get("schema_version") or "1").isdigit() else 1
    errs = []
    for f in sch["required"]:
        if not (e.get(f) or "").strip():
            errs.append(("missing_" + f, f"{f} is empty"))
    for f, spec in sch["fields"].items():
        v = e.get(f) or ""
        if spec.get("required_from_version", 0) > version and not v:
            continue
        if spec.get("required_from_version", 0) and spec["required_from_version"] <= version and not v:
            errs.append(("missing_" + f, f"{f} is empty"))
            continue
        if not v:
            continue
        if "pattern" in spec and not re.match(spec["pattern"], v):
            kind = "name_key" if f in ("builder_id", "project_id") and v.startswith("n:") else "bad_" + f
            errs.append((kind, f"{f}={v[:40]!r}"))
        if spec.get("max_length") and len(v) > spec["max_length"]:
            errs.append(("long_" + f, f"{f} longer than {spec['max_length']}"))
        if spec.get("json"):
            try:
                json.loads(v)
            except ValueError:
                errs.append(("bad_detail", "detail is not JSON"))
    st = life["stages"].get(e.get("stage") or "")
    if e.get("stage") and st is None:
        errs.append(("unknown_stage", f"stage={e.get('stage')!r}"))
    elif st and st["outcomes"] != "free" and (e.get("outcome") or "") not in st["outcomes"]:
        errs.append(("unknown_outcome", f"{e['stage']}: outcome={e.get('outcome')!r}"))
    actors = set(life["actors"]["people"]) | set(life["actors"]["systems"])
    if e.get("actor") and e["actor"] not in actors:
        errs.append(("unknown_actor", f"actor={e['actor']!r}"))
    return errs


def order_errors(events, life=None):
    """Illegal jumps: a stage whose required earlier stages never happened for that lead (or builder) before it."""
    life = life or lifecycle()
    req = life.get("requires_before") or {}
    seen = collections.defaultdict(set)   # key -> stages seen so far (by lead and by builder)
    out = []
    for e in sorted(events, key=lambda x: x.get("ts", "")):
        st, pid, bid = e.get("stage", ""), e.get("project_id", ""), e.get("builder_id", "")
        need = req.get(st)
        if need and not (set(need) & (seen[pid] | seen[bid])):
            legacy = str(e.get("schema_version") or "1") == "1"   # v1 rows are history: reported, never enforced (chunk 2)
            out.append(("legacy_order" if legacy else "illegal_order",
                        f"{st} for {e.get('builder') or bid} on {e.get('ts')} with none of {need} before it"))
        seen[pid].add(st)
        seen[bid].add(st)
    return out


def report(path=LOG):
    rows = list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []
    life, sch = lifecycle(), schema()
    kinds, ex = collections.Counter(), {}
    bad_rows = 0
    for r in rows:
        errs = validate(r, life, sch)
        bad_rows += bool(errs)
        for k, m in errs:
            kinds[k] += 1
            ex.setdefault(k, m)
    for k, m in order_errors(rows, life):
        kinds[k] += 1
        ex.setdefault(k, m)
    return {"events": len(rows), "rows_with_errors": bad_rows, "kinds": dict(kinds.most_common()), "examples": ex,
            "enforce_from": life.get("enforce_from")}


def selftest():
    life, sch = lifecycle(), schema()
    good = {"ts": "2026-12-14", "builder_id": "B1234abcd", "project_id": "B1234abcd|site", "stage": "touch",
            "outcome": "call out", "actor": "script", "rep": "mike", "reason": ""}
    cases = [
        ("a good event passes", validate(good, life, sch) == []),
        ("unknown stage fails", ("unknown_stage" in {k for k, _ in validate(dict(good, stage="teleport"), life, sch)})),
        ("unknown outcome fails", "unknown_outcome" in {k for k, _ in validate(dict(good, outcome="smoke signal"), life, sch)}),
        ("a name as key fails", "name_key" in {k for k, _ in validate(dict(good, builder_id="n:acme", project_id="n:acme"), life, sch)}),
        ("empty actor fails", "missing_actor" in {k for k, _ in validate(dict(good, actor=""), life, sch)}),
        ("bad timestamp fails", "bad_ts" in {k for k, _ in validate(dict(good, ts="12/14/2026"), life, sch)}),
        ("v2 needs event_time", "missing_event_time" in {k for k, _ in validate(good, life, sch, version=2)}),
        ("free outcome stage passes", validate(dict(good, stage="deal", outcome="Any deal name"), life, sch) == []),
        ("released before picked is illegal", ("illegal_order" in {k for k, _ in order_errors([dict(good, stage="released", outcome="Mike", schema_version="2")], life)})),
        ("a v1 row out of order is legacy, not illegal", {k for k, _ in order_errors([dict(good, stage="released", outcome="Mike")], life)} == {"legacy_order"}),
        ("a v2 row needs recorded_time", "missing_recorded_time" in {k for k, _ in validate(dict(good, schema_version="2", event_time="2026-12-14"), life, sch)}),
        ("a v2 row with both times passes", validate(dict(good, schema_version="2", event_time="2026-12-14", recorded_time="2026-12-15T00:30:00Z"), life, sch) == []),
        ("picked then released is legal", not order_errors([dict(good, stage="picked", outcome="Mike"),
                                                            dict(good, stage="released", outcome="Mike", ts="2026-12-15")], life)),
        ("every stage in funnel.ORDER is in the lifecycle", set(_funnel_order()) <= set(life["stages"])),
        ("every leads.py stage is a qualified outcome", set(_leads_stages()) <= set(life["stages"]["qualified"]["outcomes"])),
    ]
    ok = True
    for n, g in cases:
        print(("PASS " if g else "FAIL ") + n)
        ok &= g
    print("events self-test " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def _leads_stages():
    src = open(os.path.join(ROOT, "scripts", "leads.py"), encoding="utf-8").read()
    m = re.search(r"^STAGES = \[(.*?)\]", src, re.M)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def _funnel_order():
    src = open(os.path.join(ROOT, "scripts", "funnel.py"), encoding="utf-8").read()
    m = re.search(r"ORDER = \[(.*?)\]", src, re.S)
    return re.findall(r'"([a-z_]+)"', m.group(1)) if m else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return selftest()
    r = report()
    print(f"{r['events']} events; {r['rows_with_errors']} rows break the contract (enforced from: {r['enforce_from'] or 'not yet, report only'})")
    for k, n in r["kinds"].items():
        print(f"  {k:18} {n:5}  e.g. {r['examples'][k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
