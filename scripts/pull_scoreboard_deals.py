#!/usr/bin/env python3 -I
"""The Scoreboard's deal list and deal funnel, pulled from HubSpot (Scoreboard build 3, 2026-12-14: the outside panel
asked for size, days in stage, a stuck flag and HOLD or Lost reasons on every named deal, and stage-to-stage conversion
with median days). Read-only; the HubSpot connector runs the queries through scripts/pull_queue.py, never by hand.

  1. python3 -I scripts/pull_scoreboard_deals.py --plan --date <today>     writes raw/scoreboard-deals/plan.json
  2. the pull queue runs "open" and "submitted" with query_crm_data and harvests open.jsonl and submitted.jsonl
  3. python3 -I scripts/pull_scoreboard_deals.py --build --date <today>    writes runs/<today>/scoreboard-deals.json

"open" = every Builder Deal Pipeline deal that is not closed (HOLD included). "submitted" = every deal that entered
New Submission since SINCE: the cohort the stage-to-stage rates and median days are read from (same deals at every step).
Every number is HubSpot's; a blank property stays None and the page says "not on record". Stdlib only."""
import argparse, datetime as dt, json, os, re, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
PIPE = "791216433"
SINCE = "2026-01-01"
LATE_STAGE_DAYS = 45   # a deal past Capital Review this long in one stage is flagged (draft threshold, 2026-12-14; Ryan to confirm)
STAGES = {"1158225588": "New Submission", "1322133851": "Capital Review", "1158225589": "LOI Issued",
          "1158225591": "Document Gathering", "1158225592": "Underwriting", "1319909426": "Clear to Close",
          "1319909427": "Funded - Active", "1158225593": "Funded - Closed", "1158225664": "Lost/Dead", "1387982883": "HOLD"}
SUB, CR, LOI, LOST, HOLD = "1158225588", "1322133851", "1158225589", "1158225664", "1387982883"
PRE_FUND = (SUB, CR, LOI, "1158225591", "1158225592", "1319909426")      # open and not yet funded
COLS = ("hs_object_id, dealname, dealstage, hubspot_owner_id, amount, requested_loan_amount, number_of_units, number_of_lots, "
        "hs_next_step, closedate, closed_lost_reason_dropdown, closed_lost_reason, former_deal_stage, hs_v2_date_entered_current_stage, "
        f"createdate, hs_v2_date_entered_{SUB}, hs_v2_date_entered_{CR}, hs_v2_date_entered_{LOI}, hs_v2_date_entered_{LOST}")
# HubSpot has no stage-entered date for HOLD (checked 2026-12-14): a HOLD deal's date is its entered-current-stage date
QUERIES = {
    "open": f"SELECT {COLS} FROM DEAL WHERE pipeline = '{PIPE}' AND hs_is_closed = 'false' LIMIT 500",
    "submitted": f"SELECT {COLS} FROM DEAL WHERE pipeline = '{PIPE}' AND hs_v2_date_entered_{SUB} >= '{SINCE}' LIMIT 500",
}


def day(v):
    """A HubSpot date as the US Eastern calendar day (CLAUDE.md conventions); ISO text or epoch milliseconds."""
    v = str(v or "").strip()
    if v.isdigit():
        import zoneinfo
        return dt.datetime.fromtimestamp(int(v) / 1000, zoneinfo.ZoneInfo("America/New_York")).date().isoformat()
    if re.match(r"^\d{4}-\d{2}-\d{2}", v):
        return v[:10]
    if v.isdigit():
        return dt.datetime.fromtimestamp(int(v) / 1000, dt.timezone.utc).date().isoformat()
    return None


def num(v):
    try:
        return float(str(v).replace(",", "")) if str(v or "").strip() not in ("", "Unassigned") else None
    except ValueError:
        return None


def text(v):
    v = str(v or "").strip()
    return None if v in ("", "Unassigned") else v


def code(v):
    m = re.search(r"\((\d+)\)\s*$", str(v or ""))
    return m.group(1) if m else (str(v).strip() if str(v or "").strip().isdigit() else None)


def rows(path):
    """The harvested records (one JSON record per line) -> dicts keyed by the internal property name."""
    import html
    out = []
    for l in open(path, encoding="utf-8").read().split("\n"):
        if l.strip():
            c = json.loads(l)
            out.append({k: html.unescape(v) if isinstance(v, str) else v for k, v in c.get("properties", c).items()})
    return out


def deal(r):
    return {"deal_id": r.get("hs_object_id"), "deal": (r.get("dealname") or "").strip(), "stage_id": code(r.get("dealstage")),
            "stage": STAGES.get(code(r.get("dealstage")) or "", text(r.get("dealstage"))), "owner_id": code(r.get("hubspot_owner_id")),
            "amount": num(r.get("amount")), "requested_loan_amount": num(r.get("requested_loan_amount")),
            "units": num(r.get("number_of_units")), "lots": num(r.get("number_of_lots")), "next_step": text(r.get("hs_next_step")), "close_date": day(r.get("closedate")),
            "lost_reason": text(r.get("closed_lost_reason_dropdown")), "lost_note": text(r.get("closed_lost_reason")),
            "former_stage": STAGES.get(code(r.get("former_deal_stage")) or "", text(r.get("former_deal_stage"))),
            "entered_stage": day(r.get("hs_v2_date_entered_current_stage")), "created": day(r.get("createdate")),
            "submitted": day(r.get(f"hs_v2_date_entered_{SUB}")), "capital_review": day(r.get(f"hs_v2_date_entered_{CR}")),
            "loi": day(r.get(f"hs_v2_date_entered_{LOI}")), "lost": day(r.get(f"hs_v2_date_entered_{LOST}")),
            "hold": day(r.get("hs_v2_date_entered_current_stage")) if code(r.get("dealstage")) == HOLD else None}


