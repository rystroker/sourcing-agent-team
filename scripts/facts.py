#!/usr/bin/env python3 -I
"""One home for the facts every script must agree on (PLAN.md section 1; Ryan, 2026-12-02: "yes, build it").

  window(row, today, plat_on)  is this project in its call window?  -> (group, sort_key, verdict)
  builder_window(groups)       the builder's window over all its projects: "in window" | "infill" | "not in a window"
  is_held(name)                a held name (a bare LLC / LP not yet mapped to a builder, or not a builder at all)
  reachable(company_id, ...)   a phone OR an email on record for a contact who is not Disqualified (Ryan, 2026-11-29/30)
  rough_members(date)          who is in each rep's Rough: the newest day's view (runs/<date>/rough-state.json); the record is the funnel log (step 6)

The window lengths live in rules/prioritization.json `call_window`; no script carries its own copy
(scripts/check_alignment.py fails if one returns). Stdlib only.

    python3 -I scripts/facts.py --self-test
"""
import csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))


def metro_of(county):
    """County -> metro: rules/prioritization.json geography.metro_by_county (one home; lead_triage, load_approved)."""
    return RULES["geography"]["metro_by_county"].get((county or "").strip(), (county or "").strip())


US_STATES = {"alabama": "AL", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO", "florida": "FL",
             "georgia": "GA", "illinois": "IL", "indiana": "IN", "kentucky": "KY", "louisiana": "LA", "maryland": "MD",
             "mississippi": "MS", "missouri": "MO", "new york": "NY", "north carolina": "NC", "ohio": "OH", "oklahoma": "OK",
             "pennsylvania": "PA", "south carolina": "SC", "tennessee": "TN", "texas": "TX", "utah": "UT", "virginia": "VA",
             "washington": "WA", "west virginia": "WV", "new jersey": "NJ", "new mexico": "NM", "nevada": "NV", "michigan": "MI",
             "delaware": "DE", "district of columbia": "DC", "wisconsin": "WI", "minnesota": "MN", "iowa": "IA", "kansas": "KS"}


def state_code(v):
    """HubSpot's company state (a name like "North Carolina", or "NC") -> two letters, or "" when unknown."""
    v = (v or "").strip()
    return v.upper() if len(v) == 2 else US_STATES.get(v.lower(), "")


def state_of(metro, county=""):
    """Two-letter state: a county listed in loan_screen.state_by_county first (York, Lancaster, Chester are SC), else the
    metro's state (loan_screen.state_by_metro). One home (load_approved, release_creates)."""
    ls = RULES["loan_screen"]
    return ls.get("state_by_county", {}).get((county or "").strip()) or ls.get("state_by_metro", {}).get((metro or "").strip(), "")


def building_share():
    """The share of a project's lots permitted (or sold) at which it is already building: rules/prioritization.json, the
    "Building homes" tier's max_permitted_share. One home (lead_triage, facts.place, prioritize read the same value)."""
    for t in RULES.get("tiers", []):
        for m in t.get("match_any", []):
            if "Building homes" in (m.get("stage") or []) and m.get("max_permitted_share") is not None:
                return float(m["max_permitted_share"])
    raise SystemExit("rules/prioritization.json: no max_permitted_share on the Building homes tier")
CW = RULES["call_window"]
PLAT_TO_PERMIT, PLAN_TO_APPROVAL, LEAD, STALE = (CW["plat_to_first_permit_days"], CW["plan_to_approval_days"],
                                                 CW["lead_days"], CW["stale_days"])
PLAT_LEAD = CW.get("plat_lead_days", LEAD)   # Ryan 2026-12-09 "b": the plat window opens at recording
REVIEW_TO_RECORD = CW["plat_review_to_record_days"]
SCHED = CW.get("scheduled_decision", {})   # Ryan 2026-12-09: a scheduled vote is a checkpoint inside the window
GROUPS = {1: "In the window", 2: "Just past, nothing started (under 12 months)", 3: "Open, building lot by lot",
          4: "Not yet open, or between windows", 5: "Outside any window (triage only)"}
IN_WINDOW = {1, 2, 4}   # groups that count as "in window" for the refill and the loan screen (Ryan, 2026-11-30 / 12-01)
INFILL = {3}


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return int(float(str(v).strip()))
    except (TypeError, ValueError):
        return None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


_REG = None
_r_norm = None


def bkey(name, hubspot_id=None):
    """The one builder join key (Ryan, 2026-12-08, one identity): the registry's builder_id (data/registry/builders.csv,
    scripts/registry.py), else the normalized name for a builder not yet registered. Every builder join uses this."""
    global _REG, _r_norm
    if _REG is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # registry.py sits beside this file
        import registry as _r
        _REG, _r_norm = _r.Registry(), _r.norm
    return _REG.resolve(name, hubspot_id) or "n:" + _r_norm(name)


# ---------------------------------------------------------------- the call window
def _full_snaps():
    """Sheet snapshots that hold the Projects tab. A partial pull (e.g. data/sheet-2026-12-06, the lead tabs only) must not
    hide every plat date (it did on 2026-12-06: the board lost its plat dates and 12 builders changed groups)."""
    d = os.path.join(ROOT, "data")
    return sorted(x for x in os.listdir(d) if x.startswith("sheet-") and os.path.exists(os.path.join(d, x, "projects.csv"))) if os.path.isdir(d) else []


def plat_dates():
    """{(site_code, builder): plat recorded date} from the newest sheet snapshot. The call window for a platted,
    not-yet-building project reads this date only, never a lot-deed date (Ryan, 2026-11-29 and 2026-11-30)."""
    snaps = _full_snaps()
    out = {}
    if snaps:
        p = os.path.join(ROOT, "data", snaps[-1], "projects.csv")
        if os.path.exists(p):
            for r in rd(p):
                if "plat_recorded_on" in r:
                    out[(r.get("site_code", "").strip(), r.get("builder", "").strip())] = (r.get("plat_recorded_on") or "").strip()[:10]
        # Rows only on the consolidated tab (Dallas (new), new counties, ...) carry their own recorded plat date
        # (Ryan, 2026-12-23, approved Keenan's package item 2). Only a date whose plat_source says "Recorded"; never an
        # estimate, never over a Projects-tab date.
        for r in extra_project_rows(os.path.join(ROOT, "data", snaps[-1]), set()):
            key = (r.get("site_code", "").strip(), r.get("builder", "").strip())
            d = (r.get("plat_recorded_on") or "").strip()[:10]
            if key[1] and key not in out and _d(d) and (r.get("plat_source") or "").strip().startswith("Recorded"):
                out[key] = d
    return out


def _d(v):
    try:
        return dt.date.fromisoformat((v or "").strip()[:10])
    except ValueError:
        return None


def _plat(d, today, label):
    """The plat window from a recorded (or estimated) plat date d: recording to the typical first permit (plat_lead_days)."""
    age = (today - d).days
    opens, close = d + dt.timedelta(PLAT_TO_PERMIT - PLAT_LEAD), d + dt.timedelta(PLAT_TO_PERMIT)
    if today < opens:
        return 4, (0, (opens - today).days), f"{label}opens {opens}"
    if today <= close:
        return 1, (0, (close - today).days), f"{label}in the window, {(close - today).days} days to typical first permit"
    if age <= STALE:
        return 2, (0, age), f"{label}{(today - close).days} days past typical first permit, no permit on record"
    return 5, (7, age), f"{label}plat {age // 30} months old, nothing started"


