#!/usr/bin/env python3 -I
"""The data health meter (Ryan, 2026-12-04: "show a data health meter at the top of the application, showing the latest
refresh from HubSpot, from Keenan's sheet (public filiings feed and Elementix"; plan v2 approved the same day).

    python3 -I scripts/data_health.py --date 2026-12-04

Answers "can I trust what I'm about to act on, and if not, who fixes it?" for four sources. Two kinds of problem:
  refresh  our pipeline (HubSpot, Elementix): "fail" means the refresh did not happen; publishing is already blocked
  source   an upstream source is behind (Keenan's sheet, county filings): "warn" with an owner, never "fail"
Thresholds, owners and fix lines: rules/data_health.json. Reads only files the run already wrote:
  HubSpot    runs/<d>/launch/board-hubspot.json (_pulled_at), scoreboard-data.json (generated_at), engagement-rate.json
  sheet      data/sheet-<d>/ and earlier snapshots (what changed), data/sheet-<d>/raw/meta.json (Keenan's last edit)
  filings    data/sheet-<d>/projects.csv and new-leads.csv dates (future dates are flagged, not used)
  Elementix  runs/<d>/decisions-loan.csv and scripts/board_loan_queue.py queue()
Writes runs/<d>/data-health.json with the last 7 days' statuses for the strip. Stdlib only, no connector call.
"""
import argparse, csv, datetime as dt, glob, importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = json.load(open(os.path.join(ROOT, "rules", "data_health.json"), encoding="utf-8"))["sources"]
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import team as T  # noqa: E402  rules/team.json: market order
MARKETS = T.MARKET_ORDER


def jl(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def ts(s):
    """Any stamp -> an aware UTC datetime, or None. Ryan, 2026-12-11 ("how many time has this happened?"): the Scoreboard
    stamps Eastern time (-05:00); written back with a "Z" it read 5 hours older ("HubSpot 8 h ago"). Every time is UTC
    inside this file; only labels are Eastern."""
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None
    return (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)).astimezone(dt.timezone.utc)


def et(t, fmt="%-I:%M %p ET"):
    """An Eastern label for a UTC time, daylight saving included (America/New_York)."""
    try:
        from zoneinfo import ZoneInfo
        return t.astimezone(ZoneInfo("America/New_York")).strftime(fmt)
    except Exception:
        return t.astimezone(dt.timezone(dt.timedelta(hours=-5))).strftime(fmt)


def day(s):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(s or "").strip())
    if not m:
        return None
    try:
        return dt.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def hub_status(missing, oldest, built, R=None):
    """D-031: fail when a pull is missing today; warn when the oldest pull is more than max_gap_to_build_hours older than
    the build; else ok. The page adds one live rule: a build from an earlier ET day reads fail."""
    R = R or RULES["hubspot"]
    if missing or oldest is None:
        return "fail"
    return "warn" if (built - oldest).total_seconds() / 3600 > R["max_gap_to_build_hours"] else "ok"