def days(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days if a and b else None


def med(xs):
    xs = [x for x in xs if x is not None and x >= 0]
    return round(statistics.median(xs)) if xs else None


def funnel_of(ds):
    """Counts, rates' numerators and median days for one group of deals; the same deals at every step."""
    cr = [d for d in ds if d["capital_review"]]
    loi = [d for d in ds if d["loi"]]
    return {"submitted": len(ds), "capital_review": len(cr), "loi": len(loi),
            "loi_without_capital_review_date": sum(1 for d in loi if not d["capital_review"]),
            "lost": sum(1 for d in ds if d["stage_id"] == LOST), "hold": sum(1 for d in ds if d["stage_id"] == HOLD),
            "lost_with_reason": sum(1 for d in ds if d["stage_id"] == LOST and (d["lost_reason"] or d["lost_note"])),
            "still_new_submission": sum(1 for d in ds if d["stage_id"] == SUB),
            "median_days_sub_to_cr": med([days(d["submitted"], d["capital_review"]) for d in cr]),
            "median_days_cr_to_loi": med([days(d["capital_review"], d["loi"]) for d in loi if d["capital_review"]]),
            "median_days_sub_to_loi": med([days(d["submitted"], d["loi"]) for d in loi])}


def funnel(cohort, today):
    out = {"since": SINCE, "all": funnel_of(cohort), "by_owner": {}}
    for o in sorted({d["owner_id"] for d in cohort if d["owner_id"]}):
        out["by_owner"][o] = funnel_of([d for d in cohort if d["owner_id"] == o])
    return out


def stage_medians(cohort):
    """Median days a deal of the cohort spent in New Submission and in Capital Review before it moved on (to anything)."""
    sub = [days(d["submitted"], d["capital_review"] or d["lost"] or d["hold"]) for d in cohort if d["capital_review"] or d["lost"] or d["hold"]]
    cr = [days(d["capital_review"], d["loi"] or d["lost"] or d["hold"]) for d in cohort if d["capital_review"] and (d["loi"] or d["lost"] or d["hold"])]
    return {"New Submission": med(sub), "Capital Review": med(cr)}


def build(raw, today):
    op, sb = [deal(r) for r in rows(os.path.join(raw, "open.jsonl"))], [deal(r) for r in rows(os.path.join(raw, "submitted.jsonl"))]
    uniq = lambda ds: list({d["deal_id"]: d for d in ds}.values())
    op, sb = uniq(op), uniq(sb)
    sm = stage_medians(sb)
    for d in op:
        d["days_in_stage"] = days(d["entered_stage"], today.isoformat())
        m = sm.get(d["stage"])
        # stuck: in its stage more than twice the median time 2026 deals spent there (New Submission and Capital Review only)
        d["stuck"] = bool(m and d["days_in_stage"] is not None and d["days_in_stage"] > 2 * max(m, 7))
        d["stuck_over"] = 2 * max(m, 7) if m else None
        if d["stage"] not in sm and d["days_in_stage"] is not None and d["days_in_stage"] > LATE_STAGE_DAYS:
            d["stuck"], d["stuck_over"] = True, LATE_STAGE_DAYS
    for d in sb:
        d["days_in_stage"] = days(d["entered_stage"], today.isoformat())
    return {"date": today.isoformat(), "pipeline": PIPE, "open": sorted(op, key=lambda d: (d["owner_id"] or "", -(d["days_in_stage"] or 0))),
            "cohort": sb, "funnel": funnel(sb, today), "stage_median_days": sm, "late_stage_days": LATE_STAGE_DAYS,
            "counts": {"open": len(op), "submitted_cohort": len(sb)}, "truncated": len(op) >= 500 or len(sb) >= 500}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    raw = os.path.join(ROOT, "runs", a.date, "raw", "scoreboard-deals")
    os.makedirs(raw, exist_ok=True)
    if a.plan:
        json.dump({"date": a.date, "queries": QUERIES}, open(os.path.join(raw, "plan.json"), "w"), indent=1)
        for k, q in QUERIES.items():
            print(f"[{k}] harvested to", os.path.relpath(os.path.join(raw, k + ".jsonl"), ROOT)); print(q)
        return 0
    if not all(os.path.exists(os.path.join(raw, k + ".jsonl")) for k in QUERIES):
        print("NOT PULLED TODAY: Scoreboard deals (open.jsonl or submitted.jsonl missing); nothing written", file=sys.stderr)
        return 1
    out = build(raw, dt.date.fromisoformat(a.date))
    sc = os.path.join(raw, "_pulled.json")
    stamp = json.load(open(sc, encoding="utf-8")) if os.path.exists(sc) else {}
    out["pulled_at"] = max(stamp.values()) if stamp else None
    json.dump(out, open(os.path.join(ROOT, "runs", a.date, "scoreboard-deals.json"), "w", encoding="utf-8"), indent=1)
    print(f"Scoreboard deals: {out['counts']['open']} open, {out['counts']['submitted_cohort']} submitted since {SINCE}; runs/{a.date}/scoreboard-deals.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