# Ryan, 2026-12-25 ("B."): wording a run file or research note written before that day still holds, and what the page
# shows instead. Longer phrases first. Phrases only, never a bare name: a builder may be called Keenan.
OLD_WORDS = (
    # Ryan's own words and register lines shown on the page: the change is marked with brackets inside a quote
    ("any time Keenan uploads new leads", "any time [a lead upload adds] new leads"),
    ("Keenan will upload leads", "[a lead upload] will bring leads"),
    ("Keenan relaying Ryan", "[relayed] Ryan"),
    ("the new deals from Keenan", "the new deals from [the lead upload]"),
    ("to Trevor and Keenan how", "to Trevor and [Master Leads] how"),
    ("unti keenan gives us APN", "unti[l] [a lead upload] gives us APN"),
    ("Disregard Keenan's grades", "Disregard [the upload's] grades"),
    ("Use Keenan's confirmed", "Use [the upload's] confirmed"),
    # owners and verbs
    ("Matt, Keenan and Trevor own the load side", "Matt, Trevor and Master Leads own the load side"),
    ("go to Keenan for the parent-builder mapping", "go to Master Leads for the parent-builder mapping"),
    ("Keenan supplies data only", "The lead upload supplies data only"),
    ("Keenan confirms the builder on his sheet", "The county record confirms the builder"),
    ("Keenan confirms it on his sheet", "The county record confirms it"),
    ("Keenan says builder", "the upload says builder"),
    ("every metro Keenan uploads", "every metro in a lead upload"),
    ("Every Keenan upload", "Every lead upload"),
    ("Keenan uploads, the gates run", "a lead upload, then the gates run"),
    ("each batch Keenan adds", "each batch a lead upload adds"),
    ("when Keenan names the filer", "when a lead upload names the filer"),
    ("what Keenan left unclear", "what the upload left unclear"),
    ("until Keenan gives the APN", "until a lead upload gives the APN"),
    ("Keenan adds the APN", "a lead upload adds the APN"),
    ("Date the filing, Keenan", "Date the filing, Master Leads"),
    ("Waiting on Keenan", "Waiting on Master Leads"),
    ("waiting on Keenan", "waiting on Master Leads"),
    ("owner Keenan", "owner Master Leads"),
    ("Trevor and Keenan", "Trevor and Master Leads"),
    ("names Keenan", "names the lead data keeper"),
    ("email to Keenan, ", "Ryan's email, "),
    ("(list sent to Keenan)", "(on the data fix list)"),
    ("the list sent to Keenan", "the data fix list"),
    ("ask on Keenan's list", "ask on the data fix list"),
    ("(Keenan or the county record)", "(the county record or a lead upload)"),
    ("(Keenan, ", "(lead upload, "),
    ("research/keenan-handoff-mortgage-check-2026-12-01.md", "the mortgage-check handoff note"),
    # the lead data
    ("(Keenan's sheet, ", "("),
    ("per Keenan's sheet, ", "per "),
    ("county record (Keenan's sheet)", "county record"),
    ("county records (Keenan's sheet)", "county records"),
    ("county records via Keenan's sheet", "county records"),
    ("Medians from Keenan's sheet", "Medians from county records"),
    ("Builders on Keenan's sheet", "Builders on record"),
    ("Keenan's sheet notes (reference/keenan-sheet.md)", "Lead data notes"),
    ("Keenan's sheet, snapshot", "Lead data, snapshot"),
    ("Keenan's sheet snapshot", "Lead data snapshot"),
    ("Keenan's sheet as of", "Lead data as of"),
    ("Keenan's sheet (Signal Explorer)", "Signal Explorer"),
    ("Keenan's sheet / Signal Explorer", "Signal Explorer"),
    ("on Keenan's sheet", "on the county record"),
    ("Keenan's sheet", "county record"),
    ("Keenan's Projects & land tab", "Projects & land"),
    ("Keenan's Projects &amp; land tab", "Projects &amp; land"),
    ("Keenan's Projects & land", "Projects & land"),
    ("Keenan's Projects tab", "the Projects & land list"),
    ("Keenan's consolidated projects tab", "the consolidated projects list"),
    ("Keenan's consolidated projects list", "the consolidated projects list"),
    ("Keenan's Builders tab", "the Builders list"),
    # plats, grades and status
    ("returns when Keenan adds one", "returns when a lead upload carries one"),
    ("returns when Keenan adds", "returns when a lead upload carries"),
    ("until Keenan adds lat/long", "until a lead upload carries lat/long"),
    ("confirm with Keenan", "confirm on the county record"),
    ("disagrees with Keenan", "disagrees with the upload"),
    ("agrees with Keenan", "agrees with the upload"),
    ("disagree with Keenan", "disagree with the upload"),
    ("agree / disagree with Keenan", "agree / disagree with the upload"),
    ("Keenan: confirmed", "upload: confirmed"),
    ("Keenan: probable", "upload: probable"),
    ("Keenan's plat: owner", "plat on record: owner"),
    ("Keenan's plat", "the plat on record"),
    ("window not graded by Keenan", "window not graded on the upload"),
    ("Keenan's builder_confidence 'confirmed' counts", "The upload's builder_confidence 'confirmed' counts"),
    ("Keenan's builder_confidence", "the upload's builder_confidence"),
    ("Keenan's own status", "the upload's own status"),
    ("Keenan's status", "the upload's status"),
    ("Keenan's stage", "the upload's stage"),
    ("Keenan's grade", "the upload's grade"),
    ("Keenan's reason", "the upload's reason"),
    ("Keenan's confirmed", "the upload's confirmed"),
    ("Keenan's lots", "the upload's lots"),
    ("Keenan's row", "the lead data row"),
    ("Keenan's call", "the upload's call"),
    ("Keenan's filing", "the upload's filing"),
    ("Keenan's target_fit", "the upload's target_fit"),
    ("Keenan's link", "the upload's link"),
    # the upload's lists
    ("any of Keenan's tabs", "any tab of the lead upload"),
    ("lead not on Keenan's tabs any more", "lead no longer on the lead upload"),
    ("Keenan's new project leads tab", "the lead upload"),
    ("Keenan's new-leads tab", "the lead upload"),
    ("Keenan's new leads", "new leads from the lead upload"),
    ("Keenan's held tab", "the upload's held list"),
    ("Keenan's lead tabs", "the lead upload"),
    ("Keenan's lead tab", "the lead upload"),
    ("Keenan's tabs", "the lead upload"),
    ("(Keenan's tab)", "(lead upload)"),
    ("Keenan's tab", "the lead upload"),
    ("Keenan's project list", "the project list"),
    ("on Keenan's list", "on the lead upload"),
    ("(Keenan's list)", "(lead upload)"),
    ("Keenan's source views", "the source views"),
    ("Keenan's Definitions", "the lead data definitions"),
    # the workbook, loads and research
    ("Keenan's Google workbook", "The Google workbook"),
    ("Keenan's workbook copy", "the stored workbook copy"),
    ("Keenan's workbook", "the lead data workbook"),
    ("Keenan's scraper", "the lead data scraper"),
    ("Keenan's load report", "the load report"),
    ("Keenan's load", "the lead data load"),
    ("Keenan's 2026-", "the 2026-"),
    ("Keenan's Jacksonville research", "Jacksonville research from the lead upload"),
    ("Keenan's Jacksonville upload", "the Jacksonville lead upload"),
    ("Keenan's 30 Nov sheet", "the 30 Nov lead data"),
    ("Keenan's 36", "the 36 uploaded"),
    ("Keenan's contact details", "Contact details"),
    ("Keenan's mortgage-check system", "the mortgage-check system"),
    ("Keenan's outcome capture", "the outcome capture"),
    ("Keenan's capture", "the closed-loop capture"),
    ("Keenan's closed-loop", "the closed-loop"),
    # stored loan notes and data dictionary text, as the generated reports show them
    ("Ryan or Keenan deciding", "Ryan or Master Leads deciding"),
    ("the legal entity name from Keenan", "the legal entity name from Master Leads"),
    ("which Keenan should confirm", "which Master Leads should confirm"),
    ("not confirmed by Keenan", "not confirmed on the upload"),
    ("Would settle it: Keenan confirms", "Would settle it: the county record confirms"),
    ("if Keenan can confirm", "if the county record can confirm"),
    ("tie from Keenan note", "tie from the upload's note"),
    ("Keenan's parcel list", "the upload's parcel list"),
    ("Keenan's own stage wording", "the upload's own stage wording"),
    ("Keenan's own words", "the upload's own words"),
    ("Keenan's own stage", "the upload's own stage"),
    ("Keenan's metro", "the upload's metro"),
    ("Keenan's lead_id", "the upload's lead_id"),
    ("Keenan's signal_date_basis", "the upload's signal_date_basis"),
    ("Keenan's `source` column", "the upload's `source` column"),
    ("where Keenan has none", "where the upload has none"),
    ("Keenan's lead lists", "the lead upload"),
    ("Keenan's S- code", "the county S- code"),
)
# the same phrase as a page may hold it: plain, HTML-escaped, curly, or inside a quoted script string
_APOSTROPHES = ("'", "&#x27;", "&#39;", "\u2019", "\\'")


def plain_words(text):
    """Old wording -> the words in force, phrases only (never a bare name). Safe on a plain string or a built page."""
    low = text.lower()
    if "keenan" not in low:
        return text
    for old, new in OLD_WORDS:
        for q in _APOSTROPHES if "'" in old else ("'",):
            text = text.replace(old.replace("'", q), new.replace("'", q))
    return text


def plain_tree(v):
    """plain_words over every string value of a nested list / dict, on a copy (keys and stored files untouched)."""
    if isinstance(v, str):
        return plain_words(v)
    if isinstance(v, (list, tuple)):
        return [plain_tree(x) for x in v]
    if isinstance(v, dict):
        return {k: plain_tree(x) for k, x in v.items()}
    return v


def _review(rv, today, filed):
    """Plat in review (Ryan's 2026-12-02 email to Keenan: "Plat in review: a construction loan is coming"): timed as a
    plat that records REVIEW_TO_RECORD days later (median on Keenan's sheet), labelled as an estimate."""
    est = rv + dt.timedelta(REVIEW_TO_RECORD)
    flag = " (review date equals the filing date: confirm on the county record)" if filed and filed == rv else ""
    g, k, v = _plat(est, today, f"plat in review {rv}{flag}, recording est. {est}: ")
    return g, k, v


_SCHED_CACHE = None


def _sched_what(basis):
    b = basis.lower()
    return ("Council vote" if "council" in b else "Commissioners Court" if "court" in b else
            "Commission vote" if "commission" in b else "Hearing" if "hearing" in b else "Vote" if "vote" in b else "On agenda")


def scheduled():
    """{site_code: (date, label)} for live new-lead rows whose only date is a scheduled decision: the newest sheet
    snapshot's new-leads.csv, signal_date_basis naming an agenda, hearing, council, commission, court or vote
    (rules/prioritization.json call_window.scheduled_decision). Site codes match scripts/new_leads.py (NL-...)."""
    global _SCHED_CACHE
    if _SCHED_CACHE is None:
        import hashlib
        _SCHED_CACHE = {}
        words = [w.lower() for w in SCHED.get("basis_words", [])]
        snaps = _full_snaps()
        p = os.path.join(ROOT, "data", snaps[-1], "new-leads.csv") if snaps else ""
        if words and p and os.path.exists(p):
            for l in rd(p):
                basis, d = (l.get("signal_date_basis") or ""), _d(l.get("signal_date"))
                if d and any(w in basis.lower() for w in words):
                    code = "NL-" + hashlib.md5((l.get("county", "") + "|" + l.get("project", "")).encode()).hexdigest()[:8].upper()
                    _SCHED_CACHE[code] = (d, _sched_what(basis))
    return _SCHED_CACHE


