#!/usr/bin/env python3 -I
"""The goal-comparable engagement rate, daily (Ryan, 2026-12-04: "yes, add the goal-comparable engagement rate").

  engaged builders / attempted builders, per rep, measured the way the 33% expectation and 40% gold standard were set
  (runs/2026-11-27/reply-rate-by-touches.md, "Blended (all builders)": Ben 25.2%, Michael 16.4%, pooled 23.2%):
  attempted  Homebuilder-tagged companies the rep sent an email to or logged an outbound call on, from 2025-05-01
  excluded   builders that had replied or met before 2025-05-01, or whose first reply or meeting came before the rep's
             first touch (someone else's relationship)
  engaged    the builder's first incoming email or logged meeting came on or after the rep's first touch (calls excluded,
             as in the baseline; HubSpot cannot tell a connected call from an unlogged one)

Daily, read-only, like pull_board_hubspot.py:
  1. python3 -I scripts/engagement_rate.py --plan --date <today>
     Prints 4 queries (sent emails and outbound calls per Homebuilder company, Ben and Michael) for the days since the
     last state (runs/*/engagement-rate.json; the seed is the 2026-11-27 study's raw pulls). Run each with the HubSpot
     connector's query_crm_data (verbosityLevel LOW); save the "Dataset TSV" block verbatim, with the printed "# query:"
     line first and the tool's "Showing N of N total results." as "# footer: ..." (an empty result: "# empty"), to
     runs/<today>/raw/engagement-rate/<name>.tsv.
  2. python3 -I scripts/engagement_rate.py --build --date <today>
     Merges the new first touches into the state, reads today's engagement pulls (runs/<today>/scoreboard-raw/engagement,
     written by the Scoreboard), writes runs/<today>/engagement-rate.json. Exits 1 if a pull is missing or short.
  python3 -I scripts/engagement_rate.py --self-test   reproduces the 2026-11-27 baseline from its raw files.
Stdlib only.
"""
import argparse, datetime as dt, glob, importlib.util, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_sp = importlib.util.spec_from_file_location("scoreboard_touches", os.path.join(ROOT, "scripts", "scoreboard_touches.py"))
ST = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ST)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import team as T  # noqa: E402  rules/team.json: the reps in one place
REPS = {r["tag"]: (r["hubspot_name"], r["owner_id"]) for r in T.reps("page")}
SEED = "2026-11-27"
GOALS = {"expectation": 33, "gold": 40}
SQL = {
    "TE": ("SELECT COMPANY.hs_object_id, COUNT(*), MIN(hs_timestamp) FROM EMAIL WHERE hubspot_owner_id = '{rid}' "
           "AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND COMPANY.company_sub_type = 'Homebuilder' "
           "AND hs_timestamp >= '{a}' AND hs_timestamp < '{b}' GROUP BY COMPANY.hs_object_id"),
    "TC": ("SELECT COMPANY.hs_object_id, COUNT(*), MIN(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '{rid}' "
           "AND hs_call_direction = 'OUTBOUND' AND COMPANY.company_sub_type = 'Homebuilder' "
           "AND hs_timestamp >= '{a}' AND hs_timestamp < '{b}' GROUP BY COMPANY.hs_object_id"),
}


def state_before(date):
    """(state dict, path) of the newest engagement-rate.json before the date, or the seed built from the 11-27 study."""
    ps = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "engagement-rate.json")) if p.split(os.sep)[-2] < date)
    if ps:
        return json.load(open(ps[-1], encoding="utf-8")), os.path.relpath(ps[-1], ROOT)
    tdir = os.path.join(ROOT, "runs", SEED, "scoreboard-raw", "touches")
    st = {"through": SEED, "first_touch": {}}
    for tag in REPS:
        L = lambda p: [ST.read(x) for x in sorted(glob.glob(os.path.join(tdir, p)))]
        pr = []
        ft = {}
        for d in (ST.load_counts(L(f"TE_{tag}_*.tsv"), pr), ST.load_counts(L(f"TC_{tag}*.tsv"), pr)):
            for cid, (_, t) in d.items():
                if cid not in ft or t < ft[cid]:
                    ft[cid] = t
        st["first_touch"][tag] = {c: t.isoformat() for c, t in ft.items()}
    return st, f"runs/{SEED}/scoreboard-raw/touches (seed)"


