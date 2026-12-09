#!/usr/bin/env python3 -I
"""The Scoreboard's rolling 2-week calendar (Ryan, 2026-12-07: "a rolling weekly calendar that shows Mike and Ben's
accomplishments or efforts over the course of the prior weeks (2 weeks max)"). Read-only; no script calls HubSpot.

Effort per day and rep comes from the morning Scoreboard pull already on disk (runs/<d>/scoreboard-raw/): C1 calls by
direction, E1 sent emails, E2 incoming emails on sourcing companies (replies), M1 meetings. Wins come from one extra pull
saved to runs/<d>/raw/calendar/wins.json: companies entering Engaged, deals entering New Submission and Capital Review
in the window, with names (queries in reference/scoreboard-queries.md, "Calendar").

    python3 -I scripts/pull_calendar.py --plan  --date <today>   # prints the wins queries
    python3 -I scripts/pull_calendar.py --build --date <today>   # writes runs/<d>/calendar.json; exits 1 if a source is missing
Stdlib only."""
import argparse, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from scoreboard_build import HOLIDAYS, read_tsv  # noqa: E402

import team as T  # noqa: E402  rules/team.json: the reps in one place
REPS = T.field("owner_id", "page")
DAYS = 10   # two weeks of business days


def window(today):
    """The 10 business days before today (weekends skipped; a holiday stays in, marked)."""
    out, d = [], today - dt.timedelta(days=1)
    while len(out) < DAYS:
        if d.weekday() < 5:
            out.append(d)
        d -= dt.timedelta(days=1)
    return sorted(out)


def queries(start):
    o = "('81820750', '404745642')"
    return {"engaged": f"SELECT hs_object_id, name, hubspot_owner_id, hs_v2_date_entered_salesqualifiedlead FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '{start}' AND hubspot_owner_id IN {o} LIMIT 200",
            "submitted": f"SELECT hs_object_id, dealname, hubspot_owner_id, hs_v2_date_entered_1158225588 FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN {o} AND hs_v2_date_entered_1158225588 >= '{start}' LIMIT 200",
            "capital_review": f"SELECT hs_object_id, dealname, hubspot_owner_id, hs_v2_date_entered_1322133851 FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN {o} AND hs_v2_date_entered_1322133851 >= '{start}' LIMIT 200"}


def daily(path, want=None):
    """{day: count} from a scoreboard-raw TSV whose first column is the day; want filters a second-column label."""
    out = {}
    if not os.path.exists(path):
        return None
    t = read_tsv(path)
    if t.get("error"):
        return None
    for vals in t["rows"]:
        vals = list(vals.values()) if isinstance(vals, dict) else list(vals)
        if not vals or not re.match(r"\d{4}-\d{2}-\d{2}", str(vals[0])):
            continue
        if want and not re.search(want, str(vals[1] if len(vals) > 2 else "")):
            continue
        try:
            n = int(float(vals[-1] or 0))
        except ValueError:
            n = 0
        out[vals[0][:10]] = out.get(vals[0][:10], 0) + n
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.date)
    days = window(today)
    run = os.path.join(ROOT, "runs", a.date)
    if a.plan:
        print(f"Save the three results (raw JSON) together to runs/{a.date}/raw/calendar/wins.json as "
              '{"pulled_at", "window_start", "engaged": [{id, name, owner, day}], "submitted": [...], "capital_review": [...]}')
        for k, q in queries(days[0].isoformat()).items():
            print(f"[{k}] {q}")
        return 0
    raw = os.path.join(run, "scoreboard-raw")
    wp = os.path.join(run, "raw", "calendar", "wins.json")
    src = {}
    missing = []
    for tag in REPS:
        src[tag] = {"calls": daily(os.path.join(raw, f"C1_{tag}.tsv"), r"OUTBOUND"),
                    "emails": daily(os.path.join(raw, f"E1_{tag}.tsv"), r"SENT"),
                    "replies": daily(os.path.join(raw, f"E2_{tag}.tsv")),
                    "meetings": daily(os.path.join(raw, f"M1_{tag}.tsv"))}
        missing += [f"{k}_{tag}" for k, v in src[tag].items() if v is None]
    if missing or not os.path.exists(wp):
        print("NOT PULLED TODAY: calendar (" + ", ".join(missing + ([] if os.path.exists(wp) else ["wins.json"])) + "); nothing written", file=sys.stderr)
        return 1
    wins = json.load(open(wp, encoding="utf-8"))
    # a win on a builder we track (board or master ranking, by HubSpot company id) is gold; anything else (a lender, a
    # vendor, a test record) is grey: the Engaged list still holds non-builders until they are tagged (CLAUDE.md)
    ours = set()
    bp = os.path.join(run, "launch", "board-hubspot.json")
    if os.path.exists(bp):
        ours |= {str(v.get("hubspot_company_id")) for v in json.load(open(bp, encoding="utf-8")).values() if isinstance(v, dict) and v.get("hubspot_company_id")}
    mp = os.path.join(run, "master-ranking.csv")
    if os.path.exists(mp):
        ours |= {str(r.get("hubspot_company_id") or "") for r in csv.DictReader(open(mp, newline="", encoding="utf-8"))} - {""}
    # our board's name for a HubSpot company ("Axhoj Enterprises" is Designer Construction on the board)
    rev = {}
    if os.path.exists(bp):
        rev = {str(v.get("hubspot_company_id")): k for k, v in json.load(open(bp, encoding="utf-8")).items() if isinstance(v, dict) and v.get("hubspot_company_id")}
    my = os.path.join(run, "raw", "my-projects", "companies.csv")
    deal_co = {}
    dp = os.path.join(run, "raw", "my-projects", "deals.csv")
    if os.path.exists(dp):
        for r in csv.DictReader(open(dp, newline="", encoding="utf-8")):
            deal_co.setdefault(r["deal_id"], set()).add(r["company_id"])
    out = {"date": a.date, "days": [d.isoformat() for d in days],
           "holidays": {d.isoformat(): HOLIDAYS[d] for d in days if d in HOLIDAYS},
           "source": {"effort": "Scoreboard pull (scoreboard-raw C1, E1, E2, M1)", "wins": wins.get("source", ""), "wins_pulled_at": wins.get("pulled_at", "")},
           "reps": {}}
    for tag, oid in REPS.items():
        rows = {}
        for d in days:
            k = d.isoformat()
            w = []
            for kind in ("engaged", "submitted", "capital_review"):
                for x in wins.get(kind, []):
                    if x.get("owner") == oid and x.get("day") == k:
                        tracked = x["id"] in ours if kind == "engaged" else True
                        w.append({"kind": kind, "name": rev.get(x["id"]) or x["name"], "hubspot_name": x["name"], "tracked": tracked})
            rows[k] = {"calls": src[tag]["calls"].get(k, 0), "emails": src[tag]["emails"].get(k, 0),
                       "replies": src[tag]["replies"].get(k, 0), "meetings": src[tag]["meetings"].get(k, 0), "wins": w}
        out["reps"][tag] = rows
    json.dump(out, open(os.path.join(run, "calendar.json"), "w", encoding="utf-8"), indent=0)
    json.dump({"date": a.date, "pulled_at": wins.get("pulled_at", "")}, open(os.path.join(run, "raw", "calendar", "pulled.json"), "w"))
    tot = {t: sum(v["calls"] + v["emails"] for v in r.values()) for t, r in out["reps"].items()}
    print(f"calendar {days[0]} to {days[-1]}: touches Ben {tot['ben']}, Mike {tot['mike']}; runs/{a.date}/calendar.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
