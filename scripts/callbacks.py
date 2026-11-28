"""Callbacks (Ryan, 2026-11-28): shared helpers for the Call List and the Scoreboard. Stdlib only.

A callback is a NEXT TOUCH DUE, never a rank change. The two HubSpot company property names live in
rules/prioritization.json -> hubspot.properties (assumed callback_date / call_outcome until Ron confirms);
change them there and nowhere else. Import with sys.path.insert (scripts run under python3 -I).
"""
import csv, json, os
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RULES = os.path.join(ROOT, "rules", "prioritization.json")
FALLBACK = "Callbacks due: not on record (property not created yet)"


def config(rules_path=DEFAULT_RULES):
    """-> (callback_date_prop, call_outcome_prop, cfg dict)."""
    hs = json.load(open(rules_path, encoding="utf-8"))["hubspot"]
    pr = hs.get("properties", {})
    cfg = {"coming_up_business_days": 5, "missed_after_business_days": 2, "query_lookahead_calendar_days": 7}
    cfg.update(hs.get("callbacks", {}))
    return pr.get("callback_date", "callback_date"), pr.get("call_outcome", "call_outcome"), cfg


def query(today, rules_path=DEFAULT_RULES):
    """The one Call List query (documented in reference/hubspot.md)."""
    cd, co, cfg = config(rules_path)
    lim = (today + timedelta(days=cfg["query_lookahead_calendar_days"])).isoformat()
    return (f"SELECT hs_object_id, name, hubspot_owner_id, {cd}, {co} FROM COMPANY "
            f"WHERE {cd} <= '{lim}' AND {cd} IS NOT NULL")


def workday(d, holidays=()):
    return d.weekday() < 5 and d not in holidays


def add_business_days(d, n, holidays=()):
    while n > 0:
        d += timedelta(days=1)
        if workday(d, holidays):
            n -= 1
    return d


def business_days_after(a, b, holidays=()):
    """Working days in (a, b]; 0 when b <= a."""
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        n += workday(d, holidays)
    return n


def parse_day(s):
    s = (s or "").strip()[:10]
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def read_pull(path, rules_path=DEFAULT_RULES):
    """Read the saved callbacks pull (CSV with the SQL's columns). -> list of dicts
    (id, name, owner, callback_date (date), outcome), or None when the pull is absent or the property column
    is missing (property not created yet)."""
    if not os.path.exists(path):
        return None
    cd, co, _ = config(rules_path)
    lines = [l for l in open(path, newline="", encoding="utf-8") if not l.startswith("#")]
    if not lines:
        return None
    rd = csv.DictReader(lines)
    if cd not in (rd.fieldnames or []):
        return None
    out = []
    for r in rd:
        d = parse_day(r.get(cd))
        if d:
            out.append({"id": (r.get("hs_object_id") or "").strip(), "name": r.get("name", ""), "owner": (r.get("hubspot_owner_id") or "").strip(),
                        "callback_date": d, "outcome": (r.get(co) or "").strip()})
    return out


def classify(rows, today, rules_path=DEFAULT_RULES, holidays=()):
    """Rows due today or overdue, plus 'coming up' inside the next N business days; others dropped.
    Adds status ('overdue' | 'due today' | 'coming up') and days_overdue (calendar days)."""
    _, _, cfg = config(rules_path)
    horizon = add_business_days(today, cfg["coming_up_business_days"], holidays)
    out = []
    for r in rows:
        d = r["callback_date"]
        if d < today:
            st = "overdue"
        elif d == today:
            st = "due today"
        elif d <= horizon:
            st = "coming up"
        else:
            continue
        out.append(dict(r, status=st, days_overdue=max(0, (today - d).days)))
    out.sort(key=lambda r: (r["callback_date"], r["name"]))
    return out
