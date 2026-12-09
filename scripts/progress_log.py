#!/usr/bin/env python3 -I
"""The lead journey log (Ryan, 2026-12-07: "Keep a log or record of the projects that have made it through these checks and
progressed to Allocation tab and eventually Call Sheets"). Append-only: data/progress-log.csv, one row per lead per stage,
written once, with the date and the file it came from.

Stages: approved (Signal Radar) -> loan checked (status) -> on Allocation -> released (pick) -> in a Rough / on a Call Sheet,
or not added (with the reason). Reads runs/<d>/radar-triage.json, radar-loaded.json, launch/picks.json, rough-state.json.

    python3 -I scripts/progress_log.py --date 2026-12-07
Stdlib only."""
import argparse, csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "data", "progress-log.csv")
COLS = ["date", "lead_id", "builder", "project", "stage", "detail", "source"]
ORDER = ["approved", "loan checked", "on Allocation", "released", "in Rough", "not added"]


def jl(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    old = list(csv.DictReader(open(LOG, newline="", encoding="utf-8"))) if os.path.exists(LOG) else []
    have = {(r["lead_id"], r["stage"]) for r in old}
    new = []

    def add(day, lid, b, proj, stage, detail, src):
        if (lid, stage) not in have:
            have.add((lid, stage))
            new.append({"date": (day or a.date)[:10], "lead_id": lid, "builder": b, "project": proj, "stage": stage, "detail": detail, "source": src})

    tri = jl(os.path.join(run, "radar-triage.json")) or {"docs": []}
    loaded = {x["id"]: x for x in (jl(os.path.join(run, "radar-loaded.json")) or {"rows": []})["rows"]}
    picks = {}
    pj = jl(os.path.join(run, "launch", "picks.json")) or {"docs": []}
    for d in pj.get("docs", []):
        x = d.get("data", d)
        picks[x.get("builder")] = x
    rough = {}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facts as _RF   # through facts.py (step 6)
    st = _RF.rough_state(a.date) or {}
    for tag, r in (st.get("reps") or {}).items():
        for sl in r.get("slots", []):
            if sl.get("status") == "filled":
                rough[sl["builder"]] = (tag, sl)
    for d in tri.get("docs", []):
        if d.get("decision") != "Approve":
            continue
        lid, b, proj = d["id"], d.get("builder", ""), d.get("project", "")
        add(d.get("at"), lid, b, proj, "approved", "approved on the Signal Radar", "runs/%s/radar-triage.json" % a.date)
        x = loaded.get(lid) or {}
        if x.get("loan") and x["loan"] != "Not run":
            add(x.get("checked_on") or a.date, lid, b, proj, "loan checked", x["loan"], "runs/%s/radar-loaded.json" % a.date)
        if x.get("where") == "Allocation":
            add(a.date, lid, b, proj, "on Allocation", x.get("why", ""), "runs/%s/radar-loaded.json" % a.date)
            bb = x.get("builder_on_board") or b
            pk = picks.get(bb) or {}
            if pk.get("released_at") and pk.get("pick") in ("Ben", "Mike"):
                add(pk["released_at"], lid, b, proj, "released", f"picked for {pk['pick']}", "shared app picks")
                if str(pk.get("loaded_at", "")).startswith("skipped"):
                    add(a.date, lid, b, proj, "not added", pk.get("skip_reason", "not added"), "shared app picks")
            if bb in rough:
                tag, sl = rough[bb]
                add(sl.get("entered"), lid, b, proj, "in Rough", f"{tag.title()}'s Rough and Call Sheet: {sl.get('project', '')}", "runs/%s/rough-state.json" % a.date)
    rows = old + new
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    print(f"progress log: {len(new)} new rows, {len(rows)} in all; data/progress-log.csv")


def journey():
    """{lead_id: {builder, project, stages: {stage: (date, detail)}}} for the GTM Strategist tab."""
    out = {}
    if not os.path.exists(LOG):
        return out
    for r in csv.DictReader(open(LOG, newline="", encoding="utf-8")):
        j = out.setdefault(r["lead_id"], {"builder": r["builder"], "project": r["project"], "stages": {}})
        j["stages"][r["stage"]] = (r["date"], r["detail"])
    return out


if __name__ == "__main__":
    main()
