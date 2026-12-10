#!/usr/bin/env python3 -I
"""Scoreboard step 2: raw HubSpot TSV results -> runs/<date>/scoreboard-data.json.

Usage:  python3 -I scripts/scoreboard_build.py --date 2026-11-27
        python3 -I scripts/scoreboard_build.py --test
Input:  runs/<date>/scoreboard-raw/<QUERY_ID>[part]_<tag>.tsv   (see reference/scoreboard-queries.md)
Output: runs/<date>/scoreboard-data.json  (every number, its period, its query ids)

Stdlib only. No HubSpot calls here; the pull is done by the agent (one query per metric)
and saved verbatim. Nothing is estimated: anything that cannot be computed is None and
the renderer prints it as "not logged".
"""
import argparse, glob, json, os, re, sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import callbacks as cbk   # property names live in rules/prioritization.json (hubspot.properties)
ET = ZoneInfo("America/New_York")

import team as T   # rules/team.json: the reps in one place
REPS = {r["tag"]: (r["hubspot_name"], r["owner_id"]) for r in T.reps()}   # tag -> (name, owner id); order = the Rough's tie-break order
# US holidays that matter for "working day" and business-day maths (2026-2027).
HOLIDAYS = {date(2026, 11, 26): "Thanksgiving", date(2026, 12, 25): "Christmas",
            date(2027, 1, 1): "New Year's Day", date(2027, 1, 18): "MLK Day"}
TARGETS = {
    "approved": False,
    "text": "target: not approved (recommended: 8 new builders/day/rep; cadence 6 touches in 15 business days, at least 3 calls; approved by Ryan 2026-11-28, Option A)",
    "per_day_recommended": 8, "cadence_touches": 6, "cadence_calls": 3, "cadence_business_days": 15, "reply_window_business_days": 5,   # Ryan 2026-11-28, Option A (was 4 / 2 / 10)
   
    "capital_review_month": None,
    "project_submissions_month_per_rep": 10,   # approved by Ryan 2026-11-28 (CLAUDE.md Open items)
}
CONNECTED = {"f240bbac-87c9-4f6e-bf70-924b57d47db7", "734d1a5e-3aee-47cf-97fc-d5abbaafb056"}  # Connected, Verified Contact
TEXTED = "96643d3f-e3ca-4ffb-803f-adbbfe5731fb"


# ---------------------------------------------------------------- parsing
def read_tsv(path):
    """-> dict(query, footer, header, rows, empty, error). Comment lines start with '#'."""
    out = {"query": "", "footer": "none", "header": [], "rows": [], "empty": False, "error": None, "path": path}
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    body = []
    for ln in lines:
        if ln.startswith("# query:"):
            out["query"] = ln[8:].strip()
        elif ln.startswith("# footer:"):
            out["footer"] = ln[9:].strip()
        elif ln.startswith("# empty"):
            out["empty"] = True
        elif ln.startswith("# error"):
            out["error"] = ln
        elif ln.startswith("#") or not ln.strip():
            continue
        else:
            body.append(ln.split("\t"))
    if body:
        out["header"], out["rows"] = body[0], body[1:]
    return out


def find(raw_dir, qid, tag=None):
    pats = [f"{qid}_{tag}.tsv", f"{qid}[a-z]_{tag}.tsv"] if tag else [f"{qid}.tsv"]
    files = sorted({p for pat in pats for p in glob.glob(os.path.join(raw_dir, pat))})
    return [read_tsv(p) for p in files]


def capped(parts):
    """True if any part hit the 500-row cap or errored (so the set may be incomplete)."""
    for p in parts:
        if p["error"]:
            return True
        m = re.search(r"Showing\s+(\d+)\s+of\s+(\d+)", p["footer"])
        if m and int(m.group(2)) > int(m.group(1)):
            return True
        # transcription check: fewer saved rows than HubSpot's footer says exist
        if m and int(m.group(1)) == int(m.group(2)) and len(p["rows"]) < int(m.group(1)):
            return True
    return False


def to_int(s):
    try:
        return int(float(s))
    except Exception:
        return 0


def parse_day(s):
    """date or timestamp string -> date in US Eastern (timestamps are UTC with Z)."""
    s = s.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return date.fromisoformat(s)
    m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})(\.\d+)?Z?$", s)
    if m:
        dt = datetime.fromisoformat(m.group(1) + "T" + m.group(2)).replace(tzinfo=timezone.utc)
        return dt.astimezone(ET).date()
    return None


def col(header, pred):
    for i, h in enumerate(header):
        if pred(h):
            return i
    return None


def series(parts, keycol_fn=None):
    """Group-by result (date, [key], count) -> {(date, key): n}. key '' if absent."""
    out = defaultdict(int)
    for p in parts:
        for r in p["rows"]:
            if len(r) < 2:
                continue
            d = parse_day(r[0])
            if d is None:
                continue
            key = r[1] if len(r) >= 3 else ""
            out[(d, key)] += to_int(r[-1])
    return out


def owner_id(s):
    m = re.search(r"\((\d+)\)", s)
    return m.group(1) if m else s.strip()


def owner_series(parts):
    """(date, owner, count) -> {(date, ownerid): n}."""
    out = defaultdict(int)
    for p in parts:
        for r in p["rows"]:
            if len(r) < 3:
                continue
            d = parse_day(r[0])
            if d is not None:
                out[(d, owner_id(r[1]))] += to_int(r[2])
    return out


# ---------------------------------------------------------------- calendar
def monday(d):
    return d - timedelta(days=d.weekday())


