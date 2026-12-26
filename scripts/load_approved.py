#!/usr/bin/env python3 -I
"""The Radar loader: approved leads that clear the loan check go to Allocation (Ryan, 2026-12-07: "once they are approved
on the radar, kick them automatically to the loan check. Those that don't clear the loan check, keep them on the radar
tab, they don't pass to the allocation tab. build the loader with those rules").

Reads
  runs/<d>/radar-triage.json        Ryan's calls on the Radar (the private app's db collection "triage", saved by Claude)
  runs/<d>/lead-triage.json         the lead rows (scripts/lead_triage.py), newest on or before the date
  data/sheet-<snap>/raw/*-leads-*   Keenan's lead tabs, verbatim (contacts, milestone dates)
  runs/*/lead-loan-checks*.csv      loan check results (id, result, lender, checked_on, note), newest wins
Rules
  Approve + CLEAR                   -> loaded: a project row (site code NL-...) on the day's projects.csv, a "keep" row on
                                       decisions-loan.csv, contacts on new-leads-contacts.csv. It then ranks like any project.
  Approve + UNCLEAR, ENTITY MATCH, LOAN INTEL, NO ADDRESS or NO DATA -> loaded to the Pool, in its own board group (Ryan,
                                       2026-12-07, "A: 3 groups")
  Approve + LOAN IN PLACE           -> stays on the Radar with its result. Never loaded.
  A rule approval needs triage to pass first: a lead our checks hold is never rule-approved (Ryan, 2026-12-09, the 6 gates).
  Approve + no result yet           -> stays on the Radar, "loan check queued".
  Every check passed, HubSpot short -> "Needs HubSpot" on the Radar (D-035, Ryan 2026-12-15): a lead enters the Pool only when
                                       HubSpot holds its company, a contact and its Lead (hubspot_sync.readiness). Its Keenan
                                       contacts go to runs/<d>/hubspot-pending.csv so the release run can create them. A builder
                                       Ryan already released keeps its place (past the Pool) and its gap is flagged.
Writes runs/<d>/radar-loaded.json (one line per approved lead: where it is and why), which the Radar shows.
The only door for a lead onto the project list (Ryan, 2026-12-11: "leads should NOT make It to the call list without
first going through the signal radar door"). Idempotent: run it right after scripts/new_leads.py --emit every morning
(emit clears the NL- rows; this adds back the loaded ones).

    python3 -I scripts/load_approved.py --date 2026-12-07
Stdlib only."""
import argparse, csv, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import pii as PII  # noqa: E402  contact values: tokens in the repo, full copy private (2026-12-15)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import lead_triage as LT  # noqa: E402

LOAN_COLS = ["status_code", "key", "builder", "builder_entity", "state", "entity_id", "entity_name_matched", "match_method", "match_confidence",
             "entered_date_iso", "mortgages_since_count", "site_check_method", "site_check_result", "related_entities_checked",
             "related_mortgages_on_site", "bank_facilities", "mortgage_detail", "decision", "confidence", "reason", "source",
             "method", "loan_pattern", "lots_financed", "loan_pattern_note", "loan_kind", "still_open"]
CONTACT_COLS = ["builder", "site_code", "project", "contact_1_name", "contact_1_title", "contact_1_phones", "contact_1_emails",
                "contact_2_name", "contact_2_title", "contact_2_phones", "contact_2_emails", "builder_confidence", "builder_basis",
                "elementix_url"]
# state: one home, facts.state_of (rules loan_screen.state_by_county, then state_by_metro)


def newest(pattern, date):
    ps = [p for p in sorted(glob.glob(os.path.join(ROOT, pattern))) if p.split(os.sep)[-2] <= date]
    return ps[-1] if ps else ""


def loan_results(date):
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-loan-checks*.csv"))):
        if p.split(os.sep)[-2] <= date:
            for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
                out[r["id"]] = r
    # the Verify facts store also holds a loan result per lead (data/verify/facts.csv): a lead the rule cleared on those
    # facts is not re-queued for a check it already had
    fp = os.path.join(ROOT, "data", "verify", "facts.csv")
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp, newline="", encoding="utf-8")):
            res = (r.get("loan_result") or "").strip().upper()
            if r["id"] not in out and res and res != "NOT CHECKED" and (r.get("gathered_on") or "") <= date:
                out[r["id"]] = {"id": r["id"], "result": res, "lender": "", "checked_on": r.get("gathered_on", ""),
                                "note": f"Verify facts: {r.get('source', '')}"}
    return out


def site_code(lead):
    """The same site code scripts/new_leads.py gives a lead, so a lead on both tabs is one row."""
    return "NL-" + hashlib.md5((lead.get("county", "") + "|" + lead.get("project", "")).encode()).hexdigest()[:8].upper()


def site_known(t):
    """A street address or coordinates to test the site with (a plan-stage lead often has neither)."""
    a = (t.get("address") or "").strip()
    return bool(re.search(r"-?\d+\.\d+,\s*-?\d+\.\d+", a)) or (bool(a) and not a.lower().startswith("no "))


