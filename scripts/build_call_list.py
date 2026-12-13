#!/usr/bin/env python3 -I
"""Builder Prioritization, last step: merge candidates with the agent's decisions, apply the cap,
write runs/<date>/call-list.md, call-list.csv and decisions.csv, and update data/decisions-cache.json.

    python3 -I scripts/build_call_list.py --date 2026-11-27 --markets Houston,Charlotte --cap 20
                                          [--no-cache-update] [--labels evals/call-list-labels.csv]

Inputs in runs/<date>/: candidates.csv (from prioritize.py), decisions-hubspot.csv
(from match_hubspot.py, adjudicated by the agent), decisions-loan.csv (agent's Elementix screen;
optional). Rows whose decisions are below the rules' min confidence go to "Needs a person".
Stdlib only; no connector calls.
"""
import argparse, csv, datetime as dt, glob, json, os, random, subprocess, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import callbacks as cbk
import facts as F               # state_of (one home)
import registry as REG          # live_id: merged-away HubSpot ids
import team as TM
import window_rank as wr     # place(): where a project sits in its call window (no side effects on import)

def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []

SUBSTAGE = {"plans in review": "plan_review", "bonding / platting lots": "plan_bonding", "site work permitted": "plan_sitework"}
_RULES = {}
def stage_key(x):
    need = _RULES.get("priority_score", {}).get("stage_need", {})
    if x["stage"].strip() == "Building homes":
        thr = _RULES.get("priority_score", {}).get("plat_started_max_share")
        try: share = float(x.get("started_share") or 1)
        except ValueError: share = 1
        if thr is not None and "plat_started" in need and share <= float(thr): return "plat_started"
        return "building"
    if x["type"].strip() == "Project (plan filed)":
        k = SUBSTAGE.get((x.get("substage") or "").strip().lower(), "plan")
        return k if k in need else "plan"
    return "plat"
def filing_group(x):
    return 0 if stage_key(x) != "building" else 1

def loan_kind(l):
    """Kind of the site-tied loans (rules loan_screen.loan_kinds). Rows written before 2026-11-28 have no
    loan_kind column: per-lot / lot-cluster read as construction, anything else as unsure."""
    k = (l.get("loan_kind") or "").strip().lower()
    if k: return k
    return "construction" if l.get("loan_pattern") in ("per-lot", "lot-cluster") else "unsure"

def kind_blocks_drop(l, rules, minc):
    """Ryan 2026-11-28, option 1: only open construction loans can take a project off the list. Returns a reason
    string when a 'drop' decision must be read as intel instead, else ''."""
    if not l or l["decision"] != "drop" or float(l["confidence"]) < minc: return ""
    kinds = rules.get("loan_screen", {}).get("drop_kinds")
    if not kinds: return ""
    k = loan_kind(l)
    if k not in kinds: return k
    if (l.get("still_open") or "").strip().lower() == "no": return "repaid"
    return ""

def p_financed(x, l, days, rules, minc):
    """Probability this project already has its loan, from the screen evidence. Graded, not binary.
    Returns (p, basis). Every number comes from rules['loan_match_probability']."""
    t = rules.get("loan_match_probability")
    if not t: return "", ""
    k = stage_key(x)
    pl = rules.get("loan_screen", {}).get("per_lot_loans", {})
    blocked = kind_blocks_drop(l, rules, minc)
    if blocked:
        lots = int(x["lots_n"] or 0); cov = (int(l.get("lots_financed") or 0) / lots) if lots else 0.0
        pp = t.get("per_lot", {"base": 0.3, "per_coverage": 0.5})
        return round(min(pp["base"] + pp["per_coverage"] * min(cov, 1.0), t["cap_without_site_tie"]), 2), \
            f"{blocked.replace('_', ' ')} loan on {l.get('lots_financed') or '?'} of {lots} lots: not counted as financed (Ryan 2026-11-28)"
    if l and l["decision"] == "drop" and float(l["confidence"]) >= minc and pl.get("action") == "intel" \
       and l.get("loan_pattern") in ("per-lot", "lot-cluster"):
        lots = int(x["lots_n"] or 0); cov = (int(l.get("lots_financed") or 0) / lots) if lots else 1.0
        if cov < float(pl.get("drop_at_coverage", 0.75)):
            pp = t.get("per_lot", {"base": 0.3, "per_coverage": 0.5})
            return round(min(pp["base"] + pp["per_coverage"] * cov, t["cap_without_site_tie"]), 2), f"per-lot loans on {l.get('lots_financed')} of {lots} lots"
    if l and l["decision"] == "drop" and float(l["confidence"]) >= minc:
        return t["site_tied_loan"], "site-tied loan recorded after the filing"
    if not l:
        return t["not_screened"], "not screened"
    if not l.get("entity_id") or l.get("match_method") in ("none", "search-weak"):
        return t["entity_not_found"], "no Elementix entity for the record name: unknown"
    kk = k if k in t["prior"] else ("plan" if k.startswith("plan") else "plat" if k == "plat_started" else k)
    hz = t["age_horizon_days"]; hz = (hz.get(k) or hz.get(kk) or 730) if isinstance(hz, dict) else hz
    base = t["prior"].get(k, t["prior"][kk]); age = min(max(days, 0) / hz, 1.0) * t["age_weight"].get(k, t["age_weight"][kk])
    p = base + age; basis = [f"prior {base} for {k}", f"+{age:.2f} for {days} days"]
    if l.get("site_check_method", "none") in ("", "none"):
        p = max(p, t["no_site_check"]); basis.append("no site-level check possible")
    if (l.get("bank_facilities") or "").strip() and not (l.get("bank_facilities") or "").strip().lower().startswith(("none", "no ", "n/a")) and t.get("bank_facility"):
        p = max(p, t["bank_facility"]); basis.append("bank facility in metro within 12 months")
    if l["decision"] == "unsure":
        p = max(p, t["unsure_evidence"]); basis.append("screen unsure: " + l["reason"][:80])
    return round(min(p, t["cap_without_site_tie"]), 2), "; ".join(basis)