def _scheduled(sd, what, today):
    """The window around a scheduled decision: before_days ahead of it to after_days after it (the vote is a checkpoint)."""
    opens, close = sd - dt.timedelta(SCHED.get("before_days", LEAD)), sd + dt.timedelta(SCHED.get("after_days", LEAD))
    if today < opens:
        return 4, (0, (opens - today).days), f"{what.lower()} {sd}; opens {opens}"
    if today <= close:
        lead = f"{what.lower()} {sd}, in {(sd - today).days} days" if today < sd else f"{what.lower()} was {sd}"
        return 1, (0, (close - today).days), f"{lead}; in the window to {close}"
    if (today - sd).days <= STALE:
        return 2, (1, (today - close).days), f"{what.lower()} was {sd}; {(today - close).days} days past the window"
    return 5, (6, (today - sd).days), f"{what.lower()} was {sd}, over 12 months ago"


def extrapolate_on():
    """Ryan, 2026-12-11 ("always first use available Info to extrapolate, allowing the rep to work with what Is
    available"): rules intake.verify.one_funnel.extrapolate_missing_dates."""
    return bool(((RULES.get("intake", {}).get("verify", {}) or {}).get("one_funnel") or {}).get("extrapolate_missing_dates"))


def _est_approval(filed, today):
    """The approval date of a plan the sheet shows as approved but does not date: the first filing plus the county median
    from plan to approval (call_window.plan_to_approval_days), never later than today. None when off or no filing date."""
    if not (filed and extrapolate_on()):
        return None
    return min(filed + dt.timedelta(PLAN_TO_APPROVAL), today)


def _approved(d, today, tag=""):
    """A plan approved on d: AD&C typically closes at approval; the construction loan follows the plat."""
    age = (today - d).days
    if age <= STALE:
        return 2, (1, age), f"plan approved {d} ({age} days ago){tag}; AD&C typically closes at approval; plat not on record"
    return 5, (6, age), f"plan approved {d}, over 12 months ago{tag}; plat not on record"


def place(r, today):
    """(group, sort_key, verdict) for one candidate project. Four dated signals (Ryan's email to Keenan, 2026-12-02):
    plan filed, plan approved, plat in review, plat recorded. A project is timed from its latest dated step; a step
    with no date gives no window ("no date on record"), never a guess (Ryan, 2026-12-03: "a")."""
    d = _d(r.get("entered_date_iso"))
    rv = _d(r.get("plat_review_on"))
    lots = num(r.get("lots_n")) or num(r.get("lots")) or 0
    plan = "plan filed" in r.get("type", "")
    sch = scheduled().get((r.get("site_code") or "").strip()) if r.get("stage", "").strip() != "Building homes" else None
    if sch:
        return _scheduled(sch[0], sch[1], today)
    if r.get("stage", "").strip() == "Building homes":
        if d is None:
            return 5, (9, 0), "no date on record"
        age = (today - d).days
        hp, hs = num(r.get("homes_permitted")) or 0, num(r.get("homes_sold")) or 0
        started = max(hp, hs)
        if lots and started < building_share() * lots:
            return 3, (-(lots - started), age), f"open since {d}; {lots - started} of {lots} lots with no permit or sale"
        return 5, (5, age), f"over half started ({started} of {lots})"
    if plan:
        sub = (r.get("substage") or "").strip()
        if sub == "Plan approved":
            # Keenan's new-leads tab: the signal date of an approved lead IS the approval date. An AD&C loan typically
            # closes at approval; the construction loan follows the plat, whose date is not on record yet.
            if d is None:
                return 5, (8, 0), "no date on record: plan approved, approval date not on record"
            age = (today - d).days
            if age <= STALE:
                return 2, (1, age), f"plan approved {d} ({age} days ago); AD&C typically closes at approval; plat not on record"
            return 5, (6, age), f"plan approved {d}, over 12 months ago; plat not on record"
        if sub != "Plans in review":
            # approved on the main sheet (bonding, site work permitted): no approval date field on the sheet
            if rv:
                return _review(rv, today, d)
            est = _est_approval(d, today)
            if est:   # Ryan, 2026-12-11: "always first use available Info to extrapolate"
                return _approved(est, today, f" (est. from the {d} filing; {sub or 'plan approved'})")
            return 5, (8, 0), "no date on record: plan approved, approval date not on record"
        if d is None:
            return 5, (9, 0), "no date on record"
        age = (today - d).days
        opens, close = d + dt.timedelta(PLAN_TO_APPROVAL - LEAD), d + dt.timedelta(PLAN_TO_APPROVAL)
        if today < opens:
            return 4, (0, (opens - today).days), f"opens {opens}"
        if age > STALE:
            return 5, (6, age), f"in review over 12 months (filed {d})"
        if today <= close:
            return 1, (0, (close - today).days), f"in the window, {(close - today).days} days to typical approval"
        return 1, (1, age), f"still in review, {(today - close).days} days past typical approval"
    if d is not None:
        return _plat(d, today, "")
    if rv:
        return _review(rv, today, None)
    return 5, (9, 0), "no date on record"


def timing(r, today, plat_on=None):
    """(value 0-1 or None, window verdict): where the project sits in its call window, the factor that replaces
    recency in the priority score (Ryan, 2026-12-09, "a": rank by timing, the call window the reps see).
    1.0 in CALL NOW; ramps up to it before the window opens (floor opening_floor, over opening_ramp_days); falls to 0
    over late_zero_days past the window's end (a plan approved counts from its approval). None for Building homes
    (no window: the caller keeps recency). 0 when no date is on record or the filing is over 12 months old."""
    t = RULES["priority_score"].get("timing", {})
    g, _k, v = window(r, today, plat_on)
    if g == 3:
        return None, v
    if g == 5:
        return 0.0, v
    m = re.search(r"(\d+) days past", v) or re.search(r"plan approved \S+ \((\d+) days ago\)", v)
    if m:
        return round(max(0.0, 1 - int(m.group(1)) / t.get("late_zero_days", 365)), 2), v
    m = re.search(r"opens (\d{4}-\d{2}-\d{2})", v)
    if m:
        n = (dt.date.fromisoformat(m.group(1)) - today).days
        return round(max(t.get("opening_floor", 0.3), 1 - n / t.get("opening_ramp_days", 180)), 2), v
    return 1.0, v


_REVIEW_CACHE = None


def review_dates():
    """{(site_code, builder): plat review date} from the newest sheet snapshot (Keenan's plat_review_on column)."""
    global _REVIEW_CACHE
    if _REVIEW_CACHE is None:
        _REVIEW_CACHE = {}
        snaps = _full_snaps()
        if snaps:
            p = os.path.join(ROOT, "data", snaps[-1], "projects.csv")
            if os.path.exists(p):
                for r in rd(p):
                    v = (r.get("plat_review_on") or "").strip()[:10]
                    if v:
                        _REVIEW_CACHE[(r.get("site_code", "").strip(), r.get("builder", "").strip())] = v
    return _REVIEW_CACHE


def window(r, today, plat_on=None):
    """place() with the plat-date rule applied: a platted, not-yet-building row is dated by plat_recorded_on only."""
    key = (r.get("site_code", "").strip(), r.get("builder", "").strip())
    if plat_on is not None and not (r.get("plat_review_on") or "").strip():
        r = dict(r, plat_review_on=review_dates().get(key, ""))
    if plat_on and "plan filed" not in r.get("type", "") and r.get("stage", "").strip() != "Building homes":
        d = plat_on.get(key, "")
        r = dict(r, entered_date_iso=d if len(d) == 10 and d[4] == "-" else "")
    return place(r, today)


def financing_need(label, date_iso):
    """One timing per lead (Ryan, 2026-12-23: "go ahead and fix the timeline"; audit F34): the dated step -> when financing is
    needed, from the rules call_window medians. Written by the gate (gates.json row "timing"), read by every view.
    plat recorded + first permit; plat in review + recording + first permit; plan filed + approval; plan approved = at approval.
    -> {"label", "date", "need_on", "kind": "Construction" | "Development", "basis"} or None when no date is on record."""
    d = _d(date_iso or "")
    lab = (label or "").strip()
    if not (d and lab):
        return None
    cw = RULES["call_window"]
    low = lab.lower()
    kind = "Construction" if low.startswith("plat") else "Development"
    if low.startswith("plat recorded"):
        add, how = cw["plat_to_first_permit_days"], f"plat recorded {d} + {cw['plat_to_first_permit_days']} days (typical first permit)"
    elif low.startswith("plat"):
        add = cw["plat_review_to_record_days"] + cw["plat_to_first_permit_days"]
        how = f"plat in review {d} + {cw['plat_review_to_record_days']} days to record + {cw['plat_to_first_permit_days']} days (typical first permit)"
    elif low.startswith("plan filed"):
        add, how = cw["plan_to_approval_days"], f"plan filed {d} + {cw['plan_to_approval_days']} days (typical approval)"
    else:
        add, how = 0, f"{lab} {d}: development financing is needed at approval"
    need = d + dt.timedelta(days=add)
    return {"label": lab, "date": d.isoformat(), "need_on": need.isoformat(), "kind": kind,
            "basis": f"Estimate, not a recorded date: {how} = {need.isoformat()}. Medians from county records"}


