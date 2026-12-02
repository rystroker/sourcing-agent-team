#!/usr/bin/env python3 -I
"""GTM Strategist: dry-run a proposed rule change against today's Call List.

    python3 -I scripts/strategist_dryrun.py --date 2026-11-27 --label recency-12 \
        --set recency.max_months=12 [--set daily_cap.new_builders_per_rep=6] [--markets Houston,Charlotte] [--cap 20]

Copies today's judgment-call worksheets (decisions-hubspot.csv, decisions-loan.csv) into
runs/<date>/dryruns/<label>/, writes the modified rules there, re-runs scripts/prioritize.py and
scripts/build_call_list.py (cache untouched), then prints which ranked rows move (in, out, up,
down) against the official runs/<date>/call-list.csv and the scripts/eval.py agreement before and
after. Nothing under rules/ is changed. Stdlib only.
"""
import argparse, copy, csv, datetime as dt, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I"]


def set_path(obj, path, value):
    keys = path.split(".")
    for k in keys[:-1]:
        obj = obj.setdefault(k, {})
    obj[keys[-1]] = value


def parse_value(s):
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return s


def read_rows(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def eval_line(cands):
    out = subprocess.run(PY + [os.path.join(ROOT, "scripts", "eval.py"), "--candidates", cands, "--quiet"],
                         capture_output=True, text=True)
    txt = (out.stdout + out.stderr).strip().splitlines()
    return next((l for l in txt if l.startswith("agreement")), txt[-1] if txt else "eval.py gave no output")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--label", required=True)
    ap.add_argument("--set", action="append", default=[], help="dot.path=json value; repeatable")
    ap.add_argument("--markets", default="Houston,Charlotte")
    ap.add_argument("--cap", type=int, default=0, help="0 = whatever the rules say (no cap since 2026-12-01)")
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    d = os.path.join(run, "dryruns", a.label)
    os.makedirs(d, exist_ok=True)
    rules = json.load(open(a.rules, encoding="utf-8"))
    mod = copy.deepcopy(rules)
    for s in a.set:
        k, v = s.split("=", 1)
        set_path(mod, k, parse_value(v))
    mod["version"] = rules["version"] + "-dryrun-" + a.label
    rp = os.path.join(d, "rules.json")
    json.dump(mod, open(rp, "w", encoding="utf-8"), indent=1)
    for fn in ("decisions-hubspot.csv", "decisions-loan.csv"):
        src = os.path.join(run, fn)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(d, fn))
    r1 = subprocess.run(PY + [os.path.join(ROOT, "scripts", "prioritize.py"), "--date", a.date, "--markets", a.markets,
                              "--rules", rp, "--out", os.path.join(d, "candidates.csv")], capture_output=True, text=True)
    if r1.returncode:
        sys.exit("prioritize.py failed:\n" + r1.stdout + r1.stderr)
    r2 = subprocess.run(PY + [os.path.join(ROOT, "scripts", "build_call_list.py"), "--date", a.date, "--markets", a.markets,
                              "--cap", str(a.cap), "--rules", rp, "--run-dir", d, "--out-dir", d, "--no-cache-update"],
                        capture_output=True, text=True)
    if r2.returncode:
        sys.exit("build_call_list.py failed:\n" + r2.stdout + r2.stderr)
    before = {x["builder"]: x for x in read_rows(os.path.join(run, "call-list.csv"))}
    after = {x["builder"]: x for x in read_rows(os.path.join(d, "call-list.csv"))}
    rb = {b: int(x["rank"]) for b, x in before.items() if x["section"] == "ranked"}
    ra = {b: int(x["rank"]) for b, x in after.items() if x["section"] == "ranked"}
    moves = []
    for b in sorted(set(rb) | set(ra), key=lambda b: (ra.get(b, 999), rb.get(b, 999))):
        if b in rb and b in ra:
            if rb[b] != ra[b]:
                moves.append((b, f"#{rb[b]}", f"#{ra[b]}", "up" if ra[b] < rb[b] else "down"))
        elif b in rb:
            moves.append((b, f"#{rb[b]}", after.get(b, {}).get("section", "not on list"), "out"))
        else:
            moves.append((b, before.get(b, {}).get("section", "not on list"), f"#{ra[b]}", "in"))
    ev_before = eval_line(os.path.join(run, "candidates.csv"))
    ev_after = eval_line(os.path.join(d, "candidates.csv"))
    sec = lambda rows: {s: sum(1 for x in rows.values() if x["section"] == s) for s in ("ranked", "next up", "unverified stage", "stale filing")}
    print(f"## Dry run `{a.label}`: " + "; ".join(a.set))
    print()
    print(f"Sections before: {sec(before)}; after: {sec(after)}.")
    print(f"Ranked rows that move: {len(moves)} of {len(rb)}.")
    print()
    if moves:
        print("| builder | before | after | move |"); print("|---|---|---|---|")
        for m in moves:
            print(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} |")
    else:
        print("No ranked row moves.")
    print()
    print(f"Eval before: {ev_before}")
    print(f"Eval after: {ev_after}")
    print(f"Files: {os.path.relpath(d, ROOT)}/ (rules.json, candidates.csv, call-list.md, call-list.csv)")


if __name__ == "__main__":
    main()