def is_workday(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def add_business_days(d, n):
    while n > 0:
        d += timedelta(days=1)
        if is_workday(d):
            n -= 1
    return d


def sub_business_days(d, n):
    while n > 0:
        d -= timedelta(days=1)
        if is_workday(d):
            n -= 1
    return d


def drange(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def periods(today):
    wk = monday(today)
    ms = today.replace(day=1)
    last_ms = (ms - timedelta(days=1)).replace(day=1)
    y = today - timedelta(days=1)
    return {
        "yesterday": (y, y),
        "week_to_date": (wk, today),
        "trailing_week": (wk - timedelta(days=7), wk - timedelta(days=1)),
        "month_to_date": (ms, today),
        "last_month": (last_ms, ms - timedelta(days=1)),
    }


def total(ser, a, b, key=None):
    t = 0
    for kk, n in ser.items():
        d, k = kk if isinstance(kk, tuple) else (kk, None)
        if a <= d <= b and (key is None or k == key):
            t += n
    return t



# ---------------------------------------------------------------- connect rate, last 14 days (Ryan, 2026-12-10)
# Mike gets voicemails and gatekeepers and little email engagement: per rep, the last 14 days of outbound calls logged,
# connected calls (Connected or Verified Contact: a real conversation), the connect rate, emails sent and email replies.
# Only the saved HubSpot pulls: K2 (one row per outbound call, with its disposition), E1 (sent emails by day), E2 (inbound
# emails on contacted companies by day: a reply). A pull that does not reach back 14 days reads None ("not on record").
def _since(p):
    m = re.search(r"hs_timestamp\s*>=\s*'(\d{4}-\d{2}-\d{2})'", p.get("query") or "")
    return date.fromisoformat(m.group(1)) if m else None


def _covers(parts, start):
    return bool(parts) and not capped(parts) and all(_since(p) is not None and _since(p) <= start for p in parts)


def connect_window(raw, tag, today, days=14):
    """-> {window, calls_outbound, calls_connected, connect_rate_pct, outcomes, emails_sent, email_replies, sources} for one
    rep; a value None when its pull is missing, capped or does not reach back to the window start."""
    import pull_history as PH   # the one map of call dispositions (reference/hubspot.md)
    start = today - timedelta(days=days - 1)
    out = {"window": [start.isoformat(), today.isoformat()], "days": days, "calls_outbound": None, "calls_connected": None,
           "connect_rate_pct": None, "outcomes": {}, "emails_sent": None, "email_replies": None,
           "sources": {"calls": "K2", "emails_sent": "E1", "email_replies": "E2"}}
    k2 = find(raw, "K2", tag)
    if _covers(k2, start):
        calls = {}
        for p in k2:
            h = p["header"]
            i_ts = col(h, lambda x: x.startswith("Activity date"))
            i_act = col(h, lambda x: "hs_object_id" in x and not x.startswith("Company"))
            i_dp = col(h, lambda x: "disposition" in x.lower() or "Call outcome" in x)
            for r in p["rows"]:
                if None in (i_ts, i_act) or len(r) <= max(i_ts, i_act):
                    continue
                d = parse_day(r[i_ts])
                if d is not None and start <= d <= today:
                    calls[r[i_act]] = (r[i_dp].strip() if i_dp is not None and len(r) > i_dp else "")
        out["calls_outbound"] = len(calls)
        out["calls_connected"] = sum(1 for v in calls.values() if v in CONNECTED)
        out["connect_rate_pct"] = round(100 * out["calls_connected"] / len(calls)) if calls else None
        oc = defaultdict(int)
        for v in calls.values():
            oc[PH.DISP.get(v, "no outcome logged" if not v else "other")] += 1
        out["outcomes"] = dict(sorted(oc.items(), key=lambda kv: -kv[1]))
    e1 = find(raw, "E1", tag)
    if _covers(e1, start):
        out["emails_sent"] = sum(n for (d, k), n in series(e1).items() if start <= d <= today and "(SENT)" in k)
    e2 = find(raw, "E2", tag)
    if _covers(e2, start):
        out["email_replies"] = sum(n for (d, k), n in series(e2).items() if start <= d <= today)
    return out


def self_test():
    import tempfile
    t = date(2026, 12, 10)
    d = tempfile.mkdtemp(prefix="sb-")
    w = lambda n, body: open(os.path.join(d, n), "w", encoding="utf-8").write(body)
    w("K2_x.tsv", "# query: SELECT ... FROM CALL WHERE hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '2026-11-16'\n# footer: none\n"
      "Company name [name]\tRecord ID [hs_object_id]\tActivity date [hs_timestamp]\tCall outcome [hs_call_disposition]\tCompany [hs_object_id]\n"
      "A\t1\t2026-12-09\tb2cf5968-551e-4856-9783-52b3da59a7d0\t9\nA\t1\t2026-12-09\tb2cf5968-551e-4856-9783-52b3da59a7d0\t9\n"
      "B\t2\t2026-12-08\tf240bbac-87c9-4f6e-bf70-924b57d47db7\t8\nC\t3\t2026-12-07\t73a0d17f-1163-4015-bdd5-ec830791da20\t7\n"
      "D\t4\t2026-11-20\tf240bbac-87c9-4f6e-bf70-924b57d47db7\t6\n")
    w("E1_x.tsv", "# query: SELECT ... FROM EMAIL WHERE hs_timestamp >= '2026-10-05'\n# footer: none\nActivity date\tStatus\tCount\n"
      "2026-12-01\tSent (SENT)\t5\n2026-12-01\tBounced (BOUNCED)\t1\n2026-11-01\tSent (SENT)\t9\n")
    w("E2_x.tsv", "# query: SELECT ... FROM EMAIL WHERE hs_timestamp >= '2026-12-01'\n# footer: none\nActivity date\tCount\n2026-12-02\t2\n")
    r = connect_window(d, "x", t)
    ok = (r["calls_outbound"], r["calls_connected"], r["connect_rate_pct"], r["emails_sent"]) == (3, 1, 33, 5)
    ok &= r["outcomes"] == {"Left voicemail": 1, "Connected": 1, "No answer": 1}
    ok &= r["email_replies"] is None   # E2 starts 2026-12-01, after the window start 2026-11-27: not on record
    ok &= connect_window(d, "missing", t)["calls_outbound"] is None
    print("scoreboard_build self-test:", "PASS (deduped calls, connect rate, a short pull reads not on record)" if ok else "FAIL " + json.dumps(r))
    return 0 if ok else 1


# ---------------------------------------------------------------- split test (cadence arms)
ARM_MIN_PER_ARM = 120      # Ryan's rule via the Strategist: no arm difference before 120 builders per arm
CALL_EXIT_RATE = 0.05      # exit condition: logged calls connect below 1 in 20
CALL_EXIT_MIN_CALLS = 20   # Scoreboard's own floor before the exit flag can fire (too few calls is noise)


def _norm_arm(v):
    v = (v or "").strip().lower()
    return "loop" if v.startswith("loop") else ("control" if v.startswith("control") else None)


def _rows_with_cols(path_glob):
    """Yield (parts, header-index dict, rows) for each TSV file matching the glob."""
    for pth in sorted(glob.glob(path_glob)):
        p = read_tsv(pth)
        h = p["header"]
        idx = {
            "co": col(h, lambda x: x.startswith("Company [") or x.startswith("Company ID")),
            "act": col(h, lambda x: "hs_object_id" in x and not x.startswith("Company")),
            "dt": col(h, lambda x: x.startswith("Activity date") or x.startswith("Date entered")),
            "disp": col(h, lambda x: "Call outcome" in x or "disposition" in x.lower()),
        }
        yield p, idx


def split_test(root, raw, today, arms_glob=None):
    """Score the loop vs control arms from cadence-arms.csv plus the ARM-* raw pulls. None if no arms exist."""
    import csv
    files = sorted(glob.glob(arms_glob or os.path.join(root, "runs", "*", "cadence-arms.csv")))
    builders, unmatched = {}, 0
    for f in files:
        folder = os.path.basename(os.path.dirname(f))
        if re.match(r"^\d{4}-\d{2}-\d{2}$", folder) and folder > today.isoformat():
            continue
        with open(f, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                arm = _norm_arm(r.get("arm"))
                cid = (r.get("hubspot_company_id") or "").strip()
                st_ = (r.get("deal_status") or "").lower()
                if "proposed" in st_ or "pending" in st_ or "draft" in st_:
                    continue          # a draft or proposed deal is not an allocation (Ryan, 2026-11-28)
                if arm is None:
                    continue
                if not cid.isdigit():
                    unmatched += 1
                    continue
                d0 = parse_day(r.get("date_assigned", "")) or (date.fromisoformat(folder) if re.match(r"^\d{4}-\d{2}-\d{2}$", folder) else today)
                if cid not in builders or d0 < builders[cid]["assigned"]:
                    builders[cid] = {"arm": arm, "assigned": d0, "name": r.get("builder", ""), "rep": r.get("rep", "")}
    # HubSpot's cadence_arm company property, once Ron adds it, is preferred over the file
    prop_used = 0
    for p, idx in _rows_with_cols(os.path.join(raw, "ARM-prop*.tsv")):
        i_id = col(p["header"], lambda x: "hs_object_id" in x)
        i_arm = col(p["header"], lambda x: "cadence_arm" in x)
        for r in p["rows"]:
            if i_id is None or i_arm is None or len(r) <= max(i_id, i_arm):
                continue
            arm = _norm_arm(r[i_arm])
            if arm and r[i_id] in builders:
                builders[r[i_id]]["arm"] = arm
                prop_used += 1
    if not builders:
        return None

    def load(prefix, need_disp=False):
        ev = defaultdict(list)          # company id -> [(date, disp)]
        seen, incomplete = set(), False
        found = False
        for p, idx in _rows_with_cols(os.path.join(raw, f"ARM-{prefix}*.tsv")):
            found = True
            if capped([p]):
                incomplete = True
            if idx["co"] is None or idx["dt"] is None:
                incomplete = True
                continue
            for r in p["rows"]:
                if len(r) <= max(i for i in (idx["co"], idx["dt"]) if i is not None):
                    continue
                cid = r[idx["co"]]
                if not cid.isdigit():
                    continue
                aid = r[idx["act"]] if idx["act"] is not None and len(r) > idx["act"] else None
                key = (aid, cid, r[idx["dt"]])
                if key in seen:
                    continue
                seen.add(key)
                d = parse_day(r[idx["dt"]])
                if d:
                    disp = r[idx["disp"]] if idx["disp"] is not None and len(r) > idx["disp"] else ""
                    ev[cid].append((d, disp))
        return ev, found, incomplete

    emails, f_e, i_e = load("E")
    calls, f_c, i_c = load("C")
    replies, f_r, i_r = load("R")
    meets, f_m, i_m = load("M")
    deals, f_d, i_d = load("D")
    pulled = {"emails": f_e, "calls": f_c, "replies": f_r, "meetings": f_m, "submissions": f_d}
    incomplete = [k for k, v in (("emails", i_e), ("calls", i_c), ("replies", i_r), ("meetings", i_m), ("submissions", i_d)) if v]
    missing = [k for k, v in pulled.items() if not v]

    def is_text(k):
        return TEXTED in k or "Texted" in k

    def is_spoken(k):
        return any(c in k for c in CONNECTED) or "Connected" in k or "Verified Contact" in k

    arms = {a: {"builders": 0, "touches": 0, "emails_sent": 0, "calls_logged": 0, "calls_spoken": 0, "replied": 0, "met": 0,
                "replied_or_met": 0, "submitted": 0, "loop_complete": 0, "window_open": 0, "in_reply_window": 0} for a in ("loop", "control")}
    for cid, b in builders.items():
        a = arms[b["arm"]]
        d0 = b["assigned"]
        end10 = add_business_days(d0, TARGETS["cadence_business_days"])
        e = [d for d, _ in emails.get(cid, []) if d >= d0]
        c = [(d, k) for d, k in calls.get(cid, []) if d >= d0 and not is_text(k)]
        a["builders"] += 1
        a["emails_sent"] += len(e)
        a["calls_logged"] += len(c)
        a["calls_spoken"] += sum(1 for _, k in c if is_spoken(k))
        a["touches"] += len(e) + len(c)
        rp = any(d >= d0 for d, _ in replies.get(cid, []))
        mt = any(d >= d0 for d, _ in meets.get(cid, []))
        a["replied"] += rp
        a["met"] += mt
        a["replied_or_met"] += rp or mt
        a["submitted"] += any(d >= d0 for d, _ in deals.get(cid, []))
        in10 = [d for d in e if d <= end10] + [d for d, _ in c if d <= end10]
        calls10 = [1 for d, _ in c if d <= end10]
        if len(in10) >= TARGETS["cadence_touches"] and len(calls10) >= TARGETS["cadence_calls"]:
            a["loop_complete"] += 1
        if end10 >= today:
            a["window_open"] += 1
        elif add_business_days(end10, TARGETS["reply_window_business_days"]) >= today:
            a["in_reply_window"] += 1   # touches done, days 16-20: a reply still counts (Ryan 2026-11-28)
    n_loop, n_ctl = arms["loop"]["builders"], arms["control"]["builders"]
    comparison = None
    note = f"too early to compare: loop {n_loop}, control {n_ctl} builders; needs {ARM_MIN_PER_ARM} in each arm"
    if min(n_loop, n_ctl) >= ARM_MIN_PER_ARM and not missing and not incomplete:
        from math import erf, sqrt
        p1, p2 = arms["loop"]["replied_or_met"] / n_loop, arms["control"]["replied_or_met"] / n_ctl
        pb = (arms["loop"]["replied_or_met"] + arms["control"]["replied_or_met"]) / (n_loop + n_ctl)
        se = sqrt(pb * (1 - pb) * (1 / n_loop + 1 / n_ctl)) if 0 < pb < 1 else None
        z = (p1 - p2) / se if se else None
        pval = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2)))) if z is not None else None
        comparison = {"loop_replied_or_met": p1, "control_replied_or_met": p2, "difference_points": (p1 - p2) * 100,
                      "z": z, "p_value": pval}
        note = "both arms have at least %d builders; difference shown with a two-sided two-proportion z test" % ARM_MIN_PER_ARM
    elif min(n_loop, n_ctl) >= ARM_MIN_PER_ARM:
        note = "both arms have enough builders but the pulls are missing or incomplete (%s); no comparison shown" % ", ".join(missing + incomplete)
    lc = arms["loop"]
    exit_flag = None
    if lc["calls_logged"] >= CALL_EXIT_MIN_CALLS:
        rate = lc["calls_spoken"] / lc["calls_logged"]
        exit_flag = {"connect_rate": rate, "below_exit": rate < CALL_EXIT_RATE, "calls_logged": lc["calls_logged"]}
    return {"arms": arms, "builders_matched": len(builders), "unmatched_rows": unmatched, "cadence_arm_property_rows_used": prop_used,
            "min_per_arm": ARM_MIN_PER_ARM, "comparison": comparison, "comparison_note": note,
            "call_exit": exit_flag, "call_exit_rule": "logged calls connect below 1 in 20 (spoken = Connected or Verified Contact); flag needs at least %d logged calls" % CALL_EXIT_MIN_CALLS,
            "pulls_missing": missing, "pulls_incomplete": incomplete,
            "first_assigned": min(b["assigned"] for b in builders.values()).isoformat(),
            "loop_terms": "%d touches in %d business days, 2 to 3 business days apart, at least %d logged calls" % (TARGETS["cadence_touches"], TARGETS["cadence_business_days"], TARGETS["cadence_calls"])}

