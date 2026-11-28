#!/usr/bin/env python3 -I
"""Newly engaged builders per rep per month, from logged activity (not the lifecycle stage field).

Method (Ryan, 2026-11-27, after the "Monthly Builder Funnel" artifact):
  - population: HubSpot companies with company_sub_type = 'Homebuilder'
  - a builder is newly engaged in the month of its FIRST-EVER incoming email or logged meeting
    (any rep, all history); each builder counts once
  - credit goes to the rep who owns that first reply or meeting (the activity owner), not the
    builder's current owner
  - effort beside it: unique builders the rep emailed that month
  - calls are excluded (barely logged)

Usage:  python3 -I scripts/scoreboard_engagement.py --date 2026-11-27
Input:  runs/<date>/scoreboard-raw/engagement/{RW*,MW*,RP*,MP*}.tsv and EM.csv
Output: runs/<date>/scoreboard-engagement.json (and a table on stdout)
Queries are in reference/scoreboard-queries.md ("Newly engaged builders"). Stdlib only.
"""
import argparse, csv, glob, json, os, re, sys
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ET = ZoneInfo("America/New_York")
REPS = {"404745642": "Ben Conte", "81820750": "Michael Lipman", "488628763": "Christopher Hubler"}
WINDOW_START = "2025-05"


