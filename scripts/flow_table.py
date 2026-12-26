#!/usr/bin/env python3 -I
"""The Friday flow table (PLAN.md section 4; Ryan, 2026-12-03: "yes, build it for tomorrow"): the count at each stage
from Keenan's sheet to a Deal, this run against the last table, and the narrowest stage, which gets the next module.
Stdlib only, no model, no connector call: it reads what the morning run already wrote.

    python3 -I scripts/flow_table.py --date 2026-12-04

Reads (all runs/<date>/ unless noted): data/sheet-<date>/builders.csv (Keenan's builders), candidates.csv (qualifying
projects), call-list.csv (call window, loan screen), launch/allocation.html (contacts on the board), rough-state.json
(who is in a Rough), builder-history.csv (HubSpot calls, emails, meetings for Rough builders, pulled this run),
scoreboard-data.json (Project submissions, Capital Review, Deals from HubSpot, with their query ids).
Writes runs/<date>/flow-table.md and flow-table.json. Every number names its source; a missing input reads
"not on record", never an estimate.
"""
import argparse, csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONNECTED = {"Connected", "Verified Contact", "Left live message"}


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else None


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def board_cards(run):
    p = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(p):
        return None
    s = open(p, encoding="utf-8").read()
    i = s.find("const D=")
    return json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else None


def build(date):
    today = dt.date.fromisoformat(date)
    run = os.path.join(ROOT, "runs", date)
    wk = monday(today)
    rows = []

    def add(stage, n, source, period="now"):
        rows.append({"stage": stage, "count": n, "source": source, "period": period})

    b = rd(os.path.join(ROOT, "data", f"sheet-{date}", "builders.csv"))
    add("Builders on record", len(b) if b is not None else None, f"data/sheet-{date}/builders.csv")
    c = rd(os.path.join(run, "candidates.csv"))
    add("With a qualifying project (5+ lots, plat or plan)",
        len({r["builder"] for r in c if r.get("status") == "candidate"}) if c is not None else None, "candidates.csv")
    cl = rd(os.path.join(run, "call-list.csv"))
    inw = {r["builder"] for r in cl if r.get("call_window") == "in window"} if cl is not None else None
    add("Project in its call window", len(inw) if inw is not None else None, "call-list.csv call_window")
    cards = board_cards(run)
    if cards is not None and inw is not None:
        reach = {x["sheet_builder"] for x in cards if x["sheet_builder"] in inw
                 and any(k.get("phone") or k.get("email") for k in x.get("contacts") or [])}
        add("…with a direct contact on record", len(reach), "launch/allocation.html contacts (HubSpot + lead upload)")
    else:
        add("…with a direct contact on record", None, "launch/allocation.html")
    if cl is not None:
        add("…loan check CLEAR", sum(1 for r in cl if r.get("call_window") == "in window" and r.get("loan_screened") == "yes"),
            "call-list.csv loan_screened = yes")
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facts as _RF   # the Rough through facts.py (step 6)
    st = _RF.rough_state(os.path.basename(run.rstrip(os.sep)))
    members = {}
    if st and st.get("approved"):
        for tag, rep in st["reps"].items():
            for s in rep["slots"]:
                if s.get("status") == "filled":
                    members[s["builder"]] = (tag, s.get("company_id"), s.get("entered"))
    add("In a rep's Rough", len(members) if st else None, "rough-state.json")
    h = rd(os.path.join(run, "builder-history.csv"))
    if h is not None and members:
        ws = wk.isoformat()
        touched = {r["builder"] for r in h if r["builder"] in members and r["date"] >= ws and r["direction"] == "out"
                   and r["kind"] in ("call", "email")}
        engaged = {r["builder"] for r in h if r["builder"] in members and r["date"] >= ws and (
            (r["kind"] == "email" and r["direction"] == "in") or (r["kind"] == "call" and r["outcome"] in CONNECTED)
            or r["kind"] == "meeting")}
        add("Rough builders touched (call or email logged)", len(touched), "builder-history.csv (HubSpot)", f"week of {ws}")
        add("Rough builders engaged (reply, connected call, meeting)", len(engaged), "builder-history.csv (HubSpot)", f"week of {ws}")
    else:
        add("Rough builders touched (call or email logged)", None, "builder-history.csv", f"week of {wk}")
        add("Rough builders engaged (reply, connected call, meeting)", None, "builder-history.csv", f"week of {wk}")
    sb = json.load(open(os.path.join(run, "scoreboard-data.json"), encoding="utf-8")) if os.path.exists(os.path.join(run, "scoreboard-data.json")) else None
    hd = (sb or {}).get("headline", {})
    mo = today.strftime("%B") + " to date"
    add("Project submissions (New Submission)", hd.get("submissions_this_month"), "scoreboard-data.json D2 (HubSpot)", mo)
    add("Projects to Capital Review", hd.get("capital_review_this_month"), "scoreboard-data.json D1 (HubSpot)", mo)
    add("Deals (LOI Issued)", hd.get("deals_loi_this_month"), "scoreboard-data.json D7 (HubSpot)", mo)

    prev = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "flow-table.json")) if p.split(os.sep)[-2] < date)
    import facts as _FW   # an earlier table may hold the old stage labels
    last = {_FW.plain_words(r["stage"]): r["count"] for r in json.load(open(prev[-1], encoding="utf-8"))["rows"]} if prev else {}
    for r in rows:
        r["last"] = last.get(r["stage"])
    # the narrowest stage: the biggest drop from one stage to the next, among stages counted "now" (the pipeline)
    narrow, worst = None, 2.0
    now = [r for r in rows if r["period"] == "now" and r["count"] is not None]
    for a, b_ in zip(now, now[1:]):
        if a["count"]:
            ratio = b_["count"] / a["count"]
            if ratio < worst:
                worst, narrow = ratio, (a["stage"], b_["stage"], a["count"], b_["count"])
    return {"date": date, "week_of": wk.isoformat(), "previous": os.path.relpath(prev[-1], ROOT) if prev else None,
            "rows": rows, "narrowest": narrow}


def render(t):
    f = lambda v: "not on record" if v is None else str(v)
    L = [f"# Flow table, {t['date']}", "",
         "Count at each stage, lead data to a Deal. The narrowest stage gets the next module (PLAN.md section 4).",
         "Every number is from HubSpot or the lead data as the morning run read them; nothing is estimated.", "",
         "| Stage | This run | Last table | Period | Source |", "|---|---|---|---|---|"]
    for r in t["rows"]:
        L.append(f"| {r['stage']} | {f(r['count'])} | {f(r['last']) if t['previous'] else 'first table'} | {r['period']} | {r['source']} |")
    n = t["narrowest"]
    L += ["", "**Narrowest stage:** " + (f"{n[0]} ({n[2]}) to {n[1]} ({n[3]}): {round(100 * n[3] / n[2])}% carry through."
                                       if n else "not on record"),
          "", f"Week of {t['week_of']}. Previous table: {t['previous'] or 'none (this is the first)'}."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    t = build(a.date)
    run = os.path.join(ROOT, "runs", a.date)
    json.dump(t, open(os.path.join(run, "flow-table.json"), "w", encoding="utf-8"), indent=1)
    md = render(t)
    open(os.path.join(run, "flow-table.md"), "w", encoding="utf-8").write(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
