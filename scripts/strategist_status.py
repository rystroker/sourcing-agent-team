#!/usr/bin/env python3 -I
"""GTM Strategist: the deterministic blocks of priorities.md and dashboard.md. No model.

    python3 -I scripts/strategist_status.py --date 2026-11-27 [--section all|moved|overdue|next-touch|approvals|ranking-logic|closed-loop|blocked]

Prints markdown to stdout (the Strategist pastes it, then spends Fable only on the pass, the
dashboard reasoning and Ryan's note). Sections:
  blocked        every specialist's Blocked / flagged lines from runs/<date>/ plus the Jev doctor
  moved          what changed since the previous run folder (first run: the baseline)
  overdue        Scoreboard cadence rows past their window or flagged behind, per rep
  next-touch     next touch for every ranked Call List row under the recommended cadence
  approvals      status of every approved rules version in rules/CHANGELOG.md vs rules/prioritization.json
  ranking-logic  stage_need table and p_financed priors with their evidence lines, two-line framework summary
  closed-loop    the standing closed-loop section (fields not shipped -> "not available")
Stdlib only.
"""
import argparse, csv, datetime as dt, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scoreboard_build import TARGETS as TG


def load(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def rows(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def previous_run(date):
    runs = sorted(d for d in glob.glob(os.path.join(ROOT, "runs", "????-??-??")) if os.path.basename(d) < date)
    return runs[-1] if runs else None


def business_days_after(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def sec_blocked(date, run):
    out = ["### Blocked / flagged, every agent", ""]
    doc = load(os.path.join(run, "jev-doctor.json"))
    if not doc:
        out.append("- Jev doctor: **not run** (runs/<date>/jev-doctor.json missing); every typed decision dry-runs to a person.")
    else:
        out.append(f"- Jev doctor: ok={doc.get('ok')}, model {doc.get('model')}, checked {doc.get('checked_at')}; modes: " + ", ".join(f"{k} {v}" for k, v in (doc.get('modes') or {}).items()) + ".")
    for fn, who in (("call-list.md", "Builder Prioritization"), ("scoreboard.md", "Scoreboard"), ("contacts.md", "Skip Tracing"), ("briefs/README.md", "Outreach Prep")):
        p = os.path.join(run, fn)
        if not os.path.exists(p):
            out.append(f"- {who}: no output this run ({fn} missing)" + (" (on hold by Ryan's decision 2026-11-27)" if who == "Skip Tracing" else "") + ".")
            continue
        txt = open(p, encoding="utf-8").read()
        m = re.search(r"## Blocked / flagged\s*\n(.*?)(?:\n## |\Z)", txt, re.S)
        body = (m.group(1).strip() if m else "").splitlines()
        lines = [l.strip() for l in body if l.strip()]
        out.append(f"- {who} ({fn}): {len(lines)} line(s)")
        for l in lines[:8]:
            out.append("  - " + re.sub(r"\*\*", "", l).lstrip("-1234567890. ").strip()[:300])
    return out


def sec_moved(date, run):
    prev = previous_run(date)
    out = ["### What moved since the previous run", ""]
    if not prev:
        out.append(f"First run ({date}): there is no earlier `runs/` folder, so today's numbers are the baseline. The first delta is possible tomorrow.")
        sd = load(os.path.join(run, "scoreboard-data.json"))
        if sd:
            h = sd["headline"]
            out.append(f"Baseline (scoreboard-data.json): Capital Review this month {h['capital_review_this_month']} (last month {h['capital_review_last_month']}); submissions this month {h['submissions_this_month']} (last month {h['submissions_last_month']}); "
                       + "; ".join(f"{r['name']} month to date: {r['periods']['month_to_date']['touches']} touches, {r['periods']['month_to_date']['replies']} replies, {r['periods']['month_to_date']['new_builders']} new builders, {r['periods']['month_to_date']['submissions']} submissions" for r in sd['reps'].values()) + ".")
        cl = rows(os.path.join(run, "call-list.csv"))
        if cl:
            out.append(f"Call List baseline: {sum(1 for x in cl if x['section']=='ranked')} ranked, {sum(1 for x in cl if x['section']=='next up')} next up, {sum(1 for x in cl if x['section']=='unverified stage')} unverified stage, {sum(1 for x in cl if x['section']=='stale filing')} stale.")
        return out
    pd, td = load(os.path.join(prev, "scoreboard-data.json")), load(os.path.join(run, "scoreboard-data.json"))
    out.append(f"Previous run: {os.path.basename(prev)}.")
    if pd and td:
        for k, r in td["reps"].items():
            a, b = pd["reps"].get(k, {}).get("periods", {}).get("month_to_date", {}), r["periods"]["month_to_date"]
            out.append(f"- {r['name']}: " + ", ".join(f"{m} {a.get(m)} -> {b.get(m)}" for m in ("touches", "replies", "new_builders", "engaged_entered", "submissions", "capital_review")))
    pc, tc = {x["builder"] for x in rows(os.path.join(prev, "call-list.csv")) if x["section"] == "ranked"}, {x["builder"] for x in rows(os.path.join(run, "call-list.csv")) if x["section"] == "ranked"}
    out.append(f"- Call List: {len(tc - pc)} builders new to the ranked list ({', '.join(sorted(tc - pc)) or 'none'}); {len(pc - tc)} left it ({', '.join(sorted(pc - tc)) or 'none'}).")
    return out


def sec_overdue(date, run):
    sd = load(os.path.join(run, "scoreboard-data.json"))
    out = ["### Overdue (Scoreboard cadence table; recommended cadence, not approved)", ""]
    if not sd:
        return out + ["scoreboard-data.json missing."]
    today = dt.date.fromisoformat(date)
    late = []
    for r in sd["reps"].values():
        for c in r.get("cadence_rows", []):
            closes = c.get("window_closes")
            days_late = (today - dt.date.fromisoformat(closes)).days if closes else None
            if c.get("fell_behind_yesterday") or (days_late is not None and days_late >= 2 and c.get("status") != "meets"):
                late.append((r["name"], c["builder"], c["touches"], c["calls"], c["last_touch"], closes, days_late))
    out.append(f"Window {sd['cadence_window_start']} to {date}; " + "; ".join(f"{r['name']}: {r['cadence_summary']['builders_touched']} builders touched, {r['cadence_summary']['meets']} meet {TG['cadence_touches']} touches + {TG['cadence_calls']} calls, {r['cadence_summary']['with_zero_calls']} with no logged call" for r in sd["reps"].values()) + ".")
    if not late:
        out.append(f"Two or more days late: **none** by the Scoreboard's test (no builder's {TG['cadence_business_days']}-business-day window has closed yet; the earliest closes " + min((c.get("window_closes") or "9999") for r in sd["reps"].values() for c in r.get("cadence_rows", [])) + ").")
    else:
        out += ["", "| Rep | Builder | touches | calls | last touch | window closed | days late |", "|---|---|---|---|---|---|---|"]
        out += [f"| {a} | {b} | {t} | {c} | {lt} | {w} | {d} |" for a, b, t, c, lt, w, d in late]
    due_now = [(r["name"], c["builder"], c["last_touch"]) for r in sd["reps"].values() for c in r.get("cadence_rows", []) if str(c.get("next_touch_due", "")).startswith("now")]
    out.append(f"Due now (touches short, inside the window): {len(due_now)} builders (" + "; ".join(f"{n}: {sum(1 for x in due_now if x[0]==n)}" for n in {x[0] for x in due_now}) + "). Names in scoreboard.md, Cadence.")
    return out


def sec_next_touch(date, run):
    cl = [x for x in rows(os.path.join(run, "call-list.csv")) if x["section"] == "ranked"]
    today = dt.date.fromisoformat(date)
    out = ["### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)", "",
           "| # | Builder | Rep today | Last logged touch | Touch due | Note |", "|---|---|---|---|---|---|"]
    for x in cl:
        lt = re.search(r"last touch (\d{4}-\d{2}-\d{2})", x["next-touch date"])
        owner = x["owner"] or "unassigned"
        if lt:
            d = dt.date.fromisoformat(lt.group(1)); close = business_days_after(d, TG['cadence_business_days'])
            if close >= today:
                due, note = f"today (next touch of {TG['cadence_touches']}; window closes {close})", f"inside a {TG['cadence_business_days']}-business-day window"
            else:
                due, note = "today (touch 1 of a new loop)", f"last touch {d}, {(today - d).days} days ago; quiet > 14 days, re-queued"
        else:
            due, note = f"today (touch 1 of {TG['cadence_touches']})", "no touch logged" if "not logged" in x["next-touch date"] or "no touch" in x["next-touch date"] else x["next-touch date"]
        out.append(f"| {x['rank']} | {x['builder']} | {owner} | {lt.group(1) if lt else 'none'} | {due} | {note} |")
    return out


def sec_approvals(date, run):
    rules = load(os.path.join(ROOT, "rules", "prioritization.json")) or {}
    ver = rules.get("version", "?")
    out = [f"### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version {ver})", "",
           "| Rules version | What | Approved | Implemented | Numbers moved since |", "|---|---|---|---|---|"]
    txt = open(os.path.join(ROOT, "rules", "CHANGELOG.md"), encoding="utf-8").read()
    for m in re.finditer(r"^- (\d{4}-\d{2}-\d{2}) — (.*?)(?=\n- \d{4}-\d{2}-\d{2} — |\Z)", txt, re.S | re.M):
        d, body = m.group(1), " ".join(m.group(2).split())
        vm = re.search(r"v(\d{4}-\d{2}-\d{2}\.\d+)", body)
        v = vm.group(1) if vm else "(decisions.json)" if "decisions.json" in body else "?"
        approved = "yes" if re.search(r"approved by Ryan", body, re.I) else "seeded (spec)" if "seeded" in body else "relayed approval" if "Approved by Ryan in" in body else "see log"
        if re.search(r"Approved by Ryan in the", body):
            approved = "yes (relayed)"
        impl = "yes, in rules " + ver if (vm and vm.group(1) <= ver) else "yes (decisions.json)" if v == "(decisions.json)" else "no"
        what = body.split(". ", 1)[0]
        what = re.sub(r"^v\S+,? ?(approved by Ryan)?[^.]*?\.\s*", "", what) if False else what
        out.append(f"| {v} | {what[:160]} | {approved} ({d}) | {impl} | not measurable yet: first run {date}, no earlier run to compare; rep feedback rows: 0 |")
    return out


def sec_ranking_logic(date, run):
    rules = load(os.path.join(ROOT, "rules", "prioritization.json")) or {}
    ps, lm = rules.get("priority_score", {}), rules.get("loan_match_probability", {})
    out = [f"### Ranking logic in force (rules/prioritization.json {rules.get('version')})", "",
           "`rules/priority-framework.md` in two lines: a builder needs outside capital at two county filings, the plan (A&D money soon) and the plat (construction loan now, our product), so recency and stage need carry 0.65 of one urgency-first score (recency 0.40, stage_need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05). "
           "`p_financed` is the graded chance the lead project already has its loan, from the three-part Elementix screen; only a site-tied loan at or above 0.85 drops a row, and every other doubt is a flag plus a Clean-up line.", "",
           "**stage_need** (how soon the loan is needed; 1.0 = finished lots, construction loan now)", "",
           "| Stage key | Score | Evidence |", "|---|---|---|"]
    import rules_log as RL   # the prose behind the numbers lives in rules/prioritization-log.csv (step 3)
    why = RL.prose("priority_score", "stage_need_why")
    ev = {"plat": "loan 3-7 months after the plat; our product", "plan_bonding": "plat follows the bond by about 3 weeks",
          "plat_started": "financed at the same rate as untouched plats (21% vs 18%), a lender visible on some lots",
          "plan_sitework": "A&D money already placed, construction loan 8-12 months out", "plan_review": "least likely financed, loan 12-18 months out",
          "building": "Ryan: started homes don't likely flag capital needed (research had 0.4)", "plan": "generic plan score when the sub-stage is not on the sheet"}
    for k, v in ps.get("stage_need", {}).items():
        out.append(f"| {k} | {v} | {ev.get(k, '')} |")
    out += ["", f"Source line: {why[:600]}", "",
            "**p_financed priors** (probability the lead project already has its loan, before the age term and the screen evidence)", "",
            "| Stage key | Prior | Age weight (added over the horizon) | Horizon days |", "|---|---|---|---|"]
    for k, v in lm.get("prior", {}).items():
        out.append(f"| {k} | {v} | +{lm.get('age_weight', {}).get(k)} | {lm.get('age_horizon_days', {}).get(k)} |")
    out += ["", f"Other terms: site-tied loan {lm.get('site_tied_loan')} (drop at {lm.get('drop_at')}); not screened / entity not found {lm.get('not_screened')}; no site check {lm.get('no_site_check')}; unsure evidence {lm.get('unsure_evidence')}; ceiling without a site tie {lm.get('cap_without_site_tie')}; per-lot loans {lm.get('per_lot', {}).get('base')} + {lm.get('per_lot', {}).get('per_coverage')} x share of lots financed; bank facility: no floor (flag only).",
            f"Evidence lines: {RL.prose('loan_match_probability', 'why')[:400]} Age horizon: {RL.prose('loan_match_probability', 'age_horizon_why')[:400]}", ""]
    rec = rules.get("recency", {})
    out.append(f"Recency window: {rec.get('max_months')} months on tiers {rec.get('applies_to_tiers')}; older filings go to the bottom flagged \"{rec.get('flag')}\" (Ryan 2026-11-27: stays until outreach on 12-to-24-month rows says otherwise).")
    return out


def sec_closed_loop(date, run):
    fb = rows(os.path.join(ROOT, "evals", "rep-feedback.csv"))
    out = ["### Closed loop (standing section; locked by Ryan 2026-11-27)", "",
           "The closed-loop capture is still to be built, in Avenue OS or HubSpot (`research/stage-timing/build-plan.md`): before the call the money picture, after the call one outcome tick (needed capital / had a lender / timing off / wrong person / dead) plus stage at first touch, filing date and a required lost reason. Agents build no interim columns.", "",
           "| Measure | Value | Source |", "|---|---|---|",
           "| Rows called this week, per rep | not available | closed-loop after-call fields, not shipped |",
           "| Rows with an outcome, per rep (closed-loop rate) | not available | same |",
           "| Days from call to outcome, per rep | not available | same |",
           "| Outcomes by stage (needed capital / had a lender / timing off / wrong person / dead) | not available | same |",
           f"| Rep feedback rows in evals/rep-feedback.csv (field shape only) | {len(fb)} | evals/rep-feedback.csv |",
           "| Score proposals learned from calls | none yet: no outcome has been captured | this section, once fields ship |"]
    return out


SECTIONS = {"blocked": sec_blocked, "moved": sec_moved, "overdue": sec_overdue, "next-touch": sec_next_touch,
            "approvals": sec_approvals, "ranking-logic": sec_ranking_logic, "closed-loop": sec_closed_loop}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--section", default="all", help="all or a comma list of: " + ", ".join(SECTIONS))
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    names = list(SECTIONS) if a.section == "all" else [s.strip() for s in a.section.split(",")]
    for n in names:
        print("\n".join(SECTIONS[n](a.date, run)))
        print()


if __name__ == "__main__":
    main()
