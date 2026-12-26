#!/usr/bin/env python3 -I
"""Keenan's lead tabs -> the triage list on Ryan's Radar (Ryan, 2026-12-06: "Let's add these yet to be detemined leads to
the GTM Radar, prior to them "approved" to show the reps In the allocation tab. lets us that triage the new leads and
determine how to Incorporate them Into the allocation tab").

Reads data/sheet-<snap>/raw/new-leads-*.json and held-leads-*.json (Keenan's tabs, verbatim, 38 columns), and writes
runs/<date>/lead-triage.json (+ .csv): one row per lead with Keenan's grade and reason, the call window in our words, the
best dated milestone, our own checks, and a suggested triage (Approve / Verify / Hold). Nothing reaches Allocation from
here: Ryan triages on the Radar (db collection "triage" in the private app), and approved leads are loaded on his word.

    python3 -I scripts/lead_triage.py --snap 2026-12-06 --date 2026-12-04
Stdlib only."""
import argparse, csv, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
import registry as REG  # noqa: E402  one id per builder: every join goes through REG.resolve

P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))   # the one home for every rule
MIN_LOTS = P["lot_band"]["min"]
TRI, WK = P["intake"]["triage"], P["intake"]["worked"]
HEADER = ["county", "jurisdiction", "project", "builder", "builder_confidence", "builder_basis", "stage", "signal_date",
          "signal_date_basis", "first_filed", "builder_land_date", "lots", "new_to_our_list", "target_fit", "contact_1_name",
          "contact_1_title", "contact_1_phones", "contact_1_emails", "contact_2_name", "contact_2_title", "contact_2_phones",
          "contact_2_emails", "source", "elementix_url", "plan_filed_on", "plan_approved_on", "plan_approved_basis",
          "plat_review_on", "plat_recorded_on", "call_window", "in_hubspot", "data_loaded_on", "lead_id", "call_sheet",
          "lead_grade", "lead_grade_reason", "site_address", "plat_pdf_owner"]
METRO = F.RULES["geography"]["metro_by_county"]   # one home: rules geography.metro_by_county (facts.metro_of)
# Keenan's call_window -> (our kind, order, plain words). Finished lots come first, land development second (CLAUDE.md).
WINDOW = {
    "plat recorded: in window": ("Finished lots", 1, "Plat recorded, in the window: construction loan now"),
    "plat in review: construction loan coming": ("Finished lots", 2, "Plat in review: construction loan next"),
    "plan approved: AD&C": ("Land development", 3, "Plan approved: AD&C loan now"),
    "plan filed: land development loan coming": ("Land development", 4, "Plan filed: land development loan coming"),
    "plat recorded: before window": ("Finished lots", 5, "Plat recorded, window not open yet"),
    "plat recorded: after window": ("Past", 8, "Plat recorded, past the window"),
}
NOT_A_BUILDER = re.compile("|".join(TRI["not_a_builder_patterns"]), re.I)
NOT_A_HOME_PROJECT = re.compile("|".join(TRI["not_a_home_project_patterns"]), re.I)   # pool, sewer, apartments, one lot...


BUILDING_SHARE = F.building_share()   # one home: facts.building_share (the Building homes tier)
PERMITS = re.compile(r"(\d+) of (\d+) lots permitted or sold")


NEW_PHASE = re.compile(r"\b(ph(ase)?|sec(tion)?)\.?\s*#?\s*\d", re.I)   # the filing names its own phase or section
SITE_FLAG = TRI["building_flag"]   # a non-blocking check (rules intake.triage.non_blocking_checks)


