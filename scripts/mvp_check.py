#!/usr/bin/env python3
"""The MVP gate: one command that says whether main is fit to stamp (Ryan, 2026-12-10, "a": the systems-engineer MVP
plan: "one gate script ... green -> tag").

Green means all four hold:
  1. every self-test passes (every scripts/*.py and lib/*.py that takes --test; new scripts join on their own), and none
     of them leaves the working tree changed;
  2. scripts/check_run.py passes on the day's run (its "build" check proves the published apps match a fresh build of
     main);
  3. at least one real Quick check save by a rep is in the shared app db (runs/<d>/launch/engage-checks.json, the
     ArtifactData list of engage_checks the run pulls);
  4. the rules file matches its newest logged change, and PLAN.md's open table is the one data/open-items.csv generates.

  python3 -I scripts/mvp_check.py --date 2026-12-10            # writes runs/<d>/mvp-check.md, exits 0 when green
  python3 -I scripts/mvp_check.py --date 2026-12-10 --tag-message   # prints the annotated tag's message (green only)
  python3 -I scripts/mvp_check.py --test
"""
import argparse, glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I"]
REPS = {"ben", "mike"}


def tree_state():
    return subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout


def self_tests(root=ROOT):
    files = sorted(glob.glob(os.path.join(root, "scripts", "*.py")) + glob.glob(os.path.join(root, "lib", "*.py")))
    return [f for f in files if os.path.basename(f) != "mvp_check.py" and '"--test"' in open(f, encoding="utf-8").read()]


def run(cmd, timeout=900):
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "timed out"


def rep_saves(path):
    """Quick check saves by a rep in the pulled engage_checks list (docs as ArtifactData lists them, or bare)."""
    if not os.path.exists(path):
        return None
    try:
        raw = json.load(open(path, encoding="utf-8"))
    except (ValueError, OSError):
        return None
    docs = raw.get("docs", raw) if isinstance(raw, dict) else raw
    out = []
    for d in docs or []:
        x = d.get("data", d) if isinstance(d, dict) else {}
        if str(x.get("rep", "")).lower() in REPS and (x.get("financing") or x.get("project_ok")):
            out.append(x.get("builder") or "?")
    return out


def gate(date, run_dir=None):
    run_dir = run_dir or os.path.join(ROOT, "runs", date)
    res, before = [], tree_state()
    for f in self_tests():
        rc, out = run(PY + [f, "--test"])
        rel = os.path.relpath(f, ROOT)
        res.append(("self-test", rel, rc == 0, out.splitlines()[-1][:120] if out else ""))
        after = tree_state()
        if after != before:
            res.append(("clean tree", rel, False, "the self-test left the working tree changed: " +
                        ", ".join(sorted(set(after.splitlines()) - set(before.splitlines())))[:200]))
            before = after
    rc, out = run(PY + [os.path.join(ROOT, "scripts", "check_run.py"), "--date", date, "--run-dir", run_dir, "--no-write"])
    fails = [l for l in out.splitlines() if l.startswith("| ") and "| FAIL |" in l]
    res.append(("check_run", f"runs/{date}", rc == 0, "all checks pass" if rc == 0 else "; ".join(l.split("|")[1].strip() for l in fails)[:200]))
    saves = rep_saves(os.path.join(run_dir, "launch", "engage-checks.json"))
    res.append(("rep save", "engage_checks", bool(saves),
                "not pulled for this run" if saves is None else (f"{len(saves)} rep save(s): " + ", ".join(saves[:5])) if saves else "no rep save yet"))
    rc, out = run(PY + [os.path.join(ROOT, "scripts", "rules_log.py"), "--check"])
    res.append(("rules logged", "rules/prioritization.json", rc == 0, out.splitlines()[-1][:120] if out else ""))
    rc, out = run(PY + [os.path.join(ROOT, "scripts", "open_items.py"), "--check"])
    res.append(("open items", "data/open-items.csv", rc == 0, out.splitlines()[-1][:120] if out else ""))
    return res


def render(date, res):
    green = all(ok for _, _, ok, _ in res)
    L = [f"# MVP gate, {date}: {'GREEN' if green else 'NOT GREEN'}", "",
         "Ryan, 2026-12-10: tag `mvp-2026-12-10` only when this is green (`scripts/mvp_check.py`).", "",
         "| Check | On | Result | Detail |", "|---|---|---|---|"]
    L += [f"| {k} | `{on}` | {'pass' if ok else 'FAIL'} | {d.replace('|', '/')} |" for k, on, ok, d in res]
    return green, "\n".join(L) + "\n"


def tag_message(date, res):
    rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import check_run
    schemas = sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "schemas", "**", "*.json"), recursive=True))
    n_tests = sum(1 for k, *_ in res if k == "self-test")
    save = next((d for k, _, _, d in res if k == "rep save"), "")
    return "\n".join([f"MVP {date}", "",
                      f"Gate: GREEN (scripts/mvp_check.py, runs/{date}/mvp-check.md)",
                      f"Self-tests: {n_tests} passed; check_run: {len(check_run.CHECKS)} checks passed on runs/{date}",
                      f"Rep saves: {save}",
                      f"Rules version: {rules.get('version')}",
                      f"Schemas ({len(schemas)}): " + ", ".join(schemas),
                      "Open items: data/open-items.csv (PLAN.md section 12)"])


def _test():
    import tempfile
    d = tempfile.mkdtemp()
    p = os.path.join(d, "e.json")
    json.dump({"docs": [{"id": "a", "data": {"rep": "ben", "builder": "JR Homes", "financing": "Not asked"}},
                        {"id": "b", "data": {"rep": "", "builder": "Test", "financing": "x"}}]}, open(p, "w"))
    ok = [rep_saves(p) == ["JR Homes"], rep_saves(os.path.join(d, "missing.json")) is None,
          "mvp_check.py" not in " ".join(self_tests()), any(f.endswith("loop.py") for f in self_tests())]
    g, txt = render("2026-01-01", [("self-test", "x", True, ""), ("rep save", "engage_checks", False, "no rep save yet")])
    ok += [not g and "NOT GREEN" in txt]
    print("mvp_check self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--run-dir"); ap.add_argument("--tag-message", action="store_true")
    ap.add_argument("--no-write", action="store_true"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(_test())
    if not a.date:
        ap.error("--date is required")
    res = gate(a.date, a.run_dir)
    green, text = render(a.date, res)
    if not a.no_write:
        out = os.path.join(a.run_dir or os.path.join(ROOT, "runs", a.date), "mvp-check.md")
        open(out, "w", encoding="utf-8").write(text)
    print(tag_message(a.date, res) if (a.tag_message and green) else text)
    sys.exit(0 if green else 1)


if __name__ == "__main__":
    main()
