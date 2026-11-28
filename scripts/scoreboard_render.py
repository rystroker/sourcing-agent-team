#!/usr/bin/env python3 -I
"""Scoreboard step 3: runs/<date>/scoreboard-data.json -> runs/<date>/scoreboard.md.

Usage:  python3 -I scripts/scoreboard_render.py --date 2026-11-27 [--force]
Never overwrites an existing scoreboard.md unless --force (an earlier day's file is never touched:
only the file for --date is ever written). Stdlib only. Pure formatting: every number comes from the JSON.
Hand-written parts (Blocked / flagged note, flags, the check) live in data["notes"] and are rendered as given.
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scoreboard_build import TARGETS
NL = "\n"


def nl(v, who=None, suffix=""):
    """None -> 'not logged (<who>)'; never a guess."""
    if v is None:
        return f"not logged ({who})" if who else "not logged"
    return f"{v}{suffix}"


def delta(cur, prev):
    if cur is None or prev is None:
        return ""
    d = cur - prev
    return f" ({'+' if d >= 0 else ''}{d})"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return NL.join(out)


def first(n):
    return n.split()[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--force", action="store_true", help="overwrite today's scoreboard.md (re-render)")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    with open(os.path.join(run, "scoreboard-data.json"), encoding="utf-8") as f:
        D = json.load(f)
    prev = None
    if D.get("previous_run"):
        pp = os.path.join(ROOT, "runs", D["previous_run"], "scoreboard-data.json")
        if os.path.exists(pp):
            with open(pp, encoding="utf-8") as f:
                prev = json.load(f)
    out_path = os.path.join(run, "scoreboard.md")
    if os.path.exists(out_path) and not a.force:
        sys.exit(f"{out_path} exists; pass --force to re-render today's file (earlier days are never touched)")

    reps = D["reps"]
    order = [t for t in ("mike", "ben") if t in reps]
    T = D["targets"]["text"]
    TG = TARGETS   # cadence numbers come from scoreboard_build.TARGETS (Ryan 2026-11-28, Option A), not from older data files
    notes = D.get("notes", {})
    L = []
    prevtxt = D["previous_run"] or "none, first run"
    L.append(f"# Sourcing Scoreboard — {D['run_date']}            (previous: {prevtxt})")
    L.append("")
    # ---------------- Blocked / flagged
    L.append("## Blocked / flagged")
    if notes.get("blocked"):
        L.append(notes["blocked"])
    else:
        L.append("(no hand-written note yet)")
    L.append("")
    L.append("**Data gaps found by the pull (generated):**")
    for g in D["gaps"] or ["none"]:
        L.append(f"- {g}")
    L.append("")

    # ---------------- Headline
    H = D["headline"]
    ph = prev["headline"] if prev else None
    L.append("## Headline")
    L.append(f"Projects delivered to the Capital Team this month:  **{nl(H['capital_review_this_month'])}**{delta(H['capital_review_this_month'], ph and ph['capital_review_this_month'])}  | target: not approved (Ryan has not set a monthly figure) | last month: {nl(H['capital_review_last_month'])}")
    L.append("  (entered \"Capital Review\", Builder Deal Pipeline `791216433`; queries D1, D3)")
    for d in H["deals_this_month"]:
        L.append(f"  - {d['deal']}: owner {d['owner']}, entered Capital Review {d['entered']}, now **{d['stage']}**")
    if H["deals_dated_first_of_month"]:
        L.append(f"  - {len(H['deals_dated_first_of_month'])} of these are dated the 1st of the month and are now Lost/Dead or HOLD: {', '.join(H['deals_dated_first_of_month'])}. Shown as HubSpot has them.")
    if H.get("deals_loi_this_month") is None:
        L.append("  **Deals** (records entering LOI Issued, terms issued by a capital partner): not logged (queries D7, D8 not pulled).")
    else:
        byrep = H.get("deals_loi_by_rep_this_month") or {}
        L.append(f"  **Deals** (records entering LOI Issued this month, `hs_v2_date_entered_1158225589`; terms issued by a capital partner): **{H['deals_loi_this_month']}** "
                 f"| by rep: " + (", ".join(f"{'other owners' if k == 'other owners' else first(k)} {v}" for k, v in byrep.items()) if byrep else "not logged") +
                 f" | last month: {nl(H['deals_loi_last_month'])} (queries D7, D8)")
        for d in H.get("deals_loi_this_month_rows") or []:
            L.append(f"    - {d['deal']}: owner {d['owner']}, entered LOI Issued {d['entered']}, now {d['stage']}")
    L.append(f"  Capital Review by month (D1): " + ", ".join(f"{m}: {n}" for m, n in sorted(H["capital_review_by_month"].items())))
    L.append("")

    # ---------------- Engaged -> Project submissions
    E = D["engaged_to_submissions"]
    L.append("## Engaged → Project submissions")
    L.append(f"Engaged builders that became Project submissions this month: **{E['from_builders_ever_engaged']} of {E['engaged_now_total']} Engaged**  "
             f"(Project submissions this month: {E['submissions_total']} Projects, {E['from_builders_ever_engaged']} from a builder that had entered Engaged at some point; "
             f"{E['engaged_now_total']} = companies at lifecycle Engaged right now, all owners; queries D4, G1)")
    for d in E["submissions_this_month_deals"]:
        L.append(f"  - {d['deal']}: owner {d['owner']}, submitted {d['entered']}, now {d['stage']}; "
                 + ("builder entered Engaged " + ", ".join(sorted(set(d['company_engaged_dates']))) if d["ever_engaged"] else "builder never entered Engaged (HubSpot has no Engaged date)"))
    L.append("  Engaged right now by owner: " + ", ".join(f"{k} {v}" for k, v in sorted(E["engaged_now_by_owner"].items(), key=lambda kv: -kv[1])))
    L.append("")

    # ---------------- New builders per rep
    L.append("## New builders per rep (replied or met)             vs volume target")
    rows = []
    for t in order:
        r = reps[t]; p = r["periods"]; pp = prev["reps"][t]["periods"] if prev and t in prev["reps"] else None
        who = first(r["name"])
        rows.append([r["name"],
                     nl(p["yesterday"]["new_builders"], who), nl(p["week_to_date"]["new_builders"], who) + delta(p["week_to_date"]["new_builders"], pp and pp["week_to_date"]["new_builders"]),
                     nl(p["month_to_date"]["new_builders"], who) + delta(p["month_to_date"]["new_builders"], pp and pp["month_to_date"]["new_builders"]),
                     "not approved*", "not approved*",
                     nl(p["month_to_date"]["replies"], who), nl(p["month_to_date"]["engaged_entered"], who), nl(p["month_to_date"]["submissions"], who)])
    L.append(table(["Rep", "yesterday", "this week", "this month", "target/day", "target/month", "replies (MTD)", "Engaged (MTD)", "Project submissions (MTD)"], rows))
    L.append("")
    L.append(f"\\* {T}.")
    tp = D["targets"].get("project_submissions_month_per_rep")
    if tp:
        L.append("Project submissions target: " + str(tp) + " a month per rep (approved by Ryan 2026-11-28, `CLAUDE.md` Open items). Month to date: " +
                 ", ".join(f"{reps[t]['name']} {nl(reps[t]['periods']['month_to_date']['submissions'], first(reps[t]['name']))}" for t in order) +
                 ". Hand size and the daily cap are the Strategist's, not targets the Scoreboard scores against.")
    L.append("New builders = companies whose first logged outbound touch (call or sent email, rep's whole history) falls in the period (B1 to B5). "
             "Replies = incoming emails on sourcing-flagged companies + connected calls + logged meetings (E2, C2, M1). "
             "Engaged = companies entering lifecycle Engaged, by company owner (G2d). Project submissions = Builder Deal Pipeline records entering New Submission, by owner (D4). "
             "Yesterday = " + D["periods"]["yesterday"][0] + (f" ({D['holiday_yesterday']}, US holiday)" if D["holiday_yesterday"] else "") + ".")
    L.append("")

    # ---------------- Cadence
    L.append("## Cadence")
    L.append(f"Touches per builder vs cadence (approved by Ryan 2026-11-28, Option A: {TG['cadence_touches']} touches in {TG['cadence_business_days']} business days, at least {TG['cadence_calls']} calls, each tied to the builder's own filing; then stop, re-queue after 14 quiet days). "
             f"Window: {D['cadence_window_start']} to {D['run_date']} (queries K1, K2).")
    fell = []
    for t in order:
        r = reps[t]; cs = r["cadence_summary"]; who = first(r["name"])
        if cs is None:
            L.append(f"- **{r['name']}**: cadence not logged ({who}): K1/K2 pull incomplete.")
            continue
        L.append(f"- **{r['name']}**: {cs['builders_touched']} builders touched in the window; {cs['meets']} meet {TG['cadence_touches']} touches + {TG['cadence_calls']} calls; "
                 f"{cs['calls_short']} have {TG['cadence_touches']}+ touches but fewer than {TG['cadence_calls']} calls; {cs['touches_short']} have fewer than {TG['cadence_touches']} touches; "
                 f"**{cs['with_zero_calls']} have no logged call at all** (last call logged by {who}: {nl(r['last_call_logged'], who)}).")
        fell += [f"{x['builder']} ({r['name']})" for x in r["cadence_rows"] if x.get("fell_behind_yesterday")]
    L.append("")
    crow = []
    for t in order:
        r = reps[t]
        shown = [x for x in r["cadence_rows"] if x["new_builder_in_window"]][:8]
        for x in shown:
            crow.append([x["builder"], r["name"], x["touches"], x["calls"], nl(x["last_touch"]), x["next_touch_due"], x["status"] + f" (window closes {x['window_closes']})"])
    L.append("New builders in the window, worst first (up to 8 per rep; every builder is in scoreboard-data.json):")
    L.append(table(["Builder", "rep", "touches in window", "calls", "last touch", "next touch due", "status"], crow) if crow else "(no new builder first touched inside the cadence window)")
    L.append(f"Fell behind yesterday: " + (", ".join(fell) if fell else f"none whose {TG['cadence_business_days']}-business-day window closed yesterday (the earliest new-builder window in this pull closes later)"))
    L.append("")
    L.append("**Callbacks** (a callback is a next touch due, not a rank change; CB1; made = a logged call or email by the rep on the company on or after the callback date; "
             "missed = callback date passed by 2+ business days with no logged touch since; window = callbacks dated from the cadence window start to the end of this week):")
    for t in order:
        r = reps[t]; who = first(r["name"]); cb = r.get("callbacks")
        if cb is None:
            L.append(f"- **{r['name']}**: Callbacks: not on record (property not created yet, or CB1 not pulled) ({who}).")
            continue
        miss = ", ".join(f"{m['builder']} ({m['callback_date']})" for m in cb["missed_rows"]) if cb["missed_rows"] is not None else ""
        L.append(f"- **{r['name']}**: {cb['due_this_week']} due this week ({cb['due_this_week_made']} made so far); window: made {nl(cb['made'], who)}, missed {nl(cb['missed'], who)}"
                 + (f" ({miss})" if miss else "") + ("" if cb["touches_complete"] else "; made/missed not logged: K1/K2 pull incomplete") + ".")
    L.append("")
    st = D.get("split_test")
    L.append("**Split test: cadence loop vs control** (approved by Ryan 2026-11-28, dashboard row B2; queries ARM-E, ARM-C, ARM-R, ARM-M, ARM-D)")
    if not st:
        L.append("No arm is scored yet: no builder has been allocated to the test (no `cadence-arms.csv` with an approved deal; allocation needs the owned-accounts cleanup, the loop size, and the Strategist's approval via Ryan).")
    else:
        A = st["arms"]
        L.append(f"Loop arm = {st['loop_terms']}. Control arm = what the rep would have done, logged the same way. Arms read from `cadence-arms.csv` (first assigned {st['first_assigned']}); "
                 f"{st['builders_matched']} builders matched to HubSpot, {st['unmatched_rows']} row(s) not in HubSpot and left out"
                 + (f"; `cadence_arm` property used for {st['cadence_arm_property_rows_used']}" if st["cadence_arm_property_rows_used"] else "") + ".")
        if st["pulls_missing"] or st["pulls_incomplete"]:
            L.append("Pulls missing or incomplete: " + ", ".join(st["pulls_missing"] + st["pulls_incomplete"]) + ". Counts for those columns are shown as not logged.")
        miss = set(st["pulls_missing"]) | set(st["pulls_incomplete"])
        rows = []
        for name, key in (("Loop", "loop"), ("Control", "control")):
            a = A[key]
            nl_ = lambda v, *keys: "not logged" if any(k in miss for k in keys) else v
            rows.append([name, a["builders"], nl_(a["touches"], "emails", "calls"), nl_(a["calls_logged"], "calls"),
                         nl_(a["replied"], "replies"), nl_(a["met"], "meetings"), nl_(a["replied_or_met"], "replies", "meetings"),
                         nl_(a["submitted"], "submissions")])
        L.append(table(["Arm", "builders", "touches", "logged calls", "replied", "met", "replied or met", "Project submissions"], rows))
        lo = A["loop"]
        if lo["builders"]:
            L.append(f"Loop adherence: {lo['loop_complete']} of {lo['builders']} loop builders have had {TG['cadence_touches']} touches including {TG['cadence_calls']} logged calls inside {TG['cadence_business_days']} business days; "
                     f"{lo['window_open']} of them are still inside their {TG['cadence_business_days']} business days.")
        ce = st["call_exit"]
        if ce:
            L.append(f"Call exit condition (logged calls connect below 1 in 20): loop calls spoken {lo['calls_spoken']} of {ce['calls_logged']} logged = {ce['connect_rate']*100:.1f}%"
                     + (" **below 1 in 20: the call floor ({TG['cadence_calls']} calls) is due for review**" if ce["below_exit"] else ", above the exit line") + ".")
        else:
            L.append(f"Call exit condition (logged calls connect below 1 in 20): too few logged calls to read ({lo['calls_logged']}; the flag needs {st['call_exit_rule'].split('at least ')[1].split(' ')[0]}).")
        cmpd = st["comparison"]
        if cmpd:
            L.append(f"Arm difference (replied or met): loop {cmpd['loop_replied_or_met']*100:.1f}% vs control {cmpd['control_replied_or_met']*100:.1f}%, "
                     f"{cmpd['difference_points']:+.1f} points, two-sided p {('< 0.001' if cmpd['p_value'] < 0.001 else '= %.3f' % cmpd['p_value'])}. Observed, not a forecast.")
        else:
            L.append(f"**Arm difference: {st['comparison_note']}.** Counts only; nothing is concluded from them.")
    L.append("")

    # ---------------- Activity logged
    L.append("## Activity logged")
    rows, flags = [], []
    for t in order:
        r = reps[t]; y = r["periods"]["yesterday"]; who = first(r["name"]); lw = r["last_working_day"]
        wk = r["periods"]["trailing_week"]
        flag = []
        if D["holiday_yesterday"]:
            flag.append(f"yesterday was a US holiday; last working day {lw['date']}: {lw['calls_outbound']} calls, {lw['emails_sent']} emails, {lw['meetings']} meetings")
        elif y["calls_outbound"] == 0:
            flag.append("0 calls logged on a working day")
        if r["periods"]["month_to_date"]["calls_outbound"] == 0 and r["periods"]["month_to_date"]["emails_sent"] > 0:
            flag.append(f"{r['periods']['month_to_date']['emails_sent']} emails but 0 calls logged this month; last call logged {nl(r['last_call_logged'], who)}")
        if r["periods"]["week_to_date"]["emails_bounced"]:
            flag.append(f"{r['periods']['week_to_date']['emails_bounced']} bounced email(s) this week (not counted as touches)")
        rows.append([r["name"], nl(y["calls_outbound"], who), nl(y["emails_sent"], who), nl(y["meetings"], who), "; ".join(flag) or "none"])
    L.append(table(["Rep", "calls yesterday", "emails yesterday", "meetings yesterday", "flag"], rows))
    L.append("")
    L.append("Unlogged-activity flags:")
    for t in order:
        r = reps[t]; who = r["name"]; x = D["cross_checks"][t]
        L.append(f"- {who}: outreach-attempted date set on {x['outreach_date_set_total']} companies, latest date **{nl(x['latest_outreach_attempted_date'], first(who))}** "
                 f"(property is not being kept current; X2, X3); {x['outreach_date_set_nothing_logged']} of them have no call, email or meeting logged on the company (X1).")
        L.append(f"- {who}: {x['engaged_no_outreach_date']} of {x['engaged_total_now']} Engaged builders have no outreach-attempted date, {x['engaged_no_engaged_date']} have no Engaged date, "
                 f"{x['engaged_nothing_logged']} have nothing logged at all (X4, X5, X6). Names: " + (", ".join(x["engaged_no_outreach_date_names"]) or "none"))
    for line in notes.get("flags", []):
        L.append(f"- {line}")
    L.append("")

    # ---------------- Weekly view
    L.append("## Weekly view")
    rows = []
    for t in order:
        r = reps[t]; who = first(r["name"]); w = r["periods"]
        rows.append([r["name"], nl(w["week_to_date"]["new_builders"], who), nl(w["trailing_week"]["new_builders"], who),
                     nl(w["week_to_date"]["replies"], who), nl(w["trailing_week"]["replies"], who),
                     nl(w["week_to_date"]["engaged_entered"], who), nl(w["trailing_week"]["engaged_entered"], who),
                     nl(w["week_to_date"]["submissions"], who), nl(w["trailing_week"]["submissions"], who)])
    L.append(table(["Rep", "new builders week to date", "trailing full week", "replies WTD", "trailing", "Engaged WTD", "trailing", "Project submissions WTD", "trailing"], rows))
    wtd, tw = D["periods"]["week_to_date"], D["periods"]["trailing_week"]
    L.append(f"(Monday to today: {wtd[0]} to {wtd[1]}; previous Monday to Sunday: {tw[0]} to {tw[1]}. Same definitions as above.)")
    L.append("")

    # ---------------- Not logged / data gaps
    L.append("## Not logged / data gaps")
    for t in order:
        r = reps[t]; who = first(r["name"])
        L.append(f"- Texts: not logged ({r['name']}); HubSpot has no text object. Calls carrying the Texted disposition this month: {nl(r['periods']['month_to_date']['calls_texted'], who)}.")
        L.append(f"- Calls: {r['name']} has no outbound call logged since {nl(r['last_call_logged'], who)}.")
        L.append(f"- Meeting outcome: not logged ({r['name']}); outcome is blank on every meeting row (values seen: {', '.join(r['meeting_outcomes_seen']) or 'none'}), so meetings are counted as logged, not as held.")
    L.append("- Capital Review: HubSpot shows 0 deals entering Capital Review in " + (", ".join(H["months_with_zero_capital_review"]) or "no month") + " (D1); whether that is true or an unlogged stage is for Gavin O'Hara's team to confirm.")
    L.append("- Engaged list contains non-builders (Google, BBE Law, Roofstock, Asteris Lending and others sit at lifecycle Engaged under the reps' ownership); the Engaged counts include them (X7).")
    for line in notes.get("gaps", []):
        L.append(f"- {line}")
    L.append("")

    # ---------------- Queries
    L.append("## Queries")
    L.append("Each ID is defined, with its SQL, in `reference/scoreboard-queries.md`; raw results are in `runs/" + D["run_date"] + "/scoreboard-raw/<ID>[_mike|_ben].tsv`; "
             "the first two lines of every raw file hold the exact SQL that ran and HubSpot's row footer.")
    qr = D.get("queries", {})
    for qid in sorted(qr):
        L.append(f"- **{qid}**: `{qr[qid]}`")
    L.append("")
    L.append("Number to query: Capital Review (D1, D3) · Project submissions (D2, D4, D5) · Deals, LOI Issued (D7, D8) · Engaged now (G1) · Engaged entered (G2, G2d) · emails sent (E1) · replies (E2, C2, M1) · "
             "calls (C1, C2, C3) · meetings (M1) · new builders (B1 to B5) · cadence (K1, K2) · callbacks (CB1) · cross-checks (X1 to X7).")
    L.append("")

    # ---------------- Check
    L.append("## Check")
    L.append(notes.get("check", "(not yet written)"))
    L.append("")

    # ---------------- Trailing 8 weeks
    L.append("## Trailing 8 weeks")
    L.append(f"Baseline for the Strategist. Same definitions, per rep per week (Monday to Sunday; last row is this week to date). Window starts {D['week_window_start']}.")
    for t in order:
        r = reps[t]; who = first(r["name"])
        rows = []
        for w in r["weeks"]:
            rows.append([w["week_start"] + (" (to date)" if w["partial"] else ""), w["emails_sent"], w["calls_outbound"], w["touches"], nl(w["new_builders"], who),
                         nl(w["replies"], who), w["meetings"], w["engaged_entered"], w["submissions"], w["capital_review"]])
        full = [w for w in r["weeks"] if not w["partial"]]
        avg = lambda k: round(sum((w[k] or 0) for w in full) / max(1, len(full)), 1)
        rows.append(["**8-week average**", avg("emails_sent"), avg("calls_outbound"), avg("touches"),
                     avg("new_builders") if all(w["new_builders"] is not None for w in full) else nl(None, who), avg("replies") if all(w["replies"] is not None for w in full) else nl(None, who),
                     avg("meetings"), avg("engaged_entered"), avg("submissions"), avg("capital_review")])
        L.append("")
        L.append(f"**{r['name']}**")
        L.append(table(["week of", "emails sent", "calls out", "touches", "new builders", "replies", "meetings", "Engaged", "Project submissions", "Capital Review"], rows))
        inc = r["incoming_emails_all_companies_by_week"]
        L.append(f"(Incoming emails on all companies, for scale, per week: " + ", ".join(f"{k[5:]}: {v}" for k, v in sorted(inc.items())) + " (E3); only those on sourcing-flagged companies count as replies.)")
    L.append("")
    L.append("Company-wide, builder pipeline: Capital Review by month " + ", ".join(f"{m}: {n}" for m, n in sorted(H["capital_review_by_month"].items())) +
             " (D1); Project submissions by month " + ", ".join(f"{m}: {n}" for m, n in sorted(H["submissions_by_month"].items())) + " (D2).")
    L.append("")
    L.append(f"_Generated {D['generated_at']} from scoreboard-data.json by scripts/scoreboard_render.py. {T}._")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(NL.join(L) + NL)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