def building_check(reason, lots, builder="", project=""):
    """The "already building" check, or "". Ryan, 2026-12-23 (Keenan's package, items 1 and 3): too late = home permits
    pulled or homes sold by THIS builder on THIS phase; another builder's or an earlier phase's permits never hold a lead.
    Keenan's "N of M lots permitted or sold" is a site count (every builder, every phase), so it holds a lead only when it
    is this builder's own count (its Projects & land row for the same project) and does not exceed the filing's lots.
    A site count, a count above the filing's lots, a filing that names its phase, or no lot count = SITE_FLAG (flag and
    Clean-up, never a hold). Earlier: Reverdy Lane, 36 lots, was held on "6 of 6" (2026-12-18)."""
    m_ = PERMITS.search(reason or "")
    if not m_ or BUILDING_SHARE is None:
        return ""
    own = F._sheet_index().get(("P", (project or "").strip().lower(), F.bkey(builder or ""))) if builder and project else None
    if own:
        n = max(int(float(own.get("homes_permitted") or 0)), int(float(own.get("homes_sold") or 0)))
        src = "this builder's Projects & land row"
    else:
        n, src = int(m_.group(1)), None
    if not lots or NEW_PHASE.search(project or "") or n > lots or not src:
        return SITE_FLAG if n else ""
    if n >= BUILDING_SHARE * lots:
        return f"already building: {n} of {lots} lots permitted or sold ({src})"
    return ""


def self_test():
    r = "site nearly built out (6 of 6 lots permitted or sold): likely a replat, not new lots"
    assert building_check(r, 36) == SITE_FLAG, "a site count never holds: flag (Reverdy Lane, 2026-12-18)"
    assert building_check(r, 8) == SITE_FLAG, "site count, not this builder's: flag"
    assert building_check(r, 1) == SITE_FLAG, "more permits than lots = an earlier phase: flag, not hold (Ryan, 2026-12-23)"
    assert building_check(r, None) == SITE_FLAG, "no lot count: flag, not hold"
    assert building_check("no permits here", 10) == "" and building_check("", None) == ""
    F._LB["_"] = {("P", "oak ph 2", F.bkey("Acme Homes")): {"homes_permitted": "7", "homes_sold": "2"},
                  ("P", "oak", F.bkey("Acme Homes")): {"homes_permitted": "7", "homes_sold": "2"},
                  ("P", "elm", F.bkey("Acme Homes")): {"homes_permitted": "1", "homes_sold": "0"}}
    assert building_check(r, 8, "Acme Homes", "Oak") == "already building: 7 of 8 lots permitted or sold (this builder's Projects & land row)"
    assert building_check(r, 8, "Acme Homes", "Oak Ph 2") == SITE_FLAG, "the filing names its phase: flag"
    assert building_check(r, 5, "Acme Homes", "Oak") == SITE_FLAG, "own count above the filing's lots: earlier phase, flag"
    assert building_check(r, 8, "Acme Homes", "Elm") == "", "own count under half: not building"
    assert building_check(r, 8, "Other Builder", "Oak") == SITE_FLAG, "another builder's permits never hold"
    F._LB.pop("_")
    assert SITE_FLAG in TRI["non_blocking_checks"], "the flag must not hold a lead"
    print("lead_triage self-test: ok")


TAB_FILE = {"new-leads": "tab-just-new-project-leads.json", "held-leads": "tab-held-leads.json"}   # the whole tab, as pulled


def load(snap, kind):
    """A snapshot from 2026-12-07 on holds each lead tab whole (TAB_FILE) and may still carry an older 24-column
    new-leads-00.json copied forward; the whole tab wins (Ryan, 2026-12-10: today's triage stopped on that old copy)."""
    rows = []
    whole = os.path.join(ROOT, "data", f"sheet-{snap}", "raw", TAB_FILE.get(kind, ""))
    parts = [whole] if os.path.isfile(whole) else sorted(glob.glob(os.path.join(ROOT, "data", f"sheet-{snap}", "raw", f"{kind}-*.json")))
    for p in parts:
        rows += json.load(open(p, encoding="utf-8"))
    if not rows:
        return []
    head = rows[0]
    if head != HEADER:
        missing = [c for c in HEADER if c not in head]
        raise SystemExit(f"{kind}: header changed (missing {missing}); update HEADER and reference/keenan-sheet.md first")
    return [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows[1:] if any(str(c).strip() for c in r)]


