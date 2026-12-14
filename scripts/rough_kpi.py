#!/usr/bin/env python3 -I
"""One home for the Rough's call order, its summary, the weekly engaged count and My Projects (Ryan, 2026-12-04).

    python3 -I scripts/rough_kpi.py --date 2026-12-04      # prints each rep's summary and My Projects

Ryan, 2026-12-04: "the left side list of builders should be a "who to call next" as a function of the status of the
loop and the lifecycle stage"; "If a builder starts in the rough, and then is engaged in a given week, that weekly count
is what we're going to highlight from a KPI standpoint"; "a summary of "The Rough" - showing how many total builders,
the builder stages, how many outreach attempts have been made, date since last outreach"; "My Projects" = "the group of
builders who we have engaged with and also have a live project".
Used by make_callsheets_from_picks.py (Call Sheets) and scoreboard_page.py (Scoreboard), so both show the same numbers.

Reads runs/<d>/rough-state.json, master-ranking.csv, builder-history.csv and raw/my-projects/{companies,deals}.csv
(HubSpot read-only pull: the reps' companies at Engaged, Pipeline or Customer, and their deals). Stdlib only.
"""
import argparse, csv, json, os, re, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402  F.bkey: the one builder join key (registry)
GROUPS = ["overdue", "today", "notstarted", "later"]   # the order a rep calls in (Ryan: "most overdue first")
GROUP_LABEL = {"overdue": "Overdue", "today": "Due today", "notstarted": "Not started", "later": "Later"}
LIFE = {"salesqualifiedlead": "Engaged", "opportunity": "Pipeline", "customer": "Customer"}
STAGE = {"1158225588": "Project submission", "1322133851": "Capital Review", "1158225589": "Deal (LOI issued)",
         "1158225591": "Document gathering", "1158225592": "Underwriting", "1319909426": "Clear to close",
         "1319909427": "Funded, active", "1158225593": "Funded, closed", "1158225664": "Lost/Dead", "1387982883": "HOLD"}
CLOSED = {"1158225593", "1158225664"}
import team as T  # noqa: E402  rules/team.json: the reps in one place
REP_OWNER = T.field("owner_id", "page")
CONNECTED = {"Connected", "Verified Contact", "Left live message"}


def _d(s):
    try:
        return date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def week_of(day):
    mon = day - timedelta(days=day.weekday())
    return mon, mon + timedelta(days=6)


def loop_dots(slot):
    """The circles scripts/loop.py derived for this builder (Ryan, 2026-12-10: one definition, one function, readers
    only). [state, hover]: g done on pace, r missed or late, y Day 1 half done (call or Email 1 still to log), o not yet, x not live."""
    return slot.get("circles") or []


def loop_status(slot, today):
    """Where a Rough builder stands in its loop today, read from loop.py's summary: group (overdue, today, notstarted,
    later), days late, next step."""
    touches = int(slot.get("touches") or 0)
    sm = slot.get("loop_summary") or {"group": "notstarted" if touches == 0 else "later", "days_late": 0, "next_label": "", "next_due": ""}
    return {"touches": touches, "calls": int(slot.get("calls") or 0), "emails": int(slot.get("emails") or 0),
            "last_touch": slot.get("last_touch") or "", "arm": slot.get("arm") or "", "day": slot.get("day"),
            # Ryan, 2026-12-08: show when a started loop has no logged call (an email filled Day 1)
            "no_call": slot.get("arm") == "loop" and touches > 0 and int(slot.get("calls") or 0) == 0,
            "dots": loop_dots(slot), "group": sm["group"], "days_late": sm["days_late"],
            "next_label": sm["next_label"], "next_due": sm["next_due"],
            "steps_done": sm.get("steps_done"), "live_steps": sm.get("live_steps")}


def call_order(cards, today_status, rank_of):
    """Sort key for a Rough card: group, then most days late, then rank."""
    st = today_status
    return (GROUPS.index(st.get("group", "later")), -int(st.get("days_late") or 0), rank_of)


def engaged_this_week(state, tag, day, effort_only=False):
    """Rough builders whose engagement (HubSpot Engaged date, a reply, a connected call or a meeting) fell in the Mon-Sun
    week of `day`, while they were in the Rough. Builders that were Engaged or later before they entered do not count."""
    mon, sun = week_of(day)
    out = []
    for x in (state.get("reps", {}).get(tag, {}) or {}).get("exited", []):
        if not str(x.get("reason", "")).startswith("engaged"):
            continue
        if effort_only and "HubSpot lifecycle" in str(x.get("reason", "")):
            continue      # Ryan, 2026-12-14: the weekly goal counts only a real response until Ron fixes the workflow (OI-04)
        ev = _d(x.get("event_date"))
        if ev and mon <= ev <= sun and (not _d(x.get("entered")) or ev >= _d(x.get("entered"))):
            out.append({"builder": x.get("builder", ""), "date": ev.isoformat(), "company_id": x.get("company_id") or ""})
    return sorted(out, key=lambda r: r["date"])