def recency_or_timing(x, days, ps, today=None, plat_on=None):
    """The time factor: the call-window timing (facts.timing) when priority_score.timing.replaces_recency, else the
    linear recency. Building homes rows have no window and keep recency (Ryan, 2026-12-09, "a")."""
    rec = max(0.0, 1.0 - days / ps["recency_zero_days"]) if days is not None else 0.0
    if today is not None and (ps.get("timing") or {}).get("replaces_recency"):
        tv, _v = wr.F.timing(x, today, plat_on)
        if tv is not None:
            return tv
    return rec


def priority(x, h, days, pf, rules, lots_in_play=0, today=None, plat_on=None):
    """Priority components (0-1) and weighted score; weights in rules['priority_score']."""
    ps = rules.get("priority_score")
    if not ps: return {}
    k = stage_key(x); w = ps["weights"]
    rec = recency_or_timing(x, days, ps, today, plat_on)
    need = ps["stage_need"][k]
    unf = 1.0 - float(pf) if pf != "" else 0.5
    st = (h or {}).get("lifecyclestage", "")
    rel = ps["relationship"].get(st, ps["relationship"]["not_in_hubspot"]) if (h and h["decision"] == "match") else ps["relationship"]["not_in_hubspot"]
    lots = int(x["lots_n"]) if x["lots_n"] != "" else 0
    fc = ps.get("fit_core"); fit = (1.0 if fc[0] <= lots <= fc[1] else 0.8) if fc else 1.0
    comps = {"recency": round(rec, 2), "stage_need": need, "unfinanced": round(unf, 2), "relationship": rel, "fit": fit}
    fp = ps.get("lots_in_play")
    if fp and "lots_in_play" in w:
        comps["lots_in_play"] = round(min(1.0, lots_in_play / float(fp["lots_at_full_score"])), 2)
    comps = {c: v for c, v in comps.items() if c in w}
    score = sum(w[c] * v for c, v in comps.items())
    comps["priority_score"] = round(score, 3)
    return comps

def seed_loan_decisions(run_dir):
    """If run_dir has no decisions-loan.csv, copy the most recent earlier run's (never overwrites). Prints one line."""
    import shutil
    dst = os.path.join(run_dir, "decisions-loan.csv")
    if os.path.exists(dst): return
    runs_ = os.path.dirname(os.path.normpath(run_dir)); this = os.path.basename(os.path.normpath(run_dir))
    prev = sorted(d for d in os.listdir(runs_) if d < this and os.path.exists(os.path.join(runs_, d, "decisions-loan.csv")))
    if prev:
        shutil.copyfile(os.path.join(runs_, prev[-1], "decisions-loan.csv"), dst)
        print(f"seeded {os.path.relpath(dst, ROOT)} from runs/{prev[-1]}/decisions-loan.csv (no decisions-loan.csv in today's run dir)")

