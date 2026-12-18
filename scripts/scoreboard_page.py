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
                                               "deals_loi_this_month", "deals_loi_last_month", "deals_loi_by_rep_this_month", "deals_loi_by_month",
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
    out["deals"] = deals_block(date)
    out["cohort"] = cohort_block(date)
    out["engaged_names"] = {tag: engaged_names(st, tag) for tag, _n, _s in REPS}
    out["relationships"] = relationships(date)
    out["loop_due"] = {tag: {"last": loop_due(st, tag, (out["reps"][tag].get("last_working_day") or {}).get("date") or ""),
                             "today": loop_due(st, tag, date),
                             "week": loop_due_range(st, tag, wk, date)} for tag, _n, _s in REPS}
    out["week_mon"] = wk
    eo = (sb.get("engaged_to_submissions") or {}).get("engaged_now_by_owner") or {}
    out["engaged_owned"] = {tag: eo.get(name) for tag, name, _s in REPS}   # companies at HubSpot's Engaged stage, by owner
    import loop as _LP                                # the Loop's terms from its one definition (audit, 2026-12-14)
    _ld = _LP.definition()
    out["loop_terms"] = f"{len(_ld['arms']['loop']['steps'])} touches in {_ld['length_bd']} business days"
    out["attention"] = attention(out, sb, date)
    if out.get("goal"):   # Ryan, 2026-12-14 ("a"): the game sits at the top of the Scoreboard tab, the views below it
        import scoreboard_game as _SG
        out["game"] = _SG.game(out, date)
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


def deals_block(date):
    """Build 3 (outside panel, 2026-12-14): the reps' open deals with size, days in stage and a stuck flag; HOLD and Lost
    with reasons; and the deal funnel (same deals at every step). From scripts/pull_scoreboard_deals.py, HubSpot only."""
    import glob as _g, collections as _c
    import pull_scoreboard_deals as PD
    fs = sorted(f for f in _g.glob(os.path.join(ROOT, "runs", "*", "scoreboard-deals.json")) if f.split(os.sep)[-2] <= date)
    d = jl(fs[-1]) if fs else None
    if not d:
        return None
    tag_of = {r["owner_id"]: r["tag"] for r in T.reps("page")}
    keep = ("deal", "stage", "days_in_stage", "entered_stage", "close_date", "close_passed", "lots_check", "requested_loan_amount", "amount", "units", "lots", "next_step",
            "stuck", "stuck_over", "submitted", "lost", "hold", "lost_reason", "lost_note", "former_stage")
    slim = lambda x: dict({k: x.get(k) for k in keep}, rep=tag_of.get(x.get("owner_id")))
    mine = [x for x in d.get("cohort", []) if x.get("owner_id") in tag_of]
    cut = (dt.date.fromisoformat(d["date"]) - dt.timedelta(days=45)).isoformat()
    lost = [x for x in mine if x["stage"] == "Lost/Dead"]
    fun = {t: PD.funnel_of([x for x in mine if tag_of[x["owner_id"]] == t]) for t in tag_of.values()}
    fun["team"] = PD.funnel_of(mine)
    allc = d.get("cohort", [])
    fun["other"] = PD.funnel_of([x for x in allc if x.get("owner_id") not in tag_of])   # departed reps and others: the rows tie to the company total
    money = lambda xs: sum(x.get("requested_loan_amount") or 0 for x in xs)
    dollars = {"submitted": money(mine), "capital_review": money([x for x in mine if x["capital_review"]]), "loi": money([x for x in mine if x["loi"]]),
               "unsized": sum(1 for x in mine if not x.get("requested_loan_amount"))}
    q = lambda x: f"{x['submitted'][:4]} Q{(int(x['submitted'][5:7]) - 1) // 3 + 1}"
    by_q = {k: PD.funnel_of([x for x in mine if q(x) == k]) for k in sorted({q(x) for x in mine})}
    # weighted pipeline: each open deal x the share of 2026 deals at its stage that went on to LOI (same cohort)
    T_ = fun["team"]
    p_loi = {"New Submission": T_["loi"] / T_["submitted"] if T_["submitted"] else None,
             "Capital Review": T_["loi"] / T_["capital_review"] if T_["capital_review"] else None}
    today_ = dt.date.fromisoformat(d["date"])
    for x in d.get("open", []):
        x["close_passed"] = bool(x.get("close_date") and x["close_date"] < d["date"])
        u = x.get("lots") if x.get("lots") is not None else x.get("units")
        x["lots_check"] = u is not None and (u < 5 or u > 1000)   # buy box is 5+ lots; over 1,000 on one deal reads as a portfolio
    aging = {}
    for x in d.get("open", []):
        if x.get("owner_id") not in tag_of or x["stage"] in ("LOI Issued", "Document Gathering", "Underwriting", "Clear to Close"):
            continue
        b = "0-14 days" if (x.get("days_in_stage") or 0) <= 14 else "15-30 days" if x["days_in_stage"] <= 30 else "over 30 days"
        a = aging.setdefault(b, {"n": 0, "v": 0}); a["n"] += 1; a["v"] += x.get("requested_loan_amount") or 0
    lost_money = {}
    for t in list(tag_of.values()) + ["team"]:
        m = _c.defaultdict(lambda: [0, 0])
        for x in lost:
            if t == "team" or tag_of[x["owner_id"]] == t:
                k = x.get("lost_reason") or "no reason on record"; m[k][0] += 1; m[k][1] += x.get("requested_loan_amount") or 0
        lost_money[t] = sorted(([k, v[0], v[1]] for k, v in m.items()), key=lambda r: -r[2])
    return {"date": d["date"], "pulled_at": d.get("pulled_at"), "since": d["funnel"]["since"],
            "open": [slim(x) for x in d.get("open", []) if x.get("owner_id") in tag_of],
            "holds": sorted((slim(x) for x in mine if x["stage"] == "HOLD"), key=lambda x: x.get("hold") or "", reverse=True),
            "recent_lost": sorted((slim(x) for x in lost if (x.get("lost") or "") >= cut), key=lambda x: x.get("lost") or "", reverse=True),
            "lost_reasons": {t: _c.Counter((x.get("lost_reason") or "no reason on record") for x in lost if t == "team" or tag_of[x["owner_id"]] == t).most_common()
                             for t in list(tag_of.values()) + ["team"]},
            "funnel": fun, "company_funnel": d["funnel"]["all"], "dollars": dollars, "by_quarter": by_q, "p_loi": p_loi, "aging": aging,
            "lost_money": lost_money, "stage_median_days": d.get("stage_median_days") or {},
            "late_stage_days": d.get("late_stage_days")}


def cohort_block(date):
    """New builders, same cohort at every step: attempted -> engaged -> submitted -> Capital Review, per rep, from the newest
    reply-rate-by-touches.json (scripts/scoreboard_touches.py; HubSpot only). Dated: the page says which day it was run."""
    import glob as _g
    fs = sorted(f for f in _g.glob(os.path.join(ROOT, "runs", "*", "reply-rate-by-touches.json")) if f.split(os.sep)[-2] <= date)
    d = jl(fs[-1]) if fs else None
    if not d:
        return None
    out = {"run_date": str(d.get("run_date"))[:10], "since": str(d.get("window_start"))[:10], "reps": {}}
    for tag, _n, _s in REPS:
        a = ((d.get("reps") or {}).get(tag) or {}).get("all") or {}
        if a:
            out["reps"][tag] = {"attempted": a.get("n"), "engaged": a.get("replied"), "submitted": a.get("submitted_all"),
                                "capital_review": a.get("capital_review_all")}
    return out


def relationships(date):
    """The companies each rep owns at Engaged or later in HubSpot (the My Projects pull): the existing relationships the
    submissions goal rests on. Name, stage, engaged date, last logged call or email, deals on record."""
    p = os.path.join(ROOT, "runs", date, "raw", "my-projects", "companies.csv")
    tag_of = {r["owner_id"]: r["tag"] for r in T.reps("page")}
    out = {t: [] for t in tag_of.values()}
    LIFE = {"salesqualifiedlead": "Engaged", "opportunity": "Opportunity", "customer": "Customer"}
    for r in rd(p):
        t = tag_of.get(r.get("owner_id"))
        if not t:
            continue
        last = max([x for x in (r.get("last_call"), r.get("last_email")) if x] or [""])
        out[t].append({"company": __import__("html").unescape(r.get("name") or "").strip() or "(name not on record)", "stage": LIFE.get(r.get("lifecyclestage"), r.get("lifecyclestage")),
                       "engaged": r.get("engaged_date") or None, "last_touch": last or None, "deals": int(r.get("num_deals") or 0),
                       "quiet": (not last) or (dt.date.fromisoformat(date) - dt.date.fromisoformat(last)).days > 30})
    for t in out:
        out[t].sort(key=lambda x: (x["stage"] != "Engaged", -x["deals"], x["last_touch"] or ""))
    return out


def loop_due_range(st, tag, a, b):
    """Loop steps due from day a to day b (Mon to today: the week's quota so far) and how many were done."""
    ps = [p for s in (((st.get("reps") or {}).get(tag) or {}).get("slots") or []) for p in (s.get("plays") or [])
          if a <= str(p.get("due") or "") <= b and p.get("status") not in ("control", "not started", "off")]
    return {"due": len(ps), "done": sum(1 for p in ps if p.get("done"))}


def loop_due(st, tag, day):
    """Loop steps due on a day for a rep's Rough builders, and how many were done (the daily pace the Loop sets)."""
    ps = [p for s in (((st.get("reps") or {}).get(tag) or {}).get("slots") or []) for p in (s.get("plays") or [])
          if p.get("due") == day and p.get("status") not in ("control", "not started", "off")]
    return {"due": len(ps), "done": sum(1 for p in ps if p.get("done"))}