def master(run):
    p = os.path.join(run, "master-ranking.csv")
    rows = [r for r in csv.DictReader(open(p, encoding="utf-8"))] if os.path.exists(p) else []
    by_id, by_name, by_key = {}, {}, {}
    for r in rows:
        if r.get("group", "").startswith("land"):
            continue   # land with no plan or plat is not a live project
        for c in re.split(r"[;\s]+", r.get("hubspot_company_id") or ""):
            if c.isdigit():
                by_id.setdefault(c, r)
        by_name.setdefault(F.bkey(r["builder"]), r)
        by_key.setdefault(r.get("key") or "", r)
    return by_id, by_name, by_key


def rank_of(slot_or_name, by_name, by_key):
    if isinstance(slot_or_name, dict):
        r = by_key.get(slot_or_name.get("key") or "") or by_name.get(F.bkey(slot_or_name.get("builder")))
    else:
        r = by_name.get(F.bkey(slot_or_name))
    try:
        return int((r or {}).get("master_rank") or 9999)
    except ValueError:
        return 9999


def _hist(run):
    p = os.path.join(run, "builder-history.csv")
    out = {}
    if os.path.exists(p):
        for h in csv.DictReader(open(p, encoding="utf-8")):
            out.setdefault(h.get("company_id") or "", []).append(h)
            out.setdefault("name:" + F.bkey(h.get("builder")), []).append(h)
    return out


def last_connection(hist):
    """Latest reply, connected call or meeting: what "Engaged" rests on."""
    best = None
    for h in hist or []:
        k = None
        if h.get("kind") == "email" and h.get("direction") == "in":
            k = "reply"
        elif h.get("kind") == "call" and h.get("outcome") in CONNECTED:
            k = "connected call"
        elif h.get("kind") == "meeting":
            k = "meeting"
        if k and (not best or (h.get("date") or "") > best["date"]):
            best = {"date": (h.get("date") or "")[:10], "kind": k}
    return best



def active_fields(m):
    """Ryan, 2026-12-11 ("group and prioritize the projects ... call that group 'Active Projects'"): from the master row,
    whether the lead project qualifies (in its call window, 5+ lots, not already building) and how many other qualifying
    projects are on record. The app applies the rep's Quick check on top (Not theirs, Already built, Self-funded, Yes lined up)."""
    if not m:
        return {"active_lead": False, "active_other": 0}
    try:
        lots = int(float(m.get("lots") or 0))
    except ValueError:
        lots = 0
    lead = m.get("group") == "in window" and "building" not in (m.get("status") or "") and lots >= 5
    other = len([x for x in (m.get("other_projects") or "").split(" | ") if x.strip()])
    return {"active_lead": lead, "active_other": other}

