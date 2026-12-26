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
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as RG  # noqa: E402  the one identity: names, aliases, tied Elementix entities
_P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))   # the one home for every rule
RULES = {**_P["intake"]["verify"], "min_lots": _P["lot_band"]["min"]}
OF = _P["intake"]["verify"].get("one_funnel") or {}   # Ryan, 2026-12-10, "A with conditions": one funnel for every project
PATTERNS = _P["intake"]["patterns"]   # every code's kind, gate, wording and owner: one home (leads plan chunk 3)


def fix(code):
    """(fix wording, owner) for a fix code, read from rules intake.patterns."""
    p = PATTERNS[code]
    return p["text"], p["owner"]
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


def decide(row, facts, today=None, tie=None):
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
    bv = verdict_for(row, facts, today.isoformat() if today else None) if row else ("unknown", [], None)
    if role == "developer" or hs or bv[0] == "not":
        codes.append("NOT_A_BUILDER")
        if hs:
            flags.append(hs)
    if lots is not None and lots < RULES["min_lots"]:
        codes.append("UNDER_5_LOTS")
    if AC["fail_holds"] and tie is not None and theirs(row, facts, tie)[0] == "fail":   # shadow until Ryan turns it on
        codes.append("NOT_THEIRS")
    if codes:
        return "Reconsider", codes, [], flags
    if no_date:
        codes.append("NO_DATE"); fixes.append(fix("NO_DATE"))
    if bv[0] != "homebuilder" and role != "homebuilder":   # our own verdict (Ryan, 2026-12-15); Keenan's status is an input
        codes.append("BUILDER_UNCONFIRMED"); fixes.append(fix("BUILDER_UNCONFIRMED"))
    if loan == "UNCLEAR":
        codes.append("LOAN_UNCLEAR"); fixes.append(fix("LOAN_UNCLEAR"))
    if lots is None:
        codes.append("LOTS_UNKNOWN"); fixes.append(fix("LOTS_UNKNOWN"))
    if (facts.get("product") or "").lower() == "townhome" or str(facts.get("stage_is_plan_or_plat", "yes")).lower() == "no":
        codes.append("PRODUCT_OR_STAGE"); fixes.append(fix("PRODUCT_OR_STAGE"))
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


# ------------------------------------------------------------------ our own builder verdict (Ryan, 2026-12-15)
# "Use Keenan's confirmed, probable or unclear as an input, but you need to use your own logic to agree or disagree w his
# status"; "nothing should be waiting on Keenan, everything that we need is in the projects tab of the signal explorer".
BE = _P["intake"].get("builder_evidence") or {}
_TAB = {}


def _sheet_file(name, date=None):
    ps = sorted(glob.glob(os.path.join(ROOT, "data", "sheet-*", name)))
    ps = [x for x in ps if not date or x.split(os.sep)[-2][6:] <= date]
    return ps[-1] if ps else None


def projects_tab(date=None):
    """{lead id: row} from the Signal Explorer Projects tab (data/sheet-<d>/consolidated.csv, its lead_id column), and
    {builder name: Builders tab row}. Newest sheet on or before date."""
    if date not in _TAB:
        by_lead, by_b = {}, {}
        p = _sheet_file("consolidated.csv", date)
        for r in (csv.DictReader(open(p, encoding="utf-8")) if p else []):
            for i in re.split(r"[;,|]", r.get("lead_id") or ""):
                if i.strip():
                    by_lead[i.strip()] = r
        b = _sheet_file("builders.csv", date)
        for r in (csv.DictReader(open(b, encoding="utf-8")) if b else []):
            if RG.norm(r.get("builder") or ""):
                by_b[RG.norm(r["builder"])] = r
        _TAB[date] = (by_lead, by_b)
    return _TAB[date]


def _keenan(row, tab):
    return ((tab or {}).get("builder_confidence") or row.get("builder_confidence") or "").strip().lower()