def need_step(r, today, plat_on=None):
    """(label, date) of the dated step the Timely gate times a project row from: window()'s inputs, place()'s order
    (plan approved / plan filed / plat in review / plat recorded). ("", "") when none is on record or it is building."""
    key = (r.get("site_code", "").strip(), r.get("builder", "").strip())
    if plat_on is not None and not (r.get("plat_review_on") or "").strip():
        r = dict(r, plat_review_on=review_dates().get(key, ""))
    if plat_on and "plan filed" not in r.get("type", "") and r.get("stage", "").strip() != "Building homes":
        v = plat_on.get(key, "")
        r = dict(r, entered_date_iso=v if len(v) == 10 and v[4] == "-" else "")
    if r.get("stage", "").strip() == "Building homes":
        return "", ""
    d, rv = _d(r.get("entered_date_iso")), _d(r.get("plat_review_on"))
    if "plan filed" in r.get("type", ""):
        sub = (r.get("substage") or "").strip()
        if sub == "Plan approved":
            return ("Plan approved", d.isoformat()) if d else ("", "")
        if sub != "Plans in review":
            if rv:
                return "Plat in review", rv.isoformat()
            est = _est_approval(d, today)
            return ("Plan approved (est.)", est.isoformat()) if est else ("", "")
        return ("Plan filed", d.isoformat()) if d else ("", "")
    if d:
        return "Plat recorded", d.isoformat()
    if rv:
        return "Plat in review", rv.isoformat()
    return "", ""
def loan_read_from(filed):
    """D-105 (Ryan, 2026-12-22: "Then read loans 3 months before the data and after"): the first recording date an Elementix
    loan check reads (its dateStart), = the project's filing date minus rules loan_screen.read_from_months_before_filing.
    One window for board rows, Radar leads and re-checks. "" when the filing date is not on record."""
    d = _d(filed) if isinstance(filed, str) else filed
    if not d:
        return ""
    m = int(RULES["loan_screen"]["read_from_months_before_filing"])
    y, mo = divmod(d.year * 12 + d.month - 1 - m, 12)
    mo += 1
    last = [31, 29 if (y % 4 == 0 and (y % 100 or y % 400 == 0)) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo - 1]
    return dt.date(y, mo, min(d.day, last)).isoformat()


def _mo(d):
    """The month of a dated step, through the app's one date formatter (scripts/ui_kit.py): 'Jul 2026'."""
    if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ui_kit
    return ui_kit.date(d.isoformat()[:7])


def latest_step(r, plat_on=None):
    """(kind, date or None) of the project's latest dated step, the same reading stage_label and window use:
    "plan in review", "plan approved", "plat in review", "platted", or "building"."""
    key = (r.get("site_code", "").strip(), r.get("builder", "").strip())
    d = _d(r.get("entered_date_iso"))
    rv = _d(r.get("plat_review_on")) or _d(review_dates().get(key, ""))
    if r.get("stage", "").strip() == "Building homes":
        return "building", d
    if "plan filed" in r.get("type", ""):
        sub = (r.get("substage") or "").strip()
        if sub == "Plans in review":
            return "plan in review", d
        if sub == "Plan approved":
            return "plan approved", d
        return ("plat in review", rv) if rv else ("plan approved", None)
    pd_ = _d((plat_on if plat_on is not None else plat_dates()).get(key, ""))
    if pd_:
        return "platted", pd_
    return ("plat in review", rv) if rv else ("platted", None)


def stage_label(r, today=None, plat_on=None):
    """The stage column on the board and the call sheets: the project's latest DATED step and its month, or
    "no date" only when no step has a date on Keenan's sheet (Ryan's four dates, email to Keenan 2026-12-02).
    Building rows return None (the callers show homes started)."""
    if r.get("stage", "").strip() == "Building homes":
        return None
    key = (r.get("site_code", "").strip(), r.get("builder", "").strip())
    d = _d(r.get("entered_date_iso"))
    rv = _d(r.get("plat_review_on")) or _d(review_dates().get(key, ""))
    if "plan filed" in r.get("type", ""):
        sub = (r.get("substage") or "").strip()
        if sub == "Plans in review":
            return f"Plan in review · filed {_mo(d)}" if d else "Plan in review · no date"
        if sub == "Plan approved":
            return f"Plan approved · {_mo(d)}" if d else "Plan approved · no date"
        return f"Plat in review · {_mo(rv)}" if rv else "Plan approved · no date"
    pd_ = _d((plat_on if plat_on is not None else plat_dates()).get(key, ""))
    if pd_:
        return f"Platted · {_mo(pd_)}"
    return f"Plat in review · {_mo(rv)}" if rv else "Platted · no date"


def builder_window(groups):
    g = set(groups)
    return "in window" if g & IN_WINDOW else ("infill" if g & INFILL else "not in a window")


# ---------------------------------------------------------------- held names
def held_names():
    """The newest held-name list (runs/*/launch/unmapped-entities.csv, the list sent to Keenan) plus rules/prioritization.json filters.held_names
    (names Ryan or a thread held by hand, each with its reason)."""
    out = {}
    hp = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "unmapped-entities.csv")))
    if hp:
        for r in rd(hp[-1]):
            out[bkey(r.get("entity_on_sheet", ""))] = "bare LLC / LP or not a builder, not yet mapped"
    p = os.path.join(ROOT, "rules", "prioritization.json")   # the one home for every rule (filters.held_names)
    if os.path.exists(p):
        for x in json.load(open(p, encoding="utf-8")).get("filters", {}).get("held_names", {}).get("held", []):
            out[bkey(x["name"])] = x.get("why", "held")
    # Bad leads (Ryan, 2026-12-18, "a"): a rep's report holds the builder from the refill and every list while Ryan
    # reviews it, and after he agrees; a disagree releases it to the Allocation Pool (scripts/bad_leads.py).
    try:
        import bad_leads as _BL
        import datetime as _dtm
        for name, why in _BL.held(_dtm.date.today().isoformat()).items():
            out.setdefault(bkey(name), why)
    except Exception:   # a missing or unreadable pull never stops a run; the Bad leads list says what it read
        pass
    out.pop("", None)
    out.pop("n:", None)
    return out



def held_by_ryan():
    """Only the names Ryan or a thread held by hand (rules/prioritization.json filters.held_names), each with its reason.
    These leave every list (Call List, Pool, HubSpot create plan). The list for Keenan (bare LLCs) stays visible on the
    Pool's held group so Keenan can map it; removing those would also empty the list that names them."""
    out = {}
    p = os.path.join(ROOT, "rules", "prioritization.json")
    if os.path.exists(p):
        for x in json.load(open(p, encoding="utf-8")).get("filters", {}).get("held_names", {}).get("held", []):
            out[bkey(x["name"])] = x.get("why", "held")
    out.pop("", None)
    return out

def is_held(name, held=None):
    return bkey(name) in (held if held is not None else held_names())


# ---------------------------------------------------------------- reachable
def contacts_on_record(phones_csv):
    """{company_id: (phone yes/no, email yes/no)} from the Call List's phones.csv (columns phone_on_record and, since
    2026-12-02, email_on_record; an older file has no email column and reads as no email)."""
    out = {}
    if phones_csv and os.path.exists(phones_csv):
        for r in rd(phones_csv):
            out[(r.get("hubspot_company_id") or "").strip()] = ((r.get("phone_on_record") or "").strip() == "yes",
                                                                (r.get("email_on_record") or "").strip() == "yes")
    return out


def lead_contact_rows(date=None):
    """-> ({builder name as on the tab: [rows]}, {builder: run date}) from Keenan's new-leads tab snapshots
    (runs/<d>/new-leads-contacts.csv, on or before `date`). Per builder, the newest snapshot that carries a phone or an
    email for it; else its newest rows. Ryan, 2026-12-11 ("Why are there projects in the allocation pool that don't have
    contact info?"): the Dec 11 snapshot came in with blank phones and emails for builders whose Dec 9-10 rows had them,
    and reading only the newest file dropped contacts already on record."""
    ps = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "new-leads-contacts.csv")))
    if date:
        ps = [p for p in ps if os.path.basename(os.path.dirname(p)) <= date]
    has = lambda r: any((r.get(c) or "").strip() for c in ("contact_1_phones", "contact_2_phones", "contact_1_emails", "contact_2_emails"))
    rows, when, good = {}, {}, set()
    for p in ps:   # oldest first; a newer snapshot replaces an older one unless it would drop a contact on record
        d, by = os.path.basename(os.path.dirname(p)), {}
        for r in rd(p):
            by.setdefault(r["builder"].strip(), []).append(r)
        for b, rs in by.items():
            if any(has(r) for r in rs) or b not in good:
                rows[b], when[b] = rs, d
                if any(has(r) for r in rs):
                    good.add(b)
    return rows, when


def lead_contacts(date=None):
    """{norm(builder): (phone, email)} from the newest runs/<date>/new-leads-contacts.csv (Keenan's new leads tab carries
    named contacts with phones and emails; they count as on record, Ryan 2026-12-02)."""
    out = {}
    for rs in lead_contact_rows(date)[0].values():
        for r in rs:
            k = bkey(r["builder"])
            ph = any((r.get(c) or "").strip() for c in ("contact_1_phones", "contact_2_phones"))
            em = any((r.get(c) or "").strip() for c in ("contact_1_emails", "contact_2_emails"))
            p0, e0 = out.get(k, (False, False))
            out[k] = (p0 or ph, e0 or em)
    return out


