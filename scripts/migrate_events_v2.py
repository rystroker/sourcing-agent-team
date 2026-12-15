#!/usr/bin/env python3 -I
"""Lead Ledger chunk 2 (Ryan, 2026-12-14: "start lead ledger chunk 2"): one-time migration of data/events/funnel.csv to the
v2 event contract (schemas/events/funnel.schema.json). Stdlib only. Run once; a second run changes nothing.

  * three columns are added: event_time (when it happened: the row's ts, a date where only the date is known),
    recorded_time (when the row entered the log: the commit time of the line, from git blame; nothing estimated),
    schema_version ("1" for every row written before this migration).
  * a builder keyed by name (n:...) is re-keyed to its registry id when the registry now knows it (deal companies, added
    from the Builder Deal Pipeline pull); one that is still unknown keeps its name key and stays on the report.
  * an inbound touch with no actor gets actor "builder" (the builder sent it).
  * illegal-order rows are history: left as they are, reported as legacy, never enforced.
Writes data/events/migrations/<date>-v2.json: sha256 before and after, counts, and every changed row (before/after), so
the change can be checked and reverted (git revert of the commit, or restore the before values from that file).

    python3 -I scripts/migrate_events_v2.py --date 2026-12-15 [--dry]
"""
import argparse, csv, hashlib, json, os, subprocess, sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
LOG = os.path.join(ROOT, "data", "events", "funnel.csv")
NEW = ["event_time", "recorded_time", "schema_version"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def blame_times(path):
    """{line number (1-based): committer time UTC ISO} for every committed line of the file."""
    out = subprocess.run(["git", "blame", "--line-porcelain", "--", os.path.relpath(path, ROOT)], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    times, cur, t = {}, None, None
    for ln in out:
        p = ln.split(" ")
        if len(p) >= 3 and len(p[0]) == 40 and p[1].isdigit() and p[2].isdigit():
            cur = int(p[2])
        elif ln.startswith("committer-time "):
            t = datetime.fromtimestamp(int(ln.split()[1]), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        elif ln.startswith("\t") and cur is not None:
            times[cur] = t
    return times


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    import funnel as FN, registry as R
    with open(LOG, newline="", encoding="utf-8") as f:
        head = next(csv.reader(f))
    if all(c in head for c in NEW):
        print("already migrated: nothing to do")
        return 0
    if subprocess.run(["git", "diff", "--quiet", "--", os.path.relpath(LOG, ROOT)], cwd=ROOT).returncode:
        sys.exit("funnel.csv has uncommitted changes: commit them first (recorded_time comes from git blame)")
    before = sha(LOG)
    rows = list(csv.DictReader(open(LOG, encoding="utf-8")))
    bt = blame_times(LOG)
    reg = R.Registry()
    changed, rekey, actor = [], 0, 0
    for i, r in enumerate(rows):
        old = dict(r)
        r["event_time"] = r["ts"]
        r["recorded_time"] = bt.get(i + 2, "")
        r["schema_version"] = "1"
        if r["builder_id"].startswith("n:"):
            bid = reg.resolve(r.get("builder") or "", None)
            if bid:
                r["project_id"] = bid + r["project_id"][len(r["builder_id"]):]
                r["builder_id"] = bid
                rekey += 1
        if not r["actor"] and r["stage"] == "touch" and r["outcome"].endswith(" in"):
            r["actor"] = "builder"
            actor += 1
        if any(old.get(k) != r.get(k) for k in ("builder_id", "project_id", "actor")):
            changed.append({"line": i + 2, "before": {k: old[k] for k in ("builder_id", "project_id", "actor")},
                            "after": {k: r[k] for k in ("builder_id", "project_id", "actor")}, "builder": r.get("builder")})
    cols = FN.COLS
    missing = [c for c in NEW if c not in cols]
    if missing:
        sys.exit(f"funnel.COLS lacks {missing}: update scripts/funnel.py first")
    no_rt = sum(1 for r in rows if not r["recorded_time"])
    print(f"{len(rows)} rows: event_time and schema_version 1 on all; recorded_time from git on {len(rows) - no_rt} "
          f"({no_rt} without a commit); {rekey} re-keyed from a name to a registry id; {actor} inbound touches given actor 'builder'")
    if a.dry:
        return 0
    with open(LOG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({c: r.get(c, "") or "" for c in cols} for r in rows)
    os.makedirs(os.path.join(ROOT, "data", "events", "migrations"), exist_ok=True)
    rec = {"migration": "funnel-v2", "date": a.date, "why": "Lead Ledger chunk 2 (Ryan, 2026-12-14: \"start lead ledger chunk 2\")",
           "sha256_before": before, "sha256_after": sha(LOG), "rows": len(rows), "rekeyed": rekey, "actor_builder": actor,
           "recorded_time_missing": no_rt, "changed_rows": changed}
    json.dump(rec, open(os.path.join(ROOT, "data", "events", "migrations", f"{a.date}-v2.json"), "w", encoding="utf-8"), indent=1)
    print(f"written; record data/events/migrations/{a.date}-v2.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