def builder_verdict(row, facts, tab=None, builders_row=None, web=None, lookup_builder=""):
    """-> (verdict homebuilder / not / unknown, [evidence], agrees with Keenan: True / False / None).
    Our signals, each independent: Claude's role research (Verify facts), the web lookup, the Builders tab (a builder type
    and homes on record), Keenan's own status only when it is in intake.builder_evidence.keenan_signal. Keenan's status is
    an input, never the decider: a hard "not" (the name screen, a land developer) overrides it, and it never passes alone."""
    facts, tab = facts or {}, tab or {}
    ev, yes = [], 0
    role = (facts.get("builder_role") or "").strip().lower()
    hs = hard_stop(row)
    if role == "developer" and BE.get("developers_pass"):
        # Ryan, 2026-12-16 ("I want to see both builders and developers, is that clear?", then "a"): a land developer
        # passes gate 2, labeled Developer; Ryan chooses at approval. Hard not-a-builder names still hold
        ev.append("Developer (Verify facts: land developer)")
        verdict = "developer"
    elif hs.startswith("name matches") or role == "developer":
        ev.append("not: " + (hs or "a land developer (Verify facts)"))
        verdict = "not"
    else:
        if role == "homebuilder":
            yes += 1; ev.append("Verify facts: homebuilder")
        w = web or ("", "")
        if w[0] == "yes":
            yes += 1; ev.append("web: " + (w[1] or "a homebuilder site"))
        elif w[0] == "no" and "not a homebuilder" in (w[1] or ""):
            ev.append("not: web lookup says not a homebuilder")
        if (lookup_builder or "").lower() == "yes" and not (w[0] == "yes" and w[1] == "web lookup"):
            # the web lookup's own answer to "does it build homes" (intake.builder_evidence: the web lookup is a signal).
            # facts.web_status reads it only when the lookup also settled the website, so a "builds homes" with the site
            # unconfirmed was dropped while web presence (a HubSpot domain) filled the web slot (bug fixed 2026-12-18:
            # Alan Simonini Homes / Thomas Pool). A full lookup pass ("web lookup") is the same source: counted once
            yes += 1; ev.append("web lookup: builds homes")
        b = builders_row or {}
        homes = sum(int(float(b.get(k) or 0)) for k in ("homes_building", "homes_lots_planned_platted", "homes_inventory_total"))
        if (b.get("builder_type") or "").lower() in BE.get("builders_tab_types", []) and homes >= BE.get("builders_tab_min_homes", 1):
            yes += 1; ev.append(f"Builders tab: {b['builder_type']} builder, {homes} homes on record")
        k = _keenan(row, tab)
        if k in BE.get("keenan_signal", []) and yes:
            yes += 1; ev.append(f"upload: {k}")   # the upload's own grade (confirmed / probable) stays readable
        lt = (tab.get("loan_type") or "").lower()
        if lt.startswith("land / a&d") and yes < BE.get("min_signals", 2):
            ev.append("lean: only land / A&D loans on record")
        # Claude's role research (Verify facts) already weighs deeds, loans and the web: it decides on its own
        verdict = "not" if any(e.startswith("not:") for e in ev) else \
            ("homebuilder" if yes >= BE.get("min_signals", 2) or role == "homebuilder" else "unknown")
    k = _keenan(row, tab)
    kb = {"confirmed": "homebuilder", "probable": "homebuilder", "unclear": "unknown"}.get(k)
    real = [e for e in ev if not e.startswith("lean:")]
    # only a firm verdict of our own can agree or disagree; unknown (no or partial evidence) is neither
    agree = None if not kb or not real or verdict == "unknown" else (kb == verdict)
    return verdict, ev or ["no evidence yet"], agree


def verdict_for(row, facts, date=None):
    """builder_verdict with its inputs gathered: the Projects tab row, the Builders tab row, the web lookup."""
    import facts as F
    by_lead, by_b = projects_tab(date)
    tab = by_lead.get(row.get("id") or "") or {}
    b = row.get("builder") or ""
    br = by_b.get(RG.norm(b)) or by_b.get(RG.paren(b) or "\0") or {}
    try:
        v, why, _h, _u = F.web_status(b, row.get("hubspot_id") or None, date)
        web = (v, why)
    except Exception:
        web = ("", "")
    try:
        lb = (F.web_lookups().get(F.bkey(b)) or {}).get("is_builder", "")
    except Exception:
        lb = ""
    return builder_verdict(row, facts, tab, br, web, lb)