def reachable(company_id, on_record):
    """A phone or an email on record for a contact who is not Disqualified (Ryan, 2026-11-29: phone; 2026-11-30: "do the
    two without a phone number, have an email?  if so, they go on the list")."""
    ph, em = on_record.get((company_id or "").strip(), (False, False))
    return ph or em


# ---------------------------------------------------------------- who is in a Rough
# Systems plan step 6: the record is the funnel log (scripts/rough_events.py); runs/<date>/rough-state.json is the day's
# view, written by rough.py. Every script reads the Rough through these helpers, never by opening the file itself.
ROUGH_VIEW = "rough-state.json"


# Ryan, 2026-12-09: "Engaged should only be when the prospect has made an effort, a voicemail does not count"; a connected
# call counts ("Yes, a real conversation"). HubSpot's lifecycle stage alone never does (a workflow sets it on a voicemail).
EFFORT_CALLS = ("connected", "verified contact")


def is_effort(kind, direction, outcome):
    """True when this logged activity is the prospect's own effort: an inbound email or call, a connected call, a meeting."""
    k, d, o = (kind or "").lower(), (direction or "").lower(), (outcome or "").lower()
    if k == "meeting":
        return True
    if d == "in" and k in ("email", "call"):
        return True
    return k == "call" and any(o.startswith(c) for c in EFFORT_CALLS)


def efforts(date):
    """-> {bkey: sorted [dates]} of the prospect's efforts, from the newest builder history and Rough activity on or before
    `date` (runs/<d>/builder-history.csv, runs/<d>/rough-activity-hubspot.csv). Keyed by the registry's builder key."""
    out = {}
    for name in ("builder-history.csv", "rough-activity-hubspot.csv"):
        ps = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", name)) if os.path.basename(os.path.dirname(p)) <= date)
        if not ps:
            continue
        for r in csv.DictReader(open(ps[-1], encoding="utf-8")):
            if is_effort(r.get("kind"), r.get("direction"), r.get("outcome")) and (r.get("date") or "")[:10]:
                k = bkey(r.get("builder") or "", (r.get("company_id") or "").strip() or None)
                out.setdefault(k, set()).add(r["date"][:10])
    return {k: sorted(v) for k, v in out.items()}


def rough_view_path(date):
    """runs/<date>/rough-state.json (the day's view), whether or not it exists."""
    return os.path.join(ROOT, "runs", date, ROUGH_VIEW)


def rough_size():
    """Slots per rep in the Rough: rules daily_cap.hand_per_rep_per_loop, the one home (Ryan, 2026-12-10: 15 -> 25; 2026-12-21: 25 -> 40).
    Every page and script reads it here; none carries its own number."""
    return int(RULES["daily_cap"]["hand_per_rep_per_loop"])


def rough_state(date=None, exact=True, approved=False, before=False):
    """The Rough view as a dict, or None. exact: that day's view only; else the newest on or before date (before it,
    with before=True). approved: skip a view written when no allocation was approved."""
    if exact and date and not before:
        cands = [rough_view_path(date)]
    else:
        cands = sorted(glob.glob(os.path.join(ROOT, "runs", "*", ROUGH_VIEW)), reverse=True)
        if date:
            d_ = lambda p_: os.path.basename(os.path.dirname(p_))
            cands = [c for c in cands if (d_(c) < date if before else d_(c) <= date)]
    for c in cands:
        if os.path.exists(c):
            try:
                st = json.load(open(c, encoding="utf-8"))
            except ValueError:
                continue
            if approved and not st.get("approved"):
                continue
            return st
    return None


def rough_history(date=None):
    """[(day, Rough)] for every day the Rough changed, replayed from the funnel log (the record), oldest first."""
    import rough_events as RE
    ev = RE.FN.load()
    days = sorted({e["ts"] for e in ev if e.get("stage") == RE.STAGE and (not date or e["ts"] <= date)})
    return [(d, RE.replay(d, events=ev)) for d in days]


def rough_state_path(date=None):
    states = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "rough-state.json")))
    if date:
        states = [s for s in states if os.path.basename(os.path.dirname(s)) <= date]
    return states[-1] if states else None


_NOT_DELIVERABLE = re.compile(r"\((?!deliverable)[^)]*\)", re.I)


def has_contact(d):
    """A contact row in Keenan's two-contact shape (contact_1_phones ... contact_2_emails) holds a phone or an email. One home
    (load_approved, unlock_queue)."""
    return any((d.get(f"contact_{n}_{k}") or "").strip() for n in "12" for k in ("phones", "emails"))


def usable_contact(d):
    """A contact row the loader can place: a phone, or an email that passes email_ok. One home for "has a contact" in the
    lead chain (unlock_queue, load_approved, leads): a row whose only emails are flagged is NOT usable (Ryan, 2026-12-14
    audit: two definitions left Veer, JS Development and Famori stuck in Needs contact, never queued)."""
    ems = [e for n in "12" for e in (d.get(f"contact_{n}_emails") or "").split(";") if e.strip()]
    if ems:
        # Ryan, 2026-12-09: "this example is appropriately flagged and should not qualify as a validated contact": a row whose
        # emails are all flagged is bad contact info, even with a phone (load_approved.bad_contact)
        return any(email_ok(e) for e in ems)
    return any((d.get(f"contact_{n}_phones") or "").strip() for n in "12")


LOOKUPS = os.path.join(ROOT, "data", "registry", "contact-lookups.csv")
def builder_flags(date, root=None):
    """{bkey(builder): {"missing": ..., "evidence": ...}} for every builder the gate engine passed at the homebuilder gate
    with a flag (the short-term flagged pass; Ryan, 2026-12-21: "passes through more leads but with a flag to the reps
    what's missing"). One home for the rep card, the brief and the Radar: read from runs/<date>/gates.json, nothing
    recomputed. missing: "no website found" | "builder not confirmed"; evidence: what the records show."""
    p = os.path.join(root or ROOT, "runs", date, "gates.json")
    if not os.path.exists(p):
        # the morning's load step runs before today's gate run: read the newest earlier gate run, so a builder the
        # flagged pass let through yesterday is not held again for its missing website (2026-12-22: 12 approved leads
        # lost their HubSpot read-back this way and fell from the Pool to "Needs HubSpot")
        import glob as _g
        ps = sorted(q for q in _g.glob(os.path.join(root or ROOT, "runs", "*", "gates.json")) if q.split(os.sep)[-2] < date)
        p = ps[-1] if ps else p
    out = {}
    if os.path.exists(p):
        for r in json.load(open(p, encoding="utf-8")).get("rows", []):
            w = ((r.get("gates") or {}).get("homebuilder") or {}).get("why", "")
            if w.startswith("FLAG ") and r.get("builder"):
                miss, _, ev = w[5:].partition(" · ")
                out[bkey(r["builder"])] = {"missing": miss.split(":")[0].strip(), "evidence": ev.strip()}
    return out


LOOKUP_COLS = ["id", "builder", "date", "status", "note", "has_phone", "has_good_email", "on_file_check"]   # flags: yes / no / "" (not recorded); on_file_check: rules intake.contacts.on_file_check


def lookups(date):
    """{lead id: newest row} of data/registry/contact-lookups.csv on or before date: the outcome of each paid contact lookup
    (found / none_found / no_entity / no_officer / bad_email / cap). Statuses only, never a phone, email or name, so it is
    tracked in git and the cloud run sees it (Ryan, 2026-12-14 audit: a lookup that found nothing left no record)."""
    out = {}
    if os.path.exists(LOOKUPS):
        for r in csv.DictReader(open(LOOKUPS, encoding="utf-8")):
            if r["date"] <= date and (r["id"] not in out or r["date"] >= out[r["id"]]["date"]):
                out[r["id"]] = r
    return out


def _board_flags(date, _cache={}):
    """{company id: (phone, email)} from the newest board pull on or before date: does HubSpot hold a contact with a phone /
    with a deliverable email on the company (booleans only)."""
    if date not in _cache:
        out = {}
        bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if x.split(os.sep)[-3] <= date)
        for x in bp[-1:]:
            for k, v in json.load(open(x, encoding="utf-8")).items():
                if not k.startswith("_") and isinstance(v, dict) and v.get("hubspot_company_id"):
                    cs = v.get("contacts") or []
                    out[str(v["hubspot_company_id"])] = (any((c.get("phone") or "").strip() for c in cs),
                                                         any(email_ok(c.get("email") or "") for c in cs))
        _cache[date] = out
    return _cache[date]


