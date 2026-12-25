#!/usr/bin/env python3 -I
"""Build today's base run folder by code alone, so no run ever waits for another run (Ryan, 2026-12-24, "A": one pipeline;
"this morning the process broke again"). On 2026-12-24 the morning run was blocked at its publish gate and pushed nothing,
and every Data refresh then stopped at "waiting for the 6:02 am run" for a day.

  python3 -I scripts/day_start.py --date <today>          builds only when runs/<today>/rough-state.json is missing
  python3 -I scripts/day_start.py --date <today> --force  rebuilds

The chain is the morning order's code steps (daily SKILL "Rehearsing a change"): Market Data, the day's sheet folder, lead
triage, candidates, the Call List, the master ranking, leads, gates, the ledger sync, the Pool, the Rough. No model, no
connector, no HubSpot write. It reads the newest pulls on or before the date; the refresh's own pulls follow it.
A failed step is reported and the chain goes on where the next step can still run; exit 1 only when rough-state.json was
not written. Stdlib only."""
import argparse, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = [("market_data.py", ["--date", "{d}"]), ("market_data.py", ["--emit-sheet", "--date", "{d}"]),
         ("lead_triage.py", ["--snap", "{d}", "--date", "{d}"]), ("prioritize.py", ["--date", "{d}"]),
         ("build_call_list.py", ["--date", "{d}"]), ("master_ranking.py", ["--date", "{d}"]),
         ("leads.py", ["--date", "{d}"]), ("gates.py", ["--date", "{d}"]), ("funnel.py", ["--sync", "--date", "{d}"]),
         ("pool.py", ["--date", "{d}"]), ("rough.py", ["--date", "{d}"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    target = os.path.join(ROOT, "runs", a.date, "rough-state.json")
    if os.path.exists(target) and not a.force:
        print(f"DAY START {a.date}: base already built (rough-state.json on file); nothing to do")
        return 0
    os.makedirs(os.path.dirname(target), exist_ok=True)
    failed = []
    for script, args in STEPS:
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", script)] + [x.format(d=a.date) for x in args],
                           cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            failed.append(f"{script} ({(r.stderr or r.stdout).strip().splitlines()[-1][:160] if (r.stderr or r.stdout).strip() else 'no output'})")
    ok = os.path.exists(target)
    print(f"DAY START {a.date}: base {'built by code' if ok else 'NOT built'} ({len(STEPS) - len(failed)} of {len(STEPS)} steps)"
          + ("; failed: " + "; ".join(failed) if failed else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