def status_code(result, res, t):
    """UNCLEAR, split by what blocks it (Ryan, 2026-12-07): ENTITY MATCH, NO ADDRESS or LOAN UNCLEAR. CLEAR and NO DATA keep
    their own codes. Every one of these loads to the Pool (Ryan, 2026-12-07, "A: 3 groups"); only LOAN IN PLACE stays."""
    if result == "CLEAR":
        return "CLEAR"
    if result == "NO DATA":
        return "NO DATA"   # the check found no records to read; its own code (rules intake.placement.unlock_loan_results)
    txt = ((res.get("lender") or "") + " " + (res.get("note") or "")).lower()
    if "cannot match builder entity" in txt or "match not confirmed" in txt or "entity not found" in txt:
        return "ENTITY MATCH"
    if "cannot rule out" in txt or "no property address" in txt or "no address in elementix" in txt:
        return "LOAN INTEL"   # county loans that can't be placed: no loan tied to this site
    if not site_known(t):
        return "NO ADDRESS"
    return "UNCLEAR"


def builder_name(b):
    """'Kinger Development Group (Kinger Homes)' -> 'Kinger Development Group'; legal suffixes off (the entity keeps them)."""
    b = re.sub(r"\s*\(.*?\)\s*", " ", b or "").strip()
    b = re.sub(r"[,\s]+\b(llc|l\.l\.c\.?|inc\.?|lp|ltd)\b\.?$", "", b, flags=re.I).strip()
    return b


def project_row(cols, lead, t, metro, ll):
    """One project row in Keenan's Projects & land shape. The call window follows Keenan's call_window (lead_triage.WINDOW):
    plat recorded -> platted lots dated by the plat; plat in review / plan approved -> plan approved, dated by the approval;
    plan filed -> plans in review, dated by the filing."""
    order = t["order"]
    d = LT.iso(lead.get("plat_recorded_on")) if order in (1, 5, 8) else ""
    if order == 2:   # plat in review: timed from the review date (facts.place, the plat-review path)
        d = LT.iso(lead.get("plat_review_on")) or LT.iso(lead.get("signal_date"))
    if order == 3:
        d = LT.iso(lead.get("plan_approved_on")) or LT.iso(lead.get("signal_date"))
    if order == 4:
        d = LT.iso(lead.get("plan_filed_on")) or LT.iso(lead.get("first_filed")) or LT.iso(lead.get("signal_date"))
    plat = order in (1, 5, 8)
    sub = "" if plat or order == 2 else ("Plans in review" if order == 4 else "Plan approved")
    rv = d if order == 2 else ""
    addr = (lead.get("site_address") or "").strip()
    row = {c: "" for c in cols}
    row.update({"type": "Project (subdivided)" if plat else "Project (plan filed)", "metro": metro, "county": lead.get("county", ""),
                "project": lead.get("project", ""), "builder": builder_name(lead.get("builder")), "builder_entity": lead.get("builder", ""),
                "stage": "Lots planned or platted, no homes started", "entered_stage_on": d,
                "plat_recorded_on": d if plat else "", "plat_review_on": rv,
                "plat_source": "Keenan's lead tab (plat_recorded_on)" if plat else "",
                "lots": str(t["lots"]) if t["lots"] != "" else "", "homes_permitted": "0", "homes_sold": "0", "site_code": site_code(lead),
                "address": "" if addr.lower().startswith("no ") else addr, "lat": ll[0], "lon": ll[1],
                "note": (f"lead stage: {sub}; " if sub else "") + f"approved on the Radar; loan check done; from Keenan's lead tab "
                        f"(lead {t['id']}): {lead.get('call_window') or lead.get('stage', '')}; source {lead.get('source', '')}"})
    return row


def merge_today(date, builders):
    """Rebuild candidates.csv and call-list.csv in a scratch folder with the loaded rows, then swap in only the rows of the
    loaded builders, so a mid-day load moves nothing else on today's board."""
    import shutil, subprocess, tempfile
    rd = os.path.join(ROOT, "runs", date)
    import team as T   # rules/team.json: market order
    markets = ",".join(T.MARKET_ORDER)
    with tempfile.TemporaryDirectory() as tmp:
        for f in glob.glob(os.path.join(rd, "*.csv")):
            shutil.copy(f, tmp)
        py = [sys.executable, "-I"]
        subprocess.run(py + [os.path.join(ROOT, "scripts", "prioritize.py"), "--date", date, "--markets", markets,
                             "--out", os.path.join(tmp, "candidates.csv")], check=True, capture_output=True)
        out = os.path.join(tmp, "out"); os.makedirs(out)
        subprocess.run(py + [os.path.join(ROOT, "scripts", "build_call_list.py"), "--date", date, "--markets", markets, "--run-dir", tmp,
                             "--out-dir", out, "--no-cache-update"], check=True, capture_output=True)
        for name, src in (("candidates.csv", os.path.join(tmp, "candidates.csv")), ("call-list.csv", os.path.join(out, "call-list.csv"))):
            dst = os.path.join(rd, name)
            raw_ = open(dst, newline="", encoding="utf-8").read()
            eol = "\r\n" if "\r\n" in raw_[:5000] else "\n"
            old = list(csv.reader(raw_.splitlines()))
            head, bi = old[0], old[0].index("builder")
            new = [r for r in csv.DictReader(open(src, newline="", encoding="utf-8")) if r["builder"] in builders]
            rows = [r for r in old[1:] if r[bi] not in builders] + [[r.get(c, "") for c in head] for r in new]
            with open(dst, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator=eol); w.writerow(head); w.writerows(rows)
            print(f"merged {len(new)} rows for {len(builders)} loaded builder(s) into runs/{date}/{name}")