def engaged_names(st, tag):
    """Each Rough builder that engaged with a real response (the goal's count), with its project and the rep's Quick check."""
    out = []
    for x in (((st.get("reps") or {}).get(tag) or {}).get("exited") or []):
        r = str(x.get("reason", ""))
        if not r.startswith("engaged") or "HubSpot lifecycle" in r:
            continue
        c = x.get("check") or {}
        out.append({"builder": x.get("builder", ""), "date": str(x.get("event_date", ""))[:10], "project": "" if (c.get("project_ok") or "") == "Not theirs" else (x.get("project") or ""),   # a project the rep said is not theirs is not named (check_run not_theirs)
                    "lots": x.get("lots") or "", "metro": x.get("metro") or "", "checked": bool(c),
                    "project_ok": c.get("project_ok") or "", "financing": c.get("financing") or ""})
    return sorted(out, key=lambda y: y["date"])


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
        p8 = [by.get((w0 - dt.timedelta(days=7 * i)).isoformat()) or {} for i in (8, 7, 6, 5)]
        tot8 = lambda k: sum(w[k] for w in p8) if all(w.get(k) is not None for w in p8) else None
        tracked = [m for m in p4m if rough_from and m + dt.timedelta(days=6) >= rough_from]
        rs = (st.get("reps") or {}).get(tag) or {}
        real = [x for x in (rs.get("exited") or []) if str(x.get("reason", "")).startswith("engaged") and "HubSpot lifecycle" not in str(x.get("reason", ""))]
        entered_n = sum(1 for s in (rs.get("slots") or []) if s.get("status") == "filled") + len(rs.get("exited") or [])
        prev = {"started": tot4("new_builders"), "submissions": prev4, "capital_review": tot4("capital_review"),
                "engaged": sum(len(RK.engaged_this_week(st, tag, m, effort_only=True)) for m in tracked) if tracked else None,
                "engaged_since": rough_from.isoformat() if tracked and rough_from > p4m[0] else None, "engaged_weeks": len(tracked) or None}
        prev["before"] = {"started": tot8("new_builders"), "submissions": tot8("submissions"), "capital_review": tot8("capital_review")}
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
        items.append({"kind": "late_loop", "owner": "Reps", "title": "Late Loop steps", "count": n,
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
    DL = out.get("deals") or {}
    stuck = [d for d in DL.get("open", []) if d.get("stuck")]
    if stuck:
        items.append({"kind": "stuck_deal", "owner": "Capital Team (Gavin), with Ryan", "title": "Deals stuck in a stage", "count": len(stuck), "data": stuck,
                      "action": "Ryan asks Gavin for a decision or a dated next step on each; a deal that is not moving gets a date or a Lost reason. The days are the pipeline's, not the rep's.",
                      "source": "HubSpot Builder Deal Pipeline, date entered current stage"})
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
    nx_ = [d for d in DL.get("open", []) if not d.get("next_step")]
    if nx_:
        items.append({"kind": "no_next_step", "owner": "Reps", "title": "Open deals with no next step", "count": len(nx_),
                      "data": {"rows": nx_, "total": len(DL["open"])},
                      "action": "Type a dated next step in HubSpot's Next step field on each of your open deals today; a deal with none cannot be forecast.",
                      "source": "HubSpot deal property Next step (hs_next_step)"})
    if DL.get("holds"):
        nt.append({"what": "HOLD reason", "why": f"HubSpot has no HOLD reason field; {len(DL['holds'])} deals submitted in {DL['since'][:4]} sit on HOLD"})
    if nt:
        items.append({"kind": "not_tracked", "owner": "Ron", "title": "Not tracked yet", "count": len(nt), "data": nt,
                      "action": "Ron: add the missing fields (on his HubSpot list); reps fill Next step on every open deal.", "source": "HubSpot properties"})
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
/* Avenue One colors on this tab, no red (Ryan, 2026-12-15: "adjust the rest of the tab to Avenue One colors too (no red)").
   Status reads by depth of blue: solid Dark Blue = act now, Blue 100 = watch, Blue 50 = fine. Yellow stays the game's one accent. */
/* 4-color palette (Ryan, 2026-12-15: "use the scoreboard mock, but make the white background in the top section grey"; replaces the
   all-blue "no red" scheme above). Blue = act/navigate · Red (pastel) = a rep is late · Grey = everything else. */
:root{--k-bad:#C0392B;--k-bad-soft:#FCE4E1;--k-warn:var(--k-neutral);--k-warn-soft:var(--k-neutral-soft);--k-ok:var(--k-neutral);--k-ok-soft:var(--k-neutral-soft);--sb-game:#E9EBEF}
@media (prefers-color-scheme:dark){:root{--k-bad:#FF8A80;--k-bad-soft:#45191A;--sb-game:#23262F}}
.k-chip[data-tone=bad]{background:var(--k-bad-soft);color:var(--k-bad)}.k-chip[data-tone=warn],.k-chip[data-tone=ok]{background:var(--k-neutral-soft);color:var(--k-neutral)}
.k-chip[data-tone]::before{display:none}
*{box-sizing:border-box;min-width:0}
body{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 40px}
.cols{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:18px;margin-top:16px}
@media(max-width:860px){.cols{grid-template-columns:minmax(0,1fr)}}
.bars{display:flex;align-items:flex-end;gap:6px;height:130px;padding-top:16px;border-bottom:1px solid var(--k-border)}
.bars .b{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:3px}
.bars .b i{display:block;width:100%;max-width:34px;background:var(--k-border-2);border-radius:3px 3px 0 0}.bars .b.cur i{background:var(--k-neutral)}
.bars .b span{font-size:12px;font-variant-numeric:tabular-nums;color:var(--k-text-2)}
.blab{display:flex;gap:6px}.blab span{flex:1;text-align:center;font-size:12px;color:var(--k-text-2)}
.deal{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:8px 0;border-top:1px solid var(--k-border);font-size:14px}
.erow{display:grid;grid-template-columns:minmax(0,16em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;padding:6px 0}
.erow .en small{display:block;color:var(--k-text-2);font-size:12px}
.erow .et{position:relative;height:22px;background:var(--k-surface-2);border-radius:4px}
.erow .et i{position:absolute;left:0;top:0;bottom:0;background:var(--k-neutral);border-radius:4px}
.erow .et .g1,.erow .et .g2{position:absolute;top:-4px;bottom:-4px;width:3px;border-radius:1px}
.erow .et .g1{background:var(--k-text-2)}.erow .et .g2{background:var(--k-ok)}
.erow .ev{font:600 20px var(--k-f-num);text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:600px){.erow{grid-template-columns:minmax(0,1fr) 4em}.erow .et{grid-column:1/-1}}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--k-text-2);margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.repgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.repcard h3{font:600 16px var(--k-f-body);margin:0 0 8px}
.repcard .k-tiles{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-bottom:10px}
@media(max-width:600px){.repcard .k-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}
.repcard .k-tile{padding:8px 10px}.repcard .k-tile .k-tl{font-size:12px;font-weight:400;order:2}
.late{font-size:13px;margin:0;padding-left:18px}.late li{margin:2px 0}
.banner{background:var(--k-surface-2);border-radius:var(--k-r-md);padding:8px 12px;font-size:13px;margin-top:10px}
details.src summary{cursor:pointer;font-weight:600}details.src{font-size:13px;color:var(--k-text-2)}details.src li{margin:3px 0}
.empty{color:var(--k-text-2);font-style:italic}
.up{color:var(--k-ok)}.dn{color:var(--k-bad)}
#s-att .k-list li{font-size:14px}
.cl-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 18px}.cl-head h2{margin:0;font-size:20px}
.cl-key{display:inline-flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12px;color:var(--k-text-2)}.cl-key .cl-stars{margin-left:12px;font-size:13px}
.cl-sw{display:inline-block;width:34px;height:10px;border-radius:3px;background:linear-gradient(90deg,#E5F2FF,#0073E6)}
.cl-wrap{overflow-x:auto;margin-top:8px}.cl{border-collapse:separate;border-spacing:4px 3px;width:100%;min-width:960px;table-layout:fixed}
.cl th{font:600 12px var(--k-f-body);color:var(--k-text-2);text-align:center;padding:0 2px}.cl .cl-r{width:66px;text-align:left}
.cl .cl-l{width:108px;text-align:right;font:400 12px var(--k-f-body);color:var(--k-text-2);padding-right:6px}
.cl .cl-gap{border-left:12px solid var(--panel,#fff)}
.cl-c{height:40px;text-align:center;border-radius:6px;font:600 16px var(--k-f-num);font-variant-numeric:tabular-nums}
.cl-c.s0{background:#FFFFFF;box-shadow:inset 0 0 0 1px var(--k-border-2);color:var(--k-text-3)}
.cl-c.s1{background:#E5F2FF;color:#004080}.cl-c.s2{background:#B3D8FF;color:#004080}.cl-c.s3{background:#4CA6FF;color:#FFFFFF}.cl-c.s4{background:#0073E6;color:#FFFFFF}
.cl-c.cl-h{background:var(--k-surface-2);color:var(--k-text-3);font:400 12px var(--k-f-body)}
.cl-e0{height:30px;border-radius:6px;background:var(--k-surface-2)}
.cl-e1{height:30px;border-radius:6px;background:#E5F2FF;box-shadow:inset 0 0 0 1.5px #0073E6;text-align:center}
.cl-stars{color:#0073E6;font-size:16px;letter-spacing:2px;font-weight:700}
.cl-rg td,.cl-rg th{padding-bottom:10px}
.cl .cl-tot{width:170px;text-align:left;font-size:13px;color:var(--k-text-2);padding-left:10px}.cl td.cl-tot b{font:600 16px var(--k-f-num);color:var(--k-text)}.cl td.cl-tot b.cl-g{color:#0073E6}
.cl-none{color:var(--k-text-3)}
@media(max-width:600px){.cl{min-width:0;border-spacing:3px 3px}.cl .cl-old{display:none}.cl .cl-l{width:58px;font-size:12px}.cl .cl-r{width:46px}.cl .cl-tot{width:64px;font-size:12px;padding-left:4px}.cl td.cl-tot b{font-size:13px}.cl-c{font-size:14px}.cl .cl-gap{border-left:0}}
.cl-wins{font-size:13px;color:var(--k-text-2);margin:6px 0 0;line-height:1.6}.cl-wins b{color:#0073E6}
.cl-src{font-size:12px;color:var(--k-text-3);margin:4px 0 0}
.at-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:8px 0 4px}
.at-tile{display:flex;flex-direction:column;gap:2px;padding:8px 12px;border-radius:var(--k-r-md);border:1px solid var(--k-border);border-left:4px solid var(--k-border-2);text-decoration:none;color:var(--k-text)}
.at-tile span{font-size:12px;color:var(--k-text-2)}.at-tile b{font:600 20px var(--k-f-num)}
.at-tile.t-bad{border-left-color:#004080}.at-tile.t-warn{border-left-color:#80C0FF}.at-tile.t-neutral{border-left-color:var(--k-border-2)}
.at-blk{border-top:1px solid var(--k-border);padding:12px 0 10px}
.at-h{display:flex;align-items:center;gap:8px;margin-bottom:8px}.at-h b{font-size:14px}.at-own{margin-left:auto;font-size:12px;color:var(--k-text-2);font-weight:600}
.at-row{display:flex;align-items:center;gap:12px;padding:4px 0;font-size:14px;flex-wrap:wrap}
.at-rep{display:inline-flex;align-items:center;gap:6px;min-width:84px}.at-rep b{font:600 16px var(--k-f-num)}
.at-dots{display:flex;flex-wrap:wrap;gap:6px}
.at-dot{display:inline-flex;align-items:center;gap:5px;padding:2px 8px 2px 6px;border-radius:999px;background:var(--k-surface-2);font-size:13px}
.at-dot i{width:10px;height:10px;border-radius:50%;background:#80C0FF;flex:none}.at-dot.d4 i,.at-dot.d5 i{background:#004080}
.at-dot em{font-style:normal;color:var(--k-text-2);font-variant-numeric:tabular-nums}
.at-key{display:flex;gap:12px;margin-top:4px}.at-key .at-dot{background:none;padding:0;font-size:12px;color:var(--k-text-2)}
.at-bars{display:flex;flex-direction:column;gap:4px;flex:1 1 260px;max-width:520px}
.at-bar{position:relative;height:20px;background:var(--k-surface-2);border-radius:4px}
.at-bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;min-width:3px}.at-bar i.c{background:#0073E6}.at-bar i.m{background:var(--k-border-2)}
.at-bar b{position:relative;padding-left:8px;font-size:12px;line-height:20px;font-weight:600}
.at-need{font-size:12px;color:var(--k-text-2)}
.at-t{font-size:13px}.at-neu .at-up,.at-neu .at-dn{color:var(--k-text-2)}.at-t td,.at-t th{padding:5px 8px}.at-up{color:#004080;font-weight:600}.at-dn{color:var(--k-ok);font-weight:600}
.at-do{font-size:13px;margin-top:6px}.at-src{display:block;font-size:12px;color:var(--k-text-3)}
.sb-det{margin:var(--k-sp-4) 0}.sb-det>summary{cursor:pointer;font-weight:600;color:var(--k-action);padding:10px 4px}.sb-det>.k-card{margin-top:var(--k-sp-3)}
.at-fold{margin-top:10px}.at-fold>summary{cursor:pointer;color:var(--k-action);font-weight:600}
#s-goal .gl-t th small{display:block;font-weight:400;color:var(--k-text-2);font-size:12px}#s-goal .gl-c b{font:600 20px/1.2 var(--k-f-num)}#s-goal .gl-c small{color:var(--k-text-2)}
#s-goal .gl-sub{display:block;font-size:12px;color:var(--k-text-2);margin-top:2px}#s-goal .gl-t td,#s-goal .gl-t th{padding:10px 6px;vertical-align:top}#s-goal .gl-t tbody th{text-align:left;white-space:nowrap}
#s-goal .gl-team td,#s-goal .gl-team th{border-top:2px solid var(--k-border-2);background:var(--k-surface-2)}.gl-takes{margin:10px 0 0;padding-left:18px;font-size:14px}.gl-takes li{margin:3px 0}
#s-goal .gl-h{display:grid;grid-template-columns:1fr}#s-goal .gl-s{display:grid;grid-template-columns:1fr 1fr;margin-top:8px}#s-goal .k-tile{max-width:none;width:auto}
#s-goal .gl-p td{color:var(--k-text-3,var(--k-text-2));font-size:13px}#s-goal .k-table td:first-child small{white-space:nowrap}#s-goal .k-table td:first-child{white-space:nowrap}
/* Avenue One brand (Ryan, 2026-12-15: "use Avenue One colors"): Dark Blue band, Blue 800 cards alike, Yellow only on the leader */
#s-game{font-family:Montserrat,var(--k-f-body);background:#004080;color:#FFFFFF;border-radius:var(--k-r-lg);padding:18px 16px;margin:0 0 var(--k-sp-4)}
#s-game .g-h{text-align:center;color:#B3D8FF;font-size:12px;letter-spacing:.16em;text-transform:uppercase}
#s-game .g-r{text-align:center;color:#B3D8FF;font-size:13px;margin:2px 0 10px}#s-game .g-st{text-align:center;font-size:24px;font-weight:800;margin:0 0 12px}
#s-game .g-vs{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;max-width:760px;margin:0 auto}#s-game .g-v{align-self:center;color:#B3D8FF;font-weight:800}
#s-game .g-pic{display:block;width:150px;height:auto;margin:0 auto 12px;border:3px solid #FFFFFF;border-radius:8px;image-rendering:pixelated;box-shadow:0 0 0 2px #0059B2}#s-game .g-p.lead .g-pic{border-color:#FFE666}
@media(max-width:560px){#s-game .g-pic{width:120px}}
#s-game .g-p{background:#002952;border:2px solid #0059B2;border-radius:14px;padding:14px 16px;text-align:center}#s-game .g-p.lead{border-color:#FFE666}
#s-game .g-p.lead .g-nm::before{content:"👑 "}#s-game .g-nm{font-size:18px;font-weight:800}
#s-game .g-sc{font:700 60px/1 Montserrat,var(--k-f-num);margin-top:6px;font-variant-numeric:tabular-nums}#s-game .g-pt{color:#B3D8FF;font-size:11px;letter-spacing:.12em;text-transform:uppercase}
#s-game table{width:100%;margin-top:10px;border-collapse:collapse;font-size:13.5px}#s-game td{padding:4px 0;border-top:1px solid #0059B2;text-align:left;color:#B3D8FF}
#s-game td.n{text-align:right;color:#FFFFFF;font-weight:700}#s-game td.x{text-align:right;width:3em}#s-game small{color:#B3D8FF}
#s-game .g-strip{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;max-width:1000px;margin:14px auto 0}
#s-game .g-w{background:#002952;border:1px solid #0059B2;border-radius:10px;padding:8px 6px;text-align:center;min-width:0}
#s-game .g-w.past{background:transparent;border-style:dashed}#s-game .g-w.live{border:2px solid #FFFFFF}#s-game .g-w.future{opacity:.6}
#s-game .g-wl{font-weight:700;font-size:13px}#s-game .g-wd{color:#B3D8FF;font-size:11px}#s-game .g-ww{font-weight:700;font-size:13px;margin-top:4px}#s-game .g-ws{color:#B3D8FF;font-size:11px;min-height:14px}
#s-game .g-lg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 16px;max-width:1000px;margin:14px auto 0;padding-top:12px;border-top:1px solid #0059B2}
#s-game .g-li{display:flex;gap:8px;align-items:baseline;font-size:12.5px;color:#B3D8FF}#s-game .g-li b{flex:none;min-width:30px;text-align:center;background:#FFFFFF;color:#004080;border-radius:6px;padding:1px 4px;font-size:13px}#s-game .g-li em{font-style:normal;font-weight:700;color:#FFFFFF}
@media(max-width:760px){#s-game .g-strip{grid-template-columns:repeat(4,minmax(0,1fr))}#s-game .g-lg{grid-template-columns:1fr}}
#s-game .g-lr{margin-top:8px;color:#B3D8FF;font-size:12.5px}#s-game .g-lr b{color:#FFFFFF}#s-game .g-ft{color:#B3D8FF;font-size:12px;text-align:center;margin-top:12px}
@media(max-width:560px){#s-game .g-vs{grid-template-columns:1fr}#s-game .g-v{display:none}#s-game .g-sc{font-size:48px}}
#s-top{border-left:4px solid var(--k-border)}
/* the game, in the palette: a grey band, white cards, dark text; the leader keeps its crown, the live level a dark outline */
#s-game{background:var(--sb-game);color:var(--k-text);border:1px solid var(--k-border)}
#s-game .g-h,#s-game .g-r,#s-game .g-v,#s-game .g-pt,#s-game td,#s-game small,#s-game .g-wd,#s-game .g-ws,#s-game .g-li,#s-game .g-lr,#s-game .g-ft{color:var(--k-text-2)}
#s-game td.n,#s-game .g-lr b,#s-game .g-li em{color:var(--k-text)}
#s-game .g-p,#s-game .g-w{background:var(--k-surface);border-color:var(--k-border)}#s-game .g-p.lead{border-color:var(--k-text)}
#s-game .g-w.past{background:var(--k-surface)}#s-game .g-w.live{border-color:#004080;box-shadow:0 0 0 1px #004080}   /* Ryan, 2026-12-15: "you don't need to force the yellow ... just use a blue or dark blue": this week's level in Avenue One Dark Blue */
@media (prefers-color-scheme:dark){#s-game .g-w.live{border-color:#80C0FF;box-shadow:0 0 0 1px #80C0FF}}
#s-game td,#s-game .g-lg{border-color:var(--k-border)}
/* Avenue One Yellow = a win, its only meaning on rep surfaces (Ryan, 2026-12-15: "a"): the Project submission key, and a badge when a rep has one */
#s-game .g-win{display:inline-block;background:#FFE666;color:#111317;border:1px solid #E0C200;border-radius:999px;padding:0 7px;font-weight:700;font-size:12px;margin-left:6px}
#s-game .g-li b.g-winb{background:#FFE666;color:#111317;border-color:#E0C200}#s-game .g-li b{background:var(--k-surface);color:var(--k-text);border:1px solid var(--k-border)}
/* 80s arcade band (Ryan, 2026-12-15: "how can the scoreboard feel more like an 80s video game?", then points x100,000, "remove the leading 0 ... add a
   comma", and coin "A"): pixel font on titles and scores, dark CRT screen with scanlines, blues only; yellow stays the win (the +300,000 key, the coin). */
#s-game{background:#0B1020;color:#E6EDF7;border:4px solid #004080;border-radius:6px;position:relative;overflow:hidden;box-shadow:inset 0 0 60px rgba(0,115,230,.35)}
#s-game::after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(255,255,255,.04) 0 1px,transparent 1px 3px)}
#s-game .g-h,#s-game .g-st,#s-game .g-nm,#s-game .g-sc,#s-game .g-pt,#s-game .g-wl,#s-game .g-ww,#s-game .g-v,#s-game .g-li b,#s-game .g-tk{font-family:"Press Start 2P",monospace;letter-spacing:0;text-transform:uppercase;font-weight:400}
#s-game .g-h,#s-game .g-pt,#s-game .g-nm,#s-game .g-v,#s-game .g-tk{color:#80C0FF}#s-game .g-h{font-size:12px}
#s-game .g-st{font-size:22px;margin:10px 0 18px;color:#FFFFFF;text-shadow:0 0 8px #0073E6}
#s-game .g-p,#s-game .g-w,#s-game .g-w.past{background:#111A33;border:3px solid #2A3A66;border-radius:4px}#s-game .g-w{border-width:2px}
#s-game .g-p.lead{border-color:#80C0FF}#s-game .g-p.lead .g-nm::before{content:none}
#s-game .g-nm{font-size:14px}#s-game .g-sc{font-size:40px;margin:14px 0 10px;color:#FFFFFF;text-shadow:0 0 10px #0073E6}#s-game .g-pt{font-size:12px}
#s-game td,#s-game small,#s-game .g-wd,#s-game .g-ws,#s-game .g-li,#s-game .g-lr,#s-game .g-ft{color:#C9D6EA;border-color:#2A3A66}
#s-game td.n,#s-game .g-lr b,#s-game .g-li em,#s-game .g-wl,#s-game .g-ww{color:#FFFFFF}#s-game td.x{width:7em;white-space:nowrap}
#s-game .g-w.live{border:3px solid #80C0FF;box-shadow:0 0 12px #0073E6}#s-game .g-w.future{opacity:.6}
#s-game .g-wl{font-size:12px}#s-game .g-ww{font-size:12px;line-height:1.5;margin-top:8px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px}#s-game .g-ws{white-space:nowrap;font-size:12px}#s-game .g-wd{font-size:12px}
#s-game .g-v{font-size:16px}#s-game .g-lg{border-color:#2A3A66}
#s-game .g-li b{font-size:12px;min-width:110px;background:#111A33;color:#FFFFFF;border:2px solid #2A3A66}#s-game .g-li b.g-winb{background:#FFE666;color:#111317;border-color:#FFE666}
#s-game .g-tk{font-size:12px;line-height:1.6;text-align:center;margin-top:14px}#s-game .g-coin{flex:none;vertical-align:middle}
/* Ryan, 2026-12-17: "the key focus is the weekly engagements and project submissions. Those need to be larger and you can make
   the history boxes below smaller": the two counts lead each card in the pixel font; the level strip shrinks to a compact row */
#s-game .g-p table{font-size:17px;margin-top:14px}#s-game .g-p td{padding:10px 0;vertical-align:middle;color:#FFFFFF;font-weight:600}
#s-game .g-p td.n{font:400 34px/1 "Press Start 2P",monospace;color:#FFFFFF;text-shadow:0 0 8px #0073E6;width:2.6em}
#s-game .g-p td.x{font-size:13px;color:#C9D6EA;font-weight:400}#s-game .g-p .g-win{font-size:13px}
#s-game .g-vs{margin-top:14px}#s-game .g-sc{font-size:25.5px;margin:10px 0 6px}   /* Ryan, 2026-12-17: total scores 15% smaller (30px -> 25.5px) */
#s-game .g-strip{max-width:760px;gap:4px;margin-top:12px}#s-game .g-w{padding:4px 3px;border-width:1px}#s-game .g-w.live{border-width:2px}
#s-game .g-vs{max-width:920px}#s-game .g-strip{max-width:920px}#s-game .g-strip{grid-template-columns:repeat(var(--n,6),minmax(0,1fr))}@media(max-width:760px){#s-game .g-strip{grid-template-columns:repeat(3,minmax(0,1fr))}}
#s-game .g-wl,#s-game .g-ww{font-size:9px}#s-game .g-wd,#s-game .g-ws{font-size:10px;min-height:0;white-space:normal;line-height:1.3}#s-game .g-ww{margin-top:3px;gap:3px}#s-game .g-w .g-coin{width:12px;height:12px}
@media(max-width:560px){#s-game .g-p td.n{font-size:26px}#s-game .g-p table{font-size:15px}}
/* Ryan, 2026-12-18: "add the referee to the scoreboard. put the ref in between the two boxers, just below the "vs". remove the
   larger boxes around the pictures and the numbers, and make them surround only the "new builder engaged and project submission"" */
#s-game .g-v{display:flex;flex-direction:column;align-items:center;gap:16px}#s-game .g-ref{display:block;width:120px;height:auto;image-rendering:pixelated}
#s-game .g-p,#s-game .g-p.lead{background:none;border:0;box-shadow:none;padding:0 4px}
#s-game .g-p table{width:100%;background:#111A33;border:3px solid #2A3A66;border-radius:4px;border-collapse:separate;border-spacing:0;padding:2px 14px}#s-game .g-p.lead table{border-color:#80C0FF}
#s-game .g-p tr:last-child td{border-bottom:0}
#s-game .g-tw{font:400 10px "Press Start 2P",monospace;color:#80C0FF;text-transform:uppercase;margin:14px 0 -6px;text-align:left;padding-left:4px}
#s-game .g-ws span{display:block;white-space:nowrap}#s-game .g-ws{margin-top:8px}@media(max-width:760px){#s-game .g-ws span{white-space:normal}}
#s-game .g-art{display:block;width:100%;max-width:920px;height:auto;margin:18px auto 0;border:3px solid #2A3A66;border-radius:4px;image-rendering:pixelated}
.dn{color:var(--k-text-2)}.at-tile.t-bad{border-left-color:var(--k-bad)}.at-tile.t-bad b{color:var(--k-bad)}.at-tile.t-warn{border-left-color:var(--k-border-2)}
.tp-d i{background:#8A91A0!important}.at-bar i.c{background:#8A91A0}.tp-ck{list-style:none;margin:0 0 10px;padding:0;font-size:14px}.tp-ck li{margin:3px 0}.tp-t td,.tp-t th{padding:6px 10px;vertical-align:middle}
@media(max-width:600px){table.k-stack,table.k-stack tbody,table.k-stack tr,table.k-stack td,table.k-stack th{display:block;width:auto;text-align:left}
table.k-stack thead{display:none}table.k-stack tr{border:1px solid var(--k-border);border-radius:var(--k-r-md);padding:8px 10px;margin:0 0 8px}
table.k-stack td,table.k-stack th{border:0;padding:3px 0!important}table.k-stack td[data-l]::before{content:attr(data-l)": ";color:var(--k-text-2);font-size:12px;font-weight:600}
table.k-stack td:empty{display:none}}
.tp-wk{display:inline-flex;align-items:flex-end;gap:3px;vertical-align:bottom}.tp-d{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;width:14px;height:52px}.tp-d.tp-mon{margin-left:9px}.tp-d i{display:block;width:10px;background:#0059B2;border-radius:2px 2px 0 0}.tp-d b{font:600 12px/1 var(--k-f-body);color:var(--k-text-2);margin-top:3px}.tp-d .tp-v{font:600 12px/1 var(--k-f-num);color:var(--k-text-2);margin-bottom:2px;min-height:9px}.tp-tot{display:block;margin-top:2px}
.tp-sp{display:inline-flex;align-items:flex-end;gap:2px;height:18px;vertical-align:middle}.tp-sp i{display:block;width:5px;background:var(--k-neutral);border-radius:1px}
.st-t td,.st-t th{padding:6px 10px}.fc-l{font-size:14px;margin:6px 0}
.fn-g{font-size:12px;color:var(--k-text-2)}.fn-g.ok{color:var(--k-ok)}.fn-g.bad{color:var(--k-warn)}#s-top .tp-call{font-size:16px;margin:0 0 6px}#s-top .tp-l{margin:6px 0 0;font-size:14px}

#s-goal .gl-who{display:flex;flex-direction:column;gap:5px;align-items:flex-start}#s-goal .gl-rank{font-size:12px;color:var(--k-text-2);font-weight:400}
.gl-eng{margin:10px 0 0;font-size:14px}.gl-eng ul{margin:4px 0 0;padding-left:18px}.gl-eng li{margin:3px 0}.gl-eng small{color:var(--k-text-2)}
.fn-t td,.fn-t th{padding:8px 10px;vertical-align:top}.fn-t td.n b{font:600 20px/1.2 var(--k-f-num)}.fn-t .fn-r{display:block;font-size:12px;color:var(--k-text-2);margin-top:2px}.fn-t .fn-r b{font:600 13px var(--k-f-body);color:var(--k-text)}
.fn-t .fn-team td,.fn-t .fn-team th{background:var(--k-surface-2);border-top:2px solid var(--k-border-2)}.fn-t tbody th{text-align:left;white-space:nowrap}
.fn-bar{display:block;height:6px;border-radius:3px;background:var(--k-surface-2);margin-top:5px;max-width:120px;margin-left:auto}.fn-bar i{display:block;height:6px;border-radius:3px;background:var(--k-neutral)}
.dl-t td,.dl-t th{padding:7px 10px}.dl-t td:first-child{font-weight:600}.dl-sum{display:flex;flex-wrap:wrap;gap:6px 8px;margin:6px 0 10px;font-size:13px}
.dl-sum span{background:var(--k-surface-2);border-radius:var(--k-r-md);padding:4px 9px}.dl-sum b{font-variant-numeric:tabular-nums}
.sc-h3{font:600 14px var(--k-f-body);margin:18px 0 2px}
#s-att details{margin-top:6px;font-size:13px}#s-att summary{cursor:pointer;color:var(--k-action);font-weight:600}
</style>
<header class="mhead"><div class="mh-l"><h1>Scoreboard</h1><p class="mh-sub" id="sub"></p></div>
<div class="mh-r"><div class="k-seg" id="repsw" role="group" aria-label="Who"></div><div class="k-seg" id="vwsw" role="group" aria-label="View"></div></div></header>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&display=swap">
<style>/* Ryan, 2026-12-18: "remove everything below "Cadence: 6 touches in 15 business days, at least 3 calls"; remove "the Rough
   this week section"; remove "needs attention"". The renderers still run (other code reads their sections); nothing shows */
#s-att,#s-rough,#s-act,#s-split,#s-src,#persw{display:none!important}
/* Ryan, 2026-12-18: This week and the 2027 Q1 goals in the game's arcade style; the 4-week round card sits in a fold below them */
#s-top,#s-q1{font-family:Montserrat,var(--k-f-body);background:#0B1020;color:#E6EDF7;border:4px solid #004080;border-radius:6px;box-shadow:inset 0 0 60px rgba(0,115,230,.35);padding:18px 16px;margin:0 0 var(--k-sp-4)}
#s-top .aw-h,#s-q1 .aw-h{font:400 14px/1.3 "Press Start 2P",monospace;color:#80C0FF;text-transform:uppercase;text-align:center;margin:0 0 8px}
#s-top .aw-sub,#s-q1 .aw-sub{text-align:center;color:#C9D6EA;font-size:13px;margin:0 0 16px}
#s-top .aw-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;max-width:920px;margin:0 auto}#s-top .aw-two.one{grid-template-columns:minmax(0,1fr);max-width:460px}
#s-top .aw-rep,#s-q1 .q-mo,#s-q1 .q-m,#s-q1 .q-tg>div{background:#111A33;border:3px solid #2A3A66;border-radius:4px;padding:12px 14px;min-width:0}
#s-top .aw-nm,#s-q1 .q-mt{font:400 12px/1.3 "Press Start 2P",monospace;color:#80C0FF;text-transform:uppercase;margin-bottom:12px}
#s-top .aw-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;text-align:center}
#s-top .aw-stats b{display:block;font:400 20px/1 "Press Start 2P",monospace;color:#FFFFFF;text-shadow:0 0 8px #0073E6;margin-bottom:8px}
#s-top .aw-stats span,#s-top .aw-cap{font-size:12px;color:#C9D6EA}
#s-top .aw-gl{margin-top:10px;padding-top:10px;border-top:1px solid #2A3A66;font-size:13px;color:#C9D6EA}#s-top .aw-gl b{color:#FFE666}
#s-top .aw-sp{margin-top:14px}#s-top .tp-wk{display:flex;width:100%}#s-top .tp-d{flex:1;width:auto}#s-top .tp-d.tp-mon{margin-left:14px}
#s-top .tp-d i{width:70%;background:#2F7FD8!important}#s-top .tp-d b,#s-top .tp-d .tp-v,#s-top .tp-tot{color:#C9D6EA!important}
#s-top .tp-l{color:#E6EDF7;text-align:center;margin-top:14px}
#s-q1 .q-tg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;max-width:1100px;margin:0 auto 14px}#s-q1 .q-tg>div{text-align:center}
#s-q1 .q-nt{font-size:12px;color:#C9D6EA;margin:8px 0 0}
#s-q1 .q-tg em{font:400 12px/1.4 "Press Start 2P",monospace;color:#80C0FF;font-style:normal;text-transform:uppercase}
#s-q1 .q-tg b{display:block;font:400 22px/1 "Press Start 2P",monospace;color:#FFFFFF;text-shadow:0 0 8px #0073E6;margin:10px 0 8px}#s-q1 .q-tg span{font-size:12px;color:#C9D6EA}
#s-q1 .q-ms{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;max-width:1100px;margin:0 auto}
#s-q1 .q-mh{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}#s-q1 .q-mh b{font:400 13px "Press Start 2P",monospace;color:#FFE666;text-transform:uppercase}#s-q1 .q-mh span{font-size:12px;color:#C9D6EA}
#s-q1 .q-mo table{width:100%;border-collapse:collapse;font-size:13px}
#s-q1 .q-mo th{font:600 12px/1.25 var(--k-f-body);color:#80C0FF;text-align:center;padding:4px 2px;border-bottom:1px solid #2A3A66}
#s-q1 .q-mo td{padding:6px 2px;text-align:center;border-bottom:1px solid #1B2A55;color:#FFFFFF;font-variant-numeric:tabular-nums}
#s-q1 .q-mo th:first-child,#s-q1 .q-mo td:first-child{text-align:left}#s-q1 .q-mo td:first-child{color:#C9D6EA}
#s-q1 .q-mo tr.q-tot td{border-top:2px solid #2A3A66;border-bottom:0;font-weight:700;color:#FFE666}#s-q1 .q-a{color:#75E0A7}
#s-q1 .q-now{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;max-width:1100px;margin:14px auto 0}
#s-q1 .q-r{display:grid;grid-template-columns:110px minmax(0,1fr) 64px;gap:8px;align-items:center;margin:6px 0;font-size:13px;color:#C9D6EA}
#s-q1 .q-t{height:14px;background:#1B2A55;border-radius:2px;overflow:hidden}#s-q1 .q-t i{display:block;height:100%;background:#2F7FD8}#s-q1 .q-t i.g{background:#FFE666}
#s-q1 .q-r b{color:#FFFFFF;text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
#s-top .aw-src,#s-q1 .aw-src{margin-top:12px;font-size:12px;color:#C9D6EA;text-align:center}
@media(max-width:760px){#s-top .aw-two,#s-q1 .q-ms,#s-q1 .q-now{grid-template-columns:minmax(0,1fr)}#s-q1 .q-tg{grid-template-columns:repeat(2,minmax(0,1fr))}#s-top .aw-stats b{font-size:15px}#s-q1 .q-tg b{font-size:18px}}</style>
<section id="s-game" hidden></section>
<section class="k-card" id="s-top" data-vw="today" hidden></section>
<section id="s-q1" data-vw="today" hidden></section>
<details class="sb-det" id="s-detg" data-vw="today"><summary>This round in detail: engaged builders by name, by week, how it is counted</summary>
<section class="k-card" id="s-goal" hidden></section>
</details>
<section class="k-card" id="s-att" data-vw="today" hidden></section>
<section class="k-card" id="s-out" data-vw="pipeline"></section>
<section class="k-card" id="s-rel" data-vw="relationships"></section>
<section class="k-card" id="s-kpi" hidden></section>
<details class="sb-det" id="s-det0" data-vw="today"><summary>Daily effort: last 2 weeks by day</summary>
<section class="k-card" id="s-cal" hidden></section>
<section class="k-card" id="s-rough"></section>
</details>
<details class="sb-det" id="s-det" data-vw="today"><summary>More detail: engagement rate, cadence</summary>
<div class="k-seg" id="persw" role="group" aria-label="Period for Activity logged"></div>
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
/* Build 3 (outside panel, 2026-12-14): a rep's own link (#ben, #mike) opens that rep's private view: own numbers only, no
   switch, no ranking. The page with no # is the manager's view. The page cannot know who is looking; privacy is the default
   each link opens with, not a lock. */
const HASH=(location.hash||"").replace("#","").toLowerCase().split("/"),LOCK=REPS.includes(HASH[0]);if(LOCK)rep=HASH[0];
/* Build 5 (panel round 4: "one screen" vs "show me every deal"): three views. Today is the short daily screen; Pipeline
   holds every deal, the forecast and the funnels, open; Relationships lists every company the reps own at Engaged or later. */
const VW={today:"This week",pipeline:"Pipeline",relationships:"Relationships"};let vw=VW[HASH[1]]?HASH[1]:VW[HASH[0]]?HASH[0]:"today";
const my=d=>MO[+String(d).slice(5,7)-1]+" "+String(d).slice(0,4),pc=(a,b)=>b?Math.round(100*a/b):null;
const fm=x=>x==null?null:!x?"no size":x>=1e6?"$"+(x/1e6).toFixed(x>=1e7?0:1)+"M":"$"+Math.round(x/1e3)+"K";
const gdt=d=>new Date(d+"T12:00:00").toLocaleDateString("en-US",{month:"short",day:"numeric"});
/* forecast: where the 4-week window lands at the pace HubSpot shows for the weeks just before it */
function fcast(r){const G=D.goal,P=(G.reps[r]||{}).prev||{};return {engaged:P.engaged==null||!P.engaged_weeks?null:Math.round(P.engaged/P.engaged_weeks*G.weeks_in_window),submissions:P.submissions??null}}
/* Build 4: a mild tone only on goals a rep does not fully control (CRO5, SM5); the strongest tone is kept for late Loop steps */
const ftone=(x,g)=>x==null?null:D.goal&&D.goal.day_no<8?["week 1: no call yet","neutral"]:x>=g?["on pace","ok"]:["behind pace","warn"];
/* one engaged rate on the page (build 4, CRO3): the same-cohort funnel's, builders first attempted since May 2025 */
function erate(r){const H=((D.cohort||{}).reps||{})[r];return H&&H.attempted?{p:H.engaged/H.attempted,n:H.attempted,e:H.engaged}:null}
const shown=()=>rep==="team"?REPS:[rep];
const sum=(k)=>shown().reduce((a,r)=>{const x=(D.reps[r].periods[per]||{})[k];return x==null||a==null?null:a+x},0);
const perLabel=()=>{const p=D.periods[per]||[];return PER[per]+(p.length?` (${dshort(p[0])}${p[1]&&p[1]!==p[0]?" to "+dshort(p[1]):""})`:"")};
function seg(id,opts,cur,fn){const el=document.getElementById(id);el.innerHTML=opts.map(([k,l])=>`<button type="button" data-k="${k}" aria-pressed="${k===cur}">${e(l)}</button>`).join("");
el.onclick=ev=>{const b=ev.target.closest("button");if(b)fn(b.dataset.k)}}
function head(){const g=D.generated_at?new Date(D.generated_at):null;
document.querySelector(".mhead h1").textContent=LOCK?D.reps[rep].short+"'s Scoreboard":"Scoreboard";
document.getElementById("sub").textContent=(g&&!isNaN(g)?"HubSpot as of "+Kit.stamp(g):"HubSpot pull time "+NR)+" · every number from HubSpot · "+(LOCK?"your own view: the game shows both reps; everything below is only yours":"Ben and Mike");
const sw=document.getElementById("repsw");sw.hidden=LOCK;if(!LOCK)seg("repsw",[["team","Team"],["ben","Ben"],["mike","Mike"]],rep,k=>{rep=k;save();draw()});
seg("persw",Object.entries(PER),per,k=>{per=k;save();draw()});
seg("vwsw",Object.entries(VW),vw,k=>{vw=k;draw();scrollTo(0,0)});
document.querySelectorAll("[data-vw]").forEach(n=>{n.style.display=n.dataset.vw===vw?"":"none"});
document.getElementById("s-src").style.display=vw==="today"?"":"none"}
/* a link to a block inside a closed fold opens the fold and the right view */
document.addEventListener("click",ev=>{const a=ev.target.closest('a[href^="#at-"],a[href="#rel"],a[href^="#pl-"]');if(!a)return;const id=a.getAttribute("href").slice(1);
if(id==="rel"){vw="relationships";draw()}else if(id.startsWith("pl-")){vw="pipeline";draw()}const t=document.getElementById(id==="rel"?"s-rel":id);ev.preventDefault();if(!t)return;let d=t.closest("details");while(d){d.open=true;d=d.parentElement.closest("details")}t.scrollIntoView({block:"start"})});
function save(){try{if(!LOCK)localStorage.setItem("sb-rep",rep);localStorage.setItem("sb-per",per)}catch(_){}}
/* Ryan, 2026-12-07: "everything In the Needs Attention ... should be visually determined Intuitively": typed items from
   scoreboard_page.attention(), one visual per kind, a tile row on top, a "Do:" line and an owner chip on every block */
const AK={no_next_step:["Next step","warn"],stuck_deal:["Stuck","bad"],late_loop:["Late","bad"],logging_gap:["Logging","warn"],hold_no_reason:["HOLD","bad"],data_check:["Check","warn"],not_tracked:["Not tracked","neutral"],unlinked_deals:["Link","warn"],decision:["Decide","bad"]};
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
const AV={no_next_step:a=>reps().map(t=>{const R=a.data.rows.filter(d=>d.rep===t),all=((D.deals||{}).open||[]).filter(d=>d.rep===t).length;return all?`<div class="at-row"><span class="at-rep">${Kit.rep(RN[t])}<b>${all-R.length} of ${all}</b></span><span class="k-muted">open deals with a next step</span><span>${R.map(d=>e(d.deal)).join(" · ")}</span></div>`:""}).join(""),stuck_deal:a=>a.data.filter(d=>reps().includes(d.rep)).map(d=>`<div class="at-row"><span><b>${e(d.deal)}</b> · ${e(d.stage)} for ${d.days_in_stage} days (flag over ${d.stuck_over}) · ${d.requested_loan_amount?e(fm(d.requested_loan_amount)):"size not on record"} · next step: ${d.next_step?e(d.next_step):'<span class="empty">blank</span>'}</span></div>`).join(""),late_loop:attLate,logging_gap:attLog,hold_no_reason:attHold,data_check:attCheck,not_tracked:attNT,unlinked_deals:a=>`<div class="at-row">${a.data.map(x=>`<span>${e(x)}</span>`).join(" · ")}</div>`,decision:a=>`<div class="at-row">${e(a.data)}</div>`};
function tileTxt(a){if(a.kind==="logging_gap"){const R=reps();return `${R.reduce((s,t)=>s+(a.data[t].calls||0),0)} calls · ${R.reduce((s,t)=>s+(a.data[t].emails||0),0)} emails`}
if(a.kind==="hold_no_reason")return String(a.data.filter(d=>rep==="team"||d.owner.startsWith(RN[rep])).length);if(a.kind==="hold_no_reason")return String(a.data.filter(d=>rep==="team"||d.owner.startsWith(RN[rep])).length);if(a.kind==="no_next_step"){const R=a.data.rows.filter(d=>reps().includes(d.rep)).length;return `${R} deals`}if(a.kind==="stuck_deal")return `${a.data.filter(d=>reps().includes(d.rep)).length} deals`;if(a.kind==="late_loop")return `${reps().reduce((s,t)=>s+(a.data[t]||[]).length,0)} builders`;return String(a.count)}
/* Audit, 2026-12-14 (four reviewers): the first screen shows the top 3 things to do; the rest folds; Ron's HubSpot items
   sit in their own fold so they stop crowding the late builders. Order: a decision, late steps, HOLD, then logging. */
const APRI={decision:0,late_loop:1,stuck_deal:2,no_next_step:3,hold_no_reason:4,logging_gap:3,unlinked_deals:4,data_check:5,not_tracked:6};
function flag(){const el=document.getElementById("s-att"),A=(D.attention||[]).filter(a=>a.kind!=="late_loop"||reps().some(t=>(a.data[t]||[]).length)).filter(a=>a.kind!=="logging_gap")   /* UX Lead, 2026-12-14: calls vs emails lives in Activity logged, once */
.filter(a=>a.kind!=="stuck_deal"||a.data.some(d=>reps().includes(d.rep))).filter(a=>a.kind!=="no_next_step"||a.data.rows.some(d=>reps().includes(d.rep)))
.filter(a=>a.kind!=="hold_no_reason"||rep==="team"||a.data.some(d=>d.owner.startsWith(RN[rep]))).filter(a=>a.owner==="Reps")   /* the reps' Scoreboard shows what the reps do (Ryan, 2026-12-15) */
.sort((a,b)=>APRI[a.kind]-APRI[b.kind]);
if(!A.length){el.hidden=true;return}el.hidden=false;
const blk=a=>`<div class="at-blk" id="at-${a.kind}"><div class="at-h">${Kit.chip(AK[a.kind][0],AK[a.kind][1])}<b>${e(a.title)}</b><span class="at-own">Owner: ${e(a.owner)}</span></div>${AV[a.kind](a)}<div class="at-do"><b>Do:</b> ${e(a.action)} <span class="at-src">Source: ${e(a.source)}</span></div></div>`;
const mine=A.filter(a=>a.owner!=="Ron"),ron=A.filter(a=>a.owner==="Ron"),top=mine.slice(0,4),more=mine.slice(4);
el.innerHTML=`<h2>Needs attention</h2><p class="k-cn">Most urgent first. Each block says what to do and who does it.</p>
<div class="at-tiles">${top.map(a=>`<a class="at-tile t-${AK[a.kind][1]}" href="#at-${a.kind}"><span>${e(a.title)}</span><b>${e(tileTxt(a))}</b></a>`).join("")}</div>
<details class="at-fold"><summary>Names and what to do (${top.length+more.length})</summary>${top.map(blk).join("")}${more.map(blk).join("")}</details>
${false?`<details class="at-fold"><summary>For Ron (${ron.length}): HubSpot fields and tracking</summary>${ron.map(blk).join("")}</details>`:""}`}
/* Build 4 (panel round 3): the open deals come first, with close date, next step and a weighted LOI forecast; the two
   same-cohort funnels sit in one fold whose summary line carries the rates against their goals; every rate shows its n;
   the deal funnel has an "other owners" row so it ties to the company total; the existing relationships are named. */
function outcomes(){const H=D.headline,DL=D.deals,CO=D.cohort,S=shown(),el=document.getElementById("s-out");
const pct=(a,b)=>b?Math.round(100*a/b)+"%":"–",bar=(a,b)=>`<span class="fn-bar"><i style="width:${b?Math.min(100,100*a/b):0}%"></i></span>`;
const goalTag=(a,b,g)=>g==null||!b?"":`<span class="fn-g ${100*a/b>=g?"ok":"bad"}">goal ${g}%</span>`;
const cell=(n,of,lab,g)=>`<td class="n"><b>${n??NR}</b>${of==null?"":`<span class="fn-r"><b>${pct(n,of)}</b> ${lab} <small>(n=${of})</small> ${goalTag(n,of,g)}</span>${bar(n,of)}`}</td>`;
const EG=((D.eng_rate||{}).goals||{}).expectation||33;
const sumN=k=>S.reduce((a,t)=>a+((CO&&CO.reps[t]||{})[k]||0),0);
const rowsN=CO?[...S,...(S.length>1?["team"]:[])].map(r=>{const x=r==="team"?{attempted:sumN("attempted"),engaged:sumN("engaged"),submitted:sumN("submitted"),capital_review:sumN("capital_review")}:(CO.reps[r]||{});
return `<tr class="${r==="team"?"fn-team":""}"><th>${r==="team"?"Ben + Mike":Kit.rep(D.reps[r].short)}</th>${cell(x.attempted)}${cell(x.engaged,x.attempted,"of attempted",EG)}${cell(x.submitted,x.engaged,"of engaged")}${cell(x.capital_review,x.submitted,"of submitted")}</tr>`}).join(""):"";
const md=(x,n)=>x==null?"":`<span class="fn-r">median ${x} day${x===1?"":"s"} (n=${n})</span>`;
const dRow=(lab,x,cls)=>`<tr class="${cls||""}"><th>${lab}</th><td class="n"><b>${x.submitted}</b></td><td class="n"><b>${x.capital_review}</b><span class="fn-r"><b>${pct(x.capital_review,x.submitted)}</b> of submitted ${goalTag(x.capital_review,x.submitted,80)}</span>${md(x.median_days_sub_to_cr,x.capital_review)}</td><td class="n"><b>${x.loi}</b><span class="fn-r"><b>${pct(x.loi,x.capital_review)}</b> of Capital Review</span>${md(x.median_days_sub_to_loi,x.loi)}</td><td class="n"><b>${x.lost}</b><span class="fn-r">${x.lost-x.lost_with_reason?x.lost-x.lost_with_reason+" with no reason":"all with a reason"}</span></td><td class="n"><b>${x.hold}</b></td></tr>`;
const rowsD=DL?S.map(r=>dRow(Kit.rep(D.reps[r].short),DL.funnel[r])).join("")+(S.length>1?dRow("Ben + Mike",DL.funnel.team,"fn-team")+dRow("Other owners (departed reps and others)",DL.funnel.other)+dRow("Company",DL.company_funnel,"fn-team"):""):"";
const Q=DL?Object.entries(DL.by_quarter):[];
const O=DL?DL.open.filter(d=>S.includes(d.rep)):[];const sz=d=>fm(d.requested_loan_amount);
const pre=O.filter(d=>d.stage==="New Submission"||d.stage==="Capital Review"),post=O.filter(d=>!pre.includes(d));
const xl=pre.reduce((a,d)=>a+((DL.p_loi||{})[d.stage]||0),0),xv=pre.reduce((a,d)=>a+((DL.p_loi||{})[d.stage]||0)*(d.requested_loan_amount||0),0);
const byStage={};O.forEach(d=>{const k=d.stage;byStage[k]=byStage[k]||{n:0,v:0};byStage[k].n++;byStage[k].v+=d.requested_loan_amount||0});
const ORD=["New Submission","Capital Review","LOI Issued","Document Gathering","Underwriting","Clear to Close"];
const sumline=Object.keys(byStage).sort((a,b)=>ORD.indexOf(a)-ORD.indexOf(b)).map(k=>`<span>${e(k)}: <b>${byStage[k].n}</b> · ${fm(byStage[k].v)}</span>`).join("");
const AG={};pre.forEach(d=>{const k=(d.days_in_stage||0)<=14?"0-14 days":d.days_in_stage<=30?"15-30 days":"over 30 days";AG[k]=AG[k]||{n:0,v:0};AG[k].n++;AG[k].v+=d.requested_loan_amount||0});
const ag=["0-14 days","15-30 days","over 30 days"].map(k=>{const a=AG[k];return a?`${k}: <b>${a.n}</b> (${fm(a.v)})`:""}).filter(Boolean).join(" · ");
const nn=v_=>v_==null?'<span class="empty">'+NR+'</span>':v_;
const dl=O.map(d=>`<tr><td>${e(d.deal)}</td>${S.length>1?`<td>${Kit.rep(D.reps[d.rep].short)}</td>`:""}<td>${e(d.stage)}</td><td class="n">${d.days_in_stage??NR} ${d.stuck?Kit.chip("stuck","bad"):""}</td><td class="n">${sz(d)??'<span class="empty">'+NR+'</span>'}</td><td class="n">${nn(d.lots??d.units)}${d.lots_check?` ${Kit.chip("check","neutral")}`:""}</td><td>${d.close_date?e(gdt(d.close_date)):nn(null)}${d.close_passed?` ${Kit.chip("passed","warn")}`:""}</td><td>${d.next_step?e(d.next_step):'<span class="empty">blank</span>'}</td></tr>`).join("");
const HL=DL?DL.holds.filter(d=>S.includes(d.rep)):[],LS=DL?DL.recent_lost.filter(d=>S.includes(d.rep)):[];
const F=DL?(DL.funnel[S.length>1?"team":S[0]]):null,CN=CO?(S.length>1?{a:sumN("attempted"),e:sumN("engaged"),s:sumN("submitted"),c:sumN("capital_review")}:{a:CO.reps[S[0]].attempted,e:CO.reps[S[0]].engaged,s:CO.reps[S[0]].submitted,c:CO.reps[S[0]].capital_review}):null;
const months=Object.keys(H.capital_review_by_month||{}).sort().slice(-12),mx=Math.max(1,...months.map(m=>H.capital_review_by_month[m]||0)),curM=String(D.date||"").slice(0,7);
const REL=S.flatMap(r=>((D.relationships||{})[r]||[]).map(x=>Object.assign({rep:r},x))),RE=REL.filter(x=>x.stage==="Engaged");
el.innerHTML=`<h2>The score: projects to capital</h2><p class="k-cn">What counts: Project submissions, Capital Review and Deals (LOI Issued). Company this month: <b>${v(H.capital_review_this_month)}</b> to Capital Review, <b>${v(H.deals_loi_this_month)}</b> LOI issued (last month ${v(H.deals_loi_last_month)}). No LOI budget is set in HubSpot; Justin's definition of a "deal sourced" is still open.</p>
<h3 class="sc-h3">Open deals (${O.length}): ${fm(O.reduce((a,d)=>a+(d.requested_loan_amount||0),0))} requested</h3><p class="k-cn">Next step on record: ${O.filter(d=>d.next_step).length} of ${O.length} (HubSpot's Next step field; reps own it).</p>
<div class="dl-sum">${sumline}</div>
${(()=>{const st=ORD.map(k=>{const xs=O.filter(d=>d.stage===k);if(!xs.length)return "";const dd=xs.map(d=>d.days_in_stage||0).sort((a,b)=>a-b),m=dd[Math.floor((dd.length-1)/2)];
return `<tr><td>${e(k)}</td><td class="n">${xs.length}</td><td class="n">${fm(xs.reduce((a,d)=>a+(d.requested_loan_amount||0),0))}</td><td class="n">${m}</td><td class="n">${dd[dd.length-1]}</td><td class="n">${xs.filter(d=>d.stuck).length||""}</td></tr>`}).join("");
const pl=(D.goal?D.goal.goals.submissions:10)*S.length,rate=DL.funnel.team.submitted?DL.funnel.team.loi/DL.funnel.team.submitted:0,tgt=pl*rate;
const passed=O.filter(d=>d.close_passed),cm=O.filter(d=>d.next_step&&d.close_date&&!d.close_passed);
return `<div class="k-tw"><table class="k-table st-t"><thead><tr><th>Stage</th><th class="n">Deals</th><th class="n">Requested</th><th class="n">Median days in stage</th><th class="n">Longest</th><th class="n">Stuck</th></tr></thead><tbody>${st}</tbody></table></div>
<p class="fc-l" hidden><b>LOI forecast, 4 weeks:</b> the plan's ${pl} submissions × ${Math.round(100*rate)}% (2026 share of submissions that reached LOI, ${DL.funnel.team.loi} of ${DL.funnel.team.submitted}) implies <b>${tgt.toFixed(1)} LOIs</b> per 4 weeks (derived from the plan; no LOI budget is in HubSpot). Open deals before LOI are worth <b>${xl.toFixed(1)} weighted LOIs (${fm(xv)})</b>: coverage <b>${tgt?(xl/tgt).toFixed(2):"–"}x</b>. Committed (a next step and a future close date): <b>${cm.length}</b>. Close date passed: ${passed.length} deals, ${fm(passed.reduce((a,d)=>a+(d.requested_loan_amount||0),0))}.</p>`})()}
<p class="k-cn"><b>Weighted:</b> the ${pre.length} deals before LOI are worth about <b>${xl.toFixed(1)} LOIs (${fm(xv)})</b> at 2026 conversion (${pct(DL.funnel.team.loi,DL.funnel.team.submitted)} of submissions and ${pct(DL.funnel.team.loi,DL.funnel.team.capital_review)} of Capital Review reached LOI); ${post.length} more are at LOI Issued or later (Document Gathering, Underwriting and Clear to Close come after LOI). Age in stage, deals before LOI: ${ag}. Stuck = in New Submission or Capital Review over twice the 2026 median (${e(Object.entries(DL.stage_median_days).map(([k,x])=>k+" "+x+" days").join(", "))}, floor 7), or over ${DL.late_stage_days} days in a later stage. Size = requested loan amount.</p>
${O.length?`<div class="k-tw"><table class="k-table dl-t"><thead><tr><th>Deal</th>${S.length>1?"<th>Rep</th>":""}<th>Stage</th><th class="n">Days in stage</th><th class="n">Size</th><th class="n">Lots</th><th>Close date</th><th>Next step</th></tr></thead><tbody>${dl}</tbody></table></div>`:`<p class="empty">No open deals.</p>`}
<p class="k-cn" style="margin-top:6px">Lots marked "check": under the 5-lot buy box or over 1,000 on one deal. Lost in ${e(DL.since.slice(0,4))}, by reason: ${((DL.lost_money||{})[S.length>1?"team":S[0]]||[]).map(([k,n,v_])=>`${e(k)} ${n} (${fm(v_)})`).join(" · ")}.</p>
<details class="at-fold" open id="pl-funnels"><summary>Funnels: new builders ${CN?`${pct(CN.e,CN.a)} engaged (goal ${EG}%) · ${pct(CN.s,CN.e)} submit · ${pct(CN.c,CN.s)} reach Capital Review (n=${CN.a})`:""} · deals ${F?`${pct(F.capital_review,F.submitted)} to Capital Review (goal 80%, n=${F.submitted}) · ${pct(F.loi,F.capital_review)} to LOI · median ${F.median_days_sub_to_loi} days to LOI`:""}</summary>
<h3 class="sc-h3">New builders: the same builders at every step</h3><p class="k-cn">Builders first attempted ${e(my(CO?CO.since:""))} to ${e(gdt(CO?CO.run_date:D.date))} that had never engaged before; counted ${e(gdt(CO?CO.run_date:D.date))} in HubSpot (the engaged rate in the goal maths is this one). Recent builders have had less time to move.</p>
${CO?`<div class="k-tw"><table class="k-table fn-t"><thead><tr><th></th><th class="n">Attempted</th><th class="n">Engaged</th><th class="n">Project submission</th><th class="n">Capital Review</th></tr></thead><tbody>${rowsN}</tbody></table></div>`:`<p class="empty">${NR}</p>`}
<h3 class="sc-h3">Deals: every deal submitted in ${e(DL?DL.since.slice(0,4):"")}, the same deals at every step</h3><p class="k-cn">By deal owner, HubSpot stage dates. Medians count days from submission; many deals are entered at Capital Review the day they are submitted, so the first median is near 0. Rows tie to the company total.</p>
${DL?`<div class="k-tw"><table class="k-table fn-t"><thead><tr><th></th><th class="n">Submitted</th><th class="n">Capital Review</th><th class="n">LOI Issued (a Deal)</th><th class="n">Lost</th><th class="n">On HOLD</th></tr></thead><tbody>${rowsD}</tbody></table></div>
<p class="k-cn" style="margin-top:6px">In dollars requested: ${fm(DL.dollars.submitted)} submitted → ${fm(DL.dollars.capital_review)} reached Capital Review (${pct(DL.dollars.capital_review,DL.dollars.submitted)}) → ${fm(DL.dollars.loi)} reached LOI (${pct(DL.dollars.loi,DL.dollars.capital_review)})${DL.dollars.unsized?`; ${DL.dollars.unsized} deals have no size`:""}. Ben + Mike.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Submitted in</th><th class="n">Deals</th><th class="n">To Capital Review</th><th class="n">To LOI</th><th class="n">Median days to LOI</th></tr></thead><tbody>${Q.map(([q,x])=>`<tr><td>${e(q)}</td><td class="n">${x.submitted}</td><td class="n">${pct(x.capital_review,x.submitted)}</td><td class="n">${pct(x.loi,x.capital_review)}</td><td class="n">${x.median_days_sub_to_loi??"–"} <small>(n=${x.loi})</small></td></tr>`).join("")}</tbody></table></div>`:""}
</details>
<details class="at-fold" open><summary>On HOLD (${HL.length}, ${fm(HL.reduce((a,d)=>a+(d.requested_loan_amount||0),0))}) and Lost (${LS.length} in the last 45 days)</summary>
<p class="k-cn" style="margin-top:8px">HubSpot has no HOLD reason field; it is on Ron's list.</p>
${HL.length?`<div class="k-tw"><table class="k-table dl-t"><thead><tr><th>On HOLD</th>${S.length>1?"<th>Rep</th>":""}<th>Since</th><th class="n">Days</th><th class="n">Size</th></tr></thead><tbody>${HL.map(d=>`<tr><td>${e(d.deal)}</td>${S.length>1?`<td>${Kit.rep(D.reps[d.rep].short)}</td>`:""}<td>${e(gdt(d.hold))}</td><td class="n">${d.days_in_stage??""}</td><td class="n">${sz(d)??nn(null)}</td></tr>`).join("")}</tbody></table></div>`:""}
${LS.length?`<div class="k-tw"><table class="k-table dl-t"><thead><tr><th>Lost</th>${S.length>1?"<th>Rep</th>":""}<th>When</th><th>Lost at</th><th>Reason</th></tr></thead><tbody>${LS.map(d=>`<tr><td>${e(d.deal)}</td>${S.length>1?`<td>${Kit.rep(D.reps[d.rep].short)}</td>`:""}<td>${e(gdt(d.lost))}</td><td>${e(d.former_stage||"")}</td><td>${d.lost_reason?e(d.lost_reason):'<span class="empty">no reason on record</span>'}${d.lost_note?` <small class="k-muted">${e(d.lost_note.slice(0,140))}${d.lost_note.length>140?"…":""}</small>`:""}</td></tr>`).join("")}</tbody></table></div>`:""}</details>
<details class="at-fold"><summary>Capital Review and LOI by month, company</summary>
<div class="bars" role="img" aria-label="Capital Review by month">${months.map(m=>`<div class="b${m===curM?" cur":""}"><span>${H.capital_review_by_month[m]??""}</span><i style="height:${100*(H.capital_review_by_month[m]||0)/mx}%"></i></div>`).join("")}</div>
<div class="blab">${months.map(m=>`<span>${mon(m)}${m===curM?"*":""}</span>`).join("")}</div><p class="k-cn" style="margin-top:4px">Capital Review entries per month. LOI issued: ${months.map(m=>`${mon(m)} ${(H.deals_loi_by_month||{})[m]??"–"}`).join(" · ")}. * month so far</p></details>`}
/* Build 5: the existing relationships, a view of their own (SM2, CRO6): every company each rep owns at Engaged or later,
   quiet ones first, with repeat business (2+ deals). Call notes are not in the pull yet. */
function relv(){const el=document.getElementById("s-rel"),S=shown(),nn=v_=>v_==null?'<span class="empty">'+NR+'</span>':v_;
const REL=S.flatMap(r=>((D.relationships||{})[r]||[]).map(x=>Object.assign({rep:r},x))).sort((a,b)=>(b.quiet-a.quiet)||(b.deals-a.deals)||String(a.last_touch||"").localeCompare(String(b.last_touch||"")));
const sumr=S.map(r=>{const X=REL.filter(x=>x.rep===r);return `<tr><th>${Kit.rep(D.reps[r].short)}</th><td class="n">${X.filter(x=>x.stage==="Engaged").length}</td><td class="n">${X.filter(x=>x.stage!=="Engaged").length}</td><td class="n">${X.filter(x=>x.deals>=2).length}</td><td class="n">${X.filter(x=>x.quiet).length}</td><td class="n">${X.filter(x=>x.quiet&&x.deals>0).length}</td></tr>`}).join("");
el.innerHTML=`<h2>Existing relationships</h2><p class="k-cn">Companies each rep owns at Engaged or later in HubSpot. Most Project submissions come from here. Quiet = no logged call or email in 30 days. Repeat = 2 or more deals on record. Call notes are not in the pull yet.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th></th><th class="n">At Engaged</th><th class="n">Opportunity or customer</th><th class="n">Repeat</th><th class="n">Quiet</th><th class="n">Quiet, with deals</th></tr></thead><tbody>${sumr}</tbody></table></div>
<h3 class="sc-h3">Every company, quiet first</h3>
<div class="k-tw"><table class="k-table dl-t"><thead><tr><th>Company</th>${S.length>1?"<th>Rep</th>":""}<th>Stage</th><th>Engaged</th><th>Last call or email</th><th class="n">Deals</th></tr></thead><tbody>${REL.map(x=>`<tr><td>${e(x.company)}</td>${S.length>1?`<td>${Kit.rep(D.reps[x.rep].short)}</td>`:""}<td>${e(x.stage)}</td><td>${x.engaged?e(gdt(x.engaged)):nn(null)}</td><td>${x.last_touch?e(gdt(x.last_touch)):nn(null)}${x.quiet?` ${Kit.chip("quiet","warn")}`:""}</td><td class="n">${x.deals}${x.deals>=2?` ${Kit.chip("repeat","ok")}`:""}</td></tr>`).join("")}</tbody></table></div>`}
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
/* Build 5: the top card. Ryan's checklist (3 items), one row per rep on what the rep controls: Loop steps done of due
   yesterday (solid Dark Blue none, Blue 100 some, Blue 50 all: the Loop sets the daily quota), calls, emails, meetings, and 10 working days of
   touches. A rank appears only in the manager's view, only on Loop steps done (what a rep controls), and only when the
   reps differ. Then the verdict in two lines and the fix, with the maths folded. */
function topcard(){const el=document.getElementById("s-top"),G=D.goal;if(!G){el.hidden=true;return}el.hidden=false;const S=shown();
const late=r=>(D.reps[r].rough.late||[]).length,open=r=>(D.reps[r].rough.cap||0)-(D.reps[r].rough.slots||0);
const DL=D.deals||{},stuck=(DL.open||[]).filter(d=>d.stuck&&S.includes(d.rep)),holds=(D.attention||[]).find(a=>a.kind==="hold_no_reason");
const topic=r=>{const c=D.reps[r].last_14_days||{},N=(D.engaged_names||{})[r]||[],na=N.filter(x=>x.financing==="Not asked").length;
if((c.calls_outbound||0)<10)return `calls: ${c.calls_outbound??0} logged in 14 days, ${c.calls_connected??0} connected; the Loop asks 3 per builder`;
if(na>=2)return `financing: ${na} of ${N.length} engaged builders not asked how they finance`;
if(late(r)>=3)return `the Loop: ${late(r)} steps late`;return "what is working"};
const ck=[];if(false){   /* Ryan, 2026-12-15: "What Is the "Ryan today" for? The Scoreboard Is for the Reps, not Ryan." */if(stuck.length)ck.push(`Gavin: a dated next step on <a href="#at-stuck_deal">${stuck.length} stuck deals</a> (${fm(stuck.reduce((a,d)=>a+(d.requested_loan_amount||0),0))})`);
ck.push(`1:1s: ${S.map(r=>`<b>${e(D.reps[r].short)}</b> ${e(topic(r))}`).join("; ")}`);
if(holds&&holds.data.length)ck.push(`HOLD reason on ${holds.data.map(d=>e(d.deal)).join(", ")}`)}
const ld=(D.reps[S[0]].last_working_day||{}).date,ldl=ld?new Date(ld+"T12:00:00").toLocaleDateString("en-US",{weekday:"short",month:"short",day:"numeric"}):"last working day";
const LD=D.loop_due||{},nx=(DL.open||[]).filter(d=>!d.next_step),C=D.calendar;
const lp=r=>{const L=(LD[r]||{}).last||{};return L.due?L.done/L.due:null};
const rank=false&&S.length>1&&lp(S[0])!=null&&lp(S[1])!=null&&lp(S[0])!==lp(S[1])?Object.fromEntries([...S].sort((a,b)=>lp(b)-lp(a)).map((r,i)=>[r,i+1])):null;
/* Ryan, 2026-12-15: "the touches bar graph should show each day of the week for a rolling past two weeks": one labeled bar per working day, two weeks side by side */
const spark=r=>{if(!C)return "";const X=C.days.map(d=>(C.reps[r]||{})[d]||{}),v=X.map(x=>(x.calls||0)+(x.emails||0)),m=Math.max(1,...v),wd=d=>new Date(d+"T12:00:00");
return `<span class="tp-wk">${C.days.map((d,i)=>{const t=wd(d),hol=d in (C.holidays||{});return `<span class="tp-d${i&&t.getDay()===1?" tp-mon":""}" title="${e(t.toLocaleDateString("en-US",{weekday:"short",month:"short",day:"numeric"}))}: ${X[i].calls||0} calls, ${X[i].emails||0} emails${hol?" (holiday)":""}"><small class="tp-v">${v[i]||""}</small><i style="height:${v[i]?Math.max(3,Math.round(26*v[i]/m)):1}px"></i><b>${"SMTWTFS"[t.getDay()]}</b></span>`}).join("")}</span><small class="k-muted tp-tot">${v.reduce((a,b)=>a+b,0)} total</small>`};
/* Ryan, 2026-12-15: "Change "TODAY" to "this Week"": Monday to today, the week's numbers */
const rows=S.map(r=>{const x=(D.reps[r].periods||{}).week_to_date||{},L=(LD[r]||{}).week||{},T=(LD[r]||{}).today||{},mn=nx.filter(d=>d.rep===r).length;
const tone=!L.due?"neutral":L.done>=L.due?"ok":L.done>0?"warn":"bad";
const todo=[late(r)?`<a href="#at-late_loop">${late(r)} late Loop step${late(r)>1?"s":""}</a>`:"",T.due?`${T.due} Loop step${T.due>1?"s":""} due today`:"",open(r)>0?`fill ${open(r)} Rough slot${open(r)>1?"s":""}`:"",mn?`<a href="#at-no_next_step">next step on ${mn} deal${mn>1?"s":""}</a>`:""].filter(Boolean).join(" · ");
return `<tr>${rank?`<td class="n"><b>#${rank[r]}</b></td>`:""}<th>${Kit.rep(D.reps[r].short)}</th><td class="n">${L.due?Kit.chip(`${L.done} of ${L.due}`,tone):"–"}</td><td class="n">${x.calls_outbound??0}</td><td class="n">${x.emails_sent??0}</td><td class="n">${x.meetings??0}</td><td>${spark(r)}</td></tr>`}).join("");   /* Ryan, 2026-12-18: "Remove the "TO DO" section" (its links pointed into the removed Needs attention) */
const gE=G.goals.engaged*S.length,gS=G.goals.submissions*S.length,fE=S.reduce((a,r)=>{const x=fcast(r).engaged;return a==null||x==null?null:a+x},0),fS=S.reduce((a,r)=>{const x=fcast(r).submissions;return a==null||x==null?null:a+x},0);
const P0=(G.reps[S[0]].prev||{}),wks=P0.engaged_weeks,eSo=S.reduce((a,r)=>a+((G.reps[r].prev||{}).engaged||0),0);
const CH=(D.cohort||{}).reps||{},se=S.reduce((a,r)=>a+((CH[r]||{}).submitted||0),0),en=S.reduce((a,r)=>a+((CH[r]||{}).engaged||0),0),spe=en?se/en:null;
const per=S.map(r=>{const R=erate(r);return R?{r,p:R.p,wk:Math.ceil(G.goals.engaged/R.p/G.weeks_in_window)}:null}).filter(Boolean);
const need=per.reduce((a,x)=>a+x.wk,0),did=S.reduce((a,r)=>a+(((G.reps[r].prev||{}).started)||0),0)/4;
const cap=S.reduce((a,r)=>a+(D.reps[r].rough.cap||0),0),capWk=Math.round(cap/2),empty=S.reduce((a,r)=>a+open(r),0);
const REL=S.flatMap(r=>((D.relationships||{})[r]||[]).map(x=>Object.assign({rep:r},x))),top5=REL.filter(x=>x.quiet&&x.deals>0).sort((a,b)=>b.deals-a.deals).slice(0,5);
const maths=`<details class="at-fold"><summary>The maths</summary><ul class="gl-takes">${per.map(x=>`<li><b>${e(D.reps[x.r].short)}:</b> ${G.goals.engaged} engaged ÷ ${Math.round(100*x.p)}% (his engaged rate, ${CH[x.r].engaged} of ${CH[x.r].attempted}) ÷ ${G.weeks_in_window} weeks = <b>${x.wk} starts a week</b></li>`).join("")}
<li>Starts needed: ${per.map(x=>x.wk).join(" + ")} = <b>${need} a week</b>. Done: ${S.reduce((a,r)=>a+(((G.reps[r].prev||{}).started)||0),0)} starts in the 4 weeks before ÷ 4 = <b>${did.toFixed(1)} a week</b>.</li>
<li>Submissions from new builders: ${gE} engaged × ${spe==null?"–":Math.round(100*spe)+"%"} (${se} of ${en} engaged builders submitted) = ${spe==null?"–":(gE*spe).toFixed(1)}; the rest of the ${gS} come from existing relationships.</li>
<li>Rough capacity: ${cap} slots; a builder holds a slot for the Loop's 10 business days (2 weeks), so full Roughs start about ${cap} ÷ 2 = <b>${capWk} builders a week</b>.</li></ul></details>`;
const verdict=true?`<p class="tp-l"><b>Round goal:</b> ${G.goals.engaged} new builders engaged each by ${e(gdt(G.window[1]))}.</p>${S.length>1?"":`<p class="tp-l"><b>Next:</b> ${late(S[0])?`do your ${late(S[0])} late Loop step${late(S[0])>1?"s":""}, then `:""}${open(S[0])>0?`fill your ${open(S[0])} open Rough slot${open(S[0])>1?"s":""}: each one is a builder you are not working yet.`:"work today's Loop steps."}</p>`}`
:`<p class="tp-l"><b>Verdict: not reachable at today's pace.</b> About ${fE} engaged by ${e(gdt(G.window[1]))} (goal ${gE}) and ${fS} submissions (goal ${gS}). The reps start ${did.toFixed(1)} builders a week; the goal needs ${need}.</p>
<p class="tp-l"><b>Fix:</b> keep both Roughs full. ${cap} slots × one builder per 2-week Loop = about <b>${capWk} starts a week</b>, enough for the ${need} needed; <b>${empty} slots are empty today</b>. Submissions: most must come from <a href="#rel">existing relationships</a>${top5.length?`; quiet ones with deals: ${top5.map(x=>`${e(x.company)} (${e(D.reps[x.rep].short)}, ${x.deals})`).join(", ")}`:""}.</p>${maths}`;
/* Ryan, 2026-12-18: "review the rest of the scoreboard "This Week" etc. I want you re-format into the style used above it.
   Remove the "TO DO" section": one arcade card per rep, the same numbers as the table it replaces */
const P12=[...S].sort((x,y)=>String(D.reps[x].short).localeCompare(String(D.reps[y].short)));
const cards=S.map(r=>{const x=(D.reps[r].periods||{}).week_to_date||{},L=(LD[r]||{}).week||{};
return `<div class="aw-rep"><div class="aw-nm">${S.length>1?(P12.indexOf(r)===0?"1P ":"2P "):""}${e(D.reps[r].short)}</div><div class="aw-stats"><div><b>${L.due?`${L.done}/${L.due}`:"–"}</b><span>Loop steps done of due</span></div><div><b>${x.calls_outbound??0}</b><span>Calls</span></div><div><b>${x.emails_sent??0}</b><span>Emails</span></div><div><b>${x.meetings??0}</b><span>Meetings</span></div></div><div class="aw-sp">${spark(r)}</div><div class="aw-cap">Touches by day, last 2 weeks (calls + emails)</div><div class="aw-gl">This round, to ${e(gdt(G.window[1]))}: <b>${(G.reps[r]||{}).engaged??"–"} of ${G.goals.engaged}</b> engaged · <b>${(G.reps[r]||{}).submissions??"–"}${LOCK?"":" of "+G.goals.submissions}</b> project submissions</div></div>`}).join("");
el.innerHTML=`<div class="aw-h" role="heading" aria-level="2">This week</div><p class="aw-sub">${e(gdt(G.week_mon||G.window[0]))} to today · calls, emails and meetings logged in HubSpot</p><div class="aw-two${S.length>1?"":" one"}">${cards}</div>
${verdict}`}
/* Ryan, 2026-12-14: the reps' weekly goal. Headline = new builders engaged over 4 weeks; floor = started this week;
   score = Project submissions over the same 4 weeks. Goals: rules/weekly-goals.json. Build 3: forecast chip per rep, a
   leader marker in the manager's Team view only, the trend against the 4 weeks before, late steps once (the chip links to
   the named list), engaged builders by name with the rep's Quick check, and the "what it takes" formula written out. */
function goal(){const G=D.goal,el=document.getElementById("s-goal");if(!G){el.hidden=true;return}el.hidden=false;
const gd=gdt,nv=x=>x==null?NR:x,S=shown(),add=(a,b)=>a==null||b==null?null:a+b;
const tr=(now,was)=>now==null||was==null?"":now>was?` <span class="up">▲</span> from ${was}`:now<was?` <span class="dn">▼</span> from ${was}`:` = ${was} before`;
const c=(x,g,sub)=>`<td class="n gl-c"><b>${nv(x)}</b>${g==null?"":` <small>of ${g}</small>`}<span class="gl-sub">${sub}</span></td>`;
const rk=null;   /* build 5: no rank on outcomes (CRO5, SM5); the top card ranks on Loop steps, which a rep controls */
const ewk=r=>{const R=G.reps[r]||{},b=(R.before||[]).map(w=>w.engaged),c=(R.weeks||[]).filter(w=>!w.future).map(w=>w.engaged.length),v=[...b,...c],m=Math.max(1,...v.filter(x=>x!=null));
return `<span class="tp-sp" title="engaged per week: 3 weeks before, then this window">${v.map((x,i)=>`<i style="height:${x==null?2:Math.max(2,Math.round(16*x/m))}px;${x==null?"opacity:.3;":""}${i>=b.length?"background:var(--k-action)":""}"></i>`).join("")}</span> <small class="k-muted">${b.map(x=>x??"–").join(" · ")} | ${c.join(" · ")}</small>`};
const row=(name,r,X,P,late,open,cap,n)=>{const f=r?fcast(r):{engaged:null,submissions:null},tE=r?ftone(f.engaged,G.goals.engaged):null;
return `<tr>${rk?`<td class="n gl-c"><b>${r?"#"+rk[r]:""}</b></td>`:""}<th><span class="gl-who">${name}${tE?`<span title="forecast: ${f.engaged} engaged by the end of the window">${Kit.chip(tE[0],tE[1])}</span>`:""}</span></th>
${c(X.engaged,G.goals.engaged*n,`before: ${nv(P.engaged)} in ${P.engaged_weeks||4} wks${P.engaged_since?` (Rough from ${e(gd(P.engaged_since))})`:""}${r?"<br>"+ewk(r):""}`)}
${c(X.started,G.goals.started*n,`before: ${nv(P.started)}${tr(P.started,(P.before||{}).started)}`)}
${c(X.submissions,LOCK?null:G.goals.submissions*n,`before: ${nv(P.submissions)}${tr(P.submissions,(P.before||{}).submissions)}`)}
${c(X.capital_review,null,`before: ${nv(P.capital_review)}${tr(P.capital_review,(P.before||{}).capital_review)}`)}
<td class="n gl-c">${late?Kit.chip(late+" late","bad"):'<span class="empty">none</span>'}</td>
<td class="n gl-c">${open>5?Kit.chip(open+" open","warn"):`<b>${open}</b> open`}<span class="gl-sub">of ${cap} slots</span></td></tr>`};
const per=S.map(r=>{const R=G.reps[r],K=D.reps[r].rough||{};return {r,X:{engaged:R.engaged,started:R.started_this_week,submissions:R.submissions,capital_review:R.capital_review},P:R.prev||{},late:(K.late||[]).length,open:(K.cap||0)-(K.slots||0),cap:K.cap||0}});
const sumK=(k,o)=>per.reduce((a,x)=>add(a,x[o][k]),0),sumB=k=>per.reduce((a,x)=>add(a,(x.P.before||{})[k]),0);
const team=per.length>1?row(`Ben + Mike`,null,{engaged:sumK("engaged","X"),started:sumK("started","X"),submissions:sumK("submissions","X"),capital_review:sumK("capital_review","X")},
{engaged:sumK("engaged","P"),started:sumK("started","P"),submissions:sumK("submissions","P"),capital_review:sumK("capital_review","P"),engaged_since:(per[0].P||{}).engaged_since,engaged_weeks:(per[0].P||{}).engaged_weeks,before:{started:sumB("started"),submissions:sumB("submissions"),capital_review:sumB("capital_review")}},per.reduce((a,x)=>a+x.late,0),per.reduce((a,x)=>a+x.open,0),per.reduce((a,x)=>a+x.cap,0),per.length):"";
const pl=G.goals.submissions*S.length,l4=sumK("submissions","P");
const plan=`<li><b>Pace to plan:</b> ${pl} Project submissions per 4 weeks (${G.goals.submissions} per rep). The 4 weeks before Dec 14 produced <b>${nv(l4)}</b> (${l4==null?"–":Math.round(100*l4/pl)+"%"} of plan)${LOCK?"; team context, not yours alone":""}.</li>`;
const takes=S.map(r=>{const R=erate(r);if(!R)return "";const need=Math.ceil(G.goals.engaged/R.p),wk=Math.ceil(need/G.weeks_in_window),C=(G.reps[r]||{}).cohort||{};
return `<li><b>${e(D.reps[r].short)}:</b> ${G.goals.engaged} engaged ÷ ${Math.round(100*R.p)}% engaged rate (${R.e} of ${R.n} builders first attempted since ${my(D.cohort.since)}, the funnel's rate) = ${need} starts in ${G.weeks_in_window} weeks = <b>${wk} a week</b> (floor ${G.goals.started}).${C.entered?` <span class="k-muted">The Rough so far: ${C.engaged} of ${C.entered} engaged.</span>`:""}</li>`}).join("");
const eng=S.map(r=>{const N=(D.engaged_names||{})[r]||[];return `<li><b>${e(D.reps[r].short)}</b>: ${N.length?N.map(x=>`${e(x.builder)} <small>${e(gd(x.date))}${x.project?` · ${e(x.project)}${x.lots?", "+e(x.lots)+" lots":""}`:""}${x.checked?` · Quick check: project ${e(String(x.project_ok).toLowerCase())}, financing ${e(String(x.financing).toLowerCase())}`:" · Quick check not answered"}</small>`).join("; "):'<span class="empty">none yet</span>'}</li>`}).join("");
const wk=r=>{const R=G.reps[r];
const past=(R.before||[]).map(w=>`<tr class="gl-p"><td>${e(gd(w.week[0]))} <small>before the goal</small></td><td class="n">${nv(w.started)}</td><td class="n">${w.engaged==null?'<span class="empty" title="The Rough had not started">not tracked</span>':w.engaged}</td><td class="n">${nv(w.submissions)}</td><td class="n">${nv(w.capital_review)}</td></tr>`).join("");
const rows=R.weeks.map((w,i)=>w.future?`<tr><td>Week ${i+1} <small>${e(gd(w.week[0]))}</small></td><td class="n" colspan="4"><span class="empty">starts ${e(gd(w.week[0]))}</span></td></tr>`:
`<tr${w.current?' style="font-weight:600"':""}><td>Week ${i+1} <small>${e(gd(w.week[0]))}${w.current?" · now":""}</small></td><td class="n">${nv(w.started)} <small>of ${w.started_goal}</small></td><td class="n">${w.engaged.length}</td><td class="n">${nv(w.submissions)}</td><td class="n">${nv(w.capital_review)}</td></tr>`).join("");
return `<div class="repcard"><h3>${e(D.reps[r].name)}</h3><div class="k-tw"><table class="k-table"><thead><tr><th>Week</th><th class="n">Started</th><th class="n">Engaged</th><th class="n">Submissions</th><th class="n">Capital Review</th></tr></thead><tbody>${past}${rows}</tbody></table></div></div>`};
el.innerHTML=`<h2>The goal: week ${G.week_no} of ${G.weeks_in_window} · day ${G.day_no} of ${G.days}</h2><p class="k-cn">Goal window ${e(gd(G.window[0]))} to ${e(gd(G.window[1]))}. "Before" under each number: Nov 16 to Dec 13 (4 weeks; the Rough ran 2 of them), and the trend against the 4 weeks before those. The chip under a name: on pace or behind pace for the engaged goal${rk?"; rank = engaged pace against the goal (this view only; a rep's own link shows no rank)":""}.</p>
<div class="k-tw"><table class="k-table gl-t k-stack"><thead><tr>${rk?'<th class="n" title="by engaged pace against the goal; manager view only">Rank</th>':""}<th></th><th class="n">New builders engaged<small>the goal, 4 weeks</small></th><th class="n">Started this week<small>weekly floor</small></th><th class="n">Project submissions<small>${LOCK?"team context, 4 weeks":"the score, 4 weeks"}</small></th><th class="n">Capital Review<small>4 weeks, shown only</small></th><th class="n">Late Loop steps<small>2+ business days</small></th><th class="n">Rough slots<small>to fill</small></th></tr></thead>
<tbody>${per.map(x=>row(Kit.rep(D.reps[x.r].short),x.r,x.X,x.P,x.late,x.open,x.cap,1)).join("")}${team?team.replace("<tr>",'<tr class="gl-team">'):""}</tbody></table></div>
<details class="at-fold" hidden><summary>The maths: pace to plan and the starts each rep needs</summary><ul class="gl-takes">${plan}${takes}</ul></details>
<div class="gl-eng"><b>Builders engaged from the Rough since ${e(gd(((G.reps[S[0]]||{}).cohort||{}).since||G.window[0]))}</b> <span class="k-muted">(dates on or after ${e(gd(G.window[0]))} count in this round)</span> <span class="k-muted">(a reply, a connected call or a meeting; what the rep recorded in the Quick check)</span><ul>${eng}</ul></div>
<details class="at-fold"><summary>By week</summary><div class="repgrid">${S.map(wk).join("")}</div></details>
<details class="at-fold"><summary>How this is counted</summary><p class="k-cn">New builders engaged = a builder from the rep's Rough who replied, had a connected call or met. A voicemail or HubSpot's Engaged stage alone does not count. Started = the rep's first attempt, a logged call or email. Project submission = a project entering New Submission. Forecast = the last 4 weeks' count carried over 4 weeks: on track at or above the goal, at risk at half or more. One week swings by chance; read the 4-week total.${G.weeks_note?" "+e(G.weeks_note):""}</p></details>`}
function kpi(){const K=D.kpi;const el=document.getElementById("s-kpi");
if(D.goal){el.hidden=true;el.innerHTML="";return}   // UX Lead, 2026-12-14: the Weekly goal card carries this count; one count, one card
el.hidden=false;if(!K){el.innerHTML="";return}
const n=r=>K.reps[r]?K.reps[r].this.length:0,l=r=>K.reps[r]?K.reps[r].last.length:0;
const tot=shown().reduce((a,r)=>a+n(r),0),ltot=shown().reduce((a,r)=>a+l(r),0);
const names=shown().flatMap(r=>(K.reps[r]?K.reps[r].this:[]).map(x=>`${e(x.builder)} <small>(${e(D.reps[r].short)}, ${e(dshort(x.date))})</small>`));
el.innerHTML=`<h2>Rough builders engaged this week</h2><p class="k-cn">Builders who started in the Rough and engaged (a reply, a connected call, a meeting, or HubSpot Engaged) between ${e(dshort(K.week[0]))} and ${e(dshort(K.week[1]))}. They move to My Projects.</p>
<div class="k-tiles">${(rep==="team"?["team",...REPS]:[rep]).map(r=>{const t=r==="team"?REPS.reduce((a,x)=>a+n(x),0):n(r),lt=r==="team"?REPS.reduce((a,x)=>a+l(x),0):l(r);
return TL(r==="team"?'<span class="k-rep"><i aria-hidden="true">+</i>Ben + Mike</span>':Kit.rep(D.reps[r].short),t,`last week: ${lt}`)}).join("")}</div>
${names.length?`<p style="margin:12px 0 0;font-size:14px">${names.join(" · ")}</p>`:""}`}
/* Ryan, 2026-12-07: "a rolling weekly calendar that shows Mike and Ben's accomplishments or efforts over the course of the
   prior weeks (2 weeks max)": rows = reps, columns = the last 10 business days in two weeks, effort on top, wins below */
function cal(){const el=document.getElementById("s-cal"),C=D.calendar;if(!C){el.hidden=true;return}el.hidden=false;
/* Ryan, 2026-12-07: "visually show effort and then engagement. Two separate measurements, per rep. And when there is a NEW
   ENGAGEMENT, that is what we want to highlight ... he should get stars for those". Per rep two rows: Effort (touches, one
   blue in 4 steps) and New engagements (one star per builder on our list entering Engaged; empty otherwise). */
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
<div class="cl-wrap"><table class="cl"><thead><tr><th></th><th></th>${days.map(d=>`<th class="cl-dh ${gap(d).trim()}">${dl(d)}</th>`).join("")}<th class="cl-tot">2 weeks</th></tr></thead>
<tbody>${R.map(t=>`<tr class="cl-rf"><th class="cl-r" rowspan="2">${Kit.rep(NM[t])}</th><th class="cl-l">Effort</th>${days.map(d=>effort(t,d)).join("")}<td class="cl-tot"><b>${sum(t,"calls")+sum(t,"emails")}</b> touches · ☎ ${sum(t,"calls")}</td></tr>
<tr class="cl-rg"><th class="cl-l">New engagements</th>${days.map(d=>engaged(t,d)).join("")}<td class="cl-tot">${ne(t)?`<b class="cl-g">★ ${ne(t)}</b> new · ${lastWk(t)} last week`:'<span class="cl-none">none yet</span>'}</td></tr>`).join("")}</tbody></table></div>
${names.length?`<p class="cl-wins">${names.join(" · ")}</p>`:'<p class="cl-wins">No new engagements in these two weeks.</p>'}
${deals.length?`<p class="cl-wins">Also: ${deals.join(" · ")}</p>`:""}
<p class="cl-src">HubSpot: effort from the morning Scoreboard pull; engagements = Rough builders with a real response, the same count as the goal (pulled ${e(Kit.date(String(C.source.wins_pulled_at||"").slice(0,10)))}). Hover a day for details.</p>`}
function stack(){document.querySelectorAll("table.k-stack").forEach(t=>{const h=[...t.querySelectorAll("thead th")].map(x=>(x.childNodes[0]||{}).textContent||"");
t.querySelectorAll("tbody tr").forEach(tr=>[...tr.children].forEach((c,i)=>{if(c.tagName==="TD"&&h[i]&&h[i].trim())c.dataset.l=h[i].trim()}))})}
/* tiles in Needs attention jump to their block (UX Lead gate) */
document.addEventListener("click",ev=>{const a=ev.target.closest("a.at-tile");if(!a)return;const t=document.querySelector(a.getAttribute("href"));if(!t)return;ev.preventDefault();const d=t.closest("details");if(d)d.open=true;t.scrollIntoView({block:"start"})});
/* Ryan, 2026-12-14: "think of this as a video game scoreboard, Incentivizing each rep to out do the other"; points
   1 / 3 / 3 / 6 with the Capital Review guard (option "e", rules/weekly-goals.json "points"); "a": the game on top of the
   Scoreboard tab, on every link, the views one tap below. */
/* Ryan, 2026-12-18: "Improve the scoreboard to include a picture of each boxer" (his pixel-art VS image; "Red = Ben, Blue = Mike").
   The picture follows the rep, not the position; it sits outside D, so a format publish sees the same data */
const BOX=__BOXERS__;
function gamecard(){const el=document.getElementById("s-game"),Gm=D.game;if(!Gm){el.hidden=true;return}el.hidden=false;
/* Ryan, 2026-12-15: "each week Is a "level" - so each week should have a winner (looking back at the prior 3 weeks as well)";
   "for the points and rules descriptions, make a legend". The live level leads; a strip shows every week's winner. */
const L=Gm.level,P=Gm.points,wd=d=>gdt(d);
/* arcade points: the rule stays 1 and 3 (rules/weekly-goals.json); the screen shows x100,000 (Ryan, 2026-12-15). Winners never change */
const MULT=100000,big=n=>(n*MULT).toLocaleString("en-US"),k=n=>n?(n*MULT/1000)+"K":"0",COIN="<svg class='g-coin' viewBox='0 0 16 16' width='22' height='22' shape-rendering='crispEdges' aria-label='week won'><rect x='4' y='0' width='1' height='1' fill='#6B4E00'/><rect x='5' y='0' width='1' height='1' fill='#6B4E00'/><rect x='6' y='0' width='1' height='1' fill='#6B4E00'/><rect x='7' y='0' width='1' height='1' fill='#6B4E00'/><rect x='8' y='0' width='1' height='1' fill='#6B4E00'/><rect x='9' y='0' width='1' height='1' fill='#6B4E00'/><rect x='10' y='0' width='1' height='1' fill='#6B4E00'/><rect x='11' y='0' width='1' height='1' fill='#6B4E00'/><rect x='2' y='1' width='1' height='1' fill='#6B4E00'/><rect x='3' y='1' width='1' height='1' fill='#6B4E00'/><rect x='4' y='1' width='1' height='1' fill='#FFE98A'/><rect x='5' y='1' width='1' height='1' fill='#FFE98A'/><rect x='6' y='1' width='1' height='1' fill='#FFE98A'/><rect x='7' y='1' width='1' height='1' fill='#FFE98A'/><rect x='8' y='1' width='1' height='1' fill='#FFE98A'/><rect x='9' y='1' width='1' height='1' fill='#FFE98A'/><rect x='10' y='1' width='1' height='1' fill='#FFE98A'/><rect x='11' y='1' width='1' height='1' fill='#FFE98A'/><rect x='12' y='1' width='1' height='1' fill='#FFD23F'/><rect x='13' y='1' width='1' height='1' fill='#6B4E00'/><rect x='1' y='2' width='1' height='1' fill='#6B4E00'/><rect x='2' y='2' width='1' height='1' fill='#FFE98A'/><rect x='3' y='2' width='1' height='1' fill='#FFFFFF'/><rect x='4' y='2' width='1' height='1' fill='#FFFFFF'/><rect x='5' y='2' width='1' height='1' fill='#FFE98A'/><rect x='6' y='2' width='1' height='1' fill='#FFE98A'/><rect x='7' y='2' width='1' height='1' fill='#FFE98A'/><rect x='8' y='2' width='1' height='1' fill='#FFE98A'/><rect x='9' y='2' width='1' height='1' fill='#FFE98A'/><rect x='10' y='2' width='1' height='1' fill='#FFE98A'/><rect x='11' y='2' width='1' height='1' fill='#FFE98A'/><rect x='12' y='2' width='1' height='1' fill='#FFD23F'/><rect x='13' y='2' width='1' height='1' fill='#FFD23F'/><rect x='14' y='2' width='1' height='1' fill='#6B4E00'/><rect x='1' y='3' width='1' height='1' fill='#6B4E00'/><rect x='2' y='3' width='1' height='1' fill='#FFE98A'/><rect x='3' y='3' width='1' height='1' fill='#FFFFFF'/><rect x='4' y='3' width='1' height='1' fill='#FFE98A'/><rect x='5' y='3' width='1' height='1' fill='#FFE98A'/><rect x='6' y='3' width='1' height='1' fill='#FFE98A'/><rect x='7' y='3' width='1' height='1' fill='#FFE98A'/><rect x='8' y='3' width='1' height='1' fill='#FFE98A'/><rect x='9' y='3' width='1' height='1' fill='#FFE98A'/><rect x='10' y='3' width='1' height='1' fill='#FFE98A'/><rect x='11' y='3' width='1' height='1' fill='#FFE98A'/><rect x='12' y='3' width='1' height='1' fill='#FFD23F'/><rect x='13' y='3' width='1' height='1' fill='#FFD23F'/><rect x='14' y='3' width='1' height='1' fill='#D9A400'/><rect x='15' y='3' width='1' height='1' fill='#6B4E00'/><rect x='0' y='4' width='1' height='1' fill='#6B4E00'/><rect x='1' y='4' width='1' height='1' fill='#FFE98A'/><rect x='2' y='4' width='1' height='1' fill='#FFE98A'/><rect x='3' y='4' width='1' height='1' fill='#FFE98A'/><rect x='4' y='4' width='1' height='1' fill='#FFE98A'/><rect x='5' y='4' width='1' height='1' fill='#FFE98A'/><rect x='6' y='4' width='1' height='1' fill='#FFE98A'/><rect x='7' y='4' width='1' height='1' fill='#8A6400'/><rect x='8' y='4' width='1' height='1' fill='#FFE98A'/><rect x='9' y='4' width='1' height='1' fill='#FFE98A'/><rect x='10' y='4' width='1' height='1' fill='#FFE98A'/><rect x='11' y='4' width='1' height='1' fill='#FFE98A'/><rect x='12' y='4' width='1' height='1' fill='#FFD23F'/><rect x='13' y='4' width='1' height='1' fill='#FFD23F'/><rect x='14' y='4' width='1' height='1' fill='#D9A400'/><rect x='15' y='4' width='1' height='1' fill='#6B4E00'/><rect x='0' y='5' width='1' height='1' fill='#6B4E00'/><rect x='1' y='5' width='1' height='1' fill='#FFE98A'/><rect x='2' y='5' width='1' height='1' fill='#FFE98A'/><rect x='3' y='5' width='1' height='1' fill='#FFE98A'/><rect x='4' y='5' width='1' height='1' fill='#FFE98A'/><rect x='5' y='5' width='1' height='1' fill='#FFE98A'/><rect x='6' y='5' width='1' height='1' fill='#8A6400'/><rect x='7' y='5' width='1' height='1' fill='#8A6400'/><rect x='8' y='5' width='1' height='1' fill='#8A6400'/><rect x='9' y='5' width='1' height='1' fill='#8A6400'/><rect x='10' y='5' width='1' height='1' fill='#FFE98A'/><rect x='11' y='5' width='1' height='1' fill='#FFD23F'/><rect x='12' y='5' width='1' height='1' fill='#FFD23F'/><rect x='13' y='5' width='1' height='1' fill='#FFD23F'/><rect x='14' y='5' width='1' height='1' fill='#D9A400'/><rect x='15' y='5' width='1' height='1' fill='#6B4E00'/><rect x='0' y='6' width='1' height='1' fill='#6B4E00'/><rect x='1' y='6' width='1' height='1' fill='#FFE98A'/><rect x='2' y='6' width='1' height='1' fill='#FFE98A'/><rect x='3' y='6' width='1' height='1' fill='#FFE98A'/><rect x='4' y='6' width='1' height='1' fill='#FFE98A'/><rect x='5' y='6' width='1' height='1' fill='#8A6400'/><rect x='6' y='6' width='1' height='1' fill='#FFE98A'/><rect x='7' y='6' width='1' height='1' fill='#8A6400'/><rect x='8' y='6' width='1' height='1' fill='#FFE98A'/><rect x='9' y='6' width='1' height='1' fill='#FFE98A'/><rect x='10' y='6' width='1' height='1' fill='#FFD23F'/><rect x='11' y='6' width='1' height='1' fill='#FFD23F'/><rect x='12' y='6' width='1' height='1' fill='#FFD23F'/><rect x='13' y='6' width='1' height='1' fill='#FFD23F'/><rect x='14' y='6' width='1' height='1' fill='#D9A400'/><rect x='15' y='6' width='1' height='1' fill='#6B4E00'/><rect x='0' y='7' width='1' height='1' fill='#6B4E00'/><rect x='1' y='7' width='1' height='1' fill='#FFE98A'/><rect x='2' y='7' width='1' height='1' fill='#FFE98A'/><rect x='3' y='7' width='1' height='1' fill='#FFE98A'/><rect x='4' y='7' width='1' height='1' fill='#FFE98A'/><rect x='5' y='7' width='1' height='1' fill='#FFE98A'/><rect x='6' y='7' width='1' height='1' fill='#8A6400'/><rect x='7' y='7' width='1' height='1' fill='#8A6400'/><rect x='8' y='7' width='1' height='1' fill='#8A6400'/><rect x='9' y='7' width='1' height='1' fill='#FFD23F'/><rect x='10' y='7' width='1' height='1' fill='#FFD23F'/><rect x='11' y='7' width='1' height='1' fill='#FFD23F'/><rect x='12' y='7' width='1' height='1' fill='#FFD23F'/><rect x='13' y='7' width='1' height='1' fill='#FFD23F'/><rect x='14' y='7' width='1' height='1' fill='#D9A400'/><rect x='15' y='7' width='1' height='1' fill='#6B4E00'/><rect x='0' y='8' width='1' height='1' fill='#6B4E00'/><rect x='1' y='8' width='1' height='1' fill='#FFE98A'/><rect x='2' y='8' width='1' height='1' fill='#FFE98A'/><rect x='3' y='8' width='1' height='1' fill='#FFE98A'/><rect x='4' y='8' width='1' height='1' fill='#FFE98A'/><rect x='5' y='8' width='1' height='1' fill='#FFE98A'/><rect x='6' y='8' width='1' height='1' fill='#FFE98A'/><rect x='7' y='8' width='1' height='1' fill='#8A6400'/><rect x='8' y='8' width='1' height='1' fill='#FFD23F'/><rect x='9' y='8' width='1' height='1' fill='#8A6400'/><rect x='10' y='8' width='1' height='1' fill='#FFD23F'/><rect x='11' y='8' width='1' height='1' fill='#FFD23F'/><rect x='12' y='8' width='1' height='1' fill='#FFD23F'/><rect x='13' y='8' width='1' height='1' fill='#FFD23F'/><rect x='14' y='8' width='1' height='1' fill='#D9A400'/><rect x='15' y='8' width='1' height='1' fill='#6B4E00'/><rect x='0' y='9' width='1' height='1' fill='#6B4E00'/><rect x='1' y='9' width='1' height='1' fill='#FFE98A'/><rect x='2' y='9' width='1' height='1' fill='#FFE98A'/><rect x='3' y='9' width='1' height='1' fill='#FFE98A'/><rect x='4' y='9' width='1' height='1' fill='#FFE98A'/><rect x='5' y='9' width='1' height='1' fill='#8A6400'/><rect x='6' y='9' width='1' height='1' fill='#8A6400'/><rect x='7' y='9' width='1' height='1' fill='#8A6400'/><rect x='8' y='9' width='1' height='1' fill='#8A6400'/><rect x='9' y='9' width='1' height='1' fill='#FFD23F'/><rect x='10' y='9' width='1' height='1' fill='#FFD23F'/><rect x='11' y='9' width='1' height='1' fill='#FFD23F'/><rect x='12' y='9' width='1' height='1' fill='#FFD23F'/><rect x='13' y='9' width='1' height='1' fill='#FFD23F'/><rect x='14' y='9' width='1' height='1' fill='#D9A400'/><rect x='15' y='9' width='1' height='1' fill='#6B4E00'/><rect x='0' y='10' width='1' height='1' fill='#6B4E00'/><rect x='1' y='10' width='1' height='1' fill='#FFE98A'/><rect x='2' y='10' width='1' height='1' fill='#FFE98A'/><rect x='3' y='10' width='1' height='1' fill='#FFE98A'/><rect x='4' y='10' width='1' height='1' fill='#FFE98A'/><rect x='5' y='10' width='1' height='1' fill='#FFE98A'/><rect x='6' y='10' width='1' height='1' fill='#FFD23F'/><rect x='7' y='10' width='1' height='1' fill='#8A6400'/><rect x='8' y='10' width='1' height='1' fill='#FFD23F'/><rect x='9' y='10' width='1' height='1' fill='#FFD23F'/><rect x='10' y='10' width='1' height='1' fill='#FFD23F'/><rect x='11' y='10' width='1' height='1' fill='#FFD23F'/><rect x='12' y='10' width='1' height='1' fill='#FFD23F'/><rect x='13' y='10' width='1' height='1' fill='#D9A400'/><rect x='14' y='10' width='1' height='1' fill='#D9A400'/><rect x='15' y='10' width='1' height='1' fill='#6B4E00'/><rect x='0' y='11' width='1' height='1' fill='#6B4E00'/><rect x='1' y='11' width='1' height='1' fill='#FFE98A'/><rect x='2' y='11' width='1' height='1' fill='#FFE98A'/><rect x='3' y='11' width='1' height='1' fill='#FFE98A'/><rect x='4' y='11' width='1' height='1' fill='#FFE98A'/><rect x='5' y='11' width='1' height='1' fill='#FFD23F'/><rect x='6' y='11' width='1' height='1' fill='#FFD23F'/><rect x='7' y='11' width='1' height='1' fill='#FFD23F'/><rect x='8' y='11' width='1' height='1' fill='#FFD23F'/><rect x='9' y='11' width='1' height='1' fill='#FFD23F'/><rect x='10' y='11' width='1' height='1' fill='#FFD23F'/><rect x='11' y='11' width='1' height='1' fill='#FFD23F'/><rect x='12' y='11' width='1' height='1' fill='#FFD23F'/><rect x='13' y='11' width='1' height='1' fill='#D9A400'/><rect x='14' y='11' width='1' height='1' fill='#D9A400'/><rect x='15' y='11' width='1' height='1' fill='#6B4E00'/><rect x='1' y='12' width='1' height='1' fill='#6B4E00'/><rect x='2' y='12' width='1' height='1' fill='#FFE98A'/><rect x='3' y='12' width='1' height='1' fill='#FFE98A'/><rect x='4' y='12' width='1' height='1' fill='#FFE98A'/><rect x='5' y='12' width='1' height='1' fill='#FFD23F'/><rect x='6' y='12' width='1' height='1' fill='#FFD23F'/><rect x='7' y='12' width='1' height='1' fill='#FFD23F'/><rect x='8' y='12' width='1' height='1' fill='#FFD23F'/><rect x='9' y='12' width='1' height='1' fill='#FFD23F'/><rect x='10' y='12' width='1' height='1' fill='#FFD23F'/><rect x='11' y='12' width='1' height='1' fill='#FFD23F'/><rect x='12' y='12' width='1' height='1' fill='#D9A400'/><rect x='13' y='12' width='1' height='1' fill='#D9A400'/><rect x='14' y='12' width='1' height='1' fill='#6B4E00'/><rect x='1' y='13' width='1' height='1' fill='#6B4E00'/><rect x='2' y='13' width='1' height='1' fill='#FFD23F'/><rect x='3' y='13' width='1' height='1' fill='#FFD23F'/><rect x='4' y='13' width='1' height='1' fill='#FFD23F'/><rect x='5' y='13' width='1' height='1' fill='#FFD23F'/><rect x='6' y='13' width='1' height='1' fill='#FFD23F'/><rect x='7' y='13' width='1' height='1' fill='#FFD23F'/><rect x='8' y='13' width='1' height='1' fill='#FFD23F'/><rect x='9' y='13' width='1' height='1' fill='#FFD23F'/><rect x='10' y='13' width='1' height='1' fill='#FFD23F'/><rect x='11' y='13' width='1' height='1' fill='#D9A400'/><rect x='12' y='13' width='1' height='1' fill='#D9A400'/><rect x='13' y='13' width='1' height='1' fill='#D9A400'/><rect x='14' y='13' width='1' height='1' fill='#6B4E00'/><rect x='2' y='14' width='1' height='1' fill='#6B4E00'/><rect x='3' y='14' width='1' height='1' fill='#6B4E00'/><rect x='4' y='14' width='1' height='1' fill='#FFD23F'/><rect x='5' y='14' width='1' height='1' fill='#FFD23F'/><rect x='6' y='14' width='1' height='1' fill='#FFD23F'/><rect x='7' y='14' width='1' height='1' fill='#FFD23F'/><rect x='8' y='14' width='1' height='1' fill='#FFD23F'/><rect x='9' y='14' width='1' height='1' fill='#FFD23F'/><rect x='10' y='14' width='1' height='1' fill='#D9A400'/><rect x='11' y='14' width='1' height='1' fill='#D9A400'/><rect x='12' y='14' width='1' height='1' fill='#6B4E00'/><rect x='13' y='14' width='1' height='1' fill='#6B4E00'/><rect x='4' y='15' width='1' height='1' fill='#6B4E00'/><rect x='5' y='15' width='1' height='1' fill='#6B4E00'/><rect x='6' y='15' width='1' height='1' fill='#6B4E00'/><rect x='7' y='15' width='1' height='1' fill='#6B4E00'/><rect x='8' y='15' width='1' height='1' fill='#6B4E00'/><rect x='9' y='15' width='1' height='1' fill='#6B4E00'/><rect x='10' y='15' width='1' height='1' fill='#6B4E00'/><rect x='11' y='15' width='1' height='1' fill='#6B4E00'/></svg>";
/* Ryan, 2026-12-18: "the Points total should be cumulative": the big number is every week from Week 1 to now (the
   table below it stays this week's counts) */
const WKS0=Gm.weeks.filter(w=>Date.parse(w.week[0]+"T12:00:00")>=Date.parse("2026-11-30T12:00:00")),TOT={};
WKS0.forEach(w=>(w.reps||[]).forEach(x=>{TOT[x.tag]=(TOT[x.tag]||0)+(x.score||0)}));
const tot=r=>TOT[r.tag]??r.score;
const R=L?[...L.reps].sort((a,b)=>tot(b)-tot(a)):[],lead=R.length?tot(R[0])-tot(R[1]):0;
const pend=c=>(c.pending?` <small>· ${c.pending} pending</small>`:"")+(c.dropped?` <small>· ${c.dropped} dropped</small>`:"");
const card=(r,i)=>`<div class="g-p${i===0&&lead>0?" lead":""}">${BOX[r.tag]?`<img class="g-pic" src="${BOX[r.tag]}" alt="${e(r.name)} as a pixel-art boxer" width="240" height="315">`:""}<div class="g-nm">${[...L.reps].map(x=>x.name).sort().indexOf(r.name)===0?"1P":"2P"} ${e(r.name)}</div><div class="g-sc">${big(tot(r))}</div><div class="g-pt">total score</div><div class="g-tw">This week</div>
<table>${Gm.labels.map(([k,l])=>`<tr><td>${e(l)}${k==="submissions"?pend(r.counts):""}${k==="submissions"&&r.counts[k]>0?' <span class="g-win">★ win</span>':""}</td><td class="n">${r.counts[k]}</td><td class="x">× ${big(P[k])}</td></tr>`).join("")}</table>
<div class="g-lr">Coins: <b>${WKS.filter(w=>w.status!=="live"&&w.status!=="future"&&w.winner===r.name).length}</b></div></div>`;   /* Ryan, 2026-12-17: "use Week 3 and coins" */
/* Ryan, 2026-12-17: "Change Stage 1 to Week [#] - we are currently on week 3": weeks count from the Rough's first week (Mon 2026-11-30 = Week 1) */
const WK1=Date.parse("2026-11-30T12:00:00"),wkn=d=>Math.round((Date.parse(d+"T12:00:00")-WK1)/(7*864e5))+1;
/* Ryan, 2026-12-17: "Remove the Nov 23-29 box, start with the Nov 30 to Dec 6 as the Week 1. each box should represent a week" */
const WKS=Gm.weeks.filter(w=>wkn(w.week[0])>=1);
const tile=w=>{const nm=`Week ${wkn(w.week[0])}`,win=w.winner,sc=(w.reps||[]).length?["engaged","submissions"].map(k=>`<span>${k==="engaged"?"Engaged":"Projects"}: ${w.reps.map(x=>`${e(x.name)} ${x.counts[k]}`).join(" · ")}</span>`).join(""):"";   /* Ryan, 2026-12-18: "too much copy in this small box. just show Engaged: "X" Projects: "X" - one on each line under a space below the Weekly Coin winner" */   /* Ryan, 2026-12-18: "don't show the total points inside each box, show the engagements and submission totals" */
return `<div class="g-w ${w.status}${w.kind==="past"?" past":""}"><div class="g-wl">${nm}</div><div class="g-wd">${wd(w.week[0])} to ${wd(w.week[1])}</div>
<div class="g-ww">${w.status==="future"?"Ready?":win==null?"no points":win==="tie"?"Tie":(w.status==="live"?"week leader: "+e(win):COIN+e(win))}</div><div class="g-ws">${w.status==="future"?"":sc}</div></div>`};
/* Ryan, 2026-12-15: "Remove Capital Review and LOI as a counted stage for points - this is a top of funnel focus" */
const lg=[["+"+big(P.engaged),"New builder engaged","a builder from your Rough replies, has a connected call or meets you"],
["+"+big(P.submissions),"Project submission","a project you bring enters New Submission; it drops if the deal is lost or put on HOLD before Capital Review"],
["0","Capital Review and Deals","no points: this game is the top of the funnel"],
["0","Calls and emails","they move builders along; they score nothing"],["COIN","Each winner of a week earns a coin","the most points that week wins it"]]   /* Ryan, 2026-12-17 */;
el.innerHTML=`<div class="g-h">${L?`Week ${wkn(L.week[0])} · ${wd(L.week[0])} to ${wd(L.week[1])} · ${Gm.level_days_left} day${Gm.level_days_left===1?"":"s"} left`:`Round ${Gm.round}`}</div>
${L?`<div class="g-vs">${card(R[0],0)}<div class="g-v"><span>VS</span>${BOX.referee?`<img class="g-ref" src="${BOX.referee}" alt="The referee ringing the bell" width="160" height="132">`:""}</div>${card(R[1],1)}</div>`:""}
<div class="g-strip" style="--n:${WKS.length}">${WKS.map(tile).join("")}</div>
${BOX.training?`<img class="g-art" src="${BOX.training}" alt="Pixel-art training run along the river: every count is from HubSpot" title="Every count from HubSpot. Points: +100,000 a new builder engaged, +300,000 a project submission; calls, emails, Capital Review and Deals score nothing; each week's winner earns a coin."><div class="g-ft">Every count from HubSpot · +100,000 a new builder engaged · +300,000 a project submission · calls, emails, Capital Review and Deals score 0 · each week's winner earns a coin</div>`:`<div class="g-ft">Every count from HubSpot.</div>`}`}   /* Ryan, 2026-12-18: "Instead of the bottom section ... use this picture" (the points legend and footer; the rules are on the picture's hover) */
/* phone: the calendar keeps the last 5 working days (UX Lead gate, 2026-12-15) */
function calPhone(){document.querySelectorAll(".cl tr").forEach(tr=>{[...tr.children].filter(c=>c.matches(".cl-c,.cl-e0,.cl-e1,.cl-dh")).slice(0,5).forEach(c=>c.classList.add("cl-old"))})}
/* Ryan, 2026-12-18: "Under the Goal section, that's where we need to re-think. This needs align with Justin's 2027 Goals. Each
   week needs to have a GOAL for both New Engagements and Project Submissions. And we need to see through the first quarter
   what our numbers need to be. So show Jan, Feb and March"; then "we need to stick with A". The goals are the rule
   rules/weekly-goals.json q1_2027 (recorded by the trunk), outside D; the counts are the game's own weeks (HubSpot). */
const Q1=__Q1__;
function q1card(){const el=document.getElementById("s-q1"),dg=document.getElementById("s-detg");if(!Q1){el.hidden=true;if(dg)dg.open=true;return}el.hidden=false;
const MN=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],n=Math.round(Q1.team_per_month.submissions/Q1.submissions_per_rep_per_month)||2;
const iso=d=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
const mondays=ym=>{const [y,m]=ym.split("-").map(Number),o=[];for(let d=new Date(y,m-1,1,12);d.getMonth()===m-1;d.setDate(d.getDate()+1))if(d.getDay()===1)o.push(iso(d));return o};
const GW={};((D.game&&D.game.weeks)||[]).forEach(w=>{if(w.reps&&w.status!=="future")GW[w.week[0]]=w});
const act=(wk,k)=>wk&&GW[wk]?GW[wk].reps.reduce((a,x)=>a+(x.counts[k]||0),0):null;
const months=Object.keys(Q1.submissions_per_rep_per_week).sort().map(ym=>{const subs=Q1.submissions_per_rep_per_week[ym],eg=Q1.engaged_per_rep_per_week[ym],M=mondays(ym),W=subs.map((sv,i)=>({wk:M.length===subs.length?M[i]:null,i,e:eg,s:sv}));
return {name:MN[+ym.slice(5)-1],W,te:W.reduce((a,w)=>a+w.e,0),ts:W.reduce((a,w)=>a+w.s,0)}});
const cell=(a,g)=>a==null?g:`<b class="q-a">${a}</b> / ${g}`;
const mo=m=>`<div class="q-mo"><div class="q-mh"><b>${m.name}</b><span>${m.W.length} weeks</span></div><table><thead><tr><th>Week of</th><th>Engaged<br>each</th><th>Projects<br>each</th><th>Engaged<br>team</th><th>Projects<br>team</th></tr></thead><tbody>${m.W.map(w=>`<tr><td>${w.wk?e(gdt(w.wk)):"Week "+(w.i+1)}</td><td>${w.e}</td><td>${w.s}</td><td>${cell(act(w.wk,"engaged"),w.e*n)}</td><td>${cell(act(w.wk,"submissions"),w.s*n)}</td></tr>`).join("")}<tr class="q-tot"><td>${m.name}</td><td>${m.te}</td><td>${m.ts}</td><td>${m.te*n}</td><td>${m.ts*n}</td></tr></tbody></table></div>`;
const names=months.map(m=>m.name).join(" + ");
const T=[["Projects a month",Q1.team_per_month.submissions,`team · ${Q1.submissions_per_rep_per_month} per rep`],["Engaged a month",Q1.team_per_month.engaged,`team · ${Q1.engaged_per_rep_per_month} per rep`],["Projects in Q1",Q1.team_q1.submissions,names],["Engaged in Q1",Q1.team_q1.engaged,names]];
const L=D.game&&D.game.level,all=months.flatMap(m=>m.W),cur=L?all.find(w=>w.wk===L.week[0]):null,gw=cur||all[0];
const q1d=all[0]&&all[0].wk?gdt(all[0].wk):"the first week";
const lab=cur?"This week vs goal":"Today's pace vs Q1 goal",note=cur?"":`Counts: this week so far. Goal: the week of ${q1d}, when Q1 starts.`;
const row=(l,a,g,c)=>`<div class="q-r"><span>${e(l)}</span><div class="q-t" role="img" aria-label="${e(l)}: ${a} of ${g}"><i class="${c}" style="width:${Math.min(100,Math.round(100*a/g))}%"></i></div><b>${a} / ${g}</b></div>`;
const RR=L?[...L.reps].sort((x,y)=>x.name.localeCompare(y.name)):[],mine=RR.filter(r=>rep==="team"||r.tag===rep);
const per=mine.flatMap(r=>[row(r.name+" engaged",r.counts.engaged,gw.e,""),row(r.name+" projects",r.counts.submissions,gw.s,"g")]).join("");
const team=row("Engaged",RR.reduce((a,r)=>a+r.counts.engaged,0),gw.e*n,"")+row("Projects",RR.reduce((a,r)=>a+r.counts.submissions,0),gw.s*n,"g");
el.innerHTML=`<div class="aw-h" role="heading" aria-level="2">2027 Q1 goals</div><p class="aw-sub">${cur?"":`Starts ${e(q1d)}; until then the round goal above applies. `}Justin's 2027 model: ${Q1.team_per_month.submissions} project submissions a month for the team, ${Q1.submissions_per_rep_per_month} per rep.<br>Engaged = a builder from your Rough replies, has a connected call, or meets you. About 1 in ${Math.round(1/Q1.engaged_to_submission_rate)} engaged builders submits a project (${(100*Q1.engaged_to_submission_rate).toFixed(1)}%, measured in HubSpot), so ${Q1.submissions_per_rep_per_month} submissions a month needs ${Q1.engaged_per_rep_per_month} engaged.</p>
<div class="q-tg">${T.map(([l,v,t])=>`<div><em>${e(l)}</em><b>${v}</b><span>${e(t)}</span></div>`).join("")}</div>
<div class="q-ms">${months.map(mo).join("")}</div>
${L&&gw?`<div class="q-now"><div class="q-m"><div class="q-mt">${e(lab)}</div>${per}${note?`<p class="q-nt">${e(note)}</p>`:""}</div><div class="q-m"><div class="q-mt">Team this week</div>${team}</div></div>`:""}
<div class="aw-src">Goals: ${e(Q1.source)}. Counts: HubSpot. Projects = project submissions.</div>`}
function draw(){head();gamecard();topcard();q1card();goal();cal();flag();kpi();outcomes();relv();stack();calPhone();engagement();rough();cadence();activity();split();sources();document.querySelectorAll(".k-card").forEach(Kit.datesIn)}
draw();
}
</script>
"""


def q1_goals():
    """Ryan, 2026-12-18 ("then we need to stick with A"): the Q1 2027 weekly goals, from rules/weekly-goals.json key q1_2027
    (Justin's 2027 model; recorded by the trunk). None when the key is absent: the page then keeps the 4-week goal card."""
    p = os.path.join(ROOT, "rules", "weekly-goals.json")
    return (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}).get("q1_2027")


def boxers():
    """Ryan, 2026-12-18: one pixel-art boxer per rep (dashboards/scoreboard/boxers/<tag>.jpg, cropped from his VS image), as data URIs."""
    import base64
    d, out = os.path.join(ROOT, "dashboards", "scoreboard", "boxers"), {}
    for tag, _n, _s in REPS:
        p = os.path.join(d, tag + ".jpg")
        if os.path.exists(p):
            out[tag] = "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
    p = os.path.join(d, "training.jpg")   # Ryan, 2026-12-18: the picture that replaces the points legend
    if os.path.exists(p):
        out["training"] = "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
    p = os.path.join(d, "referee.png")   # Ryan, 2026-12-18: the referee from the same image, between the boxers below "VS"
    if os.path.exists(p):
        out["referee"] = "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
    return out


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
    open(out, "w", encoding="utf-8").write(PAGE.replace("__DATA__", js.replace("<", "\\u003c")).replace("__BOXERS__", json.dumps(boxers())).replace("__Q1__", json.dumps(q1_goals())))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
