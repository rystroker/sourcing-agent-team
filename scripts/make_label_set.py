#!/usr/bin/env python3 -I
"""Sample candidate rows for Ryan to label (call / skip / wait), stratified across tiers and drops.

    python3 -I scripts/make_label_set.py --date 2026-11-27 [--n 40] [--seed 20261127] [--markets Houston,Charlotte]

Writes evals/call-list-labels.csv with blank `label` and `why` columns. Does not overwrite an
existing labels file unless --force (labels are Ryan's work).
"""
import argparse, csv, datetime as dt, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--date", default=dt.date.today().isoformat()); ap.add_argument("--n", type=int, default=40)
ap.add_argument("--seed", type=int, default=20261127); ap.add_argument("--markets", default="Houston,Charlotte")
ap.add_argument("--force", action="store_true")
a = ap.parse_args()
out = os.path.join(ROOT, "evals", "call-list-labels.csv")
if os.path.exists(out) and not a.force:
    sys.exit(f"{os.path.relpath(out, ROOT)} exists; use --force to resample (labels would be lost)")
rows = list(csv.DictReader(open(os.path.join(ROOT, "runs", a.date, "candidates.csv"), newline="", encoding="utf-8")))
mk = [m.strip() for m in a.markets.split(",")]
rows = [x for x in rows if x["metro"].strip() in mk and (x["status"] == "dropped" or x["is_builder_best"] == "1")]
strata = {
    "tier 1 ranked": lambda x: x["section"] == "ranked" and x["tier"] == "1",
    "tier 3 ranked": lambda x: x["section"] == "ranked" and x["tier"] == "3",
    "tier 4 ranked": lambda x: x["section"] == "ranked" and x["tier"] == "4",
    "unverified stage": lambda x: x["section"] == "unverified stage",
    "dropped: outside_lot_band": lambda x: x["drop_reason"] == "outside_lot_band" and x["type"].startswith("Project"),
    "dropped: stage_not_a_fit": lambda x: x["drop_reason"] == "stage_not_a_fit" and x["type"].startswith("Project"),
    "dropped: land": lambda x: x["status"] == "dropped" and x["type"].startswith("Builder land"),
}
quota = {"tier 1 ranked": 12, "tier 3 ranked": 4, "tier 4 ranked": 8, "unverified stage": 4,
         "dropped: outside_lot_band": 5, "dropped: stage_not_a_fit": 5, "dropped: land": 2}
rng = random.Random(a.seed); picked = []
for name, f in strata.items():
    pool = [x for x in rows if f(x)]
    # keep both metros represented
    rng.shuffle(pool)
    k = min(quota[name], len(pool))
    hou = [x for x in pool if x["metro"] == "Houston"]; cha = [x for x in pool if x["metro"] != "Houston"]
    take = hou[: (k + 1) // 2] + cha[: k // 2]
    take += [x for x in pool if x not in take][: k - len(take)]
    for x in take: x["stratum"] = name
    picked += take
picked = picked[: a.n]
cols = ["key","builder","metro","county","project","site_code","type","stage","entered_stage_on","lots","homes_permitted",
        "stratum","tier_at_sampling","section_at_sampling","drop_reason_at_sampling","why_rules_say","label","why"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
    for x in picked:
        x["tier_at_sampling"] = x["tier"]; x["section_at_sampling"] = x["section"]; x["drop_reason_at_sampling"] = x["drop_reason"]
        x["why_rules_say"] = x["why"] or x["drop_detail"]; x["label"] = ""; x["why"] = ""
        w.writerow(x)
print(f"wrote {len(picked)} rows -> {os.path.relpath(out, ROOT)}  (seed {a.seed})")
from collections import Counter
print(dict(Counter(x['stratum'] for x in picked)), dict(Counter(x['metro'] for x in picked)))