# ------------------------------------------------------------------ the one engine: the 6 gates (PLAN.md section 11)
GATES = [g["id"] for g in _P["intake"]["gates"]]   # the 6 gates, in order (rules intake.gates)
_PASS_LOANS = ("CLEAR", "NO DATA")               # NO DATA: the check found no records to read; eligible, flagged
_UNKNOWN_LOANS = ("NO ADDRESS", "UNCLEAR", "ENTITY MATCH", "LOAN INTEL", "NOT RUN", "NOT CHECKED", "")


AC = _P["intake"]["address_check"]
_UNUSABLE = re.compile("|".join(AC["unusable_address"]), re.I)
_REG = {}


def registry():
    if "r" not in _REG:
        _REG["r"] = RG.Registry()
    return _REG["r"]


def usable_address(addr):
    """A street address the parcel lookup can match exactly (not blank, not "near ...", not missing a house number)."""
    a = (addr or "").strip()
    return bool(a) and not _UNUSABLE.search(a)


def person_key(name):
    """'CRAIG M WEINSTEIN' and 'Craig Weinstein' -> 'craig weinstein' (first and last word); '' for one word."""
    w = re.sub(r"[^a-z ]+", " ", (name or "").lower()).split()
    return f"{w[0]} {w[-1]}" if len(w) >= 2 else ""


def theirs(row, facts, tie=None):
    """Gate 3 (PLAN.md section 11; Ryan, 2026-12-09, option A): the recorded parcel owner is the builder.
    facts: parcel_match, owner_name, owner_type, owner_entity_id, owner_people (|), owner_since, checked_on
    (data/verify/facts.csv). tie: tie_inputs(): builder_id, owner_builder, builder_names, principals.
    -> (result, why, code); code is '' on a pass or when the check has not run."""
    tie = tie or {}
    if not (facts.get("checked_on") or "").strip():
        return "unknown", "address check not run yet", ""
    if (facts.get("parcel_match") or "").strip() not in ("exact", "street+county"):   # street+county: one candidate in the lead's county
        return "unknown", "no exact parcel: " + (row.get("address") or "no address"), "NO_SITE"
    owner, since = (facts.get("owner_name") or "").strip(), (facts.get("owner_since") or "").strip()
    ob, bid = tie.get("owner_builder"), tie.get("builder_id")
    if ob and bid and ob == bid:
        return "pass", f"parcel owner {owner} is the builder (registry)", ""
    if "matches" in (row.get("plat_owner") or "").lower():
        return "pass", "plat on record: owner matches the builder", ""
    on = re.sub(r"\s+(co|company)$", "", RG.norm(owner))   # "JS DEVELOPMENT CO LLC" = "JS Development"
    if on and (on in (tie.get("builder_names") or set()) or RG.norm(owner) in (tie.get("builder_names") or set())):
        return "pass", f"parcel owner {owner} is the builder (name)", ""
    people = [owner] + (facts.get("owner_people") or "").split("|")
    shared = sorted(({person_key(p) for p in people} & set(tie.get("principals") or ())) - {""})
    if shared:
        return "pass", f"parcel owner {owner} shares a principal with the builder ({shared[0].title()})", ""
    if ob and ob != bid:
        return "fail", f"parcel owner {owner} is another builder", "NOT_THEIRS"
    filed = str(row.get("date") or "")[:10]
    if since and filed and since > filed:
        return "fail", f"parcel owner {owner} bought on {since}, after the filing ({filed}), not tied to the builder", "NOT_THEIRS"
    return "unknown", f"parcel owner {owner or 'not on record'} not tied to the builder", "OWNER_UNTIED"


def owner_tie_ok(result):
    """True when a gate-3 pass proves the PARCEL OWNER is the builder (by name or a shared principal), so the owner's entity
    may join the builder's registry record. A pass on Keenan's plat, or on an earlier registry tie, proves nothing about
    this owner (2026-12-14, Videlle: the plat passed, and the street parcel's buyer, Maria Fuentes, was tied to the builder)."""
    res, why = result[0], result[1]
    return res == "pass" and why.startswith("parcel owner") and "(registry)" not in why


