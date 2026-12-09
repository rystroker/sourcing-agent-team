"""Measure plan filed -> plat recorded (and neighbouring steps) from the dated columns on Keenan's lead tabs.

Usage: python3 -I research/call-window/plan_to_plat.py [data/sheet-YYYY-MM-DD]
Reads raw/tab-just-new-project-leads.json and raw/tab-held-leads.json (one row per project + builder).
A pair counts only when both dates are on record; a later step dated before the earlier one is counted
as "out of order" and left out (the two filings are different documents).
"""
import collections
import datetime as dt
import json
import statistics as st
import sys

SNAP = sys.argv[1] if len(sys.argv) > 1 else "data/sheet-2026-12-09"
PAIRS = [
    ("plan_filed_on", "plat_recorded_on"),
    ("plan_filed_on", "plan_approved_on"),
    ("plan_approved_on", "plat_recorded_on"),
    ("plat_review_on", "plat_recorded_on"),
]


def day(s):
    s = (s or "").strip()[:10]
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def rows():
    seen, out = set(), []
    for tab in ("tab-just-new-project-leads.json", "tab-held-leads.json"):
        data = json.load(open(f"{SNAP}/raw/{tab}"))
        head = data[0]
        for r in data[1:]:
            x = dict(zip(head, r + [""] * (len(head) - len(r))))
            k = (x["project"], x["builder"])
            if k not in seen:
                seen.add(k)
                out.append(x)
    return out


def summary(v):
    if not v:
        return "n 0"
    v = sorted(v)
    q = st.quantiles(v, n=4) if len(v) >= 4 else None
    mid = f"P25 {q[0]:.0f}, P75 {q[2]:.0f}" if q else "too few for quartiles"
    return f"n {len(v)}, median {st.median(v):.0f} days ({mid}; range {v[0]} to {v[-1]})"


def main():
    data = rows()
    print(f"{SNAP}: {len(data)} leads")
    for a, b in PAIRS:
        by, bad = collections.defaultdict(list), collections.Counter()
        for x in data:
            p, q = day(x[a]), day(x[b])
            if p and q:
                (bad.__setitem__(x["county"], bad[x["county"]] + 1) if q < p else by[x["county"]].append((q - p).days))
        allv = [d for v in by.values() for d in v]
        print(f"\n{a} -> {b}: {summary(allv)}; out of order {sum(bad.values())}")
        for c, v in sorted(by.items(), key=lambda t: -len(t[1])):
            print(f"  {c}: {summary(v)}; out of order {bad[c]}")
        nohou = [d for c, v in by.items() if c != "Harris" for d in v]
        print(f"  all but Harris: {summary(nohou)}")


if __name__ == "__main__":
    main()