def contact_state(lead, date, ex=None, led=None):
    """-> {"phone": bool, "email": bool, "src": [..]} for one lead: is there a usable phone, a deliverable email, and where from.
    ONE derivation (Ryan, 2026-12-14: "just show checkbox for phone number and/or email - show an icon for each if passed";
    systems review: the Radar column, the Needs views, the loader and the unlock queue read this, never their own copy).
    Sources, any of: Keenan's lead tab (lead phone / email), HubSpot (the board pull, by company id, then name), the tracked
    lookup ledger (data/registry/contact-lookups.csv has_phone / has_good_email), and the git-ignored Elementix file row `ex`
    when this machine has it. Booleans only: no number or address leaves this function."""
    ph, em, src = bool(lead.get("phone")), bool(lead.get("email")), []
    if ph or em:
        src.append("Keenan")
    cid = str(lead.get("hubspot_id") or "")
    hp, he = _board_flags(date).get(cid, (False, False)) if cid else (False, False)
    if not (hp or he) and in_hubspot(lead, date):
        hp, he = True, False   # a HubSpot contact we wrote (ledger) or one found by name: counted as reachable by phone
    if hp or he:
        src.append("HubSpot")
    ph, em = ph or hp, em or he
    r = (lookups(date) if led is None else led).get(lead.get("id"), {})
    lp, le = r.get("has_phone") == "yes", r.get("has_good_email") == "yes"
    if not (lp or le) and r.get("status") == "found" and not r.get("has_phone"):
        lp = le = True   # an older "found" row recorded before the flags existed (a usable contact by the rule then)
    if ex:
        lp = lp or any((ex.get(f"contact_{n}_phones") or "").strip() for n in "12")
        le = le or any(email_ok(e) for n in "12" for e in (ex.get(f"contact_{n}_emails") or "").split(";") if e.strip())
    if lp or le:
        src.append("Elementix")
    return {"phone": ph or lp, "email": em or le, "src": src}


def email_ok(e):
    """An email fit for outreach and the HubSpot email field: untagged, or tagged "(deliverable)". Any other tag (risky,
    unknown, employer) fails. One home (load_approved.bad_contact, release_creates)."""
    return bool((e or "").strip()) and not _NOT_DELIVERABLE.search(e)


def hubspot_contacts(date):
    """(company ids, builder keys) with a phone or email on a HubSpot contact, from the newest board pull on or before date
    (runs/<d>/launch/board-hubspot.json). One home for "a contact is already in HubSpot" (load_approved, unlock_queue)."""
    ids, keys = set(), set()
    bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if x.split(os.sep)[-3] <= date)
    for x in bp[-1:]:
        for k, v in json.load(open(x, encoding="utf-8")).items():
            if not k.startswith("_") and isinstance(v, dict) and any(c.get("phone") or c.get("email") for c in v.get("contacts") or []):
                ids.add(str(v.get("hubspot_company_id") or "")); keys.add(bkey(k, v.get("hubspot_company_id")))
    led = os.path.join(ROOT, "data", "hubspot-writes.csv")   # contacts this team wrote: ids only, read as keys
    if os.path.exists(led):
        for r in csv.DictReader(open(led, encoding="utf-8")):
            if r.get("op") in ("", "create_contact") and r.get("contact_ids") and r.get("status") in ("created", "verified"):
                ids.add(str(r.get("company_id") or "")); keys.add(bkey(r.get("builder") or "", r.get("company_id") or None))
    ids.discard("")
    return ids, keys


def in_hubspot(lead, date, _cache={}):
    """True when the lead's builder already has a HubSpot contact with a phone or email (by company id, then name)."""
    if date not in _cache:
        _cache[date] = hubspot_contacts(date)
    ids, keys = _cache[date]
    return str(lead.get("hubspot_id") or "") in ids or any(bkey(str(n)) in keys for n in (lead.get("builder"),) if n)


# ---------------------------------------------------------------- web presence
# Ryan, 2026-12-10 (from Ben, after Level Up Contracting declined): "builders with Gmail addresses and no website should be
# deprioritized". A FACT that lowers rank inside a group, never a gate: it never holds or drops a lead. Only the verdict and
# the kind of source are kept; the email and domain text are read in memory and never written anywhere.
WEB = RULES["intake"]["web_presence"]
WEB_KINDS = ("yes", "no", "unknown")
_WEB_CACHE = {}


def _dom(v):
    """The bare domain of an email or a HubSpot domain field, lower case ("" when none)."""
    t = re.search(r"\[email:([a-z0-9.-]+):[0-9a-f]{16}\]", (v or "").lower())
    if t:   # a redaction token (lib/pii.py, 2026-12-15) keeps the domain
        return re.sub(r"^www\.", "", t.group(1))
    v = re.sub(r"\(.*?\)", " ", (v or "").strip().lower()).strip()
    v = v.split("@")[-1] if "@" in v else re.sub(r"^[a-z]+://", "", v)
    v = re.sub(r"^www\.", "", v.split("/")[0]).strip(" .;,<>")
    return v if "." in v else ""


def _newest_on(paths, date):
    ok = [p for p in sorted(paths) if not date or re.search(r"(\d{4}-\d{2}-\d{2})", p).group(1) <= date]
    return ok[-1] if ok else None


def _web_sources(date):
    """(company id -> domain, builder key -> [contact email domains]) from the newest HubSpot companies pull and lookup and
    the newest sheet new-leads tab on or before date. Held in memory only."""
    if date in _WEB_CACHE:
        return _WEB_CACHE[date]
    co = {}
    lk = os.path.join(ROOT, "data", "registry", "hubspot-lookup.csv")
    for p in ([lk] if os.path.exists(lk) else []) + [x for x in [_newest_on(glob.glob(os.path.join(ROOT, "data", "hubspot", "companies-*.csv")), date)] if x]:
        for r in rd(p):
            i = (r.get("hs_object_id") or r.get("company_id") or "").strip()
            if i and r.get("verdict") != "wrong":
                co[i] = _dom(r.get("domain")) or co.get(i, "")
    em = {}
    sp = _newest_on(glob.glob(os.path.join(ROOT, "data", "sheet-*", "new-leads.csv")), date)
    # Ryan, 2026-12-11: a newer snapshot with blank contacts never erases emails on record (lead_contact_rows: per builder,
    # the newest snapshot that carries its contacts), so "no data" means no data, not a blank day
    for r in (rd(sp) if sp else []) + [x for rs in lead_contact_rows(date)[0].values() for x in rs]:
        ds = [_dom(e) for c in ("contact_1_emails", "contact_2_emails") for e in (r.get(c) or "").split(";")]
        ds = [d for d in ds if d]
        if ds and (r.get("builder") or "").strip():
            em.setdefault(bkey(r["builder"]), []).extend(ds)
    _WEB_CACHE[date] = (co, em)
    return co, em


def _name_tokens(builder):
    """The distinctive words of a builder's name (rules intake.web_presence.name_generic_words dropped), 3+ letters."""
    gen = set(WEB.get("name_generic_words", []))
    return {w for w in re.findall(r"[a-z0-9]+", re.sub(r"\(.*?\)", " ", builder or "").lower()) if len(w) >= 3 and w not in gen}


def domain_names_builder(domain, builder):
    """True when an email domain carries the builder's name: 'lemaproperties.com' or 'lema-homes.com' for LEMA Properties;
    'urologix.com' is not (Ryan, 2026-12-11, "a": an employer's domain is not the builder's website)."""
    label = re.sub(r"[^a-z0-9]", "", (domain or "").lower().split(".")[0])
    toks = _name_tokens(builder)
    if not label or not toks:
        return False
    return any(t in label for t in toks) or "".join(sorted(toks, key=(builder or "").lower().find)) in label


def web_verdict(company_domains, email_domains, freemail=None, builder=None):
    """-> (yes / no / unknown, source kind). yes: a non-freemail domain on the company, or a contact email domain that
    names the builder (rules intake.web_presence.email_domain_must_name_builder; Ryan, 2026-12-11, "a"). no: only
    freemail addresses and no company domain. unknown: no data, or only email domains that do not name the builder
    (an employer's): the builder is queued for a web lookup. The pure rule; web_presence() feeds it."""
    free = set(freemail if freemail is not None else WEB["freemail"] + WEB.get("isp_domains", []))
    cd, ed = [d for d in company_domains if d], [d for d in email_domains if d]
    if any(d not in free for d in cd):
        return "yes", "hubspot domain"
    biz = [d for d in ed if d not in free]
    must = WEB.get("email_domain_must_name_builder") and builder is not None
    if any((not must) or domain_names_builder(d, builder) for d in biz):
        return "yes", "contact email"
    if biz:
        return "unknown", "contact email: domain not the builder's"
    if ed or cd:
        return "no", "contact email" if ed else "hubspot domain"
    return "unknown", "no data"


def web_presence(builder, hubspot_id=None, date=None):
    """-> (value, source_kind) for one builder: value yes / no / unknown; source_kind hubspot domain / contact email / no data.
    The builder's HubSpot companies come through the registry (scripts/registry.py resolve); contact emails from Keenan's
    new-leads tab (newest data/sheet-*/new-leads.csv). Freemail list: rules/prioritization.json intake.web_presence."""
    co, em = _web_sources(date)
    bkey(builder or "")   # loads the registry
    bid = _REG.resolve(builder, hubspot_id)
    ids = {h for h in ((_REG.get(bid).get("hubspot_company_ids") or "").split("|") if bid else []) if h}
    if hubspot_id:
        ids.add(str(hubspot_id))
    keys = {bkey(builder or "", hubspot_id), bkey(builder or "")}
    return web_verdict([co.get(i, "") for i in ids], [d for k in keys for d in em.get(k, [])], builder=builder or "")


WEB_LOOKUPS = os.path.join(ROOT, "data", "registry", "web-lookups.csv")


def web_lookups(path=None):
    """{bkey: ledger row} from data/registry/web-lookups.csv (the one writer: scripts/web_lookup.py). Each row answers
    site_found / is_builder / legit (yes / no / unknown) with the URL read (Ryan, 2026-12-11: "Web presence", D-020)."""
    p = path or WEB_LOOKUPS
    out = {}
    for r in (rd(p) if os.path.exists(p) else []):
        k = (r.get("builder_id") or "").strip() or (bkey(r["builder"]) if (r.get("builder") or "").strip() else "")
        if k:
            out[k] = r
    return out


