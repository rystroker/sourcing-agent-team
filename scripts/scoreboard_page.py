#!/usr/bin/env python3 -I
"""The Scoreboard tab of the Sourcing app (Ryan, 2026-12-04: "two separate tabs"; plan
/root/.claude/plans/iterative-whistling-wilkinson.md). Daily, per rep: how is each rep doing against target.

    python3 -I scripts/scoreboard_page.py --date 2026-12-04

Reads only what the morning run already wrote in runs/<date>/: scoreboard-data.json (HubSpot, with query ids),
scoreboard-engagement.json, time-split.json, rough-state.json, rough-loop-touches.csv, builder-history.csv.
Writes runs/<date>/launch/scoreboard.html. Every number is from HubSpot (ground rule 7); a missing value reads
"not on record", an unapproved target "not approved". Stdlib only, no connector call.
"""
import argparse, csv, datetime as dt, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough_kpi as RK   # noqa: E402
import ui_kit as UI      # noqa: E402  the app's one component set (Ryan, 2026-12-04)
import scoreboard_build as SB   # noqa: E402  connect_window: the 14-day call and email counts, one home

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONNECTED = {"Connected", "Verified Contact", "Left live message"}
import team as T         # noqa: E402  rules/team.json: the reps in one place
REPS = [(r["tag"], r["hubspot_name"], r["first"]) for r in T.reps("page")]   # HubSpot name; shown as "Mike" (see SHOW)
SHOW = {r["hubspot_name"]: r["display_name"] for r in T.reps("page") if r["hubspot_name"] != r["display_name"]}


def jl(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def build(date):
    run = os.path.join(ROOT, "runs", date)
    sb = jl(os.path.join(run, "scoreboard-data.json")) or {}
    eng = jl(os.path.join(run, "scoreboard-engagement.json")) or {}
    ts = jl(os.path.join(run, "time-split.json")) or {}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facts as _RF   # through facts.py (step 6)
    st = _RF.rough_state(os.path.basename(run.rstrip(os.sep))) or {}
    loop = rd(os.path.join(run, "rough-loop-touches.csv"))
    hist = rd(os.path.join(run, "builder-history.csv"))
    today = dt.date.fromisoformat(date)
    wk = (today - dt.timedelta(days=today.weekday())).isoformat()
    hd = sb.get("headline", {})

    def plain(t):
        """UX Lead, 2026-12-04: no query codes or file names in front of a manager."""
        t = re.sub(r"Callbacks cannot be measured:[^.;]*[.;]?", "Callbacks are not tracked yet: HubSpot has no callback date field.", t or "")
        t = re.sub(r"[^.;]*callbacks not on record \(CB1[^)]*\)[^.;]*", "Callbacks are not tracked yet: HubSpot has no callback date field", t)
        t = re.sub(r"\s*\((?:[^()]*\.(?:csv|json|md)[^()]*|[A-Z]{1,3}\d[\w, -]*)\)", "", t)
        t = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: UI.date(m.group(0)), t)
        for hs, dn in SHOW.items():
            t = re.sub(rf"\b{re.escape(hs)}\b", dn, t)
        for _, hs, first in REPS:
            if hs.split()[0] != first:
                t = re.sub(rf"\b{re.escape(hs.split()[0])}\b", first, t)   # one name across the app (UX Lead, 2026-12-04)
        return re.sub(r"\s{2,}", " ", t).strip()
    out = {"date": date, "generated_at": sb.get("generated_at", ""), "periods": sb.get("periods", {}),
           "targets": sb.get("targets", {}), "blocked": plain((sb.get("notes") or {}).get("blocked", "")),
           "flags": list(dict.fromkeys(plain(f) for f in (sb.get("notes") or {}).get("flags", []))), "gaps": list(dict.fromkeys(plain(g) for g in sb.get("gaps", []))),
           "check": (sb.get("notes") or {}).get("check", ""), "query_refs": sb.get("query_refs", {}),
           "headline": {k: hd.get(k) for k in ("capital_review_this_month", "capital_review_last_month", "capital_review_by_month",
                                               "deals_loi_this_month", "deals_loi_last_month", "deals_loi_by_rep_this_month",
                                               "deals_this_month", "deals_loi_this_month_rows", "submissions_this_month",
                                               "submissions_last_month", "submissions_by_month")},
           "split": sb.get("split_test", {}), "reps": {}}
    # Capital Review pull-through, company-wide: Capital Review entries / New Submission entries, last 6 full months
    cr, sub = hd.get("capital_review_by_month") or {}, hd.get("submissions_by_month") or {}
    full = sorted(m for m in cr if m < date[:7])[-6:]
    n_cr, n_sub = sum(cr.get(m) or 0 for m in full), sum(sub.get(m) or 0 for m in full)
    out["pull_through"] = {"months": full, "capital_review": n_cr, "submissions": n_sub,
                           "pct": round(100 * n_cr / n_sub) if n_sub else None}
    months = eng.get("months") or []
    members = {}
    for tag, rep in (st.get("reps") or {}).items():
        for s in rep.get("slots", []):
            if s.get("status") == "filled":
                members[s["builder"]] = tag
    for tag, name, short in REPS:
        r = (sb.get("reps") or {}).get(tag, {})
        ne, em = (eng.get("newly_engaged") or {}).get(name) or [], (eng.get("unique_builders_emailed") or {}).get(name) or []
        rate = []
        for i, m in enumerate(months):
            if m >= date[:7]:
                continue
            a, b = (ne[i] if i < len(ne) else None), (em[i] if i < len(em) else None)
            rate.append({"month": m, "engaged": a, "emailed": b, "pct": round(100 * a / b) if a is not None and b else None})
        rows = [x for x in loop if x["rep"].split()[-1] == name.split()[-1]]   # "Mike Lipman" / "Michael Lipman"
        rough_names = [b for b, t in members.items() if t == tag]
        # one home with the Call Sheets (scripts/rough_kpi.py; Ryan, 2026-12-04): Rough builders engaged this Mon-Sun week
        engaged = [x["builder"] for x in RK.engaged_this_week(st, tag, today)]
        slots = (st.get("reps") or {}).get(tag, {}).get("slots", [])
        entered = {sl["builder"]: (sl.get("entered") or wk) for sl in slots if sl.get("status") == "filled"}
        # touches and Day-1 calls from the HubSpot history pull (builder-history.csv); the loop file missed some
        # (2026-12-04: JR Homes' 12-02 email and connected call were in the history but not in rough-loop-touches.csv)
        hs = {b: [h for h in hist if h["builder"] == b and h["date"] >= min(d, wk) and h["direction"] == "out" and h["kind"] in ("call", "email")]
              for b, d in entered.items()}
        # union with the loop file (HubSpot ARM pulls): a touch either source shows counts
        tkey = next((k for k in (rows[0].keys() if rows else []) if k.startswith("touches_logged_since")), "")
        skey = next((k for k in (rows[0].keys() if rows else []) if k.startswith("steps_due_by")), "")
        loop_touched = {x["builder"] for x in rows if (x.get(tkey) or "none logged") != "none logged"}
        loop_called = {x["builder"] for x in rows if re.search(r"Day 1 call due [^|]*: logged", x.get(skey) or "")}
        called = {b for b, hh in hs.items() if any(h["kind"] == "call" for h in hh)} | (loop_called & set(entered))
        # late from the Rough's own loop status, the same numbers the Call Sheets show (UX Lead, 2026-12-04)
        late = sorted(({"builder": sl["builder"], "project": sl.get("project", ""), "days": ls["days_late"], "arm": sl.get("arm", ""),
                        "next": ls["next_label"]}
                       for sl in slots if sl.get("status") == "filled" for ls in [RK.loop_status(sl, today)] if ls["days_late"] >= 2),
                      key=lambda y: (-y["days"], y["builder"]))
        cad = r.get("cadence_rows") or []
        order = {"touches short": 0, "calls short": 1}
        tsr = ((ts.get("reps") or {}).get(tag) or {})
        out["reps"][tag] = {
            "name": SHOW.get(name, name), "short": short, "periods": r.get("periods", {}), "last_working_day": r.get("last_working_day", {}),
            "last_call_logged": r.get("last_call_logged") or "not on record", "cadence": r.get("cadence_summary", {}),
            "cadence_rows": sorted(cad, key=lambda c: (order.get(c.get("status"), 2), c.get("calls", 0), c.get("touches", 0),
                                                       c.get("last_touch", "")))[:8],
            "engagement": rate[-6:], "time_split": tsr,
            # Ryan, 2026-12-10: calls connecting vs emails, last 14 days (scoreboard_build.connect_window; HubSpot pulls only)
            "last_14_days": r.get("last_14_days") or SB.connect_window(os.path.join(run, "scoreboard-raw"), tag, today),
            "rough": {"slots": len(entered), "cap": __import__("facts").rough_size(),
                      "touched": sum(1 for b in entered if hs.get(b) or b in loop_touched), "day1": len(called & set(entered)),
                      "late": late, "engaged": engaged}}
    # goal-comparable engagement rate (scripts/engagement_rate.py; Ryan, 2026-12-04)
    import glob as _g
    ers = sorted(p_ for p_ in _g.glob(os.path.join(ROOT, "runs", "*", "engagement-rate.json")) if p_.split(os.sep)[-2] <= date)
    er = jl(ers[-1]) if ers else None
    out["eng_rate"] = None if not er else {"date": er["date"], "since": er["since"], "goals": er["goals_pct"], "baseline": er["baseline"],
                                           "team": er["team"], "reps": {t: {k: v for k, v in r.items()} for t, r in er["reps"].items()}}
    out["time_split_window"] = ts.get("window")
    out["time_split_target"] = ts.get("target")
    # The late count in "Needs attention" comes from the same Rough state as the Call Sheets, not the 6 am notes
    lates = {t: out["reps"][t]["rough"]["late"] for t, _n, _s in REPS}
    keep = lambda t_: not re.search(r"business days late|Day-1 call", t_ or "")
    out["blocked"] = " ".join(x for x in re.split(r"(?<=\.)\s+", out["blocked"] or "") if keep(x)).strip()
    n_late = sum(len(v) for v in lates.values())
    if n_late:
        out["blocked"] = (f"{n_late} Rough builder{'s are' if n_late != 1 else ' is'} 2 or more business days late on a loop step "
                          f"(Ben {len(lates['ben'])}, Mike {len(lates['mike'])}). " + out["blocked"]).strip()
    out["flags"] = [f for f in out["flags"] if not f.startswith("Loop late")] + [
        f"Loop late (2+ business days): {('Ben Conte' if t == 'ben' else 'Mike Lipman')}: {x['builder']}, {x['next']}, {x['days']} business days late"
        for t in ("ben", "mike") for x in lates[t]]
    # The KPI (Ryan, 2026-12-04): "If a builder starts in the rough, and then is engaged in a given week, that weekly
    # count is what we're going to highlight". This week and last week, per rep, from scripts/rough_kpi.py.
    prev_run = sorted(p_ for p_ in __import__("glob").glob(os.path.join(ROOT, "runs", "*", _RF.ROUGH_VIEW))
                      if p_.split(os.sep)[-2] <= date)
    out["kpi"] = {"week": [d_.isoformat() for d_ in RK.week_of(today)],
                  "last_week": [d_.isoformat() for d_ in RK.week_of(today - dt.timedelta(days=7))],
                  "reps": {tag: {"this": RK.engaged_this_week(st, tag, today),
                                 "last": RK.engaged_this_week(st, tag, today - dt.timedelta(days=7))} for tag, _n, _s in REPS}}
    out["goal"] = weekly_goal(sb, st, today)
    import loop as _LP                                # the Loop's terms from its one definition (audit, 2026-12-14)
    _ld = _LP.definition()
    out["loop_terms"] = f"{len(_ld['arms']['loop']['steps'])} touches in {_ld['length_bd']} business days"
    out["attention"] = attention(out, sb, date)
    out["calendar"] = jl(os.path.join(run, "calendar.json"))   # Ryan, 2026-12-07: the rolling 2-week calendar (pull_calendar.py)
    C = out["calendar"]
    if C and out.get("goal"):                      # audit + outside panel, 2026-12-14: one "engaged" count on the page, the goal's
        for tag, _n, _s in REPS:
            real = [x for x in (((st.get("reps") or {}).get(tag) or {}).get("exited") or [])
                    if str(x.get("reason", "")).startswith("engaged") and "HubSpot lifecycle" not in str(x.get("reason", ""))]
            for d_ in C.get("days", []):
                v = ((C.get("reps") or {}).get(tag) or {}).get(d_)
                if v is not None:
                    v["wins"] = [w for w in v.get("wins", []) if w.get("kind") != "engaged"] + [
                        {"tracked": True, "kind": "engaged", "name": x.get("builder", "")} for x in real if str(x.get("event_date", ""))[:10] == d_]
    return out