def read(path):
    out = {"path": os.path.basename(path), "query": "", "footer": "", "header": [], "rows": [], "empty": False}
    for ln in open(path, encoding="utf-8").read().split("\n"):
        if ln.startswith("# query:"):
            out["query"] = ln[8:].strip()
        elif ln.startswith("# footer:"):
            out["footer"] = ln[9:].strip()
        elif ln.startswith("# empty"):
            out["empty"] = True
        elif ln.startswith("#") or not ln.strip():
            continue
        elif not out["header"]:
            out["header"] = ln.split("\t")
        else:
            out["rows"].append(ln.split("\t"))
    m = re.search(r"Showing\s+(\d+)\s+of\s+(\d+)", out["footer"])
    out["shown"], out["total"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    out["ok"] = out["empty"] or (m is not None and out["shown"] == out["total"] == len(out["rows"]))
    return out


def col(header, pred):
    for i, h in enumerate(header):
        if pred(h):
            return i
    return None


def ts(s):
    m = re.match(r"^(\d{4}-\d{2}-\d{2})(?:T(\d{2}:\d{2}:\d{2}))?", s.strip())
    if not m:
        return None
    dt = datetime.fromisoformat(m.group(1) + "T" + (m.group(2) or "12:00:00")).replace(tzinfo=timezone.utc)
    return dt.astimezone(ET)


def owner(s):
    m = re.search(r"\((\d+)\)\s*$", s)
    return (m.group(1), re.sub(r"\s*\(\d+\)\s*$", "", s)) if m else ("", s.strip())


def firsts(files):
    """company id -> (first datetime, owner id, owner name) across company x owner minimum rows."""
    best = {}
    for f in files:
        h = f["header"]
        i_c = col(h, lambda x: x.startswith("Company"))
        i_o = col(h, lambda x: x.startswith("Activity assigned"))
        i_t = col(h, lambda x: "Minimum" in x or "MIN" in x)
        for r in f["rows"]:
            if None in (i_c, i_o, i_t) or len(r) <= max(i_c, i_o, i_t) or not re.match(r"^\d+$", r[i_c]):
                continue
            d = ts(r[i_t])
            if d is None:
                continue
            if r[i_c] not in best or d < best[r[i_c]][0]:
                best[r[i_c]] = (d, *owner(r[i_o]))
    return best


def ids(files):
    s = set()
    for f in files:
        i_c = col(f["header"], lambda x: x.startswith("Company"))
        for r in f["rows"]:
            if i_c is not None and len(r) > i_c and re.match(r"^\d+$", r[i_c]):
                s.add(r[i_c])
    return s


def months(start, end):
    y, m = map(int, start.split("-"))
    out = []
    while f"{y:04d}-{m:02d}" <= end:
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    raw = os.path.join(ROOT, "runs", a.date, "scoreboard-raw", "engagement")
    load = lambda pat: [read(p) for p in sorted(glob.glob(os.path.join(raw, pat)))]
    RW, MW, RP, MP = load("RW*.tsv"), load("MW*.tsv"), load("RP*.tsv"), load("MP*.tsv")
    problems = [f"{f['path']}: rows={len(f['rows'])} footer='{f['footer']}'" for f in RW + MW + RP + MP if not f["ok"]]
    for name, fs in (("RW", RW), ("MW", MW), ("RP", RP), ("MP", MP)):
        if not fs:
            problems.append(f"{name}: no files")
    first_reply, first_meet = firsts(RW), firsts(MW)
    prior_reply, prior_meet = ids(RP), ids(MP)
    prior = prior_reply | prior_meet
    mlist = months(WINDOW_START, a.date[:7])
    reps = list(REPS.values()) + ["Other owners"]
    new = {r: {m: [] for m in mlist} for r in reps}
    reply_first_team = defaultdict(int)   # first-ever reply per month (artifact's "replied for the first time")
    meet_first_team = defaultdict(int)    # first-ever meeting per month (artifact's "first meeting")
    for cid, (d, oid, on) in first_reply.items():
        if cid not in prior_reply:
            reply_first_team[d.strftime("%Y-%m")] += 1
    for cid, (d, oid, on) in first_meet.items():
        if cid not in prior_meet:
            meet_first_team[d.strftime("%Y-%m")] += 1
    for cid in set(first_reply) | set(first_meet):
        if cid in prior:
            continue
        cands = [(first_reply[cid], "reply")] if cid in first_reply else []
        if cid in first_meet:
            cands.append((first_meet[cid], "meeting"))
        (d, oid, on), how = min(cands, key=lambda x: x[0][0])
        m = d.strftime("%Y-%m")
        if m not in new[reps[0]]:
            continue
        new[REPS.get(oid, "Other owners")][m].append({"company_id": cid, "date": d.date().isoformat(), "by": how, "owner": on})
    emailed = {r: {m: None for m in mlist} for r in REPS.values()}
    em_path = os.path.join(raw, "EM.csv")
    if os.path.exists(em_path):
        for row in csv.DictReader(open(em_path, encoding="utf-8")):
            r, m = row["rep"].strip(), row["month"].strip()
            if r in emailed and m in emailed[r]:
                emailed[r][m] = int(row["unique_builders_emailed"])
    else:
        problems.append("EM.csv missing: unique builders emailed not logged")
    out = {
        "run_date": a.date, "months": mlist, "problems": problems,
        "method": "Homebuilder companies; first-ever incoming email or logged meeting; credited to the activity owner; calls excluded",
        "prior_sets": {"replied_before_window": len(prior_reply), "met_before_window": len(prior_meet)},
        "newly_engaged": {r: [len(new[r][m]) for m in mlist] for r in reps},
        "newly_engaged_by_reply": {r: [sum(x["by"] == "reply" for x in new[r][m]) for m in mlist] for r in reps},
        "newly_engaged_by_meeting": {r: [sum(x["by"] == "meeting" for x in new[r][m]) for m in mlist] for r in reps},
        "unique_builders_emailed": {r: [emailed[r][m] for m in mlist] for r in emailed},
        "team_first_replies": [reply_first_team.get(m, 0) for m in mlist],
        "team_first_meetings": [meet_first_team.get(m, 0) for m in mlist],
        "detail": new,
        "files": [{k: f[k] for k in ("path", "footer", "ok", "query")} for f in RW + MW + RP + MP],
    }
    out["team_newly_engaged"] = [sum(out["newly_engaged"][r][i] for r in reps) for i in range(len(mlist))]
    peaks = {}
    for r in reps:
        v = out["newly_engaged"][r]
        i = max(range(len(v)), key=lambda k: v[k])
        peaks[r] = {"month": mlist[i], "count": v[i], "company_ids": [x["company_id"] for x in new[r][mlist[i]]]}
    out["peaks"] = peaks
    p = os.path.join(ROOT, "runs", a.date, "scoreboard-engagement.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1)
    print("wrote", p)
    for pr in problems:
        print("PROBLEM:", pr)
    print("month    " + "  ".join(f"{r.split()[0]:>6}" for r in reps) + "    team | emailed " + " ".join(r.split()[0] for r in emailed))
    for i, m in enumerate(mlist):
        print(m + "  " + "  ".join(f"{out['newly_engaged'][r][i]:>6}" for r in reps) + f"  {out['team_newly_engaged'][i]:>6} | " +
              " ".join(str(out["unique_builders_emailed"][r][i]) for r in emailed) + f" | replies {out['team_first_replies'][i]} meetings {out['team_first_meetings'][i]}")
    for r, pk in peaks.items():
        print("PEAK", r, pk["month"], pk["count"])


if __name__ == "__main__":
    main()
