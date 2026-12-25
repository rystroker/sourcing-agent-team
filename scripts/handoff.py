#!/usr/bin/env python3 -I
"""A refused push never loses work and never stops a run (Ryan, 2026-12-24, "A": one pipeline).

On 2026-12-24 the cloud permission check refused `git push origin main` twice in the Radar release (after it read paid
contacts, committing the contact-lookup ledgers), so 28 rule-approved leads got no HubSpot record. A run cannot make that
check say yes, so the run no longer depends on it: what it would have pushed travels as a patch through the GTM app db,
and the next run that pushes (the Data refresh) applies it.

  --pack --out <file> [--paths ...]   diff of the tracked ledgers (ids and flags only) between origin/main and the working
                                      tree, written to <file>. Store its text in GTM db collection `handoffs`, one doc:
                                      {status: "waiting", from: <run>, at: <UTC>, patch: <the text>}.
  --apply <file>                      apply a stored patch on the current checkout (3-way). Exit 0 applied or already in;
                                      exit 1 = conflict (nothing changed): tell the main trunk, leave the doc waiting.
  --test
Default paths: the HubSpot write ledger, the registries, the unlock ledger, the funnel log, the release's read-back and
today's loan checks. Never a git-ignored file (those hold contact values). Stdlib only."""
import argparse, datetime as dt, glob, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = ["data/hubspot-writes.csv", "data/registry", "data/elementix-unlocks.csv", "data/events/funnel.csv"]


def git(args, cwd=ROOT, **kw):
    return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, **kw)


def pack(out, paths, cwd=ROOT, base="origin/main"):
    git(["add", "-N", "--"] + paths, cwd=cwd)   # new tracked-path files show in the diff; ignored files never do
    r = git(["diff", "--binary", base, "--"] + paths, cwd=cwd)
    open(out, "w", encoding="utf-8").write(r.stdout)
    return len(r.stdout)


def apply(path, cwd=ROOT):
    if not open(path, encoding="utf-8").read().strip():
        return 0, "empty patch: nothing to apply"
    if git(["apply", "--reverse", "--check", path], cwd=cwd).returncode == 0:
        return 0, "already in this checkout"
    r = git(["apply", "--3way", path], cwd=cwd)
    if r.returncode:
        git(["checkout", "--", "."], cwd=cwd)
        return 1, "conflict: " + (r.stderr.strip().splitlines() or ["?"])[-1][:200]
    return 0, "applied"


def selftest():
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a"), os.path.join(d, "b")
        os.makedirs(os.path.join(a, "data"))
        git(["init", "-q", "-b", "main"], cwd=a)
        for k, v in (("user.email", "t@t"), ("user.name", "t")):
            git(["config", k, v], cwd=a)
        open(os.path.join(a, "data", "x.csv"), "w").write("id\n1\n")
        git(["add", "-A"], cwd=a); git(["commit", "-qm", "base"], cwd=a)
        git(["clone", "-q", a, b])
        open(os.path.join(b, "data", "x.csv"), "a").write("2\n")
        open(os.path.join(b, "data", "new.csv"), "w").write("id\n9\n")
        p = os.path.join(d, "p.patch")
        n = pack(p, ["data"], cwd=b)
        ok = n > 0 and apply(p, cwd=a) == (0, "applied") and open(os.path.join(a, "data", "x.csv")).read() == "id\n1\n2\n" \
            and os.path.exists(os.path.join(a, "data", "new.csv")) and apply(p, cwd=a)[1] == "already in this checkout"
    print("handoff self-test: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", action="store_true"); ap.add_argument("--out"); ap.add_argument("--paths", nargs="*")
    ap.add_argument("--apply"); ap.add_argument("--test", action="store_true"); ap.add_argument("--date", default="")
    a = ap.parse_args()
    if a.test:
        sys.exit(selftest())
    if a.pack:
        d = a.date or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        paths = a.paths or PATHS + [p for p in (f"runs/{d}/radar-loaded.json",) + tuple(
            os.path.relpath(x, ROOT) for x in glob.glob(os.path.join(ROOT, "runs", d, "lead-loan-checks-*.csv"))) if os.path.exists(os.path.join(ROOT, p))]
        n = pack(a.out, paths)
        print(f"HANDOFF PACKED: {n} characters in {a.out}: store its text in GTM db `handoffs` (status waiting)" if n else "HANDOFF: nothing to pack")
        sys.exit(0)
    if a.apply:
        rc, msg = apply(a.apply)
        print(f"HANDOFF {'APPLIED' if not rc else 'NOT APPLIED'}: {msg}")
        sys.exit(rc)
    ap.error("one of --pack, --apply, --test")