def holiday_note(weeks):
    """One line naming the weeks of the window that hold Dec 25 or Jan 1 (UX Lead, 2026-12-14: zeros there must not read as slacking)."""
    hit = []
    for mon, sun in weeks:
        for m, d in ((12, 25), (1, 1)):
            for y in {mon.year, sun.year}:
                h = dt.date(y, m, d)
                if mon <= h <= sun:
                    hit.append((mon, h))
    if not hit:
        return ""
    f = lambda x: x.strftime("%b ") + str(x.day)
    return (f"Week{'s' if len(hit) > 1 else ''} of {' and '.join(f(m) for m, _ in hit)} include{'s' if len(hit) == 1 else ''} the "
            f"{' and '.join(f(h) for _, h in hit)} holiday{'s' if len(hit) > 1 else ''}; the goals do not change.")


def weekly_goal(sb, st, today, rules=None):
    """The reps' weekly goal (Ryan, 2026-12-14: "starts today - and we need to be able to track their results for each
    week on the scoreboard"). Headline = new builders engaged, counted over a 4-week window (the same count as the
    Rough KPI, scripts/rough_kpi.py); floor = new builders started each week; score = Project submissions over the
    window. Goals are data in rules/weekly-goals.json. Every count is from HubSpot (ground rule 7)."""
    g = rules or jl(os.path.join(ROOT, "rules", "weekly-goals.json"))
    if not g:
        return None
    start, n = dt.date.fromisoformat(g["start"]), int(g["window_weeks"])
    if today < start:
        return None
    wk = (today - start).days // 7                    # weeks since the start, 0-based
    win = wk // n                                     # which 4-week window
    w0 = start + dt.timedelta(days=7 * n * win)
    pick = lambda xs, i: xs[min(i, len(xs) - 1)]
    weeks = [(w0 + dt.timedelta(days=7 * i), w0 + dt.timedelta(days=7 * i + 6)) for i in range(n)]
    out = {"start": g["start"], "window": [w0.isoformat(), weeks[-1][1].isoformat()], "window_no": win + 1, "week_no": wk % n + 1,
           "day_no": (today - w0).days + 1, "days": 7 * n,
           "weeks_in_window": n, "weeks_note": holiday_note(weeks), "goals": {"engaged": pick(g["engaged_per_window"], win), "started": pick(g["started_per_week"], wk),
                                           "submissions": g["submissions_per_window"]}, "reps": {}}
    prior = [(w0 - dt.timedelta(days=7 * i), w0 - dt.timedelta(days=7 * i - 6)) for i in (3, 2, 1)]   # Ryan, 2026-12-14: "show the past 3 weeks"
    ent = [dt.date.fromisoformat(str(x["entered"])[:10]) for r in (st.get("reps") or {}).values()
           for x in (r.get("exited") or []) + (r.get("slots") or []) if x.get("entered")]
    rough_from = min(ent) if ent else None            # the engaged count only exists once the Rough does
    for tag, _n, _s in REPS:
        by = {w.get("week_start"): w for w in ((sb.get("reps") or {}).get(tag) or {}).get("weeks", [])}
        before = []
        for mon, sun in prior:
            w = by.get(mon.isoformat()) or {}
            before.append({"week": [mon.isoformat(), sun.isoformat()], "started": w.get("new_builders"),
                           "engaged": len(RK.engaged_this_week(st, tag, mon, effort_only=True)) if rough_from and sun >= rough_from else None,
                           "submissions": w.get("submissions"), "capital_review": w.get("capital_review")})
        rows = []
        for i, (mon, sun) in enumerate(weeks):
            if mon > today:
                rows.append({"week": [mon.isoformat(), sun.isoformat()], "future": True}); continue
            w = by.get(mon.isoformat()) or {}
            rows.append({"week": [mon.isoformat(), sun.isoformat()], "future": False, "current": mon <= today <= sun,
                         "started": w.get("new_builders"), "started_goal": pick(g["started_per_week"], n * win + i),
                         "engaged": RK.engaged_this_week(st, tag, mon, effort_only=True),
                         "submissions": w.get("submissions"), "capital_review": w.get("capital_review")})
        live = [r for r in rows if not r["future"]]
        tot = lambda k: (sum(r[k] for r in live if r.get(k) is not None) if any(r.get(k) is not None for r in live) else None)
        cur = next((r for r in live if r.get("current")), None) or {}
        p4m = [w0 - dt.timedelta(days=7 * i) for i in (4, 3, 2, 1)]
        p4 = [by.get(m.isoformat()) or {} for m in p4m]
        tot4 = lambda k: sum(w[k] for w in p4) if all(w.get(k) is not None for w in p4) else None
        prev4 = tot4("submissions")
        tracked = [m for m in p4m if rough_from and m + dt.timedelta(days=6) >= rough_from]
        rs = (st.get("reps") or {}).get(tag) or {}
        real = [x for x in (rs.get("exited") or []) if str(x.get("reason", "")).startswith("engaged") and "HubSpot lifecycle" not in str(x.get("reason", ""))]
        entered_n = sum(1 for s in (rs.get("slots") or []) if s.get("status") == "filled") + len(rs.get("exited") or [])
        prev = {"started": tot4("new_builders"), "submissions": prev4, "capital_review": tot4("capital_review"),
                "engaged": sum(len(RK.engaged_this_week(st, tag, m, effort_only=True)) for m in tracked) if tracked else None,
                "engaged_since": rough_from.isoformat() if tracked and rough_from > p4m[0] else None}
        cohort = {"entered": entered_n, "engaged": len(real), "since": rough_from.isoformat() if rough_from else None}
        out["reps"][tag] = {"before": before, "prev4_submissions": prev4, "prev": prev, "cohort": cohort, "weeks": rows, "engaged": sum(len(r["engaged"]) for r in live), "started_this_week": cur.get("started"),
                            "submissions": tot("submissions"), "capital_review": tot("capital_review")}
    return out


