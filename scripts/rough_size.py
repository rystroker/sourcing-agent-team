#!/usr/bin/env python3 -I
"""Change the size of the Rough (slots per rep) on Ryan's word, in one place (Ryan, 2026-12-10: "we don't want the same
problem if we change the Rough size again. Add the functionality to the GTM Strategist to be able to change the size of
the rough"). Stdlib only, no model.

    python3 -I scripts/rough_size.py                              # print the size
    python3 -I scripts/rough_size.py --set 30 --quote "Ryan's words"
    python3 -I scripts/rough_size.py --requests <saved loan_requests list> --date <d>   # the GTM tab's "Rough size" requests
    python3 -I scripts/rough_size.py --test

The size lives only in rules/prioritization.json daily_cap.hand_per_rep_per_loop. Every page and script reads it through
facts.rough_size(); scripts/check_alignment.py fails a retired size in the docs. A change here is logged with Ryan's words
(scripts/rules_log.py), so check_run's "unlogged edit" check stays green. The next rough.py run applies it: a larger size
opens new slots that fill through the Allocation Pool; a smaller size closes open slots only, never a builder's.

--requests reads the GTM tab's requests (the app's db collection loan_requests, docs with kind "rough_size" and status
"requested", saved with ArtifactData list): the newest wins; it prints the doc ids to mark done.
"""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, "rules", "prioritization.json")
MIN = 5


def current(path=RULES):
    return int(json.load(open(path, encoding="utf-8"))["daily_cap"]["hand_per_rep_per_loop"])


def bounds(path=RULES):
    return MIN, int(json.load(open(path, encoding="utf-8"))["daily_cap"].get("hand_ceiling") or 115)


def set_size(n, quote, by="Ryan Stroker", path=RULES, log=True, date=None):
    """Write the new size and log it with Ryan's words. -> (before, after); refuses a size outside the bounds."""
    lo, hi = bounds(path)
    if not (lo <= n <= hi):
        raise ValueError(f"the Rough size must be {lo} to {hi} (rules daily_cap.hand_ceiling); got {n}")
    if not (quote or "").strip():
        raise ValueError("a size change needs Ryan's words (--quote)")
    raw = open(path, encoding="utf-8").read()
    before = current(path)
    if before == n:
        return before, n
    old = f'"hand_per_rep_per_loop": {before},'
    if raw.count(old) != 1:
        raise ValueError("rules/prioritization.json: hand_per_rep_per_loop not found once; change it by hand")
    open(path, "w", encoding="utf-8").write(raw.replace(old, f'"hand_per_rep_per_loop": {n},'))
    if log:
        cmd = [sys.executable, "-I", os.path.join(ROOT, "scripts", "rules_log.py"), "--add", "--section", "daily_cap.hand_per_rep_per_loop",
               "--change", f"The Rough is {n} slots per rep (was {before}); set on the GTM tab or in chat",
               "--quote", quote, "--before", f"{before} slots per rep", "--after", f"{n} slots per rep",
               "--eval-before", "n/a (a size, not a ranking rule)", "--eval-after", "n/a", "--approved-by", by]
        if date:
            cmd += ["--date", date]
        subprocess.run(cmd, check=True)
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "rules_log.py"), "--render"], check=True, stdout=subprocess.DEVNULL)
    return before, n


def read_requests(path):
    """[(doc_id, fields)] for kind rough_size, status requested, newest first, from a saved list (a JSON list, a
    {"documents": [...]} wrapper, or an out_dir folder of <doc_id>.json files)."""
    docs = []
    if os.path.isdir(path):
        for root, _d, fs in os.walk(path):
            for f in fs:
                if f.endswith(".json"):
                    docs.append((f[:-5], json.load(open(os.path.join(root, f), encoding="utf-8"))))
    else:
        raw = json.load(open(path, encoding="utf-8"))
        for d in (raw if isinstance(raw, list) else raw.get("documents") or raw.get("docs") or []):
            docs.append((d.get("doc_id") or d.get("id") or "", d.get("data", d)))
    out = [(i, x) for i, x in docs if x.get("kind") == "rough_size" and x.get("status") == "requested"]
    return sorted(out, key=lambda t: str(t[1].get("at") or ""), reverse=True)


def self_test():
    import tempfile, shutil
    d = tempfile.mkdtemp(prefix="rough-size-")
    p = os.path.join(d, "rules.json")
    shutil.copy(RULES, p)
    b, a = set_size(30, "test words", path=p, log=False)
    assert current(p) == 30 and a == 30, (b, a)
    for bad in (2, 10 ** 4):
        try:
            set_size(bad, "x", path=p, log=False)
            raise AssertionError("out of bounds accepted")
        except ValueError:
            pass
    try:
        set_size(20, "", path=p, log=False)
        raise AssertionError("a change without Ryan's words was accepted")
    except ValueError:
        pass
    q = os.path.join(d, "req.json")
    json.dump([{"doc_id": "a", "data": {"kind": "rough_size", "size": 20, "status": "requested", "at": "2026-12-10T01"}},
               {"doc_id": "b", "data": {"kind": "rough_size", "size": 30, "status": "requested", "at": "2026-12-10T02"}},
               {"doc_id": "c", "data": {"kind": "release", "status": "requested", "at": "2026-12-10T03"}},
               {"doc_id": "d", "data": {"kind": "rough_size", "size": 40, "status": "done", "at": "2026-12-10T04"}}], open(q, "w"))
    r = read_requests(q)
    assert [i for i, _ in r] == ["b", "a"], r
    shutil.rmtree(d)
    print("rough_size self-test: PASS (bounds, Ryan's words required, newest request wins)")
    return 0


def main():
    if "--test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", type=int)
    ap.add_argument("--quote", default="")
    ap.add_argument("--by", default="Ryan Stroker")
    ap.add_argument("--requests")
    ap.add_argument("--date")
    a = ap.parse_args()
    if a.requests:
        reqs = read_requests(a.requests)
        if not reqs:
            print("no Rough size request waiting")
            return 0
        i, x = reqs[0]
        n = int(x.get("size"))
        q = f"Rough size {n}, set on the GTM tab ({str(x.get('at', ''))[:16]})"
        before, after = set_size(n, q, by=a.by, date=a.date)
        print(f"the Rough: {before} -> {after} slots per rep (request {i}); run rough.py next")
        print("MARK DONE: " + " ".join(d for d, _ in reqs))
        return 0
    if a.set is not None:
        before, after = set_size(a.set, a.quote, by=a.by, date=a.date)
        print(f"the Rough: {before} -> {after} slots per rep; run rough.py next")
        return 0
    print(f"the Rough: {current()} slots per rep (rules daily_cap.hand_per_rep_per_loop; bounds {bounds()[0]} to {bounds()[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