_NAMES = {}


def _names(date):
    """Principal names on disk, per lead (Elementix contacts found) and per builder (HubSpot contacts, newest board pull)."""
    if date not in _NAMES:
        R, by_lead, by_b = registry(), {}, {}
        for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv"))):
            if not date or p.split(os.sep)[-2] <= date:
                for r in csv.DictReader(open(p, encoding="utf-8")):
                    by_lead.setdefault(r["id"], set()).update(r.get(f"contact_{n}_name") or "" for n in "12")
        bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if not date or x.split(os.sep)[-3] <= date)
        for x in bp[-1:]:
            for k, v in json.load(open(x, encoding="utf-8")).items():
                if not k.startswith("_") and isinstance(v, dict):
                    by_b.setdefault(R.resolve(k, v.get("hubspot_company_id")) or "", set()).update(
                        c.get("name") or f'{c.get("firstname") or ""} {c.get("lastname") or ""}' for c in v.get("contacts") or [])
        _NAMES[date] = (by_lead, by_b)
    return _NAMES[date]


def tie_inputs(row, facts, date=None):
    """What gate 3 compares the parcel owner with: the builder's registry id, the builder the owner resolves to (a tied
    Elementix entity, then the name), the builder's names, and its principals (Keenan's contacts, the parenthesized name,
    Elementix contacts found for the lead, HubSpot contacts on the builder)."""
    R = registry()
    by_lead, by_b = _names(date)
    bid = row.get("builder_id") or R.resolve(row.get("builder"), row.get("hubspot_id"))
    b = row.get("builder") or ""
    owner = (facts.get("owner_name") or "").strip()
    ob = (R.owner_of(facts.get("owner_entity_id")) or R.resolve(owner)) if owner else None
    pr = {person_key(n) for n in list(row.get("principals") or []) + list(by_lead.get(row.get("id"), ())) + list(by_b.get(bid, ()))}
    m = re.search(r"\((.*?)\)", b)
    pr.add(person_key(m.group(1)) if m else "")
    return {"builder_id": bid, "owner_builder": ob, "builder_names": {x for x in [RG.norm(b), RG.paren(b)] + [RG.norm(part) for part in b.split("/")] if x}, "principals": pr - {""}}