# ---------------------------------------------------------------- main
def main():
    if "--test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--raw", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--arms-glob", default=None, help="override runs/*/cadence-arms.csv (testing)")
    a = ap.parse_args()
    today = date.fromisoformat(a.date)
    run = os.path.join(ROOT, "runs", a.date)
    raw = a.raw or os.path.join(run, "scoreboard-raw")
    out_path = a.out or os.path.join(run, "scoreboard-data.json")
    P = periods(today)
    wstart = monday(today) - timedelta(days=56)           # 8 full weeks before this week
    cstart = monday(today) - timedelta(days=14)           # Monday two weeks back: up to 15 business days, the Option A loop (Ryan 2026-11-28); a holiday is not subtracted
    gaps, qrefs = [], {}

    def ref(metric, qids):
        qrefs[metric] = qids

    # ---- global: deals
    d1, d2 = find(raw, "D1"), find(raw, "D2")
    month_counts = lambda parts: {r[0][:7]: to_int(r[1]) for p in parts for r in p["rows"] if len(r) >= 2}
    cr_by_month, sub_by_month = month_counts(d1), month_counts(d2)
    this_m, last_m = today.strftime("%Y-%m"), P["last_month"][0].strftime("%Y-%m")
    zero_months = sorted(m for m, n in cr_by_month.items() if n == 0 and m < this_m)

    def deals_from(parts, entered_col_pred):
        """Row-level deal pull -> dedupe by deal id."""
        deals = {}
        for p in parts:
            h = p["header"]
            i_id = col(h, lambda x: x.startswith("Deal [") or x == "Deal")
            i_name = col(h, lambda x: x.startswith("Deal Name"))
            i_stage = col(h, lambda x: x.startswith("Deal Stage"))
            i_own = col(h, lambda x: x.startswith("Deal owner"))
            i_co = col(h, lambda x: x.startswith("Company name"))
            i_ent = col(h, entered_col_pred)
            for r in p["rows"]:
                if len(r) <= max(i for i in (i_id, i_name, i_stage, i_own, i_co, i_ent) if i is not None):
                    continue
                rec = deals.setdefault(r[i_id], {"deal_id": r[i_id], "deal": r[i_name], "stage": re.sub(r"\s*\(\d+\)$", "", r[i_stage]),
                                                 "owner": re.sub(r"\s*\(\d+\)$", "", r[i_own]), "entered": None, "companies": []})
                d = parse_day(r[i_ent])
                rec["entered"] = d.isoformat() if d else None
                rec["companies"].append(r[i_co])
                rec["_row"] = r
                rec["_header"] = h
        return deals

    d3 = find(raw, "D3")
    cr_deals = deals_from(d3, lambda x: x.startswith("Capital Review entered") or "Capital Review" in x and "entered" in x.lower())
    cr_list = sorted((d for d in cr_deals.values() if d["entered"] and d["entered"] >= P["month_to_date"][0].isoformat()),
                     key=lambda d: d["entered"])
    cr_last = [d for d in cr_deals.values() if d["entered"] and P["last_month"][0].isoformat() <= d["entered"] <= P["last_month"][1].isoformat()]
    cr_first_of_month = [d["deal"] for d in cr_list if d["entered"] == P["month_to_date"][0].isoformat()]
    ref("capital_review_month", ["D1", "D3"])

    d4 = find(raw, "D4")
    sub_deals = {}
    for p in d4:
        h = p["header"]
        i_id = col(h, lambda x: x.startswith("Deal [") or x == "Deal")
        i_name = col(h, lambda x: x.startswith("Deal Name"))
        i_stage = col(h, lambda x: x.startswith("Deal Stage"))
        i_own = col(h, lambda x: x.startswith("Deal owner"))
        i_ent = col(h, lambda x: "New Submission entered" in x)
        i_eng = col(h, lambda x: "entered Engaged" in x)
        i_co = col(h, lambda x: x.startswith("Company name"))
        for r in p["rows"]:
            rec = sub_deals.setdefault(r[i_id], {"deal": r[i_name], "stage": re.sub(r"\s*\(\d+\)$", "", r[i_stage]),
                                                 "owner": re.sub(r"\s*\(\d+\)$", "", r[i_own]), "entered": parse_day(r[i_ent]).isoformat(),
                                                 "companies": [], "company_engaged_dates": []})
            rec["companies"].append(r[i_co])
            ed = parse_day(r[i_eng]) if r[i_eng] not in ("Unassigned", "") else None
            if ed:
                rec["company_engaged_dates"].append(ed.isoformat())
    for rec in sub_deals.values():
        rec["ever_engaged"] = bool(rec["company_engaged_dates"])
    sub_list = sorted(sub_deals.values(), key=lambda d: d["entered"])
    g1 = find(raw, "G1")
    engaged_now = {owner_id(r[0]) if r[0] != "Unassigned" else "unassigned": to_int(r[1]) for p in g1 for r in p["rows"]}
    engaged_now_names = {re.sub(r"\s*\(\d+\)$", "", r[0]): to_int(r[1]) for p in g1 for r in p["rows"]}
    engaged_now_total = sum(engaged_now.values())
    ref("engaged_to_submissions", ["D4", "G1"])

    # Deals = Builder Deal Pipeline records that entered LOI Issued (terms issued by a capital partner; Ryan, 2026-11-28)
    d7, d8 = find(raw, "D7"), find(raw, "D8")
    loi_by_month = month_counts(d7) if d7 else None
    loi_deals = deals_from(d8, lambda x: x.startswith("Date entered") and "LOI" in x) if d8 else {}
    loi_list = sorted(({k: v for k, v in d.items() if not k.startswith("_")} for d in loi_deals.values()
                       if d["entered"] and d["entered"] >= P["last_month"][0].isoformat()), key=lambda d: d["entered"])
    loi_this = [d for d in loi_list if d["entered"] >= P["month_to_date"][0].isoformat()]
    loi_by_rep = {name: sum(1 for d in loi_this if d["owner"] == name) for name in (v[0] for v in REPS.values())}
    loi_by_rep["other owners"] = len(loi_this) - sum(loi_by_rep.values())
    if not d7 or not d8:
        gaps.append("Deals (records entering LOI Issued) not logged: pull D7 and D8 missing")
    ref("deals_loi_issued", ["D7", "D8"])

    d5, d6 = owner_series(find(raw, "D5")), owner_series(find(raw, "D6"))
    g2 = owner_series(find(raw, "G2"))
    g2d = owner_series(find(raw, "G2d"))

    # ---- per rep
    reps_out = {}
    for tag, (rname, rid) in REPS.items():
        e1 = find(raw, "E1", tag)
        e2 = series(find(raw, "E2", tag))
        e3 = series(find(raw, "E3", tag))
        c1p = find(raw, "C1", tag)
        c2p = find(raw, "C2", tag)
        m1p = find(raw, "M1", tag)
        c3p = find(raw, "C3", tag)
        if not (e1 and c1p and m1p):
            gaps.append(f"{rname}: activity pull files missing for tag '{tag}' (E1/C1/M1); nothing computed")
            continue
        e1s = series(e1)                                   # key = status text
        sent = defaultdict(int); bounced = defaultdict(int); other = defaultdict(int)
        for (d, k), n in e1s.items():
            if "(SENT)" in k:
                sent[d] += n
            elif "BOUNCED" in k:
                bounced[d] += n
            else:
                other[d] += n
        c1 = series(c1p)
        calls_out = defaultdict(int); calls_in = defaultdict(int)
        for (d, k), n in c1.items():
            (calls_out if "OUTBOUND" in k else calls_in)[d] += n
        m1s = series(m1p)
        meet = defaultdict(int)
        for (d, k), n in m1s.items():
            meet[d] += n
        meet_outcomes = sorted({k for (d, k) in m1s})
        c2 = series(c2p)                                   # (week, disposition text) -> n; texted/connected by week
        c2raw = defaultdict(lambda: defaultdict(int))
        for p in c2p:
            for r in p["rows"]:
                if len(r) >= 3:
                    d = parse_day(r[0])
                    c2raw[d][r[1]] += to_int(r[2])

        def disp_total(a_, b_, match):
            """Connected / Texted calls by disposition, only exact for whole-week periods."""
            tot_calls = total(calls_out, a_, b_) + total(calls_in, a_, b_)
            if tot_calls == 0:
                return 0
            if a_.weekday() == 0 and (b_ - a_).days % 7 == 6:
                return sum(n for wk, dd in c2raw.items() if a_ <= wk <= b_ for k, n in dd.items() if match(k))
            return None

        is_conn = lambda k: any(c in k for c in CONNECTED) or "Connected" in k or "Verified Contact" in k
        is_text = lambda k: TEXTED in k or "Texted" in k

        # ---- first touch (new builders)
        b1, b4 = find(raw, "B1", tag), find(raw, "B4", tag)
        pre = find(raw, "B2", tag) + find(raw, "B3", tag) + find(raw, "B5", tag)
        win_first = {}
        names = {}
        for p in b1 + b4:
            h = p["header"]
            i_id = col(h, lambda x: x.startswith("Company [") or x.startswith("Company ID"))
            i_nm = col(h, lambda x: x.startswith("Company name"))
            i_mn = col(h, lambda x: "Minimum" in x or "MIN" in x)
            for r in p["rows"]:
                if i_id is None or i_mn is None or len(r) <= max(i_id, i_nm, i_mn) or r[i_id] in ("Unassigned", ""):
                    continue
                d = parse_day(r[i_mn])
                if d is None:
                    continue
                cid = r[i_id]
                names[cid] = r[i_nm]
                if cid not in win_first or d < win_first[cid]:
                    win_first[cid] = d
        pre_ids = set()
        for p in pre:
            h = p["header"]
            i_id = col(h, lambda x: x.startswith("Company [") or x.startswith("Company ID"))
            for r in p["rows"]:
                if i_id is not None and len(r) > i_id and r[i_id] not in ("Unassigned", ""):
                    pre_ids.add(r[i_id])
        pre_email = find(raw, "B2", tag) + find(raw, "B3", tag)
        pre_call = find(raw, "B5", tag)
        email_ok = bool(find(raw, "B2", tag)) and bool(find(raw, "B3", tag)) and not capped(pre_email)
        call_ok = bool(pre_call) and not capped(pre_call)
        verified_gaps = []
        cand = {cid for cid in win_first if cid not in pre_ids}

        def verified(vid):
            """A set that came back short or capped is accepted only if a direct HubSpot query (V2/V5_<tag>.tsv:
            'does any candidate new builder have an earlier outbound email/call?') listed every candidate id and was empty."""
            ver = find(raw, vid, tag)
            return bool(ver and ver[0]["empty"] and not ver[0]["error"] and all(c in ver[0]["query"] for c in cand))
        if pre_email and not email_ok and find(raw, "B2", tag) and find(raw, "B3", tag) and verified("V2"):
            email_ok = True
            verified_gaps.append("emails (V2)")
        if pre_call and not call_ok and verified("V5"):
            call_ok = True
            verified_gaps.append("calls (V5)")
        verified_call_gap = verified_gaps
        pre_complete = email_ok and call_ok
        win_complete = bool(b1) and not capped(b1) and (not b4 or not capped(b4))
        new_first = {cid: d for cid, d in win_first.items() if cid not in pre_ids} if (pre_complete and win_complete) else None
        new_by_day = defaultdict(int)
        if new_first is not None:
            for d in new_first.values():
                new_by_day[d] += 1
        else:
            gaps.append(f"{rname}: new-builders count not logged (B-set files incomplete or capped at 500 rows: "
                        f"pre-window complete={pre_complete}, window complete={win_complete})")

        # ---- cadence (K1/K2 rows, deduped on activity id + company id)
        k1, k2 = find(raw, "K1", tag), find(raw, "K2", tag)
        k_complete = bool(k1) and not capped(k1) and (not k2 or not capped(k2))
        touch_rows = {}   # (kind, act_id, company_id) -> (date, name)
        call_rows = set()
        for kind, parts in (("email", k1), ("call", k2)):
            for p in parts:
                h = p["header"]
                i_co = col(h, lambda x: x.startswith("Company [") or x.startswith("Company ID"))
                i_nm = col(h, lambda x: x.startswith("Company name"))
                i_ts = col(h, lambda x: x.startswith("Activity date"))
                i_act = col(h, lambda x: "hs_object_id" in x and not x.startswith("Company"))
                i_dp = col(h, lambda x: "disposition" in x.lower() or "Call outcome" in x)
                for r in p["rows"]:
                    if None in (i_co, i_nm, i_ts, i_act) or len(r) <= max(i_co, i_nm, i_ts, i_act):
                        continue
                    if r[i_co] in ("Unassigned", ""):
                        continue
                    d = parse_day(r[i_ts])
                    if d is None:
                        continue
                    texted = kind == "call" and i_dp is not None and len(r) > i_dp and is_text(r[i_dp])
                    touch_rows[(kind, r[i_act], r[i_co])] = (d, r[i_nm], texted)
        by_co = defaultdict(lambda: {"name": "", "touches": 0, "calls": 0, "texts": 0, "last": None, "first": None})
        for (kind, aid, cid), (d, nm, texted) in touch_rows.items():
            c = by_co[cid]
            c["name"] = nm
            if texted:
                c["texts"] += 1
                continue
            c["touches"] += 1
            c["calls"] += kind == "call"
            c["last"] = d if c["last"] is None or d > c["last"] else c["last"]
            c["first"] = d if c["first"] is None or d < c["first"] else c["first"]
        cad_rows = []
        need_t, need_c = TARGETS["cadence_touches"], TARGETS["cadence_calls"]
        for cid, c in by_co.items():
            is_new = new_first is not None and cid in new_first and new_first[cid] >= cstart
            meets = c["touches"] >= need_t and c["calls"] >= need_c
            if meets:
                status, nxt = "meets %d touches and %d calls" % (need_t, need_c), f"stop; re-queue on {(c['last'] + timedelta(days=14)).isoformat()} (14 quiet days)"
            elif c["touches"] >= need_t:
                status, nxt = "calls short", f"call now ({need_c - c['calls']} more call(s))"
            else:
                status, nxt = "touches short", f"now ({need_t - c['touches']} more touch(es), {max(0, need_c - c['calls'])} call(s))"
            row = {"builder": c["name"], "company_id": cid, "touches": c["touches"], "calls": c["calls"], "texts_logged_as_calls": c["texts"],
                   "first_in_window": c["first"].isoformat() if c["first"] else None, "last_touch": c["last"].isoformat() if c["last"] else None,
                   "next_touch_due": nxt, "status": status, "new_builder_in_window": is_new}
            if is_new:
                end = add_business_days(new_first[cid], TARGETS["cadence_business_days"])
                row["window_closes"] = end.isoformat()
                row["fell_behind_yesterday"] = (end == P["yesterday"][0]) and not meets
            cad_rows.append(row)
        cad_rows.sort(key=lambda r: (r["status"].startswith("meets"), r["touches"], r["builder"]))
        cad_summary = {
            "window": [cstart.isoformat(), today.isoformat()],
            "builders_touched": len(cad_rows),
            "meets": sum(r["status"].startswith("meets") for r in cad_rows),
            "calls_short": sum(r["status"] == "calls short" for r in cad_rows),
            "touches_short": sum(r["status"] == "touches short" for r in cad_rows),
            "with_zero_calls": sum(r["calls"] == 0 for r in cad_rows),
            "complete": k_complete,
        } if k_complete else None
        if not k_complete:
            gaps.append(f"{rname}: cadence not logged (K1/K2 pull missing or capped at 500 rows)")

        # ---- callbacks (CB1; a next touch due, never a rank change). Absent/errored/capped pull -> None = "not on record"
        cb_out = None
        cb1 = find(raw, "CB1", tag)
        if cb1 and not capped(cb1):
            cdp, cop, ccfg = cbk.config()
            cbs = []
            wk0 = monday(today); wk1 = wk0 + timedelta(days=6)
            touches_by_co = defaultdict(list)
            for (kind_, aid_, cid_), (d_, nm_, tx_) in touch_rows.items():
                touches_by_co[cid_].append(d_)
            for p_ in cb1:
                if p_["empty"]:
                    continue
                h_ = p_["header"]
                i_id = col(h_, lambda x: "[hs_object_id]" in x); i_nm = col(h_, lambda x: "[name]" in x)
                i_cd = col(h_, lambda x: x.endswith("[" + cdp + "]")); i_co = col(h_, lambda x: x.endswith("[" + cop + "]"))
                if None in (i_id, i_nm, i_cd):
                    cb_out = None; cbs = None; break
                for r in p_["rows"]:
                    if len(r) <= max(i_id, i_nm, i_cd):
                        continue
                    d_ = parse_day(r[i_cd])
                    if d_:
                        cbs.append({"company_id": r[i_id], "builder": r[i_nm], "callback_date": d_, "outcome": (r[i_co] if i_co is not None and len(r) > i_co else "") or ""})
            if cbs is not None:
                due_wk = [c for c in cbs if wk0 <= c["callback_date"] <= wk1]
                made, missed = [], []
                for c in cbs:
                    if c["callback_date"] > today:
                        continue
                    if any(t >= c["callback_date"] for t in touches_by_co.get(c["company_id"], [])):
                        made.append(c)
                    elif cbk.business_days_after(c["callback_date"], today, HOLIDAYS) >= ccfg["missed_after_business_days"]:
                        missed.append(c)
                f_ = lambda c: {"builder": c["builder"], "company_id": c["company_id"], "callback_date": c["callback_date"].isoformat(), "call_outcome": c["outcome"] or None}
                cb_out = {"window": [cstart.isoformat(), wk1.isoformat()], "due_this_week": len(due_wk),
                          "due_this_week_made": sum(1 for c in due_wk if c in made),
                          "made": len(made) if k_complete else None, "missed": len(missed) if k_complete else None,
                          "missed_rows": [f_(c) for c in missed] if k_complete else None,
                          "missed_after_business_days": ccfg["missed_after_business_days"],
                          "touches_complete": k_complete}
        if cb_out is None:
            gaps.append(f"{rname}: callbacks not on record (CB1 pull missing, capped, or the callback property is not created yet)")

        # ---- period roll-ups
        def roll(a_, b_):
            return {
                "emails_sent": total(sent, a_, b_),
                "emails_bounced": total(bounced, a_, b_),
                "calls_outbound": total(calls_out, a_, b_),
                "calls_inbound": total(calls_in, a_, b_),
                "calls_texted": disp_total(a_, b_, is_text),
                "meetings": total(meet, a_, b_),
                "touches": total(sent, a_, b_) + total(calls_out, a_, b_),
                "email_replies": total(e2, a_, b_),
                "call_replies_connected": disp_total(a_, b_, is_conn),
                "new_builders": (sum(n for d, n in new_by_day.items() if a_ <= d <= b_) if new_first is not None else None),
                "engaged_entered": total(g2d, a_, b_, rid) if a_ >= today.replace(day=1) - timedelta(days=0) and b_ <= today else total(g2, a_, b_, rid),
                "submissions": total(d5, a_, b_, rid),
                "capital_review": total(d6, a_, b_, rid),
            }

        # Engaged entered: daily file only covers this month; week files cover whole weeks. Use whichever is exact.
        def engaged_in(a_, b_):
            ms = today.replace(day=1)
            if a_ >= ms:
                return total(g2d, a_, b_, rid)
            if a_.weekday() == 0 and (b_ - a_).days % 7 == 6:
                return total(g2, a_, b_, rid)
            return None

        def submissions_in(ser, a_, b_):
            return total(ser, a_, b_, rid) if (a_.weekday() == 0 and (b_ - a_).days % 7 == 6) or True else None

        rolls = {}
        for pname, (a_, b_) in P.items():
            r_ = roll(a_, b_)
            r_["engaged_entered"] = engaged_in(a_, b_)
            if pname in ("yesterday", "month_to_date"):
                # D5/D6/G2 are weekly: day and month roll-ups are exact only when the deal pull is by week
                r_["submissions"] = None if pname == "yesterday" else None
                r_["capital_review"] = None
            r_["call_replies_connected"] = r_["call_replies_connected"]
            r_["replies"] = (None if r_["call_replies_connected"] is None else r_["email_replies"] + r_["call_replies_connected"] + r_["meetings"])
            rolls[pname] = r_

        # month-to-date submissions / capital review: use the row-level deal lists (exact by day)
        def month_deals(dd, key):
            return sum(1 for d in dd if d["owner"] == rname and d["entered"] >= P["month_to_date"][0].isoformat())
        rolls["month_to_date"]["submissions"] = month_deals(sub_list, "sub")
        rolls["month_to_date"]["capital_review"] = month_deals(cr_list, "cr")
        # yesterday: from the row lists too
        yiso = P["yesterday"][0].isoformat()
        rolls["yesterday"]["submissions"] = sum(1 for d in sub_list if d["owner"] == rname and d["entered"] == yiso)
        rolls["yesterday"]["capital_review"] = sum(1 for d in cr_list if d["owner"] == rname and d["entered"] == yiso)

        # ---- 8-week table
        weeks = []
        w0 = wstart
        while w0 <= monday(today):
            w1 = min(w0 + timedelta(days=6), today)
            row = {"week_start": w0.isoformat(), "week_end": w1.isoformat(), "partial": w1 < w0 + timedelta(days=6)}
            row.update({k: v for k, v in roll(w0, w1).items() if k not in ("engaged_entered", "submissions", "capital_review")})
            row["replies"] = (None if row["call_replies_connected"] is None else row["email_replies"] + row["call_replies_connected"] + row["meetings"])
            row["engaged_entered"] = total(g2, w0, w0, rid) if w0 <= monday(today) else None
            row["submissions"] = total(d5, w0, w0, rid)
            row["capital_review"] = total(d6, w0, w0, rid)
            weeks.append(row)
            w0 += timedelta(days=7)

        # ---- last call date (C3) and flags
        last_call = None
        if c3p and c3p[0]["rows"]:
            h = c3p[0]["header"]
            i_ts = col(h, lambda x: x.startswith("Activity date"))
            if i_ts is not None:
                ds = [parse_day(r[i_ts]) for r in c3p[0]["rows"] if len(r) > i_ts]
                ds = [d for d in ds if d]
                last_call = max(ds).isoformat() if ds else None
        incoming_all = {wk.isoformat(): n for (wk, k), n in e3.items()}

        reps_out[tag] = {
            "name": rname, "owner_id": rid,
            "periods": rolls,
            "last_working_day": None,
            "weeks": weeks,
            "cadence_summary": cad_summary,
            "cadence_rows": cad_rows,
            "callbacks": cb_out,
            "new_builder_names_window": sorted(names[c] for c in (new_first or {}) if new_first[c] >= monday(today)),
            "last_call_logged": last_call,
            "incoming_emails_all_companies_by_week": incoming_all,
            "last_14_days": connect_window(raw, tag, today),
            "meeting_outcomes_seen": meet_outcomes,
            "b_set": {"pre_window_companies": len(pre_ids), "window_companies": len(win_first),
                      "pre_complete": pre_complete, "window_complete": win_complete,
                      "pre_sets_short_but_verified_directly": verified_call_gap},
            "query_files": sorted(os.path.basename(p["path"]) for qid in ("E1", "E2", "E3", "C1", "C2", "C3", "M1", "B1", "B2", "B3", "B4", "B5", "K1", "K2", "CB1") for p in find(raw, qid, tag)),
        }
        # last working day roll-up
        lwd = today - timedelta(days=1)
        while not is_workday(lwd):
            lwd -= timedelta(days=1)
        reps_out[tag]["last_working_day"] = {"date": lwd.isoformat(), **{k: v for k, v in roll(lwd, lwd).items() if k in ("emails_sent", "calls_outbound", "meetings", "touches")}}

    # ---- cross-checks
    def by_owner(qid):
        return {owner_id(r[0]): r[1] for p in find(raw, qid) for r in p["rows"] if len(r) >= 2}
    xc = {}
    x1, x2, x3, x4, x5, x6 = (by_owner(q) for q in ("X1", "X2", "X3", "X4", "X5", "X6"))
    x7 = []
    for p in find(raw, "X7"):
        for r in p["rows"]:
            if len(r) >= 2:
                x7.append({"company": r[0], "owner": r[1], "engaged_date": r[2] if len(r) > 2 else "", "last_logged": r[3] if len(r) > 3 else ""})
    for tag, (rname, rid) in REPS.items():
        xc[tag] = {
            "owner": rname,
            "outreach_date_set_total": to_int(x2.get(rid, 0)),
            "outreach_date_set_nothing_logged": to_int(x1.get(rid, 0)),
            "latest_outreach_attempted_date": x3.get(rid),
            "engaged_total_now": engaged_now.get(rid, 0),
            "engaged_no_outreach_date": to_int(x4.get(rid, 0)),
            "engaged_no_engaged_date": to_int(x5.get(rid, 0)),
            "engaged_nothing_logged": to_int(x6.get(rid, 0)),
            "engaged_no_outreach_date_names": [x["company"] for x in x7 if x["owner"] == rname],
        }

    # ---- previous run
    prev = None
    earlier = sorted(d for d in os.listdir(os.path.join(ROOT, "runs")) if re.match(r"^\d{4}-\d{2}-\d{2}$", d) and d < a.date
                     and os.path.exists(os.path.join(ROOT, "runs", d, "scoreboard-data.json")))
    if earlier:
        prev = earlier[-1]

    queries = {}
    for pth in sorted(glob.glob(os.path.join(raw, "*.tsv"))):
        m = re.match(r"^([A-Z]\d+)([a-z]*)(?:_(\w+))?\.tsv$", os.path.basename(pth))
        if not m:
            continue
        q = read_tsv(pth)["query"]
        key = m.group(1) + m.group(2)
        if m.group(3):
            key += f" ({REPS[m.group(3)][0] if m.group(3) in REPS else m.group(3)})"
        queries[key] = q
    # ordered: global first, then per rep
    notes = {}
    if os.path.exists(out_path):
        try:
            with open(out_path, encoding="utf-8") as f:
                notes = json.load(f).get("notes", {})
        except Exception:
            notes = {}

    split = split_test(ROOT, raw, today, a.arms_glob)
    if split is None:
        gaps.append("split test: no allocated builders yet (no cadence-arms.csv, or every row is still a proposed deal), so no arm is scored")
    data = {
        "notes": notes, "queries": queries,
        "run_date": a.date, "generated_at": datetime.now(ET).isoformat(timespec="seconds"),
        "previous_run": prev, "timezone_note": "Row-level timestamps are UTC and converted to US Eastern; aggregated HubSpot day buckets use the portal's own day.",
        "periods": {k: [v[0].isoformat(), v[1].isoformat()] for k, v in P.items()},
        "week_window_start": wstart.isoformat(), "cadence_window_start": cstart.isoformat(),
        "targets": TARGETS,
        "holiday_yesterday": HOLIDAYS.get(P["yesterday"][0]),
        "headline": {
            "capital_review_this_month": cr_by_month.get(this_m), "capital_review_last_month": cr_by_month.get(last_m),
            "capital_review_by_month": cr_by_month, "months_with_zero_capital_review": zero_months,
            "deals_this_month": [{k: v for k, v in d.items() if not k.startswith("_")} for d in cr_list],
            "deals_dated_first_of_month": cr_first_of_month,
            "submissions_this_month": sub_by_month.get(this_m), "submissions_last_month": sub_by_month.get(last_m),
            "deals_loi_this_month": loi_by_month.get(this_m) if loi_by_month is not None else None,
            "deals_loi_last_month": loi_by_month.get(last_m) if loi_by_month is not None else None,
            "deals_loi_by_month": loi_by_month, "deals_loi_by_rep_this_month": loi_by_rep if d8 else None,
            "deals_loi_this_month_rows": loi_this if d8 else None,
            "submissions_by_month": sub_by_month,
        },
        "engaged_to_submissions": {
            "submissions_this_month_deals": sub_list,
            "from_builders_ever_engaged": sum(1 for d in sub_list if d["ever_engaged"]),
            "submissions_total": len(sub_list),
            "engaged_now_total": engaged_now_total, "engaged_now_by_owner": engaged_now_names,
        },
        "split_test": split,
        "reps": reps_out, "cross_checks": xc, "cross_check_names": x7,
        "gaps": gaps, "query_refs": qrefs,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print(f"wrote {out_path}; reps={list(reps_out)}; gaps={len(gaps)}")
    for g in gaps:
        print("GAP:", g)


if __name__ == "__main__":
    sys.exit(main())
