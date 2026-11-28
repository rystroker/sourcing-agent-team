#!/usr/bin/env python3 -I
"""Score Jev's shadow decisions against Ryan's labels, one kind at a time, and seed the label
file from a day's decisions so labeling is a matter of filling one column.

    python3 -I scripts/eval_decisions.py --kind contact_role                 # agreement, or "not labeled yet"
    python3 -I scripts/eval_decisions.py --kind hook_choice --seed --date 2026-11-27   # append today's unlabeled rows
    python3 -I scripts/eval_decisions.py --all

Label files (evals/<name>-labels.csv, named in rules/decisions.json): kind, key, jev_choice,
jev_p, date, label, why. Ryan fills `label` with one of the kind's choices. A kind leaves
shadow mode (rules/decisions.json) once it has 20+ labeled rows and the agreement is logged
in rules/CHANGELOG.md. Exit code 0 always. Stdlib only.
"""
import argparse, csv, datetime as dt, glob, os, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import jev_decide  # noqa: E402

LABEL_COLS = ["kind", "key", "jev_choice", "jev_p", "date", "label", "why"]


def label_path(kind):
    rule = jev_decide.rule_for(kind)
    return os.path.join(ROOT, rule.get("labels", f"evals/{kind}-labels.csv"))


def read_labels(p):
    if not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def seed(kind, date):
    src = os.path.join(ROOT, "runs", date, f"decisions-{kind}.csv")
    if not os.path.exists(src):
        print(f"{kind}: no {os.path.relpath(src, ROOT)} to seed from"); return
    p = label_path(kind)
    if os.path.exists(p) and os.path.getsize(p) > 0:
        with open(p, newline="", encoding="utf-8") as f:
            head = next(csv.reader(f), [])
        if head != LABEL_COLS:
            print(f"{kind}: {os.path.relpath(p, ROOT)} has a different header; not seeding into it"); return
    have = read_labels(p); keys = {(r["kind"], r["key"]) for r in have}
    new = []
    for r in csv.DictReader(open(src, newline="", encoding="utf-8")):
        if r["dry_run"] == "True" or (r["kind"], r["key"]) in keys:
            continue
        keys.add((r["kind"], r["key"]))
        new.append({"kind": r["kind"], "key": r["key"], "jev_choice": r["choice"], "jev_p": r["p_choice"], "date": date, "label": "", "why": ""})
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fresh = not os.path.exists(p) or os.path.getsize(p) == 0
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LABEL_COLS)
        if fresh:
            w.writeheader()
        w.writerows(new)
    print(f"{kind}: seeded {len(new)} unlabeled rows into {os.path.relpath(p, ROOT)} ({len(have) + len(new)} rows total)")


def score(kind):
    p = label_path(kind)
    choices = set(jev_decide.QUESTIONS[kind]["criteria"])
    rows = [r for r in read_labels(p) if r.get("kind") == kind]
    labeled = [r for r in rows if r.get("label", "").strip() in choices]
    need = 20
    if not labeled:
        print(f"{kind}: agreement not labeled yet ({len(rows)} rows in {os.path.relpath(p, ROOT)}, 0 labeled; choices: {sorted(choices)})")
        return
    agree = sum(1 for r in labeled if r["jev_choice"] == r["label"].strip())
    conf = Counter((r["jev_choice"], r["label"].strip()) for r in labeled if r["jev_choice"] != r["label"].strip())
    print(f"{kind}: agreement {agree}/{len(labeled)} = {agree/len(labeled):.0%} on {len(labeled)} labeled rows"
          f" ({'enough' if len(labeled) >= need else f'need {need - len(labeled)} more'} to leave shadow)")
    for (j, l), n in conf.most_common():
        print(f"  Jev said {j}, Ryan said {l}: {n}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=sorted(jev_decide.QUESTIONS))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--seed", action="store_true", help="append the day's unlabeled decisions to the label file")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    kinds = sorted(jev_decide.QUESTIONS) if a.all else ([a.kind] if a.kind else [])
    if not kinds:
        ap.error("give --kind or --all")
    for k in kinds:
        if a.seed:
            seed(k, a.date)
        score(k)


if __name__ == "__main__":
    main()
