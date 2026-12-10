#!/usr/bin/env python3
"""The Verify rule: plain checks, no model (Ryan, 2026-12-08: "a logic that we can use going forward (that will not use
Fable)"). Learned from the Expert Panel on 24 Verify leads; rules in rules/prioritization.json (intake.verify).

Per lead it reads the triage row (lead-triage.json) and a facts row (loan result, HubSpot lifecycle / owner / lost deal,
builder role, product, stage) gathered by scripts and the loan screen, and returns Approve / Clear path (fixes, owners) /
Reconsider (codes).

  python3 -I scripts/verify_rule.py --facts runs/2026-12-08/verify-facts-learn.csv --panel runs/2026-12-08/verify-panel-learn-1.csv runs/2026-12-08/verify-panel-learn-2.csv
  python3 -I scripts/verify_rule.py --test     # self-test
"""
import argparse, csv, datetime as dt, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))   # the one home for every rule
RULES = {**_P["intake"]["verify"], "min_lots": _P["lot_band"]["min"]}
import re
NOT_A_BUILDER = re.compile("|".join(_P["intake"]["triage"]["not_a_builder_patterns"]), re.I)
HARD_STOP_REASONS = [w.lower() for w in RULES.get("hard_stop_reasons", [])]


NOT_A_HOME_PROJECT = re.compile("|".join(_P["intake"]["triage"]["not_a_home_project_patterns"]), re.I)


def hard_stop(row):
    """The triage's own hold reasons the rule can never override (Ryan, 2026-12-09: "why didn't they get filtered out
    before?"): a not-a-builder name pattern, or a project name that is not home-building (pool, sewer, apartments, one
    lot). Ryan, 2026-12-09 ("A. Disregard Keenan's grades"): Keenan's grade reason is no longer read."""
    if not row:
        return ""
    if NOT_A_BUILDER.search(f'{row.get("builder", "")} {row.get("target_fit", "")}'):
        return "name matches a not-a-builder pattern"
    if NOT_A_HOME_PROJECT.search(str(row.get("project", ""))):
        return "not a home-building project (project name)"
    why = str(row.get("grade_reason", "")).lower()
    return next((w for w in HARD_STOP_REASONS if w in why), "")
yes = lambda v: str(v or "").strip().lower() in ("yes", "true", "1", "y")


def lots_of(row, facts):
    for v in (row.get("lots"), facts.get("lots_found")):
        try:
            n = int(str(v).split()[0])
            if n > 0:
                return n
        except (ValueError, IndexError):
            pass
    return None


def timing_of(row, today=None):
    """(group, verdict) from facts.place() for a triage row, the same call window the board uses. None when the row
    carries no stage order (old facts-only callers)."""
    if not row or row.get("order") in (None, ""):
        return None
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import facts as F
    o = int(row["order"]); plat = o in (1, 5, 8); d = (row.get("date") or "")[:10]
    sub = "" if plat or o == 2 else ("Plans in review" if o == 4 else "Plan approved")
    r = {"type": "Project (subdivided)" if plat else "Project (plan filed)", "substage": sub, "entered_date_iso": d,
         "plat_review_on": d if o == 2 else "", "stage": "Lots planned or platted, no homes started",
         "lots": str(row.get("lots") or ""), "site_code": ""}
    g, _k, v = F.place(r, today or dt.date.today())
    return g, v


def decide(row, facts, today=None):
    """row: lead-triage row; facts: dict (see verify-facts-*.csv). -> (verdict, [codes], [(fix, owner)], [flags])"""
    loan = (facts.get("loan_result") or row.get("loan") or "").strip().upper()
    life = (facts.get("hs_lifecycle") or "").strip().lower()
    owner = (facts.get("hs_owner") or "").strip()
    role = (facts.get("builder_role") or "unknown").strip().lower()
    lots = lots_of(row, facts)
    codes, fixes, flags = [], [], []
    # the gate comes first (Ryan, 2026-12-09, "a"): approve only a project in, near or opening into its call window
    tg, tm = RULES.get("timing_gate", {}), timing_of(row, today)
    no_date = False
    if tg and tm and tm[0] not in tg.get("pass_groups", [1, 2, 4]):
        if tm[1].startswith("no date"):
            no_date = True
        else:
            codes.append("TOO_LATE"); flags.append(tm[1])
    if loan == "LOAN IN PLACE":
        codes.append("LOAN_IN_PLACE")
    # builders already worked (in a Rough, on a call sheet, Engaged, Lost, a departed owner, a deal) never reach here:
    # scripts/lead_triage.py attaches their filings to the builder's record at intake (Ryan, 2026-12-08: "a bandaid")
    hs = hard_stop(row)
    if role == "developer" or hs:
        codes.append("NOT_A_BUILDER")
        if hs:
            flags.append(hs)
    if lots is not None and lots < RULES["min_lots"]:
        codes.append("UNDER_5_LOTS")
    if codes:
        return "Reconsider", codes, [], flags
    if no_date:
        codes.append("NO_DATE"); fixes.append(("Date the filing", "Keenan"))
    if role in ("land_entity", "unknown"):
        codes.append("BUILDER_UNCONFIRMED"); fixes.append(("Name the builder on this filing", "Keenan"))
    if loan == "UNCLEAR":
        codes.append("LOAN_UNCLEAR"); fixes.append(("Read the loan record: on this project's lots, and what kind", "Claude"))
    if lots is None:
        codes.append("LOTS_UNKNOWN"); fixes.append(("Read the lot count from the plat or agenda", "Claude"))
    if (facts.get("product") or "").lower() == "townhome" or str(facts.get("stage_is_plan_or_plat", "yes")).lower() == "no":
        codes.append("PRODUCT_OR_STAGE"); fixes.append(("Confirm for-sale homes and a plan or plat stage", "Keenan"))
    contact = facts.get("has_contact")
    if contact in (None, ""):
        contact = bool(row.get("phone") or row.get("email"))
    if not yes(contact) and contact is not True:
        flags.append("NO_CONTACT")   # contacts come after the loan check (Ryan, 2026-12-09): a flag, never a hold
    if loan == "NO ADDRESS":
        flags.append("NO_ADDRESS")
    if loan == "NO DATA":
        flags.append("NO_DATA")
    if owner:
        flags.append(f"owned by {owner}")
    return ("Clear path" if fixes else "Approve"), codes or ["OK"], fixes, flags