def iso(v):
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", (v or "").strip())
    return m.group(1) if m else ""


def window(l):
    w = (l.get("call_window") or "").strip()
    if w in WINDOW:
        return WINDOW[w]
    s = (l.get("stage") or "").lower()   # the 23 rows from Keenan's first version carry no call_window
    if "plat recorded" in s:
        return ("Finished lots", 1, "Plat recorded (window not graded on the upload)")
    if "plat" in s and ("review" in s or "agenda" in s):
        return WINDOW["plat in review: construction loan coming"]
    if "approved" in s or "implied" in s:
        return WINDOW["plan approved: AD&C"]
    if "filed" in s or "review" in s or "requested" in s or "sketch" in s or "resubmittal" in s:
        return WINDOW["plan filed: land development loan coming"]
    return ("Unmapped", 9, f"Not mapped: '{l.get('stage', '')}'")


def best_date(l, today, order):
    """The dated milestone that matches Keenan's call window (plat recorded, plat review, plan approved, plan filed), else
    his signal date. Other milestone columns can belong to the site's earlier sections. A date after today is scheduled."""
    col = {1: "plat_recorded_on", 5: "plat_recorded_on", 8: "plat_recorded_on", 2: "plat_review_on", 3: "plan_approved_on",
           4: "plan_filed_on"}.get(order, "")
    label = {"plat_recorded_on": "Plat recorded", "plat_review_on": "Plat review", "plan_approved_on": "Plan approved",
             "plan_filed_on": "Plan filed"}
    for c, lab in ((col, label.get(col, "")), ("signal_date", "Signal")):
        d = iso(l.get(c)) if c else ""
        if d:
            return d, (lab if c != "signal_date" else (l.get("stage") or "Signal")) + (" (scheduled)" if d > today else "")
    return "", ""


def lid(l, tab):
    k = (l.get("lead_id") or "").strip()
    return k or "x" + hashlib.md5((tab + "|" + l.get("county", "") + "|" + l.get("project", "") + "|" + l.get("builder", "")).encode()).hexdigest()[:10]


def hubspot_id(v):
    m = re.search(r"/record/0-2/(\d+)", v or "")
    return m.group(1) if m else ""


ENGAGED_STATUS = re.compile("|".join(WK["engaged_status_words"]), re.I)
DEPARTED = tuple(WK["departed_owners"])
DEPARTED_IDS = tuple(WK["departed_owners"].values())