def gates(row, facts, today=None, contact=None, tie=None):
    """The 6 gates for one lead -> {gate: (result, why)}, result pass / fail / unknown (unknown is never a pass; Ryan,
    2026-12-09). row: lead-triage row (its checks); facts: the Verify facts row; contact: "phone", "email", "hubspot",
    "bad" or "" (scripts/leads.py works it out); tie: tie_inputs() for gate 3."""
    checks = row.get("checks") or []
    has = lambda *ws: [c for c in checks if any(w in c for w in ws)]
    role = (facts.get("builder_role") or "").strip().lower()
    lots = lots_of(row, facts)
    loan = (facts.get("loan_result") or row.get("loan") or "").strip().upper()
    out = {}
    # 1 a real homebuilder
    f1 = has("builder not on record", "may not be a home builder", "held name")
    if f1 or (role == "developer" and not BE.get("developers_pass")) or hard_stop(row).startswith("name matches"):
        out["homebuilder"] = ("fail", (f1 or ["a land developer" if role == "developer" else hard_stop(row)])[0])
    else:
        bv = verdict_for(row, facts, today.isoformat() if today else None)
        kn = {True: " · agrees with the upload", False: " · disagrees with the upload"}.get(bv[2], "")
        if bv[0] == "developer":
            out["homebuilder"] = ("pass", "Developer: land developer (Verify facts)" + kn)
        elif bv[0] == "homebuilder" or role == "homebuilder":
            out["homebuilder"] = ("pass", "; ".join(bv[1]) + kn)
        elif bv[0] == "not":
            out["homebuilder"] = ("fail", "; ".join(bv[1]) + kn)
        else:
            out["homebuilder"] = ("unknown", "builder not confirmed: " + "; ".join(bv[1]) + kn)
    # 2 a real project: 5+ single-family lots, named, a plan or plat
    f2 = has("under ", "project not named", "not a home-building project", "not a development filing")   # last: Ryan, 2026-12-16 (Forsyth case types)
    if f2 or (lots is not None and lots < RULES["min_lots"]):
        out["project"] = ("fail", (f2 or [f"{lots} lots, under {RULES['min_lots']}"])[0])
    elif lots is None:
        out["project"] = ("unknown", "lot count not on record")
    elif (facts.get("product") or "").lower() == "townhome" or str(facts.get("stage_is_plan_or_plat", "yes")).lower() == "no":
        out["project"] = ("unknown", "product or stage to confirm")
    else:
        out["project"] = ("pass", f"{lots} lots")
    # 3 truly theirs: Keenan's filing plus the Elementix parcel owner (two sources)
    out["theirs"] = theirs(row, facts, tie)[:2]
    # 4 timely: in or near the call window, not already building
    f4 = has("past the window", "already building")
    tm = row.get("_timing") or timing_of(row, today)   # a Projects tab row carries its own facts.place() timing
    tg = RULES.get("timing_gate", {}).get("pass_groups", [1, 2, 4])
    if f4:
        out["timely"] = ("fail", f4[0])
    elif OF.get("estimated_date_waits") and row.get("date_estimated"):
        # Ryan, 2026-12-10 (one funnel, condition 3): an estimated date is waiting, never a pass
        out["timely"] = ("unknown", "waiting: the date is an estimate (" + str(row["date_estimated"]) + ")")
    elif OF.get("missing_permits_waits") and row.get("permits_known") is False:
        out["timely"] = ("unknown", "waiting: permit count not on record (can't tell if already building)")
    elif OF.get("timing_cap_months") and row.get("date") and today and \
            (today - dt.date.fromisoformat(str(row["date"])[:10])).days > OF["timing_cap_months"] * 30.44:
        out["timely"] = ("fail", f"filed over {OF['timing_cap_months']} months ago ({str(row['date'])[:10]})")
    elif tm and tm[0] not in tg:
        out["timely"] = ("unknown", tm[1]) if tm[1].startswith("no date") else ("fail", tm[1])
    elif tm:
        # Ryan, 2026-12-11: an estimated date passes, flagged (rules one_funnel.extrapolate_missing_dates)
        est = " (est.: " + str(row["date_estimated"]) + ")" if row.get("date_estimated") and "est." not in tm[1] else ""
        out["timely"] = ("pass", tm[1] + est)
    else:
        out["timely"] = ("unknown", "no stage order on record")
    # 5 not financed
    if loan == "LOAN IN PLACE":
        out["not_financed"] = ("fail", "open construction loans cover 75%+ of the lots")
    elif loan in _PASS_LOANS:
        out["not_financed"] = ("pass", "loan check CLEAR" if loan == "CLEAR" else "loan check NO DATA: no mortgage records found")
    else:
        out["not_financed"] = ("unknown", "loan check " + (loan.lower() if loan else "not run"))
    # 6 reachable: a deliverable email or a working phone for a decision maker
    if contact in ("phone", "email", "hubspot"):
        out["reachable"] = ("pass", {"phone": "a phone on record", "email": "a deliverable email on record", "hubspot": "a HubSpot contact"}[contact])
    elif contact == "bad":
        out["reachable"] = ("unknown", "bad contact info: every email is flagged")
    else:
        out["reachable"] = ("unknown", "no contact on record")
    return out


def triage_rows(date=None):
    """The newest lead-triage.json on or before date (any date when none is given), after the intake join."""
    ps = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-triage.json"))) if not date or p_.split(os.sep)[-2] <= date]
    p = ps[-1]
    return {r["id"]: r for r in json.load(open(p, encoding="utf-8"))["rows"]}