def my_projects(run, day):
    """Per rep: builders the rep owns at Engaged, Pipeline or Customer that have a live project on the master ranking."""
    raw = os.path.join(run, "raw", "my-projects")
    cp, dp = os.path.join(raw, "companies.csv"), os.path.join(raw, "deals.csv")
    if not os.path.exists(cp):
        return None
    by_id, by_name, _k = master(run)
    deals = {}
    if os.path.exists(dp):
        for d in csv.DictReader(open(dp, encoding="utf-8")):
            deals.setdefault(d["company_id"], []).append(d)
    hist = _hist(run)
    EFF = F.efforts(day.isoformat())
    mon, sun = week_of(day)
    out = {t: [] for t in REP_OWNER}
    for c in csv.DictReader(open(cp, encoding="utf-8")):
        tag = next((t for t, o in REP_OWNER.items() if o == c.get("owner_id")), None)
        if not tag or c.get("lifecyclestage") not in LIFE:
            continue
        m = by_id.get(c["company_id"]) or (by_name.get(F.bkey(c.get("sheet_builder"))) if c.get("sheet_builder") else None)
        if not m:
            continue
        ds = deals.get(c["company_id"], [])
        # Ryan, 2026-12-09: "Engaged should only be when the prospect has made an effort, a voicemail does not count".
        # HubSpot "Engaged" with no deal and no effort (reply, inbound or connected call, meeting) inside 9 months is not
        # an engaged builder: it stays out of My Engaged Builders (Ron resets HubSpot).
        if c.get("lifecyclestage") == "salesqualifiedlead" and not ds:
            _since = (day - timedelta(days=273)).isoformat()
            if not [x for x in EFF.get(F.bkey(m["builder"], c["company_id"]), []) if x >= _since]:
                continue
        open_ = sorted([d for d in ds if d["dealstage"] not in CLOSED], key=lambda d: d.get("createdate") or "", reverse=True)
        pick = open_[0] if open_ else (sorted(ds, key=lambda d: d.get("createdate") or "", reverse=True) or [None])[0]
        ent = _d(pick.get("entered_current_stage")) if pick else None
        la = max([x for x in (c.get("last_call"), c.get("last_email")) if x] or [""])
        ed = _d(c.get("engaged_date"))
        h = hist.get(c["company_id"]) or hist.get("name:" + F.bkey(m["builder"])) or []
        out[tag].append({
            "company_id": c["company_id"], "builder": m["builder"], "hs_name": c.get("name", ""),
            "project": m.get("lead_project", ""), "lots": m.get("lots", ""), "project_stage": m.get("status", ""),
            "rank": int(m.get("master_rank") or 9999), "stage": LIFE[c["lifecyclestage"]],
            "engaged_date": ed.isoformat() if ed else "", "new_tag": f"Engaged {ed.strftime('%b')} {ed.day}" if ed and mon <= ed <= sun else "",
            "deal": pick["dealname"] if pick else "", "deal_stage": STAGE.get(pick["dealstage"], pick["dealstage"]) if pick else "",
            "deal_open": bool(open_), "deal_days": (day - ent).days if ent and open_ else None,   # days only for an open deal
            "deals_total": len(ds), "last_attempt": la, "snap": {"call": c.get("last_call") or "", "email": c.get("last_email") or ""},
            "last_connection": last_connection(h), **active_fields(m)})
    # Ryan, 2026-12-11 ("Sangster and Level Up builders both disappeared from Bens Call Sheet"): a builder that left the
    # rep's Rough for an engagement stays in My Engaged Builders even before HubSpot shows the rep as owner (Sangster had
    # no owner) or Engaged. Inside 30 days of leaving; flagged so the owner gap goes on Ron's list.
    try:
        _rs = json.load(open(os.path.join(run, "rough-state.json"), encoding="utf-8"))
    except (OSError, ValueError):
        _rs = {}
    for t in out:
        have = {r["company_id"] for r in out[t]} | {F.bkey(r["builder"]) for r in out[t]}
        for x in ((_rs.get("reps") or {}).get(t) or {}).get("exited", []):
            lo = _d(x.get("left_on"))
            if not lo or "engaged" not in (x.get("reason") or "") or (day - lo).days > 30:
                continue
            if str(x.get("company_id") or "") in have or F.bkey(x.get("builder", "")) in have:
                continue
            m = by_id.get(str(x.get("company_id") or "")) or by_name.get(F.bkey(x.get("builder", ""))) or {}
            ed = _d(x.get("event_date"))
            out[t].append({
                "company_id": str(x.get("company_id") or ""), "builder": m.get("builder") or x["builder"], "hs_name": "",
                "project": x.get("project") or m.get("lead_project", ""), "lots": m.get("lots", ""), "project_stage": m.get("status", ""),
                "rank": int(m.get("master_rank") or 9999), "stage": "Engaged",
                "engaged_date": ed.isoformat() if ed else "", "new_tag": f"Engaged {ed.strftime('%b')} {ed.day}" if ed and mon <= ed <= sun else "",
                "deal": "", "deal_stage": "", "deal_open": False, "deal_days": None, "deals_total": 0,
                "last_attempt": x.get("event_date") or "", "snap": {}, "last_connection": None,
                "owner_gap": "HubSpot does not show this rep as owner at Engaged yet (from the Rough's engagement)", **active_fields(m)})
            have |= {str(x.get("company_id") or ""), F.bkey(x["builder"])}
    for t in out:
        # engaged this week first, so they show in the first 6 (UX Lead, 2026-12-04); then oldest last attempt, then rank
        out[t].sort(key=lambda r: (0 if r["new_tag"] else 1, r["last_attempt"] or "0000", r["rank"]))
    return out


def summary(state, tag, day):
    rep = (state.get("reps", {}) or {}).get(tag, {}) or {}
    return {"cap": int(rep.get("allowed") or F.rough_size()), "engaged": engaged_this_week(state, tag, day),
            "week": [x.isoformat() for x in week_of(day)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    day = date.fromisoformat(a.date)
    st = F.rough_state(a.date)   # through facts.py (systems plan step 6)
    if st is None:
        raise SystemExit(f"no Rough view for {a.date}: run rough.py first")
    mp = my_projects(run, day) or {}
    for t in REP_OWNER:
        slots = [s for s in st["reps"][t]["slots"] if s.get("status") == "filled"]
        g = {}
        for s in slots:
            g.setdefault(loop_status(s, day)["group"], []).append(s["builder"])
        sm = summary(st, t, day)
        print(f"{t}: {len(slots)} of {sm['cap']} · " + " · ".join(f"{GROUP_LABEL[k]} {len(g.get(k, []))}" for k in GROUPS)
              + f" · engaged this week {len(sm['engaged'])} ({', '.join(x['builder'] for x in sm['engaged'])})")
        for r in mp.get(t, []):
            print(f"   My Projects: {r['builder']} · {r['stage']} · {r['deal'] or 'No submission yet'} {r['deal_stage']} · last attempt {r['last_attempt'] or '—'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