def worked_index(date):
    """Ryan, 2026-12-08: a filing from a builder someone already works "should not happen if done correctly", so it never
    becomes a lead. -> (by HubSpot company id, by normalized name) -> (where, words). Sources: the Rough (company id and
    name), the board's HubSpot pull (deals, departed owners) and the Radar's HubSpot matches (lifecycle, owner; High only)."""
    by_bid = {}
    def put(cid, name, where, words):
        bid = REG.resolve(name, cid)
        if bid:
            by_bid.setdefault(bid, (where, words))
    reps = {"ben": "Ben", "mike": "Mike"}
    for tag, slots in F.rough_members(date).items():
        for sl in slots:
            put(sl.get("company_id"), sl.get("builder"), "rough", f"in {reps.get(tag, tag)}'s Rough")
    bh = [x for x in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json"))) if x.split(os.sep)[-3] <= date]
    if bh:
        for name, x in json.load(open(bh[-1], encoding="utf-8")).items():
            if not isinstance(x, dict) or not x.get("hubspot_company_id"):
                continue
            if (x.get("owner") or "") in DEPARTED:
                put(x["hubspot_company_id"], name, "owner cleanup", f"HubSpot owner {x['owner']} has left")
            elif (x.get("open_or_past_deals") or 0) > 0:
                put(x["hubspot_company_id"], name, "owner cleanup", "has a Builder Deal Pipeline record")
    hm = os.path.join(ROOT, "dashboards", "gtm-strategist", "radar", "data", "hubspot_matches.json")
    if os.path.exists(hm):
        d = json.load(open(hm, encoding="utf-8"))
        for x in REG.drop_wrong_matches(d["rows"] if isinstance(d, dict) else d):
            if x.get("match_confidence") != WK["hubspot_match_confidence"]:
                continue
            if (x.get("hubspot_owner") or "") in DEPARTED:
                put(x.get("hubspot_record_id"), x.get("builder"), "owner cleanup", f"HubSpot owner {x['hubspot_owner']} has left")
            elif ENGAGED_STATUS.search(x.get("hubspot_status") or ""):
                put(x.get("hubspot_record_id"), x.get("builder"), "owner cleanup", f"HubSpot {x['hubspot_status']}")
    # the lead companies' own HubSpot pull (runs/<d>/lead-hubspot.json): Engaged, Lost deal, a departed owner, a deal,
    # or Disqualified in HubSpot. "Engaged or later" = salesqualifiedlead / opportunity / customer (reference/hubspot.md)
    lh = [x for x in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-hubspot.json"))) if x.split(os.sep)[-2] <= date]
    if lh:
        for cid, x in json.load(open(lh[-1], encoding="utf-8"))["companies"].items():
            lc, why = x.get("lifecyclestage", ""), ""
            if x.get("owner_id") in DEPARTED_IDS:
                why = "HubSpot owner has left"
            elif x.get("lead_disposition") == WK["lost_disposition"]:
                why = "HubSpot Lost deal"
            elif (x.get("engagement_status") or "") == WK["engagement_status_engaged"] or lc in WK["engaged_lifecycles"]:
                why = "HubSpot Engaged"
            elif x.get("deals"):
                why = "has a Builder Deal Pipeline record"
            elif lc == WK["disqualified_lifecycle"]:
                why = "HubSpot Disqualified"
            bid = REG.resolve(hubspot_id=cid)
            if why and bid:
                by_bid[bid] = ("owner cleanup", why)
    return by_bid


def worked_of(r, W, call_sheet):
    w = W.get(r.get("builder_id") or "")
    if w:
        return w
    if (call_sheet or "").strip():
        return ("call sheet", call_sheet.strip())
    return None



def excluded_case(source):
    """The case-type prefix when a lead's source is a county case type the rules drop at intake (intake.triage.excluded_case_types)."""
    for src, types in (TRI.get("excluded_case_types") or {}).items():
        if f"({src})" in source:
            m = re.search(r"\bcase ([A-Z]+)\d", source)
            if m and m.group(1) in types:
                return m.group(1)
    return ""

def triage_row(l, tab, today, held, rough):
    kind, order, words = window(l)
    try:
        lots = int(float(l.get("lots") or ""))
    except ValueError:
        lots = None
    d, dlabel = best_date(l, today, order)
    phone = any((l.get(c) or "").strip() for c in ("contact_1_phones", "contact_2_phones"))
    email = any((l.get(c) or "").strip() for c in ("contact_1_emails", "contact_2_emails"))
    hs = hubspot_id(l.get("in_hubspot"))
    b = (l.get("builder") or "").strip()
    checks = []
    if lots is None:
        checks.append("lot count not on record")
    elif lots < MIN_LOTS:
        checks.append(f"{lots} lots, under {MIN_LOTS}")
    if kind in TRI["past_windows"]:
        checks.append(words)
    if NOT_A_BUILDER.search(b + " " + (l.get("target_fit") or "")):
        checks.append("may not be a home builder")
    if F.is_held(b, held):
        checks.append("held name")
    if not (phone or email) and not hs:
        checks.append("no contact on record")
    # Ryan, 2026-12-09 ("A. Disregard Keenan's grades"): Keenan's grade, his held tab and his reasons decide nothing. Our
    # checks hold a lead; everything else goes to the Verify rule, which approves or holds it on its facts. From his
    # sheet we read only facts: the builder's name, and a permit count where his row states one.
    if not b or b.startswith("("):
        checks.append("builder not on record")
    proj = (l.get("project") or "").strip()
    if not proj:
        checks.append("project not named")
    elif NOT_A_HOME_PROJECT.search(proj):
        checks.append("not a home-building project (project name)")
    ct = excluded_case(l.get("source") or "")
    if ct:
        # Ryan, 2026-12-16: "yes, drop those Forsyth permit types at intake" (business location verification, variance,
        # model elevations are home businesses and single-house items, not development filings)
        checks.append(f"not a development filing (Forsyth case type {ct})")
    bc = building_check(l.get("lead_grade_reason"), lots, b, proj)
    if bc:
        checks.append(bc)
    grade = (l.get("lead_grade") or "").strip()   # shown on the row, never an input
    blocking = [c for c in checks if c not in TRI["non_blocking_checks"]]
    sug = "Hold" if blocking else "Verify"
    norm = F.bkey(b, hs)
    return {
        "id": lid(l, tab), "tab": "new" if tab == "new" else "held", "builder": b, "project": (l.get("project") or "").strip(),
        "county": l.get("county", ""), "metro": METRO.get(l.get("county", ""), l.get("county", "")),
        "kind": kind, "order": order, "window": words, "keenan_window": l.get("call_window", ""), "stage": l.get("stage", ""),
        "date": d, "date_label": dlabel, "lots": lots if lots is not None else "", "grade": grade or "not graded",
        "grade_reason": l.get("lead_grade_reason", ""), "builder_confidence": l.get("builder_confidence", ""),
        "builder_basis": l.get("builder_basis", ""), "new_to_list": l.get("new_to_our_list", ""), "target_fit": l.get("target_fit", ""),
        "builder_id": REG.resolve(b, hs) or "", "hubspot_id": hs, "hubspot_url": f"https://app.hubspot.com/contacts/20687613/record/0-2/{hs}" if hs else "",
        "on_call_sheet": l.get("call_sheet", ""), "in_rough": rough.get(norm, ""), "phone": phone, "email": email,
        "address": l.get("site_address", ""), "plat_owner": l.get("plat_pdf_owner", ""),
        "principals": [n.strip() for n in (l.get("contact_1_name"), l.get("contact_2_name")) if (n or "").strip()], "source": l.get("source", ""),
        "loaded_on": iso(l.get("data_loaded_on")), "checks": checks, "suggest": sug,
    }


def main():
    if "--test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--snap", required=True, help="the sheet snapshot date (data/sheet-<snap>/raw)")
    ap.add_argument("--date", required=True, help="the run date (runs/<date>/)")
    a = ap.parse_args()
    held = F.held_names()
    # loan check results for leads, once Ryan has asked for them (Ryan, 2026-12-06: "Do not run a loan check yet. Allow the
    # Sales Manager to Initiate that step"): runs/<d>/lead-loan-checks*.csv (id, result, lender, checked_on, note), newest wins
    loans = {}
    for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-loan-checks*.csv"))):
        if p_.split(os.sep)[-2] <= a.date:
            for r in csv.DictReader(open(p_, newline="", encoding="utf-8")):
                loans[r["id"]] = r
    rough = {F.bkey(s["builder"], s.get("company_id")): tag for tag, slots in F.rough_members(a.date).items() for s in slots}
    out = [triage_row(l, "new", a.snap, held, rough) for l in load(a.snap, "new-leads")]
    out += [triage_row(l, "held", a.snap, held, rough) for l in load(a.snap, "held-leads")]
    for r in out:
        x = loans.get(r["id"], {})
        r["loan"] = x.get("result", "") or "Not run"
        r["loan_note"] = "; ".join(v for v in (x.get("lender", ""), x.get("checked_on", "") and "checked " + x["checked_on"]) if v)
        r["loan_detail"] = F.plain_words(x.get("note", ""))   # the four checks, shown under "More"
    # where each approved lead is (scripts/load_approved.py; Ryan, 2026-12-07: approved leads that clear the loan check go to
    # Allocation, the rest stay on the Radar)
    placed = {}
    lp_ = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "radar-loaded.json"))) if p_.split(os.sep)[-2] <= a.date]
    if lp_:
        placed = {x["id"]: x for x in json.load(open(lp_[-1], encoding="utf-8"))["rows"]}
    # D-046/D-048: only Ryan's click approves. A placement from an earlier run (or one the retired Verify auto-approve made)
    # counts only while the lead is still approved; otherwise it shows where the engine puts it (Ready waits for his click).
    # Released leads (Allocation) keep their placement.
    import unlock_queue as _UQ
    _apr = _UQ.approvals(a.date)
    placed = {k: v for k, v in placed.items() if k in _apr or v.get("where") == "Allocation"}
    # the Verify rule's verdict per lead (scripts/verify_rule.py --out runs/<d>/verify/verdicts.csv; Ryan, 2026-12-09: "yes"
    # to running it on every Verify lead): Approve / Clear path (fix, owner) / Reconsider (codes), newest file on or before the date
    vp_ = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "verify", "verdicts.csv"))) if p_.split(os.sep)[-3] <= a.date]
    vv = {x["id"]: x for x in csv.DictReader(open(vp_[-1], encoding="utf-8"))} if vp_ else {}
    import verify_rule as VR
    AC_ = P["intake"]["address_check"]
    FS = {x["id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "data", "verify", "facts.csv"), encoding="utf-8"))} \
        if os.path.exists(os.path.join(ROOT, "data", "verify", "facts.csv")) else {}
    for r in out:
        # Ryan, 2026-12-16 (Risewell 82 lots, Gracepoint 54 showed "?" and were held "no lots on record"): a lot count our
        # research read from the plat or agenda (facts lots_found, with its source) fills a blank on Keenan's row, so the
        # Radar, the release's buy box and the gates read one number
        r["lots_source"] = "county record" if r["lots"] != "" else ""
        if r["lots"] == "":
            n = VR.lots_of({}, FS.get(r["id"]) or {})
            if n:
                r["lots"], r["lots_source"] = n, "our research (facts lots_found)"
                r["checks"] = [c for c in r["checks"] if c != "lot count not on record"] + ([f"{n} lots, under {MIN_LOTS}"] if n < MIN_LOTS else [])
        # Ryan, 2026-12-23 (package item 5): still blank, an approved estimate fills it, labeled with its basis
        est = F.lots_estimate(r["builder"], r["project"]) if r["lots"] == "" else None
        if est:
            r["lots"], r["lots_source"] = est[0], F.lots_est_why(est)
            r["checks"] = [c for c in r["checks"] if c != "lot count not on record"] + ([f"est. {est[0]} lots, under {MIN_LOTS}"] if est[0] < MIN_LOTS else [])
    LEDC = F.lookups(a.date)
    EXC = {}
    for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv"))):
        if p_.split(os.sep)[-2] <= a.date:
            EXC.update({x["id"]: x for x in csv.DictReader(open(p_, encoding="utf-8"))})
    for r in out:
        x = placed.get(r["id"], {})
        v_ = vv.get(r["id"], {})
        r["verify"] = v_.get("rule", "")
        r["verify_fixes"] = v_.get("fixes", "")
        r["verify_codes"] = v_.get("codes", "")
        # Ryan, 2026-12-09: "why wouldn't these verified project now fall into the 'Suggest Approve'?": a Verify lead the
        # rule passes moves to Suggest approve (rules intake.verify.promote_approve)
        if r["suggest"] == "Verify" and r["verify"] == "Approve" and P["intake"]["verify"].get("promote_approve"):
            r["suggest"] = "Approve"
        if r["suggest"] == "Verify" and r["verify"] == "Reconsider" and P["intake"]["verify"].get("auto_decide", {}).get("reconsider_to_hold"):
            r["suggest"] = "Hold"   # Ryan, 2026-12-09 ("A. Rule decides"): the rule's Reconsider holds it, codes shown on the row
        # Ryan, 2026-12-14: "just show checkbox for phone number and/or email - show an icon for each if passed" (one
        # derivation, facts.contact_state; booleans only)
        r["contact"] = F.contact_state(r, a.date, EXC.get(r["id"]), LEDC)
        r["placed"] = x.get("where", "")
        r["placed_why"] = x.get("why", "")
        # D-035 (Ryan, 2026-12-15): what HubSpot still lacks before the Pool, and who fixes it
        r["hs_missing"] = x.get("hubspot_missing", []) if r["placed"] == "Needs HubSpot" else []
        r["placed_fix"] = x.get("fix", "") if r["placed"] == "Needs HubSpot" else ""
        if x.get("loan") and x.get("loan") != "Not run":
            r["loan"] = x["loan"]   # the status code (CLEAR, NO ADDRESS, ENTITY MATCH, LOAN UNCLEAR, LOAN IN PLACE)
        r["parcel_checked_on"] = ""
        if AC_["fail_holds"]:   # gate 3 (Ryan, 2026-12-10, "a"): a parcel owned by someone else holds the lead
            fx = FS.get(r["id"]) or {}
            res_, why_, _ = VR.theirs(r, fx, VR.tie_inputs(r, fx, a.date)) if fx.get("checked_on") else ("unknown", "", "")
            if res_ == "fail":
                r["checks"] = list(r.get("checks") or []) + ["parcel owned by someone else: " + why_]
                r["parcel_checked_on"] = fx["checked_on"]
                r["suggest"] = "Hold"
        a_ = (r.get("address") or "").strip()
        r["site_known"] = bool(re.search(r"-?\d+\.\d+,\s*-?\d+\.\d+", a_)) or (bool(a_) and not a_.lower().startswith("no "))
    W = worked_index(a.date)
    attached, keep = [], []
    for r in out:   # a worked builder's filing joins that builder's record; it is not a lead (Ryan, 2026-12-08)
        w = worked_of(r, W, r.get("on_call_sheet"))
        if w:
            attached.append(dict(r, where=w[0], why=w[1]))   # the whole row: an approved lead still loads onto its builder's record
        else:
            keep.append(r)
    out = keep
    seen = {}
    for r in out:   # the same lead id twice keeps the first (Keenan's tab order)
        seen.setdefault(r["id"], r)
    out = sorted(seen.values(), key=lambda r: ({"Approve": 0, "Verify": 1, "Hold": 2}[r["suggest"]], r["order"], r["date"] and -int(r["date"].replace("-", "")) or 0))
    rd = os.path.join(ROOT, "runs", a.date)
    os.makedirs(rd, exist_ok=True)
    meta = {"snap": a.snap, "date": a.date, "source": f"Lead upload, snapshot data/sheet-{a.snap}",
            "counts": {k: sum(1 for r in out if r["suggest"] == k) for k in ("Approve", "Verify", "Hold")}, "rows": out}
    json.dump(meta, open(os.path.join(rd, "lead-triage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    cols = [k for k in out[0] if k != "checks"] + ["checks"]
    with open(os.path.join(rd, "lead-triage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({**r, "checks": "; ".join(r["checks"])} for r in out)
    json.dump({"snap": a.snap, "date": a.date, "rows": list({x["id"]: x for x in attached}.values())},
              open(os.path.join(rd, "lead-attached.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    c = meta["counts"]
    print(f"{len(out)} leads: suggest Approve {c['Approve']}, Verify {c['Verify']}, Hold {c['Hold']}; runs/{a.date}/lead-triage.json")
    na = len({x["id"] for x in attached})
    print(f"{na} filings from builders already worked, attached to their record (runs/{a.date}/lead-attached.json): "
          + ", ".join(f"{k} {sum(1 for x in attached if x['where'] == k)}" for k in ("rough", "call sheet", "owner cleanup")))


if __name__ == "__main__":
    main()
