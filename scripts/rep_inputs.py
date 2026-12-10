#!/usr/bin/env python3 -I
"""Rep inputs, one record (Ryan, 2026-12-10, systems-engineer changes S1, S7, S9: "A").

Everything a rep writes from the app lives in the app db collection engage_checks, one shape
(schemas/rep-input.schema.json), three kinds:
  check       the Quick check (older rows carry no kind and are read as check)
  call        one phone call outcome: Connected, Voicemail, Gatekeeper, No answer, Not interested, Callback.
              Phone calls only (Ryan: "HubSpot will automatically track the replies").
  not_theirs  the listed project is not this builder's (feeds scripts/identity.py)

Keys (the app and this file use the same rule, so a double-tap writes one doc):
  check       <company key>                          one per builder, a re-save replaces it
  call        call_<rep>_<company key>_<tap>          tap = a client id made once per button press
  not_theirs  nt_<company key>_<site_code>             one per builder and project

  python3 -I scripts/rep_inputs.py --test
  python3 -I scripts/rep_inputs.py --check runs/<d>/launch/engage-checks.json
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = os.path.join(ROOT, "schemas", "rep-input.schema.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules_schema as RS


def safe(s):
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(s or ""))[:120] or "x"


def company_key(r):
    return str(r.get("company_id") or r.get("builder") or "")


def doc_id(r):
    k = r.get("kind") or "check"
    if k == "call":
        return safe(f"call_{r['rep']}_{company_key(r)}_{r['tap']}")
    if k == "not_theirs":
        return safe(f"nt_{company_key(r)}_{r.get('site_code') or r.get('project') or ''}")
    return safe(company_key(r))


def normalize(x):
    x = dict(x)
    x.setdefault("kind", "check")
    return x


def problems(row, schema=None):
    schema = schema or json.load(open(SCHEMA, encoding="utf-8"))
    out = RS.validate(row, schema)
    if row.get("kind") == "call":
        if "outcome" not in row:
            out.append("$: a call needs an outcome")
        if not row.get("tap"):
            out.append("$: a call needs its tap id (no tap, no idempotent key)")
        if row.get("outcome") == "Callback" and not row.get("callback"):
            out.append("$: a Callback needs a date")
    if row.get("kind") == "not_theirs" and not (row.get("site_code") or row.get("project")):
        out.append("$: not_theirs needs the project (site_code or name)")
    return out


def load(path):
    """-> [(doc id, normalized row)] from a pulled engage-checks.json ({"docs": [{"id", "data"} | row]})."""
    if not os.path.exists(path):
        return []
    d = json.load(open(path, encoding="utf-8"))
    out = []
    for item in d.get("docs", d if isinstance(d, list) else []):
        data = item.get("data", item) if isinstance(item, dict) else {}
        row = normalize(data)
        out.append((item.get("id") or doc_id(row), row))
    return out


def by_kind(path, kind):
    return [r for _, r in load(path) if r["kind"] == kind]


def check(path):
    """-> problems across a pulled file: schema errors and duplicate taps (S11)."""
    bad, seen = [], {}
    for i, r in load(path):
        bad += [f"{i}: {p}" for p in problems(r)]
        if r["kind"] == "call":
            k = doc_id(r)
            if k in seen:
                bad.append(f"{i}: the same call tap is stored twice ({seen[k]})")
            seen[k] = i
    return bad


def _test():
    import tempfile
    base = {"builder": "JR Homes", "company_id": "31650454351", "rep": "ben", "by": "u1", "at": "2026-12-10T18:31:00Z"}
    check_row = {**base, "project_ok": "Theirs, right", "lots_ok": "Not asked", "stage_ok": "Not asked", "financing": "Not asked"}
    call = {**base, "kind": "call", "outcome": "Voicemail", "tap": "t1"}
    nt = {**base, "kind": "not_theirs", "site_code": "CHATEAU", "project": "Chateau Estates"}
    assert normalize(check_row)["kind"] == "check" and not problems(normalize(check_row)), problems(normalize(check_row))
    assert not problems(call) and not problems(nt)
    assert problems({**call, "outcome": "Emailed"}), "email outcomes are not calls"
    assert problems({**call, "outcome": "Callback"}), "callback needs a date"
    assert problems({k: v for k, v in call.items() if k != "tap"}), "no tap, no key"
    assert doc_id(call) == doc_id(dict(call)) and doc_id(call) != doc_id({**call, "tap": "t2"})
    assert doc_id(check_row) == "31650454351"
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "ec.json")
        docs = [{"id": doc_id(normalize(r)), "data": r} for r in (check_row, call, nt)]
        json.dump({"docs": docs}, open(p, "w"))
        assert [r["kind"] for _, r in load(p)] == ["check", "call", "not_theirs"] and not check(p), check(p)
        json.dump({"docs": docs + [{"id": "dup", "data": call}]}, open(p, "w"))
        assert any("twice" in x for x in check(p))
    print("rep_inputs self-test: ok (3 kinds, keys idempotent, round trip through a pulled file)")
    return 0


def main():
    a = sys.argv[1:]
    if a == ["--test"]:
        return _test()
    if len(a) == 2 and a[0] == "--check":
        bad = check(a[1])
        print("\n".join(bad) or f"rep inputs: ok ({len(load(a[1]))} rows)")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