def _test_one_funnel():
    t = dt.date(2026, 12, 10)
    # Ryan, 2026-12-15: Keenan's status is an input; it never passes alone, and our own evidence can agree or disagree
    assert gates({"builder_confidence": "confirmed"}, {}, t)["homebuilder"][0] == "unknown"
    assert gates({"builder_confidence": "probable"}, {}, t)["homebuilder"][0] == "unknown"
    v = builder_verdict({"builder": "Acme Homes"}, {"builder_role": "homebuilder"}, {"builder_confidence": "confirmed"}, {}, ("", ""))
    assert v[0] == "homebuilder" and v[2] is True, v
    v = builder_verdict({"builder": "Acme Homes"}, {}, {"builder_confidence": "unclear"}, {"builder_type": "regional", "homes_building": "12"}, ("yes", "web lookup"))
    assert v[0] == "homebuilder" and v[2] is False, "we confirm what Keenan left unclear"
    # Thomas Pool: a HubSpot domain plus a lookup that says "builds homes" (site unconfirmed) = 2 independent signals
    v = builder_verdict({"builder": "Acme Homes"}, {"builder_role": "unknown"}, {"builder_confidence": "unclear"}, {}, ("yes", "hubspot domain"), "yes")
    assert v[0] == "homebuilder" and "web lookup: builds homes" in v[1], v
    assert builder_verdict({"builder": "Acme Homes"}, {}, {}, {}, ("yes", "hubspot domain"), "")[0] == "unknown", "one signal stays unknown"
    assert builder_verdict({"builder": "Acme Homes"}, {}, {}, {}, ("yes", "web lookup"), "yes")[0] == "unknown", "a full lookup pass counts once"
    assert builder_verdict({"builder": "Acme Homes"}, {}, {}, {}, ("no", "web lookup: not a homebuilder"), "yes")[0] == "not"
    v = builder_verdict({"builder": "Acme Homes"}, {"builder_role": "developer"}, {"builder_confidence": "confirmed"}, {}, ("yes", "web lookup"))
    assert v[0] == ("developer" if BE.get("developers_pass") else "not"), "a land developer: labeled Developer (Ryan 2026-12-16) or held"
    v = builder_verdict({"builder": "Acme Homes"}, {}, {"builder_confidence": "confirmed"}, {}, ("yes", "web lookup"))
    assert v[0] == "homebuilder", "Keenan counts as a signal once one of ours agrees"
    assert builder_verdict({"builder": "Acme Homes"}, {}, {"builder_confidence": "confirmed"}, {}, ("", ""))[0] == "unknown"
    g_est = gates({"order": 1, "date": "2026-10-01", "lots": "20", "date_estimated": "plat book order"}, {}, t)["timely"]
    assert g_est[0] == ("unknown" if OF.get("estimated_date_waits") else "pass"), g_est
    assert OF.get("estimated_date_waits") or "est." in g_est[1], g_est
    assert gates({"order": 1, "date": "2026-10-01", "lots": "20", "permits_known": False}, {}, t)["timely"][0] == "unknown"
    return True


