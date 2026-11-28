#!/usr/bin/env python3 -I
"""Score a candidates file against Ryan's labels.

    python3 -I scripts/eval.py [--candidates runs/<date>/candidates.csv] [--labels evals/call-list-labels.csv]

Prediction from the candidates file: call = builder-best row in section 'ranked' with tier 1-3;
wait = tier 4, or section 'unverified stage'; skip = dropped. Labels: call / skip / wait.
Prints agreement overall and by tier, and every disagreement. If no label is filled in,
prints "not labeled yet". Exit code 0 always. Stdlib only.
"""
import argparse, csv, glob, os, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def predict(x):
    if x["status"] == "dropped": return "skip"
    if x["section"] in ("unverified stage", "stale filing"): return "wait"
    if x["tier"] == "4": return "wait"
    return "call"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", default="")
    ap.add_argument("--labels", default=os.path.join(ROOT, "evals", "call-list-labels.csv"))
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--feedback", default=os.path.join(ROOT, "evals", "rep-feedback.csv"),
                    help="rep call outcomes; when it has rows, labels are derived from it (Ryan, 2026-11-27)")
    a = ap.parse_args()
    cp = a.candidates or sorted(glob.glob(os.path.join(ROOT, "runs", "*", "candidates.csv")))[-1]
    cands = {}
    for x in csv.DictReader(open(cp, newline="", encoding="utf-8")):
        # key may repeat (shared site codes); prefer the builder-best / first row
        cands.setdefault(x["key"] + "|" + x["project"].strip(), x)
    labels = list(csv.DictReader(open(a.labels, newline="", encoding="utf-8")))
    fb = list(csv.DictReader(open(a.feedback, newline="", encoding="utf-8"))) if os.path.exists(a.feedback) else []
    if fb:
        def lab(r):
            o = (r.get("outcome") or "").strip().lower(); f = (r.get("q2_funded_how") or "").strip().lower()
            m = (r.get("q3_months_to_need") or "").strip()
            if o.startswith("not a fit") or f.startswith("project loan"): return "skip"
            if o.startswith("interested") or (m.isdigit() and int(m) <= 12): return "call"
            if o.startswith("not now"): return "wait"
            return ""
        labels = [{"key": r["key"], "builder": r["builder"], "project": r["project"], "label": lab(r), "why": r.get("notes", "")} for r in fb]
        print(f"labels derived from rep feedback: {len(labels)} rows in {os.path.relpath(a.feedback, ROOT)}")
    labeled = [l for l in labels if l["label"].strip().lower() in ("call", "skip", "wait")]
    if not labeled:
        print(f"agreement: not labeled yet ({len(labels)} rows in {os.path.relpath(a.labels, ROOT)}, 0 labeled; rep feedback rows: {len(fb)})")
        return
    agree, by_tier, dis = 0, defaultdict(lambda: [0, 0]), []
    for l in labeled:
        x = cands.get(l["key"] + "|" + l["project"].strip())
        if not x:
            dis.append((l, "row no longer in candidates file", "")); continue
        p = predict(x); lab = l["label"].strip().lower()
        t = f"tier {x['tier']}" if x["tier"] else f"dropped: {x['drop_reason']}"
        by_tier[t][1] += 1
        if p == lab: agree += 1; by_tier[t][0] += 1
        else: dis.append((l, p, x))
    n = len(labeled)
    print(f"agreement: {agree}/{n} = {agree/n:.0%}  (labels: {dict(Counter(l['label'].strip().lower() for l in labeled))}; {len(labels)-n} rows unlabeled)")
    for t, (g, tot) in sorted(by_tier.items()):
        print(f"  {t:<28} {g}/{tot}")
    if dis and not a.quiet:
        print("disagreements:")
        for l, p, x in dis:
            why = l.get("why", "").strip()
            print(f"  {l['builder']} / {l['project']}: Ryan says {l['label'].strip()}, rules say {p}" + (f" ({x['tier_label'] or x['drop_reason']})" if x else "") + (f" -- {why}" if why else ""))

if __name__ == "__main__":
    main()