def attention(out, sb, date):
    """Needs attention as typed items, not sentences (Ryan, 2026-12-07: "everything In the Needs Attention ... should be
    visually determined Intuitively"). Each item: kind, owner, title, count, data, action, source. Chips and visuals come
    from kind; an item with nothing in it is left out. Every number is from HubSpot (ground rule 7)."""
    items, notes = [], (sb.get("notes") or {}).get("blocked", "") or ""
    late = {t: out["reps"][t]["rough"]["late"] for t, _n, _s in REPS}
    n = sum(len(v) for v in late.values())
    if n:
        items.append({"kind": "late_loop", "owner": "Reps", "title": "Late loop steps", "count": n,
                      "data": {t: late[t] for t, _n, _s in REPS},
                      "action": "Do the overdue Loop step today and log it; the builder's call sheet shows the step.",
                      "source": "HubSpot calls and emails since each builder entered the Rough"})
    mtd = {t: (out["reps"][t]["periods"].get("month_to_date") or {}) for t, _n, _s in REPS}
    if any(m.get("emails_sent") is not None for m in mtd.values()):
        items.append({"kind": "logging_gap", "owner": "Reps", "title": "Calls vs emails this month",
                      "count": sum((m.get("calls_outbound") or 0) for m in mtd.values()),
                      "data": {t: {"calls": mtd[t].get("calls_outbound"), "emails": mtd[t].get("emails_sent"),
                                   "rough": out["reps"][t]["rough"]["slots"]} for t, _n, _s in REPS},
                      "action": "Log every call in HubSpot; the Loop needs at least 3 logged calls per builder.",
                      "source": "HubSpot logged calls and emails, month to date"})
    holds = [d for d in (out["headline"].get("deals_this_month") or []) if (d.get("stage") or "").upper() == "HOLD"]
    if holds:
        tip = {d["deal"]: next((f for f in out["flags"] if f.startswith(d["deal"])), "") for d in holds}
        items.append({"kind": "hold_no_reason", "owner": "Ryan", "title": "Deals on HOLD with no reason", "count": len(holds),
                      "data": [{"deal": d["deal"], "owner": SHOW.get(d.get("owner", ""), d.get("owner", "")), "entered": d.get("entered", ""),
                                "note": tip.get(d["deal"], "")} for d in holds],
                      "action": "Ask the owner for the HOLD reason; Ron records it (a deal cannot go to HOLD without one).",
                      "source": "HubSpot Builder Deal Pipeline, stage history"})
    cc = sb.get("cross_checks") or {}
    prev = jl(os.path.join(ROOT, "runs", sb.get("previous_run") or "", "scoreboard-data.json")) if sb.get("previous_run") else None
    pc = (prev or {}).get("cross_checks") or {}
    rows = [("Engaged, no outreach-attempted date", "engaged_no_outreach_date"), ("Engaged, no engaged date", "engaged_no_engaged_date"),
            ("Engaged, nothing logged", "engaged_nothing_logged"), ("Outreach date set, nothing logged", "outreach_date_set_nothing_logged"),
            ("Companies with an outreach date", "outreach_date_set_total")]
    tab = []
    for label, k in rows:
        now = {t: (cc.get(t) or {}).get(k) for t, _n, _s in REPS}
        was = {t: (pc.get(t) or {}).get(k) for t, _n, _s in REPS}
        if all(v is None for v in now.values()):
            continue
        moved = any(was[t] is not None and now[t] is not None and was[t] != now[t] for t in now)
        if any(now.values()) or moved:
            tab.append({"label": label, "now": now, "was": was, "neutral": k == "outreach_date_set_total"})
    last = {t: (cc.get(t) or {}).get("latest_outreach_attempted_date") for t, _n, _s in REPS}
    if tab:
        items.append({"kind": "data_check", "owner": "Ron", "title": "HubSpot fields to check", "count": len(tab),
                      "data": {"rows": tab, "since": sb.get("previous_run") or "", "latest_outreach": last},
                      "action": "Ron: fill the missing Engaged dates; find what changed the outreach-date counts since " + UI.date(sb.get("previous_run") or date) + ".",
                      "source": "HubSpot company properties"})
    nt = []
    if re.search(r"callback", notes, re.I) or any("callback" in g.lower() for g in out["gaps"]):
        nt.append({"what": "Callbacks", "why": "HubSpot has no callback date field"})
    if re.search(r"texts are not logged", notes, re.I):
        nt.append({"what": "Texts", "why": "not logged anywhere"})
    if nt:
        items.append({"kind": "not_tracked", "owner": "Ron", "title": "Not tracked yet", "count": len(nt), "data": nt,
                      "action": "Ron: add the callback date field (on his HubSpot list).", "source": "HubSpot properties"})
    ul = re.search(r"Deals with no company link \(([^)]*)\)", " ".join(str(v) for v in (sb.get("notes") or {}).values()))
    if ul:
        deals_ul = [x.strip() for x in ul.group(1).split(";") if x.strip() and not re.match(r"(?i)both |all ", x.strip())]
        items.append({"kind": "unlinked_deals", "owner": "Ron", "title": "Deals with no company link", "count": len(deals_ul), "data": deals_ul,
                      "action": "Ron: link each deal to its builder company; per-rep submissions are understated until then.",
                      "source": "HubSpot Builder Deal Pipeline, deal to company associations"})
    m = re.search(r"Decision for Ryan:\s*([^.]*)", notes)
    if m and m.group(1).strip().lower() not in ("", "none"):
        items.append({"kind": "decision", "owner": "Ryan", "title": "Decision for you", "count": 1, "data": m.group(1).strip(),
                      "action": "Decide in the Strategist dashboard.", "source": "Strategist note"})
    return items


