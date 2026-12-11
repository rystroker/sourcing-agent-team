#!/usr/bin/env python3 -I
"""Shared parts of the scripted HubSpot pulls (systems plan step 4; Ryan, 2026-12-09: "Pulls are scripts with schemas;
nothing typed by hand").

Every pull works the same way (model: scripts/pull_board_hubspot.py):
  1. <script> --plan --date <d>   writes runs/<d>/raw/<pull>/plan.json with the queries and prints them.
  2. An agent runs each query with HubSpot query_crm_data (verbosityLevel LOW), read-only, and saves the "Dataset TSV"
     block, header line included, verbatim to runs/<d>/raw/<pull>/<name>.tsv (an empty result: an empty file).
  3. <script> --build --date <d>  turns the saved results into the pulled file, validates it against
     schemas/pulls/<file>.json, and writes it only if it passes.

Schemas are a small JSON Schema subset (type, required, properties, additionalProperties, patternProperties, enum,
pattern, minimum, items); a CSV schema adds "columns" (the exact header) and "row" (a schema for each row).

    python3 -I scripts/pulls.py --validate runs/2026-12-09/lead-hubspot.json   exit 1 on any error
    python3 -I scripts/pulls.py --test                                         the validator catches planted errors
Stdlib only."""
import argparse, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMAS = os.path.join(ROOT, "schemas", "pulls")
MAX_ROWS = 500   # query_crm_data returns at most 500 rows: a result that size may be cut off


