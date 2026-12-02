#!/usr/bin/env python3 -I
"""One home for the facts every script must agree on (PLAN.md section 1; Ryan, 2026-12-02: "yes, build it").

  window(row, today, plat_on)  is this project in its call window?  -> (group, sort_key, verdict)
  builder_window(groups)       the builder's window over all its projects: "in window" | "infill" | "not in a window"
  is_held(name)                a held name (a bare LLC / LP not yet mapped to a builder, or not a builder at all)
  reachable(company_id, ...)   a phone OR an email on record for a contact who is not Disqualified (Ryan, 2026-11-29/30)
  rough_members(date)          who is in each rep's Rough: the newest runs/<date>/rough-state.json, the only home

The window lengths live in rules/prioritization.json `call_window`; no script carries its own copy
(scripts/check_alignment.py fails if one returns). Stdlib only.

    python3 -I scripts/facts.py --self-test
"""
import csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
CW = RULES["call_window"]
PLAT_TO_PERMIT, PLAN_TO_APPROVAL, LEAD, STALE = (CW["plat_to_first_permit_days"], CW["plan_to_approval_days"],
                                                 CW["lead_days"], CW["stale_days"])
GROUPS = {1: "In the window", 2: "Just past, nothing started (under 12 months)", 3: "Open, building lot by lot",
          4: "Not yet open, or between windows", 5: "Outside any window (triage only)"}
IN_WINDOW = {1, 2, 4}   # groups that count as "in window" for the refill and the loan screen (Ryan, 2026-11-30 / 12-01)
INFILL = {3}
TIMELY_ORDER = [1, 2, 4, 3, 5]   # most timely first: in the window, just past, plan approved / opening, infill, outside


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


# ---------------------------------------------------------------- the call window
def plat_dates():
    """{(site_code, builder): plat recorded date} from the newest sheet snapshot. The call window for a platted,
    not-yet-building project reads this date only, never a lot-deed date (Ryan, 2026-11-29 and 2026-11-30)."""
    snaps = sorted(d for d in os.listdir(os.path.join(ROOT, "data")) if d.startswith("sheet-")) if os.path.isdir(os.path.join(ROOT, "data")) else []
    out = {}
    if snaps:
        p = os.path.join(ROOT, "data", snaps[-1], "projects.csv")
        if os.path.exists(p):
            for r in rd(p):
                if "plat_recorded_on" in r:
                    out[(r.get("site_code", "").strip(), r.get("builder", "").strip())] = (r.get("plat_recorded_on") or "").strip()[:10]
    return out


def place(r, today):
    """(group, sort_key, verdict) for one candidate project, from its entered_date_iso as given."""
    try:
        d = dt.date.fromisoformat((r.get("entered_date_iso") or "").strip())
    except ValueError:
        return 5, (9, 0), "no date on record"
    age = (today - d).days
    lots = num(r.get("lots_n")) or num(r.get("lots")) or 0
    plan = "plan filed" in r["type"]
    if r["stage"].strip() == "Building homes":
        hp, hs = num(r.get("homes_permitted")) or 0, num(r.get("homes_sold")) or 0
        started = max(hp, hs)
        if lots and started * 2 < lots:
            return 3, (-(lots - started), age), f"open since {d}; {lots - started} of {lots} lots with no permit or sale"
        return 5, (5, age), f"over half started ({started} of {lots})"
    if plan:
        sub = (r.get("substage") or "").strip()
        if sub != "Plans in review":
            return 4, (1, age), f"plan approved ({sub.lower() or 'step not on record'}); construction window opens at the plat"
        opens, close = d + dt.timedelta(PLAN_TO_APPROVAL - LEAD), d + dt.timedelta(PLAN_TO_APPROVAL)
        if today < opens:
            return 4, (0, (opens - today).days), f"opens {opens}"
        if age > STALE:
            return 5, (6, age), f"in review over 12 months (filed {d})"
        if today <= close:
            return 1, (0, (close - today).days), f"in the window, {(close - today).days} days to typical approval"
        return 1, (1, age), f"still in review, {(today - close).days} days past typical approval"
    opens, close = d + dt.timedelta(PLAT_TO_PERMIT - LEAD), d + dt.timedelta(PLAT_TO_PERMIT)
    if today < opens:
        return 4, (0, (opens - today).days), f"opens {opens}"
    if today <= close:
        return 1, (0, (close - today).days), f"in the window, {(close - today).days} days to typical first permit"
    if age <= STALE:
        return 2, (0, age), f"{(today - close).days} days past typical first permit, no permit on record"
    return 5, (7, age), f"plat {age // 30} months old, nothing started"