def approved_calls(date):
    """(calls, lead-triage dict, lead-triage path): every lead approved on or before date, by Ryan on the Radar or by the
    Verify rule. One home of "approved" (this loader and scripts/unlock_queue.py; Ryan, 2026-12-14: the contact check runs
    only for leads approved to go to the Allocation Pool). A rule approval carries "at" = the verdict file's date."""
    tp = newest("runs/*/radar-triage.json", date)
    lp = newest("runs/*/lead-triage.json", date)
    if not (tp and lp):
        raise SystemExit("no radar-triage.json or lead-triage.json on or before this date: nothing to load")
    calls = {d["id"]: d for d in json.load(open(tp, encoding="utf-8"))["docs"]}
    # Data Engineer, 2026-12-23: a saved triage doc can carry its document key (make_gtm_app did(): every character outside
    # [A-Za-z0-9_.~:@+-] becomes "_", cut at 200) instead of the lead id ("cl:S-13015-00006_KM_Homes" for
    # "cl:S-13015-00006|KM Homes"), so Ryan's clicks missed their leads. Map a key back to the gate id it stands for.
    gp_ = newest("runs/*/gates.json", date)
    if gp_:
        slug = lambda i: re.sub(r"[^A-Za-z0-9_.~:@+-]", "_", i)[:200]
        back = {slug(g["id"]): g["id"] for g in json.load(open(gp_, encoding="utf-8")).get("rows", []) if slug(g["id"]) != g["id"]}
        for k in [k for k in calls if k in back and back[k] not in calls]:
            calls[back[k]] = {**calls.pop(k), "id": back[k]}
    # Ryan, 2026-12-09 ("A. Rule decides, you review exceptions"): a lead the Verify rule passes is approved by the rule
    # (rules intake.verify.auto_decide.approve). Ryan's own call on the Radar always wins: Hold or Not a fit undoes it.
    vps = []
    lt = json.load(open(lp, encoding="utf-8"))
    held_by_checks = {r["id"] for r in lt["rows"] if r.get("suggest") == "Hold"}
    if LT.P["intake"]["verify"].get("auto_decide", {}).get("approve"):
        vps = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "verify", "verdicts.csv"))) if p_.split(os.sep)[-3] <= date]
        first = {}   # a rule approval keeps the date the rule FIRST approved it (stable "at"; web gate_from, oldest-first order)
        for p_ in vps:
            for v in csv.DictReader(open(p_, encoding="utf-8")):
                if v.get("rule") == "Approve":
                    first.setdefault(v["id"], p_.split(os.sep)[-3])
        for v in (csv.DictReader(open(vps[-1], encoding="utf-8")) if vps else []):
            # the rule approves only what our own checks let through (Ryan, 2026-12-09: the 6 gates; unknown is a fail):
            # a lead triage holds (held name, no builder, already building, past window ...) is never rule-approved
            if v.get("rule") == "Approve" and v["id"] not in calls and v["id"] not in held_by_checks:
                calls[v["id"]] = {"id": v["id"], "decision": "Approve", "builder": v.get("builder", ""), "by": "rule",
                                  "at": first.get(v["id"], vps[-1].split(os.sep)[-3])}
    # Ryan, 2026-12-23 (Job 1: "all leads that pass through the gates end up in the Allocation pool"; "a process that the
    # sales manager never has to fix"; "These are fixes that can happen immediately"): with fixes.auto_pool on, a lead the
    # gate engine puts at "your approval" (every gate passed) is approved by the rule, once, for good: the approval is kept
    # in data/registry/auto-approvals.csv (append-only; scripts/auto_release.py) so it does not flip off when the next gate
    # run moves the lead past "your approval" (Systems Engineer review, 2026-12-23). Ryan's own Hold or Not a fit wins.
    if (LT.P.get("fixes", {}).get("auto_pool") or {}).get("on"):
        import auto_release as AR
        gp = newest("runs/*/gates.json", date)
        seen = [g for g in (json.load(open(gp, encoding="utf-8")).get("rows", []) if gp else []) if g.get("step") == "your approval"]
        AR.record([(g["id"], g.get("builder", ""), gp.split(os.sep)[-2]) for g in seen])
        for a_ in AR.ledger().values():
            if a_["approved_on"] <= date and a_["id"] not in calls and a_["id"] not in held_by_checks:
                calls[a_["id"]] = {"id": a_["id"], "decision": "Approve", "builder": a_["builder"], "by": "rule:auto_pool",
                                   "at": a_["approved_on"]}
    rows = {r["id"]: r for r in lt["rows"]}
    # gate 3 (Ryan, 2026-12-10, "a"): a parcel found owned by someone else after Ryan approved the lead withdraws that
    # approval; an approval made after the parcel was read stands (Ryan saw the evidence)
    for i, c in list(calls.items()):
        r_ = rows.get(i) or {}
        if c.get("decision") == "Approve" and c.get("by") != "rule" and r_.get("parcel_checked_on") \
                and r_["parcel_checked_on"] > (c.get("at") or "")[:10]:
            del calls[i]
    return calls, lt, lp