def schema_for(path):
    """schemas/pulls/<basename>.json for a pulled file, else None."""
    p = os.path.join(SCHEMAS, os.path.basename(path) + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def pulled_files():
    """Basenames of every file that has a pull schema."""
    return sorted(f[:-5] for f in os.listdir(SCHEMAS) if f.endswith(".json")) if os.path.isdir(SCHEMAS) else []


_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def check(v, s, at="$"):
    """Errors for value v against schema s (the subset above)."""
    errs = []
    t = s.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        ok = any((isinstance(v, int) and not isinstance(v, bool)) if x == "integer" else
                 (isinstance(v, (int, float)) and not isinstance(v, bool)) if x == "number" else isinstance(v, _TYPES[x]) for x in ts)
        if not ok:
            return [f"{at}: expected {'/'.join(ts)}, got {type(v).__name__} {json.dumps(v)[:40]}"]
    if "enum" in s and v not in s["enum"]:
        errs.append(f"{at}: {json.dumps(v)[:40]} is not one of {s['enum']}")
    if "pattern" in s and isinstance(v, str) and not re.search(s["pattern"], v):
        errs.append(f"{at}: {json.dumps(v)[:40]} does not match {s['pattern']}")
    if "minimum" in s and isinstance(v, (int, float)) and v < s["minimum"]:
        errs.append(f"{at}: {v} is under {s['minimum']}")
    if isinstance(v, dict):
        for k in s.get("required", []):
            if k not in v:
                errs.append(f"{at}: missing {k}")
        props, pats = s.get("properties", {}), s.get("patternProperties", {})
        for k, x in v.items():
            if k in props:
                errs += check(x, props[k], f"{at}.{k}")
                continue
            m = [ps for pat, ps in pats.items() if re.search(pat, k)]
            if m:
                errs += check(x, m[0], f"{at}.{k}")
            elif s.get("additionalProperties") is False:
                errs.append(f"{at}: unexpected key {k}")
    if isinstance(v, list) and "items" in s:
        for i, x in enumerate(v):
            errs += check(x, s["items"], f"{at}[{i}]")
    return errs


def validate(path, schema=None):
    """Errors for a pulled file against its schema ([] = valid). A file with no schema is an error."""
    s = schema or schema_for(path)
    if s is None:
        return [f"{os.path.basename(path)}: no schema in schemas/pulls/"]
    if not os.path.exists(path):
        return [f"{os.path.basename(path)}: not produced"]
    if s.get("format") == "csv":
        with open(path, newline="", encoding="utf-8") as f:
            r = csv.reader(f)
            head = next(r, None)
            if head != s["columns"]:
                return [f"{os.path.basename(path)}: header {head} is not {s['columns']}"]
            errs = []
            for n, row in enumerate(r, start=2):
                if len(row) != len(head):
                    errs.append(f"line {n}: {len(row)} fields, expected {len(head)}")
                    continue
                errs += check(dict(zip(head, row)), s["row"], f"line {n}")
            return errs[:50]
    try:
        v = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        return [f"{os.path.basename(path)}: not JSON ({e})"]
    return check(v, s["schema"])[:50]


def validate_rows(rows, schema):
    """Errors for rows (list of dicts) about to be written as a CSV pull."""
    errs = []
    for n, r in enumerate(rows, start=2):
        if list(r.keys()) != schema["columns"]:
            errs.append(f"line {n}: columns {list(r.keys())}")
        errs += check({k: ("" if v is None else str(v)) for k, v in r.items()}, schema["row"], f"line {n}")
    return errs


def tsv(path):
    """A saved "Dataset TSV" -> (header keys, rows). Header cells read 'Label [property]'; the key is the property,
    except an associated company's id, which is 'company_id' (its label starts with 'Company' and another column is
    the record's own hs_object_id). Values are kept verbatim."""
    lines = [l.rstrip("\n").rstrip("\r") for l in open(path, encoding="utf-8") if l.strip()]
    if not lines:
        return [], []
    head = lines[0].split("\t")
    keys = []
    for h in head:
        m = re.search(r"^(.*?)\s*\[([^\]]+)\]\s*$", h)
        lab, k = (m.group(1), m.group(2)) if m else ("", h.strip())
        keys.append((lab, k))
    n_id = sum(1 for _, k in keys if k == "hs_object_id")
    names = []
    for lab, k in keys:
        if k == "hs_object_id" and n_id > 1 and lab.lower().startswith("company"):
            names.append("company_id")
        elif k == "name" and lab.lower().startswith("company"):
            names.append("company_name")
        else:
            names.append(k)
    rows = [dict(zip(names, l.split("\t"))) for l in lines[1:] if len(l.split("\t")) >= len(head)]
    return names, rows


def code(v):
    """'3 - Working (1191618385)' -> '1191618385'; 'Outbound (OUTBOUND)' -> 'OUTBOUND'; 'Unassigned' / '--' -> ''."""
    v = (v or "").strip()
    m = re.search(r"\(([^()]*)\)\s*$", v)
    if m:
        return m.group(1).strip()
    return "" if v in ("Unassigned", "--", "(No value)") else v


def label(v):
    """'Michael Lipman (81820750)' -> 'Michael Lipman'; 'Unassigned' -> ''."""
    v = (v or "").strip()
    m = re.match(r"(.*?)\s*\(([^()]*)\)\s*$", v)
    v = m.group(1).strip() if m else v
    return "" if v in ("Unassigned", "--") else v


def keep_stamp(path, new, key="_pulled_at", raw_dir=None):
    """One build, byte-identical (systems plan step 5): rebuilding a pulled file from the same saved results keeps the
    earlier pull time, so a rebuild changes nothing that did not change. But a NEW pull is fresh even when HubSpot
    returned the same data (Ryan, 2026-12-11: data health read "6 hours ago" after a full refresh that changed nothing):
    when raw_dir holds a result file saved after the earlier pull time, the new time stands. Returns new (key set in place)."""
    try:
        prev = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return new
    if isinstance(prev, dict) and prev.get(key) and dict(prev, **{key: ""}) == dict(new, **{key: ""}):
        if raw_dir and os.path.isdir(raw_dir):
            import datetime as _dt
            try:
                t0 = _dt.datetime.fromisoformat(str(prev[key]).replace("Z", "+00:00")).timestamp()
            except ValueError:
                t0 = 0
            newest = max((os.path.getmtime(os.path.join(raw_dir, f)) for f in os.listdir(raw_dir)
                          if f.endswith((".tsv", ".json")) and not f.endswith(".prev") and f != "plan.json"), default=0)
            if newest > t0 + 60:
                return new   # re-pulled since: fresh
        new[key] = prev[key]
    return new


def sql_list(xs):
    return ",".join("'" + str(x).replace("'", "''") + "'" for x in xs)


def missing_results(d, queries):
    return [n for n in queries if not os.path.exists(os.path.join(d, n + ".tsv"))]


def self_test():
    import tempfile
    ok = True
    for f in pulled_files():
        s = schema_for(f)
        good = s.get("example")
        if good is None:
            print(f"  {f}: schema has no example"); ok = False; continue
        tmp = tempfile.mkdtemp(prefix="pulls-")
        p = os.path.join(tmp, f)
        def write(v):
            if s.get("format") == "csv":
                with open(p, "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=s["columns"]); w.writeheader(); w.writerows(v)
            else:
                json.dump(v, open(p, "w", encoding="utf-8"))
        write(good)
        base = validate(p, s)
        bad = json.loads(json.dumps(good))
        for path_, val in s.get("planted", []):   # each planted value must be caught
            x = bad
            for k in path_[:-1]:
                x = x[k]
            x[path_[-1]] = val
        write(bad)
        after = validate(p, s)
        caught = not base and len(after) >= len(s.get("planted", []))
        ok &= caught
        print(f"  {f}: example {'valid' if not base else 'INVALID ' + str(base[:2])}; planted errors {'caught' if caught else 'MISSED'} ({len(after)} findings)")
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--validate", nargs="+")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    bad = 0
    for p in a.validate or []:
        e = validate(p)
        print(f"{p}: {'valid' if not e else 'INVALID'}" + "".join(f"\n  - {x}" for x in e))
        bad |= bool(e)
    sys.exit(1 if bad else 0)