def self_test():
    u = dt.timezone.utc
    b = dt.datetime(2026, 12, 14, 14, 6, tzinfo=u)            # built 9:06 AM ET
    ok = [hub_status([], dt.datetime(2026, 12, 14, 14, 0, tzinfo=u), b) == "ok",      # pulled 9:00, built 9:06
          hub_status([], dt.datetime(2026, 12, 14, 10, 40, tzinfo=u), b) == "warn",   # the 5:40 AM Scoreboard in a 9:06 build
          hub_status(["Scoreboard"], dt.datetime(2026, 12, 14, 14, 0, tzinfo=u), b) == "fail"]
    print("data_health self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


def hubspot(date, run, now):
    R = RULES["hubspot"]
    bh, sb, er = jl(os.path.join(run, "launch", "board-hubspot.json")), jl(os.path.join(run, "scoreboard-data.json")), \
        jl(os.path.join(run, "engagement-rate.json"))
    mp = jl(os.path.join(run, "raw", "my-projects", "pulled.json"))
    hp = jl(os.path.join(run, "raw", "history", "plan.json"))
    parts = [("Allocation and Call Sheets", bh and bh.get("_date") == date and ts(bh.get("_pulled_at"))),
             ("Scoreboard", sb and sb.get("run_date") == date and ts(sb.get("generated_at")))]
    # Ryan, 2026-12-07 ("why is the 'DATA OK' If I'm also seeing this"): every section that shows HubSpot data has a pull
    # the meter watches; one missing today turns the meter red and names the section
    cp = jl(os.path.join(run, "raw", "calendar", "pulled.json"))
    extra = [("My Projects", mp and mp.get("date") == date and ts(mp.get("pulled_at"))),
             ("Scoreboard calendar", bool(cp) and cp.get("date") == date),
             ("Call Sheets history", bool(hp) and "read" in hp and not hp.get("not_read"))]
    missing = [n for n, t in parts + extra if not t]
    # the board pull is judged by age (it is refreshed before every update); the Scoreboard is a once-a-day report,
    # judged by whether it was pulled today
    # Ryan, 2026-12-10 ("any HubSpot refresh must include ALL Hubspot checks - activity and owners etc"): the meter is as
    # old as its OLDEST pull; a refresh of one pull never reads as fresh while another is from the morning
    timed = [(n, t) for n, t in parts + [("My Projects", mp and mp.get("date") == date and ts(mp.get("pulled_at")))] if t]
    oldest_n, oldest = min(timed, key=lambda x: x[1]) if timed else ("", None)
    # Ryan, 2026-12-14 ("why is this happening again?", D-031): the pages are a snapshot, so their age always grows; the
    # meter judges what can go wrong instead: a pull taken more than max_gap_to_build_hours before the build it went into
    # (a build on partly stale data), a pull missing today, or (on the page) a build from an earlier ET day
    age_h = (now - oldest).total_seconds() / 3600 if oldest else None   # the gap between the oldest pull and this build
    status = hub_status(missing, oldest, now, R)
    detail = [f"{n}: pulled {et(t)}" if t else f"{n}: not pulled today"
              for n, t in parts]
    _et = lambda t: et(t)
    _mp = mp and mp.get("date") == date and ts(mp.get("pulled_at"))
    detail.append(f"My Projects: pulled {_et(_mp)}" if _mp else "My Projects: not pulled today")
    detail += [f"{n}: {'pulled today' if t else 'not pulled today'}" for n, t in extra if n != "My Projects"]
    detail.append("Engagement rate: pulled today" if er and er.get("date") == date else "Engagement rate: not pulled today (the Scoreboard shows the last good day)")
    detail.append("Call Sheets also check a few fields live every 2 minutes while open; engagements, slots and the Loop come from the pulls above.")
    # Systems engineer, Dec 11: a call the rep undid in the app that HubSpot still records as Connected
    und = jl(os.path.join(run, "undone-in-hubspot.json")) or []
    if und:
        detail.append(f"Undone in the app but still Connected in HubSpot ({len(und)}): " + ", ".join(f"{u.get('builder')} ({u.get('rep')})" for u in und)
                      + ". The rep changes the call's outcome in HubSpot, or the builder leaves the Rough.")
        if status == "ok":
            status = "warn"
    detail.append("Fix: one full HubSpot refresh (every pull, owners and activity): scripts/pull_queue.py --plan --refresh, then the Scoreboard.")
    return {"status": status, "at": oldest.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if oldest else None,
            "headline": ("Not pulled today: " + ", ".join(missing)) if missing else (f"Data as of {_et(oldest)}" if status == "ok" else
                         f"{len(und)} undone call(s) still Connected in HubSpot" if und and age_h <= R["max_gap_to_build_hours"] else
                         f"Oldest pull: {oldest_n}, {_et(oldest)} ({age_h:.0f} h before this build)"),
            "detail": detail}


def snapshots(date):
    return sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??"))
                  if os.path.basename(d)[6:] <= date and os.path.exists(os.path.join(d, "projects.csv")))


DATE_COLS = ("plat_recorded_on", "plat_review_on", "entered_stage_on")


def sheet_changes(new, old):
    a = {(r["site_code"].strip(), r["builder"].strip()): r for r in rd(os.path.join(old, "projects.csv"))}
    b = {(r["site_code"].strip(), r["builder"].strip()): r for r in rd(os.path.join(new, "projects.csv"))}
    new_projects = len(set(b) - set(a))
    dated = sum(1 for k, r in b.items() if k in a and any((r.get(c) or "").strip() and (r.get(c) or "").strip() != (a[k].get(c) or "").strip() for c in DATE_COLS))
    la = {(r.get("project", "").strip(), r.get("builder", "").strip()) for r in rd(os.path.join(old, "new-leads.csv"))}
    lb = {(r.get("project", "").strip(), r.get("builder", "").strip()) for r in rd(os.path.join(new, "new-leads.csv"))}
    return {"new_projects": new_projects, "newly_dated": dated, "new_leads": len(lb - la), "since": os.path.basename(old)[6:]}


