#!/usr/bin/env python3 -I
"""The main trunk's merge desk (Ryan, 2026-12-17, D-060 one merger, D-062 rep screens once a day). No model.

For each branch a thread said is ready: commits ahead of origin/main, files changed, whether any file is rep-facing,
whether it merges cleanly, and whether it may merge now. Windows and the rep-facing file list are data in
.claude/guardrails.json "main_writers". It only reads; the main trunk merges what it says MERGE NOW, on Ryan's yes.

    python3 -I scripts/merge_desk.py claude/held-triage claude/mvp-msp
    python3 -I scripts/merge_desk.py --at 16:10 claude/x      # as if the time were 4:10 PM ET
    python3 -I scripts/merge_desk.py --test
"""
import argparse, datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def spec():
    with open(os.path.join(ROOT, ".claude", "guardrails.json"), encoding="utf-8") as f:
        return json.load(f)["main_writers"]


def mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def verdict(rep, now, sp):
    """(may_merge_now, when) for a branch, at minute-of-day `now` (US Eastern)."""
    a, b = sp["windows_et"]["rep_facing"].split("-")
    in_rep = now >= mins(a) or now < mins(b)
    if rep:
        return in_rep, f"rep-facing: merge {a}-{b} ET, live with the morning run"
    ok = any(mins(w) - 15 <= now <= mins(w) for w in sp["windows_et"]["merge"]) or in_rep
    return ok, "windows " + ", ".join(sp["windows_et"]["merge"]) + f" ET (15 min before each), or {a}-{b}"


def desk(branches, now):
    sp = spec()
    git("fetch", "-q", "origin")
    rows = []
    for br in branches:
        ref = br if br.startswith("origin/") else "origin/" + br
        if git("rev-parse", "--verify", "-q", ref).returncode:
            rows.append((br, "NOT FOUND", "", "")); continue
        ahead = git("rev-list", "--count", f"origin/main..{ref}").stdout.strip()
        files = [f for f in git("diff", "--name-only", f"origin/main...{ref}").stdout.split() if f]
        rep = [f for f in files if f in sp["rep_facing"]]
        clean = git("merge-tree", "--write-tree", "origin/main", ref).returncode == 0
        if "data/decisions.csv" in files and "D-NEW" in git("diff", f"origin/main...{ref}", "--", "data/decisions.csv").stdout:
            files.append("(new decisions: run scripts/decisions.py --number after the merge)")
        ok, when = verdict(bool(rep), now, sp)
        if br.split("origin/")[-1].startswith("release/"):   # Release results are data: any time, the release step 0 way
            ok, when = True, "release: any time (release.md step 0 merge)"
        state = "CONFLICT (thread merges main into its branch first)" if not clean else ("MERGE NOW" if ok else "WAIT")
        rows.append((br, state, f"{ahead} commits, {len(files)} files" + (f"; rep-facing: {', '.join(rep)}" if rep else ""), when))
    return rows


def test():
    sp = {"windows_et": {"merge": ["11:30", "15:30"], "rep_facing": "17:45-05:00"}}
    cases = [(False, mins("11:20"), True), (False, mins("11:31"), False), (False, mins("13:00"), False),
             (False, mins("18:00"), True), (True, mins("15:25"), False), (True, mins("18:00"), True), (True, mins("04:30"), True)]
    bad = [(r, n, w) for r, n, w in cases if verdict(r, n, sp)[0] != w]
    print(f"merge_desk self-test: {len(cases) - len(bad)} of {len(cases)} passed")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("branches", nargs="*")
    ap.add_argument("--at", help="HH:MM US Eastern, default now")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    try:
        from zoneinfo import ZoneInfo
        t = datetime.datetime.now(ZoneInfo("America/New_York"))
    except Exception:
        t = datetime.datetime.utcnow() - datetime.timedelta(hours=5)
    now = mins(a.at) if a.at else t.hour * 60 + t.minute
    print(f"Merge desk {t:%Y-%m-%d} at {now // 60:02d}:{now % 60:02d} ET")
    for br, state, what, when in desk(a.branches, now):
        print(f"- {br}: {state}. {what}. {when}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