def todo(date, ids=None):
    """The release run's work list, in order (Ryan, 2026-12-14: web presence, then the loan check, then the paid contact):
    [{id, builder, step, why}] for approved leads (or only `ids`, a release doc's), never placed in Allocation:
       web   gated approval (intake.web_presence.gate_from) whose web gate is "wait": look it up (scripts/web_lookup.py)
       loan  web gate passes (or not gated), no loan result yet, and a street address or coordinates
    The paid contact step comes after the load: scripts/unlock_queue.py (approved, web passed, loan CLEAR or NO ADDRESS)."""
    calls, lt, _ = approved_calls(date)
    rows = {r["id"]: r for r in lt["rows"]}
    loans = loan_results(date)
    flags = LT.F.builder_flags(date)
    out = []
    for i, c in sorted(calls.items(), key=lambda kv: kv[1].get("at") or ""):
        t = rows.get(i)
        if c.get("decision") != "Approve" or not t or t.get("placed") == "Allocation" or (ids and i not in ids):
            continue
        st = LT.F.web_gate(t.get("builder", ""), t.get("hubspot_id") or None, date, override=c.get("override") == "web")[0] \
            if LT.F.web_gated(c.get("at")) else "pass"
        if st in ("wait", "hold") and LT.F.bkey(t.get("builder", "")) in flags:
            st = "pass"   # the flagged pass (D-101) already let this builder through the homebuilder gate; same as the load
        if st == "wait":
            out.append({"id": i, "builder": t.get("builder", ""), "step": "web", "why": "web presence not checked yet"})
        elif st == "pass" and not (loans.get(i) or {}).get("result") and site_known(t):
            out.append({"id": i, "builder": t.get("builder", ""), "step": "loan", "why": "web presence passed; no loan result yet"})
        elif st == "pass" and loan_age_due(loans.get(i) or {}, date):
            out.append({"id": i, "builder": t.get("builder", ""), "step": "loan",
                        "why": f"loan check dated {loans[i].get('checked_on')}: re-check before the release (rules loan_screen.refresh)"})
    return out


