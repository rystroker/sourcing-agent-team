#!/usr/bin/env python3 -I
"""The main trunk's merge desk (Ryan, 2026-12-17, D-060 one merger, D-062 rep screens once a day). No model.

For each branch a thread said is ready: commits ahead of origin/main, files changed, whether any file is rep-facing,
whether it merges cleanly, and whether it may merge now. Windows and the rep-facing file list are data in
.claude/guardrails.json "main_writers". It only reads; the main trunk merges what it says MERGE NOW, on Ryan's yes.

    python3 -I scripts/merge_desk.py claude/held-triage claude/mvp-msp
    python3 -I scripts/merge_desk.py --at 16:10 claude/x      # as if the time were 4:10 PM ET
    python3 -I scripts/merge_desk.py --check claude/x          # also trial-merge and run the publish checks (HOLD if any fails)
    python3 -I scripts/merge_desk.py --test

--check (Ryan, 2026-12-18, D-NEW-merge-gate): for a branch that merges cleanly, merge origin/main + branch in a temporary
git worktree (removed after) and run (a) the --test of every scripts/*.py the branch changed, (b) check_run.py --test,
(c) check_run for today with the 5:30 baseline rule (check_run.resolve_baseline), counting only findings that block in the
trial tree and not on origin/main alone. Any failure turns MERGE NOW into "HOLD: <check>: <first line>".
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile, time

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


def desk(branches, now, check=False, today=""):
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
        why = ""
        if check and clean and ok:
            t0 = time.time()
            hold, notes = trial(ref, [f for f in files if "/" in f or "." in f], today)
            why = f" [checks {time.time() - t0:.0f}s: {'; '.join(notes)}]"
            if hold:
                ok, when = False, hold
        state = "CONFLICT (thread merges main into its branch first)" if not clean else ("MERGE NOW" if ok else ("HOLD" if when.startswith("HOLD") else "WAIT"))
        rows.append((br, state, f"{ahead} commits, {len(files)} files" + (f"; rep-facing: {', '.join(rep)}" if rep else "") + why, when))
    return rows


def run_py(tree, args, timeout=600):
    """(returncode, output) of `python3 -I <args>` in `tree`; a timeout or crash is a failure."""
    try:
        r = subprocess.run([sys.executable, "-I", *args], cwd=tree, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"


def first_line(out):
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    pick = [l for l in lines if re.search(r"FAIL|BLOCKS|Error|error|Traceback|timed out", l)]
    return (pick or lines or ["no output"])[-1 if not pick else 0][:200]


def blocks(out):
    return {l.strip() for l in out.splitlines() if l.strip().startswith("- BLOCKS:")}


def trial_checks(tree, files, today, runner=run_py, main_tree=None):
    """Run the publish checks in `tree` (origin/main + branch merged). -> (hold_reason or None, notes []).
    `runner(tree, args)` -> (rc, output); injected by the self-test."""
    notes = []
    for f in sorted(files):                      # (a) self-tests of the scripts the branch changed
        path = os.path.join(tree, f)
        if re.fullmatch(r"scripts/[\w.\-]+\.py", f) and f != "scripts/check_run.py" and os.path.exists(path) \
                and '"--test"' in open(path, encoding="utf-8", errors="replace").read():
            rc, out = runner(tree, [f, "--test"])
            if rc:
                return f"HOLD: {f} --test: {first_line(out)}", notes
            notes.append(f"{os.path.basename(f)} --test ok")
    rc, out = runner(tree, ["scripts/check_run.py", "--test"])       # (b)
    if rc:
        return f"HOLD: check_run --test: {first_line(out)}", notes
    notes.append("check_run --test ok")
    if not os.path.isdir(os.path.join(tree, "runs", today)):         # (c)
        notes.append(f"live gate skipped: runs/{today}/ is not in git (not built yet)")
        return None, notes
    rc, out = runner(tree, ["scripts/check_run.py", "--date", today, "--no-write"])
    if rc and "Traceback" in out and not blocks(out):
        notes.append(f"live gate skipped: check_run could not run on the tree ({first_line(out)})")
        return None, notes
    if rc:
        mine = blocks(out)
        if main_tree:                                                # findings origin/main already blocks on are not the branch's
            mine -= blocks(runner(main_tree, ["scripts/check_run.py", "--date", today, "--no-write"])[1])
        if mine:
            return f"HOLD: check_run {today} gate: {sorted(mine)[0][2:].strip()[:200]}", notes
        notes.append("live gate: blocks only what origin/main already blocks on")
    else:
        notes.append(f"live gate {today} ok")
    return None, notes


def trial(ref, files, today, runner=run_py):
    """Trial merge of origin/main + ref in temporary detached worktrees (always removed)."""
    tmp = tempfile.mkdtemp(prefix="merge-desk-")
    wt, mt = os.path.join(tmp, "merged"), os.path.join(tmp, "main")
    try:
        if git("worktree", "add", "-q", "--detach", wt, "origin/main").returncode:
            return None, ["trial worktree failed; checks not run"]
        m = subprocess.run(["git", "merge", "--no-commit", "--no-ff", "-q", ref], cwd=wt, capture_output=True, text=True)
        if m.returncode:
            return f"HOLD: trial merge: {(m.stdout + m.stderr).strip().splitlines()[0][:160]}", []
        if git("worktree", "add", "-q", "--detach", mt, "origin/main").returncode:
            mt = None
        return trial_checks(wt, files, today, runner, mt)
    finally:
        for d in (wt, mt):
            if d and os.path.exists(d):
                git("worktree", "remove", "--force", d)
        shutil.rmtree(tmp, ignore_errors=True)
        git("worktree", "prune")


def test():
    # the gate: a failing branch test turns MERGE NOW into HOLD (planted fake results, no git)
    tmp = tempfile.mkdtemp(prefix="merge-desk-test-")
    try:
        os.makedirs(os.path.join(tmp, "scripts")); os.makedirs(os.path.join(tmp, "runs", "2026-01-02"))
        open(os.path.join(tmp, "scripts", "x.py"), "w").write('if "--test": pass\n')
        fake = lambda rc_for: (lambda tree, args: rc_for(args))
        ok = lambda a: (0, "ok")
        planted = [
            ("branch script test fails", lambda a: (1, "x self-test: 1 of 3 passed") if a[0] == "scripts/x.py" else (0, "ok"), "HOLD: scripts/x.py --test"),
            ("check_run --test fails", lambda a: (1, "FAIL one_door") if a[:2] == ["scripts/check_run.py", "--test"] else (0, "ok"), "HOLD: check_run --test"),
            ("live gate blocks", lambda a: (1, "- BLOCKS: scoreboard: 1 new finding(s), e.g. kinds") if "--date" in a else (0, "ok"), "HOLD: check_run 2026-01-02 gate"),
            ("all pass", ok, None),
        ]
        bad, n = [], 0
        for name, rc_for, want in planted:
            hold, _ = trial_checks(tmp, ["scripts/x.py"], "2026-01-02", fake(rc_for))
            n += 1
            if (want is None and hold) or (want and not (hold or "").startswith(want)):
                bad.append(name)
        hold, notes = trial_checks(tmp, [], "2030-01-01", fake(ok))     # no runs/<date>: live gate skipped, not failed
        n += 1
        if hold or not any("live gate skipped" in x for x in notes):
            bad.append("skip live gate")
        # a block origin/main already has is not the branch's
        same = lambda tree, a: (1, "- BLOCKS: one_door: 6 new") if "--date" in a else (0, "ok")
        hold, _ = trial_checks(tmp, [], "2026-01-02", same, main_tree=tmp)
        n += 1
        if hold:
            bad.append("main-only block")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"merge_desk gate self-test: {n - len(bad)} of {n} passed" + (f"; failed: {bad}" if bad else ""))
    gate_bad = len(bad)
    sp = {"windows_et": {"merge": ["11:30", "15:30"], "rep_facing": "17:45-05:00"}}
    cases = [(False, mins("11:20"), True), (False, mins("11:31"), False), (False, mins("13:00"), False),
             (False, mins("18:00"), True), (True, mins("15:25"), False), (True, mins("18:00"), True), (True, mins("04:30"), True)]
    bad = [(r, n, w) for r, n, w in cases if verdict(r, n, sp)[0] != w]
    print(f"merge_desk self-test: {len(cases) - len(bad)} of {len(cases)} passed")
    return 1 if bad or gate_bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("branches", nargs="*")
    ap.add_argument("--at", help="HH:MM US Eastern, default now")
    ap.add_argument("--check", action="store_true", help="trial-merge each clean branch and run the publish checks")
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
    for br, state, what, when in desk(a.branches, now, a.check, f'{t:%Y-%m-%d}'):
        print(f"- {br}: {state}. {what}. {when}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