PAGE = UI.head("Scoreboard") + UI.style() + r"""<style>
/* layout only: color, type, cards, tiles, tables, chips and buttons are scripts/ui_kit.py */
*{box-sizing:border-box;min-width:0}
body{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 40px}
.cols{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:18px;margin-top:16px}
@media(max-width:860px){.cols{grid-template-columns:minmax(0,1fr)}}
.bars{display:flex;align-items:flex-end;gap:6px;height:130px;padding-top:16px;border-bottom:1px solid var(--k-border)}
.bars .b{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:3px}
.bars .b i{display:block;width:100%;max-width:34px;background:var(--k-border-2);border-radius:3px 3px 0 0}.bars .b.cur i{background:var(--k-neutral)}
.bars .b span{font-size:11px;font-variant-numeric:tabular-nums;color:var(--k-text-2)}
.blab{display:flex;gap:6px}.blab span{flex:1;text-align:center;font-size:11px;color:var(--k-text-2)}
.deal{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:8px 0;border-top:1px solid var(--k-border);font-size:13.5px}
.erow{display:grid;grid-template-columns:minmax(0,16em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;padding:6px 0}
.erow .en small{display:block;color:var(--k-text-2);font-size:12px}
.erow .et{position:relative;height:22px;background:var(--k-surface-2);border-radius:4px}
.erow .et i{position:absolute;left:0;top:0;bottom:0;background:var(--k-neutral);border-radius:4px}
.erow .et .g1,.erow .et .g2{position:absolute;top:-4px;bottom:-4px;width:3px;border-radius:1px}
.erow .et .g1{background:var(--k-text-2)}.erow .et .g2{background:var(--k-ok)}
.erow .ev{font:600 20px var(--k-f-num);text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:600px){.erow{grid-template-columns:minmax(0,1fr) 4em}.erow .et{grid-column:1/-1}}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--k-text-2);margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.repgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.repcard h3{font:600 15px var(--k-f-body);margin:0 0 8px}
.repcard .k-tiles{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-bottom:10px}
@media(max-width:600px){.repcard .k-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}
.repcard .k-tile{padding:8px 10px}.repcard .k-tile .k-tl{font-size:11.5px;font-weight:500;order:2}
.late{font-size:13px;margin:0;padding-left:18px}.late li{margin:2px 0}
.banner{background:var(--k-surface-2);border-radius:var(--k-r-md);padding:8px 12px;font-size:13px;margin-top:10px}
details.src summary{cursor:pointer;font-weight:600}details.src{font-size:13px;color:var(--k-text-2)}details.src li{margin:3px 0}
.empty{color:var(--k-text-2);font-style:italic}
.up{color:var(--k-ok)}.dn{color:var(--k-bad)}
#s-att .k-list li{font-size:13.5px}
.cl-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 18px}.cl-head h2{margin:0}
.cl-key{display:inline-flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12px;color:var(--k-text-2)}.cl-key .cl-stars{margin-left:12px;font-size:13px}
.cl-sw{display:inline-block;width:34px;height:10px;border-radius:3px;background:linear-gradient(90deg,#E8F2FD,#0073E6)}
.cl-wrap{overflow-x:auto;margin-top:8px}.cl{border-collapse:separate;border-spacing:4px 3px;width:100%;min-width:960px;table-layout:fixed}
.cl th{font:600 11.5px var(--k-f-body);color:var(--k-text-2);text-align:center;padding:0 2px}.cl .cl-r{width:66px;text-align:left}
.cl .cl-l{width:108px;text-align:right;font:500 11.5px var(--k-f-body);color:var(--k-text-2);padding-right:6px}
.cl .cl-gap{border-left:12px solid var(--panel,#fff)}
.cl-c{height:40px;text-align:center;border-radius:6px;font:600 16px var(--k-f-num);font-variant-numeric:tabular-nums}
.cl-c.s0{background:#FFFFFF;box-shadow:inset 0 0 0 1px var(--k-border-2);color:var(--k-text-3)}
.cl-c.s1{background:#E8F2FD;color:#0B3A6E}.cl-c.s2{background:#B9D9F7;color:#0B3A6E}.cl-c.s3{background:#5FA8EE;color:#FFFFFF}.cl-c.s4{background:#0073E6;color:#FFFFFF}
.cl-c.cl-h{background:var(--k-surface-2);color:var(--k-text-3);font:500 12px var(--k-f-body)}
.cl-e0{height:30px;border-radius:6px;background:var(--k-surface-2)}
.cl-e1{height:30px;border-radius:6px;background:#E3F6EC;box-shadow:inset 0 0 0 1.5px #12B76A;text-align:center}
.cl-stars{color:#079455;font-size:16px;letter-spacing:2px;font-weight:700}
.cl-rg td,.cl-rg th{padding-bottom:10px}
.cl .cl-tot{width:170px;text-align:left;font-size:12.5px;color:var(--k-text-2);padding-left:10px}.cl td.cl-tot b{font:600 15px var(--k-f-num);color:var(--k-text)}.cl td.cl-tot b.cl-g{color:#079455}
.cl-none{color:var(--k-text-3)}
.cl-wins{font-size:12.5px;color:var(--k-text-2);margin:6px 0 0;line-height:1.6}.cl-wins b{color:#079455}
.cl-src{font-size:11.5px;color:var(--k-text-3);margin:4px 0 0}
.at-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:8px 0 4px}
.at-tile{display:flex;flex-direction:column;gap:2px;padding:8px 12px;border-radius:var(--k-r-md);border:1px solid var(--k-border);border-left:4px solid var(--k-border-2);text-decoration:none;color:var(--k-text)}
.at-tile span{font-size:12px;color:var(--k-text-2)}.at-tile b{font:600 18px var(--k-f-num)}
.at-tile.t-bad{border-left-color:#D92D20}.at-tile.t-warn{border-left-color:#F0B429}.at-tile.t-neutral{border-left-color:var(--k-border-2)}
.at-blk{border-top:1px solid var(--k-border);padding:12px 0 10px}
.at-h{display:flex;align-items:center;gap:8px;margin-bottom:8px}.at-h b{font-size:14px}.at-own{margin-left:auto;font-size:12px;color:var(--k-text-2);font-weight:600}
.at-row{display:flex;align-items:center;gap:12px;padding:4px 0;font-size:13.5px;flex-wrap:wrap}
.at-rep{display:inline-flex;align-items:center;gap:6px;min-width:84px}.at-rep b{font:600 16px var(--k-f-num)}
.at-dots{display:flex;flex-wrap:wrap;gap:6px}
.at-dot{display:inline-flex;align-items:center;gap:5px;padding:2px 8px 2px 6px;border-radius:999px;background:var(--k-surface-2);font-size:12.5px}
.at-dot i{width:10px;height:10px;border-radius:50%;background:#F0B429;flex:none}.at-dot.d4 i,.at-dot.d5 i{background:#D92D20}
.at-dot em{font-style:normal;color:var(--k-text-2);font-variant-numeric:tabular-nums}
.at-key{display:flex;gap:12px;margin-top:4px}.at-key .at-dot{background:none;padding:0;font-size:11.5px;color:var(--k-text-2)}
.at-bars{display:flex;flex-direction:column;gap:4px;flex:1 1 260px;max-width:520px}
.at-bar{position:relative;height:20px;background:var(--k-surface-2);border-radius:4px}
.at-bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;min-width:3px}.at-bar i.c{background:#0073E6}.at-bar i.m{background:var(--k-border-2)}
.at-bar b{position:relative;padding-left:8px;font-size:12px;line-height:20px;font-weight:600}
.at-need{font-size:12px;color:var(--k-text-2)}
.at-t{font-size:13px}.at-neu .at-up,.at-neu .at-dn{color:var(--k-text-2)}.at-t td,.at-t th{padding:5px 8px}.at-up{color:#D92D20;font-weight:600}.at-dn{color:var(--k-ok);font-weight:600}
.at-do{font-size:13px;margin-top:6px}.at-src{display:block;font-size:11.5px;color:var(--k-text-3)}
.sb-det{margin:var(--k-sp-4) 0}.sb-det>summary{cursor:pointer;font-weight:600;color:var(--k-action);padding:10px 4px}.sb-det>.k-card{margin-top:var(--k-sp-3)}
.at-fold{margin-top:10px}.at-fold>summary{cursor:pointer;color:var(--k-action);font-weight:600}
#s-goal .gl-t th small{display:block;font-weight:400;color:var(--k-text-2);font-size:11.5px}#s-goal .gl-c b{font:600 22px/1.2 var(--k-f-num)}#s-goal .gl-c small{color:var(--k-text-2)}
#s-goal .gl-sub{display:block;font-size:12px;color:var(--k-text-2);margin-top:2px}#s-goal .gl-t td,#s-goal .gl-t th{padding:10px 10px;vertical-align:top}#s-goal .gl-t tbody th{text-align:left;white-space:nowrap}
#s-goal .gl-team td,#s-goal .gl-team th{border-top:2px solid var(--k-border-2);background:var(--k-surface-2)}.gl-takes{margin:10px 0 0;padding-left:18px;font-size:13.5px}.gl-takes li{margin:3px 0}
#s-goal .gl-h{display:grid;grid-template-columns:1fr}#s-goal .gl-s{display:grid;grid-template-columns:1fr 1fr;margin-top:8px}#s-goal .k-tile{max-width:none;width:auto}
#s-goal .gl-p td{color:var(--k-text-3,var(--k-text-2));font-size:12.5px}#s-goal .k-table td:first-child small{white-space:nowrap}#s-goal .k-table td:first-child{white-space:nowrap}
#s-att details{margin-top:6px;font-size:13px}#s-att summary{cursor:pointer;color:var(--k-action);font-weight:600}
</style>
<header class="mhead"><div class="mh-l"><h1>Scoreboard</h1><p class="mh-sub" id="sub"></p></div>
<div class="mh-r"><div class="k-seg" id="repsw" role="group" aria-label="Rep"></div><div class="k-seg" id="persw" role="group" aria-label="Period"></div></div></header>
<section class="k-card" id="s-goal" hidden></section>
<section class="k-card" id="s-att" hidden></section>
<section class="k-card" id="s-out"></section>
<section class="k-card" id="s-kpi" hidden></section>
<details class="sb-det" id="s-det0"><summary>Daily effort and the Rough: last 2 weeks by day, slots and late steps</summary>
<section class="k-card" id="s-cal" hidden></section>
<section class="k-card" id="s-rough"></section>
</details>
<details class="sb-det" id="s-det"><summary>More detail: engagement rate, cadence, activity logged, split test</summary>
<section class="k-card" id="s-eng"></section>
<section class="k-card" id="s-cad"></section>
<section class="k-card" id="s-act"></section>
<section class="k-card" id="s-split"></section>
</details>
<section class="k-card" id="s-src"></section>
<script>
"""+UI.script()+r"""
{
const D=__DATA__;
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const NR="not on record";const v=x=>x==null?`<span class="empty">${NR}</span>`:e(x);
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mon=m=>MO[+m.slice(5,7)-1]+(m.slice(5,7)==="01"?" "+m.slice(0,4):"");   /* chart axis: the month, the year on January */
const dshort=d=>Kit.date(d);
const TL=(l,v,s,o)=>Kit.tile(l,v,s,o);
const nx=t=>String(t||"").replace(/\((\d+) more touch\(es\), (\d+) call\(s\)\)/,(m,a,b)=>`: ${a} more touch${a==="1"?"":"es"}, ${b} more call${b==="1"?"":"s"}`).replace(/\((\d+) more call\(s\)\)/,(m,a)=>`: ${a} more call${a==="1"?"":"s"}`).replace(/^now/,"Now").replace(/^call now/,"Call now");
const iso=t=>String(t||"").replace(/\b(\d{4})-(\d{2})-(\d{2})\b/g,m=>dshort(m));
const PER={yesterday:"Yesterday",week_to_date:"Week to date",month_to_date:"Month to date"};
const REPS=["ben","mike"];let rep="team",per="month_to_date";
try{rep=localStorage.getItem("sb-rep")||rep;per=localStorage.getItem("sb-per")||per}catch(_){}
const shown=()=>rep==="team"?REPS:[rep];
const sum=(k)=>shown().reduce((a,r)=>{const x=(D.reps[r].periods[per]||{})[k];return x==null||a==null?null:a+x},0);
const perLabel=()=>{const p=D.periods[per]||[];return PER[per]+(p.length?` (${dshort(p[0])}${p[1]&&p[1]!==p[0]?" to "+dshort(p[1]):""})`:"")};
function seg(id,opts,cur,fn){const el=document.getElementById(id);el.innerHTML=opts.map(([k,l])=>`<button type="button" data-k="${k}" aria-pressed="${k===cur}">${e(l)}</button>`).join("");
el.onclick=ev=>{const b=ev.target.closest("button");if(b)fn(b.dataset.k)}}
function head(){const g=D.generated_at?new Date(D.generated_at):null;
document.getElementById("sub").textContent=(g&&!isNaN(g)?"HubSpot as of "+Kit.stamp(g):"HubSpot pull time "+NR)+" · every number from HubSpot";
seg("repsw",[["team","Team"],["ben","Ben"],["mike","Mike"]],rep,k=>{rep=k;save();draw()});
seg("persw",Object.entries(PER),per,k=>{per=k;save();draw()})}
function save(){try{localStorage.setItem("sb-rep",rep);localStorage.setItem("sb-per",per)}catch(_){}}
/* Ryan, 2026-12-07: "everything In the Needs Attention ... should be visually determined Intuitively": typed items from
   scoreboard_page.attention(), one visual per kind, a tile row on top, a "Do:" line and an owner chip on every block */
const AK={late_loop:["Late","bad"],logging_gap:["Logging","warn"],hold_no_reason:["HOLD","bad"],data_check:["Check","warn"],not_tracked:["Not tracked","neutral"],unlinked_deals:["Link","warn"],decision:["Decide","bad"]};
const RN={ben:"Ben",mike:"Mike"};
function reps(){return rep==="team"?["ben","mike"]:[rep]}
function attLate(a){const mx=Math.max(1,...reps().flatMap(t=>(a.data[t]||[]).map(x=>x.days)));
return reps().map(t=>{const L=a.data[t]||[];return `<div class="at-row"><span class="at-rep">${Kit.rep(RN[t])}<b>${L.length}</b></span><span class="at-dots">${L.length?L.map(x=>`<span class="at-dot d${Math.min(x.days,5)}" title="${e(x.builder)} · ${e(x.next)} · ${x.days} business days late"><i></i>${e(x.builder)} <em>${x.days}d</em></span>`).join(""):'<span class="empty">none late</span>'}</span></div>`}).join("")+
`<div class="at-key"><span class="at-dot d2"><i></i>2–3 business days</span><span class="at-dot d4"><i></i>4+ business days</span></div>`}
function attLog(a){const mx=Math.max(1,...reps().map(t=>Math.max(a.data[t].calls||0,a.data[t].emails||0)));
return reps().map(t=>{const d=a.data[t],c=d.calls||0,m=d.emails||0,need=3*(d.rough||0);
return `<div class="at-row"><span class="at-rep">${Kit.rep(RN[t])}</span><span class="at-bars"><span class="at-bar"><i class="c" style="width:${100*c/mx}%"></i><b>${c} call${c===1?"":"s"}</b></span><span class="at-bar"><i class="m" style="width:${100*m/mx}%"></i><b>${m} emails</b></span></span><span class="at-need">${need?`Loop: ${need}+ calls for ${d.rough} builders`:""}</span></div>`}).join("")}
function attHold(a){return a.data.filter(d=>rep==="team"||d.owner.startsWith(RN[rep])).map(d=>`<div class="at-row" title="${e(d.note)}"><span class="at-rep">${Kit.chip("HOLD","bad")}</span><span><b>${e(d.deal)}</b> · ${e(d.owner)} · on HOLD since ${e(Kit.date(d.entered))} · <span class="empty">no reason on record</span></span></div>`).join("")}
function attCheck(a){const R=reps(),ar=(n,w)=>w==null||n==null||n===w?"":n<w?`<span class="at-dn">▼ ${w-n}</span>`:`<span class="at-up">▲ ${n-w}</span>`;
return `<table class="k-table at-t"><thead><tr><th>Field</th>${R.map(t=>`<th class="n">${RN[t]}</th>`).join("")}<th>Since ${e(Kit.date(a.data.since))}</th></tr></thead><tbody>${a.data.rows.map(r=>`<tr class="${r.neutral?"at-neu":""}"><td>${e(r.label)}</td>${R.map(t=>`<td class="n"><b>${r.now[t]==null?"–":r.now[t]}</b></td>`).join("")}<td>${R.map(t=>{const x=ar(r.now[t],r.was[t]);return x?`${RN[t]} ${x}`:""}).filter(Boolean).join(" · ")||'<span class="empty">no change</span>'}</td></tr>`).join("")}
<tr><td>Latest outreach-attempted date</td>${R.map(t=>`<td class="n">${a.data.latest_outreach[t]?e(Kit.date(a.data.latest_outreach[t])):"–"}</td>`).join("")}<td><span class="empty">no longer being filled</span></td></tr></tbody></table>`}
function attNT(a){return `<div class="at-row">${a.data.map(x=>`<span title="${e(x.why)}">${Kit.chip(x.what,"neutral")}</span>`).join(" ")}<span class="empty">${a.data.map(x=>x.what+": "+x.why).join(" · ")}</span></div>`}
const AV={late_loop:attLate,logging_gap:attLog,hold_no_reason:attHold,data_check:attCheck,not_tracked:attNT,unlinked_deals:a=>`<div class="at-row">${a.data.map(x=>`<span>${e(x)}</span>`).join(" · ")}</div>`,decision:a=>`<div class="at-row">${e(a.data)}</div>`};
function tileTxt(a){if(a.kind==="logging_gap"){const R=reps();return `${R.reduce((s,t)=>s+(a.data[t].calls||0),0)} calls · ${R.reduce((s,t)=>s+(a.data[t].emails||0),0)} emails`}
if(a.kind==="late_loop")return `${reps().reduce((s,t)=>s+(a.data[t]||[]).length,0)} builders`;return String(a.count)}
/* Audit, 2026-12-14 (four reviewers): the first screen shows the top 3 things to do; the rest folds; Ron's HubSpot items
   sit in their own fold so they stop crowding the late builders. Order: a decision, late steps, HOLD, then logging. */
const APRI={decision:0,late_loop:1,hold_no_reason:2,logging_gap:3,unlinked_deals:4,data_check:5,not_tracked:6};
function flag(){const el=document.getElementById("s-att"),A=(D.attention||[]).filter(a=>a.kind!=="late_loop"||reps().some(t=>(a.data[t]||[]).length)).filter(a=>a.kind!=="logging_gap")   /* UX Lead, 2026-12-14: calls vs emails lives in Activity logged, once */
.sort((a,b)=>APRI[a.kind]-APRI[b.kind]);
if(!A.length){el.hidden=true;return}el.hidden=false;
const blk=a=>`<div class="at-blk" id="at-${a.kind}"><div class="at-h">${Kit.chip(AK[a.kind][0],AK[a.kind][1])}<b>${e(a.title)}</b><span class="at-own">Owner: ${e(a.owner)}</span></div>${AV[a.kind](a)}<div class="at-do"><b>Do:</b> ${e(a.action)} <span class="at-src">Source: ${e(a.source)}</span></div></div>`;
const mine=A.filter(a=>a.owner!=="Ron"),ron=A.filter(a=>a.owner==="Ron"),top=mine.slice(0,3),more=mine.slice(3);
el.innerHTML=`<h2>Needs attention</h2><p class="k-cn">Most urgent first. Each block says what to do and who does it.</p>
<div class="at-tiles">${top.map(a=>`<a class="at-tile t-${AK[a.kind][1]}" href="#at-${a.kind}"><span>${e(a.title)}</span><b>${e(tileTxt(a))}</b></a>`).join("")}</div>
${top.map(blk).join("")}
${more.length?`<details class="at-fold"><summary>More (${more.length})</summary>${more.map(blk).join("")}</details>`:""}
${ron.length?`<details class="at-fold"><summary>For Ron (${ron.length}): HubSpot fields and tracking</summary>${ron.map(blk).join("")}</details>`:""}`}
function outcomes(){const H=D.headline,T=D.targets||{},tgt=T.project_submissions_month_per_rep;
const subs=sum("submissions"),crRep=sum("capital_review");const tgtN=tgt?tgt*shown().length:null;
const cm=H.capital_review_this_month,lm=H.capital_review_last_month,dm=H.deals_loi_this_month,dl=H.deals_loi_last_month;
const diff=(a,b)=>`so far this month${b==null?"":` · ${MO[(new Date(D.date+"T12:00:00").getMonth()+11)%12]} total: ${b}`}`;
const pt=D.pull_through;const ptxt=pt.pct==null?NR:pt.pct+"%";
const who=rep==="team"?"Ben + Mike":D.reps[rep].short;
const months=Object.keys(H.capital_review_by_month||{}).sort().slice(-12);const mx=Math.max(1,...months.map(m=>H.capital_review_by_month[m]||0));
const deals=(H.deals_this_month||[]);
/* Audit, 2026-12-14: one target for submissions, the weekly goal's (per rep, over its 4-week window); no "a month" target beside it */
const G=D.goal,gd0=d=>new Date(d+"T12:00:00").toLocaleDateString("en-US",{month:"short",day:"numeric"});
const gN=G?G.goals.submissions*shown().length:null,gsub=G?shown().reduce((a,r)=>{const x=(G.reps[r]||{}).submissions;return x==null||a==null?null:a+x},0):null;
const gprev=G?shown().reduce((a,r)=>{const x=(G.reps[r]||{}).prev4_submissions;return x==null||a==null?null:a+x},0):null;
const curM=String(D.date||"").slice(0,7),ownerShort=o=>{const r=Object.values(D.reps).find(x=>x.name&&o&&x.name.split(" ").pop()===String(o).split(" ").pop());return r?r.short:o};
document.getElementById("s-out").innerHTML=`<h2>The score: projects to capital</h2><p class="k-cn">What counts: Project submissions, Capital Review and Deals. Calls and emails are hygiene, below.</p>
<div class="k-tiles">
${G?TL("Project submissions",`${gsub==null?NR:gsub} <small style="font-weight:400;color:var(--k-text-2)">of ${gN}</small>`,`${e(who)}${shown().length>1?` · ${G.goals.submissions} each`:""}, ${e(gd0(G.window[0]))} to ${e(gd0(G.window[1]))}<br>Day ${G.day_no} of ${G.days} · previous 4 weeks: ${gprev==null?NR:gprev}`,gsub!=null?{meter:100*gsub/gN}:null)
:TL(`Project submissions · ${e(who)}`,v(subs),e(perLabel()))}
${TL(`Capital Review · ${e(who)}`,v(crRep),e(perLabel()))}
${TL("Capital Review · company, this month",v(cm),diff(cm,lm))}
${TL("Deals (LOI Issued) · company, this month",v(dm),diff(dm,dl))}
${TL("Pull-through to Capital Review",e(ptxt),`Capital Review entries ÷ submissions entered, ${pt.months.length?Kit.date(pt.months[0])+" to "+Kit.date(pt.months[pt.months.length-1]):""} (${pt.capital_review} ÷ ${pt.submissions}), company; not the same deals. Goal above 80%.`)}
</div>
<div class="cols"><div><div class="k-label">Capital Review by month, company</div>
<div class="bars" role="img" aria-label="Capital Review by month">${months.map((m,i)=>`<div class="b${i===months.length-1?" cur":""}"><span>${H.capital_review_by_month[m]??""}</span><i style="height:${100*(H.capital_review_by_month[m]||0)/mx}%"></i></div>`).join("")}</div>
<div class="blab">${months.map(m=>`<span>${mon(m)}${m===curM?"*":""}</span>`).join("")}</div>${months.includes(curM)?`<p class="k-cn" style="margin-top:4px">* month so far</p>`:""}</div>
<div><div class="k-label">This month's deals</div>${deals.length?deals.map(d=>`<div class="deal"><b>${e(d.deal)}</b>${Kit.rep(ownerShort(d.owner))}<span>entered ${e(dshort(d.entered))} · ${Math.max(0,Math.round((new Date(D.date+"T12:00:00")-new Date(d.entered+"T12:00:00"))/864e5))} days ago</span>${Kit.chip("now "+d.stage,/HOLD/i.test(d.stage)?"warn":/Lost|Dead/i.test(d.stage)?"bad":"neutral")}</div>`).join(""):`<p class="empty">None this month.</p>`}</div></div>`}
function engagement(){const R=D.eng_rate,el=document.getElementById("s-eng");
if(!R){el.innerHTML=`<h2>Engagement rate</h2><p class="empty">${NR}: the daily engagement pull did not run.</p>`;return}
const G=R.goals,B=R.baseline;const bar=(pct,lab,sub)=>`<div class="erow"><div class="en"><b>${e(lab)}</b><small>${e(sub)}</small></div><div class="et" role="img" aria-label="${e(lab)} ${pct}% against ${G.expectation}% and ${G.gold}%"><i style="width:${Math.min(100,(pct||0)/50*100)}%"></i><span class="g1" style="left:${G.expectation/50*100}%"></span><span class="g2" style="left:${G.gold/50*100}%"></span></div><div class="ev">${pct==null?NR:pct+"%"}</div></div>`;
const reps=shown().map(r=>{const x=R.reps[r];return bar(x.pct,x.name,`${x.engaged} of ${x.attempted} builders · was ${B[r]}% on ${dshort(B.date)}`)}).join("")+(rep==="team"?bar(R.team.pct,"Ben + Mike",`${R.team.engaged} of ${R.team.attempted}`):"");
const qs=[...new Set(shown().flatMap(r=>R.reps[r].by_quarter_of_first_touch.map(q=>q.quarter)))].sort();
const cell=(r,q)=>{const y=R.reps[r].by_quarter_of_first_touch.find(z=>z.quarter===q);return y?`${y.pct==null?"":y.pct+"%"} <small>(${y.engaged}/${y.attempted})</small>`:"—"};
el.innerHTML=`<h2>Engagement rate vs goal</h2><p class="k-cn">Builders who replied or met ÷ builders the rep has attempted since ${dshort(R.since)}. Expectation ${G.expectation}%, gold standard ${G.gold}%. Measured the same way as the goals were set; builders someone else engaged first are left out.</p>
<div class="ebars">${reps}</div><div class="legend"><span><i style="background:var(--k-neutral)"></i>engagement rate</span><span><i style="background:var(--k-text-2)"></i>${G.expectation}% expectation</span><span><i style="background:var(--k-ok)"></i>${G.gold}% gold standard</span></div>
<h3>By when the builder was first attempted</h3><p class="k-cn">Recent quarters are still young: builders often reply months after the first touch.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>First attempted</th>${shown().map(r=>`<th class="n">${e(R.reps[r].name)}</th>`).join("")}</tr></thead><tbody>${qs.map(q=>`<tr><td>${e(q)}</td>${shown().map(r=>`<td class="n">${cell(r,q)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`}
function rough(){const cards=shown().map(r=>{const R=D.reps[r],X=R.rough;return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="k-tiles">${TL(`of ${X.cap} slots`,X.slots,"",{sm:1})}${TL("touched",X.touched,"",{sm:1})}${TL("Day-1 call logged",X.day1,"",{sm:1})}${TL("2+ days late",X.late.length,"",{sm:1})}${D.goal?"":TL("engaged this week",X.engaged.length,"",{sm:1})}</div>
${X.late.length?`<ul class="k-list">${X.late.map(l=>`<li>${Kit.chip(l.days+" days late","bad")}<span><b>${e(l.builder)}</b> · next: ${e(iso(l.next))}</span></li>`).join("")}</ul>`:`<p class="empty">No builder 2 or more business days late.</p>`}
${X.engaged.length&&!D.goal?`<p style="margin:8px 0 0"><b>Engaged this week:</b> ${X.engaged.map(e).join(", ")}</p>`:""}</div>`}).join("");
document.getElementById("s-rough").innerHTML=`<h2>The Rough this week</h2><p class="k-cn">The builders each rep is working as new prospects. Late = a loop step logged, or still not logged, 2 or more business days after its due date.</p><div class="repgrid">${cards}</div>`}
function cadence(){const T=D.targets||{};const cards=shown().map(r=>{const R=D.reps[r],C=R.cadence||{};return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="k-tiles">${TL("touched",v(C.builders_touched),"",{sm:1})}${TL("on pace",v(C.meets),"",{sm:1})}${TL("short on calls",v(C.calls_short),"",{sm:1})}${TL("short on touches",v(C.touches_short),"",{sm:1})}${TL("no call logged",v(C.with_zero_calls),"",{sm:1})}</div>
<div class="k-tw"><table class="k-table"><thead><tr><th>Builder</th><th class="n">Touches</th><th class="n">Calls</th><th>Last touch</th><th>Still needed</th></tr></thead><tbody>${R.cadence_rows.map(c=>`<tr><td>${e(c.builder)}</td><td class="n">${c.touches}</td><td class="n">${c.calls}</td><td>${e(dshort(c.last_touch))}</td><td>${e(nx(c.next_touch_due))}</td></tr>`).join("")}</tbody></table></div>
<p class="k-cn" style="margin-top:6px">Last call logged: ${e(dshort(R.last_call_logged))}</p></div>`}).join("");
const w=(D.reps.ben.cadence||{}).window||[];
document.getElementById("s-cad").innerHTML=`<h2>Cadence: ${e(T.cadence_touches||6)} touches in ${e(T.cadence_business_days||15)} business days, at least ${e(T.cadence_calls||3)} calls</h2><p class="k-cn">Companies touched ${w.length?dshort(w[0])+" to "+dshort(w[1]):""}; the 8 furthest behind shown per rep. This card still measures the earlier cadence; the Loop is ${e(D.loop_terms||"")} and shows as the circles on the Call Sheets. HubSpot has no builder flag on activity, so a lender can appear here until it is tagged.</p><div class="repgrid">${cards}</div>`}
function activity(){const K=[["calls_outbound","Calls"],["emails_sent","Emails"],["meetings","Meetings"],["touches","Touches"],["email_replies","Email replies"],["new_builders","Started"]];
const rows=shown().map(r=>{const P=D.reps[r].periods[per]||{};return `<tr><td>${e(D.reps[r].name)}</td>${K.map(([k])=>`<td class="n">${v(P[k])}</td>`).join("")}</tr>`}).join("");
const lw=shown().map(r=>{const L=D.reps[r].last_working_day||{};return L.date&&!L.calls_outbound?`<li>${e(D.reps[r].name)}: 0 calls logged on ${e(dshort(L.date))}, a working day</li>`:""}).join("");
const tsr=shown().map(r=>{const t=D.reps[r].time_split||{},c=t.counts||{};const f=x=>x?`${x.calls} / ${x.emails}`:NR;
return `<tr><td>${e(D.reps[r].name)}</td><td class="n">${f(c.rough)}</td><td class="n">${f(c.corral)}</td><td class="n">${f(c.other)}</td><td class="n"><b>${t.rough_share_pct==null?NR:t.rough_share_pct+"%"}</b></td><td class="n ${t.gap_points<0?"dn":"up"}">${t.gap_points==null?"":(t.gap_points>0?"+":"")+t.gap_points+" pts"}</td></tr>`}).join("");
const tw=D.time_split_window||[];
const nv=v=>v==null?`<span class="empty">${NR}</span>`:e(v);
const c14=shown().map(r=>{const x=D.reps[r].last_14_days||{};return `<tr><td>${e(D.reps[r].name)}</td><td class="n">${nv(x.calls_outbound)}</td><td class="n">${nv(x.calls_connected)}</td><td class="n"><b>${x.connect_rate_pct==null?nv(null):e(x.connect_rate_pct)+"%"}</b></td><td class="n">${nv(x.emails_sent)}</td><td class="n">${nv(x.email_replies)}</td><td>${Object.entries(x.outcomes||{}).map(([k,n])=>e(k)+" "+e(n)).join(" · ")||"–"}</td></tr>`}).join("");
const c14w=(D.reps[shown()[0]]||{}).last_14_days?.window||[];
document.getElementById("s-act").innerHTML=`<h2>Activity logged</h2><p class="k-cn">Hygiene, not the score. ${e(perLabel())}.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Rep</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>
${lw?`<ul class="late" style="margin-top:8px;color:var(--k-bad)">${lw}</ul>`:""}
<h3>Calls connecting vs emails: last 14 days</h3><p class="k-cn">${c14w.length?dshort(c14w[0])+" to "+dshort(c14w[1]):""}. Connected = a real conversation (Connected or Verified Contact); a voicemail or no answer is not.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Rep</th><th class="n">Calls logged</th><th class="n">Connected</th><th class="n">Connect rate</th><th class="n">Emails sent</th><th class="n">Email replies</th><th>Call outcomes</th></tr></thead><tbody>${c14}</tbody></table></div>
<h3>Time on new prospects (the Rough) vs relationships (the Corral)</h3><p class="k-cn">Calls / emails, ${tw.length?dshort(tw[0])+" to "+dshort(tw[1]):""}. Target: ${e(String(D.time_split_target||NR).replace(/\s*\(assumptions[^)]*\)/,""))} of activity on the Rough.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Rep</th><th class="n">Rough</th><th class="n">Corral</th><th class="n">Other</th><th class="n">Rough share</th><th class="n">vs target</th></tr></thead><tbody>${tsr}</tbody></table></div>`}
function split(){const S=D.split||{},A=S.arms||{};const K=[["builders","Builders"],["touches","Touches"],["calls_logged","Calls"],["replied","Replied"],["met","Met"],["submitted","Submissions"],["loop_complete","Loop done"]];
document.getElementById("s-split").innerHTML=`<h2>Split test: Loop vs Control</h2><p class="k-cn">Loop: ${e(D.loop_terms||S.loop_terms||NR)}. Control: what the rep would have done. Arms set at entry since ${e(dshort(S.first_assigned))}.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Arm</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${["loop","control"].map(a=>`<tr><td>${a==="loop"?"Loop":"Control"}</td>${K.map(([k])=>`<td class="n">${v((A[a]||{})[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
${S.comparison==null?`<div class="banner">${e(String(S.comparison_note||"Too early to compare").replace(/[.\s]+$/,""))}. Counts only; nothing is concluded yet.</div>`:""}`}
function sources(){const Q=D.query_refs||{};
document.getElementById("s-src").innerHTML=`<details class="src"><summary>Data gaps and sources</summary><ul>${(D.gaps||[]).concat((D.flags||[]).filter(f=>!/^Loop late/.test(f))).map(g=>`<li>${e(g)}</li>`).join("")}</ul><p>${e(D.check)}</p><ul>${Object.entries(Q).map(([k,q])=>`<li>${e(k.replace(/_/g," "))}: HubSpot queries ${e([].concat(q).join(", "))}</li>`).join("")}</ul><p>Full detail: runs/${e(D.date)}/scoreboard.md</p></details>`}
/* Ryan, 2026-12-14: the reps' weekly goal. Headline = new builders engaged over 4 weeks; floor = started this week;
   score = Project submissions over the same 4 weeks. Goals: rules/weekly-goals.json.
   Build 2 (four reviewers + a 12-person outside panel, same day): one row per rep; the last 4 weeks under every goal so
   day 1 is not a wall of zeros; late steps and open slots in the same row; one line on what the goal takes. */
function goal(){const G=D.goal,el=document.getElementById("s-goal");if(!G){el.hidden=true;return}el.hidden=false;
const gd=d=>new Date(d+"T12:00:00").toLocaleDateString("en-US",{month:"short",day:"numeric"});   // week dates cross the year end
const nv=x=>x==null?NR:x,S=shown(),add=(a,b)=>a==null||b==null?null:a+b;
const pace=(x,g)=>{if(x==null||G.day_no<=1)return "";const need=g*G.day_no/G.days;return x>=need?Kit.chip("on pace","ok"):Kit.chip("behind pace","warn")};
const c=(x,g,sub,p)=>`<td class="n gl-c"><b>${nv(x)}</b>${g==null?"":` <small>of ${g}</small>`} ${p||""}<span class="gl-sub">${sub}</span></td>`;
const lastW=(v,extra)=>`last 4 weeks: ${nv(v)}${extra||""}`;
const row=(name,X,P,late,open,cap,n)=>`<tr><th>${name}</th>
${c(X.engaged,G.goals.engaged*n,lastW(P.engaged,P.engaged_since?` since ${e(gd(P.engaged_since))}`:""),pace(X.engaged,G.goals.engaged*n))}
${c(X.started,G.goals.started*n,lastW(P.started,P.started==null?"":` · ${(P.started/4).toFixed(1)} a week`))}
${c(X.submissions,G.goals.submissions*n,lastW(P.submissions),pace(X.submissions,G.goals.submissions*n))}
${c(X.capital_review,null,lastW(P.capital_review))}
<td class="n gl-c">${late?Kit.chip(late+" late","bad"):'<span class="empty">none</span>'}</td>
<td class="n gl-c">${open>5?Kit.chip(open+" open","warn"):`<b>${open}</b> open`}<span class="gl-sub">of ${cap} slots</span></td></tr>`;
const per=S.map(r=>{const R=G.reps[r],K=D.reps[r].rough||{};return {r,X:{engaged:R.engaged,started:R.started_this_week,submissions:R.submissions,capital_review:R.capital_review},P:R.prev||{},late:(K.late||[]).length,open:(K.cap||0)-(K.slots||0),cap:K.cap||0}});
const sumK=(k,o)=>per.reduce((a,x)=>add(a,x[o][k]),0);
const team=per.length>1?row("Ben + Mike",{engaged:sumK("engaged","X"),started:sumK("started","X"),submissions:sumK("submissions","X"),capital_review:sumK("capital_review","X")},
{engaged:sumK("engaged","P"),started:sumK("started","P"),submissions:sumK("submissions","P"),capital_review:sumK("capital_review","P"),engaged_since:(per[0].P||{}).engaged_since},per.reduce((a,x)=>a+x.late,0),per.reduce((a,x)=>a+x.open,0),per.reduce((a,x)=>a+x.cap,0),per.length):"";
/* what the goal takes, from the rep's own numbers: the Rough's own engaged share when it has one, else the lifetime rate */
const takes=S.map(r=>{const R=G.reps[r],C=R.cohort||{},L=((D.eng_rate||{}).reps||{})[r]||{};
const own=C.entered>=10&&C.engaged>0?C.engaged/C.entered:null,rate=own!=null?own:(L.pct?L.pct/100:null);if(!rate)return "";
const need=Math.ceil(G.goals.engaged/rate),wk=Math.ceil(need/G.weeks_in_window);
return `<li><b>${e(D.reps[r].short)}:</b> ${C.entered?`${C.engaged} of ${C.entered} builders in the Rough since ${e(gd(C.since))} have engaged`:""}${own!=null?` (${Math.round(100*own)}%)`:`; lifetime rate ${L.pct}%`}. At that rate ${G.goals.engaged} engaged takes about ${need} starts in ${G.weeks_in_window} weeks, <b>${wk} a week</b>${wk>G.goals.started?` ${Kit.chip("above the floor of "+G.goals.started,"warn")}`:""}.</li>`}).join("");
const names=S.flatMap(r=>G.reps[r].weeks.flatMap(w=>w.future?[]:w.engaged.map(x=>`${e(x.builder)} <small>(${e(D.reps[r].short)}, ${e(gd(x.date))})</small>`)));
const wk=r=>{const R=G.reps[r];
const past=(R.before||[]).map(w=>`<tr class="gl-p"><td>${e(gd(w.week[0]))} <small>before the goal</small></td><td class="n">${nv(w.started)}</td><td class="n">${w.engaged==null?'<span class="empty" title="The Rough had not started">not tracked</span>':w.engaged}</td><td class="n">${nv(w.submissions)}</td><td class="n">${nv(w.capital_review)}</td></tr>`).join("");
const rows=R.weeks.map((w,i)=>w.future?`<tr><td>Week ${i+1} <small>${e(gd(w.week[0]))}</small></td><td class="n" colspan="4"><span class="empty">starts ${e(gd(w.week[0]))}</span></td></tr>`:
`<tr${w.current?' style="font-weight:600"':""}><td>Week ${i+1} <small>${e(gd(w.week[0]))}${w.current?" · now":""}</small></td><td class="n">${nv(w.started)} <small>of ${w.started_goal}</small></td><td class="n">${w.engaged.length}</td><td class="n">${nv(w.submissions)}</td><td class="n">${nv(w.capital_review)}</td></tr>`).join("");
return `<div class="repcard"><h3>${e(D.reps[r].name)}</h3><div class="k-tw"><table class="k-table"><thead><tr><th>Week</th><th class="n">Started</th><th class="n">Engaged</th><th class="n">Submissions</th><th class="n">Capital Review</th></tr></thead><tbody>${past}${rows}</tbody></table></div></div>`};
el.innerHTML=`<h2>This week: week ${G.week_no} of ${G.weeks_in_window} · day ${G.day_no} of ${G.days}</h2><p class="k-cn">Goals run ${e(gd(G.window[0]))} to ${e(gd(G.window[1]))}. Under each number: the 4 weeks before.</p>
<div class="k-tw"><table class="k-table gl-t"><thead><tr><th></th><th class="n">New builders engaged<small>the goal</small></th><th class="n">Started this week<small>weekly floor</small></th><th class="n">Project submissions<small>the score</small></th><th class="n">Capital Review<small>these 4 weeks</small></th><th class="n">Late Loop steps<small>2+ days</small></th><th class="n">Rough slots<small>to fill</small></th></tr></thead>
<tbody>${per.map(x=>row(Kit.rep(D.reps[x.r].short),x.X,x.P,x.late,x.open,x.cap,1)).join("")}${team?team.replace("<tr>",'<tr class="gl-team">'):""}</tbody></table></div>
${(()=>{const pl=G.goals.submissions*S.length,l4=sumK("submissions","P");
const plan=`<li><b>Pace to plan:</b> the plan is ${pl} Project submissions every 4 weeks (${G.goals.submissions} per rep). The last 4 weeks produced <b>${nv(l4)}</b>${l4==null?"":` ${Kit.chip(Math.round(100*l4/pl)+"% of plan",l4>=pl?"ok":l4>=pl/2?"warn":"bad")}`}.</li>`;
return `<ul class="gl-takes">${plan}${takes}</ul>`})()}
${names.length?`<p style="margin:8px 0 0;font-size:13.5px"><b>Engaged in this window:</b> ${names.join(" · ")}</p>`:""}
<details class="at-fold"><summary>By week</summary><div class="repgrid">${S.map(wk).join("")}</div></details>
<details class="at-fold"><summary>How this is counted</summary><p class="k-cn">New builders engaged = a builder from the rep's Rough who replied, had a connected call or met. A voicemail or HubSpot's Engaged stage alone does not count. Started = the rep's first attempt, a logged call or email. Project submission = a project entering New Submission. One week swings by chance; read the 4-week total.${G.weeks_note?" "+e(G.weeks_note):""}</p></details>`}
function kpi(){const K=D.kpi;const el=document.getElementById("s-kpi");
if(D.goal){el.hidden=true;el.innerHTML="";return}   // UX Lead, 2026-12-14: the Weekly goal card carries this count; one count, one card
el.hidden=false;if(!K){el.innerHTML="";return}
const n=r=>K.reps[r]?K.reps[r].this.length:0,l=r=>K.reps[r]?K.reps[r].last.length:0;
const tot=shown().reduce((a,r)=>a+n(r),0),ltot=shown().reduce((a,r)=>a+l(r),0);
const names=shown().flatMap(r=>(K.reps[r]?K.reps[r].this:[]).map(x=>`${e(x.builder)} <small>(${e(D.reps[r].short)}, ${e(dshort(x.date))})</small>`));
el.innerHTML=`<h2>Rough builders engaged this week</h2><p class="k-cn">Builders who started in the Rough and engaged (a reply, a connected call, a meeting, or HubSpot Engaged) between ${e(dshort(K.week[0]))} and ${e(dshort(K.week[1]))}. They move to My Projects.</p>
<div class="k-tiles">${(rep==="team"?["team",...REPS]:[rep]).map(r=>{const t=r==="team"?REPS.reduce((a,x)=>a+n(x),0):n(r),lt=r==="team"?REPS.reduce((a,x)=>a+l(x),0):l(r);
return TL(r==="team"?'<span class="k-rep"><i aria-hidden="true">+</i>Ben + Mike</span>':Kit.rep(D.reps[r].short),t,`last week: ${lt}`)}).join("")}</div>
${names.length?`<p style="margin:12px 0 0;font-size:13.5px">${names.join(" · ")}</p>`:""}`}
/* Ryan, 2026-12-07: "a rolling weekly calendar that shows Mike and Ben's accomplishments or efforts over the course of the
   prior weeks (2 weeks max)": rows = reps, columns = the last 10 business days in two weeks, effort on top, wins below */
function cal(){const el=document.getElementById("s-cal"),C=D.calendar;if(!C){el.hidden=true;return}el.hidden=false;
/* Ryan, 2026-12-07: "visually show effort and then engagement. Two separate measurements, per rep. And when there is a NEW
   ENGAGEMENT, that is what we want to highlight ... he should get stars for those". Per rep two rows: Effort (touches, one
   blue in 4 steps) and New engagements (one green star per builder on our list entering Engaged; empty otherwise). */
const R=(rep==="team"?["ben","mike"]:[rep]),NM={ben:"Ben",mike:"Mike"},days=C.days;
const tch=v=>(v.calls||0)+(v.emails||0),eng=v=>v.wins.filter(w=>w.tracked&&w.kind==="engaged"),mx=Math.max(1,...R.flatMap(t=>days.map(d=>tch(C.reps[t][d]))));
const dl=d=>{const x=new Date(d+"T12:00:00");return x.toLocaleDateString("en-US",{weekday:"short"})+" "+(x.getMonth()+1)+"/"+x.getDate()};
const step=n=>n<=0?0:Math.min(4,Math.ceil(4*n/mx)),gap=d=>d===days[5]?" cl-gap":"";
const effort=(t,d)=>{const v=C.reps[t][d],h=C.holidays[d];if(h)return `<td class="cl-c cl-h${gap(d)}" title="${e(h)}">Holiday</td>`;const n=tch(v);
return `<td class="cl-c s${step(n)}${gap(d)}" title="${e(`${dl(d)} · ${NM[t]}: ${v.calls} call${v.calls===1?"":"s"}, ${v.emails} email${v.emails===1?"":"s"}, ${v.replies} repl${v.replies===1?"y":"ies"}, ${v.meetings} meeting${v.meetings===1?"":"s"}`)}"><b>${n}</b></td>`};
const engaged=(t,d)=>{const v=C.reps[t][d],E=eng(v);if(C.holidays[d])return `<td class="cl-e0 cl-hx${gap(d)}"></td>`;
return E.length?`<td class="cl-e1${gap(d)}" title="${e(dl(d)+" · New engagement: "+E.map(w=>w.name).join(", "))}"><span class="cl-stars">${E.length<=3?"★".repeat(E.length):"★ ×"+E.length}</span></td>`:`<td class="cl-e0${gap(d)}"></td>`};
const sum=(t,k)=>days.reduce((a,d)=>a+(C.reps[t][d][k]||0),0),ne=t=>days.reduce((a,d)=>a+eng(C.reps[t][d]).length,0);
const lastWk=t=>days.slice(5).reduce((a,d)=>a+eng(C.reps[t][d]).length,0);
const names=R.flatMap(t=>days.flatMap(d=>eng(C.reps[t][d]).map(w=>`<span><b>★ ${e(w.name)}</b> · ${NM[t]}, ${dl(d)}</span>`)));
const deals=R.flatMap(t=>days.flatMap(d=>{const g={};C.reps[t][d].wins.filter(w=>w.kind!=="engaged").forEach(w=>{(g[w.name]=g[w.name]||[]).push(w.kind==="submitted"?"Project submission":"Capital Review")});return Object.entries(g).map(([n,k])=>`${e(n)} (${k.join(" and ")}, ${NM[t]}, ${dl(d)})`)}));
el.innerHTML=`<div class="cl-head"><h2>Last 2 weeks</h2><span class="cl-key"><i class="cl-sw"></i>Effort: darker = more touches (calls + emails)<span class="cl-stars">★</span>= a new engagement: a builder in the Rough replied, had a connected call or met (the goal's count)</span></div>
<div class="cl-wrap"><table class="cl"><thead><tr><th></th><th></th>${days.map(d=>`<th class="${gap(d).trim()}">${dl(d)}</th>`).join("")}<th class="cl-tot">2 weeks</th></tr></thead>
<tbody>${R.map(t=>`<tr class="cl-rf"><th class="cl-r" rowspan="2">${Kit.rep(NM[t])}</th><th class="cl-l">Effort</th>${days.map(d=>effort(t,d)).join("")}<td class="cl-tot"><b>${sum(t,"calls")+sum(t,"emails")}</b> touches · ☎ ${sum(t,"calls")}</td></tr>
<tr class="cl-rg"><th class="cl-l">New engagements</th>${days.map(d=>engaged(t,d)).join("")}<td class="cl-tot">${ne(t)?`<b class="cl-g">★ ${ne(t)}</b> new · ${lastWk(t)} last week`:'<span class="cl-none">none yet</span>'}</td></tr>`).join("")}</tbody></table></div>
${names.length?`<p class="cl-wins">${names.join(" · ")}</p>`:'<p class="cl-wins">No new engagements in these two weeks.</p>'}
${deals.length?`<p class="cl-wins">Also: ${deals.join(" · ")}</p>`:""}
<p class="cl-src">HubSpot: effort from the morning Scoreboard pull; engagements = Rough builders with a real response, the same count as the goal (pulled ${e(Kit.date(String(C.source.wins_pulled_at||"").slice(0,10)))}). Hover a day for details.</p>`}
function draw(){head();goal();cal();flag();kpi();outcomes();engagement();rough();cadence();activity();split();sources();document.querySelectorAll(".k-card").forEach(Kit.datesIn)}
draw();
}
</script>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    data = build(a.date)
    out = os.path.join(ROOT, "runs", a.date, "launch", "scoreboard.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # one name across the app (UX Lead, 2026-12-04): HubSpot says "Michael Lipman", the reps' switch says "Mike"
    js = json.dumps(data)
    for hs, dn in SHOW.items():
        js = js.replace(f'"name": "{hs}"', f'"name": "{dn}"')
    js = js.replace(" and ".join(n.split()[0] for _, n, _ in REPS), " and ".join(f for _, _, f in REPS))   # "Ben and Michael" -> "Ben and Mike"
    open(out, "w", encoding="utf-8").write(PAGE.replace("__DATA__", js.replace("<", "\\u003c")))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
