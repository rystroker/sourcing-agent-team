#!/usr/bin/env python3
"""Validate the rules files against their schemas, stdlib only (no jsonschema package; scripts run with python3 -I).

  rules/prioritization.json  against  schemas/prioritization.schema.json
  rules/team.json            against  schemas/team.schema.json
  data/source-map.json       against  schemas/source-map.schema.json  (Source Repoint, Lead Ledger chunk 3)

Step 3 of the systems plan (Ryan, 2026-12-09: "start step 3, lean rules file with schema"). scripts/check_run.py runs this
as the "schema" check: any type, required-key or range violation fails the run.

Supported keywords (a subset of JSON Schema 2020-12): type, enum, const, required, properties, additionalProperties,
items, minItems, uniqueItems, minimum, maximum, minLength, pattern, $ref (to #/$defs/...), and one extension,
x-sumTo (the numbers in an object must add up to this value, within 0.001).

  python3 -I scripts/rules_schema.py            # exit 1 on any violation
  python3 -I scripts/rules_schema.py --test
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [(os.path.join(ROOT, "rules", "prioritization.json"), os.path.join(ROOT, "schemas", "prioritization.schema.json")),
         (os.path.join(ROOT, "rules", "team.json"), os.path.join(ROOT, "schemas", "team.schema.json")),
         (os.path.join(ROOT, "data", "source-map.json"), os.path.join(ROOT, "schemas", "source-map.schema.json"))]
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _is(v, t):
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return isinstance(v, TYPES[t])


def validate(v, s, root=None, path="$"):
    """-> list of violations, each "path: what is wrong"."""
    root = root if root is not None else s
    if "$ref" in s:
        node = root
        for part in s["$ref"].lstrip("#/").split("/"):
            node = node[part]
        return validate(v, node, root, path)
    out = []
    if "type" in s:
        ts = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(_is(v, t) for t in ts):
            return [f"{path}: expected {' or '.join(ts)}, got {type(v).__name__} {json.dumps(v)[:40]}"]
    if "enum" in s and v not in s["enum"]:
        out.append(f"{path}: {json.dumps(v)[:40]} is not one of {s['enum']}")
    if "const" in s and v != s["const"]:
        out.append(f"{path}: must equal {json.dumps(s['const'])}")
    if _is(v, "number"):
        if "minimum" in s and v < s["minimum"]:
            out.append(f"{path}: {v} is below the minimum {s['minimum']}")
        if "maximum" in s and v > s["maximum"]:
            out.append(f"{path}: {v} is above the maximum {s['maximum']}")
    if isinstance(v, str):
        if len(v) < s.get("minLength", 0):
            out.append(f"{path}: shorter than {s['minLength']} characters")
        if "pattern" in s and not re.search(s["pattern"], v):
            out.append(f"{path}: {v!r} does not match /{s['pattern']}/")
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0):
            out.append(f"{path}: fewer than {s['minItems']} items")
        if s.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in v}) != len(v):
            out.append(f"{path}: items repeat")
        if "items" in s:
            for i, x in enumerate(v):
                out += validate(x, s["items"], root, f"{path}[{i}]")
    if isinstance(v, dict):
        for k in s.get("required", []):
            if k not in v:
                out.append(f"{path}: missing required key {k!r}")
        props = s.get("properties", {})
        extra = s.get("additionalProperties", True)
        for k, x in v.items():
            if k in props:
                out += validate(x, props[k], root, f"{path}.{k}")
            elif extra is False:
                out.append(f"{path}: unexpected key {k!r} (add it to the schema, or it is prose that belongs in the log)")
            elif isinstance(extra, dict):
                out += validate(x, extra, root, f"{path}.{k}")
        if "x-sumTo" in s:
            tot = sum(x for x in v.values() if _is(x, "number"))
            if abs(tot - s["x-sumTo"]) > 0.001:
                out.append(f"{path}: numbers add up to {round(tot, 4)}, must be {s['x-sumTo']}")
    return out


def check(pairs=None):
    """-> violations across every rules file and its schema (empty = all valid)."""
    out = []
    for data, schema in pairs or PAIRS:
        try:
            d, s = json.load(open(data, encoding="utf-8")), json.load(open(schema, encoding="utf-8"))
        except (OSError, ValueError) as e:
            out.append(f"{os.path.relpath(data, ROOT)}: cannot read ({type(e).__name__}: {e})")
            continue
        out += [f"{os.path.relpath(data, ROOT)} {x}" for x in validate(d, s)]
        if os.path.basename(data) == "team.json" and isinstance(d, dict) and isinstance(d.get("reps"), list):
            tags = [r.get("tag") for r in d["reps"] if isinstance(r, dict)]
            if sorted(d.get("page_order") or []) != sorted(tags):
                out.append(f"{os.path.relpath(data, ROOT)} $.page_order: must list each rep tag once ({', '.join(map(str, tags))})")
    return out


def self_test():
    s = {"type": "object", "required": ["a", "w"], "additionalProperties": False, "$defs": {"p": {"type": "number", "minimum": 0, "maximum": 1}},
         "properties": {"a": {"type": "integer", "minimum": 1}, "b": {"type": ["string", "null"], "enum": ["x", None]},
                        "w": {"type": "object", "x-sumTo": 1, "additionalProperties": {"$ref": "#/$defs/p"}},
                        "l": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^\\d+$"}}}}
    good = {"a": 2, "b": None, "w": {"x": 0.4, "y": 0.6}, "l": ["1", "22"]}
    assert validate(good, s) == [], validate(good, s)
    bad = [({**good, "a": "2"}, "expected integer"), ({**good, "a": 0}, "below the minimum"), ({k: v for k, v in good.items() if k != "a"}, "missing required"),
           ({**good, "z": 1}, "unexpected key"), ({**good, "b": "y"}, "not one of"), ({**good, "w": {"x": 1.4, "y": -0.4}}, "above the maximum"),
           ({**good, "w": {"x": 0.5, "y": 0.6}}, "add up to"), ({**good, "l": []}, "fewer than"), ({**good, "l": ["a"]}, "does not match"),
           ({**good, "a": True}, "expected integer")]
    for v, want in bad:
        got = validate(v, s)
        assert any(want in g for g in got), (want, got)
    assert check() == [], check()
    print(f"rules_schema self-test: {len(bad) + 2} passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--test", action="store_true")
    if ap.parse_args().test:
        return self_test()
    bad = check()
    print("\n".join(bad) or "rules schema: " + ", ".join(os.path.relpath(d, ROOT) for d, _ in PAIRS) + " are valid")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main() or 0)