def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--markets", default="Houston,Charlotte")
    ap.add_argument("--cap", type=int, default=0, help="0 = rules daily_cap (reps x new_builders_per_rep)")
    ap.add_argument("--no-cache-update", action="store_true")
    ap.add_argument("--labels", default=os.path.join(ROOT, "evals", "call-list-labels.csv"))
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    ap.add_argument("--run-dir", default="", help="where candidates/decisions are read (default runs/<date>)")
    ap.add_argument("--out-dir", default="", help="where call-list files are written (default run-dir)")
    ap.add_argument("--callbacks", default="", help="callbacks pull CSV (default <run-dir>/callbacks.csv; see reference/hubspot.md)")
    a = ap.parse_args()
    rules = json.load(open(a.rules, encoding="utf-8"))
    _RULES.update(rules)
    hs, ls = rules["hubspot"], rules["loan_screen"]
    minc = rules["judgment_calls"]["min_confidence"]
    run = a.run_dir or os.path.join(ROOT, "runs", a.date)
    outd = a.out_dir or run; os.makedirs(outd, exist_ok=True)
    known_action = hs.get("engaged_or_later_action", "drop")
    hold_policy = rules["judgment_calls"].get("below_min_action", "hold")  # "hold" = needs a person; "flag" = rank, list for clean-up
    seed_loan_decisions(run)  # guard: a missing file would otherwise hold every unscreened row
    cands = rd(os.path.join(run, "candidates.csv"))
    # Held names never reach the Call List, the Pool or the HubSpot create plan (Ryan, 2026-12-01: Rock Service Station
    # removed; one home for held names: scripts/facts.py held_names). check_run "held_off_lists" guards it.
    held_ = wr.F.held_by_ryan()
    held_out_ = sorted({c["builder"] for c in cands if wr.F.is_held(c["builder"], held_)})
    cands = [c for c in cands if not wr.F.is_held(c["builder"], held_)]
    if held_out_:
        print("held names kept off the Call List: " + ", ".join(held_out_))
    hub = {r["builder"]: r for r in rd(os.path.join(run, "decisions-hubspot.csv"))}
    loan = {r["key"]: r for r in rd(os.path.join(run, "decisions-loan.csv"))}
    dc_ = rules["daily_cap"]
    # Ryan, 2026-12-01: the daily cap is retired; the open Rough slots are the only limit on new builders.
    cap_retired = bool(dc_.get("cap_retired", {}).get("value"))
    cap = a.cap or (10**6 if cap_retired else int(round(dc_.get("new_builders_per_day_team") or dc_["new_builders_per_rep"] * dc_["reps"])))
    # Ryan, 2026-12-01: "there's no reason to run a screen unless we've identified a project that indicates they might
    # need financing". With loan_screen.trigger = call_window, an unscreened row is held for the screen only when its
    # project is in its call window (plat or plan) or a rep picked it (runs/<date>/screen-picks.csv, column builder).
    screen_by_window = ls.get("trigger", {}).get("value") == "call_window"
    picks_p = os.path.join(run, "screen-picks.csv")
    screen_picks = {r["builder"] for r in rd(picks_p)} if os.path.exists(picks_p) else set()
    run_day_ = dt.date.fromisoformat(a.date)

    # Ryan, 2026-11-29 / 2026-11-30: "the date is the plat date"; a lot-deed date is never shown as a plat date, and an
    # undated plat does not reach a rep list until dated. The sheet's entered_stage_on falls back to the first lot
    # deed, so the call window for a platted, not-yet-building row is read from plat_recorded_on on the newest
    # snapshot (the same field the allocation board uses); blank means no date on record.
    # One home (PLAN.md section 1, 2026-12-02): the plat-date rule and the window live in scripts/facts.py.
    plat_on_ = wr.F.plat_dates()

    def window_group(r_):
        return wr.F.window(r_, run_day_, plat_on_)[0]

    builder_groups = {}
    for c_ in rd(os.path.join(run, "candidates.csv")):
        if c_.get("status") == "candidate":
            builder_groups.setdefault(c_["builder"], []).append(window_group(c_))

    def call_window(x_, b_):
        """in window / infill / not in a window, over every candidate project of the builder (Ryan, 2026-11-30:
        "we are only prioritizing prospects who are timely"). rough.py refills only from "in window" rows."""
        return wr.F.builder_window([window_group(x_)] + builder_groups.get(b_, []))

    def screen_trigger(x_, b_):
        """(held for the screen?, why not) for an unscreened row."""
        if not screen_by_window:
            return True, ""
        if b_ in screen_picks:
            return True, ""
        # best window group over every candidate project of the builder, not only the lead (review, 2026-12-01)
        gs_ = set([window_group(x_)] + builder_groups.get(b_, []))
        if gs_ & wr.F.IN_WINDOW:   # in the window, just past it, or opening soon / plan approved: screen ahead of the call
            return True, ""
        if gs_ & wr.F.INFILL:
            return False, "not screened: infill builder, screened when a rep picks it"
        return False, "not screened: no project in a call window"

    status = {}
    sp = os.path.join(ROOT, "data", "hubspot", f"company-status-{a.date}.csv")
    if not os.path.exists(sp):
        sps = sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "company-status-*.csv")))
        sp = sps[-1] if sps else ""
    if sp:
        status = {r["hs_object_id"]: r for r in rd(sp)}
    # footprint: every other candidate row per builder (buy-box plats/plans first, then building)
    from collections import defaultdict as _dd
    foot = _dd(list)
    for c in cands:
        if c["status"] == "candidate": foot[c["builder"].strip()].append(c)
    def mon(d):
        return dt.date.fromisoformat(d).strftime("%b %y") if d else "undated"
    def footprint(b, key):
        rows_ = [c for c in foot.get(b, []) if c["key"] != key or c["is_builder_best"] != "1"]
        rows_ = [c for c in rows_ if not (c["key"] == key)]
        q = [c for c in rows_ if c["tier"] in ("1", "3")]; bld = [c for c in rows_ if c["tier"] == "4"]
        dated = sorted([c for c in q if c["entered_date_iso"]], key=lambda c: c["entered_date_iso"], reverse=True)
        undated = [c for c in q if not c["entered_date_iso"]]
        parts = [f"{c['project'].strip()} {c['lots_n']} ({mon(c['entered_date_iso'])})" for c in dated[:3]]
        if len(dated) > 3: parts.append(f"+{len(dated)-3} more dated")
        if undated: parts.append(f"+{len(undated)} undated incl. " + ", ".join(f"{c['project'].strip()} {c['lots_n']}" for c in undated[:2]))
        if bld: parts.append(f"+{len(bld)} building")
        fp = rules.get("priority_score", {}).get("footprint", {})
        cutoff = ""
        if fp.get("window_days"):
            cutoff = (dt.date.fromisoformat(a.date) - dt.timedelta(days=int(fp["window_days"]))).isoformat()
        lots_recent = sum(int(c["lots_n"] or 0) for c in dated if not cutoff or c["entered_date_iso"] >= cutoff)
        lots_undated = sum(int(c["lots_n"] or 0) for c in undated) * float(fp.get("undated_weight", 0.5))
        n_recent = sum(1 for c in dated if not cutoff or c["entered_date_iso"] >= cutoff)
        return (len(q), len(bld), "; ".join(parts) if parts else "none", lots_recent, lots_undated, n_recent + len(undated))
    # lead project = the builder's most capital-urgent qualifying project (Ryan, 2026-11-27, rules.lead_project)
    lp = rules.get("lead_project", {})
    if lp.get("by") == "urgency":
        ps_ = rules["priority_score"]; w_ = ps_["weights"]
        def urgency(c):
            d_ = (dt.date.fromisoformat(a.date) - dt.date.fromisoformat(c["entered_date_iso"])).days if c["entered_date_iso"] else None
            rec_ = recency_or_timing(c, d_, ps_, dt.date.fromisoformat(a.date), wr.F.plat_dates())
            return w_["recency"] * rec_ + w_["stage_need"] * ps_["stage_need"][stage_key(c)], (c["entered_date_iso"] or "")
        groups = {}
        for c in cands:
            if c["status"] == "candidate": groups.setdefault(c["builder"].strip(), []).append(c)
        switched = 0
        for b, cs in groups.items():
            lead = max(cs, key=urgency)
            if lead["is_builder_best"] != "1":
                switched += 1
                for c in cs:
                    c["is_builder_best"] = "1" if c is lead else "0"
                    fl = c["flags"].split("; ")
                    c["section"] = ("unverified stage" if "unverified stage" in fl else "stale filing" if "stale filing" in fl else "ranked") if c is lead else "other project"
                    c["other_projects"] = ""
            lead["lead_urgency"] = round(urgency(lead)[0], 3)
        if switched:
            print(f"lead project changed for {switched} builders (most capital-urgent project leads)")
            cp_ = os.path.join(run, "candidates.csv")
            with open(cp_, newline="", encoding="utf-8") as f_: cols_ = next(csv.reader(f_))
            with open(cp_, "w", newline="", encoding="utf-8") as f_:
                w_ = csv.DictWriter(f_, fieldnames=cols_, extrasaction="ignore"); w_.writeheader(); w_.writerows(cands)
    best = [x for x in cands if x["is_builder_best"] == "1"]
    ranked, nextup, needs, unverified, stale, dropped, top, cleanup = [], [], [], [], [], [], [], []
    decisions = []
    for x in best:
        b = x["builder"].strip(); flags = [f for f in x["flags"].split("; ") if f]
        h = hub.get(b); l = loan.get(x["key"])
        row = {
            "rank": "", "builder": b, "metro": x["metro"], "project": x["project"], "site_code": x["site_code"],
            "type": {"Project (subdivided)": "plat recorded", "Project (plan filed)": "plan filed"}.get(x["type"], "builder land"),
            "stage": x["stage"], "entered_stage_on": x["entered_date_iso"] or "not on record", "lots": x["lots_n"],
            "homes_permitted": x["homes_permitted"] or "not on record",
            "units": (f"{x['lots_n']} lots on plat" if x["type"] == "Project (subdivided)" else f"{x['lots_n']} lots on plan" if x["type"] == "Project (plan filed)" else f"{x['acres'] or '?'} acres")
                     + (f", {x['homes_permitted'] or 0} permitted" if x["stage"] == "Building homes" else ""),
            "why it ranks here": f"Tier {x['tier']}: {x['why']}", "HubSpot stage": "not checked", "owner": "", "next-touch date": "not logged",
            "flag": "", "builder_entity": x["builder_entity"], "tier": x["tier"], "key": x["key"], "county": x["county"],
            "other_projects": x["other_projects"], "hubspot_company_id": "",
            "market": f"{x['metro'].strip()} / {x['county'].strip()}", "HubSpot status": "",
        }
        nq, nb, row["other qualifying plats"], lots_recent, lots_undated, n_other = footprint(b, x["key"])
        def _days(c):
            return (dt.date.fromisoformat(a.date) - dt.date.fromisoformat(c["entered_date_iso"])).days if c["entered_date_iso"] else None
        def _typ(c):
            return {"Project (subdivided)": "plat recorded", "Project (plan filed)": "plan filed"}.get(c["type"].strip(), "builder land")
        allp = sorted(foot.get(b, []), key=lambda c: (c["key"] != x["key"], c["entered_date_iso"] == "", c["entered_date_iso"]), reverse=False)
        allp = [x] + [c for c in allp if c is not x and c["key"] != x["key"]]
        allp = allp[:1] + sorted(allp[1:], key=lambda c: (c["entered_date_iso"] == "", -int((c["entered_date_iso"] or "0000-00-00").replace("-", ""))))
        row["projects"] = " | ".join(
            f"{c['project'].strip()} · {_typ(c)} · {c['stage'].strip()} · {('%dd' % _days(c)) if _days(c) is not None else 'undated'} · {c['lots_n'] or '?'} lots"
            + (f" · {c['homes_permitted'] or 0} permitted" if c["stage"].strip() == "Building homes" else "")
            + (" (lead)" if c is x else "") for c in allp)
        row["_projects_rows"] = allp
        row["qualifying_plats_n"] = nq + 1
        lead_lots = int(x["lots_n"] or 0) if x["type"] != "Builder land (not subdivided)" and x["stage"].strip() != "Building homes" else 0
        row["lots in play"] = round(lead_lots + lots_recent + lots_undated)
        row["projects in play"] = (1 if lead_lots else 0) + n_other
        drop_reason = ""; person = []
        run_day = dt.date.fromisoformat(a.date)
        days = (run_day - dt.date.fromisoformat(x["entered_date_iso"])).days if x["entered_date_iso"] else None
        row["days since filed"] = "" if days is None else days
        if h:
            decisions.append({"key": x["key"], "builder": b, "call": "hubspot_match", "decision": h["decision"], "confidence": h["confidence"],
                              "detail": f'{h["hubspot_name"]} ({h["hubspot_company_id"]}) {h["lifecycle_label"]}; open deals: {h["open_deals"] or "none"}; {h["reason"]}',
                              "source": h["source"]})
            if float(h["confidence"]) < minc:
                person.append(("HubSpot match unsure", f"({h['confidence']}) candidate {h['hubspot_name'] or 'none'}: {h['reason']}"))
            elif h["decision"] == "match":
                row["HubSpot stage"] = h["lifecycle_label"] or "stage blank"; row["owner"] = h["owner"]; row["hubspot_company_id"] = h["hubspot_company_id"]
                # a matched id HubSpot no longer returns (merged away) moves to the live record, with that record's owner
                # (registry.live_id; Ryan, 2026-12-13, Mike's RiverWILD: Longleaf Village kept 31952098156 and "Ben Conte")
                _lid, _lrow = REG.live_id(b, h["hubspot_company_id"], F.state_of(*((x["metro"].split(" / ") + [""])[:2])))
                if _lid != h["hubspot_company_id"]:
                    _oid = (_lrow.get("owner_id") or "").strip()
                    row["hubspot_company_id"] = _lid
                    row["owner"] = {r_["owner_id"]: r_["hubspot_name"] for r_ in TM.reps()}.get(_oid) or (f"HubSpot owner {_oid}" if _oid else "")
                st_ = status.get(row["hubspot_company_id"], {})
                parts_ = []
                if st_.get("engagement_status"): parts_.append(st_["engagement_status"] + (" " + st_["engaged_date"][:10] if st_.get("engaged_date") else ""))
                if st_.get("lead_disposition"): parts_.append("disposition: " + st_["lead_disposition"])
                if st_.get("sourcing_pipeline_outreach_attempted_date"): parts_.append("outreach attempted " + st_["sourcing_pipeline_outreach_attempted_date"][:10])
                row["HubSpot status"] = " · ".join(parts_) if parts_ else ("no status" if st_ else "")
                if h["lifecyclestage"] == "164524984":
                    disp_ = st_.get("lead_disposition", "") if st_ else ""
                    flags.append("DQ in HubSpot" + (f" ({disp_})" if disp_ else "") + ": confirm the status with the rep")
                if h["lifecyclestage"] in hs["engaged_or_later"] and st_ and not (st_.get("engagement_status") or st_.get("sourcing_pipeline_outreach_attempted_date") or st_.get("engaged_date")):
                    flags.append("lifecycle vs status conflict: " + h["lifecycle_label"] + " but no engagement status or outreach date")
                if st_.get("lead_disposition", "").lower().startswith("lost"):
                    flags.append("lost a deal before (disposition: " + st_["lead_disposition"] + "): ask why")
                if h["lifecyclestage"] == "1191618385" and st_ and not (st_.get("sourcing_pipeline_outreach_attempted_date") or st_.get("notes_last_contacted")):
                    flags.append("lifecycle vs status conflict: 3 - Working but no outreach date or logged touch")
                if h["lifecyclestage"] in ("lead",) and st_.get("engagement_status"):
                    flags.append("lifecycle vs status conflict: 1 - Known but status " + st_["engagement_status"])
                row["next-touch date"] = "no touch logged" if not h["notes_last_contacted"] else f"last touch {h['notes_last_contacted'][:10]}; cadence approved (6 touches in 15 business days), dates start when hands are dealt"
                if h["drop"] and known_action == "top":  # not approved by Ryan (2026-11-27); kept only so the option can be dry-run
                    row["tier"] = "0"; row["why it ranks here"] = f"Tier 0 (known builder, {h['lifecycle_label']}): {x['why']}"
                    if h["open_deals"]: flags.append("open deal: " + h["open_deals"])
                elif h["drop"] and known_action == "flag":
                    flags.append(f"known builder: {h['lifecycle_label']}")
                    if h["open_deals"]: flags.append("open deal: " + h["open_deals"])
                elif h["drop"]: drop_reason = h["drop"]
            else:
                row["HubSpot stage"] = "not in HubSpot"; row["next-touch date"] = "not logged"; flags.append("new name (create in HubSpot)")
        else:
            row["HubSpot stage"] = "not checked"
        if l:
            decisions.append({"key": x["key"], "builder": b, "call": "loan_screen", "decision": l["decision"], "confidence": l["confidence"],
                              "detail": f'entity {l["entity_name_matched"] or "none"} ({l["match_method"]}); mortgages since {l["entered_date_iso"]}: {l["mortgages_since_count"]}; {l["reason"]}',
                              "source": l["source"]})
            pl_ = ls.get("per_lot_loans", {})
            lots_ = int(x["lots_n"] or 0); cov_ = (int(l.get("lots_financed") or 0) / lots_) if lots_ else 1.0
            per_lot_intel = (l["decision"] == "drop" and float(l["confidence"]) >= minc and pl_.get("action") == "intel"
                             and l.get("loan_pattern") in ("per-lot", "lot-cluster") and cov_ < float(pl_.get("drop_at_coverage", 0.75)))
            blocked_ = kind_blocks_drop(l, rules, minc)
            if blocked_:
                lenders_ = sorted({seg.split(";")[1].strip() for seg in l["mortgage_detail"].split("||") if seg.count(";") >= 1})
                flags.append(f"loan intel: {blocked_.replace('_', ' ')} loan on {l.get('lots_financed') or '?'} of {lots_} lots"
                             + (f" ({', '.join(lenders_[:3])})" if lenders_ else "") + ": ask how the homes will be financed")
            elif per_lot_intel:
                lenders_ = sorted({seg.split(";")[1].strip() for seg in l["mortgage_detail"].split("||") if seg.count(";") >= 1})
                flags.append(f"building one loan at a time: {l.get('lots_financed')} of {lots_} lots financed ({', '.join(lenders_[:3])})")
            elif l["decision"] == "drop" and float(l["confidence"]) >= minc: drop_reason = drop_reason or "recorded_loan"
            if (l.get("bank_facilities") or "").strip() and not (l.get("bank_facilities") or "").strip().lower().startswith(("none", "no ", "n/a")):
                flags.append("bank line in metro: " + l["bank_facilities"].split("||")[0].strip()[:60] + ": ask about the line")
            if l.get("loan_pattern") == "unsure" and not (l["decision"] == "drop" and float(l["confidence"]) >= minc):
                person.append(("loan screen unsure", f"({l['confidence']}) {l.get('loan_pattern_note') or l['reason']}"))
            elif not l.get("entity_id") or l.get("match_method") in ("none", "search-weak"):
                person.append(("Elementix entity not found", f"record name '{x['builder_entity']}' has no Elementix entity: get the legal entity name from the rep or the plat"))
            elif l["decision"] == "unsure" or float(l["confidence"]) < minc:
                person.append(("loan screen unsure", f"({l['confidence']}) {l['reason']}"))
            elif l["decision"] == "keep" and l["match_method"] in ("", "none") and "no entity" in l["reason"]:
                flags.append("entity not in Elementix")
        elif (row["tier"] in ("0", "1", "2", "3")) and x["section"] in ("ranked",) and x["county"].strip() not in ls["counties_without_mortgage_data"]:
            flags.append("loan screen not run")
        elif x["section"] == "unverified stage":
            flags.append("loan screen not possible (no stage date)")
        elif x["tier"] == "4":
            flags.append("not loan-screened (tier 4)")
        row["_group"] = filing_group(x); row["substage"] = x.get("substage", ""); row["stage key"] = stage_key(x)
        pf, basis = p_financed(x, l, days if days is not None else 0, rules, minc)
        row["p_financed"] = pf; row["p_financed_basis"] = basis
        row.update(priority(x, h, days, pf, rules, row.get("lots in play", 0), run_day_, plat_on_))
        row["flag"] = "; ".join(flags)
        row["judgment detail"] = " / ".join(f"{t}: {d}" for t, d in person)
        if drop_reason:
            row["drop_reason"] = drop_reason; dropped.append(row); continue
        if x["section"] == "unverified stage":
            if person: row["flag"] = "; ".join(flags + [t for t, d in person])
            row["call_window"] = call_window(x, b)   # every section carries it, so the board and the list agree (2026-12-02)
            unverified.append(row); continue
        if x["section"] == "stale filing":
            if person: row["flag"] = "; ".join(flags + [t for t, d in person])
            row["call_window"] = call_window(x, b)   # every section carries it, so the board and the list agree (2026-12-02)
            stale.append(row); continue
        screened = bool(l) and float(l["confidence"]) >= minc and (l["decision"] == "keep" or any(t.startswith("building one loan at a time") for t in flags))
        wake_row = x["county"].strip() in ls["counties_without_mortgage_data"]
        would_rank = row["tier"] == "0" or len(ranked) < cap
        unscreened_ = (not l) and (not wake_row)   # no loan decision at all; a judgment note on the row does not excuse it
        trig_, why_not_ = screen_trigger(x, b) if unscreened_ else (True, "")
        no_entity_ = bool(l) and (not l.get("entity_id") or l.get("match_method") in ("none", "search-weak"))
        # yes = settled keep; unsure = the screen ran and could not settle it; no entity = Elementix has no entity to
        # screen (both rank with their flag, Ryan 2026-11-27); no data = county without mortgage records (eligible, flagged); no = never run
        row["loan_screened"] = "yes" if screened else ("no data" if wake_row else (("no entity" if no_entity_ else "unsure") if l else "no"))
        # Ryan, 2026-12-01: "add the wake county builders to the rough, just make sure that they are flagged that we
        # don't have mortgage data": a county with no mortgage records ranks and is eligible, always with this flag.
        if wake_row and not screened:
            flags = [f for f in flags if f not in ("loan screen not run", "not loan-screened (tier 4)") and not f.startswith("loan screen not possible")]
            flags.append(f"no mortgage data for {x['county'].strip()} County: financing not checked")
            row["flag"] = "; ".join(flags)
        row["call_window"] = call_window(x, b)
        row["_noscreen"] = unscreened_ and not trig_   # listed, flagged, never held and never ranked
        if row["_noscreen"]:
            flags = [f for f in flags if f not in ("loan screen not run", "not loan-screened (tier 4)")] + [why_not_]
            row["flag"] = "; ".join(flags)
        row["_gate"] = unscreened_ and trig_  # re-checked in score order after the sort
        if would_rank and unscreened_ and trig_:
            person.append(("loan screen not run", "no Elementix decision for this row yet"))
            row["judgment detail"] = "loan screen not run: no Elementix decision for this row yet"
        if would_rank and person and (hold_policy == "hold" or any(t == "loan screen not run" for t, d in person)):
            row["needs a person"] = row["judgment detail"]; needs.append(row); continue
        if person:
            cleanup.append({"builder": b, "metro": x["metro"], "project": x["project"], "filed": row["entered_stage_on"],
                            "what to clean up": " / ".join(f"{t}: {d}" for t, d in person)})
        if row["tier"] == "0" and not row["_noscreen"]:
            top.append(row); continue
        if person:
            row["flag"] = "; ".join(flags + [t for t, d in person])
        (ranked if (len(ranked) < cap and not row["_noscreen"]) else nextup).append(row)
    stage_order = {v: i for i, v in enumerate(["customer", "opportunity", "salesqualifiedlead"])}
    top.sort(key=lambda r: (stage_order.get(hub.get(r["builder"], {}).get("lifecyclestage", ""), 9), r["entered_stage_on"] == "not on record", "" if r["entered_stage_on"] == "not on record" else "-" + r["entered_stage_on"]))
    ranked = top + ranked
    pool = ranked + nextup
    for i, r in enumerate(pool, 1): r["date_rank"] = i
    if rules.get("ranking", {}).get("by") == "score":
        # filing-based rows (plat recorded / plan filed) before every Building-homes row; score within each group
        pool.sort(key=lambda r: (r.get("_group", 0), -float(r.get("priority_score") or 0), r["date_rank"]))
        # The "loan screen not run" gate above ran on date order; the final rank is by score. Apply the gate again
        # in score order: an unscreened row never takes a ranked slot, it goes to Needs a person (script fix 2026-11-28).
        ranked, nextup = [], []
        for r in pool:
            if r.get("_noscreen"):
                nextup.append(r); continue
            if len(ranked) < cap + len(top):
                if r.get("_gate") and r["tier"] != "0":
                    r["judgment detail"] = r["judgment detail"] or "loan screen not run: no Elementix decision for this row yet"
                    r["needs a person"] = r["judgment detail"]
                    r["flag"] = "; ".join(f for f in (r["flag"], "loan screen not run") if f and f not in r["flag"].split("; "))
                    needs.append(r); continue
                ranked.append(r)
            else:
                nextup.append(r)
    assert not any(r.get("_gate") and r["tier"] != "0" for r in ranked), "unscreened row in the ranked list"
    for r in pool:
        if r.get("priority_score") not in ("", None):
            parts = [f"{c} {r[c]}" for c in ("recency", "stage_need", "unfinanced", "relationship", "lots_in_play") if c in r]
            r["why it ranks here"] = r["why it ranks here"].rstrip(".") + f". Score {r['priority_score']}: " + ", ".join(parts) + "."
    by_metro = {}
    for r in ranked + nextup:
        m = r["metro"]; by_metro[m] = max(by_metro.get(m, 0), r.get("qualifying_plats_n", 1))
    for r in ranked + nextup:
        n = r.get("qualifying_plats_n", 1)
        if n >= 3:
            most = ", most of any " + r["metro"] + " builder on this list" if n == by_metro[r["metro"]] else ""
            r["flag"] = "; ".join([f for f in [r["flag"], f"{n} qualifying plats on the sheet{most}"] if f])
    for i, r in enumerate(ranked, 1): r["rank"] = i
    for i, r in enumerate(nextup, 1): r["rank"] = f"next {i}"

    # "new since yesterday": compare with the most recent earlier run's call-list.csv
    prev_dates = sorted(d for d in os.listdir(os.path.join(ROOT, "runs")) if d < a.date and os.path.exists(os.path.join(ROOT, "runs", d, "call-list.csv")))
    new_col = None
    if prev_dates:
        pd_ = prev_dates[-1]; new_col = f"new_since_{pd_}"
        prev = {r["key"]: r for r in rd(os.path.join(ROOT, "runs", pd_, "call-list.csv"))}
        prev_metros = {r["metro"] for r in prev.values()}
        for r in ranked + nextup + needs + unverified + stale:
            q = prev.get(r["key"])
            if q:
                r[new_col] = f"no, was #{q['rank']}" if q["section"] == "ranked" else f"no, was {q['section']}"
            elif r["metro"] not in prev_metros:
                r[new_col] = f"new market (not on the {pd_[5:]} list)"
            else:
                r[new_col] = "yes"

    # eval agreement
    try:
        ev = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "eval.py"), "--candidates",
                             os.path.join(run, "candidates.csv"), "--labels", a.labels, "--quiet"],
                            capture_output=True, text=True, timeout=60).stdout.strip().splitlines()
        agreement = ev[0] if ev else "eval not run"
    except Exception as e:
        agreement = f"eval not run ({e})"

    # three random-row check against the snapshot
    snaps = sorted(d for d in os.listdir(os.path.join(ROOT, "data")) if d.startswith("sheet-") and os.path.exists(os.path.join(ROOT, "data", d, "projects.csv")))   # skip partial pulls
    snap_rows = rd(os.path.join(ROOT, "data", snaps[-1], "projects.csv")) if snaps else []
    on_sheet = {(r["site_code"].strip(), r["builder"].strip(), r["project"].strip()): r for r in snap_rows}
    rng = random.Random(a.date); checks = []
    for r in rng.sample(ranked, min(3, len(ranked))):
        s = on_sheet.get((r["site_code"], r["builder"], r["project"]))
        ok = s is not None and (s["entered_stage_on"].strip() == r["entered_stage_on"] or (not s["entered_stage_on"].strip() and r["entered_stage_on"] == "not on record"))
        verdict = "is on Keenan's sheet (snapshot " + snaps[-1][6:] + ")" if ok else "NOT FOUND on the snapshot"
        checks.append(f"{r['builder']} is row {r['rank']} because {r['why it ranks here'][8:]} "
                      f"Sheet check: site {r['site_code']}, project \"{r['project']}\", entered_stage_on {r['entered_stage_on']} {verdict}.")

    tier_label = {"0": "known builder"} | {str(t["tier"]): t["label"] for t in rules["tiers"]}
    tiers = Counter(r["tier"] for r in ranked + nextup); flagc = Counter(f for r in ranked + nextup + unverified for f in r["flag"].split("; ") if f)
    script_drops = Counter(x["drop_reason"] for x in cands if x["status"] == "dropped")
    agent_drops = Counter(r["drop_reason"] for r in dropped)
    open_items = [
        ("No daily cap (retired by Ryan, 2026-12-01): the open Rough slots are the only limit on new builders." if (cap_retired and not a.cap) else f"Daily cap {cap} ranked rows used ({dc_.get('new_builders_per_day_team') or dc_['new_builders_per_rep']} a day for the team{' + cap override' if a.cap else ''}; set by the GTM Strategist under Ryan's 2026-11-28 delegation)."),
        *(["Loan checks are a stopgap (Ryan, 2026-12-01): every loan result and loan intel line is provisional until Keenan's mortgage-check system replaces it."] if ls.get("stopgap", {}).get("value") else []),
        "Cadence approved 2026-11-28 (Option A: 6 touches in 15 business days, at least 3 calls) but no hands are dealt yet: next-touch dates are shown as last touch only.",
        "Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.",
        "No previous snapshot: nothing can be flagged new; the first diff is possible after the next pull." if len(snaps) < 2 else f"New filings are rows absent from snapshot {snaps[-2][6:]}.",
        f"Eval against Ryan's labels: {agreement}.",
    ]
    if any("loan screen not run" in r["flag"] for r in ranked + nextup): open_items.append("Some tier 1-3 rows were not loan-screened (decisions-loan.csv missing them).")
    if not hub: open_items.append("HubSpot decisions file missing: no HubSpot stage or deal check applied.")
    missing_b = sum(1 for r in ranked + nextup + unverified if "builder not on Builders tab" in r["flag"])
    if missing_b: open_items.append(f"{missing_b} builders are on the Projects tab but not on the Builders tab (exclusion cannot be checked; line for Keenan).")

    # ---- Callbacks due: a next touch due, listed independently of the ranking; never changes a score or rank
    today_d = dt.date.fromisoformat(a.date)
    from scoreboard_build import HOLIDAYS
    cb_pull = cbk.read_pull(a.callbacks or os.path.join(run, "callbacks.csv"), a.rules)
    cb_rows = cbk.classify(cb_pull, today_d, a.rules, HOLIDAYS) if cb_pull is not None else None
    owners_map = hs.get("owners", {})
    cb_by_id = {r["id"]: r for r in (cb_rows or [])}
    for r in ranked + nextup + needs + unverified + stale:
        c_ = cb_by_id.get(r.get("hubspot_company_id", ""))
        r["callback_due"] = (f"{c_['status']} ({c_['callback_date'].isoformat()}" + (f", {c_['days_overdue']}d overdue" if c_["status"] == "overdue" else "") + ")") if c_ else ""
    if cb_rows is None:
        cb_md = [cbk.FALLBACK]
    elif not cb_rows:
        cb_md = ["none due, overdue, or coming up in the next %d business days (source: HubSpot, checked %s)." % (cbk.config(a.rules)[2]["coming_up_business_days"], a.date)]
    else:
        ranked_ids = {r.get("hubspot_company_id", "") for r in ranked + nextup}
        cb_md = ["A callback is a next touch due, not a rank change; scores and ranks above are unchanged. Source: HubSpot company property `%s`, checked %s." % (cbk.config(a.rules)[0], a.date), "",
                 md_table(["status", "builder", "owner", "callback date", "days overdue", "last call outcome", "on today's list"],
                          [{"status": c["status"], "builder": c["name"], "owner": owners_map.get(c["owner"], c["owner"] or "not on record"),
                            "callback date": c["callback_date"].isoformat(), "days overdue": c["days_overdue"] if c["status"] == "overdue" else "",
                            "last call outcome": c["outcome"] or "not logged", "on today's list": "yes" if c["id"] in ranked_ids else "no"} for c in cb_rows])]
        with open(os.path.join(outd, "callbacks-due.csv"), "w", newline="", encoding="utf-8") as f_:
            w_ = csv.writer(f_); w_.writerow(["hubspot_company_id", "builder", "owner", "callback_date", "status", "days_overdue", "call_outcome"])
            for c in cb_rows: w_.writerow([c["id"], c["name"], owners_map.get(c["owner"], c["owner"]), c["callback_date"].isoformat(), c["status"], c["days_overdue"], c["outcome"]])

    cols = ["rank","builder","market","stage","entered_stage_on","days since filed","project","units","other qualifying plats",
            "lots in play","projects in play","projects","p_financed","priority_score","HubSpot stage","HubSpot status","owner","next-touch date",
            "flag","why it ranks here","site_code","type","lots","homes_permitted","builder_entity"]
    if new_col: cols.append(new_col)
    L = [f"# Call List, {a.date} ({a.markets})", "",
         f"Source: Keenan's sheet snapshot {snaps[-1][6:] if snaps else '?'}; HubSpot and Elementix checked {a.date}; rules {rules['version']}.", "",
         "## Blocked / flagged", ""] + [f"- {o}" for o in open_items] + ["",
         "## Callbacks due", ""] + cb_md + ["",
         "## Counts", "",
         f"- Ranked rows: {len(ranked)} ({'no cap' if cap >= 10**6 else 'cap ' + str(cap)}" + (f" + {len(top)} known builders on top" if top else "") + f"); Next up: {len(nextup)}; Needs a person: {len(needs)}; Clean-up list: {len(cleanup)}; Unverified stage: {len(unverified)}; Stale filing: {len(stale)}.",
         "- By tier (ranked + next up): " + ", ".join(f"tier {t} {tier_label.get(t, t)}: {n}" for t, n in sorted(tiers.items())) + ".",
         "- Flags: " + (", ".join(f"{k}: {v}" for k, v in flagc.most_common()) or "none") + ".",
         "- Dropped by the script: " + ", ".join(f"{k}: {v}" for k, v in script_drops.most_common()) + " (project rows; excluded-builder drops: 0, their projects are not on the sheet).",
         "- Dropped by the judgment calls: " + (", ".join(f"{k}: {v}" for k, v in agent_drops.most_common()) or "none") + ".",
         "", "## Ranked", "", md_table([c for c in cols if c != "projects"], ranked), "",
         "## Builder project view (every qualifying project of each ranked builder; lead first)", "",
         "\n".join(f"**{r['rank']}. {r['builder']}** ({r['market']}; {r['projects in play']} projects in play, {r['lots in play']} lots)\n\n"
                   + md_table(["project", "type", "stage", "days since filed", "lots", "homes_permitted", "site_code", "entered_stage_on"],
                              [{"project": c["project"].strip(), "type": {"Project (subdivided)": "plat recorded", "Project (plan filed)": "plan filed"}.get(c["type"].strip(), "builder land"),
                                "stage": c["stage"].strip(), "days since filed": ((dt.date.fromisoformat(a.date) - dt.date.fromisoformat(c["entered_date_iso"])).days if c["entered_date_iso"] else "undated"),
                                "lots": c["lots_n"], "homes_permitted": c["homes_permitted"] or "not on record", "site_code": c["site_code"], "entered_stage_on": c["entered_date_iso"] or "not on record"}
                               for c in r["_projects_rows"]]) + "\n" for r in ranked), "",
         "## Next up", "", md_table([c for c in cols if c != "projects"], nextup) if nextup else "none", "",
         "## Needs a person", "", md_table(["builder","metro","project","site_code","entered_stage_on","lots","HubSpot stage","needs a person"], needs) if needs else "none", "",
         "## Clean-up list (ranked rows whose records need fixing; intel, not a hold)", "", md_table(["builder","metro","project","filed","what to clean up"], cleanup) if cleanup else "none", "",
         "## Unverified stage (bottom; no dated record)", "", md_table(cols, unverified) if unverified else "none", "",
         "## Stale filing (bottom; filed before the recency window)", "", md_table(cols, stale) if stale else "none", "",
         "## Dropped by the judgment calls", "", md_table(["builder","metro","project","site_code","drop_reason","HubSpot stage","flag"], dropped) if dropped else "none", "",
         "## Check: three random rows", ""] + [f"{i+1}. {c}" for i, c in enumerate(checks)] + [""]
    with open(os.path.join(outd, "call-list.md"), "w", encoding="utf-8") as f: f.write("\n".join(L))
    with open(os.path.join(outd, "call-list.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["tier", "key", "metro", "hubspot_company_id", "section", "loan_screened", "call_window", "judgment detail", "other_projects", "date_rank", "qualifying_plats_n",
                                                   "callback_due", "p_financed_basis", "recency", "stage_need", "unfinanced", "relationship", "lots_in_play", "substage", "stage key", "started_share"] + ([new_col] if new_col else []), extrasaction="ignore"); w.writeheader()
        for sec, rows in (("ranked", ranked), ("next up", nextup), ("needs a person", needs), ("unverified stage", unverified), ("stale filing", stale)):
            for r in rows: r["section"] = sec; w.writerow(r)
    with open(os.path.join(outd, "decisions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["key","builder","call","decision","confidence","detail","source"]); w.writeheader(); w.writerows(decisions)

    if not a.no_cache_update:
        cp = os.path.join(ROOT, "data", "decisions-cache.json")
        cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        for b, h in hub.items():
            if float(h["confidence"]) >= minc: cache.setdefault(b, {})["hubspot"] = {k: h[k] for k in h if k not in ("key", "tier")} | {"date": a.date}
        for k, l in loan.items():
            if float(l["confidence"]) >= minc and l["decision"] in ("keep", "drop"): cache.setdefault(k, {})["loan"] = dict(l) | {"date": a.date}
        json.dump(cache, open(cp, "w", encoding="utf-8"), indent=1)
    print(f"ranked {len(ranked)} (known builders on top: {len(top)}) / next up {len(nextup)} / needs a person {len(needs)} / clean-up {len(cleanup)} / unverified {len(unverified)} / stale {len(stale)} / dropped by judgment {len(dropped)}")
    print(f"wrote {os.path.relpath(outd, ROOT)}/call-list.md, call-list.csv, decisions.csv")

if __name__ == "__main__":
    main()
