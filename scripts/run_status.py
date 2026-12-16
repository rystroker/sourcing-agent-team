#!/usr/bin/env python3
"""Writes the status line of runs/<date>/run-status.md: the first line after the title is APPS PUBLISHED / APPS NOT PUBLISHED.

Ryan, 2026-12-16 ("yes, execute all five changes"; cc as the systems engineer: "the writer can't save a bad file"): the
2026-12-16 morning run wrote run-status.md without its status line, and the 7:37 Data refresh stopped on it. A script
writes the line now, from data/publish-ledger.csv (the record of every publish), never from memory:

  python3 -I scripts/run_status.py --date <d>            set the line from the ledger (both apps published today?)
  python3 -I scripts/run_status.py --date <d> --not-published "<reason>"   when the run stopped before publishing
  python3 -I scripts/run_status.py --fix-staged          the pre-commit hook: a staged run-status.md without the line
                                                         gets it from the ledger and is re-staged (never blocks a commit)
  python3 -I scripts/run_status.py --test
"""
import argparse, csv, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "data", "publish-ledger.csv")
LINE = re.compile(r"\**APPS (NOT )?PUBLISHED\b")


def ledger_line(date, ledger=LEDGER):
    """'APPS PUBLISHED: GTM vN / Reps vM (data/publish-ledger.csv)' for the newest publish of each app on <date>,
    or the NOT PUBLISHED line naming what is missing."""
    rows = list(csv.DictReader(open(ledger, encoding="utf-8"))) if os.path.exists(ledger) else []
    last = {}
    for r in rows:
        if str(r.get("time_utc") or r.get("published_utc") or "").startswith(date):
            last[r.get("app")] = r.get("version")
    if last.get("gtm") and last.get("reps"):
        return f"APPS PUBLISHED: GTM {last['gtm']} / Reps {last['reps']} (data/publish-ledger.csv)"
    miss = [a for a in ("gtm", "reps") if not last.get(a)]
    return f"APPS NOT PUBLISHED: no {' or '.join(m.upper() if m == 'gtm' else 'Reps' for m in miss)} publish recorded for {date} in data/publish-ledger.csv"


def set_line(path, line):
    """Put <line> first after the title; drop any older status line. Returns True when the file changed."""
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    lines = text.splitlines()
    title = lines[0] if lines and lines[0].startswith("#") else f"# Run status, {os.path.basename(os.path.dirname(path))}"
    body = [l for l in (lines[1:] if lines and lines[0].startswith("#") else lines) if not LINE.match(l.strip())]
    while body and not body[0].strip():
        body.pop(0)
    new = "\n".join([title, "", line, ""] + body).rstrip("\n") + "\n"
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        return True
    return False


def has_line(path):
    first = next((l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")), "")
    return bool(LINE.match(first))


def fix_staged():
    g = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=AM"], cwd=ROOT, capture_output=True, text=True)
    for f in g.stdout.split():
        m = re.match(r"runs/(\d{4}-\d{2}-\d{2})/run-status\.md$", f)
        if m and os.path.exists(os.path.join(ROOT, f)) and not has_line(os.path.join(ROOT, f)):
            set_line(os.path.join(ROOT, f), ledger_line(m.group(1)))
            subprocess.run(["git", "add", f], cwd=ROOT)
            print(f"run_status: {f} had no APPS line; set from data/publish-ledger.csv", file=sys.stderr)
    return 0


def self_test():
    import tempfile
    d = tempfile.mkdtemp()
    led = os.path.join(d, "l.csv")
    open(led, "w").write("time_utc,app,version\n2026-01-02T11:00:00Z,gtm,v9\n2026-01-02T11:00:00Z,reps,v8\n2026-01-03T11:00:00Z,gtm,v10\n")
    ok = ledger_line("2026-01-02", led) == "APPS PUBLISHED: GTM v9 / Reps v8 (data/publish-ledger.csv)"
    ok &= ledger_line("2026-01-03", led).startswith("APPS NOT PUBLISHED: no Reps publish")
    p = os.path.join(d, "2026-01-02", "run-status.md"); os.makedirs(os.path.dirname(p))
    open(p, "w").write("# Run status, 2026-01-02\n\nThis was a cloud run.\n")
    ok &= not has_line(p) and set_line(p, "APPS PUBLISHED: x") and has_line(p) and "This was a cloud run." in open(p).read()
    ok &= not set_line(p, "APPS PUBLISHED: x")   # idempotent
    print("run_status self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--not-published", default=None)
    ap.add_argument("--fix-staged", action="store_true"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.fix_staged:
        return fix_staged()
    if not a.date:
        ap.error("--date is required")
    line = f"APPS NOT PUBLISHED: {a.not_published}" if a.not_published else ledger_line(a.date)
    p = os.path.join(ROOT, "runs", a.date, "run-status.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    set_line(p, line)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
