#!/usr/bin/env python3
"""Draw the Verify-lead sample (Ryan, 2026-12-08: "use 82 examples to determine a logic ... run a good sample").
24 to learn from + 10 held back to test, both drawn across all four groups in proportion
(groups b and d hold only 6 leads each, so 4 learn + 2 test; a and c 8 learn + 3 test), spread by metro and stage. Fixed seed, so the draw repeats.
Groups (each lead gets one, first that applies): c builder probable / not graded; a lot count missing; b no contact;
d no flag beyond Keenan's grade.

  python3 -I scripts/verify_sample.py --triage runs/2026-12-07/lead-triage.json --out runs/2026-12-08/verify-sample.csv
"""
import argparse, csv, json, random

def group(r):
    ch = r.get("checks") or []
    if r.get("builder_confidence") != "confirmed" or r.get("grade") == "not graded":
        return "c"
    if "lot count not on record" in ch:
        return "a"
    if "no contact on record" in ch:
        return "b"
    return "d"

def spread(rows, n, rnd):
    """Round-robin over (metro, stage) cells so one metro or stage cannot fill a group."""
    cells = {}
    for r in sorted(rows, key=lambda r: r["id"]):
        cells.setdefault((r.get("metro"), r.get("stage")), []).append(r)
    for v in cells.values():
        rnd.shuffle(v)
    keys = sorted(cells, key=lambda k: (-len(cells[k]), str(k)))
    out = []
    while len(out) < n and any(cells.values()):
        for k in keys:
            if cells[k] and len(out) < n:
                out.append(cells[k].pop())
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--triage", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261208)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    V = [r for r in json.load(open(a.triage, encoding="utf-8"))["rows"] if r.get("suggest") == "Verify"]
    by = {}
    for r in V:
        by.setdefault(group(r), []).append(r)
    LEARN, TEST = {"a": 8, "b": 4, "c": 8, "d": 4}, {"a": 3, "b": 2, "c": 3, "d": 2}
    learn, test = [], []
    for g in "abcd":
        pick = spread(by.get(g, []), LEARN[g] + TEST[g], rnd)
        learn += pick[:LEARN[g]]
        test += pick[LEARN[g]:]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["set", "group", "id", "builder", "project", "metro", "stage", "lots", "grade", "builder_confidence", "checks"])
        for s, rows in (("learn", learn), ("test", test)):
            for r in rows:
                w.writerow([s, group(r), r["id"], r.get("builder"), r.get("project"), r.get("metro"), r.get("stage"), r.get("lots"),
                            r.get("grade"), r.get("builder_confidence"), "; ".join(r.get("checks") or [])])
    print({g: len(v) for g, v in sorted(by.items())}, "learn", len(learn), "test", len(test), "->", a.out)

if __name__ == "__main__":
    main()
