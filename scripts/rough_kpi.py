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
    """Ryan, 2026-12-08: six circles per Rough builder, one per Loop day ("only 6 circles, bc the first day is both a call
    and an email"): Day 1 (call + Email 1), Day 3 CEO reply, Day 5 call, Day 6 Email 2, Day 8 call, Day 10 Email 3.
    g = done on pace, r = missed or done late, y = Day 1 with an email but no call logged, o = not yet actioned (all
    empty = not started). Each carries its hover text: the action and its date (ISO; the page formats them)."""
    # Day 3: Ryan sends the CEO reply in the MVP; the rep is responsible for it going out, so it counts like any step
    names = ["call", "Email 1", "CEO reply (Ryan sends)", "follow-up call", "Email 2", "follow-up call", "Email 3"]
    plays = (slot.get("plays") or [])[:7]
    if slot.get("arm") == "control":
        n = int(slot.get("touches") or 0)
        return [["g" if i < n else "o", f"Attempt {i + 1} logged" if i < n else f"Attempt {i + 1}: your own cadence"] for i in range(6)]
    if len(plays) < 2:
        return []

    def one(p):
        act = f"Day {p.get('day')} {names[p['step'] - 1] if 0 < p.get('step', 0) <= 7 else p.get('kind')}"
        if p.get("done"):
            return ["r", f"{act}: done late {p['done']} (due {p.get('due')})"] if p.get("status") == "done late" else ["g", f"{act}: done {p['done']}"]
        if p.get("status") == "overdue":
            if p.get("step") == 3:   # Ryan's step (Ryan, 2026-12-09): the red names its owner
                return ["r", f"{act}: no CEO reply from Ryan logged (due {p.get('due')})"]
            return ["r", f"{act}: missed (due {p.get('due')})"]
        if p.get("status") == "not started":
            return ["o", f"{act}: not started"]
        return ["o", f"{act}: due {p.get('due')}"]

    c, m = plays[0], plays[1]                     # Day 1: the call and Email 1 share one circle
    if c.get("status") == "not started":
        d1 = ["o", "Day 1 call + Email 1: not started"]
    elif c.get("status") == "email only":
        d1 = ["y", f"Day 1: Email 1 sent {m.get('done') or slot.get('loop_started') or ''} · no call logged"]
    elif c.get("done") and m.get("done"):
        d1 = ["g" if "late" not in (c.get("status", "") + m.get("status", "")) else "r", f"Day 1: call {c['done']} + Email 1 {m['done']}"]
    elif c.get("done"):
        d1 = ["r" if m.get("status") == "overdue" else "o", f"Day 1: call {c['done']} · Email 1 " + ("missed" if m.get("status") == "overdue" else f"due {m.get('due')}")]
    else:
        d1 = one(c)
    return [d1] + [one(p) for p in plays[2:]]


def loop_status(slot, today):
    """Where a Rough builder stands in its loop today: group (overdue, today, notstarted, later), days late, next play."""
    plays = slot.get("plays") or []
    touches = int(slot.get("touches") or 0)
    base = {"touches": touches, "calls": int(slot.get("calls") or 0), "emails": int(slot.get("emails") or 0),
            "last_touch": slot.get("last_touch") or "", "arm": slot.get("arm") or "", "day": slot.get("day"),
            # Ryan, 2026-12-08: show when a started loop has no logged call (an email filled Day 1)
            "no_call": slot.get("arm") == "loop" and touches > 0 and int(slot.get("calls") or 0) == 0,
            "dots": loop_dots(slot)}
    if slot.get("arm") == "control":
        nxt = next((p for p in plays if (_d(p["due"]) or today) >= today), None)
        return dict(base, group="notstarted" if touches == 0 else "later", days_late=0,
                    next_label="Your own cadence", next_due=nxt["due"] if nxt else "")
    if touches == 0 or any(p.get("status") == "not started" for p in plays):   # Day 1 starts at the first attempt (Ryan, 2026-12-08)
        return dict(base, group="notstarted", days_late=0, next_label="Day 1 call · starts with your first attempt", next_due="")
    over = [p for p in plays if p.get("status") == "overdue"]
    if over:
        p = over[0]
        return dict(base, group="overdue", days_late=max(int(x.get("days_late") or 0) for x in over),
                    next_label=p.get("label") or "", next_due=p["due"])
    nxt = next((p for p in plays if p.get("status") in ("due", "upcoming")), None)
    if nxt and (nxt.get("status") == "due" or _d(nxt["due"]) == today):
        return dict(base, group="today", days_late=0, next_label=nxt.get("label") or "", next_due=nxt["due"])
    return dict(base, group="notstarted" if touches == 0 else "later", days_late=0,
                next_label=(nxt or {}).get("label") or "", next_due=(nxt or {}).get("due") or "")


def call_order(cards, today_status, rank_of):
    """Sort key for a Rough card: group, then most days late, then rank."""
    st = today_status
    return (GROUPS.index(st.get("group", "later")), -int(st.get("days_late") or 0), rank_of)


def engaged_this_week(state, tag, day):
    """Rough builders whose engagement (HubSpot Engaged date, a reply, a connected call or a meeting) fell in the Mon-Sun
    week of `day`, while they were in the Rough. Builders that were Engaged or later before they entered do not count."""
    mon, sun = week_of(day)
    out = []
    for x in (state.get("reps", {}).get(tag, {}) or {}).get("exited", []):
        if not str(x.get("reason", "")).startswith("engaged"):
            continue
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
            "last_connection": last_connection(h)})
    for t in out:
        # engaged this week first, so they show in the first 6 (UX Lead, 2026-12-04); then oldest last attempt, then rank
        out[t].sort(key=lambda r: (0 if r["new_tag"] else 1, r["last_attempt"] or "0000", r["rank"]))
    return out


def summary(state, tag, day):
    rep = (state.get("reps", {}) or {}).get(tag, {}) or {}
    return {"cap": int(rep.get("allowed") or 15), "engaged": engaged_this_week(state, tag, day),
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