def plan(date):
    st, src = state_before(date)
    a = (dt.date.fromisoformat(st["through"]) + dt.timedelta(days=1)).isoformat()
    b = (dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat()
    q = {f"{k}_{tag}": SQL[k].format(rid=rid, a=a, b=b) for tag, (_, rid) in REPS.items() for k in SQL}
    d = os.path.join(ROOT, "runs", date, "raw", "engagement-rate")
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "from_state": src, "window": [a, b], "queries": q}, open(os.path.join(d, "plan.json"), "w"), indent=1)
    print(f"state: {src} (through {st['through']}); new touches {a} to {date}")
    for k, v in q.items():
        print(f"\n[{k}] save to runs/{date}/raw/engagement-rate/{k}.tsv\n# query: {v}")
    return 0


def rate(first_touch, first_eng, prior):
    att = eng = pre = bef = 0
    cohort = {}
    for cid, t in first_touch.items():
        t = dt.datetime.fromisoformat(t)
        if cid in prior:
            pre += 1
            continue
        e = first_eng.get(cid)
        if e and e[0] < t:
            bef += 1
            continue
        att += 1
        q = f"{t.year} Q{(t.month - 1) // 3 + 1}"
        c = cohort.setdefault(q, [0, 0])
        c[0] += 1
        if e:
            eng += 1
            c[1] += 1
    pct = lambda a, b: round(100 * b / a, 1) if a else None
    return {"attempted": att, "engaged": eng, "pct": pct(att, eng),
            "excluded": {"engaged_before_window": pre, "engaged_before_rep_first_touch": bef},
            "by_quarter_of_first_touch": [{"quarter": k, "attempted": v[0], "engaged": v[1], "pct": pct(v[0], v[1])}
                                          for k, v in sorted(cohort.items())]}


def build(date):
    st, src = state_before(date)
    d = os.path.join(ROOT, "runs", date, "raw", "engagement-rate")
    problems, ft = [], {t: dict(v) for t, v in st["first_touch"].items()}
    for tag in REPS:
        for k in SQL:
            p = os.path.join(d, f"{k}_{tag}.tsv")
            if not os.path.exists(p):
                problems.append(f"{k}_{tag}.tsv missing")
                continue
            f = ST.read(p)
            if not f["ok"]:
                problems.append(f"{k}_{tag}.tsv: rows {len(f['rows'])}, footer '{f['footer']}'")
            for cid, (_, t) in ST.load_counts([f], problems).items():
                if cid not in ft[tag] or t.isoformat() < ft[tag][cid]:
                    ft[tag][cid] = t.isoformat()
    eng_dir = os.path.join(ROOT, "runs", date, "scoreboard-raw", "engagement")
    if not glob.glob(os.path.join(eng_dir, "RW*.tsv")):
        problems.append("today's engagement pulls (scoreboard-raw/engagement/RW*) missing")
    if problems:
        print("NOT BUILT: " + "; ".join(problems))
        return 1
    first_eng, prior = ST.load_engagement(eng_dir)
    out = {"date": date, "through": date, "from_state": src, "since": "2025-05-01", "goals_pct": GOALS,
           "baseline": {"date": SEED, "ben": 25.2, "mike": 16.4, "pooled_three_reps": 23.2, "source": "runs/2026-11-27/reply-rate-by-touches.md"},
           "method": "engaged (first reply or logged meeting on or after the rep's first touch) / attempted Homebuilder companies since 2025-05-01; excludes builders engaged before the window or before the rep's first touch",
           "reps": {}, "first_touch": ft}
    for tag, (name, _) in REPS.items():
        out["reps"][tag] = dict(name=name, **rate(ft[tag], first_eng, prior))
    a = sum(r["attempted"] for r in out["reps"].values())
    e = sum(r["engaged"] for r in out["reps"].values())
    out["team"] = {"attempted": a, "engaged": e, "pct": round(100 * e / a, 1) if a else None,
                   "note": "Ben and Michael added together; a builder both touched counts once for each"}
    json.dump(out, open(os.path.join(ROOT, "runs", date, "engagement-rate.json"), "w", encoding="utf-8"), indent=1)
    for tag, r in out["reps"].items():
        print(f"{r['name']}: {r['pct']}% ({r['engaged']} of {r['attempted']})")
    print(f"Ben + Michael: {out['team']['pct']}% ({e} of {a})")
    return 0


def self_test():
    st, _ = state_before(SEED)
    first_eng, prior = ST.load_engagement(os.path.join(ROOT, "runs", SEED, "scoreboard-raw", "engagement"))
    got = {t: rate(st["first_touch"][t], first_eng, prior)["pct"] for t in REPS}
    ok = got == {"ben": 25.2, "mike": 16.4}
    print(f"self-test: {'PASS' if ok else 'FAIL'} {got} (baseline ben 25.2, mike 16.4)")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.date:
        ap.error("--date is required")
    return plan(a.date) if a.plan else build(a.date) if a.build else ap.error("--plan or --build")


if __name__ == "__main__":
    sys.exit(main())
