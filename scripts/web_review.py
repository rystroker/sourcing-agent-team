#!/usr/bin/env python3 -I
"""The Web presence review (Ryan, 2026-12-11, D-020: "Review Dec 18: over 20% released -> back to lowering rank only";
expert panel: also report what released builders did). Reads files only:
  runs/*/web-holds.csv                      every builder held in "Needs review: web presence", by day
  the newest runs/*/launch/picks.json       Ryan's releases (a pick with released_at)
  the newest runs/*/rough-state.json        touches and engagement for builders now in a Rough (slots, exited)

    python3 -I scripts/web_review.py --since 2026-12-11 [--date 2026-12-18]
Stdlib only."""
import argparse, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THRESHOLD = 0.20


def newest(pattern, date):
    ps = [p for p in sorted(glob.glob(os.path.join(ROOT, pattern))) if p.split(os.sep)[-3 if "launch" in pattern else -2] <= date]
    return ps[-1] if ps else None


def review(since, date):
    held = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "web-holds.csv"))):
        d = p.split(os.sep)[-2]
        if since <= d <= date:
            for r in csv.DictReader(open(p, encoding="utf-8")):
                held.setdefault(r["builder"], r.get("held_on") or d)
    pp = newest("runs/*/launch/picks.json", date)
    rel = {}
    if pp:
        pk = json.load(open(pp, encoding="utf-8"))
        for x in (pk.get("docs", pk) if isinstance(pk, dict) else pk):
            x = x.get("data", x) if isinstance(x, dict) else {}
            if x.get("released_at") and x.get("pick") in ("Ben", "Mike"):
                rel[x.get("builder", "")] = (x["pick"], str(x["released_at"])[:10])
    sp = newest("runs/*/rough-state.json", date)
    act = {}
    if sp:
        st = json.load(open(sp, encoding="utf-8"))
        for tag, r in st.get("reps", {}).items():
            for s in r.get("slots") or []:
                if isinstance(s, dict) and s.get("builder"):
                    act[s["builder"]] = {"touches": s.get("touches", 0), "engaged": s.get("status") == "locked"}
            for e in r.get("exited") or []:
                if "engaged" in str(e.get("reason", "")):
                    act.setdefault(e.get("builder", ""), {})["engaged"] = True
    released = [b for b in held if b in rel and rel[b][1] >= held[b]]
    rate = len(released) / len(held) if held else 0.0
    return held, released, rel, act, rate


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", default="2026-12-11")
    ap.add_argument("--date", default="9999-12-31")
    a = ap.parse_args()
    held, released, rel, act, rate = review(a.since, a.date)
    print(f"Web presence review since {a.since}: {len(held)} held, {len(released)} released by Ryan ({rate:.0%}); "
          f"threshold {THRESHOLD:.0%} -> " + ("switch to lowering rank only (D-020)" if rate > THRESHOLD else "keep the hold"))
    for b in sorted(held):
        x = act.get(b, {})
        print(f"  {b}: held {held[b]}" + (f"; released to {rel[b][0]} {rel[b][1]}; touches {x.get('touches', 0)}, "
                                           f"{'engaged' if x.get('engaged') else 'not engaged'}" if b in released else "; still held"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
