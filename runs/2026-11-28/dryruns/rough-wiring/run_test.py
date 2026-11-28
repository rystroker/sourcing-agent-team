"""Dry-run driver for scripts/rough.py (test approval files live only in this folder and are deleted at the end)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../../.."))
RUN = os.path.join(ROOT, "runs/2026-11-28")
def rough(date, out, prev=None, raw=None):
    ap = os.path.join(HERE, f"rough-approved-{date}.json")
    json.dump({"date": date, "approved_by": "TEST ONLY (not Ryan)", "approved_on": date}, open(ap, "w"))
    cmd = [sys.executable, "-I", os.path.join(ROOT, "scripts/rough.py"), "--date", date, "--run-dir", RUN, "--out-dir", os.path.join(HERE, out),
           "--approval", ap]
    if prev: cmd += ["--prev-state", os.path.join(HERE, prev, "rough-state.json")]
    if raw: cmd += ["--raw", raw]
    r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout, r.stderr)
    os.remove(ap)
def tsv(path, header, rows, q):
    open(path, "w").write(f"# query: {q}\n# footer: none\n" + ("\t".join(header) + "\n" + "".join("\t".join(r) + "\n" for r in rows) if rows else "# empty\n"))
rough("2026-11-28", "day1")
rough("2026-11-30", "day2", prev="day1")
st = json.load(open(os.path.join(HERE, "day2/rough-state.json")))
victim = st["reps"]["ben"]["slots"][2]          # Ben's slot 3 replies on 2026-11-30 (a connected call)
print("victim", victim["slot"], victim["builder"], victim["company_id"], victim["arm"])
raw = os.path.join(HERE, "raw-day3"); os.makedirs(raw, exist_ok=True)
H1 = ["Company name [name]", "Activity [hs_object_id]", "Activity date [hs_timestamp]", "Company [hs_object_id]"]
H2 = ["Company name [name]", "Activity [hs_object_id]", "Activity date [hs_timestamp]", "Company [hs_object_id]", "Call disposition [hs_call_disposition]"]
for t in ("ben", "mike"):
    tsv(os.path.join(raw, f"K1_{t}.tsv"), H1, [], "synthetic")
    tsv(os.path.join(raw, f"K2_{t}.tsv"), H2, [], "synthetic")
vid = victim["company_id"] or "999000111"
tsv(os.path.join(raw, "K2_ben.tsv"), H2, [[victim["builder"], "900001", "2026-11-30", vid, "Connected"]], "synthetic: one connected call")
rough("2026-12-01", "day3", prev="day2", raw=raw)
