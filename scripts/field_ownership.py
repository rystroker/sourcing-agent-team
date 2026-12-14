#!/usr/bin/env python3 -I
"""Render data/field-ownership.json (one writer, one system of record per field) to reference/field-ownership.md.

  python3 -I scripts/field_ownership.py --render
  python3 -I scripts/field_ownership.py --check    # exit 1 if the .md is stale or a field has no writer / record
Stdlib only.
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "field-ownership.json")
OUT = os.path.join(ROOT, "reference", "field-ownership.md")


def render():
    d = json.load(open(SRC, encoding="utf-8"))
    L = ["# Field ownership (generated; edit data/field-ownership.json, then run scripts/field_ownership.py --render)", "",
         d["about"], "", "| Field | Writer (only one) | System of record | HubSpot field |", "|---|---|---|---|"]
    for f in d["fields"]:
        L.append(f"| {f['field']} | {f['writer']} | {f['record']} | {f['hubspot'] or '—'} |")
    return "\n".join(L) + "\n"


def problems():
    d = json.load(open(SRC, encoding="utf-8"))
    out = [f"{f.get('field')}: no {k}" for f in d["fields"] for k in ("writer", "record") if not f.get(k)]
    names = [f["field"] for f in d["fields"]]
    out += [f"duplicate field: {n}" for n in set(names) if names.count(n) > 1]
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != render():
        out.append("reference/field-ownership.md is stale: run --render")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.render:
        open(OUT, "w", encoding="utf-8").write(render())
        print("wrote " + os.path.relpath(OUT, ROOT))
    p = problems()
    for x in p:
        print("FAIL " + x)
    return 1 if (a.check and p) else 0


if __name__ == "__main__":
    sys.exit(main())
