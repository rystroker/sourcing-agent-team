#!/usr/bin/env python3 -I
"""Join the per-kind Jev logs (runs/<date>/decisions-<kind>.csv, written by lib/jev_decide.py)
into runs/<date>/decisions.csv and print the Jev section for usage.md.

    python3 -I scripts/merge_decisions.py --date 2026-11-27

Only files whose header is the Jev log header are merged (decisions-hubspot.csv and
decisions-loan*.csv are the agents' own worksheets and are left alone). Repeated header lines
(two agents creating the same file at once) are dropped. Rows already in decisions.csv from an
older logger format are kept.
"""
import argparse, csv, datetime as dt, glob, os, sys
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from jev_decide import LOG_COLS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    rows, seen = [], set()
    for p in sorted(glob.glob(os.path.join(run, "decisions-*.csv"))):
        with open(p, newline="", encoding="utf-8") as f:
            lines = list(csv.reader(f))
        if not lines or lines[0] != LOG_COLS:
            continue
        for ln in lines[1:]:
            if ln == LOG_COLS or not ln:
                continue
            r = dict(zip(LOG_COLS, ln))
            sig = (r["kind"], r["key"], r["choice"], r["p_choice"], r["cached"], r["agent"], r["evidence"])
            if sig in seen:
                continue
            seen.add(sig); rows.append(r)
    outp = os.path.join(run, "decisions.csv")
    old = []
    if os.path.exists(outp):
        with open(outp, newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            if rd.fieldnames and rd.fieldnames != LOG_COLS:
                old = [{c: x.get(c, "") for c in LOG_COLS} for x in rd]
    allrows = old + rows
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_COLS); w.writeheader(); w.writerows(allrows)
    by_kind, by_agent = defaultdict(lambda: defaultdict(int)), defaultdict(int)
    for r in allrows:
        k = by_kind[r["kind"]]
        k["made"] += 1
        k["cached"] += r["cached"] == "True"
        k["auto"] += r["gated"] == "auto"
        k["escalated"] += r["gated"] == "escalate"
        k["shadow"] += r["mode"] == "shadow"
        k["dry_run"] += r["dry_run"] == "True"
        try:
            t = int(float(r["input_tokens"] or 0))
        except ValueError:
            t = 0
        k["tokens"] += t; by_agent[r["agent"] or "(untagged)"] += t
    print(f"wrote {os.path.relpath(outp, ROOT)}: {len(allrows)} decisions ({len(old)} from the older log format)")
    print()
    print("## Jev (typed decisions)")
    print()
    print("| kind | made | cached | auto | escalated | shadow | dry-run | input tokens |")
    print("|---|---|---|---|---|---|---|---|")
    for kind in sorted(by_kind):
        k = by_kind[kind]
        print(f"| {kind} | {k['made']} | {k['cached']} | {k['auto']} | {k['escalated']} | {k['shadow']} | {k['dry_run']} | {k['tokens']} |")
    print()
    print("| agent | Jev input tokens |"); print("|---|---|")
    for ag in sorted(by_agent):
        print(f"| {ag} | {by_agent[ag]} |")
    dry = sum(k["dry_run"] for k in by_kind.values())
    if dry:
        print(f"\nBlocked / flagged: {dry} decision(s) dry-ran (no key, bad key or API error); see runs/{a.date}/jev-doctor.json")


if __name__ == "__main__":
    main()