def web_status(builder, hubspot_id=None, date=None, lookups=None, known=False):
    """-> (value, source, hold, url). Web presence, a check inside gate 2 (Real homebuilder):
       pass  known to us (a HubSpot relationship), a company email or domain, or a lookup with site, builder and legit all yes;
       hold  a complete lookup with any "no" AND no company email (only personal or ISP addresses, or none) -> Ryan's
             "Needs review: web presence";
       wait  no lookup yet (or incomplete): never held on a guess; the builder is queued for a lookup."""
    v, src = web_presence(builder, hubspot_id, date)
    if known:
        return ("yes" if v == "yes" else v), "known to us (HubSpot relationship)", False, ""
    r = (web_lookups() if lookups is None else lookups).get(bkey(builder or ""))
    # Ryan, 2026-12-14 ("a", the re-check): a lookup that searched and could not confirm a site of its own records site
    # "unknown". It is never a hold on its own (never held on a guess); "not a homebuilder" still holds
    if r and (r.get("site_found") or "").lower() == "unknown":
        if (r.get("is_builder") or "").lower() == "no" and v != "yes":
            return "no", "web lookup: not a homebuilder", True, r.get("url") or ""
        return v, ("checked: no website of its own confirmed" if v != "yes" else src), False, r.get("url") or ""
    if not r or (r.get("site_found") or "").lower() not in ("yes", "no"):
        return v, src, False, ""
    site, isb, legit = ((r.get(k) or "").lower() for k in ("site_found", "is_builder", "legit"))
    url = r.get("url") or ""
    if site == "yes" and isb == "yes" and legit == "yes":
        return "yes", "web lookup", False, url
    failed = site == "no" or isb == "no" or legit == "no"
    why = "web lookup: " + ("no website found" if site == "no" else "not a homebuilder" if isb == "no" else "does not look legitimate" if legit == "no" else "incomplete")
    return ("no" if failed else v), why, failed and v != "yes", url


def web_gated(approved_at):
    """True when an approval falls under the web gate (rules intake.web_presence.gate_from): earlier approvals keep the path
    they were approved under, so no lead already in the Pool or with a rep is pulled back."""
    g = WEB.get("gate_from") or ""
    return bool(g) and (approved_at or "9999")[:10] >= g


def web_gate(builder, hubspot_id=None, date=None, lookups=None, override=False):
    """-> (state, why, url) for an approved Radar lead, the step before its loan check (Ryan, 2026-12-14: "the web presence
    check should happen before the loan check"). One home (web_lookup, unlock_queue, load_approved, the Radar column):
       pass  a company email or domain, or a lookup with site, builder and legit all yes, or Ryan released it anyway;
       hold  a complete lookup with a "no" and no company email -> "Needs review: web presence" (no loan check, no paid contact);
       wait  no complete lookup yet -> looked up now; never held on a guess (expert panel, D-020)."""
    if override:
        return "pass", "released by Ryan after review", ""
    v, why, hold, url = web_status(builder, hubspot_id, date, lookups)
    if hold:
        return "hold", why, url
    if v == "yes":
        return "pass", why, url
    if why.startswith("checked"):
        return "wait", why, url   # looked up, unclear: shown as a yield sign on the Radar, not looked up again until relook_days
    return "wait", "not checked yet" + (" (personal email only)" if v == "no" else ""), url


def entity_name_flag(name):
    """The board's flag for a builder known only by its legal entity name (Ryan, 2026-12-11, leads call: SPVs like
    "BUILD RALEIGH, LLC" are traced to a parent by the sales manager before reps see them; D-019). Rules intake.entity_name."""
    en = RULES["intake"].get("entity_name") or {}
    return en.get("flag", "") if en and re.search(en["suffix_pattern"], (name or "").strip(), re.I) else ""


def mark_personal_emails(contacts, web_value):
    """Notes a contact whose email is on a personal domain (intake.web_presence.freemail) when the builder has a company
    domain (Ryan, 2026-12-11, leads call: Gmail addresses where the builder has company email). A builder with no company
    domain keeps its freemail address un-noted: that is their real email (JSJ Builders). Returns the same list."""
    if web_value != "yes":
        return contacts
    free, note = set(WEB["freemail"]), WEB.get("personal_email_note", "personal email")
    for k in contacts or []:
        em = str(k.get("email") or "")
        # a redacted email ("[email:<domain>:<hash>]", lib/pii.py) keeps its domain: the note is the same before and after
        # redaction, so a rebuild from committed files equals the refresh's build (Format publish data proof, 2026-12-18)
        tok = re.match(r"\[email:([a-z0-9.-]+):[0-9a-f]{16}\]$", em.strip())
        dom = tok.group(1) if tok else em.rsplit("@", 1)[-1].strip().lower()
        if ("@" in em or tok) and dom in free:
            k["email_note"] = note
    return contacts


def web_last(value):
    """Sort key inside a group: 1 for a builder with no website (intake.web_presence.effect "sort last within group"), else 0."""
    return 1 if WEB.get("effect") == "sort last within group" and value == "no" else 0


def rough_members(date=None):
    """{rep_tag: [slot dict, ...]} for filled slots, in slot order, from the newest rough-state.json on or before date."""
    st = rough_state(date, exact=False)
    if not st:
        return {}
    return {tag: sorted([s for s in r.get("slots", []) if s.get("status") == "filled"], key=lambda s: s.get("slot", 0))
            for tag, r in (st.get("reps") or {}).items()}


def arms_rows(date):
    """cadence-arms.csv rows written from the Rough state, so the Scoreboard's split test sees every Rough builder."""
    names = {"ben": "Ben Conte", "mike": "Michael Lipman"}
    out = []
    for tag, slots in rough_members(date).items():
        for s in slots:
            out.append({"date_assigned": s.get("entered") or s.get("loop_start") or date, "rep": names.get(tag, tag),
                        "position_in_hand": s.get("slot"), "builder": s["builder"], "project": s.get("project", ""),
                        "hubspot_company_id": s.get("company_id") or "not in HubSpot", "arm": s.get("arm", ""),
                        "refill": "yes" if s.get("refill") else "no", "source": "runs/<date>/rough-state.json (scripts/facts.py)"})
    return out