def sheet(date):
    R = RULES["sheet"]
    snaps = snapshots(date)
    if not snaps or os.path.basename(snaps[-1])[6:] != date:
        return {"status": "warn", "headline": "Not pulled today", "detail": ["The newest snapshot is " + (os.path.basename(snaps[-1])[6:] if snaps else "not on record") + "."]}, None
    cur = snaps[-1]
    last = sheet_changes(cur, snaps[-2]) if len(snaps) > 1 else None
    wk_from = (dt.date.fromisoformat(date) - dt.timedelta(days=R["quiet_days"])).isoformat()
    older = [s for s in snaps if os.path.basename(s)[6:] <= wk_from] or snaps[:1]
    week = sheet_changes(cur, older[-1]) if older[-1] != cur else None
    meta = jl(os.path.join(cur, "raw", "meta.json")) or {}
    mod = ts(meta.get("modifiedTime"))
    moved = week and (week["new_projects"] or week["newly_dated"] or week["new_leads"])
    f = lambda c: f"{c['new_projects']} new projects, {c['newly_dated']} projects newly dated, {c['new_leads']} new leads"
    detail = [f"Pulled today ({date})."]
    if last:
        detail.append(f"Since the last pull ({last['since']}): {f(last)}.")
    if week and not last:
        detail.append(f"Since {week['since']}: {f(week)}.")
    elif week and not moved:
        detail.append(f"Nothing new since {week['since']}.")
    detail.append(f"Keenan last edited the sheet {et(mod, '%b %-d, %-I:%M %p ET')}." if mod else "Keenan's last edit: not on record.")
    head = (f"Since yesterday: {f(last)}" if last else "First snapshot") if moved else "No change in a week"
    return {"status": "ok" if moved else "warn", "headline": head,
            "detail": detail, "last_edit": meta.get("modifiedTime")}, cur


def filings(date, cur):
    R = RULES["filings"]
    today = dt.date.fromisoformat(date)
    if not cur:
        return {"status": "warn", "headline": "Sheet not pulled today", "detail": []}
    p = [r for r in rd(os.path.join(cur, "projects.csv")) if r.get("metro", "").strip() in MARKETS]
    leads = rd(os.path.join(cur, "new-leads.csv"))
    future = []
    def newest(vals):
        good = [d for d in vals if d and d <= today]
        future.extend(d for d in vals if d and d > today)
        return max(good) if good else None
    # new-lead rows (site_code NL-...) mirror Keenan's new-leads tab, whose signal_date_basis explains a future date
    # (e.g. "on Concord council agenda"): those are scheduled, not errors (Ryan, 2026-12-04, on the new tab)
    own = [r for r in p if not r.get("site_code", "").startswith("NL-")]
    plat = newest([day(r.get("plat_recorded_on")) for r in own] +
                  [day(r.get("signal_date")) for r in leads if "plat recorded" in (r.get("stage") or "").lower()])
    review = newest([day(r.get("plat_review_on")) for r in own])
    plan = newest([day(r.get("entered_stage_on")) for r in own if "plan filed" in r.get("type", "")])
    errs = len(future)
    lead_days = [day(r.get("signal_date")) for r in leads]
    lead = max((d for d in lead_days if d and d <= today), default=None)
    scheduled = sorted({(r.get("builder", ""), r.get("project", "")) for r, d in zip(leads, lead_days) if d and d > today})
    by_county = {}
    for r in p:
        d = day(r.get("plat_recorded_on"))
        if d and d <= today:
            c = f'{r["county"].strip()} ({r["metro"].strip()})'
            by_county[c] = max(by_county.get(c, d), d)
    lagging = sorted((c for c, d in by_county.items() if (today - d).days > 60), key=lambda c: by_county[c])
    gap = (today - plat).days if plat else None
    fmt = lambda d: d.strftime("%b %-d, %Y") if d else "not on record"
    detail = [f"Newest plat recorded: {fmt(plat)}" + (f" ({gap // 7} weeks ago)" if gap is not None else ""),
              f"Newest plat in review: {fmt(review)}", f"Newest plan filed: {fmt(plan)}", f"Newest lead added: {fmt(lead)}"]
    if lagging:
        lab = lambda c: f"{c} (none since {by_county[c].year})" if (today - by_county[c]).days > 5 * 365 else f"{c} (last {by_county[c].strftime('%b %Y')})"
        detail.append("No new plat on Keenan's sheet in over 60 days: " + ", ".join(lab(c) for c in lagging[:8]) + (" and more" if len(lagging) > 8 else "") + ".")
    if future:
        detail.append(f"{len(future)} project date{'s are' if len(future) != 1 else ' is'} in the future (latest {max(future).strftime('%b %-d, %Y')}). Keenan to confirm each is a typo or a scheduled date.")
    if scheduled:
        detail.append(f"{len(scheduled)} new lead{'s are' if len(scheduled) != 1 else ' is'} scheduled ahead (e.g. on a council agenda); see the new leads tab.")
    ok = gap is not None and gap <= R["plat_ok_days"]
    return {"status": "ok" if ok else "warn", "headline": (f"Newest plat {gap // 7} weeks old" if gap is not None and gap > 13 else f"Newest plat {gap} days old" if gap is not None else "No plat dates on record"),
            "detail": detail, "newest": {"plat": plat and plat.isoformat(), "review": review and review.isoformat(),
                                         "plan": plan and plan.isoformat(), "lead": lead and lead.isoformat()},
            "future_dated": len(future), "lagging_counties": lagging}