def triage_rows(date=None):
    """The newest lead-triage.json on or before date (any date when none is given), after the intake join."""
    ps = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-triage.json"))) if not date or p_.split(os.sep)[-2] <= date]
    p = ps[-1]
    return {r["id"]: r for r in json.load(open(p, encoding="utf-8"))["rows"]}


def self_test():
    base = {"lots": "20", "phone": "x"}
    f = {"loan_result": "CLEAR", "builder_role": "homebuilder", "product": "single-family", "stage_is_plan_or_plat": "yes"}
    assert decide(base, f)[0] == "Approve"
    assert decide(base, {**f, "builder_role": "developer"})[0] == "Reconsider"
    assert decide({"lots": "3", "phone": "x"}, f)[0] == "Reconsider"
    assert decide(base, {**f, "loan_result": "LOAN IN PLACE"})[0] == "Reconsider"
    assert decide(base, {**f, "loan_result": "UNCLEAR"})[0] == "Clear path"
    assert decide({"lots": "", "phone": "x"}, f)[0] == "Clear path"
    assert decide({"lots": "20"}, f)[:2] == ("Approve", ["OK"])
    assert decide(base, {**f, "product": "townhome"})[0] == "Clear path"
    assert decide(base, {**f, "loan_result": "NO ADDRESS"})[:2] == ("Approve", ["OK"])
    assert decide(base, {**f, "hs_lifecycle": "Working", "hs_owner": "Ben Conte"})[0] == "Approve"
    late = {"order": 3, "date": "2023-11-03", "lots": "20", "phone": "x"}
    assert decide(late, f, dt.date(2026, 12, 9))[:2] == ("Reconsider", ["TOO_LATE"])
    nodate = {"order": 3, "date": "", "lots": "20", "phone": "x"}
    assert decide(nodate, f, dt.date(2026, 12, 9))[:2] == ("Clear path", ["NO_DATE"])
    fresh = {"order": 1, "date": "2026-11-01", "lots": "20", "phone": "x"}
    assert decide(fresh, f, dt.date(2026, 12, 9))[0] == "Approve"
    assert decide({**base, "builder": "Habitat for Humanity of Wake County"}, f)[:2] == ("Reconsider", ["NOT_A_BUILDER"])
    assert decide({**base, "builder": "D.R. Horton", "project": "Arietta Pool Project"}, f)[0] == "Reconsider"
    assert hard_stop({"builder": "D.R. Horton", "project": "Arietta", "grade_reason": "not a home-building project (amenity)"}) == "", \
        "Keenan's grade reason alone stops nothing (Ryan, 2026-12-09: disregard Keenan's grades)"
    print("verify_rule self-test: 15 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts")
    ap.add_argument("--panel", nargs="*", default=[])
    ap.add_argument("--out")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--date", help="the run date: the triage file and the timing gate use it (default: today)")
    a = ap.parse_args()
    if a.test:
        return self_test()
    T = triage_rows(a.date)
    day = dt.date.fromisoformat(a.date) if a.date else None
    panel = {}
    for p in a.panel:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            panel[r["id"]] = r["verdict"]
    rows, match = [], 0
    for f in csv.DictReader(open(a.facts, encoding="utf-8")):
        if f["id"] not in T:
            continue   # attached to a worked builder at intake: not a triage lead
        v, codes, fixes, flags = decide(T.get(f["id"], {}), f, day)
        pv = panel.get(f["id"], "")
        match += (v == pv)
        rows.append({"id": f["id"], "builder": f["builder"], "rule": v, "panel": pv, "agree": "yes" if v == pv else ("" if not pv else "NO"),
                     "codes": ";".join(codes), "fixes": "; ".join(f"{x} ({o})" for x, o in fixes), "flags": ";".join(flags)})
    for r in rows:
        print(f'{r["agree"] or "-":3} {r["builder"][:30]:30} rule={r["rule"]:11} panel={r["panel"]:11} {r["codes"]}')
    if panel:
        print(f"agreement: {match} of {len(rows)}")
    if a.out:
        w = csv.DictWriter(open(a.out, "w", newline="", encoding="utf-8"), fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
        print(os.path.relpath(a.out, ROOT))


if __name__ == "__main__":
    main()
