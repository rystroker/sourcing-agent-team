#!/usr/bin/env python3
"""Fail when the shared files disagree with what Ryan last decided.

Phase 1 of the always-on Strategist (Ryan, 2026-12-01): one memory, kept aligned by a
code check instead of another paragraph. Policy is data in reference/alignment.json.

    python3 -I scripts/check_alignment.py            exit 0 = aligned, 1 = findings
    python3 -I scripts/check_alignment.py --test     proves the check can fail

Stdlib only; reads files, writes nothing (except a temp copy under --test).
"""
import glob, json, os, re, sys, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dig(obj, path):
    for key in path.split("."):
        obj = obj[key]
    return obj


def check(root):
    policy = json.load(open(os.path.join(root, "reference", "alignment.json")))
    findings = []
    files = sorted({p for pat in policy["files"] for p in glob.glob(os.path.join(root, pat))})
    for path in files:
        rel = os.path.relpath(path, root)
        for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            for r in policy["retired"]:
                if re.search(r["pattern"], line) and not (r.get("allow_if") and re.search(r["allow_if"], line)):
                    findings.append(f"{rel}:{n}: retired statement /{r['pattern']}/ - {r['why']}")
    # the decisions register is the one writer of retired wording from 2026-12-11 (Ryan: "C"): a shared file that still
    # says what a decision retired fails, unless the line names the change (superseded, retired, "was", a D- id)
    dp = os.path.join(root, "data", "decisions.csv")
    if os.path.exists(dp):
        import csv as _csv
        allow = r"(?i)superseded|retire|until 20\d\d|\bwas\b|\bD-\d{3}"
        for row in _csv.DictReader(open(dp, newline="", encoding="utf-8")):
            for phrase in filter(None, (x.strip() for x in (row.get("retired_wording") or "").split("|"))):
                pat = re.compile(re.escape(phrase), re.I)
                for path in files:
                    rel = os.path.relpath(path, root)
                    for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
                        if pat.search(line) and not re.search(allow, line):
                            findings.append(f"{rel}:{n}: wording retired by {row['id']} (\"{phrase}\") - {row['rule_in_force']}")
    rules = json.load(open(os.path.join(root, "rules", "prioritization.json")))
    for m in policy["rules_must_match"]:
        try:
            got = dig(rules, m["rules_path"])
        except (KeyError, TypeError):
            got = "missing"
        if got != m["equals"]:
            findings.append(f"rules/prioritization.json: {m['rules_path']} is {got!r}, expected {m['equals']!r} - {m['why']}")
    for q in policy["required"]:
        text = open(os.path.join(root, q["file"]), encoding="utf-8").read()
        if q["text"] not in text:
            findings.append(f"{q['file']}: missing required statement \"{q['text']}\"")
    # One home per fact (PLAN.md section 1, 2026-12-02): a fact that lives in scripts/facts.py or the rules file must not
    # come back as a private copy inside another script.
    for c in policy.get("code_copies", []):
        for path in sorted(glob.glob(os.path.join(root, c["files"]))):
            rel = os.path.relpath(path, root)
            if rel in c.get("except", []):
                continue
            for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
                if re.search(c["pattern"], line):
                    findings.append(f"{rel}:{n}: private copy /{c['pattern']}/ - {c['why']}")
    return findings, len(files)


def self_test():
    tmp = tempfile.mkdtemp(prefix="alignment-test-")
    try:
        for d in ("reference", "rules", ".claude/agents", ".claude/skills"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(tmp, d))
        for f in ("CLAUDE.md", "README.md"):
            shutil.copy(os.path.join(ROOT, f), os.path.join(tmp, f))
        p = os.path.join(tmp, ".claude/agents/scoreboard.md")
        s = open(p).read().replace("The Rough (25 builders per rep, rolling", "Hand size (25 per rep per loop")
        open(p, "w").write(s)
        found, _ = check(tmp)
        ok = any("scoreboard.md" in f and "retired" in f for f in found) and any("missing required" in f for f in found)
        print("self-test:", "PASS (a planted stale number was caught)" if ok else "FAIL (planted stale number not caught)")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(self_test())
    found, n = check(ROOT)
    for f in found:
        print(f)
    print(f"alignment: {len(found)} finding(s) across {n} files")
    sys.exit(1 if found else 0)