def window(r, today, plat_on=None):
    """place() with the plat-date rule applied: a platted, not-yet-building row is dated by plat_recorded_on only."""
    if plat_on and "plan filed" not in r.get("type", "") and r.get("stage", "").strip() != "Building homes":
        d = plat_on.get((r.get("site_code", "").strip(), r.get("builder", "").strip()), "")
        r = dict(r, entered_date_iso=d if len(d) == 10 and d[4] == "-" else "")
    return place(r, today)


def builder_window(groups):
    g = set(groups)
    return "in window" if g & IN_WINDOW else ("infill" if g & INFILL else "not in a window")


def most_timely(builder, candidate_rows, today, plat_on=None):
    """The builder's most timely candidate project (Ryan, 2026-12-02: a Rough slot shows the builder's "most timely"
    project, not its lead project). Returns (row, group, verdict) or (None, None, None)."""
    best = None
    for r in candidate_rows:
        if r.get("builder") != builder or r.get("status", "candidate") != "candidate":
            continue
        g, k, v = window(r, today, plat_on)
        rank = (TIMELY_ORDER.index(g), k)   # a project in its call window beats an infill project
        if best is None or rank < best[0]:
            best = (rank, r, v, g)
    return (best[1], best[3], best[2]) if best else (None, None, None)


# ---------------------------------------------------------------- held names
def held_names():
    """The newest held-name list (runs/*/launch/unmapped-entities.csv, the list sent to Keenan) plus rules/held-names.json
    (names Ryan or a thread held by hand, each with its reason)."""
    out = {}
    hp = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "unmapped-entities.csv")))
    if hp:
        for r in rd(hp[-1]):
            out[norm(r.get("entity_on_sheet", ""))] = "bare LLC / LP or not a builder, not yet mapped (list for Keenan)"
    p = os.path.join(ROOT, "rules", "held-names.json")
    if os.path.exists(p):
        for x in json.load(open(p, encoding="utf-8")).get("held", []):
            out[norm(x["name"])] = x.get("why", "held")
    out.pop("", None)
    return out


def is_held(name, held=None):
    return norm(name) in (held if held is not None else held_names())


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


def reachable(company_id, on_record):
    """A phone or an email on record for a contact who is not Disqualified (Ryan, 2026-11-29: phone; 2026-11-30: "do the
    two without a phone number, have an email?  if so, they go on the list")."""
    ph, em = on_record.get((company_id or "").strip(), (False, False))
    return ph or em


# ---------------------------------------------------------------- who is in a Rough
def rough_state_path(date=None):
    states = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "rough-state.json")))
    if date:
        states = [s for s in states if os.path.basename(os.path.dirname(s)) <= date]
    return states[-1] if states else None


def rough_members(date=None):
    """{rep_tag: [slot dict, ...]} for filled slots, in slot order, from the newest rough-state.json on or before date."""
    p = rough_state_path(date)
    if not p:
        return {}
    st = json.load(open(p, encoding="utf-8"))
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
    plat = {"type": "plat recorded", "stage": "Platted", "entered_date_iso": (t - dt.timedelta(PLAT_TO_PERMIT - LEAD + 1)).isoformat()}
    eq(place(plat, t)[0], 1, "plat inside its window")
    eq(window(dict(plat, site_code="X", builder="B"), t, {("X", "B"): ""})[0], 5, "plat date blank means no date, never a deed date")
    eq(place({"type": "plan filed", "stage": "", "substage": "Approved", "entered_date_iso": "2026-01-01"}, t)[0], 4, "plan approved")
    eq(builder_window([5, 3]), "infill", "infill")
    eq(builder_window([5, 2]), "in window", "just past counts as in window")
    eq(reachable("1", {"1": (False, True)}), True, "email alone is reachable")
    eq(reachable("2", {"2": (False, False)}), False, "neither")
    eq(is_held("Rock Service Station, LLC", {"rock service station llc": "x"}), True, "held name")
    print("facts self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv else 0)