def self_test():
    t = dt.date(2026, 12, 2)
    ok = True
    def eq(a, b, what):
        nonlocal ok
        if a != b:
            ok = False
            print("FAIL", what, a, "!=", b)
    pl = {"type": "plat recorded", "stage": "Platted", "site_code": "X", "builder": "B"}
    eq(timing(dict(pl, entered_date_iso=(t - dt.timedelta(30)).isoformat()), t, {("X", "B"): (t - dt.timedelta(30)).isoformat()})[0], 1.0, "timing: plat in CALL NOW = 1.0")
    eq(timing(dict(pl, entered_date_iso=""), t, {("X", "B"): ""})[0], 0.0, "timing: no plat date on record = 0")
    late = timing(dict(pl), t, {("X", "B"): (t - dt.timedelta(PLAT_TO_PERMIT + 73)).isoformat()})[0]
    eq(late, 0.8, "timing: 73 days past the window = 0.8")
    sd = t + dt.timedelta(6)
    eq(_scheduled(sd, "Council vote", t)[0], 1, "6 days before a scheduled vote: in the window")
    eq(_scheduled(sd, "Council vote", sd + dt.timedelta(30))[0], 1, "30 days after the vote: still in the window (checkpoint, not the end)")
    eq(_scheduled(sd, "Council vote", sd + dt.timedelta(SCHED.get("after_days", 90) + 1))[0], 2, "past after_days: just past")
    eq(_scheduled(t + dt.timedelta(200), "Hearing", t)[0], 4, "a vote 200 days out: not open yet")
    plat = {"type": "plat recorded", "stage": "Platted", "entered_date_iso": (t - dt.timedelta(PLAT_TO_PERMIT - PLAT_LEAD + 1)).isoformat()}
    eq(place(plat, t)[0], 1, "plat inside its window")
    eq(window(dict(plat, site_code="X", builder="B"), t, {("X", "B"): ""})[0], 5, "plat date blank means no date, never a deed date")
    eq(place({"type": "plan filed", "stage": "", "substage": "Bonding / platting lots", "entered_date_iso": "2026-01-01"}, t)[0], 5,
       "plan approved with no dated later step: no date on record")
    rv = (t - dt.timedelta(REVIEW_TO_RECORD + PLAT_TO_PERMIT - PLAT_LEAD + 1)).isoformat()
    eq(place({"type": "plan filed", "stage": "", "substage": "Bonding / platting lots", "entered_date_iso": "2025-01-01",
              "plat_review_on": rv}, t)[0], 1, "plat in review times the project")
    eq(place({"type": "plat recorded", "stage": "Platted", "entered_date_iso": "", "plat_review_on": rv}, t)[0], 1,
       "undated plat with a review date is timed from the review")
    eq(place({"type": "plan filed", "stage": "", "substage": "Plan approved", "entered_date_iso": "2026-06-01"}, t)[0], 2,
       "dated approval (new-leads tab) within 12 months")
    eq(place({"type": "plan filed", "stage": "", "substage": "Plan approved", "entered_date_iso": "2025-03-20"}, t)[0], 5,
       "dated approval over 12 months ago")
    eq(builder_window([5, 3]), "infill", "infill")
    eq(builder_window([5, 2]), "in window", "just past counts as in window")
    eq(reachable("1", {"1": (False, True)}), True, "email alone is reachable")
    eq(reachable("2", {"2": (False, False)}), False, "neither")
    eq(is_held("Rock Service Station, LLC", {bkey("Rock Service Station LLC"): "x"}), True, "held name (keys are builder keys)")
    fm = ["gmail.com", "yahoo.com"]
    eq(web_verdict(["acme.com"], ["gmail.com"], fm), ("yes", "hubspot domain"), "web: a company domain is a website")
    eq(web_verdict([""], ["gmail.com", "acmehomes.com"], fm), ("yes", "contact email"), "web: one business email is a website")
    eq(web_verdict([""], ["gmail.com", "urologix.com", "laborie.com"], fm, builder="LEMA Properties LP"),
       ("unknown", "contact email: domain not the builder's"), "web: an employer's domain is not the builder's site (LEMA)")
    eq(web_verdict([""], ["lemaproperties.com"], fm, builder="LEMA Properties LP"), ("yes", "contact email"), "web: a domain naming the builder")
    eq(web_verdict([""], ["acmehomes.com"], fm, builder="Acme Homes"), ("yes", "contact email"), "web: acmehomes.com names Acme Homes")
    eq(web_verdict([], ["gmail.com", "yahoo.com"], fm), ("no", "contact email"), "web: only freemail, no company domain")
    eq(web_verdict(["gmail.com"], [], fm), ("no", "hubspot domain"), "web: a freemail company domain")
    eq(web_verdict([""], [], fm), ("unknown", "no data"), "web: no data")
    eq(_dom("Jo@acme.test (deliverable)"), "acme.com", "web: email domain, tag dropped")
    eq(_dom("https://www.acme.com/about"), "acme.com", "web: HubSpot domain field")
    eq(web_last("no") - web_last("unknown"), 1, "web: no sorts last, unknown does not")
    eq(web_presence("Nonexistent Builder Zzq", None, "1900-01-01"), ("unknown", "no data"), "web: no data on record")
    fn = financing_need("Plat recorded", "2026-07-28")
    eq((fn["kind"], fn["need_on"]), ("Construction", (dt.date(2026, 7, 28) + dt.timedelta(days=RULES["call_window"]["plat_to_first_permit_days"])).isoformat()),
       "F34: a recorded plat is Construction, needed at the typical first permit")
    eq(financing_need("Plan filed", ""), None, "F34: no date, no timing")
    eq(need_step({"type": "Project (subdivided)", "stage": "Lots planned or platted, no homes started", "entered_date_iso": "2026-07-28"}, t),
       ("Plat recorded", "2026-07-28"), "F34: a subdivided project is timed from its plat (as the Timely gate does)")
    eq(need_step({"type": "Project (plan filed)", "substage": "Plans in review", "entered_date_iso": "2026-11-01"}, t),
       ("Plan filed", "2026-11-01"), "F34: a plan in review is timed from its filing")
    eq(need_step({"stage": "Building homes", "entered_date_iso": "2026-01-01"}, t), ("", ""), "F34: building has no financing timing")
    _m = int(RULES["loan_screen"]["read_from_months_before_filing"])
    if _m == 3:
        eq(loan_read_from("2026-05-31"), "2026-02-28", "D-105: 3 months before, clamped to the month's last day")
        eq(loan_read_from("2026-02-10"), "2025-11-10", "D-105: across a year")
    eq(loan_read_from(""), "", "D-105: no filing date, no window")
    # Ryan, 2026-12-25 ("A"): old wording is reworded on a page's copy, phrases only
    eq(plain_words("on Keenan's sheet; Keenan&#x27;s tab; Keenan Homes; keenan_window"),
       "on the county record; the lead upload; Keenan Homes; keenan_window", "plain words: phrases only, escaped too")
    eq(plain_words("Plat recorded (Keenan's sheet, Wake County record); per Keenan's sheet, Gaston County record"),
       "Plat recorded (Wake County record); per Gaston County record", "plain words: the old source label of a why line")
    eq(plain_tree({"Keenan's sheet": ["(list sent to Keenan)", 3]}), {"Keenan's sheet": ["(on the data fix list)", 3]},
       "plain tree: values reworded, keys kept")
    print("facts self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv else 0)


# Tabs whose rows the lead steps already read by name. A row in the consolidated file from any OTHER tab (Keenan's new
# tabs, e.g. "Dallas (new)", "new counties (2026-12-20)") is a project the old readers never saw; it is read as a
# Projects & land row (Ryan, 2026-12-20: "yes" to the patch; the 36 leads Keenan added reached no step).
READ_TABS = ("Projects & land", "held leads", "just new project leads")


def extra_project_rows(snap_dir, have, keep_blank=False):
    """Rows of <snap_dir>/consolidated.csv from a tab no lead step reads, with a builder, not already in `have`
    (a set of (site_code, bkey(builder)) or ("land:"+project, bkey(builder))). Same columns as projects.csv.
    keep_blank (the gate engine only; audit 2026-12-21, D-091): a row with no builder is kept, so the engine holds it
    at "no company named" with a reason, never drops it without a row."""
    p = os.path.join(snap_dir, "consolidated.csv")
    if not os.path.exists(p):
        return []
    out, seen = [], set(have)
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if (r.get("source_tab") or "").strip() in READ_TABS or not ((r.get("builder") or "").strip() or keep_blank):
            continue
        site = (r.get("site_code") or "").strip()
        k = (site or "land:" + (r.get("project") or "").strip().lower(), bkey(r.get("builder") or ""))
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


# "Lots bought, no plat date" (Ryan, 2026-12-20, "c, allow the lead to go to the following checks and make sure the rep
# is aware of relevant detail"): a platted project whose plat date is not on record, with a lot purchase or first lot
# deed inside rules intake.gate_engine.lots_bought_no_plat.days and no home permit, passes Timely in its own group.
# The plat date field is never filled from the deed (the 2026-12-01 fix and D-073 stand).
_LB = {}


def _sheet_index():
    """{(site_code, bkey(builder)) and ("P", project lower, bkey): row} over the newest snapshot's projects + consolidated."""
    if "_" in _LB:
        return _LB["_"]
    idx = {}
    snaps = _full_snaps()
    if snaps:
        for f in ("projects.csv", "consolidated.csv"):
            p = os.path.join(ROOT, "data", snaps[-1], f)
            if os.path.exists(p):
                for r in rd(p):
                    if not (r.get("builder") or "").strip():
                        continue
                    b = bkey(r["builder"])
                    if (r.get("site_code") or "").strip():
                        idx.setdefault(((r.get("site_code") or "").strip(), b), r)
                    idx.setdefault(("P", (r.get("project") or "").strip().lower(), b), r)
    _LB["_"] = idx
    return idx


def lots_estimate(builder, project):
    """(n, basis) for a project with no lot count on record that carries an approved estimate, else None.
    Ryan, 2026-12-23 (approved Keenan's package item 5): when every other check passes and we're confident it is a good
    lead, an estimated lot count is allowed, always shown as "est. N lots" with its basis; the rep confirms it on the first
    call. Estimates live in rules intake.gate_engine.lot_estimates.file (project, builder, lots_est, basis)."""
    cfg = (RULES.get("intake", {}).get("gate_engine", {}) or {}).get("lot_estimates") or {}
    if not cfg.get("on"):
        return None
    if "est" not in _LB:
        p = os.path.join(ROOT, cfg["file"])
        _LB["est"] = {((r.get("project") or "").strip().lower(), bkey(r.get("builder") or "")): r
                      for r in (csv.DictReader(open(p, encoding="utf-8")) if os.path.exists(p) else [])}
    r = _LB["est"].get(((project or "").strip().lower(), bkey(builder or "")))
    try:
        n = int(r["lots_est"]) if r else 0
    except ValueError:
        n = 0
    return (n, (r.get("basis") or "").strip()) if n > 0 and (r.get("basis") or "").strip() else None


def lots_est_why(est):
    return f"est. {est[0]} lots ({est[1]}; the rep confirms on the first call)"


def lots_bought(site_code, builder, project, today, row=None):
    """(date, 'lot purchase'|'first lot deed') when the project qualifies for "Lots bought, no plat date", else None."""
    cfg = (RULES.get("intake", {}).get("gate_engine", {}) or {}).get("lots_bought_no_plat") or {}
    if not cfg:
        return None
    idx = _sheet_index()
    r = row or idx.get(((site_code or "").strip(), bkey(builder or ""))) or idx.get(("P", (project or "").strip().lower(), bkey(builder or "")))
    if not r:
        return None
    if _d(r.get("plat_recorded_on")) or (r.get("stage") or "").strip() in ("Building homes", "Building", "Stalled"):
        return None
    if any(_d(r.get(f)) for f in cfg.get("no_permit_fields", [])):
        return None
    names = {"latest_lot_purchase_on": "lot purchase", "first_lot_deed_on": "first lot deed"}
    best = None
    for f in cfg.get("fields", []):
        d = _d(r.get(f))
        if d and 0 <= (today - d).days <= int(cfg.get("days") or 0) and (best is None or d > best[0]):
            best = (d, names.get(f, f))
    return best


def lots_bought_why(lb):
    """The one line the Radar and the rep read: what the county shows and what to confirm."""
    d, kind = lb
    cfg = RULES["intake"]["gate_engine"]["lots_bought_no_plat"]
    return f"{cfg['label']}: {kind} {d.isoformat()} on the county record; no plat date and no home permit on record (confirm the lots are finished)"
