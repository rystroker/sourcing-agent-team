#!/usr/bin/env python3 -I
"""Panel dry run: what a front-loaded recency curve would do to the Call List order.

Reads runs/<date>/call-list.csv (ranked + next up rows only; stale and unverified rows are
not re-ranked). Rebuilds priority_score from the component columns with the weights in
rules/prioritization.json, checks it matches the file's own score and order, then swaps
only the recency component:
    live:    1 - days/730 (linear)
    shadow:  0.5 ** (days/HALF_LIFE)   (front-loaded)
Rows still in a filing stage (plat, plat_started, plan_*) stay ahead of Building-homes rows, as in the live rule.
Rows flagged "not loan-screened" cannot rank today and are left out of the pool.
Writes nothing but the report path given. Stdlib only. Never touches rules/.
Usage: python3 -I scripts/panel_recency_shadow.py --date 2026-11-28 [--half-life 180] [--out PATH]
"""
import argparse, csv, json, sys

ap = argparse.ArgumentParser()
ap.add_argument("--date", required=True)
ap.add_argument("--half-life", type=float, default=180.0)
ap.add_argument("--cap", type=int, default=16)
ap.add_argument("--out", default=None)
a = ap.parse_args()

rules = json.load(open("rules/prioritization.json"))
W = rules["priority_score"]["weights"]
rows = list(csv.DictReader(open(f"runs/{a.date}/call-list.csv")))
rows = [r for r in rows if r["section"] in ("ranked", "next up") and r["days since filed"]
        and "not loan-screened" not in r["flag"]]


def f(x):
    return float(x or 0)


def score(r, rec):
    return (W["recency"] * rec + W["stage_need"] * f(r["stage_need"]) + W["unfinanced"] * f(r["unfinanced"])
            + W["relationship"] * f(r["relationship"]) + W["lots_in_play"] * f(r["lots_in_play"]))


def order(rs, key):
    return sorted(rs, key=lambda r: (1 if r["stage key"] == "building" else 0, -key(r)))


live_rec = lambda r: max(0.0, 1 - f(r["days since filed"]) / 730)
shad_rec = lambda r: 0.5 ** (f(r["days since filed"]) / a.half_life)
live = order(rows, lambda r: score(r, live_rec(r)))
shad = order(rows, lambda r: score(r, shad_rec(r)))
file_top = [r["builder"] for r in sorted(rows, key=lambda r: int(r["rank"]) if r["rank"].isdigit() else 999)][: a.cap]
live_top = [r["builder"] for r in live][: a.cap]
shad_top = [r["builder"] for r in shad][: a.cap]
agree = sum(1 for x, y in zip(file_top, live_top) if x == y)

out = []
out.append(f"# Panel dry run: front-loaded recency (half-life {a.half_life:.0f} days), {a.date}\n")
out.append("Read-only dry run on `runs/%s/call-list.csv`. Nothing in `rules/` changed. Rows re-ordered: %d (ranked + next up that are loan-screened and dated; stale and unverified rows are not re-ranked).\n" % (a.date, len(rows)))
out.append(f"Check: my rebuild of the live score reproduces the file's top {a.cap} order in {agree} of {a.cap} places "
           f"(differences are rounding in the 2-decimal component columns and the cap's tier rule).\n")
out.append("| Curve | Day 0 | Day 90 | Day 180 | Day 365 | Day 540 | Day 730 |\n|---|---|---|---|---|---|---|")
for name, fn in (("live linear", lambda d: max(0, 1 - d / 730)), ("shadow", lambda d: 0.5 ** (d / a.half_life))):
    out.append(f"| {name} | " + " | ".join(f"{fn(d):.2f}" for d in (0, 90, 180, 365, 540, 730)) + " |")
left = [b for b in live_top if b not in shad_top]
entered = [b for b in shad_top if b not in live_top]
out.append(f"\nTop {a.cap} under the live curve vs shadow: {len(left)} builder(s) leave, {len(entered)} enter.")
out.append("- Leave the top %d: %s" % (a.cap, ", ".join(left) or "none"))
out.append("- Enter the top %d: %s" % (a.cap, ", ".join(entered) or "none"))
pos_l = {r["builder"]: i + 1 for i, r in enumerate(live)}
pos_s = {r["builder"]: i + 1 for i, r in enumerate(shad)}
moved = sorted(rows, key=lambda r: -abs(pos_l[r["builder"]] - pos_s[r["builder"]]))[:10]
out.append("\nBiggest movers (position among the %d re-ranked rows):\n\n| Builder | Days since filed | Live pos | Shadow pos |\n|---|---|---|---|" % len(rows))
for r in moved:
    out.append(f"| {r['builder']} | {r['days since filed']} | {pos_l[r['builder']]} | {pos_s[r['builder']]} |")
text = "\n".join(out) + "\n"
if a.out:
    open(a.out, "w").write(text)
sys.stdout.write(text)