def elementix(date, run):
    sp = importlib.util.spec_from_file_location("board_loan_queue", os.path.join(ROOT, "scripts", "board_loan_queue.py"))
    q = importlib.util.module_from_spec(sp); sp.loader.exec_module(q)
    if not os.path.exists(os.path.join(run, "launch", "allocation.html")):
        return {"status": "fail", "headline": "Board not built today", "detail": []}
    queue = q.queue(date, run)
    cards = [c for c in q.board(run) if c.get("band") in (1, 1.3, 1.4, 1.5, 1.6)]
    dl = {r["key"].strip(): r for r in rd(os.path.join(run, "decisions-loan.csv"))}
    cn = {r["key"]: r["county"].strip() for r in rd(os.path.join(run, "candidates.csv"))}
    nodata = sum(1 for c in cards if cn.get((c.get("key") or "").strip()) in q.NO_DATA)
    checked = [q.checked_on(dl[c["key"]]) for c in cards if (c.get("key") or "").strip() in dl]
    checked = [d for d in checked if d]
    blocking = [r for r in queue if r["blocking"] == "yes"]
    due = [r for r in queue if r["blocking"] != "yes"]
    status = "fail" if blocking else "warn" if due else "ok"
    detail = ([f"The other {nodata} are in Wake County, which has no mortgage data on record."] if nodata and len(checked) + nodata == len(cards)
              else [f"{nodata} are in Wake County, which has no mortgage data on record."] if nodata else [])
    detail.append(f"Checks dated {min(checked).strftime('%b %-d')} to {max(checked).strftime('%b %-d')}." if checked else "No check dates on record.")
    detail += [f"Due: {r['builder']} · {r['why']}" for r in (blocking + due)[:6]]
    return {"status": status, "n_due": len(due), "n_blocking": len(blocking), "headline": (f"{len(blocking)} Priority project{'s' if len(blocking) != 1 else ''} not checked" if blocking else
                                          f"{len(due)} check{'s' if len(due) != 1 else ''} due" if due else f"{len(checked)} of {len(cards)} Priority projects checked"),
            "detail": detail, "oldest": min(checked).isoformat() if checked else None}


def build(date):
    run = os.path.join(ROOT, "runs", date)
    now = dt.datetime.now(dt.timezone.utc)
    sh, cur = sheet(date)
    src = {"hubspot": hubspot(date, run, now), "sheet": sh, "filings": filings(date, cur), "elementix": elementix(date, run)}
    for k, v in src.items():
        R = RULES[k]
        v.update({"label": R["label"], "kind": R["kind"], "owner": R["owner"], "affects": R["affects"], "affects_text": R["affects_text"],
                  "fix": R["fix"] if v["status"] != "ok" else ""})
        # Ryan, 2026-12-11 ("why didn't the GTM Strategist automatically check and attempt to fix"): the fix says what is
        # true at this status (re-checks due vs a project with no check), with the count
        if v["status"] in (R.get("fix_by_status") or {}):
            v["fix"] = R["fix_by_status"][v["status"]].replace("{n}", str(v.get("n_blocking") if v["status"] == "fail" else v.get("n_due") or ""))
        if k == "filings" and v.get("lagging_counties"):
            v["fix"] = R["fix"]
    hist = []
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "data-health.json"))):
        d = p.split(os.sep)[-2]
        if d < date:
            h = jl(p) or {}
            hist.append({"date": d, "status": {k: (h.get("sources", {}).get(k) or {}).get("status") for k in RULES}})
    hist = hist[-6:] + [{"date": date, "status": {k: v["status"] for k, v in src.items()}}]
    out = {"date": date, "built_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "built_on_et": date, "sources": src, "history": hist}
    # one build, byte-identical (systems plan step 5): a re-run that finds nothing changed keeps the earlier check time,
    # so the apps rebuilt from the same sources come out the same
    prev = jl(os.path.join(run, "data-health.json")) or {}
    if prev.get("built_at") and dict(prev, built_at="") == dict(out, built_at=""):
        out["built_at"] = prev["built_at"]
    json.dump(out, open(os.path.join(run, "data-health.json"), "w", encoding="utf-8"), indent=1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    out = build(a.date)
    for k, v in out["sources"].items():
        print(f"{v['label']}: {v['status']} · {v['headline']}")
        for d in v["detail"]:
            print("   " + d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