def loan_age_due(res, date):
    """True when a lead's stored loan result is older than the refresh rule allows (rules loan_screen.refresh: UNCLEAR every
    unsure_recheck_days, any other result every clear_recheck_days). 2026-12-22: six leads released on 8-13 day old checks
    were overdue the moment they reached the board; one had a loan on its site the old check missed."""
    import datetime as _dt
    rf = (LT.F.RULES.get("loan_screen", {}).get("refresh") or {}).get("value") or {}
    try:
        age = (_dt.date.fromisoformat(date) - _dt.date.fromisoformat((res.get("checked_on") or "")[:10])).days
    except ValueError:
        return False   # no result or no date: the "no loan result yet" step owns it
    lim = rf.get("unsure_recheck_days") if (res.get("result") or "").upper() == "UNCLEAR" else rf.get("clear_recheck_days")
    return bool(res.get("result")) and lim is not None and age >= lim


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--snap", default="", help="the lead-tab snapshot (default: the one lead-triage.json names)")
    ap.add_argument("--merge", action="store_true", help="mid-day load: after today's run, rebuild candidates and the Call List in a "
                    "scratch folder and merge only the loaded builders' rows into today's files (the rest of the day's list stays as built)")
    ap.add_argument("--dry-run", action="store_true", help="say what would load; write nothing but radar-loaded.json")
    ap.add_argument("--todo", action="store_true", help="print the release run's work list (web, then loan) and write runs/<d>/release-todo.csv")
    ap.add_argument("--ids", default="", help="with --todo: only these lead ids (a release doc's), comma-separated")
    a = ap.parse_args()
    if a.todo:
        tl = todo(a.date, set(x for x in a.ids.split(",") if x) or None)
        p_ = os.path.join(ROOT, "runs", a.date, "release-todo.csv")
        os.makedirs(os.path.dirname(p_), exist_ok=True)
        with open(p_, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "builder", "step", "why"]); w.writeheader(); w.writerows(tl)
        print(f"{sum(x['step'] == 'web' for x in tl)} web lookups, {sum(x['step'] == 'loan' for x in tl)} loan checks to run; runs/{a.date}/release-todo.csv")
        for x in tl:
            print(f"  {x['step']:5} {x['builder'][:40]:40} {x['why']}")
        return 0
    rd = os.path.join(ROOT, "runs", a.date)
    calls, lt, lp = approved_calls(a.date)
    tp = newest("runs/*/radar-triage.json", a.date)
    vps = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "verify", "verdicts.csv"))) if p_.split(os.sep)[-3] <= a.date]
    rows = {r["id"]: r for r in lt["rows"]}
    held_by_checks = {r["id"] for r in lt["rows"] if r.get("suggest") == "Hold"}   # was only defined in approved_calls (NameError)
    # a lead Ryan approved whose builder is now worked (in a Rough, owner cleanup) is attached at intake, not triaged
    # (scripts/lead_triage.py); it still loads, so its project joins the builder's card (2026-12-09 regression fix)
    ap_ = os.path.join(os.path.dirname(lp), "lead-attached.json")
    attached = set()   # its builder is already worked (a Rough, owner cleanup): past the Pool, like a released builder
    if os.path.exists(ap_):
        for r in json.load(open(ap_, encoding="utf-8")).get("rows", []):
            attached.add(r["id"])
            if "order" in r:   # full rows only (files written from 2026-12-09 on)
                rows.setdefault(r["id"], r)
    snap = a.snap or lt["snap"]
    raw = {}
    for tab, kind in (("new", "new-leads"), ("held", "held-leads")):
        for l in LT.load(snap, kind):
            raw.setdefault(LT.lid(l, tab), l)
    loans = loan_results(a.date)

    pp = os.path.join(ROOT, "data", f"sheet-{a.date}", "projects.csv")
    proj = list(csv.DictReader(open(pp, newline="", encoding="utf-8")))
    cols = list(proj[0].keys())
    metro_of = {}
    for r in proj:
        metro_of.setdefault(r["county"], {}).setdefault(r["metro"], 0)
        metro_of[r["county"]][r["metro"]] += 1

    # Elementix contacts unlocked for leads (runs/<d>/lead-contacts-elementix.csv, by lead id), read before placing
    ex = {}
    for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv"))):
        if p_.split(os.sep)[-2] <= a.date:
            ex.update({x["id"]: x for x in csv.DictReader(open(p_, newline="", encoding="utf-8"))})
    has_contact = LT.F.has_contact   # one home: facts.has_contact
    # a paid lookup recorded "found" in the tracked ledger (data/registry/contact-lookups.csv) counts even where this machine
    # has no copy of the git-ignored contact file (2026-12-14: the cloud run dropped Cross Custom and Phil Stone, whose
    # contacts live in a file on Ryan's Mac); the contact itself reaches the rep only through HubSpot
    LED = LT.F.lookups(a.date)   # the tracked contact record (has_phone / has_good_email); facts.contact_state reads it

    def bad_contact(d):
        """Ryan, 2026-12-09: an Elementix contact whose emails are all flagged (risky, unknown, an employer address) is
        not a validated contact: bad contact info, filtered out until analysed. One definition: facts.usable_contact."""
        return has_contact(d) and not LT.F.usable_contact(d)
    # a contact already in HubSpot (newest board pull, by company id then builder name): one home, facts.in_hubspot
    in_hubspot = lambda t, c: bool(t) and (LT.F.in_hubspot(t, a.date) or LT.F.in_hubspot({"builder": c.get("builder")}, a.date))
    report, load = [], []
    gp_ = os.path.join(ROOT, "runs", a.date, "gates.json")
    ENGINE = {g["id"]: g for g in json.load(open(gp_, encoding="utf-8")).get("rows", [])} \
        if LT.P["intake"].get("gate_engine", {}).get("mode") == "live" and os.path.exists(gp_) else {}
    BFLAGS = LT.F.builder_flags(a.date)
    for i, c in sorted(calls.items()):
        if c.get("decision") != "Approve" or i.startswith(("cl:", "pl:")):
            continue   # cl:/pl: a Projects & land project approved on the Radar: already on the board; its Lead comes from hubspot_sync
        t, lead, res = rows.get(i), raw.get(i), loans.get(i, {})
        result = (res.get("result") or "").strip().upper()
        line = {"id": i, "builder": c.get("builder") or (t or {}).get("builder", ""), "project": c.get("project") or (t or {}).get("project", ""),
                "loan": result or "Not run", "lender": res.get("lender", ""), "checked_on": res.get("checked_on", "")}
        wg = LT.F.web_gate(t.get("builder", ""), t.get("hubspot_id") or None, a.date, override=c.get("override") == "web") \
            if t and LT.F.web_gated(c.get("at")) else ("pass", "", "")
        # Short-term flagged pass (Ryan, 2026-12-21): a lead the gate engine passed at the homebuilder gate with a flag
        # (facts.builder_flags, the one home) is not held again here for the same missing website
        if t and wg[0] in ("hold", "wait") and LT.F.bkey(t.get("builder", "")) in BFLAGS:
            wg = ("pass", "builder not confirmed: passed with a flag for the rep", "")
        line["web"] = wg[0]
        if not (t and lead):
            line.update(where="Radar", why="lead no longer on the lead upload: not loaded")
        elif wg[0] == "hold":
            # Ryan, 2026-12-14: "the web presence check should happen before the loan check": held here, no loan check, no
            # paid contact; Ryan releases it on the Radar after review (triage doc override "web")
            line.update(where="Radar", why=f"Needs review: web presence ({wg[1]}): no loan check until you release it")
        elif wg[0] == "wait":
            line.update(where="Radar", why="web presence not checked yet: looked up on the next release run, then the loan check")
        elif not result and not site_known(t):
            # Ryan, 2026-12-07: "when a loan check is requested, skip the check due to the fact there is no address, until
            # Keenan implements a way to match them" -- it goes to Allocation as NO ADDRESS, no Elementix check
            result = "NO ADDRESS"
            line.update(loan="NO ADDRESS", why="no address or coordinates: loan check skipped until a lead upload carries lat/long")
        elif not result:
            line.update(where="Radar", why="loan check queued")
        elif result in ("LOAN IN PLACE", "DROP"):
            line.update(where="Radar", why=f"loan check {result}: stays on the Radar" + (f" ({res['lender']})" if res.get("lender") else ""))
        else:
            result = status_code(result, res, t)
            line.update(loan=result)
        if line.get("where"):
            report.append(line)
            continue
        eg = ENGINE.get(i) or {}
        if eg.get("step", "").startswith("held"):
            # Ryan, 2026-12-16 ("run the rest of the pipeline through the Radar"): the gate engine is the one gating process
            # (rules gate_engine.mode live); a lead it holds is never loaded, whatever its approval
            k_ = eg["step"].split(": ", 1)[-1]
            line.update(where="Radar", why=f"held at {k_} (gate engine): " + str(((eg.get("gates") or {}).get(k_) or {}).get("why", "")) + ": not loaded")
            report.append(line)
            continue
        if t["lots"] == "" or (isinstance(t["lots"], int) and t["lots"] < LT.MIN_LOTS):
            line.update(where="Radar", why=f"loan check CLEAR, but {t['lots'] or 'no'} lots on record (buy box is {LT.MIN_LOTS}+): not loaded")
        elif not (cs_ := LT.F.contact_state({**t, **{k: lead.get(k) for k in ("phone", "email") if lead.get(k)}}, a.date, ex.get(i), LED))["email"] \
                and not in_hubspot(t, c) and not (cs_["phone"] and LT.P["intake"]["placement"].get("phone_only_ok")):
            # Ryan, 2026-12-25 ("get the 21 short leads into the pool"): with rules intake.placement.phone_only_ok a lead with
            # a phone and no deliverable email is not parked here; it goes on to the HubSpot gate and the Pool, flagged
            # PHONE ONLY (release_creates.contact_props writes the note on the contact)
            if cs_["phone"]:
                # Ryan, 2026-12-14: "add a 'Needs Email' to these groups and put them there" ("a - just make sure the rep knows
                # its only a phone #"): a phone, no deliverable email; HubSpot holds no contact without an email
                line.update(where="Needs email", why=f"approved, loan check {result}; phone only: no deliverable email on record "
                                                     f"(flagged or none); needs a good email before HubSpot can hold the contact")
            else:
                # Ryan, 2026-12-08: "if there is no contact identified, it should go back to the Signal Radar holding tank"
                line.update(where="Needs contact", why=f"approved, loan check {result}; no phone or email on the lead upload, in HubSpot or from the Elementix lookup")
        else:
            m = re.search(r"(-?\d+\.\d+),\s*(-?\d+\.\d+)", t.get("address") or "")
            metro = max(metro_of.get(t["county"], {t["metro"]: 1}).items(), key=lambda kv: kv[1])[0]
            row = project_row(cols, lead, t, metro, (m.group(1), m.group(2)) if m else ("", ""))
            line.update(where="Allocation", why=("approved by the Verify rule" if c.get("by") == "rule" else "approved") + " and loan check " + result, site_code=row["site_code"], builder_on_board=row["builder"])
            load.append((row, lead, t, dict(res, result=result)))
        report.append(line)

    # one builder, two names on Keenan's tab ("Kinger Development Group (Kinger Homes)" beside "Kinger Homes"): the name in
    # brackets wins when another loaded lead, or a builder already on the sheet, goes by it
    # one identity (scripts/registry.py): a loaded lead takes the name its builder already goes by on the sheet or another
    # loaded lead, found through the registry rather than by reading brackets
    known = {}
    for nm in [p_["builder"] for p_ in proj] + [r["builder"] for r, *_ in load]:   # plain name first, then the shortest
        k_ = LT.F.bkey(nm)
        if k_ not in known or ("(" in known[k_], len(known[k_])) > ("(" in nm, len(nm)):
            known[k_] = nm
    for r, lead, t, res in load:
        alt = known.get(LT.F.bkey(lead.get("builder") or r["builder"], t.get("hubspot_id") if t else None))
        if alt and alt.lower() != r["builder"].lower():
            r["builder"] = alt
    for line in report:
        x = next((r for r, lead, t, res in load if t["id"] == line["id"]), None)
        if x:
            line["builder_on_board"] = x["builder"]
    # the Pool's HubSpot gate (D-035): company + contact + Lead, read from the ledger, board pull and registry
    pending = []
    if (LT.F.RULES["intake"].get("hubspot_gate") or {}).get("on"):
        import hubspot_sync as HS, release_creates as RC
        lj = newest("runs/*/leads.json", a.date)
        bid = {l["id"]: l.get("builder_id", "") for l in (json.load(open(lj, encoding="utf-8")).get("leads", []) if lj else [])}
        rel = {RC.key_of(b) for b, p_ in RC.picks(a.date).items() if b and p_.get("released_at") and p_.get("pick") in ("Ben", "Mike")}
        by_id = {l["id"]: l for l in report}
        keep = []
        for r, lead, t, res in load:
            b_id = bid.get(t["id"]) or t.get("builder_id", "")
            hr = HS.readiness(r["builder"], f"AO-{b_id}-{r['site_code']}", a.date, lead_id=t["id"])
            line = by_id[t["id"]]
            line["hubspot"] = {k: hr[k] for k in ("company_id", "lead_id", "missing")}
            if not hr["missing"] or RC.key_of(r["builder"]) in rel or t["id"] in attached:
                if hr["missing"]:
                    line["hubspot_flag"] = f"{'released' if t['id'] not in attached else 'builder already worked'}; HubSpot is missing its {', '.join(hr['missing'])}: {hr['why']}"
                keep.append((r, lead, t, res))
                continue
            line.update(where="Needs HubSpot", fix=hr["fix"], hubspot_missing=hr["missing"],
                        why=f"approved, loan check {res['result']}; HubSpot is missing its {', '.join(hr['missing'])}: {hr['why']}")
            pending.append({"id": t["id"], "builder": r["builder"], "site_code": r["site_code"], "project": r["project"],
                            **{k: lead.get(k, "") for k in CONTACT_COLS[3:]}})
        load = keep
    if not a.dry_run:
        # Keenan's contacts for leads waiting at the gate (the same fields new-leads-contacts.csv carries for loaded leads)
        with open(os.path.join(rd, "hubspot-pending.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "builder", "site_code", "project"] + CONTACT_COLS[3:], extrasaction="ignore")
            w.writeheader(); w.writerows(pending)
    # a lead the Verify rule approved earlier that it no longer approves (e.g. the timing gate, Ryan 2026-12-09 "a") and
    # Ryan never approved comes off the board and goes back to the Radar, held, with the rule's reason
    withdrawn = {}
    prev = os.path.join(rd, "radar-loaded.json")
    if os.path.exists(prev):
        vrow = {}
        if vps:
            vrow = {v["id"]: v for v in csv.DictReader(open(vps[-1], encoding="utf-8"))}
        now_where = {l["id"]: l.get("where") for l in report}
        for x in json.load(open(prev, encoding="utf-8"))["rows"]:
            if (x.get("where") == "Allocation" and x.get("site_code") and now_where.get(x["id"]) not in (None, "Allocation")):
                withdrawn[x["site_code"]] = x   # left the Pool this load (e.g. bad contact info): off the board too
                continue
            if (x.get("where") == "Allocation" and str(x.get("why", "")).startswith("approved by the Verify rule")
                    and (x["id"] in attached or x["id"] not in rows) and x["id"] not in now_where):
                # its builder is now worked (attached at intake: no triage, so no verdict) or its filing left Keenan's lead
                # tab (2026-12-15: Giddens, Veer, Mangum). No verdict today is not a withdrawal: it stays in the Pool as it was
                report.append({**x, "why": str(x.get("why", "")).split(" (no verdict today")[0] + " (no verdict today: builder now worked or filing moved; kept)"})   # the note once, not once per run
                continue
            if (x.get("where") == "Allocation" and str(x.get("why", "")).startswith("approved by the Verify rule")
                    and x["id"] not in {i for i, c in calls.items() if c.get("decision") == "Approve"} and x.get("site_code")):
                v = vrow.get(x["id"], {})
                withdrawn[x["site_code"]] = x
                held_ = [c_ for c_ in (rows.get(x["id"], {}).get("checks") or [])
                         if c_ not in LT.TRI["non_blocking_checks"]] if x["id"] in held_by_checks else []
                why_ = (f"held: our checks hold it ({'; '.join(held_)})" if held_ else
                        f"held: the Verify rule withdrew its approval ({v.get('rule', 'no verdict')}: {v.get('codes', '')}"
                        + (f"; {v['flags']}" if v.get("flags") else "") + ")")
                report.append({**{k: x.get(k, "") for k in ("id", "builder", "project", "loan", "lender", "checked_on")}, "where": "Radar",
                               "why": why_})
    if not a.dry_run and withdrawn:
        proj = [r for r in proj if r.get("site_code") not in withdrawn]
        with open(pp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(proj)
        for name, key in (("decisions-loan.csv", lambda r: r["key"].split("|")[0]), ("new-leads-contacts.csv", lambda r: r.get("site_code", ""))):
            fp_ = os.path.join(rd, name)
            if os.path.exists(fp_):
                rr = list(csv.DictReader(open(PII.full_path(fp_), newline="", encoding="utf-8")))
                keep = [r for r in rr if key(r) not in withdrawn]
                if rr:
                    with open(fp_, "w", newline="", encoding="utf-8") as f:
                        w = csv.DictWriter(f, fieldnames=list(rr[0].keys())); w.writeheader(); w.writerows(keep)
        print(f"took {len(withdrawn)} lead(s) off the board: left the Pool (rule withdrawal or bad contact info)")
    if not a.dry_run and load:
        codes = {r["site_code"] for r, *_ in load}
        proj = [r for r in proj if r.get("site_code") not in codes] + [r for r, *_ in load]
        with open(pp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(proj)
        # the loan check as a screen decision, so the board reads the project as screened (CLEAR)
        dp = os.path.join(rd, "decisions-loan.csv")
        dec = list(csv.DictReader(open(dp, newline="", encoding="utf-8"))) if os.path.exists(dp) else []
        keys = {f'{r["site_code"]}|{r["builder"]}' for r, *_ in load}
        dec = [r for r in dec if r["key"] not in keys]
        for r, lead, t, res in load:
            dec.append({**{k: "" for k in LOAN_COLS}, "key": f'{r["site_code"]}|{r["builder"]}', "builder": r["builder"],
                        "builder_entity": r["builder_entity"], "state": LT.F.state_of(r["metro"], r.get("county", "")) or "NC", "match_method": "lead loan check",
                        "entity_id": f"lead:{t['id']}", "entity_name_matched": "see mortgage_detail (who =)",
                        "entered_date_iso": r["entered_stage_on"], "site_check_method": "lead loan check (four checks)",
                        "site_check_result": "no construction loan covering the lots" if res["result"] == "CLEAR" else res["result"].lower(),
                        "decision": "keep" if res["result"] == "CLEAR" else "unsure", "confidence": "0.9" if res["result"] == "CLEAR" else "0.5",
                        "status_code": res["result"],
                        "reason": f"Radar lead {t['id']}: loan check {res['result']} {res.get('checked_on', '')}; {res.get('lender', '')}",
                        "mortgage_detail": res.get("note", ""), "source": f"Elementix, checked {res.get('checked_on', '')}",
                        "method": "v3", "loan_kind": "none on site", "still_open": ""})
        with open(dp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=(list(dec[0].keys()) + [c for c in LOAN_COLS if c not in dec[0]]) if dec else LOAN_COLS, extrasaction="ignore"); w.writeheader(); w.writerows(dec)
        # Keenan's contacts for the loaded leads (the board and call sheets read the newest new-leads-contacts.csv)
        cp = os.path.join(rd, "new-leads-contacts.csv")
        con = list(csv.DictReader(open(PII.full_path(cp), newline="", encoding="utf-8"))) if os.path.exists(cp) else []
        con = [r for r in con if r.get("site_code") not in codes]
        # Keenan's contacts only. A contact we paid Elementix for lives in HubSpot (Ryan, 2026-12-10: "c"; scripts/hubspot_sync.py
        # writes it the day it is paid for) and reaches the cards through the HubSpot board pull; it is never copied here
        for r, lead, t, res in load:
            c_ = {k: lead.get(k, "") for k in CONTACT_COLS[3:]}
            con.append({"builder": r["builder"], "site_code": r["site_code"], "project": r["project"], **c_})
        with open(cp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(con[0].keys()), extrasaction="ignore"); w.writeheader(); w.writerows(con)
    if a.merge and (load or withdrawn) and not a.dry_run:
        merge_today(a.date, {r["builder"] for r, *_ in load} | {x.get("builder_on_board") or x["builder"] for x in withdrawn.values()})
    os.makedirs(rd, exist_ok=True)
    json.dump({"date": a.date, "triage": os.path.relpath(tp, ROOT), "rows": report},
              open(os.path.join(rd, "radar-loaded.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    n = {k: sum(1 for r in report if r["where"] == k) for k in ("Allocation", "Radar", "Needs contact", "Needs email", "Needs HubSpot")}
    print(f"{len(report)} approved: {n['Allocation']} to Allocation, {n['Radar']} stay on the Radar, {n['Needs contact']} need a contact, "
          f"{n['Needs email']} need an email, {n['Needs HubSpot']} need HubSpot records"
          + (" (dry run: nothing loaded)" if a.dry_run else "") + f"; runs/{a.date}/radar-loaded.json")
    for r in report:
        print(f"  {r['where']:<13} {r['builder'][:34]:<34} {r['why']}" + (f"  [{r['fix']}]" if r.get("fix") else ""))


if __name__ == "__main__":
    main()