def self_test():
    assert _test_one_funnel()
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
    pf = {**f, "checked_on": "2026-12-10", "parcel_match": "exact", "owner_name": "B1 HOMES LLC"}
    g = gates({"checks": ["builder not on record"], "lots": "20", "order": 1, "date": "2026-11-01"}, pf, dt.date(2026, 12, 9), "phone",
              {"builder_id": "B1", "builder_names": {"b1 homes"}, "principals": set()})
    assert g["homebuilder"][0] == "fail" and g["reachable"][0] == "pass" and g["theirs"][0] == "pass"
    # gate 3, the address check (Ryan 2026-12-09 option A; leads address-check plan)
    T = lambda **k: {"builder_id": "B1", "owner_builder": None, "builder_names": {"w w builders"}, "principals": {"craig weinstein"}, **k}
    P = lambda **k: {"checked_on": "2026-12-10", "parcel_match": "exact", "owner_name": "", "owner_people": "", "owner_since": "", **k}
    lead = {"date": "2025-06-01", "address": "2012 BLODGETT ST"}
    assert theirs(lead, {}, T())[0] == "unknown" and theirs(lead, {}, T())[2] == "", "not run yet: no pattern"
    assert theirs(lead, P(parcel_match="none"), T())[2] == "NO_SITE"
    assert theirs(lead, P(parcel_match="street+county", owner_name="W & W BUILDERS LLC"), T())[0] == "pass", "the county-confirmed street match counts"
    assert theirs(lead, P(owner_name="ACME LAND LLC"), T(owner_builder="B1"))[0] == "pass", "a tied entity"
    assert theirs(lead, P(owner_name="W & W BUILDERS LLC"), T())[0] == "pass", "the builder by name"
    assert theirs(lead, P(owner_name="KEY HOLDINGS LLC", owner_people="CRAIG M WEINSTEIN"), T())[0] == "pass", "a shared principal"
    assert theirs({**lead, "plat_owner": "Plat PDF: owner X LLC. Matches."}, P(owner_name="X LLC"), T())[0] == "pass"
    assert theirs(lead, P(owner_name="OTHER HOMES LLC"), T(owner_builder="B9"))[2] == "NOT_THEIRS", "another builder"
    assert theirs(lead, P(owner_name="SHARONDA LACY", owner_since="2025-09-01"), T())[2] == "NOT_THEIRS", "bought after the filing"
    assert theirs(lead, P(owner_name="SHARONDA LACY", owner_since="2024-10-25"), T())[2] == "OWNER_UNTIED"
    keep = AC["fail_holds"]
    try:
        AC["fail_holds"] = False
        assert decide({**lead, "lots": "20"}, {**P(owner_name="OTHER HOMES LLC"), "builder_role": "homebuilder"}, None, T(owner_builder="B9"))[0] != "Reconsider", "shadow: a failed gate 3 moves nothing"
        AC["fail_holds"] = True
        assert "NOT_THEIRS" in decide({**lead, "lots": "20"}, {**P(owner_name="OTHER HOMES LLC"), "builder_role": "homebuilder"}, None, T(owner_builder="B9"))[1]
    finally:
        AC["fail_holds"] = keep
    tj = tie_inputs({"builder": "JS Development / Envision Homes group"}, {})
    assert "js development" in tj["builder_names"], "each name on a '/' row is the builder's"
    assert theirs(lead, P(owner_name="JS DEVELOPMENT CO LLC"), {**T(), "builder_names": tj["builder_names"]})[0] == "pass"
    assert not usable_address("near 13825 AMBROSE ST") and not usable_address("Pleasant Hill Church Rd (no house number)")
    assert usable_address("2012 BLODGETT ST, HOUSTON, TX 77004") and not usable_address("")
    g = gates({"lots": "", "loan": "NO ADDRESS"}, {"builder_role": "homebuilder"})
    assert g["project"][0] == "unknown" and g["not_financed"][0] == "unknown" and g["theirs"][0] == "unknown"
    assert gates({"checks": ["not a development filing (Forsyth case type BLV)"]}, {})["project"][0] == "fail"   # Ryan, 2026-12-16
    assert gates({"lots": "20"}, {"loan_result": "LOAN IN PLACE"})["not_financed"][0] == "fail"
    assert gates({"lots": "20"}, {"loan_result": "NO DATA"})["not_financed"][0] == "pass"
    import re as _re   # rules as data (chunk 3): every code the engine emits has one entry, and each gate names real codes
    emitted = set(_re.findall(r'codes\.append\("([A-Z_0-9]+)"\)', open(os.path.abspath(__file__), encoding="utf-8").read()))
    assert emitted <= set(PATTERNS), f"codes with no rules entry: {sorted(emitted - set(PATTERNS))}"
    for g in _P["intake"]["gates"]:
        for c in g["on_fail"] + g["on_unknown"]:
            assert PATTERNS[c]["gate"] == g["id"], f"{c} belongs to {PATTERNS[c]['gate']}, listed under {g['id']}"
    assert decide({"lots": ""}, {"builder_role": "homebuilder"})[2] == [fix("LOTS_UNKNOWN")]
    assert not owner_tie_ok(("pass", "plat on record: owner matches the builder", ""))
    assert not owner_tie_ok(("pass", "parcel owner X is the builder (registry)", ""))
    assert owner_tie_ok(("pass", "parcel owner JS DEVELOPMENT CO LLC is the builder (name)", ""))
    print("verify_rule self-test: 41 passed")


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
        row = T.get(f["id"], {})
        v, codes, fixes, flags = decide(row, f, day, tie_inputs(row, f, a.date) if AC["fail_holds"] else None)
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
