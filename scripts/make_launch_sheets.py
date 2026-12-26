#!/usr/bin/env python3 -I
"""Launch call sheets, one page per rep, for Monday 2026-11-30 (Ryan, 2026-11-29: "I want the reps to have lists
ready for tomorrow AM to start calling ... enough info to feel confident in reaching out").

Reads the call sheets already built from HubSpot and Keenan's sheet (runs/2026-11-28/rep-dashboard/*-callsheet*.json)
and, if present, plain funding lines (runs/2026-11-30/launch/fund-lines.json). Leaves out rows whose builder is in
doubt (rules/prioritization.json builder_unverified, plus LEAVE_OUT below). Writes runs/2026-11-30/launch/<rep>.html
in the Day Sheet layout (list left, builder file right). Stdlib only.

    python3 -I scripts/make_launch_sheets.py
"""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_kit as UI  # noqa: E402  the app's one component set (Ryan, 2026-12-04)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "runs", "2026-11-28", "rep-dashboard")
OUT = os.path.join(ROOT, "runs", "2026-11-30", "launch")
PORTAL = "20687613"
REPS = [("ben", "Ben Conte", "ben-callsheet-v2.json"), ("mike", "Mike Lipman", "mike-callsheet.json")]
EXTRA = "extra-rows.json"  # builders with a timely project not yet on either sheet (runs/2026-11-30/launch/)

# Builder in doubt (Ryan 2026-11-29, "c"): never in front of a rep.
LEAVE_OUT = {
    "Clarity Homes": "who the builder is is unresolved: the plan matched Value Builders by name, a separate Clarity Homes exists, and the county record names Anglia Homes",
    "PresPro Homes & Neighborhoods": "no project worth calling about on record: Poplar Cove sold homes 2016 to 2019 (deed records), Aberdeen at Wilson Farms has sales on 7 of 10 lots, the other two plats are undated",
    # Ryan 2026-11-30: "we are not making relationship calls - we are only prioritizing prospects who are timely"
    "Grand living Homes": "not timely: sales on record for 13 of 16 lots, little left to finance",
    "McKinley Homes": "not timely on record: plat undated, land bought Dec 2022, no permit or sale since",
    "First America Homes": "the company is marked Disqualified in HubSpot, with five senior contacts Disqualified",
    "Peachtree Residential": "a Georgia builder on a Gaston NC plat with no filing date; the only reply on record is automatic",
}
# Facts the call sheet must not overstate (builder role-play review, 2026-11-29).
OVERRIDE_NOTE = {
    "Newmark Homes": "No real reply from Newmark is on record. Treat this as a first conversation.",
    "Northway Homes": "The open Center Creek deal (69 units) is on HOLD with no reason on record: ask Ryan for the reason before calling. The last financing exchange is the May 2026 loan tape and line terms.",
    "JSJ Builders": "Your 2026-09-17 call is not logged: add what you remember in HubSpot first. The 2025 need (takedowns, bank covenants) is the last stated need on record.",
    "Riverway Homes": "He asked for terms on 2026-11-23. You offered a call Tue 12/1 or Wed 12/2. Have the deal structure ready.",
    "Hopper Communities": "He asked for pricing in Aug 2025 and never got an answer. The pricing is not on record: get it from Gavin before you call, or tell him you owe him an answer.",
}

# UX Lead gate, 2026-11-29: an automatic reply is not a relationship
OVERRIDE_BUCKET = {"Newmark Homes": "Rough"}

# Ryan 2026-11-30: no builder engagement in 9 months -> owner blank (Ron applies); warm means engaged inside 9 months
ENGAGED_SINCE = "2026-02-28"
# Ryan 2026-11-30: "Keep Baker with the current owner. Caruso make blank."
OWNER_KEEP, OWNER_BLANK = {"Baker Residential"}, {"Caruso Homes"}

OVERRIDE_HEADS = {
    "Caruso Homes": "Mike made the latest touch (a build-to-rent thread). Check with him before you call.",
}

TYPE_PLAIN = {"subdivided": "Plat recorded", "plat recorded": "Plat recorded", "plan filed": "Plan filed"}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def nice(name):
    name = name.strip().rstrip(",").strip()
    return name.title() if name.isupper() else name


def plain_stage(s):
    s = (s or "").strip()
    return {"Lots planned or platted, no homes started": "no homes started", "Building homes": "homes started"}.get(s, s.lower())


def projects(x):
    lead, others = None, []
    for seg in (x.get("project_set") or "").split(" | "):
        p = [t.strip() for t in seg.split("·")]
        if not p or not p[0]:
            continue
        is_lead = "(lead)" in seg
        p = [re.sub(r"\s*\(lead\)$", "", t) for t in p]
        name, rest = p[0], p[1:]
        out = []
        for t in rest:
            if t in ("Lots planned or platted, no homes started", "Building homes"):
                out.append(plain_stage(t))
            elif re.fullmatch(r"\d+d", t):
                out.append(f"filed about {round(int(t[:-1]) / 30.4)} months ago" if int(t[:-1]) >= 60 else "filed in the last two months")
            elif t == "undated":
                out.append("filing date not on record")
            else:
                out.append(t)
        row = {"name": name, "detail": ", ".join(out)}
        if is_lead and lead is None:
            lead = row
        else:
            others.append(row)
    return lead, others


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NO_PERMIT_DATA = {"Williamson", "Franklin", "Iredell"}  # research/permits/permits-vs-sold.md: permit counts missing


def mon(d):
    d = (d or "").strip()
    return f"{MONTHS[int(d[5:7]) - 1]} {d[:4]}" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else ""


# Ryan 2026-11-30 ("a"): the five undated plats, corrected from deed records (runs/2026-11-30/launch/plat-dates.json).
# A deed date is when the builder bought the land, never a plat date.
HEADLINE_FIX = {
    "PresPro Homes & Neighborhoods": ("Poplar Cove, Concord: homes sold there 2016 to 2019. It looks built out.",
                                      "No current project confirmed. Ask what they are platting next.", "what's next and how they'll fund it"),
    "Brookline Homes": ("39 platted lots at Terraces at Cramerton Mills, Cramerton. Plat recorded by Mar 2025.",
                        "Building permits identified on 11 of 39 lots; no home sales on record.", "construction financing for the rest"),
    "RiverWILD": ("34 platted lots in Pine Level, near Selma. Land bought Apr 2025.",
                  "Homes are already selling there (first sales spring 2026).", "construction financing for the remaining lots"),
    "Baker Residential": ("25 platted lots in Apex. Land bought Jun 2024.",
                          "Homes selling there since Aug 2026.", "construction financing for the remaining lots"),
    "McKinley Homes": ("67 platted lots in Garner (Wake County). Land bought Dec 2022.",
                       "No building permits or home sales identified yet.", "construction financing"),
}
PROJECT_FIX = {"Brookline Homes": "Terraces At Cramerton Mills"}
FIX_PROJECT = {"PresPro Homes & Neighborhoods": "Poplar Cove", "Brookline Homes": "Aberfoyle Village", "RiverWILD": "Longleaf Village",
               "Baker Residential": "Parc At Bradley Farm", "McKinley Homes": "Wilmington Courtyard"}


def fix_applies(x):
    return (x.get("project") or "").strip() == FIX_PROJECT.get(x["builder"])


FULL_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
STATE = {"Houston": "TX", "Austin": "TX", "Williamson": "TX", "Charlotte": "NC", "Raleigh": "NC", "Atlanta": "GA",
         "Forsyth": "GA"}
SC_COUNTIES = {"York", "Lancaster", "Chester"}


def place_name(x, area):
    """The town or area the headline names (the same reading as headline())."""
    where = area.get("area") or (x.get("market") or "").split("/")[-1].strip()
    norm = lambda t: re.sub(r"[^a-z]", "", t.lower().replace("the ", ""))
    parts = [p.strip() for p in where.split(",")]
    if len(parts) > 1 and norm(parts[0]) and (norm(parts[0]) in norm(x.get("project") or "") or norm(x.get("project") or "") in norm(parts[0])):
        where = ", ".join(parts[1:])
    if where.startswith("near downtown "):
        where = where[len("near downtown "):]
    return where


def hl4(r, x, area, today, plat_on=None):
    """Ryan, 2026-12-03: the headline box reads simply: "11 PLATS | 4 Months Ago" (22px), the month and year, the town,
    the metro and state. The date is the project's latest dated step (facts.latest_step)."""
    kind, d = _F.latest_step(r, plat_on)
    lots = x.get("lots") or "?"
    noun = {"platted": "PLATS", "building": "PLATS", "plat in review": "LOTS IN PLAT REVIEW",
            "plan approved": "LOTS · PLAN APPROVED", "plan in review": "LOTS · PLAN IN REVIEW"}[kind]
    if d:
        _days = max(0, (today - d).days)
        m = -(-_days * 12 // 365) if _days else 0   # whole months, rounded up (the board's Mo. column)
        ago = "This month" if m == 0 else f"{m} Month{'s' if m != 1 else ''} Ago"
        when = UI.date(d.isoformat()[:7]) + (" (plat review)" if kind == "plat in review" else "")
    else:
        ago, when = "Date not on record", "No date on record"
        # Ryan, 2026-12-11: "always first use available Info to extrapolate": an approved plan with no approval date is
        # dated by its first filing + the county median, labeled est. (facts._est_approval)
        est = _F._est_approval(_F._d(r.get("entered_date_iso")), today) if kind == "plan approved" else None
        if est:
            _days = max(0, (today - est).days)
            m = -(-_days * 12 // 365) if _days else 0
            ago = ("This month" if m == 0 else f"{m} Month{'s' if m != 1 else ''} Ago") + " (est.)"
            when = "≈ " + UI.date(est.isoformat()[:7]) + " (est.)"
    metro = (x.get("market") or "").split("/")[0].strip()
    county = (x.get("market") or "").split("/")[-1].strip()
    st = "SC" if county in SC_COUNTIES else STATE.get(metro, "")
    return [f"{lots} {noun} | {ago}", when, place_name(x, area), f"{metro}, {st}" if st else metro]


# Ryan, 2026-12-03: the stage column is the stage name only, one consistent name per step, colored by how far the
# project has moved; the date is its own column, whole months since the most recent filing, rounded up.
STAGE_ORDER = ["Plan in review", "Plan approved", "Plat in review", "Platted", "Building"]


def stage_cols(r, today, plat_on=None):
    kind, d = _F.latest_step(r, plat_on)
    name = {"plan in review": "Plan in review", "plan approved": "Plan approved", "plat in review": "Plat in review",
            "platted": "Platted", "building": "Building"}[kind]
    months = None
    if d:
        days = max(0, (today - d).days)
        months = -(-days * 12 // 365) if days else 0   # whole months, rounded up
    return {"stage_name": name, "stage_rank": STAGE_ORDER.index(name) + 1, "months": months}


def headline(x, area):
    """Ryan, 2026-11-29: the one sentence that is everything for the rep. Says only what the record proves.
    On a Building-homes row the sheet's date is the first permit or sale, not the plat date (reference/keenan-sheet.md)."""
    if x["builder"] in HEADLINE_FIX and fix_applies(x):
        return HEADLINE_FIX[x["builder"]]
    lots, where = x.get("lots"), (area.get("area") or (x.get("market") or "").split("/")[-1].strip())
    norm = lambda t: re.sub(r"[^a-z]", "", t.lower().replace("the ", ""))
    parts = [p.strip() for p in where.split(",")]
    if len(parts) > 1 and norm(parts[0]) and (norm(parts[0]) in norm(x.get("project") or "") or norm(x.get("project") or "") in norm(parts[0])):
        where = ", ".join(parts[1:])
    if where.startswith("near downtown "):
        where = where[len("near downtown "):]
    where = {"The Bluffs At Wesley Chapel": "Wesley Chapel"}.get(x.get("project"), where)
    d = mon(x.get("filed"))
    if (x.get("type") or "").strip() == "plan filed":
        sub = (area.get("substage") or "").strip()
        l2, ask = {"Plans in review": ("Plans in review; no approval on record.", "an AD&C loan (land, development and construction in one)"),
                   "Site work permitted": ("Site work is permitted, so the plan is approved (from the site-work permit).", "construction financing for the homes, and how the site work is funded"),
                   "Bonding / platting lots": ("Plan approved (county record shows bonding). Not platted yet.", "construction financing for the homes"),
                   }.get(sub, ("Plan step not on record.", "an AD&C loan (land, development and construction in one)"))
        _sc = _F.scheduled().get((x.get("key") or "").split("|", 1)[0].strip())
        if _sc:   # the date on record is a scheduled vote, not a filing (expert panel, 2026-12-09)
            return (f"{lots} lots planned in {where}, {_sc[1].lower()} {UI.date(_sc[0].isoformat())}", l2, ask)
        return (f"{lots} lots planned in {where}, " + (f"plan filed {d}" if d else "plan date unknown"), l2, ask)
    def num(v):
        try:
            return int(float(str(v).strip()))
        except (TypeError, ValueError):
            return None
    hp, hs = num(area.get("homes_permitted")), num(area.get("homes_sold"))
    no_data = area.get("county") in NO_PERMIT_DATA
    if (x.get("stage") or "").strip() == "Building homes":
        l1 = f"{lots} platted lots in {where}. " + (f"Plat recorded by {d}." if d else "Building has started.")
        bits = []
        if no_data:
            bits.append("Building permits are not on record for this county")
        elif hp:
            bits.append(f"Building permits identified on {hp} of {lots} lots")
        else:
            bits.append("No building permits identified")
        bits.append(f"sales on record for {hs} of {lots} lots" if hs else "no home sales on record")
        l2 = bits[0] + "; " + bits[1] + "."
        return l1, l2, "construction financing for the rest"
    l1 = f"{lots} platted lots in {where}, " + (f"plat recorded {d}" if d else "plat date unknown")
    try:
        old = (TODAY - _dt.date.fromisoformat((x.get("filed") or "").strip())).days > 5 * 365
    except ValueError:
        old = False
    l2 = "Building permits are not on record for this county." if no_data else ("Permit history not checked." if old else "No identified building permits yet.")
    return l1, l2, "construction financing"


# ---- The time chart (Ryan approved the three versions 2026-11-30: "these are good - build all 3 versions") ----
# Medians, Charlotte area, shown as "typical": plat to first permit 120 days (39 builder-platted projects of 10 to 70
# lots); plan filed to approval 143 days (no n on record). The 90-day lead is Ryan's assumption ("assuming 90 days
# prior to that is when they start having conversations with capital"). Never the 3-weeks-before-permit figure: that is
# established neighbourhoods only (research/FINDINGS.md L1, corrected 2026-11-30).
import datetime as _dt
TODAY = _dt.date(2026, 11, 30)
# --date YYYY-MM-DD (Ryan 2026-12-02: "update the allocation board ... given he's added 516 dates"): rebuild the board from
# that day's sheet snapshot, candidates and window ranking, charted at that date, into runs/<date>/launch/. The 11-30
# launch files (areas, fund lines, HubSpot contacts, extra rows) stay the inputs. Without --date: the 2026-11-30 build.
import sys as _sys_ml
RUN = _sys_ml.argv[_sys_ml.argv.index("--date") + 1] if "--date" in _sys_ml.argv else "2026-11-30"
if RUN != "2026-11-30" and __name__ == "__main__":   # every Rough slot's project row is in today's candidates (Ryan, 2026-12-14)
    import importlib.util as _ilu_rr
    _rr_ = _ilu_rr.spec_from_file_location("rough_rows", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rough_rows.py"))
    _RR = _ilu_rr.module_from_spec(_rr_); _rr_.loader.exec_module(_RR)
    _carried = _RR.carry(RUN)
    if _carried:
        print("rough rows carried into candidates.csv:", ", ".join(_carried))
if RUN != "2026-11-30":
    TODAY = _dt.date.fromisoformat(RUN)
BOARD_OUT = OUT if RUN == "2026-11-30" else os.path.join(ROOT, "runs", RUN, "launch")
import importlib.util as _ilu_f
_sf_ = _ilu_f.spec_from_file_location("facts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.py"))
_F = _ilu_f.module_from_spec(_sf_); _sf_.loader.exec_module(_F)
PLAT_TO_PERMIT, PLAN_TO_APPROVAL, LEAD, STALE_DAYS = _F.PLAT_TO_PERMIT, _F.PLAN_TO_APPROVAL, _F.LEAD, _F.STALE   # rules/prioritization.json call_window
CHART_FIX = {  # lead project changed from the sheet row (deed findings)
    "Brookline Homes": {"stage": "Building homes", "filed": "2025-03-28", "lots": "39", "hp": 11, "hs": 0},
    "RiverWILD": None, "PresPro Homes & Neighborhoods": None, "Baker Residential": None, "McKinley Homes": None,
}


def _d(v):
    try:
        return _dt.date.fromisoformat((v or "").strip())
    except ValueError:
        return None


def _fmt(d, year=False):
    return UI.date(d, TODAY)   # one date formatter (scripts/ui_kit.py)


def _span(n):
    return f"{n} days" if n < 60 else f"about {round(n / 30.4)} months" if n < 731 else f"about {round(n / 365.25)} years"


def _bar(start, end, zones, today_lbl="TODAY", mark=None):
    """zones: [(from_date, to_date, kind, long_label, short_label)], kind in not/win/past/arrow. Returns the SVG."""
    W0, W1 = 20, 700
    total = (end - start).days or 1
    X = lambda d: W0 + (W1 - W0) * (d - start).days / total
    out = ['<svg viewBox="0 0 720 134" width="100%" role="img" aria-hidden="true" class="tc">',
           '<defs><pattern id="hz" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<line x1="0" y1="0" x2="0" y2="8" style="stroke:var(--line)" stroke-width="3"/></pattern></defs>']
    for a, b, kind, long_, short in zones:
        x0, x1 = X(a), X(b)
        w = x1 - x0
        if w <= 0:
            continue
        if kind == "not":
            out.append(f'<rect x="{x0:.0f}" y="44" width="{w:.0f}" height="40" style="fill:var(--bg);stroke:var(--line)" stroke-width="1.5"/>')
            tcol, bold = "var(--muted)", "500"
        elif kind == "win":
            out.append(f'<rect x="{x0:.0f}" y="44" width="{w:.0f}" height="40" style="fill:var(--k-ok)"/>')
            tcol, bold = "var(--panel)", "700"
        elif kind == "arrow":
            out.append(f'<polygon points="{x0:.0f},44 {x1 - 20:.0f},44 {x1:.0f},64 {x1 - 20:.0f},84 {x0:.0f},84" style="fill:var(--k-ok)"/>')
            tcol, bold = "var(--panel)", "700"
        else:
            out.append(f'<rect x="{x0:.0f}" y="44" width="{w:.0f}" height="40" fill="url(#hz)" style="stroke:var(--line)" stroke-width="1.5"/>')
            tcol, bold = "var(--fg)", "500"
        lbl = long_ if w >= len(long_) * 7.6 + 16 else (short if w >= len(short) * 7.6 + 12 else "")
        if lbl:
            if kind == "past":
                out.append(f'<rect x="{x0 + w / 2 - len(lbl) * 3.6 - 8:.0f}" y="54" width="{len(lbl) * 7.2 + 16:.0f}" height="20" rx="3" style="fill:var(--panel)"/>')
            out.append(f'<text x="{x0 + w / 2:.0f}" y="69" font-size="13" font-weight="{bold}" text-anchor="middle" style="fill:{tcol}">{esc(lbl)}</text>')
    # Ryan 2026-12-02: TODAY and the filing record lines are orange (--warm) and 2x thick
    # no month ticks (Ryan, 2026-12-06, Why now option A): three markers only, the plat, the call window, today
    t = X(TODAY)
    out.append(f'<polygon points="{t - 8:.0f},28 {t + 8:.0f},28 {t:.0f},42" style="fill:var(--k-text)"/>'
               f'<line x1="{t:.0f}" y1="42" x2="{t:.0f}" y2="86" style="stroke:var(--k-text)" stroke-width="5"/>'
               f'<text x="{min(max(t, 70), 650):.0f}" y="20" font-size="13" font-weight="700" text-anchor="middle" style="fill:var(--fg)">Today · {_fmt(TODAY)}</text>')
    if mark:  # Ryan 2026-11-30: show where the filing record we reference falls on the timeline
        md, ml = mark
        x = X(md)
        anchor = "start" if x < 120 else ("end" if x > 600 else "middle")
        out.append(f'<line x1="{x:.0f}" y1="40" x2="{x:.0f}" y2="112" style="stroke:var(--k-text-2)" stroke-width="4" stroke-dasharray="8 6"/>'
                   f'<rect x="{x - 5:.0f}" y="111" width="10" height="10" transform="rotate(45 {x:.0f} 116)" style="fill:var(--k-text-2)"/>'
                   f'<text x="{x + (9 if anchor == "start" else -9 if anchor == "end" else 0):.0f}" y="130" font-size="12.5" font-weight="700" text-anchor="{anchor}" style="fill:var(--fg)">{esc(ml)}</text>')
    return "".join(out) + "</svg>"


def _verdict(head, body):
    """Ryan, 2026-12-06 (Why now, option A): one bold line that says what the bar shows, above it."""
    return f'<p class="tcv"><b>{esc(head)}:</b> {esc(body)}</p>'


def _window_words(opens, close, filed, typical, was_due, what):
    """The verdict for a plat or plan window: (headline, line). Same facts the bar shows, in words."""
    if TODAY < opens:
        return f"Opens in {_span((opens - TODAY).days)}", f"{typical} around {_fmt(close)}; the call window opens {_fmt(opens)}."
    if TODAY <= close:
        n = (close - TODAY).days
        return f"In the window · {n} day{'' if n == 1 else 's'} left", f"{typical} around {_fmt(close)}, and the loan comes with them." if what == "first permits" else f"{typical}, around {_fmt(close)}."
    # Ryan, 2026-12-06 ("Does this statement make sense given what we know"): past the typical date but inside 12 months the
    # board keeps the project in the window (nothing on record says it moved on), so the line says that, not "closed"
    if (TODAY - filed).days <= 365:
        # Ryan, 2026-12-09 ("a", expert panel change 1): the words match the bar (LATE) and still say call; placement unchanged
        n = (TODAY - close).days
        if what == "first permits":
            return f"Late · {n} days past expected first permit, none on record", f"{was_due} around {_fmt(close)}. Ask if the loan is set."
        return f"Late · {n} days past expected approval, none on record", f"{was_due} around {_fmt(close)}. Ask where approval stands and how they will fund the site work."
    ago = _span((TODAY - close).days)
    return f"{ago.capitalize()} past the window", f"{was_due} around {_fmt(close)}. Ask if the loan is set."


def time_chart(x, area):
    """Returns the chart HTML for one builder, or a one-line note when no exact date is on record."""
    b = x["builder"]
    fix = CHART_FIX.get(b, {}) if fix_applies(x) else {}
    if fix is None:
        return '<p class="tcnote">No exact plat or permit date on record, so there is no time chart for this builder.</p>'
    stage = fix.get("stage") or (x.get("stage") or "").strip()
    d = _d(fix.get("filed") or x.get("filed"))
    lots = int(float(fix.get("lots") or x.get("lots") or 0))
    def num(v):
        try:
            return int(float(str(v).strip()))
        except (TypeError, ValueError):
            return None  # blank or "not on record"
    hp = fix["hp"] if "hp" in fix else num(area.get("homes_permitted"))
    hs = fix["hs"] if "hs" in fix else num(area.get("homes_sold"))
    no_data = area.get("county") in NO_PERMIT_DATA and "hp" not in fix
    if not d:
        # Ryan, 2026-12-20 ("c ... make sure the rep is aware of relevant detail"): Lots bought, no plat date
        import facts as _FX
        lb = _FX.lots_bought(x.get("site_code", ""), b, x.get("project", ""), TODAY)
        if lb:
            return (_verdict(_FX.RULES["intake"]["gate_engine"]["lots_bought_no_plat"]["label"],
                             f"{b} bought lots here {_fmt(lb[0])} ({lb[1]}, county record). No plat date and no home permit are on record. "
                             "Confirm the lots are finished, then ask how the homes will be funded.")
                    + '<p class="tcnote">No exact plat date on record, so there is no time chart for this project.</p>')
        return '<p class="tcnote">No exact plat or permit date on record, so there is no time chart for this builder.</p>'
    plan = (x.get("type") or "").strip() == "plan filed"
    pill = lambda text, on: f'<div class="tcpill{" on" if on else ""}">{esc(text)}</div>'
    if stage == "Building homes" and not plan:
        started = max(hp or 0, hs or 0)
        use_sales = no_data or not hp
        n_done = (hs or 0) if use_sales else hp
        what = "with a sale on record" if use_sales else "permitted"
        left = lots - n_done
        open_ = started * 2 < lots
        start = d - _dt.timedelta(days=72)
        end = max(d + _dt.timedelta(days=201), TODAY + _dt.timedelta(days=60))
        first = "First building permit" if (hp and not hs) else "First permit or sale"
        svg = _bar(start, end, mark=(d, f"{first.replace('First building permit', 'First permit')} {_fmt(d)} · county record"), zones=[(start, d, "not", "", ""),
                                (d, end, "arrow", "Call window · lot by lot", "Call window") if open_
                                else (d, end, "past", "Over half the lots started", "Over half started")])
        meter = (f'<div class="tcmeter"><div class="tcm"><div style="width:{max(1.5, 100 * n_done / lots):.1f}%"></div></div>'
                 f'<div>{n_done} of {lots} lots {what}</div></div>')
        return (pill((f"In the window · sales on record for {n_done} of {lots} lots" + ("; permits not on record" if no_data else "") if use_sales
                      else f"In the window · no permit identified on {left} of {lots} lots") if open_ else f"Past the window · {n_done} of {lots} lots {what}", open_) +
                (_verdict("Building, lot by lot", f"{n_done} of {lots} lots {what}; financing arrives with each permit."
                          + (" Permits are not on record for this county." if no_data else "")) if open_ else
                 _verdict("Probably too late", "over half the lots already have a permit or sale.")) + svg + meter)
    if not plan:   # the header, the board and facts.window read plat_recorded_on; the chart reads the same date
        _k = (x.get("key") or "").split("|", 1)
        _pd = _d(_F.plat_dates().get((_k[0].strip(), _k[1].strip()), "")) if len(_k) == 2 else None
        d = _pd or d
    _sc = _F.scheduled().get((x.get("key") or "").split("|", 1)[0].strip())
    if _sc:   # Ryan, 2026-12-09 ("a - ... systematic"): a scheduled vote is a checkpoint inside CALL NOW (call_window.scheduled_decision)
        sd, what0 = _sc
        opens = sd - _dt.timedelta(days=_F.SCHED.get("before_days", LEAD))
        close = sd + _dt.timedelta(days=_F.SCHED.get("after_days", LEAD))
        g, _k, v0 = _F._scheduled(sd, what0, TODAY)
        n0 = (sd - TODAY).days
        head = f"{what0} in {n0} day{'' if n0 == 1 else 's'}" if n0 > 0 else (f"{what0} today" if n0 == 0 else f"{what0} was {_fmt(sd)}")
        body = (f"the date on record is the {what0.lower()} on {_fmt(sd)}; the window runs to {_fmt(close)}. Call before it, and again after it."
                if n0 >= 0 else f"ask how the {what0.lower()} went and how they will fund site work and the build; the window runs to {_fmt(close)}.")
        return pill(head, g in (1, 2)) + _track(plan, None, close, opens, _verdict(head, body), "", checkpoint=(sd, f"{what0} {_fmt(sd)}"))
    lead_days = PLAN_TO_APPROVAL if plan else PLAT_TO_PERMIT
    close = d + _dt.timedelta(days=lead_days)
    opens = close - _dt.timedelta(days=LEAD if plan else _F.PLAT_LEAD)   # Ryan 2026-12-09 "b": the plat window opens at recording
    if TODAY < opens:
        p = pill(f"Opens in {_span((opens - TODAY).days)}", False)
    elif TODAY <= close:
        p = pill(f"In the window · {(close - TODAY).days} days left", True)
    else:
        p = pill(f"Late · {(TODAY - close).days} days past expected {'approval' if plan else 'first permit'}" + ("; permits not on record for this county" if no_data and not plan else ""), True) if (TODAY - d).days <= 365 else pill(f"{_span((TODAY - close).days).capitalize()} past the window", False)
    sub = (area.get("substage") or "").strip()
    if plan and sub in ("Site work permitted", "Bonding / platting lots"):
        # approved, approval date not on record: no Today marker, no span (Ryan: never draw a date not on record)
        v = _verdict("In the window", f"the plan is approved ({'site work permitted' if sub.startswith('Site') else 'bonding'}), so the construction loan comes next.")
        _est = _F._est_approval(d, TODAY)
        return pill("In the window · construction loan next", True) + _track(True, None, None, None, v, f"Plan filed {_fmt(d)}; approved"
                                                                             + (f" ≈ {_fmt(_est)} (est. from the filing)" if _est else ", approval date not on record"))
    if plan and ((x.get("substage") or "").strip() or sub) == "Plan approved":
        # entered_stage_on is the approval date (facts.py): the approval pin sits where the window ends
        fresh = (TODAY - d).days <= 365
        v = _verdict("In the window · no permit on record yet" if fresh else "Approved over 12 months ago, no permit on record",
                     f"the plan was approved {_fmt(d)}; the next loan is usually set at approval. Ask if the loan is set.")
        return (pill(f"In the window · plan approved {_fmt(d)}" if fresh else "Approved over 12 months ago", fresh)
                + _track(True, None, d, d - _dt.timedelta(days=LEAD), v, "", close_lbl=f"Plan approved {_fmt(d)}", close_on_record=True))
    if plan:
        if TODAY > close and (TODAY - d).days > 365:
            p = pill("In review over 12 months", False)
        v = _verdict(*_window_words(opens, close, d, "plan approval typically comes", "approval was due", "plan approval"))
        return p + _track(True, d, close, opens, v, f"Plan filed {_fmt(d)}", close_lbl=f"Expected approval {_fmt(close)}")
    h, b_ = _window_words(opens, close, d, "first permits typically start", "first permits were due", "first permits")
    b_ += (" Permits are not on record for this county." if no_data else "") + (" Past 18 months: few plats start building after that." if (TODAY - d).days > 548 else "")
    return p + _track(False, d, close, opens, _verdict(h, b_), f"Plat recorded {_fmt(d)}", close_lbl=f"Expected first permit {_fmt(close)}")


def _late_fade(x0, x1, y, h, off, steps=32):
    """The LATE zone, amber fading to grey, as solid strips. Ryan, 2026-12-09 ("why is the late bar in white?"): an SVG
    gradient is looked up by id across the whole page, and the app repeats cards (some hidden), so a gradient painted
    nothing. Strips need no id."""
    if off:
        return f'<rect x="{x0:.0f}" y="{y}" width="{x1 - x0:.0f}" height="{h}" style="fill:var(--k-tc-zone)"/>'
    a, b = (0xFD, 0xB0, 0x22), (0xE4, 0xE7, 0xEC)
    w = (x1 - x0) / steps
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        c = "#%02X%02X%02X" % tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))
        out.append(f'<rect x="{x0 + i * w:.1f}" y="{y}" width="{w + .6:.1f}" height="{h}" fill="{c}"/>')
    return "".join(out)


def _pin_text(x, y, anchor, color, label):
    """A pin's label: the full words on a wide screen, a short form on a phone (UX Lead, 2026-12-09)."""
    short = (label.replace("Plat recorded ", "Recorded ").replace("Expected first permit ", "First permit ")
             .replace("Expected approval ", "Approval ").replace("Plan filed ", "Filed "))
    a = f'x="{x:.0f}" y="{y}" font-size="12.5" font-weight="700" text-anchor="{anchor}" style="fill:{color}"'
    return f'<text class="tcp tcp-l" {a}>{esc(label)}</text><text class="tcp tcp-s" {a}>{esc(short)}</text>'


def _track(plan, filed, close, opens, verdict_html, filed_lbl, close_lbl="", close_on_record=False, checkpoint=None):
    """Ryan, 2026-12-09 (call window mocks v9/v10): one track on every card, same zones and proportions; only Today moves.
    Plan stage purple, plat stage blue. Solid pin = date on county record, hollow pin = expected (typical) date.
    Day count inside the green between Today and the expected date; no count on Late. Words only on hover."""
    W0, W1, Y, H = 20, 700, 40, 52
    span = W1 - W0
    p0, w0, w1, l1 = W0, W0 + .20 * span, W0 + .65 * span, W1
    col, dark = ("var(--k-tc-plan)", "var(--k-tc-plan-ink)") if plan else ("var(--k-tc-plat)", "var(--k-tc-plat-ink)")
    off = close is None
    tip = html.unescape(re.sub(r"<[^>]+>", "", verdict_html)).strip()
    pos = None
    if not off:
        stale = (filed or close) + _dt.timedelta(days=STALE_DAYS)
        if stale <= close:
            stale = close + _dt.timedelta(days=245)
        if TODAY < opens:
            start = filed or opens - _dt.timedelta(days=60)   # no filing on record: the grey zone spans 60 days
            pos = p0 + (w0 - p0) * max(0, (TODAY - start).days) / max(1, (opens - start).days)
        elif TODAY <= close:
            pos = w0 + (w1 - w0) * (TODAY - opens).days / max(1, (close - opens).days)
        else:
            pos = w1 + (l1 - w1) * min(1, (TODAY - close).days / max(1, (stale - close).days))
        pos = max(W0 + 14, min(W1 - 14, pos))
    inwin = pos is not None and opens <= TODAY <= close
    o = [f'<svg viewBox="0 0 720 140" width="100%" role="img" class="tc"><title>{esc(tip)}</title>',
         f'<rect x="{p0:.0f}" y="{Y}" width="{w0 - p0:.0f}" height="{H}" rx="4" style="fill:var(--k-tc-zone)"/>',
         f'<rect x="{w0:.0f}" y="{Y}" width="{w1 - w0:.0f}" height="{H}" style="fill:{"var(--k-tc-zone)" if off else "#12B76A"}"/>',
         _late_fade(w1, l1, Y, H, off)]
    def lab(x, t, c, size=14):
        o.append(f'<text class="tcz" x="{x:.0f}" y="{Y + H / 2 + 5:.0f}" font-size="{size}" font-weight="700" text-anchor="middle" style="fill:{"var(--k-text-3)" if off else c}">{t}</text>')
    def fit(a, b):
        m = (a + b) / 2
        if pos is not None and abs(pos - m) < 55:
            m = (a + pos) / 2 if pos - a > b - pos else (pos + b) / 2
        return m
    lab(fit(p0, w0), "Too early" if plan else "Plat in review", "var(--k-text-2)", 13)
    if inwin:
        if pos - w0 >= 100:
            lab((w0 + pos) / 2, "CALL NOW", "#FFFFFF")
        tgt, tx = close, w1
        if checkpoint and TODAY < checkpoint[0]:
            tgt = checkpoint[0]
            tx = w0 + (w1 - w0) * (tgt - opens).days / max(1, (close - opens).days)
        n = (tgt - TODAY).days
        w1_ = w1
        w1 = tx
        if w1 - pos >= 64:
            o.append(f'<text class="tcz" x="{pos + (w1 - pos) / 2:.0f}" y="{Y + H / 2 + 6:.0f}" font-size="{17 if w1 - pos >= 80 else 14}" font-weight="800" '
                     f'text-anchor="middle" fill="#FFFFFF">{n} day{"" if n == 1 else "s"}</text>')
        else:   # too narrow inside the bar: the count sits above it, right of Today (Today's label moves left)
            o.append(f'<text class="tct" x="{pos + 12:.0f}" y="{Y - 5}" font-size="12.5" font-weight="800" text-anchor="start" style="fill:#067647">{n} day{"" if n == 1 else "s"}</text>')
    if inwin:
        w1 = w1_
    else:
        lab(fit(w0, w1), "CALL NOW", "#FFFFFF")
    lab(fit(w1, l1), "LATE", "var(--k-tc-late-ink)")
    if not off and close_lbl:   # the expected (or recorded) date at the end of Call now
        ln = col if close_on_record else "var(--k-text-2)"
        dash = "" if close_on_record else ' stroke-dasharray="4 3"'
        o.append(f'<line x1="{w1:.0f}" y1="{Y}" x2="{w1:.0f}" y2="{Y + H + 7}" style="stroke:{ln}" stroke-width="2"{dash}/>'
                 f'<circle cx="{w1:.0f}" cy="{Y + H + 12}" r="5.5" style="fill:{col if close_on_record else "var(--k-surface)"};stroke:{ln}" stroke-width="2"/>'
                 + _pin_text(w1, Y + H + 32, "middle", dark if close_on_record else "var(--k-text-2)", close_lbl))
    if checkpoint and not off:   # a scheduled decision: hollow pin inside CALL NOW (not its end)
        cx = w0 + (w1 - w0) * (checkpoint[0] - opens).days / max(1, (close - opens).days)
        o.append(f'<line x1="{cx:.0f}" y1="{Y}" x2="{cx:.0f}" y2="{Y + H + 7}" style="stroke:var(--k-text-2)" stroke-width="2" stroke-dasharray="4 3"/>'
                 f'<circle cx="{cx:.0f}" cy="{Y + H + 12}" r="5.5" style="fill:var(--k-surface);stroke:var(--k-text-2)" stroke-width="2"/>'
                 + _pin_text(cx, Y + H + 32, "middle", "var(--k-text-2)", checkpoint[1]))
    if filed is not None and not off:   # the filing on county record, pinned where it falls
        fx = p0 + 4 if plan else w0
        o.append(f'<line x1="{fx:.0f}" y1="{Y}" x2="{fx:.0f}" y2="{Y + H + 10}" style="stroke:{col}" stroke-width="3"/>'
                 f'<circle cx="{fx:.0f}" cy="{Y + H + 12}" r="6" style="fill:{col}"/>'
                 + _pin_text(fx + (8 if plan else 0), Y + H + 32, "start" if plan else "middle", dark, filed_lbl))
    elif off and filed_lbl:
        o.append(f'<text class="tcp" x="{(W0 + W1) / 2:.0f}" y="{Y + H + 26}" font-size="12.5" text-anchor="middle" style="fill:var(--k-text-2)">{esc(filed_lbl)}</text>')
    if pos is not None:
        _tx = (w0 + (w1 - w0) * (checkpoint[0] - opens).days / max(1, (close - opens).days)) if (checkpoint and TODAY < checkpoint[0]) else w1
        r = pos > W1 - 90 or (inwin and _tx - pos < 64)
        o.append(f'<polygon points="{pos - 8:.0f},{Y - 14} {pos + 8:.0f},{Y - 14} {pos:.0f},{Y - 3}" style="fill:var(--k-text)"/>'
                 f'<line x1="{pos:.0f}" y1="{Y - 3}" x2="{pos:.0f}" y2="{Y + H + 2}" style="stroke:var(--k-text)" stroke-width="4"/>'
                 f'<text class="tct" x="{pos - 12 if r else pos + 12:.0f}" y="{Y - 5}" font-size="12.5" font-weight="700" text-anchor="{"end" if r else "start"}" style="fill:var(--k-text)">Today</text>')
    o.append("</svg>")
    tag = "▲ PLAN STAGE" if plan else "■ PLAT STAGE"
    return f'<div class="tcw tcw-{"plan" if plan else "plat"}"><span class="tcstage">{tag}</span>{verdict_html}{"".join(o)}</div>'





def last_spoke(x):
    r = x.get("last_reply")
    if not isinstance(r, dict) or not r.get("date"):
        return None
    who = r.get("from") or {}
    who_s = ", ".join(v for v in (who.get("name"), who.get("title")) if v) if isinstance(who, dict) else str(who)
    g = r.get("gist", "")
    if r.get("auto_reply"):
        g = "Automatic reply only. Treat this builder as new."
    return {"date": r["date"], "kind": r.get("type", ""), "who": who_s, "gist": g}


def last_attempt(x):
    n = x.get("last_note")
    if not isinstance(n, dict) or not n.get("date"):
        return None
    if "integration" in (n.get("logged_by") or "").lower() or (n.get("gist") or "").startswith("Research note"):
        return None  # a research note is not an attempt
    return {"date": n["date"], "kind": n.get("type", ""), "who": n.get("logged_by", ""), "gist": n.get("gist", "")}


def must_get(x):
    names = {"project_and_location": "street address", "lots_or_units": "how many lots this loan covers",
             "site_stage": "where the project stands today", "loan_type_and_structure": "the loan they need (construction or AD&C)",
             "loan_amount": "loan amount", "timing": "when they need the money", "current_lender": "who funds them today",
             "decision_maker": "who decides on financing", "borrower_entity": "the borrowing entity"}
    out = []
    for k, v in (x.get("submission_facts") or {}).items():
        if isinstance(v, dict) and v.get("status") != "have":
            out.append(names.get(k, k.replace("_", " ")))
    return out


def build(rep_key, rep_name, fname, fund, unverified, areas, rows=None):
    rows = rows if rows is not None else json.load(open(os.path.join(SRC, fname), encoding="utf-8"))
    import registry as _REGL
    rows = _REGL.relink(rows)   # the one relink step: merged-away HubSpot ids (Ryan, 2026-12-13)
    cards, left = [], []
    for x in rows:
        b = x["builder"]
        if b in LEAVE_OUT or x.get("key") in unverified:
            left.append((b, LEAVE_OUT.get(b, "builder unverified")))
            continue
        lead, others = projects(x)
        h1, h2, ask = headline(x, areas.get(x.get("key")) or {})
        f = dict(fund.get(x.get("key")) or {})
        fl = (x.get("financing_line") or "")
        if ("loan screen not run" in fl or "not screened" in fl) and f.get("fund"):
            # never screened (Wake County or no stage date): "not on record" would overstate it
            f["fund"] = re.sub(r"^No loan on record[^.;]*[;.]\s*", "Loans not checked for this project. ", f["fund"]).replace("project. ask", "project. Ask")
        contacts = [{"name": c.get("name", ""), "title": c.get("title") or "title not on record",
                     "phone": c.get("phone") or "", "email": c.get("email") or ""}
                    for c in (x.get("contacts") or []) if (c.get("phone") or (rep_key == "pool" and c.get("email")))
                    and not any("Disqualified" in fl for fl in (c.get("flags") or []))]
        spoke = last_spoke(x)
        note = OVERRIDE_NOTE.get(b) or ((x.get("last_reply") or {}).get("note_for_call") if isinstance(x.get("last_reply"), dict) else "")
        note = re.sub(r"\s*\((?:HubSpot |emails? |meeting )[^)]*\)", "", note or "")
        note = re.sub(r"HubSpot (?:note|email|meeting|call|deal|contact) \d+\s*", "", note).strip()
        def you(t, first=rep_name.split()[0]):
            if first not in ("Ben", "Mike"):
                return t or ""  # the shared pool keeps names as written
            full = {"Ben": r"\bBen Conte\b", "Mike": r"\bMike Lipman\b|\bMichael Lipman\b"}[first]
            t = re.sub(full, first, t or "")
            t = re.sub(rf"^{first}\b(?! Stout)", "You", t)
            t = re.sub(rf"\b{first}\b(?! Stout)", "you", t)
            return re.sub(r"\b([Yy])ou's\b", r"\1our", t)
        if spoke:
            spoke["gist"] = you(spoke["gist"])
        att = last_attempt(x)
        if att:
            att["gist"], att["who"] = you(att["gist"]), you(att["who"])
        note = re.sub(r"\byou's\b", "your", you(note))
        note = re.sub(r"(^|[.!?]\s+)(you)", lambda m: m.group(1) + m.group(2).capitalize(), note)
        keeps = b in OWNER_KEEP or (b not in OWNER_BLANK and bool(spoke and spoke["date"] >= ENGAGED_SINCE))
        cards.append({
            "bucket": "Warm" if keeps else "Rough", "sheet_builder": x.get("_orig", b), "sheet_project": x.get("project"), "key": x.get("key"),
            "owner_blank": not keeps, "hubspot_company_id": x.get("hubspot_company_id"),
            "current_owner": x.get("current_owner"), "score": float(x.get("priority_score") or 0), "last_engaged": (spoke or {}).get("date", ""),
            "builder": b if not b.isupper() else (x.get("hubspot_company_name") if not (x.get("hubspot_company_name") or "X").isupper() else b.title()).rstrip(", "), "project": PROJECT_FIX.get(b, x.get("project")), "market": x.get("market"),
            "h1": h1, "h2": h2, "ask": ask, "chart": time_chart(x, areas.get(x.get("key")) or {}), "others": others[:4], "more": max(0, len(others) - 4),
            "contacts": contacts, "spoke": spoke, "attempt": att, "note": note,
            "fund": f.get("fund") or "Not on record. Ask how they fund it.", "heads": " ".join(t for t in (("Condo in the name: confirm single-family before you pitch." if "condo" in (x.get("project") or "").lower() else ""),
                                          OVERRIDE_HEADS.get(b, f.get("heads_up") or "")) if t),
            "must": must_get(x), "hs": f"https://app.hubspot.com/contacts/{PORTAL}/company/{x.get('hubspot_company_id')}" if x.get("hubspot_company_id") else "",
        })
    cards.sort(key=lambda c: c["bucket"] != "Warm")  # stable: Warm first, ranking order kept inside each band
    page = TEMPLATE.replace("__REP__", esc(rep_name)).replace("__DATA__", json.dumps(cards).replace("</", "<\\/"))
    os.makedirs(BOARD_OUT, exist_ok=True)
    if rep_key == "pool":
        return cards, left
    with open(os.path.join(BOARD_OUT, f"{rep_key}.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    import csv as _csv
    with open(os.path.join(BOARD_OUT, f"owner-blank-{rep_key}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = _csv.writer(fh); w.writerow(["builder", "hubspot_company_id", "current_owner", "change", "why"])
        for c in cards:
            if c["owner_blank"] and c["hubspot_company_id"] and (c["current_owner"] or "").lower() not in ("", "no owner", "none"):
                w.writerow([c["builder"], c["hubspot_company_id"], c["current_owner"], "set company owner to blank",
                            "Ryan 2026-11-30: make blank" if c["builder"] in OWNER_BLANK else (("last builder engagement " + c["last_engaged"] + ", over 9 months ago") if c["last_engaged"] else "no builder engagement on record")])
    return cards, left


TEMPLATE = r"""<title>__REP__'s Call Sheet</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600&display=swap">
<style>
/* Day Sheet: the week's list on the left, the selected builder's file on the right */
/* color, type, chips, buttons: scripts/ui_kit.py (the kit block above); this block is layout only */
body{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 32px}
h1,h2,h3{text-wrap:balance;margin:0}
h1{font-size:20px}
.top{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:baseline;margin-bottom:12px}
.top p{margin:0;color:var(--muted)}
.goal{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin-bottom:14px;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px 24px}
.goal h3{font-size:12px;color:var(--muted);margin-bottom:4px}
.goal ol,.goal ul{margin:0;padding-left:18px}
.ws{display:grid;grid-template-columns:minmax(0,320px) minmax(0,1fr);gap:14px;align-items:start}
@media (max-width:760px){.ws{grid-template-columns:minmax(0,1fr)}}
.list{background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;position:sticky;top:8px;max-height:calc(100vh - 24px);overflow-y:auto}
@media (max-width:760px){.list{position:static;max-height:none}}
.band{font:600 13px var(--k-f-body);padding:9px 12px;border-bottom:1px solid var(--line);color:var(--k-text);background:var(--k-surface-2)}
.item{display:grid;grid-template-columns:22px minmax(0,1fr);gap:8px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);padding:9px 12px;color:var(--fg);font:inherit;cursor:pointer}
.item:hover{background:var(--bg)}.item[aria-current="true"]{background:var(--accent-soft)}
.item:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.item .n{color:var(--muted);font-variant-numeric:tabular-nums}
.item b{display:block;font-weight:600;overflow-wrap:anywhere}.item span{color:var(--muted);font-size:13px}
.item.done b{color:var(--muted)}
.file{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px 18px;min-width:0}
.file h2{font-size:20px}.sub{color:var(--muted);margin:2px 0 12px}
.row{display:grid;grid-template-columns:140px minmax(0,1fr);gap:4px 14px;padding:9px 0;border-top:1px solid var(--line)}
@media (max-width:520px){.row{grid-template-columns:minmax(0,1fr)}}
.row>div:first-child{font-weight:600;color:var(--muted);font-size:13px}
.ppl{display:grid;gap:6px}.ppl div{display:flex;flex-wrap:wrap;gap:4px 12px}
.ph{font-variant-numeric:tabular-nums;font-weight:600;user-select:all}
.heads{background:var(--warm-soft);color:var(--fg);border-radius:6px;padding:8px 10px;margin:4px 0 8px}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
small{color:var(--muted)}
.item.trow span.ck,.trow .ck{text-align:center;font:700 16px/1 var(--k-f-body);overflow:visible}.item.trow span.ck.y{color:#2E8B5E}.item.trow span.ck.n{color:var(--k-bad)}
.thead .ct{text-align:center}
.al-sub{position:sticky;top:0;z-index:3;display:flex;gap:8px;background:#0073E6;color:#FFFFFF;font:600 14px/1.2 var(--k-f-body);border-radius:7px 7px 0 0;height:38px;box-sizing:border-box;align-items:center;padding:0 12px}.np{font:700 12px/1 var(--k-f-body);letter-spacing:.07em;text-transform:uppercase;font-style:normal;color:#FFFFFF;background:rgba(255,255,255,.2);padding:4px 7px;border-radius:4px}
.al-sub span{font:400 13px var(--k-f-body);color:#FFFFFF;opacity:.85}
.loopbar{position:sticky;top:-16px;z-index:4;display:flex;flex-wrap:nowrap;align-items:center;gap:8px;overflow-x:auto;scrollbar-width:none;background:#0073E6;color:#FFFFFF;border-radius:7px 7px 0 0;margin:-16px -18px 14px;height:38px;box-sizing:border-box;padding:0 12px}
.loopbar::-webkit-scrollbar{display:none}.loopbar>*{flex:none}
.loopbar .lb-l{font:600 14px/1.2 var(--k-f-body);color:#FFFFFF;white-space:nowrap}
.loopbar .lb-k{font:400 13px var(--k-f-body);color:#FFFFFF;opacity:.85;white-space:nowrap;padding-right:4px;border-right:1px solid rgba(255,255,255,.4);margin-right:2px}
</style>
<div class="top"><h1>__REP__ · this week's calls</h1><p><b>Goal:</b> a live project for capital. <b>Find out:</b> where it stands, how they fund it, what's next year. <b>After:</b> log the call and one outcome word.</p></div>
<div class="ws"><nav class="list" id="list" aria-label="Builders"></nav><article class="file" id="file" aria-live="polite"></article></div>
<script>
const D=__DATA__;
const e=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let done={};try{done=JSON.parse(localStorage.getItem("done")||"{}")}catch(_){}
let cur=0;
function list(){let h="",b="";D.forEach((r,i)=>{if(r.bucket!==b){b=r.bucket;h+=`<div class="band ${b}">${b==="Warm"?"Warm · we’ve been in touch":"The Rough · find your diamonds"}</div>`}
h+=`<button class="item${done[i]?" done":""}" data-i="${i}" aria-current="${i===cur}"><span class="n">${i+1}</span><span><b>${e(r.builder)}</b><span>${e(r.project)} · ${e(r.market)}</span></span></button>`});
document.getElementById("list").innerHTML=h}
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mon=d=>/^\d{4}-\d{2}-\d{2}$/.test(d||"")?MO[+d.slice(5,7)-1]+" "+d.slice(0,4):(d||"");
let more=false;
function file(){const r=D[cur];const c=r.contacts;
const call=c.length?`<b>${e(c[0].name)}</b>, ${e(c[0].title)} · <span class="ph">${e(c[0].phone)}</span>${c[1]?`<br><small>Backup: ${e(c[1].name)} · <span class="ph">${e(c[1].phone)}</span></small>`:""}`:"No phone on record.";
const last=(r.spoke?`${e(mon(r.spoke.date))}: ${e(r.spoke.gist)}`:"No conversation on record: treat as new.")+`<br><small>${r.attempt?`Our last attempt: ${e(mon(r.attempt.date))}, ${e(r.attempt.kind)} by ${e(r.attempt.who)}.`:"No attempt on record."}</small>`;
const know=[r.heads,r.note].filter(Boolean).join(" ");
const oth=r.others.length?Kit.top3(r.others.map(o=>`<div>${e(o.name)}: ${e(o.detail)}</div>`).join(""),r.others.length)+(r.more?`<small>and ${r.more} more</small>`:""):"None on record.";
document.getElementById("file").innerHTML=`<h2>${e(r.builder)}</h2><div class="sub">${e(r.project)} · ${e(r.market)}</div>
<div class="hl"><div>${e(r.h1)}</div><div>${e(r.h2)}</div><small>Ask about: ${e(r.ask)}</small></div>
<div class="row"><div>Call</div><div>${call}</div></div>
<div class="row"><div>Last time</div><div>${last}</div></div>
${know?`<div class="row"><div>Know this</div><div>${e(know)}</div></div>`:""}
<div class="row"><div>Funding today</div><div>${e(r.fund)}</div></div>
<div class="acts">${r.hs?`<a class="btn" href="${e(r.hs)}" target="_blank" rel="noopener">Open in HubSpot</a>`:""}<button class="btn ghost" id="mark">${done[cur]?"Undo called":"Mark called"}</button><button class="btn ghost" id="more" aria-expanded="${more}">${more?"Less":"More"}</button></div>
<div id="morebox" ${more?"":"hidden"}>
<div class="row"><div>Their other projects</div><div>${oth}</div></div>
<div class="row"><div>Other contacts</div><div>${c.slice(2).map(k=>`<div>${e(k.name)}, ${e(k.title)} · <span class="ph">${e(k.phone)}</span></div>`).join("")||"None with a phone."}</div></div>
<div class="row"><div>To submit, still get</div><div>${r.must.length?e(r.must.join(" · ")):"Nothing missing on record."}</div></div>
<p><small>Facts come from county records (30 Nov), HubSpot and recorded loans. If one is wrong, the builder knows best: note what they said.</small></p></div>`;
document.getElementById("mark").onclick=()=>{done[cur]=!done[cur];try{localStorage.setItem("done",JSON.stringify(done))}catch(_){}list();file()};
document.getElementById("more").onclick=()=>{more=!more;file()}}
document.getElementById("list").addEventListener("click",ev=>{const b=ev.target.closest(".item");if(!b)return;cur=+b.dataset.i;list();file();if(innerWidth<=760)document.getElementById("file").scrollIntoView({behavior:"smooth"})});
document.addEventListener("keydown",ev=>{if(ev.target.closest("input,textarea"))return;if(ev.key==="j"||ev.key==="ArrowDown"&&ev.altKey){cur=Math.min(D.length-1,cur+1)}else if(ev.key==="k"||ev.key==="ArrowUp"&&ev.altKey){cur=Math.max(0,cur-1)}else return;list();file()});
list();file();
</script>
"""


TEMPLATE = TEMPLATE.replace('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600&display=swap">\n<style>',
                            UI.FONTS + "\n" + UI.style() + "\n<script>" + UI.script() + "</script>\n<style>", 1)
DRAFT = TEMPLATE.split("<div class=\"top\">")[0].replace("<title>__REP__'s Call Sheet</title>", "<title>The Rough Allocation Board</title>") + r"""<style>
/* 4-color palette, the same as the Call Sheets (Ryan, 2026-12-15: "a" on the Allocation mock). Blue = act/navigate · Red = late or owes
   an answer (pastel, #C0392B words) · Green = done · Grey = everything else. */
.rs-num{display:flex!important;flex-direction:column;align-items:center;gap:2px;white-space:nowrap}.rs-num .rs-n{font:400 16px var(--k-f-body);color:var(--k-text-2)}
.rs-num .rs-n b{font:700 28px/1.1 var(--k-f-num);color:var(--k-text)}.rs-num .rs-sub{font:600 13px var(--k-f-body);color:var(--k-text-2);min-height:1.3em}.rs-num .rs-lt{color:#C0392B}
@media (prefers-color-scheme:dark){.rs-num .rs-lt{color:var(--k-bad)}}
/* Ryan, 2026-12-18 ("a"): the band is one row, as on Call Sheets: the per-rep breakdown moves behind a "Key" button (popover), the same look and behavior as the Call Sheets Key */
.ky-wrap{position:relative;display:block}.kybtn{font:600 13px var(--k-f-body);color:var(--k-action,#0062C4);background:var(--k-surface,#fff);border:1px solid var(--k-border-2,#C4C9D2);border-radius:var(--k-r-md,8px);min-height:30px;padding:0 12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.kybtn:hover,.kybtn[aria-expanded="true"]{background:var(--k-surface-2,#F2F4F7)}.kybtn:focus-visible{outline:2px solid var(--accent,#0062C4);outline-offset:2px}
.kybtn i{width:9px;height:9px;border-radius:50%;box-sizing:border-box;background:#A6DCC0;border:1.5px solid #2E8B5E}
.ky-pop{position:absolute;right:0;top:calc(100% + 6px);z-index:40;width:max-content;max-width:min(360px,92vw);background:var(--k-surface,#fff);border:1px solid var(--k-border-2,#C4C9D2);border-radius:var(--k-r-md,8px);box-shadow:0 8px 24px rgba(17,19,23,.16);padding:12px 14px;display:flex;flex-direction:column;align-items:flex-start;gap:8px;font:400 13px var(--k-f-body);color:var(--k-text-2,#475467)}
.ky-pop[hidden]{display:none}.ky-pop span{white-space:normal}
@media (max-width:700px){.kybtn{min-height:44px}.ky-wrap{position:static}.mhead:has(.ky-pop){position:relative}.ky-wrap>.ky-pop{left:12px;right:12px;width:auto;max-width:none;top:calc(100% - 6px)}}
.k-chip[data-tone=ok],.k-chip[data-tone=warn]{background:var(--k-neutral-soft);color:var(--k-neutral)}.k-chip[data-tone=ok]::before,.k-chip[data-tone=warn]::before{display:none}
.k-sb1{background:#8A91A0}.k-sb2{background:#7A8191}.k-sb3{background:#6A7182}.k-sb4{background:#5E6575}.k-sb5{background:#3B4150}
.k-hl{border-left-color:var(--k-border);color:var(--k-text)}.k-hl .k-hlbig .k-hlu{background:var(--k-neutral);color:var(--k-surface)}
.k-map .k-st{fill:var(--k-border)}.k-map .k-co{fill:var(--k-border-2)}.k-map .k-xr{stroke:var(--k-text)}.k-map .k-city circle{fill:var(--k-surface);stroke:var(--k-text-2)}
.tcw-plan,.tcw-plat,.tcwrap{--k-tc-plan:var(--k-border-2);--k-tc-plat:var(--k-border-2);--k-tc-plan-ink:var(--k-text-2);--k-tc-plat-ink:var(--k-text-2)}.tcw-plan,.tcw-plat{border-color:var(--k-border-2)}
svg rect[style*="12B76A"]{fill:var(--k-action-soft)!important}.tcwrap svg rect[fill^="#F"],.tcwrap svg rect[fill^="#E"]{fill:var(--k-neutral-soft)!important}.tcwrap svg text{fill:var(--k-text-2)!important}
.item.trow span.ck.n,.trow .ck.n{color:#C0392B}
.blt{margin:2px 0 0;padding-left:18px}.blt li{margin:1px 0}
.bar{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin-bottom:12px}
.tally{font:400 13px var(--k-f-body);color:var(--k-text-2)}.tally b{font:600 16px var(--k-f-num);color:var(--k-text)}.tally small{font:400 12px var(--k-f-body)}
.pick{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.ws>.file{position:sticky;top:8px;max-height:calc(100vh - 16px);overflow-y:auto}
@media (max-width:760px){.ws>.file{position:static;max-height:none}}
/* the builder list is a tight table: one row per builder, one field per cell */
.ws{grid-template-columns:minmax(0,45%) minmax(0,1fr)}   /* Ryan, 2026-12-06: 45/55 on both tabs */
@media (max-width:760px){.ws{grid-template-columns:minmax(0,1fr)}}
.trow{display:grid;grid-template-columns:24px minmax(0,1fr) 30px 96px 30px 58px 50px 104px 64px;gap:6px;align-items:center;padding:4px 10px;font-size:13px;line-height:1.35}
.trow>*{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}.trow>span:last-child{overflow:visible}
.item.trow b{display:inline;font-weight:600;overflow-wrap:normal}.item.trow span{font-size:13px}
.item.trow .ct,.trow .ct{font-size:12px}.trow .chip{margin-left:0}.trow .lt{text-align:right;font-variant-numeric:tabular-nums;color:var(--fg);font-weight:600}.item.trow .st{color:var(--fg)}
.pq-g{display:inline-flex;gap:4px}.pq{display:inline-grid;place-items:center;width:24px;height:22px;border-radius:6px;border:1px dashed var(--k-border-2,#9AA3AF);color:var(--muted);font:700 12px/1 var(--k-f-body);cursor:pointer;background:var(--panel)}
.pq:hover{border-style:solid;color:var(--fg)}.pq.on{border:1.5px dashed #0073E6;color:#0073E6;background:#E8F2FD}.pq.sug{border:1.5px dashed #98A2B3;color:#475467;background:#FFFFFF}
.pq.pq-no,.pk.pq-no{background:#D92D20!important;border:1.5px solid #D92D20!important;color:#FFFFFF!important;transition:none}
.pkst{display:inline-flex;align-items:center;gap:3px}.pkst em{font-style:normal;color:#0073E6;font-size:12px}.pkst.rel .k-rep i{background:#0073E6}
.relbtn{margin-left:auto;background:#FFFFFF;color:#0073E6;border:0;border-radius:6px;font:600 12px/1 var(--k-f-body);padding:6px 10px;cursor:pointer}.relbtn:hover{background:#E8F2FD}
.thead{position:sticky;top:35px;z-index:2;background:var(--panel);border-bottom:1px solid var(--line);font:600 12px var(--k-f-body);color:var(--muted);padding:6px 10px}
.bandbtn{padding:6px 10px}.bandbtn>span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
@media (max-width:760px){.trow{grid-template-columns:20px minmax(0,1fr) 32px minmax(0,1.1fr) 26px 62px 34px;gap:5px}.trow .mk{display:none}.trow .st,.trow .ct{white-space:normal}.bandbtn>span:first-child{white-space:normal}}
.tcpill{display:inline-block;font:600 12px var(--k-f-body);padding:4px 10px;border-radius:var(--k-r-pill);background:var(--k-neutral-soft);color:var(--k-neutral);margin:6px 0 2px}
.tcpill.on{background:var(--k-ok-soft);color:var(--k-ok)}
.tc{display:block;margin:2px 0}.tc text{font-family:var(--f-body)}
.tccap{margin:4px 0 0}.tccap b{color:var(--k-text)}.tcnote{margin:2px 0 0;color:var(--muted);font-size:13px}
.tcmeter{display:flex;align-items:center;gap:10px;margin:6px 0 2px;font-weight:600}.tcmeter>div:last-child{white-space:nowrap}
.tcm{flex:1;height:14px;border:1.5px solid var(--muted);border-radius:3px;overflow:hidden}.tcm div{height:100%;background:var(--k-ok)}
.pick{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.pick .k-btn{min-height:40px;padding:0 16px;font-size:14px}
.bandbtn{display:flex;justify-content:space-between;align-items:center;width:100%;border:0;border-bottom:1px solid var(--line);cursor:pointer;text-align:left;font:600 13px var(--k-f-body);padding:9px 12px;background:var(--k-surface-2);color:var(--k-text)}
.bandbtn>span:last-child{color:var(--k-action);font-size:12px}
.bandbtn.late{color:var(--k-text-2)}.bandbtn:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.tag{display:block;font-size:12px;color:var(--muted)}

.sortb{all:unset;box-sizing:border-box;cursor:pointer;font:inherit;letter-spacing:inherit;text-transform:inherit;color:inherit;white-space:nowrap}.thead .sortb{overflow:visible}.sortb:hover{color:var(--fg)}.sortb[aria-pressed="true"]{color:var(--accent)}.sortb:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:2px}
.trow .lc .k-chip{font-size:12px;padding:2px 7px}.trow .mo{text-align:center;font-variant-numeric:tabular-nums;font-weight:600}.trow .st{text-align:center}
/* stage progression in greys (Ryan, 2026-12-03), early to late: plan in review, plan approved, plat in review, platted, building */
:root{--sg1:#F1F2F4;--sg1t:#4A5163;--sg2:#DADCE1;--sg2t:#343946;--sg3:#B3B8C6;--sg3t:#23262F;--sg4:#6B7285;--sg4t:#FFFFFF;--sg5:#2E323C;--sg5t:#FFFFFF}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--sg1:#2A2D35;--sg1t:#B3B8C6;--sg2:#3A3E48;--sg2t:#D0D3DC;--sg3:#5A6070;--sg3t:#F3F4F6;--sg4:#A3A9B8;--sg4t:#111317;--sg5:#E3E5EA;--sg5t:#111317}}
:root[data-theme="dark"]{--sg1:#2A2D35;--sg1t:#B3B8C6;--sg2:#3A3E48;--sg2t:#D0D3DC;--sg3:#5A6070;--sg3t:#F3F4F6;--sg4:#A3A9B8;--sg4t:#111317;--sg5:#E3E5EA;--sg5t:#111317}
.item.trow .sg,.sg{display:inline-block;width:100%;max-width:96px;box-sizing:border-box;text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;vertical-align:middle;font-size:12px;font-weight:600;border-radius:4px;padding:1px 7px;border:1px solid var(--line);color:var(--muted)}
.item.trow .sg1,.sg1{background:var(--sg1);color:var(--sg1t);border-color:transparent}.item.trow .sg2,.sg2{background:var(--sg2);color:var(--sg2t);border-color:transparent}
.item.trow .sg3,.sg3{background:var(--sg3);color:var(--sg3t);border-color:transparent}.item.trow .sg4,.sg4{background:var(--sg4);color:var(--sg4t);border-color:transparent}
.item.trow .sg5,.sg5{background:var(--sg5);color:var(--sg5t);border-color:transparent}
@media (max-width:760px){.trow .lc{display:none}.item.trow span.k-rep{padding:2px;gap:0;font-size:0}.item.trow span.k-rep i{font-size:12px}}
/* loan check panel, bottom right (Ryan, 2026-12-03) */
.rcol{position:sticky;top:8px;display:flex;flex-direction:column;gap:10px;height:calc(100vh - 16px);min-width:0}
.rcol{gap:0}.rcol>.file{position:static;max-height:none;overflow-y:auto;min-height:60px}.rcol>#file{flex:0 0 var(--top,60%)}.rcol>.loanp{flex:1 1 0}
.rcol.noloan>#file{flex:1 1 auto}.rcol.noloan>.split,.rcol.noloan>.loanp{display:none}
details.k-more{border-top:1px solid var(--k-border);margin-top:6px;padding-top:8px}details.k-more>summary{cursor:pointer;font:600 13px var(--k-f-body);color:var(--k-action);list-style:none}
details.k-more>summary::-webkit-details-marker{display:none}details.k-more>summary::before{content:"+ "}details.k-more[open]>summary::before{content:"− "}
.split{flex:0 0 12px;cursor:row-resize;position:relative;touch-action:none}.split::after{content:"";position:absolute;left:50%;top:4px;width:48px;height:4px;margin-left:-24px;border-radius:2px;background:var(--line)}
.split:hover::after,.split:focus-visible::after,.split.drag::after{background:var(--accent)}.split:focus-visible{outline:none}
@media (max-width:760px){.split{display:none}.rcol>#file{flex:none}}
@media (max-width:760px){.rcol{position:static;height:auto}.rcol>.file{overflow:visible}}
.loanp h3{margin:0 0 8px;font:600 16px var(--k-f-body);color:var(--k-text);display:flex;gap:8px;align-items:center}
.loanp .lsum{margin:4px 0 8px}.loanp .lset{margin:0 0 8px;padding:6px 8px;border-left:3px solid var(--line);background:var(--bg)}
.loanp table{width:100%;border-collapse:collapse;font-size:13px}.loanp td{border-top:1px solid var(--line);padding:4px 6px;vertical-align:top;overflow-wrap:anywhere}
.loanp td:first-child{width:38%;color:var(--muted);font-weight:600}.loanp .nr{color:var(--muted);font-style:italic}.loanp small{color:var(--muted)}
#out{width:100%;min-height:120px;font:13px/1.4 ui-monospace,Menlo,monospace;background:var(--panel);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:8px;box-sizing:border-box}
</style>
<div class="top"><h1>The Rough · allocation · Monday 2026-11-30</h1><p>Every builder on record, in call-window order; <b>*</b> after the lot count = out of scope: no live project of 5 or more lots on the county record (lots shown are the builder's total since 2016). Decide together: Ben, Mike or pass. Each rep takes up to 15; the rest stay in the pool. Pass = nobody takes it now. Keys: <b>B</b>, <b>M</b>, <b>P</b>, and <b>J</b> / <b>K</b> to move.</p></div>
<div class="bar" id="bar"></div>
<div class="ws"><nav class="list" id="list" aria-label="Pool, ranked"></nav><div class="rcol"><article class="file" id="file" aria-live="polite"></article><div class="split" id="split" role="separator" aria-orientation="horizontal" aria-label="Drag to resize the two panels" tabindex="0"></div><aside class="file loanp" id="loan" aria-label="Loan check" aria-live="polite"></aside></div></div>
<section style="margin-top:14px"><div class="acts"><button class="k-btn" id="reset">Clear all picks</button><span id="share" role="status" style="color:var(--muted);font-size:13px"></span><span id="msg" role="status"></span></div>
<p><small id="picknote">Each pick saves the moment you make it, for everyone. Pick Ben or Mike in the Pick column (dashed = not released). Release sends them to the Call Sheets at the next update (6:02 am, or when Claude rebuilds); the load is recorded in each rep's Rough.</small></p></section>
<script>
const D=__DATA__, BANDS=__BANDS__, CAP=__CAP__, RS=__RS__;
const e=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mon=d=>Kit.date(d);
/* loan check as a status chip: clear is green, a loan in place red, anything unsettled amber */
const WEBFLAG=__WEBFLAG__;   /* rules intake.web_presence.flag: only freemail addresses, no company domain (Ryan, 2026-12-10) */
const LTONE=(l,r)=>l==="CLEAR"?"ok":(r&&r.band===1.6)||/IN PLACE/.test(l||"")?"bad":/^(NO ADDRESS|ENTITY MATCH|NO DATA|LOAN INTEL)$/.test(l||"")?"neutral":l?"warn":"neutral";
let armed=false;let P={};try{P=JSON.parse(localStorage.getItem("picks2")||"{}")}catch(_){}
let cur=0;const open={1:true,1.3:true,1.4:true,1.5:true,1.6:true,1.7:true,2:false,3:false,4:false,5:false,6:false,7:false,8:false,99:false};let alOk=false;   /* Ryan, 2026-12-06: "always start the Allocated section ... collapsed" */
/* Ryan, 2026-12-06: "Once a builder Is allocated on the allocation page, It needs to move to an "Allocated" section at the
   very bottom." A Ben or Mike pick leaves its group for Allocated; a Pass stays where it is. */
/* Ryan, 2026-12-07: "I just clicked 'B' ... they seemed to disappear ... That should not happen until I release the picks":
   a Ben or Mike pick stays in its group (dashed in the Pick column) until it is released or already in that rep's Rough */
const AL=99,PS=98;const eb=r=>{const k=key(r),p=P[k];if(p==="Ben"||p==="Mike")return (r.kept===p||(typeof REL!=="undefined"&&REL[k]))?AL:r.band;return p==="Pass"?PS:r.band};
/* Ryan, 2026-12-06: "If they are PASSed, take them off of the Priority Projects and add to the GTM Strategist tab for
   friday clean up". A Pass leaves the list; Ryan's GTM Strategist tab lists it for the Friday clean-up. */
/* Ryan, 2026-12-06 ("C - and regroup them in the Flow section"): Allocation lists only builders that can be picked today
   (the Priority groups) and the Allocated; the rest are on the Flow tab, grouped by what would make them callable. */
const CALL=new Set([1,1.3,1.4,1.5,1.6,AL]);const callable=r=>CALL.has(eb(r));
const key=r=>r.sheet_builder;
function preset(){D.forEach(r=>{if(r.kept&&!(key(r) in P))P[key(r)]=r.kept})}
function save0(){try{localStorage.setItem("picks2",JSON.stringify(P))}catch(_){}}
/* Shared picks (Ryan, 2026-12-03: "B, build the shared picks"): every pick is a document in the board's db, so all
   viewers see the same picks and Claude reads them to load the Rough on Ryan's word. Without the db the page works as
   before, with picks kept in this browser only. */
/* Ryan, 2026-12-14 ("the sourcing app should be a reflection of the GTM Strategy App"; Lead Ledger plan chunk 4): picks and
   releases are made on the GTM app only (its db "picks"). The Sourcing app shows them read-only from the build's snapshot. */
const RO=/*RO*/false,SNAP=/*SNAP*/null,PRT=/*PRT*/"";
/* Ryan, 2026-12-14 (Lead Ledger chunk 4b): Release starts the on-demand "Pick release" run (PRT, GTM app only), which loads
   the released picks and republishes both apps in about 20 minutes; the 6:02 am run is the backstop. The run writes its
   status and result line to db pick_releases; the newest one shows here. */
let PRS=null;const hmET=t=>{try{return new Date(t).toLocaleTimeString("en-US",{hour:"numeric",minute:"2-digit",timeZone:"America/New_York"})}catch(_){return ""}};
function prsLine(){const x=PRS;if(!x)return "";const t=hmET(x.done_at||x.started_at||x.at);
return x.status==="requested"?`Release saved ${t} ET: `+(x.fire==="morning"?"loads in the 6:02 am run.":"loading now (about 20 min).")
:x.status==="running"?`Loading since ${t} ET (about 20 min).`:x.status==="done"?`Loaded ${t} ET: ${x.result||"done"}.`:x.status==="blocked"?`Release stopped ${t} ET: ${x.result||"see the GTM tab"}. It loads in the 6:02 am run.`:""}
async function firePick(id){if(!PRT)return "morning";try{const m=window.claude&&window.claude.use?await window.claude.use("mcp"):null;if(!m)return "morning";
await m.callTool("Claude Code Remote","fire_trigger",{trigger_id:PRT,text:"Pick release doc "+id});return "started"}catch(er){const c=(er&&er.code)||"";
if(c==="approval_required")pmsg("Allow the Pick release run on this page, then press Release again. Otherwise it loads at 6:02 am.");return c==="server_unavailable"||c==="upstream_error"?"unsure":"morning"}}
/* Ryan, 2026-12-14 ("why are there only 4 builders in the Allocation Pool?"): a released pick that was already loaded or
   skipped, for a builder in no Rough now (taken off, or refused at load), no longer holds the builder: it is back in the Pool. */
const STALE=x=>!!(x&&((x.released_at&&x.loaded_at&&!D.some(r=>key(r)===x.builder&&r.kept))
 /* Ryan, 2026-12-16 ("a"): a pick made before the builder's newest Radar approval no longer holds it */
 ||D.some(r=>key(r)===x.builder&&r.since&&String(x.at||"")<r.since)));
const RUN="__RUN__",COL="picks",OK={Ben:1,Mike:1,Pass:1,"":1};let DB=null,UID="",SYNC={},REL={};
const did=k=>k.replace(/[^A-Za-z0-9_-]/g,"_").slice(0,140);
function pmsg(t){const m=document.getElementById("share");if(m)m.textContent=t}
function save(){save0();push()}
async function push(){if(!DB)return;for(const r of D){const k=key(r),v=(k in P)?P[k]:"";if((k in SYNC?SYNC[k]:"")===v)continue;SYNC[k]=v;delete REL[k];delete SUG[k];
try{await DB.collection(COL).doc(did(k)).set({builder:k,pick:v,at:new Date().toISOString(),by:UID||""})}catch(e){pmsg("A pick was not saved for everyone ("+((e&&e.code)||"error")+"); it stays in this browser.")}}}
(async()=>{try{if(RO){P={};REL={};SUG={};(SNAP||[]).forEach(x=>{if(x&&typeof x.builder==="string"&&x.pick in OK&&!STALE(x)){P[x.builder]=x.pick;if(x.released_at)REL[x.builder]={r:String(x.released_at),l:String(x.loaded_at||"")};else if(x.by==="claude-suggested")SUG[x.builder]=1}});preset();draw();pmsg("Ryan picks and releases on the GTM app; shown here as of the last update.");const _rs=document.getElementById("reset");if(_rs)_rs.remove();const _pn=document.getElementById("picknote");if(_pn)_pn.textContent="View only. Ryan picks and releases on the GTM app. A released pick shows a clock icon; a pick with no clock is not released yet.";return}
const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db){pmsg("Picks are saved in this browser only.");return}
try{const u=await c.use("user");UID=u?((await u.id())||""):""}catch(_){}
const t=setTimeout(()=>pmsg("Shared picks have not loaded yet; picks stay in this browser for now."),10000);
db.collection(COL).onSnapshot(sn=>{clearTimeout(t);if(!DB){DB=db;P={};preset();SYNC=Object.assign({},P)}
REL={};SUG={};sn.docs.forEach(d=>{const x=d.data()||{};if(typeof x.builder==="string"&&typeof x.pick==="string"&&x.pick in OK&&!STALE(x)){P[x.builder]=x.pick;SYNC[x.builder]=x.pick;if(x.released_at)REL[x.builder]={r:String(x.released_at),l:String(x.loaded_at||"")};else if(x.by==="claude-suggested")SUG[x.builder]=1}});
save0();draw();pmsg(prsLine()||"Picks are shared: everyone who opens this board sees the same picks.")},
e=>{clearTimeout(t);pmsg("Shared picks are unavailable ("+((e&&e.code)||"error")+"); picks stay in this browser.")})}catch(_){pmsg("Picks are saved in this browser only.")}})();
(async()=>{try{if(RO||!PRT)return;const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db)return;
db.collection("pick_releases").onSnapshot(sn=>{let n=null;sn.docs.forEach(d=>{const x=d.data()||{};if(!n||String(x.at||"")>String(n.at||""))n=x});PRS=n;const l=prsLine();if(l)pmsg(l)},()=>{})}catch(_){}})();
/* Engagement checks answered on the Call Sheets tab (db engage_checks) free a locked dot at once (Ryan, 2026-12-07). */
let ECKA={};(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db)return;
db.collection("engage_checks").onSnapshot(sn=>{const n={};sn.docs.forEach(d=>{const x=d.data()||{};if((x.kind||"check")==="check"&&(x.financing||x.q1||x.q2)){if(x.company_id)n[String(x.company_id)]=1;if(x.builder)n[x.builder]=1}});ECKA=n;draw()},()=>{})}catch(_){}})();
function count(w){return D.filter(r=>P[key(r)]===w).length}
/* Ryan, 2026-12-06 ("use B, and each time a user Is allocted from the main panel, the slot strip reflects the totals"):
   one dot strip per rep, one dot per Rough slot (rules daily_cap.hand_per_rep_per_loop). Dark = in the Rough today; royal blue = allocated here, loads into the Rough on Ryan's word;
   open = an empty slot. A builder that left the Rough (engaged, removed) is not counted again. */
/* Ryan, 2026-12-07: "when I select 'B' ... show the circles 'filling up' in the meter ... I should not be able to choose more
   than are available up top"; "A: Block it". Picked-here counts until it is loaded (or skipped at the load). */
/* Ryan, 2026-12-11 (leads call: "the pool had arrived pre-allocated"; systems-engineer plan, "A"): a pick has one state:
   suggested (the refill's, waiting on Ryan) / picked (Ryan's, not released) / released / in the Rough. Every meter counts
   by state: a suggestion is a hollow dot and never takes a slot; only Ryan's pick or release does. */
let SUG={};
function pstate(r){const k=key(r),p=P[k];if(!(p==="Ben"||p==="Mike"))return "";if(r.kept===p)return "in";if(REL[k])return "released";return SUG[k]?"suggested":"picked"}
function slots(w){const t=w.toLowerCase(),gone=new Set((RS[t]||{}).gone||[]);
/* Ryan, 2026-12-11 ("The rough meter is incorrect"): a locked builder (engaged, waiting on the rep's Quick check) is one
   slot, counted once as "waiting on a check", never also "in the Rough"; once its check is answered the slot opens. */
const LK=(RS[t]||{}).locked||[],isLk=r=>LK.some(([c,b])=>b===r.sheet_builder||b===r.builder||(c&&String(c)===String(r.hsid||r.company_id||"")));
const inR=D.filter(r=>r.kept===w&&(!P[key(r)]||P[key(r)]===w)&&!isLk(r)).length,add=D.filter(r=>{const k=key(r),s_=pstate(r);return P[k]===w&&(s_==="picked"||(s_==="released"&&!REL[k].l))}).length,
sug=D.filter(r=>P[key(r)]===w&&pstate(r)==="suggested").length;
const lk=((RS[t]||{}).locked||[]).filter(([c,b])=>!(ECKA[c]||ECKA[b])).length;   /* engaged, waiting on the rep's check */
return {inR,add,lk,sug,open:Math.max(0,CAP-inR-add-lk)}}
function noRoom(el){if(!el)return;el.classList.add("pq-no");setTimeout(()=>el.classList.toggle("pq-no",false),650);pmsg("No open slot: that rep's Rough is full ("+CAP+" of "+CAP+" with today's picks).")}
function strip(w){const t=w.toLowerCase(),gone=new Set((RS[t]||{}).gone||[]);const LK=(RS[t]||{}).locked||[],isLk=r=>LK.some(([c,b])=>b===r.sheet_builder||b===r.builder||(c&&String(c)===String(r.hsid||r.company_id||"")));
const {inR,add,lk,sug}=slots(w);
const used=Math.min(CAP,inR+add+lk),open=CAP-used,eng=(RS[t]||{}).engaged||0,DU=(RS[t]||{}).due||{};
const late=Math.min(inR,D.filter(r=>r.kept===w&&(!P[key(r)]||P[key(r)]===w)&&!isLk(r)&&Kit.lateDue(DU[r.sheet_builder])).length);
const dots=Array.from({length:CAP},(_,i)=>`<i class="rs-d${i<late?" late":i<inR?" in":i<inR+add?" add":i<inR+add+lk?" lock":i<inR+add+lk+sug?" sug":""}"></i>`).join("");
/* Ryan, 2026-12-10: the Call Sheets meter, one per rep (Ben, Mike), no text beside it; the counts stay on hover */
const tip=`${w}: ${inR} in the Rough${late?` (${late} late)`:""}, ${add} just allocated, ${lk} waiting on a check, ${open} open${sug?` (${sug} suggested, not yet picked)`:""}, ${eng} engaged this week`;
/* 4-color palette (Ryan, 2026-12-15, "a" on the Allocation mock): the dots become numbers, as on the Call Sheets; red only for late */
const sub=[late?`<b class="rs-lt">${late} late</b>`:"",sug?`${sug} suggested`:"",lk?`${lk} waiting on a check`:""].filter(Boolean).join(" · ");
KEYTIP[w]=tip;return `<div class="rs-big rs-num" role="img" aria-label="${tip}" title="${tip}">${Kit.rep(w)}<span class="rs-n"><b>${used}</b> of ${CAP}</span><span class="rs-sub">${late?`<b class="rs-lt">${late} late</b>`:""}</span></div>`}
const KEYTIP={};let keyOpen=false;
/* Ryan, 2026-12-18: one-row band. The breakdown per rep (the same sentence the meter always carried on hover) sits behind "Key"; Enter/Esc/outside click as on Call Sheets */
function bar(){const B=document.getElementById("bar"),rs=`<div class="rs">${strip("Ben")}${strip("Mike")}</div>`;
B.innerHTML=`<div class="ky-wrap"><button type="button" class="kybtn" id="ky-btn" aria-expanded="${keyOpen}" aria-controls="ky-pop" title="What the counts mean"><i></i>Key</button><div class="ky-pop" id="ky-pop" aria-label="Rough counts key"${keyOpen?"":" hidden"}>${["Ben","Mike"].map(w=>`<span>${e(KEYTIP[w])}</span>`).join("")}</div></div>${rs}`;
const kb=document.getElementById("ky-btn"),kp=document.getElementById("ky-pop");kb.onclick=()=>{keyOpen=kp.hidden;kp.hidden=!keyOpen;kb.setAttribute("aria-expanded",String(keyOpen))};
if(!window.__kyWired){window.__kyWired=1;const shut=back=>{keyOpen=false;const p=document.getElementById("ky-pop"),b=document.getElementById("ky-btn");if(p)p.hidden=true;if(b){b.setAttribute("aria-expanded","false");if(back)b.focus()}};
document.addEventListener("keydown",ev=>{if(ev.key==="Escape"&&keyOpen)shut(true)});document.addEventListener("click",ev=>{const w=document.querySelector(".ky-wrap");if(keyOpen&&w&&!w.contains(ev.target))shut(false)})}   /* the refill pause is on the GTM Strategist tab (Ryan, 2026-12-06) */
const c2=document.getElementById("clear2");if(c2){c2.textContent=armed?"Click again to clear":"Clear all choices";c2.onclick=clearAll}

(document.getElementById("out")||{}).value=["Ben","Mike","Pass"].map(w=>w+": "+(D.filter(r=>P[key(r)]===w).map(key).join("; ")||"none")).join("\n")+"\nNot decided: "+D.filter(r=>!P[key(r)]).length+" builders"}
let S={k:"rank",d:1};const PO={Ben:0,Mike:1,Pass:2};
function order(){const idx=D.map((r,i)=>i).filter(i=>callable(D[i]));const BO={};D.forEach((r,i)=>{const b=eb(r);if(!(b in BO))BO[b]=b===AL?1e9:i});
const v=i=>{const r=D[i];return S.k==="stage"?((r.stage_rank||9)*1000+(r.months==null?999:r.months)):S.k==="market"?String(r.market||""):S.k==="lots"?(+r.lots||0):(P[key(r)] in PO?PO[P[key(r)]]:9)};
return idx.sort((a,b)=>{const ba=BO[eb(D[a])],bb=BO[eb(D[b])];if(ba!==bb)return ba-bb;
if(S.k==="rank"){if(ba===1e9){const pa=PO[P[key(D[a])]],pb=PO[P[key(D[b])]];if(pa!==pb)return pa-pb}return a-b}const x=v(a),y=v(b);if(S.k==="pick"&&(x===9||y===9))return x===y?a-b:(x===9?1:-1);const c=typeof x==="string"?x.localeCompare(y):x-y;return c?c*S.d:a-b})}
const sh=(k,l,c)=>`<button type="button" class="sortb${c?" "+c:""}" data-s="${k}" aria-pressed="${S.k===k}" title="${k==="rank"?"Back to rank order":"Sort by "+l.toLowerCase()+(S.k===k?"; click again to reverse":"")}">${l}${S.k===k&&k!=="rank"?(S.d>0?" ↑":" ↓"):""}</button>`;
/* Ryan, 2026-12-15: "the Allocation Pool should default to collapsing the Allocated group. and it should be showing me (0)
   To Be Allocated": one fixed header counts what is left to allocate, shown even at 0; Allocated stays shut until opened */
const toAlloc=()=>D.filter(r=>callable(r)&&eb(r)!==AL&&!P[key(r)]).length;   /* no pick yet */
const pendAlloc=()=>pending().length;   /* picked, waiting for Release: the number the Release button acts on (UX Lead) */
const NONE_LEFT="Nothing left to allocate. Every builder is allocated or passed.";
function list(){let h="",b=0;const nTo=toAlloc(),nP=pendAlloc();h+=`<div class="band">To be allocated (${nTo})</div>`+(nTo?"":`<div class="k-muted" style="padding:10px 12px;font-size:13px">${nP?`Every builder has a pick. ${nP} wait${nP===1?"s":""} for Release.`:NONE_LEFT}</div>`);order().forEach(i=>{const r=D[i];if(eb(r)!==b){b=eb(r);const n=D.filter(x=>eb(x)===b).length;
h+=`<button class="bandbtn${b>4&&b!==AL?" late":""}" data-band="${b}" aria-expanded="${open[b]}"><span>${b===AL?"Allocated":e(BANDS[b])} (${n})</span><span>${open[b]?"Hide":"Show"}</span></button>`}
if(open[b])h+=`<button class="item trow" data-i="${i}" aria-current="${i===cur}" title="${e(r.builder)} · ${e(r.project)} · ${e(r.lots)} lots · ${e(r.stage_short)} · ${e(r.market)}"><span class="n">${i+1}</span><b>${e(r.builder)}</b><span class="lt">${e(r.lots)}${r.oos?"*":""}</span><span class="st">${Kit.stageBar(r.stage_rank,r.stage_name||r.stage_short)}</span><span class="mo">${r.months==null?"—":e(r.months)}</span><span class="mk">${e(String(r.market).split(" / ")[0])}</span><span class="ct ck ${cinfo(r)==="NO"?"n":"y"}" title="${e(cinfo(r)==="NO"?"No phone or email on record":"Contact on record: "+cinfo(r).replace("YES","phone and email").replace("phone and email, no email","phone, no email").replace("phone and email, no phone","email, no phone"))}">${cinfo(r)==="NO"?"✕":"✓"}</span><span class="lc" title="${r.lenders&&r.lenders.length?"Lenders on record for this project: "+e(r.lenders.join(", ")):"Loan check: CLEAR = screened, no construction loan on record covering the project"}">${r.loan_check?Kit.chip(r.loan_check,LTONE(r.loan_check,r)):""}${r.web==="no"?Kit.chip(WEBFLAG,"neutral"):""}</span><span class="pkcell">${pickCell(r)}</span></button>`});
{const ps=D.filter(r=>eb(r)===PS).length;
h+=`<div class="k-muted" style="padding:12px;font-size:13px">${ps?`${ps} passed builder${ps===1?"":"s"} wait${ps===1?"s":""} for Ryan's Friday clean-up. `:""}${D.filter(r=>!callable(r)&&eb(r)!==PS).length.toLocaleString("en-US")} builders that can't be called today are on the ${document.getElementById("m-flow")?'<a class="k-link" href="#flow">Flow tab</a>':"Flow tab in the GTM app"}, grouped by what would make them callable.</div>`}
/* Ryan, 2026-12-07: "add the same blue header ... as well as the section on the left. call the section on the left The Rough" */
const toGo=toAlloc();   /* the same count as the "To be allocated" header (Ryan, 2026-12-15) */
const pend=pending();
document.getElementById("list").innerHTML=`<div class="al-sub"><em class="np">New Prospects</em>The Rough <span>${toGo} to allocate</span>${pend.length&&!RO?`<button type="button" class="relbtn" id="release" title="${PRT?"Released picks load into the reps' Roughs and Call Sheets in about 20 minutes (the 6:02 am run is the backstop)":"Released picks load into the reps' Roughs and Call Sheets at the next update (the 6:02 am run, or when Claude rebuilds)"}">Release ${pend.length} pick${pend.length===1?"":"s"} to Call Sheets</button>`:""}</div><div class="trow thead" title="* out of scope: not on the project list; lots = total since 2016">${sh("rank","#","")}<span>Builder</span>${sh("lots","Lots","lt")}${sh("stage","Stage","st")}<span class="mo" title="Months since the most recent filing, rounded up">Mo.</span>${sh("market","Market","mk")}<span class="ct">Contact</span><span class="lc">Loan check</span>${sh("pick","Pick","")}</div>`+h}
// Ryan 2026-11-30: YES when a phone and an email are on record; otherwise say which is missing
const cinfo=r=>{const p=r.contacts.some(k=>k.phone),m=r.contacts.some(k=>k.email);return p&&m?"YES":p?"YES, no email":m?"YES, no phone":"NO"};
const CT={"phone":"phone","email only":"email","no contact on record":"none","not in HubSpot":"no HubSpot","not matched":"unmatched"};
function file(){const r=D[cur],c=r.contacts,p=P[key(r)];
const ppl=c.length?c.map(k=>`<div><b>${e(k.name)}</b><span>${e(k.title)}</span>${k.phone&&!Kit.isTok(k.phone)?`<span class="ph">${e(k.phone)}</span>`:k.phone?"<span>phone in HubSpot</span>":"<span>no phone</span>"}${k.email&&!Kit.isTok(k.email)?`<small>${e(k.email)}</small>`:""}</div>`).join(""):(r.contact_tag==="not matched"?"Not matched to HubSpot yet.":r.contact_tag==="not in HubSpot"?"Not in HubSpot. Ron adds the company; finding a contact is the first step.":"No contact on record. Finding one is the first step.");
const last=r.hist?(r.spoke?`${e(mon(r.spoke.date))}${r.spoke.who?" · "+e(r.spoke.who):""}: ${e(r.spoke.gist)}`:"The builder has never replied."):((r.contact_tag==="not in HubSpot"?"Not in HubSpot: no history.":r.contact_tag==="not matched"?"Not matched to HubSpot yet.":"No history read yet. Check HubSpot.")+(r.last_outreach?` Last outreach on record: ${e(mon(r.last_outreach))}.`:""));
const att=r.attempt?`${e(mon(r.attempt.date))}, ${e(r.attempt.kind)} by ${e(r.attempt.who)}: ${e(r.attempt.gist)}`:"None on record.";
const know=[r.heads,r.note].filter(Boolean).join(" ");
const oth=r.others.length?Kit.top3(r.others.map(o=>`<div>${e(o.name)}: ${e(o.detail)}</div>`).join(""),r.others.length)+(r.more?`<small>and ${r.more} more</small>`:""):"None on record.";
const BH=Kit.bh(r,{rank:cur+1});
const pk=P[key(r)]||"",ST=pk==="Ben"||pk==="Mike"?Kit.chip((r.kept===pk?"In ":"Allocated to ")+pk+(r.kept===pk?"'s Rough":""),"ok"):pk==="Pass"?Kit.chip("Passed","neutral"):Kit.chip("Not allocated","warn");
const SB=`<section class="loopbar" aria-label="Project status"><span class="lb-l">Project Status</span><span class="lb-k">${e(eb(r)===AL?"Allocated":eb(r)===PS?"Passed":BANDS[r.band]||"")}</span>${ST}${r.loan_check?Kit.chip("Loan check: "+r.loan_check,LTONE(r.loan_check,r)):""}${r.web==="no"?Kit.chip(WEBFLAG,"neutral"):""}${r.entity_flag?Kit.chip(r.entity_flag,"warn"):""}${/^https:\/\//.test(r.web_url||"")?`<a class="k-link" href="${e(r.web_url)}" target="_blank" rel="noopener" style="margin-left:6px;font-size:13px">Website ↗</a>`:""}</section>`;
document.getElementById("file").innerHTML=`${SB}<div class="pick">${RO?"":["Ben","Mike","Pass"].map(w=>`<button class="k-btn pk" data-w="${w}" aria-pressed="${p===w}">${w==="Pass"?"Pass (P)":w+" takes it ("+w[0]+")"}</button>`).join("")}</div>${BH.html}${BH.chart}
<h3 class="k-sec">The builder</h3>
<div class="row"><div>Their other projects</div><div>${oth}</div></div>
<div class="row"><div>Funding today</div><div>${e(r.fund)}</div></div>
<h3 class="k-sec">Our history</h3>
${r.owner?`<div class="row"><div>HubSpot owner</div><div>${e(r.owner)}</div></div>`:""}
${r.hist&&(r.spoke||r.attempt)?`<div class="row"><div>History</div><div><div>Last reply: ${r.spoke?last:"none on record"}</div><div>Last attempt: ${att}</div></div></div>`:""}
<div class="row"><div>Know this</div><div>${know?e(know):"Nothing on record."}</div></div>
<details class="k-more"><summary>More: what a submission needs</summary>
<div class="row"><div>To submit, still get</div><div>${e(r.must.join(" · "))}</div></div></details>
<div class="k-whoend">${Kit.who(c,{primary:false,hsid:r.hsid||r.company_id,hs:r.hs,redraw:()=>file(),empty:r.contact_tag==="not matched"?"Not matched to HubSpot yet.":r.contact_tag==="not in HubSpot"?"Not in HubSpot. Ron adds the company; finding a contact is the first step.":""})}</div>`}
// Ryan 2026-11-30: "for copy that is longer than two sentences, always use bullet points"
function bul(){document.querySelectorAll("#file .tcnote,#file .tccap,#file .row>div:last-child").forEach(el=>{if(el.querySelector("div,ul,a,button"))return;
const parts=el.innerHTML.split(/(?<=[.!?])\s+(?=[A-Z<])/).map(x=>x.trim()).filter(Boolean);if(parts.length<3)return;
const tag=el.tagName==="P"?"div":null;el.innerHTML=`<ul class="blt">${parts.map(x=>`<li>${x}</li>`).join("")}</ul>`})}
function loan(){const r=D[cur],el=document.getElementById("loan");if(!el)return;const L=r.loanp;
const clear=(L&&L.label==="CLEAR")||(!L&&r.loan_check==="CLEAR")||(r.band>1.6&&!L);const rc=el.parentElement;rc.classList.toggle("noloan",clear);if(clear){el.innerHTML="";return}
if(!L){el.innerHTML=`<h3>Loan check</h3><p>${r.band>1.6?"Run only for Priority projects (a project in its call window).":"No loan screen record."}</p>`;return}
const nr=v=>/^not on record$/.test(v)?`<span class="nr">not on record</span>`:e(v);
const ln=L.loans.length?`<h3 style="margin-top:10px">Loans found (${L.loans.length})</h3><table>${L.loans.map(x=>`<tr><td>${e(x[0]||"")}${x[2]?" · "+e(x[2]):""}</td><td>${e(x[1]||"")}${x.length>3?"<br><small>"+e(x.slice(3).join(" · "))+"</small>":""}</td></tr>`).join("")}</table>`:"";
el.innerHTML=`<h3>Loan check ${Kit.chip(L.label,LTONE(L.label,r),"k-lg")}</h3>
<small>${e(L.project)}${L.other?" · checked on this project, not the one shown above":""}${L.decision?" · screen: "+e(L.decision):""}</small>
${L.found?`<p class="lsum"><b>${e(L.found)}</b><br>${e(L.meaning||"")}</p>`:`<p class="lsum">${e(L.summary||"not on record")}</p>`}${L.settle?`<p class="lset"><b>What would make it clear:</b> ${e(L.settle)}</p>`:""}
${L.checks.length?`<table>${L.checks.map(c=>`<tr><td>${e(c[0])}</td><td>${nr(c[1])}</td></tr>`).join("")}</table>`:""}${ln}
${L.source?`<p><small>Source: ${e(L.source)}</small></p>`:""}`}
/* Ryan, 2026-12-03: drag the line between the two right panels; both always fit inside the window */
(()=>{const sp=document.getElementById("split"),rc=sp&&sp.parentElement;if(!sp)return;
const set=f=>{f=Math.min(.85,Math.max(.15,f));rc.style.setProperty("--top",(f*100).toFixed(1)+"%");try{localStorage.setItem("split",f)}catch(_){}};
try{const f=+localStorage.getItem("split");if(f)set(f)}catch(_){}
const fit=()=>{if(innerWidth<=760){rc.style.height="";return}const t=Math.max(8,rc.getBoundingClientRect().top);rc.style.height=Math.max(240,innerHeight-t-8)+"px"};
addEventListener("scroll",fit,{passive:true});addEventListener("resize",fit);setTimeout(fit,0);
let on=false;const mv=ev=>{if(!on)return;const r=rc.getBoundingClientRect();set((ev.clientY-r.top)/r.height)};
sp.addEventListener("pointerdown",ev=>{on=true;sp.classList.add("drag");sp.setPointerCapture(ev.pointerId);ev.preventDefault()});
sp.addEventListener("pointermove",mv);sp.addEventListener("pointerup",()=>{on=false;sp.classList.remove("drag")});
sp.addEventListener("keydown",ev=>{if(ev.key!=="ArrowUp"&&ev.key!=="ArrowDown")return;const cur_=parseFloat(getComputedStyle(rc).getPropertyValue("--top"))/100||.6;set(cur_+(ev.key==="ArrowUp"?-.05:.05));ev.preventDefault();ev.stopPropagation()})})();
let lastCur=-1;
function draw(){if(eb(D[cur])===AL&&!alOk){const j=order().find(i=>eb(D[i])!==AL);if(j!=null)cur=j}if(eb(D[cur])!==AL||alOk)open[eb(D[cur])]=true;bar();list();file();bul();loan();
if(!toAlloc()&&!pendAlloc()&&!alOk){const f_=document.getElementById("file");if(f_)f_.innerHTML=`<p class="k-muted" style="margin:0">${NONE_LEFT} Open Allocated on the left to review a pick.</p>`;const rc_=f_&&f_.closest(".rcol");if(rc_)rc_.classList.add("noloan")}if(cur!==lastCur){lastCur=cur;const f=document.getElementById("file");if(f)f.scrollTop=0}Kit.datesIn(document.getElementById("file"));Kit.datesIn(document.getElementById("loan"));const a=document.querySelector('.item[aria-current="true"]');if(a&&a.scrollIntoView)a.scrollIntoView({block:"nearest"})}
/* Ryan, 2026-12-07: "the sales mgr needs the ability to select ben or mike - and show that In the PICK column, before those
   picks are released to the CALL SHEETs TAB" ("A": released picks load at the next update). Pending = picked here, not yet
   released (dashed); Released = waiting for the next update (solid, clock); In Rough = loaded. */
function pending(){return D.filter(r=>{const k=key(r),p=P[k];return (p==="Ben"||p==="Mike")&&r.kept!==p&&!REL[k]})}
function pickCell(r){const k=key(r),p=P[k]||"";if(p==="Pass")return Kit.chip("Pass","neutral");
if(RO&&(p==="Ben"||p==="Mike")&&r.kept!==p&&!REL[k])return `<span class="pkst" title="Picked by Ryan, not released yet">${Kit.rep(p)}</span>`;if(RO&&!p)return "";
if((p==="Ben"||p==="Mike")&&r.kept===p)return `<span class="pkst in" title="In ${p}'s Rough">${Kit.rep(p)}</span>`;
if((p==="Ben"||p==="Mike")&&REL[k])return `<span class="pkst rel" title="Released ${e(String(REL[k].r).slice(0,10))}: loads into ${p}'s Rough at the next update">${Kit.rep(p)}<em>◷</em></span>`;
return `<span class="pq-g" role="group" aria-label="Pick a rep">${["Ben","Mike"].map(w=>`<span class="pq${p===w?(SUG[k]?" sug":" on"):""}" role="button" tabindex="0" data-pq="${w}" aria-pressed="${p===w&&!SUG[k]}" title="${p===w?(SUG[k]?"Suggested for "+w+" by the refill: click to accept":"Picked for "+w+", not released yet: click to undo"):"Pick for "+w}">${w[0]}</span>`).join("")}</span>`}
/* a suggested pick: clicking its rep accepts it (it becomes Ryan's pick and takes the slot) */
function accept(k,w,el){if(slots(w).open<=0){noRoom(el);return true}delete SUG[k];delete SYNC[k];save();draw();return true}
function quick(i,w,el){if(RO)return;const k=key(D[i]);if(P[k]===w&&SUG[k]){accept(k,w,el);return}if(P[k]===w)delete P[k];else{if(slots(w).open<=0){noRoom(el);return}P[k]=w}save();draw()}
async function release(){if(RO)return;const L=pending();if(!L.length)return;if(!DB){pmsg("Release needs the shared store, which is not available here; tell Claude in chat instead.");return}
const at=new Date().toISOString();L.forEach(r=>REL[key(r)]={r:at,l:""});draw();let bad=0;
for(const r of L){const k=key(r);try{await DB.collection(COL).doc(did(k)).set({builder:k,pick:P[k],at,by:UID||"",released_at:at,released_by:UID||""})}catch(_){bad++;delete REL[k]}}
draw();if(bad){pmsg(`${bad} release${bad===1?"":"s"} not saved; try again.`);return}
let fire="morning";if(PRT){try{const id="pr_"+at.replace(/[^0-9]/g,"").slice(0,14);await DB.collection("pick_releases").doc(id).set({status:"requested",at,by:UID||"",builders:L.map(key)});
fire=await firePick(id);if(fire!=="started")try{await DB.collection("pick_releases").doc(id).set({status:"requested",at,by:UID||"",builders:L.map(key),fire})}catch(_){}}catch(_){}}
pmsg(`Released ${L.length} pick${L.length===1?"":"s"}: `+(fire==="started"?"loading into the reps' Roughs and Call Sheets now (about 20 min).":"they load into the reps' Roughs and Call Sheets in the 6:02 am run."))}
function pick(w){if(RO)return;const k=key(D[cur]);if(P[k]===w&&SUG[k]){accept(k,w,document.querySelector('#file .pk[data-w="'+w+'"]'));return}if(P[k]===w){delete P[k]}else{if((w==="Ben"||w==="Mike")&&slots(w).open<=0){noRoom(document.querySelector('#file .pk[data-w="'+w+'"]'));return}const O=order(),p=O.indexOf(cur);P[k]=w;if(p<O.length-1)cur=O[p+1]}save();draw()}
document.getElementById("list").addEventListener("click",ev=>{const g=ev.target.closest(".bandbtn");if(g){const n=+g.dataset.band;if(open[n]&&eb(D[cur])===n){open[n]=false;bar();list();return}open[n]=!open[n];bar();list();return}});
document.getElementById("list").addEventListener("click",ev=>{if(ev.target.closest("#release")){release();return}const q=ev.target.closest(".pq");if(q){const it=q.closest(".item");if(it)quick(+it.dataset.i,q.dataset.pq,q);return}const b=ev.target.closest(".item");if(!b)return;cur=+b.dataset.i;alOk=true;draw()});
document.getElementById("list").addEventListener("keydown",ev=>{const q=ev.target.closest(".pq");if(q&&(ev.key==="Enter"||ev.key===" ")){ev.preventDefault();ev.stopPropagation();const it=q.closest(".item");if(it)quick(+it.dataset.i,q.dataset.pq,q)}});
document.getElementById("list").addEventListener("click",ev=>{const s=ev.target.closest(".sortb");if(!s)return;const k=s.dataset.s;if(k==="rank"){S={k:"rank",d:1}}else if(S.k===k){S.d=-S.d}else{S={k,d:k==="lots"?-1:1}}list()});
document.getElementById("file").addEventListener("click",ev=>{const b=ev.target.closest("[data-w]");if(b)pick(b.dataset.w)});
document.addEventListener("keydown",ev=>{if(ev.target.closest("textarea,input")||ev.metaKey||ev.ctrlKey||ev.altKey)return;const k=ev.key.toLowerCase();
if(k==="b")pick("Ben");else if(k==="m")pick("Mike");else if(k==="p")pick("Pass");else if(k==="j"){const O=order(),p=O.indexOf(cur);cur=O[Math.min(O.length-1,p+1)];draw()}else if(k==="k"){const O=order(),p=O.indexOf(cur);cur=O[Math.max(0,p-1)];draw()}});
function clearAll(ev){if(RO)return;if(!armed){armed=true;ev.target.textContent="Click again to clear";return}P={};D.forEach(r=>{if(r.kept)P[key(r)]=""});save();armed=false;const r=document.getElementById("reset");if(r)r.textContent="Clear all picks";draw()}
document.getElementById("reset").onclick=clearAll;
preset();draw();
</script>
"""


# Ryan 2026-12-01: "Houston Habitat for Humanity is not a Builder". the lead data definitions leave out land developers and
# nonprofits; these slipped through. Held with the unmapped names, out of the queue.
NOT_A_BUILDER = {"Houston Habitat for Humanity": "a nonprofit (Ryan, 2026-12-01)",
                 "Newland Communities": "a master-planned community developer, not a home builder (Strategist, 2026-12-01; the lead data definitions leave out land developers)"}

# Keenan refreshed the sheet 2026-11-30 1:54pm ET: plat dates linked, every project of 2+ lots, plat_recorded_on separate
SNAP = "sheet-2026-11-30" if RUN == "2026-11-30" else ([os.path.basename(d) for d in sorted(glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")))
                                                         if os.path.basename(d) <= "sheet-" + RUN and os.path.exists(os.path.join(d, "projects.csv"))] or ["sheet-2026-11-30"])[-1]  # newest snapshot on or before the run date


def rough_strip():
    """The Allocation header's slot strip (Ryan, 2026-12-06, option B): per rep, builders that left the Rough (not counted
    again when picked), engaged this week (scripts/rough_kpi.py, the Scoreboard's count) and whether the refill is paused."""
    out = {"paused": False}
    try:
        st = _F.rough_state(RUN)   # through facts.py (systems plan step 6)
        if st is None:
            raise OSError("no Rough view")
    except (OSError, ValueError):
        return out
    import importlib.util as _u
    _sp = _u.spec_from_file_location("rough_kpi", os.path.join(ROOT, "scripts", "rough_kpi.py"))
    K = _u.module_from_spec(_sp); _sp.loader.exec_module(K)
    day = _dt.date.fromisoformat(RUN)
    for tag, r in (st.get("reps") or {}).items():
        now = {x.get("builder", "") for x in (r.get("slots") or []) if x.get("status") == "filled"}
        gone = [x.get("builder", "") for k in ("exited", "removed") for x in (r.get(k) or [])]
        out[tag] = {"locked": [[str(x.get("company_id") or ""), x.get("builder", "")] for x in (r.get("slots") or []) if x.get("status") == "locked"],
                    "gone": sorted({g for g in gone if g and g not in now}), "engaged": len(K.engaged_this_week(st, tag, day)),
                    "due": {x.get("builder", ""): K.loop_status(x, day).get("next_due", "") for x in (r.get("slots") or [])
                            if x.get("status") == "filled" and x.get("arm") == "loop" and int(x.get("touches") or 0) > 0}}   # loop builders that have started (Day 1 = first attempt, Ryan 2026-12-08): the dots turn yellow when late
    try:
        rp = json.load(open(os.path.join(ROOT, "rules", "rough-approved.json"), encoding="utf-8")).get("refill_paused") or {}
        out["paused"], out["paused_since"] = bool(rp.get("value")), rp.get("since", "")
    except (OSError, ValueError):
        pass
    return out


def main():
    rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    unverified = {u["key"] for u in rules.get("builder_unverified", {}).get("rows", [])}
    fp = os.path.join(OUT, "fund-lines.json")
    fund = {r["key"]: r for r in json.load(open(fp, encoding="utf-8"))} if os.path.exists(fp) else {}
    ap = os.path.join(OUT, "areas.json")
    areas = json.load(open(ap, encoding="utf-8")) if os.path.exists(ap) else {}
    import csv as _c
    SUB = {}
    with open(os.path.join(ROOT, "data", SNAP, "projects.csv"), newline="", encoding="utf-8") as fh:
        for r in _c.DictReader(fh):
            m_ = re.search(r"lead stage:\s*([^;]+)", r.get("note") or "")
            SUB[r["site_code"].strip() + "|" + r["builder"].strip()] = m_.group(1).strip() if m_ else ""
    for k in areas:
        areas[k]["substage"] = SUB.get(k, "")
    globals()["SUBSTAGE"] = SUB
    lp = os.path.join(OUT, "areas-local.json")  # Outreach lookup of the local neighborhood name (Ryan, 2026-11-29)
    for k, v in (json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}).items():
        if k in areas and v.get("area") and v.get("confidence") != "low":
            areas[k]["area"], areas[k]["source"] = v["area"], v.get("source", "")
    pool, kept, rich = [], {"Ben": [], "Mike": []}, {}
    for key, name, fname in REPS:
        cards, left = build(key, name, fname, fund, unverified, areas)
        w = sum(c["bucket"] == "Warm" for c in cards)
        print(f"{name}: {len(cards)} builders ({w} warm, {len(cards) - w} in The Rough); left out {len(left)}: " +
              "; ".join(f"{b} ({why})" for b, why in left))
        for c in cards:
            c["was"] = w0 = name.split()[0]
            def they(t):  # the board is read by everyone, so "you" becomes the rep's name
                t = t or ""
                for a_, b_ in (("before you call", "before calling"), ("tell him you owe him", "tell him we owe him"),
                               ("before you pitch", "before pitching"), ("not you: settle who calls", "not the rep who has this builder: settle who calls")):
                    t = t.replace(a_, b_)
                t = re.sub(r"\bYour\b|\byour\b", w0 + "'s", t)
                return re.sub(r"\bYou\b|\byou\b", w0, t)
            c["note"] = they(c["note"]); c["heads"] = they(c["heads"])
            for k in ("spoke", "attempt"):
                if c[k]:
                    c[k] = dict(c[k], gist=they(c[k]["gist"]), who=they(c[k].get("who", "")))
            c["kept"] = "" if c["owner_blank"] else w0
            rich[c["sheet_builder"]] = c
            if c["owner_blank"]:
                pool.append(c)
            else:
                kept[w0].append(c["builder"])
    # Allocation meeting (Ryan, 2026-11-30): one ranked pool of blank-owner builders, picked one at a time
    ep = os.path.join(OUT, EXTRA)
    if os.path.exists(ep):
        extra = [r for r in json.load(open(ep, encoding="utf-8")) if r.get("timely") and not r.get("engaged_within_9_months")
                 and any(c.get("phone") or c.get("email") for c in (r.get("contacts") or []))]
        for r in extra:
            areas.setdefault(r["key"], {"county": r.get("county", ""), "homes_permitted": str(r.get("homes_permitted", "")),
                                         "homes_sold": str(r.get("homes_sold", "")), "area": (r.get("county", "") + " County") if r.get("county") else "",
                                         "substage": SUB.get(r["key"], "")})
            r["_orig"] = r["builder"]
            r["builder"] = {"NEW HOME INC LLC": "New Home Inc"}.get(r["builder"], r["builder"])
            r["hubspot_company_name"] = r["builder"]
            for c in r.get("contacts") or []:
                if (c.get("phone") or "").lower() in ("not on record", "none"):
                    c["phone"] = ""
            r.setdefault("bucket", "Rough")
        cards, _ = build("pool", "Pool", "", fund, unverified, areas, rows=extra)
        for c in cards:
            c["was"], c["kept"] = "", ""
            if not c["must"]:
                c["must"] = ["street address", "the loan they need (construction or AD&C)", "loan amount requested", "when they need the money", "who funds them today"]
            c["contacts"] = [k for k in c["contacts"] if not (k.get("email") or "").lower().endswith("@compass.com")]  # a brokerage address, not the builder's
            if c["builder"] == "City Choice Homes" and c["spoke"]:
                c["spoke"]["gist"] = "Met in person at City Choice's Houston office. The day before, Johan asked for pricing on the other communities."
            if c["fund"].startswith("Not on record"):
                c["fund"] = "Loans not checked for this project. Ask how they fund it."
            pool.append(c); rich[c["sheet_builder"]] = c
        print(f"extra rows in the pool: {len(cards)} of {len(json.load(open(ep, encoding='utf-8')))}")
    # The board (Ryan, 2026-11-30): "let's show all builders, regardless of whether they have contact info ... Projects that
    # are clearly past the window, deprioritize ... do not remove. Building lot by lot are 'infill' builders who should be grouped."
    import importlib.util as _iu
    _sp = _iu.spec_from_file_location("window_rank", os.path.join(ROOT, "scripts", "window_rank.py"))
    WR = _iu.module_from_spec(_sp); _sp.loader.exec_module(WR)
    with open((os.path.join(ROOT, "runs", RUN, "candidates.csv") if RUN != "2026-11-30" else os.path.join(ROOT, "runs", "2026-11-30", "refresh", "candidates.csv")), newline="", encoding="utf-8") as fh:
        cand_all = [r for r in _c.DictReader(fh) if r["status"] == "candidate" and r["key"] not in unverified]
    # Ryan, 2026-12-10 ("one identity, fixed once"): a project a rep said is not the builder's is not on the board, as a
    # lead or as another project (data/registry/not-theirs.csv); the builder leads with its next project, if it has one.
    import registry as _REGM
    _nt_before = {_F.bkey(c.get("builder", "")) for c in cand_all}
    cand_all = _REGM.drop_not_theirs(cand_all)
    NT_GONE = _nt_before - {_F.bkey(c.get("builder", "")) for c in cand_all}   # every project a rep said is not theirs
    cand = {r["key"]: r for r in cand_all}
    with open(os.path.join(ROOT, "runs", RUN, "dryruns", "window-ranking", "window-ranking.csv"), newline="", encoding="utf-8") as fh:
        ranking = list(_c.DictReader(fh))
    if RUN != "2026-11-30":
        # One home (PLAN.md section 1): a builder is in the window if ANY candidate project is (facts.builder_window), and its
        # card leads with that project; the window uses the plat-date rule (facts.window), the same answer as the Call List.
        _pon = WR.F.plat_dates()
        _best = {}
        # Ryan 2026-12-02: the board's picks and the call sheets "always need to be aligned": a builder in a Rough leads with
        # its Rough slot's project (rough-state.json), the same project its call sheet shows.
        _slotp = {}
        _rst = _F.rough_state(RUN)
        if _rst:
            for _rv in _rst.get("reps", {}).values():
                for _sl in _rv.get("slots", []):
                    if _sl.get("builder") and _sl.get("project"):
                        _slotp[_sl["builder"]] = _sl["project"]
        for _r in cand_all:
            _g, _k, _v = WR.F.window(_r, TODAY, _pon)
            _key = (0 if _g in WR.F.IN_WINDOW else 1, _g, _k)
            if _r["builder"] in _slotp:
                _key = (-1 if _r["project"] == _slotp[_r["builder"]] else 2,) + _key
            if _r["builder"] not in _best or _key < _best[_r["builder"]][0]:
                _best[_r["builder"]] = (_key, _g, _v, _r)
        ranking = [{"builder": b_, "key": r_["key"], "group": WR.GROUPS[g_], "verdict": v_}
                   for b_, (k_, g_, v_, r_) in sorted(_best.items(), key=lambda kv: (kv[1][0], kv[0].lower()))]
    # HubSpot facts pulled with this update (scripts/pull_board_hubspot.py; Ryan, 2026-12-03: HubSpot first on any
    # update). Today's file if it exists; else the newest earlier one, and the page says how old it is.
    _hps = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")))
            if p_.split(os.sep)[-3] <= RUN]
    hp_ = _hps[-1] if _hps else os.path.join(OUT, "board-hubspot.json")
    HUB = json.load(open(hp_, encoding="utf-8")) if os.path.exists(hp_) else {}
    HUB_AS_OF = HUB.get("_pulled_at") or (hp_.split(os.sep)[-3] if _hps else "")
    # Ryan, 2026-12-03: a "LOAN CHECK" column, "CLEAR" when the builder passes the loan screen (the Call List's
    # loan_screened: yes = screened, no site-tied construction loan covering three quarters of the lots).
    LOAN_CHECK, CL_KEY = {}, {}
    _clp = os.path.join(ROOT, "runs", RUN, "call-list.csv")
    for _r in (_c.DictReader(open(_clp, encoding="utf-8")) if os.path.exists(_clp) else []):
        CL_KEY[_r["builder"]] = (_r.get("key") or "").strip()
        LOAN_CHECK[_r["builder"]] = {"yes": "CLEAR", "unsure": "UNSURE", "no data": "NO DATA",
                                     "no entity": "NO ENTITY"}.get((_r.get("loan_screened") or "").strip(), "NOT RUN")
    GNUM = {v: k for k, v in WR.GROUPS.items()}
    BANDS = {1: "In the window", 2: "Just past the window, nothing started", 3: "Active Projects in Construction",
             4: "Between windows · plan approved, plat next", 5: "No date on record", 6: "Probably too late", 7: "Not a builder, or not yet mapped to one"}
    STD_MUST = ["street address", "the loan they need (construction or AD&C)", "loan amount requested", "when they need the money", "who funds them today"]
    NO_FUND = "Loans not checked for this project. Ask how they fund it."
    board = []
    for row in ranking:
        if row["key"] not in cand:
            continue   # an excluded (not theirs) or unverified project on an older window ranking
        b, r = row["builder"], cand[row["key"]]
        lots = str(WR.num(r.get("lots_n")) or WR.num(r.get("lots")) or "")
        x = {"builder": b, "project": r["project"], "type": "plan filed" if "plan filed" in r["type"] else "plat recorded",
             "stage": r["stage"].strip(), "filed": (r.get("entered_date_iso") or "").strip() or "not on record", "lots": lots,
             "market": f'{r["metro"]} / {r["county"]}', "key": r["key"]}
        ar = dict(areas.get(r["key"]) or {})
        ar.update({"county": r["county"].strip(), "homes_permitted": r.get("homes_permitted", ""), "homes_sold": r.get("homes_sold", ""),
                   "substage": SUB.get(r["key"], "")})
        ar["area"] = ar.get("area") or (r["county"].strip() + " County")
        h1, h2, ask = headline(x, ar)
        g = GNUM[row["group"]]
        band = (1 if g in (1, 2, 4) else g) if g < 5 else (5 if row["verdict"].startswith("no date") else 6)
        hub = HUB.get(b) or {}
        rc = rich.get(b)
        if rc:
            card = dict(rc)
            card["fund"] = rc["fund"] if (rc.get("sheet_project") or "") == r["project"] else NO_FUND
            card["hist"] = True
            card["owner"] = hub.get("owner") or rc.get("current_owner") or ""   # today's HubSpot pull wins
            if hub.get("last_outreach"):
                card["last_outreach"] = hub["last_outreach"]
            if not card["must"]:
                card["must"] = STD_MUST
        else:
            name = b if not b.isupper() else ((hub.get("hubspot_company_name") or "X") if not (hub.get("hubspot_company_name") or "X").isupper() else b.title())
            contacts = [{"name": c.get("name", ""), "title": c.get("title") or "title not on record", "phone": c.get("phone") or "", "email": c.get("email") or ""}
                        for c in (hub.get("contacts") or []) if c.get("phone") or c.get("email") or c.get("name")]
            note = hub.get("note") or ""
            card = {"builder": re.sub(r"\bLlc\b", "LLC", name.rstrip(", ")), "sheet_builder": b, "contacts": contacts, "spoke": None, "attempt": None,
                    "note": "" if "no hubspot company" in note.lower() else note, "heads": "Condo in the name: confirm single-family before pitching." if "condo" in r["project"].lower() else "",
                    "others": [], "more": 0, "must": STD_MUST, "fund": NO_FUND, "hist": False, "kept": "", "was": "",
                    "last_outreach": hub.get("last_outreach") or "", "owner": hub.get("owner") or "",
                    "hs": f"https://app.hubspot.com/contacts/{PORTAL}/company/{hub['hubspot_company_id']}" if hub.get("hubspot_company_id") else ""}
        oth = [{"name": o["project"], "detail": re.sub(r"\d{4}-\d{2}-\d{2}", lambda m: mon(m.group(0)), WR.place(o, TODAY)[2])}
               for o in cand_all if o["builder"] == b and o["key"] != r["key"]]
        card["others"], card["more"] = oth[:4], max(0, len(oth) - 4)
        if card.get("owner", "").lower() in ("no owner", "none"):
            card["owner"] = ""
        def _n(v):
            try:
                return int(float(str(v).strip()))
            except (TypeError, ValueError):
                return None
        _lots, _hp, _hs = _n(x.get("lots")), _n(ar.get("homes_permitted")), _n(ar.get("homes_sold"))
        _sub = (ar.get("substage") or "").strip()
        # Ryan 2026-11-30: the stage column is the stage and its date, nothing else ("Permits are a different stage";
        # "if Plan is approved you need to show the date or "no date""). Permit detail stays in the detail panel.
        def _md(v):
            try:
                d = _dt.date.fromisoformat(str(v).strip())
                return UI.date(d.isoformat()[:7])
            except ValueError:
                return "no date"
        _sort_sub = 3
        # One home for the label (facts.stage_label, Ryan 2026-12-03): the latest dated step, "no date" only when none is dated.
        _lab = WR.F.stage_label(dict(r, substage=_sub or r.get("substage", "")), TODAY, _pon)
        if x["type"] == "plan filed":
            _stage, _sort_sub = _lab, (2 if _sub == "Plans in review" else 1)
        elif (x.get("stage") or "").strip() == "Building homes":
            _stage = f"Building · {max(_hp or 0, _hs or 0)} of {_lots} lots" if _lots else f"Building · {max(_hp or 0, _hs or 0)} lots"
        else:
            _stage = _lab
            _v = row["verdict"]
            _past = re.match(r"(\d+) days past", _v)
            _sort_sub = 0 if (_v.startswith("in the window") or (_past and int(_past.group(1)) <= 60)) else 3
        card.update({"lots": _lots if _lots is not None else "", "stage_short": _stage, "_sub": _sort_sub if band == 1 else 0})
        card.update({"hl4": hl4(r, x, ar, TODAY, _pon), "loan_check": LOAN_CHECK.get(b, "")})
        # where the project is, for the headline map's link (Ryan, 2026-12-06): a street address, else the county's map
        # point, else a search of the project name in its county (Keenan's sheet; labelled by kind, never as an address)
        import urllib.parse as _uq
        _cty = (x.get("county") or str(x.get("market") or "").split(" / ")[-1]).strip()
        _st = "SC" if _cty in SC_COUNTIES else STATE.get(str(x.get("metro") or str(x.get("market") or "").split(" / ")[0]).strip(), "")
        if "_PLOC" not in globals():
            import csv as _csvl
            _lp = os.path.join(ROOT, "research", "project-locations.csv")
            globals()["_PLOC"] = {(q["builder"], q["project"]): q for q in _csvl.DictReader(open(_lp, encoding="utf-8"))} if os.path.exists(_lp) else {}
        if "_PROJ" not in globals():   # Keenan's sheet rows by key: the board's own row carries no address or map point
            import csv as _csvp
            globals()["_PROJ"] = {(q["site_code"].strip() + "|" + q["builder"].strip()): q for q in
                                  _csvp.DictReader(open(os.path.join(ROOT, "data", SNAP, "projects.csv"), newline="", encoding="utf-8"))}
        _kr = _PROJ.get(str(r.get("key") or ""), {})
        _ad, _la, _lo = ((x.get("address") or _kr.get("address") or "").strip(), (x.get("lat") or _kr.get("lat") or "").strip(),
                         (x.get("lon") or _kr.get("lon") or "").strip())
        _pa = re.search(r"\(([^)]*\d[^)]*)\)", str(x.get("project") or ""))   # new leads carry the street in the project name
        _ad = _ad or (_pa.group(1).strip() if _pa else "")
        _loc = _PLOC.get((str(r.get("sheet_builder") or x.get("builder") or ""), str(x.get("project") or "")), {}) if not (_ad or (_la and _lo)) else {}
        if _loc.get("kind") == "address":
            _ad = _loc["label"]
        _q, _k = ((_ad if re.search(r"\b(NC|SC|TX|GA)\b", _ad) else f"{_ad}, {_cty} County, {_st}"), "address") if _ad else \
                 ((f"{_la},{_lo}", "pin") if _la and _lo else (f"{x.get('project', '')}, {_cty} County, {_st}", "search"))
        if _loc.get("kind") == "address":
            _q = _loc["query"]
        elif _loc.get("kind") == "street":
            _q = _loc["query"]
        card.update({"map": "https://www.google.com/maps/search/?api=1&query=" + _uq.quote(_q), "map_kind": _k, "addr_street": _ad})
        try:   # Ryan, 2026-12-06: a red X at the project's location on the state map (Keenan's lat/lon: centre of the site)
            card["ll"] = [round(float(_la), 5), round(float(_lo), 5)] if _la and _lo else None
        except ValueError:
            card["ll"] = None
        card.update(stage_cols(r, TODAY, _pon))
        card["key"] = r["key"]   # the lead project's key; a rich card carried its 11-28 project's key (found 2026-12-03)
        card.update({"project": r["project"], "market": x["market"], "h1": h1, "h2": h2, "ask": ask, "chart": time_chart(x, ar),
                     "band": band, "group_label": BANDS[band], "verdict": row["verdict"], "sheet_builder": b,
                     "contact_tag": ("phone" if any(c.get("phone") for c in card["contacts"]) else "email only" if any(c.get("email") for c in card["contacts"])
                                     else "no contact on record" if card.get("hs") else "not in HubSpot" if (b in HUB or b in rich) else "not matched")})
        if b == "Hopper Communities" and r["project"].startswith("Sam Newell"):
            # research/plan-approvals/2026-11-29.md: no plan was found at the county under this name
            card["heads"] = ("Our county lookup on Nov 29 could not find a plan under the name Sam Newell. Confirm the project on the call. " + (card.get("heads") or "")).strip()
        board.append(card)
    # Ryan 2026-11-30: "Include those who have an average under 5 lots per project, those who avg 5-9 lots per project and
    # those over 75. Include those in the allocation but flag them. To show they are out of scope." These builders are on
    # Keenan's Builders tab but have no row on the Projects tab (it lists only projects of 10 to 75 lots). The 107 builders
    # Keenan excluded on purpose (balance-sheet, build-to-rent) are not added.
    import csv as _c2
    with open(os.path.join(ROOT, "data", SNAP, "builders.csv"), newline="", encoding="utf-8") as fh:
        btab = list(_c2.DictReader(fh))
    on_board = {c["sheet_builder"] for c in board}
    def _f(v):
        try:
            return float(str(v).strip())
        except (TypeError, ValueError):
            return 0.0
    extra7 = []
    for r in btab:
        name = r["builder"].strip()
        if name in on_board or r["excluded"].strip():
            continue
        np_, nl = _f(r["projects_all"]), _f(r["lots_all"])
        avg = nl / np_ if np_ else 0
        live = _f(r["projects_lots_planned_platted"]) + _f(r["projects_building"])
        why = ("no project of 2 or more lots on the sheet" if not _f(r["projects_in_list"])
               else "no live project of 5 or more lots" if live else "no live project (sold out, built out or stalled)")
        nt_only = _F.bkey(name) in NT_GONE   # its only qualifying projects were marked Not theirs (Ryan, 2026-12-10)
        ly = r["last_year"].strip()
        ly = ly if ly.isdigit() and 1990 < int(ly) < 2100 else ""
        metro = r["metros"].strip() or "metro not on record"
        extra7.append({
            "builder": name, "sheet_builder": name, "band": 5, "group_label": BANDS[5] + " · out of scope", "verdict": "out of scope: " + why, "oos": True,
            "project": "No qualifying project on record" if nt_only else why, "market": metro + (" / " + r["counties"].strip() if r["counties"].strip() else ""),
            "lots": int(nl), "stage_name": "Out of scope", "stage_rank": 7, "months": None, "stage_short": "Out of scope · avg " + (f"{avg:.0f}" if avg else "?") + (" lot" if round(avg) == 1 else " lots"),
            "h1": "No qualifying project on record" if nt_only else f"Out of scope: {why}.",
            "h2": f"{int(np_)} project{'s' if np_ != 1 else ''} and {int(nl)} lot{'s' if int(nl) != 1 else ''} since 2016" + (f"; last built {ly}." if ly else "; last year not on record."),
            "ask": "what they are building now and how big", "chart": '<p class="tcnote">No live project of 5 or more lots on the county record, so there is no time chart.</p>',
            "contacts": [], "spoke": None, "attempt": None, "note": "", "heads": "", "others": [], "more": 0, "must": STD_MUST,
            "fund": "Not checked.", "hist": False, "kept": "", "was": "", "hs": "", "owner": "", "last_outreach": "",
            "contact_tag": "not matched", "_sort": (-(int(ly) if ly else 0), -nl)})
    # Agent Architecture thread, 2026-12-02: on the newer sheets about half of this band has a dated 5+ lot project that is old,
    # sold out or built out, so "No date on record" is untrue for them. Name what is true per builder: the builders whose
    # 5+ lot projects have no date (the list sent to Keenan) stay "No date on record"; the rest read "No project of 5+ lots in scope".
    # The newest list on or before this run (it was read only on the day it was written, so from 2026-12-03 every
    # out-of-scope builder fell back to "No date on record"); a project Keenan's sheet now dates by plat review leaves it.
    _ups = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "keenan", "undated-builders.csv")))
            if p_.split(os.sep)[-3] <= RUN]
    _up = _ups[-1] if _ups else ""
    if RUN != "2026-11-30" and _up:
        _und, _rev = {}, WR.F.review_dates()
        for _r in _c2.DictReader(open(_up, encoding="utf-8")):
            if (_r.get("site_code", "").strip(), _r["builder"].strip()) in _rev:
                continue
            _und.setdefault(_r["builder"].strip(), []).append(_r)
        BANDS[5] = "No date on record"
        BANDS[8] = "Dated, but no live project of 5+ lots in scope"   # Ryan 2026-12-02: keep these out of "No date on record"
        for c in extra7:
            u = _und.get(c["sheet_builder"])
            if u:
                n_, l_ = len(u), sum(int(float(x["lots"] or 0)) for x in u)
                c["group_label"], c["verdict"] = "No date on record", f"no date on record: {n_} project{'s' if n_ != 1 else ''} of 5+ lots undated (on the data fix list)"
                c["h1"] = f"No date on record: {n_} project{'s' if n_ != 1 else ''} of 5+ lots ({l_} lots) with no plat or filing date on the county record."
                c["stage_short"] = "No date on record"
                c["stage_name"], c["stage_rank"] = "No date", 6
            else:
                c["band"], c["group_label"] = 8, BANDS[8]
    extra7.sort(key=lambda c: c.pop("_sort"))
    board += extra7
    # Ryan 2026-11-30: order "In the window" by how soon the construction loan is needed: fresh plats (in the window or
    # up to 60 days past it), then approved plans (plat next), then plans in review, then older plats. Stable inside each.
    # Ryan 2026-12-01: "When not a clear Builder Name, and if it has an LLC, likely that it's an SPV for a land banking
    # partnership. Filter these out unless we can map them to a builder." A bare entity name (LLC, LP, Ltd) with no builder
    # word and no HubSpot company goes to its own group, out of the queue, until Keenan's parent-builder map names the builder.
    _ent = re.compile(r"\b(llc|l\.l\.c|lp|l\.p|llp|ltd|lllp)\b", re.I)
    _word = re.compile(r"home|builder|build|construct|communit|residential|custom|develop|design|propert|realty|craft|contract", re.I)
    # A name Ryan held by hand leaves the board entirely (Ryan, 2026-12-01: Rock Service Station; facts.held_by_ryan)
    _hbr = _F.held_by_ryan()
    board[:] = [c for c in board if not _F.is_held(c.get("sheet_builder") or "", _hbr)]
    unmapped = []
    # Parent-builder map (Ryan 2026-12-01: "we must keep a log of what we find and how we are mapping"): the latest
    # research/parent-builder-map/log-*.csv. A builder found at high or medium confidence returns the entity to the board
    # under that builder's name; developer, land banker and other stay held with the reason; low and not found stay held.
    _maps = sorted(glob.glob(os.path.join(ROOT, "research", "parent-builder-map", "log-*.csv")))
    PBMAP = {}
    if _maps:
        with open(_maps[-1], encoding="utf-8") as fh:
            PBMAP = {r["entity_on_sheet"]: r for r in _c2.DictReader(fh)}
    for c in board:
        m = PBMAP.get(c["sheet_builder"])
        if m and not c.get("oos"):
            if m["class"] == "builder" and m["confidence"] in ("high", "medium"):
                c["heads"] = (f"Builder behind this entity: {m['parent_or_builder']} (parent-builder map, {m['confidence']} confidence). " + (c.get("heads") or "")).strip()
                c["mapped"] = m["parent_or_builder"]
                continue
            if m["class"] in ("developer", "land_banker", "other"):
                why = {"developer": "a land developer, not a builder", "land_banker": "a land-banking entity", "other": "not a builder"}[m["class"]]
                who = f" ({m['parent_or_builder']})" if m.get("parent_or_builder") else ""
                c["band"], c["group_label"] = 7, BANDS[7]
                c["heads"] = (f"Not a builder: {why}{who}, per the parent-builder map. " + (c.get("heads") or "")).strip()
                unmapped.append(c)
                continue
        nb = NOT_A_BUILDER.get(c["sheet_builder"])
        if nb and not c.get("oos"):
            c["band"], c["group_label"] = 7, BANDS[7]
            c["heads"] = ("Not a builder: " + nb + ". " + (c.get("heads") or "")).strip()
            unmapped.append(c)
            continue
        if not c.get("oos") and _ent.search(c["sheet_builder"]) and not _word.search(c["sheet_builder"]) and not c.get("hs"):
            c["band"], c["group_label"] = 7, BANDS[7]
            c["heads"] = ("Not a clear builder name: likely a land-banking or project entity. Held until the parent-builder map names the builder behind it. " + (c.get("heads") or "")).strip()
            unmapped.append(c)
    with open(os.path.join(BOARD_OUT, "unmapped-entities.csv"), "w", newline="", encoding="utf-8") as fh:
        _w = _c2.writer(fh); _w.writerow(["entity_on_sheet", "market", "lead_project", "lots", "stage", "was_group"])
        for c in unmapped:
            _w.writerow([c["sheet_builder"], c["market"], c["project"], c["lots"], c["stage_short"], c.get("verdict", "")])
    # Ryan 2026-12-01: "we don't care about builders who don't have live deals - ben covers hundreds of accounts. these 6 are
    # not speicial." HubSpot ownership no longer presets a pick or counts toward a rep's Rough on the board.
    for c in board:
        c["kept"] = ""
    # Ryan 2026-12-02: "update the artifact to show the PICKS": on a dated build, each rep's current Rough (rough-state.json)
    # shows as that rep's pick, so the board opens on who has what today. Choices made on the board start from it.
    INROUGH = {}
    _rs = _F.rough_state(RUN)
    if RUN != "2026-11-30" and _rs:
        for _rk, _rv in _rs.get("reps", {}).items():
            for _sl in _rv.get("slots", []):
                if _sl.get("builder"):
                    INROUGH[_sl["builder"]] = {"ben": "Ben", "mike": "Mike"}.get(_rk, _rk.title())
        for c in board:
            c["kept"] = INROUGH.get(c["sheet_builder"], "")
        # Ryan, 2026-12-11 (Mike: RiverWILD; Ben: Impression Homes): the board links the same HubSpot company as the call
        # sheet: registry.best_company, which drops ids HubSpot no longer returns (merged) and prefers the builder's own state
        import registry as _REGB, release_creates as _RCB
        # Ryan, 2026-12-11 (gap 5: Speight, Shail, MX4, Clear, Lamco, Arthur Rutenberg, New Home Inc showed no link): a card
        # with no id from the morning pull reads the registry, then the companies this team created (data/hubspot-writes.csv)
        _made = {}
        for _r in _RCB.rd(_RCB.LEDGER):
            if _r.get("op") == "create_company" and _r.get("status") == "verified" and str(_r.get("company_id") or "").isdigit():
                _made[_r["key"]] = _made[_F.bkey(_r.get("builder") or "")] = _r["company_id"]
        for c in board:
            _cur = str(c.get("hubspot_company_id") or "").strip()
            _mk = (c.get("market") or "").split(" / ")
            _st = _F.state_of(_mk[0], _mk[1] if len(_mk) > 1 else "")
            if not _cur.isdigit():
                _cur = _REGB.best_company(c["sheet_builder"], state=_st) or _made.get(_RCB.key_of(c["sheet_builder"])) \
                    or _made.get(_F.bkey(c["sheet_builder"])) or ""
                if not _cur:
                    continue
                c["hubspot_company_id"] = _cur
                c["hs"] = f"https://app.hubspot.com/contacts/{PORTAL}/company/{_cur}"
            _b = _REGB.best_company(c["sheet_builder"], _cur, state=_st)
            if _b and _b != _cur:
                c["hubspot_company_id"] = _b
                c["hs"] = f"https://app.hubspot.com/contacts/{PORTAL}/company/{_b}"
        # Ryan, 2026-12-11 (noon call: "New Home Inc appeared in the pool despite already sitting on his call sheet";
        # systems engineer: identity in one place): one builder = one registry id (facts.bkey), whatever name a tab uses.
        # A builder in a rep's Rough is one row on the board; every other row of that builder folds into it (its project
        # joins "Their other projects"). With no row in a Rough, duplicate rows in the Pool fold into the best-ranked one.
        _bk = lambda c: _F.bkey(c.get("sheet_builder") or c.get("builder") or "", str(c.get("hubspot_company_id") or "").strip() or None)
        _by = {}
        for c in board:
            _by.setdefault(_bk(c), []).append(c)
        _fold = set()
        for _k, _rows in _by.items():
            if len(_rows) < 2 or _k in ("", "n:"):
                continue
            _prim = next((c for c in _rows if c.get("kept")), None)
            _pool = [c for c in _rows if isinstance(c.get("band"), (int, float)) and c["band"] < 3]
            if _prim is None:
                if len(_pool) < 2:
                    continue
                _prim = min(_pool, key=lambda c: (c.get("band", 9), c.get("_sub", 0)))
                _rows = _pool
            for c in _rows:
                if c is _prim:
                    continue
                _fold.add(id(c))
                print("  fold: %s (%s) -> %s" % (c.get("sheet_builder"), c.get("group_label", ""), _prim.get("sheet_builder")))
                _prim.setdefault("others", []).append({"name": c.get("project", ""), "detail": (c.get("stage_short") or c.get("group_label") or "")
                                                      + " · same builder listed as " + (c.get("sheet_builder") or "")})
        if _fold:
            print("folded %d duplicate board row(s) into their builder (registry id)" % len(_fold))
            board[:] = [c for c in board if id(c) not in _fold]
        _miss = sorted(set(INROUGH) - {c["sheet_builder"] for c in board})
        if _miss:
            print("IN A ROUGH BUT NOT ON THE BOARD: " + ", ".join(_miss))
    # Ryan, 2026-12-16 ("a"): Pinnacle Homes USA, released from the Radar for the D-040 pilot, was hidden on the Pool by
    # his Dec 3 "Pass". A builder back with a newly approved Radar lead starts fresh: "since" = the newest approval time,
    # and the board ignores any pick made before it (STALE in the page).
    try:
        import load_approved as _LAS
        _calls, _lt, _ = _LAS.approved_calls(RUN)
        _rows = {r["id"]: r for r in _lt.get("rows", [])}
        _nb = lambda s: re.sub(r"[^A-Z0-9 ]", "", re.sub(r"\s*\(.*?\)", "", str(s or "")).upper().replace(",", " ")).replace(" LLC", "").replace(" INC", "").strip()
        _since, _proj = {}, {}
        for _i, _cl in _calls.items():
            if _cl.get("decision") == "Approve" and _rows.get(_i):
                _k = _nb(_rows[_i].get("builder"))
                _since[_k] = max(_since.get(_k, ""), str(_cl.get("at") or ""))
                _proj[(_k, _nb(_rows[_i].get("project")))] = _rows[_i]
        for c in board:
            if _since.get(_nb(c.get("sheet_builder"))):
                c["since"] = _since[_nb(c.get("sheet_builder"))]
            # the approved lead passed every gate, its call window included: it is a Priority project on the Pool even
            # when the sheet has no stage date (Pinnacle's Providence Road sat under "No date on record", unseen)
            _ld = _proj.get((_nb(c.get("sheet_builder")), _nb(c.get("project"))))
            if _ld and c.get("band") not in (1, 1.3, 1.4, 1.5, 1.6):
                c["band"], c["group_label"] = 1, BANDS[1]
                if not c.get("loan_check") or c.get("loan_check") == "NOT RUN":
                    c["loan_check"] = str(_ld.get("loan") or "NOT RUN")
    except (SystemExit, Exception) as _e:   # no Radar files for this run: no "since", picks apply as before
        print(f"note: no Radar approval times for the board ({type(_e).__name__})")
    if RUN != "2026-11-30":
        # Ryan, 2026-12-03: "use any info that Keenan has to include". A card with no contact takes the named contacts
        # from Keenan's new-leads tab (the newest runs/<d>/new-leads-contacts.csv on or before this run), as the call
        # sheets do, so the board and the call sheets show the same people.
        _lc, _lcw = _F.lead_contact_rows(RUN)   # per builder, the newest snapshot that has its contacts (Ryan, 2026-12-11)
        for c in board:
            if c.get("contacts") or c["sheet_builder"] not in _lc:
                continue
            ks, seen = [], set()
            for _lr in _lc[c["sheet_builder"]]:
                for _i in ("1", "2"):
                    nm = (_lr.get(f"contact_{_i}_name") or "").strip()
                    if not nm or nm in seen:
                        continue
                    seen.add(nm)
                    ks.append({"name": nm, "title": (_lr.get(f"contact_{_i}_title") or "").strip() or "title not on record",
                               "phone": (_lr.get(f"contact_{_i}_phones") or "").split(";")[0].strip(),
                               "email": (_lr.get(f"contact_{_i}_emails") or "").split(";")[0].strip()})
            if ks:
                c["contacts"] = ks
                c["contact_tag"] = "phone" if any(k["phone"] for k in ks) else "email only" if any(k["email"] for k in ks) else c["contact_tag"]
                c["note"] = ((c.get("note") or "") + " Contacts from the lead upload ("
                             + _lcw[c["sheet_builder"]] + "); how the builder was confirmed: "
                             + (_lc[c["sheet_builder"]][0].get("builder_basis") or "not on record") + ".").strip()
    if RUN != "2026-11-30":
        # Ryan, 2026-12-03: "change "In the Window" to "Priority Projects" / only show those with a clear loan check /
        # add another group called "Priority UNCLEAR LOAN" / add another group called "Priority LOAN IN PLACE"".
        # LOAN IN PLACE: the loan screen found an open construction loan on the card's own project (decisions-loan.csv
        # decision "drop", or the Call List's recorded_loan drop). UNCLEAR: anything but CLEAR (UNSURE, NO DATA,
        # NO ENTITY, NOT RUN).
        _drop, _LENDER = set(), {}
        _dlp = os.path.join(ROOT, "runs", RUN, "decisions-loan.csv")
        for _r in (_c.DictReader(open(_dlp, encoding="utf-8")) if os.path.exists(_dlp) else []):
            if (_r.get("decision") or "").strip() == "drop":
                _drop.add(_r["key"].strip())
                # Ryan, 2026-12-03: "show the Lender where it currently says "IN PLACE"": the lenders on the recorded
                # loans, most loans first (decisions-loan.csv mortgage_detail: "date; lender; amount; county; address" || ...)
                _cnt = {}
                for _m in (_r.get("mortgage_detail") or "").split("||"):
                    _f = [x.strip() for x in _m.split(";")]
                    if len(_f) > 1 and _f[1]:
                        _l = re.sub(r"\s*\(.*?\)", "", _f[1]).strip() or _f[1]
                        _cnt[_l] = _cnt.get(_l, 0) + 1
                _LENDER[_r["key"].strip()] = [l for l, _n in sorted(_cnt.items(), key=lambda kv: -kv[1])]
        _cdp = os.path.join(ROOT, "runs", RUN, "candidates.csv")
        for _r in (_c.DictReader(open(_cdp, encoding="utf-8")) if os.path.exists(_cdp) else []):
            if (_r.get("drop_reason") or "").strip() == "recorded_loan":
                _drop.add(_r["key"].strip())
        # Ryan, 2026-12-07: "instead of 'unsure' change to 'No Address' ... If there is a problem with the Entity Match, say
        # 'entity match' and group those together": the unclear group splits by what blocks the screen
        BANDS[1], BANDS[1.3], BANDS[1.4], BANDS[1.5], BANDS[1.6] = ("Priority Projects", "Priority NO ADDRESS", "Priority ENTITY MATCH",
                                                                   "Priority LOAN UNCLEAR", "Priority LOAN IN PLACE")
        # Ryan, 2026-12-07 ("A: 3 groups", after the UX Lead and GTM Strategist panel): Priority Projects holds CLEAR and the
        # passes with a small flag (NO ADDRESS, ENTITY MATCH, NO DATA, LOAN INTEL: no loan found on the builder's site);
        # UNCLEAR = a loan found on or near the site whose type or lot coverage can't be read; LOAN IN PLACE unchanged.
        BANDS[1.5] = "Priority UNCLEAR"
        def _code(r):
            sc_ = (r.get("status_code") or "").strip()
            if sc_:
                return {"LOAN UNCLEAR": "UNCLEAR"}.get(sc_, sc_)
            if r.get("decision") == "keep":
                return "CLEAR"
            if r.get("decision") != "unsure":
                return None
            mm, em = (r.get("match_method") or "").lower(), (r.get("entity_name_matched") or "").strip()
            if not em or mm.startswith("none") or "search-weak" in mm:
                return "ENTITY MATCH"
            if (r.get("loan_kind") or "").lower().startswith("unsure"):
                return "UNCLEAR"   # a loan was found; its kind can't be read (Sangster's Builders Capital loan)
            why = ((r.get("site_check_method") or "") + " " + (r.get("reason") or "")).lower()
            if ("before the" in why and "filing" in why) or "no property address" in why or "cannot rule out" in why:
                return "LOAN INTEL"
            if why.startswith("none") or any(w in why for w in ("no site", "no coordinates", "no address", "not possible", "no street address")):
                return "NO ADDRESS"
            return "UNCLEAR"
        _LEAD = {}
        for _r in (_c.DictReader(open(_dlp, encoding="utf-8")) if os.path.exists(_dlp) else []):
            _LEAD[(_r.get("key") or "").strip()] = _code(_r)
        for c in board:
            if c.get("band") == 1 and _LEAD.get((c.get("key") or "").strip()):
                c["loan_check"] = _LEAD[c["key"].strip()]
        for c in board:
            if c.get("band") != 1:
                continue
            if (c.get("key") or "").strip() in _drop:
                _ls = _LENDER.get((c.get("key") or "").strip()) or []
                c["band"], c["group_label"] = 1.6, BANDS[1.6]
                c["loan_check"] = (_ls[0] + (f" +{len(_ls) - 1}" if len(_ls) > 1 else "")) if _ls else "lender not on record"
                c["lenders"] = _ls
            elif c.get("loan_check") != "CLEAR":
                c["loan_check"] = {"NO ENTITY": "ENTITY MATCH", "UNSURE": "UNCLEAR", "LOAN UNCLEAR": "UNCLEAR"}.get(c.get("loan_check"), c.get("loan_check"))
                if c.get("loan_check") in ("NO ADDRESS", "ENTITY MATCH", "NO DATA", "LOAN INTEL"):
                    c["group_label"] = BANDS[1]   # passes, flagged in the Loan check column
                else:
                    c["band"], c["group_label"] = 1.5, BANDS[1.5]
            else:
                c["group_label"] = BANDS[1]
    # One door (2026-12-16 plan, agreed by the System Engineer and the GTM Strategist; D-047): a builder is offered for a
    # pick only when the gate engine offers one of its projects (runs/<d>/pool.json offer=yes). Every other Priority row
    # waits under "Not offered by the gates" with the gate that holds it, not callable. No pool.json = nothing offered.
    if RUN != "2026-11-30":
        import pool as _POOLB
        _pr = _POOLB.load(RUN)
        _pbb = _POOLB.by_builder(_pr)
        BANDS[1.9] = "Not offered by the gates"
        for c in board:
            if c.get("band") in (1, 1.3, 1.4, 1.5, 1.6) and not c.get("kept"):
                _rows = _pbb.get(_POOLB.bid(c.get("sheet_builder") or c.get("builder")), [])
                _off = next((r for r in _rows if r.get("offer_builder")), None)
                if _off:
                    c["pool_key"], c["company_pool"] = _off["key"], _off.get("company_id", "")
                    c["since"] = max(str(c.get("since") or ""), str(_off.get("approved_at") or ""))
                else:
                    _h = "no pool.json for this run" if _pr is None else \
                        next((r.get("hold") for r in _rows if r.get("hold")), "no engine row")
                    c["band"], c["group_label"], c["gate_fail"] = 1.9, BANDS[1.9], _h
        try:   # check_run "one_door" reads this: every callable row must carry its pool.json key
            os.makedirs(BOARD_OUT, exist_ok=True)
            json.dump([{"builder": c.get("sheet_builder"), "pool_key": c.get("pool_key", ""), "kept": c.get("kept", "")}
                       for c in board if c.get("band") in (1, 1.3, 1.4, 1.5, 1.6) and not c.get("kept")],
                      open(os.path.join(BOARD_OUT, "board-callable.json"), "w", encoding="utf-8"), indent=0)
        except OSError:
            pass
    if RUN != "2026-11-30":
        # Ryan, 2026-12-03: "create a third panel in the bottom right corner that address infomation around the loan check.
        # If Unsure, give all the necessary fields that you'd normally check to see if it is "clear" and give a summary of
        # why". The record shown is the one the label comes from: the lead project's drop for LOAN IN PLACE, else the Call
        # List project the builder's loan check was run on (decisions-loan.csv, Elementix).
        _DL = {(_r.get("key") or "").strip(): _r for _r in (_c.DictReader(open(_dlp, encoding="utf-8")) if os.path.exists(_dlp) else [])}
        _PN = {(_r.get("key") or "").strip(): _r.get("project", "") for _r in (_c.DictReader(open(_cdp, encoding="utf-8")) if os.path.exists(_cdp) else [])}
        # Ryan, 2026-12-03: "Make the description intuitive and concise": the plain two-line reading of each screen
        # (what was found / what it means) and the document that would settle it, from the newest loan-clarity.csv.
        _lcs = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "loan-clarity.csv"))) if p_.split(os.sep)[-2] <= RUN]
        _LC = {(_r.get("key") or "").strip(): _r for _r in (_c.DictReader(open(_lcs[-1], encoding="utf-8")) if _lcs else [])}
        def _v(x):
            x = (x or "").strip()
            return x if x else "not on record"
        for c in board:
            if c.get("band") not in (1, 1.3, 1.4, 1.5, 1.6):
                continue
            k = c["key"] if (c["band"] == 1.6 or c["key"] in _DL) else (CL_KEY.get(c["sheet_builder"]) or c["key"])
            d = _DL.get(k)
            lp = {"label": c.get("loan_check") or "NOT RUN", "project": _PN.get(k, "") or c["project"], "other": k != c["key"]}
            if not d:
                lp["summary"] = ("This county has no mortgage records in Elementix, so the project cannot be screened. It stays eligible, flagged (Ryan, 2026-12-01)."
                                 if lp["label"] == "NO DATA" else "No loan screen record for this project.")
                lp["checks"], lp["loans"], lp["settle"], lp["source"] = [], [], "", ""
                c["loanp"] = lp
                continue
            why = (d.get("reason") or "").strip()
            m = re.split(r"\s*(?:Settled by:|Would settle it:|Would settle:)\s*", why, maxsplit=1)
            lp["summary"], lp["settle"] = m[0], (m[1] if len(m) > 1 else "")
            lp["decision"] = f'{d.get("decision", "")} (confidence {d.get("confidence", "")})'
            lp["source"] = (d.get("source") or "").strip()
            since = (d.get("entered_date_iso") or "").strip()
            lp["checks"] = [
                ["Who borrowed: the builder's legal entity", _v(d.get("entity_name_matched")) + (f' · {d["match_method"]}, confidence {d.get("match_confidence", "")}' if (d.get("match_method") or "").strip() else "")],
                ["Loans on that entity since the filing" + (f" ({since})" if since else ""), _v(d.get("mortgages_since_count"))],
                ["Where: is a loan on this site?", _v(d.get("site_check_result")) + (f' · method: {d["site_check_method"]}' if (d.get("site_check_method") or "").strip() else "")],
                ["Related LLCs checked", _v(d.get("related_entities_checked")) + (f' · loans on the site: {d["related_mortgages_on_site"]}' if (d.get("related_mortgages_on_site") or "").strip() else "")],
                ["Kind: construction loan, or lot / land / A&D / bank line", " · ".join(x for x in ((d.get("loan_kind") or "").strip(), (d.get("loan_pattern") or "").strip(), (d.get("loan_pattern_note") or "").strip()) if x) or "not on record"],
                ["Still open?", _v(d.get("still_open"))],
                ["Lots covered (3/4 or more = already financed)", (f'{d["lots_financed"].strip()} of {c.get("lots") or "?"} lots' if (d.get("lots_financed") or "").strip() else "not on record")],
                ["Bank lines (talking point, never counts as financed)", _v(d.get("bank_facilities"))],
            ]
            lp["loans"] = [[y.strip() for y in x.split(";")] for x in (d.get("mortgage_detail") or "").split("||") if x.strip()]
            pl = _LC.get(k)
            if pl:
                lp["found"], lp["meaning"] = (pl.get("found") or "").strip(), (pl.get("meaning") or "").strip()
                st_ = (pl.get("what_would_make_it_clear") or "").strip()
                if st_:
                    ids = (pl.get("document_ids") or "").strip()
                    lp["settle"] = st_ + (f" ({pl['county'].strip()} doc {ids})" if ids and not ids.startswith("not on record") else "") + (f" · who: {pl['who'].strip()}" if (pl.get("who") or "").strip() else "")
            c["loanp"] = lp
    # Ryan, 2026-12-10 (from Ben, after Level Up Contracting declined): a builder with no website (only freemail addresses, no
    # company domain; facts.web_presence) sorts last inside its group and shows a NO WEBSITE flag. A fact, never a gate.
    # Ryan, 2026-12-11 ("A with the 3 conditions", D-020): a Priority builder with no website found after a lookup and only
    # personal-domain emails waits in "Priority NEEDS REVIEW" (Ryan picks to release it); every hold is logged for the
    # Dec 18 review. A builder with no lookup yet keeps its group and is queued (runs/<d>/web-lookup-queue.csv).
    _WL = _F.web_lookups()
    _BFLAGS = _F.builder_flags(RUN)
    _wp = os.path.join(ROOT, "data", "hubspot-writes.csv")
    _OURS = {r["company_id"] for r in (_c2.DictReader(open(_wp, encoding="utf-8")) if os.path.exists(_wp) else [])
             if r.get("company_id") and (r.get("op") in ("create_company", "") ) and r.get("status") in ("created", "verified")}
    BANDS[1.7] = _F.WEB.get("hold_label", "Needs review: web presence")
    _holds = []
    for c in board:
        _wb = c.get("sheet_builder") or c.get("builder") or ""
        # known to us (expert panel, Dec 11): a HubSpot relationship (an owner, a logged touch, a deal history) passes
        # An owner this team set on a company it created (data/hubspot-writes.csv) is not a relationship (Ryan, 2026-12-11,
        # LEMA: "this example needs to be verified further and should not make it to the allocation pool").
        _own = c.get("owner") and str(c.get("hubspot_company_id") or "") not in _OURS
        c["known"] = bool(_own or c.get("last_outreach") or c.get("hist") is True)
        _em = _F.web_presence(_wb, str(c.get("hubspot_company_id") or "") or None, RUN)[0]
        _v, _src, _hold, _url = _F.web_status(_wb, str(c.get("hubspot_company_id") or "") or None, RUN, _WL, known=c["known"])
        c["web"], c["web_email"], c["web_src"], c["web_url"] = _v, _em, _src, _url
        _F.mark_personal_emails(c.get("contacts"), _em)
        c["entity_flag"] = _F.entity_name_flag(_wb)
        # Short-term flagged pass (Ryan, 2026-12-21): a builder the gate engine passed at the homebuilder gate with a flag
        # (facts.builder_flags, the one home) is not moved to Needs review here; the rep card carries the flag instead.
        if _hold and _F.bkey(_wb) in _BFLAGS:
            _hold = False
        if str(c.get("group_label", "")).startswith("Priority") and not c.get("kept") and _hold:
            c["band"], c["group_label"] = 1.7, BANDS[1.7]
            c["web_held"] = True
            c["verdict"] = "needs review, web presence: " + _src.replace("web lookup: ", "") + " and no company email (D-020)"
            _holds.append({"builder": _wb, "project": c.get("project", ""), "reason": _src, "held_on": RUN})
    _wlq = _iu.spec_from_file_location("web_lookup", os.path.join(ROOT, "scripts", "web_lookup.py"))
    _WLQ = _iu.module_from_spec(_wlq); _wlq.loader.exec_module(_WLQ)
    _queue = _WLQ.queue(board, RUN)
    for _name, _rows, _cols in (("web-holds.csv", _holds, ["builder", "project", "reason", "held_on"]),
                                ("web-lookup-queue.csv", _queue, ["builder", "web", "why"])):
        with open(os.path.join(ROOT, "runs", RUN, _name), "w", newline="", encoding="utf-8") as _f:
            _w = _c2.DictWriter(_f, fieldnames=_cols); _w.writeheader(); _w.writerows(_rows)
    board.sort(key=lambda c: (c["band"], _F.web_last(c["web"]), c.pop("_sub", 0)))
    # CLAUDE.md: "Engaged or later never enters the Rough." A builder in a rep's My Projects (owned, Engaged or later, with a
    # live project; scripts/rough_kpi.py my_projects) is not allocatable: it leaves the Priority groups for the Flow tab
    # (Ryan, 2026-12-07: "fix the flag" -- Ben Stout and JR Homes showed as allocatable while in Ben's My Projects).
    _rk = _iu.spec_from_file_location("rough_kpi", os.path.join(ROOT, "scripts", "rough_kpi.py"))
    _RK = _iu.module_from_spec(_rk); _rk.loader.exec_module(_RK)
    _mine = {m["builder"]: tag for tag, ms in (_RK.my_projects(os.path.join(ROOT, "runs", RUN), TODAY) or {}).items() for m in ms}
    BANDS[9] = "Engaged: in a rep's My Engaged Builders"
    _mine_id = {str(m.get("company_id")): tag for tag, ms in (_RK.my_projects(os.path.join(ROOT, "runs", RUN), TODAY) or {}).items() for m in ms}
    for c in board:
        t_ = _mine.get(c["sheet_builder"]) or _mine_id.get(str(c.get("hs") or "").rstrip("/").split("/")[-1])
        if t_ and not c.get("kept"):
            c["band"], c["group_label"] = 9, BANDS[9]
            c["heads"] = (f"Engaged: in {t_.title()}'s My Engaged Builders, so not allocated to the Rough. " + (c.get("heads") or "")).strip()
    # Ryan, 2026-12-14 ("If they are engaged, but show no ownership, they still go the Rough"): the HubSpot stage alone no
    # longer moves a builder to the Engaged group; only a rep's My Engaged Builders (above) keeps it off the Pool.
    page = DRAFT.replace("__DATA__", json.dumps(board).replace("</", "<\\/")).replace("__BANDS__", json.dumps(BANDS)).replace("__WEBFLAG__", json.dumps(_F.WEB["flag"])).replace("__RS__", json.dumps(rough_strip())).replace("__CAP__", str(_F.rough_size()))
    if INROUGH:   # picks start from today's Rough: a fresh store per run date, and the tally says "in Ben's Rough"
        page = page.replace('localStorage.getItem("picks2")', f'localStorage.getItem("picks-{RUN}")').replace('localStorage.setItem("picks2"', f'localStorage.setItem("picks-{RUN}"')
        page = page.replace("(${k} already ${w}'s)", "(${k} in ${w}'s Rough today)")
    page = page.replace("The Rough · allocation · Monday 2026-11-30", "The Rough · allocation · " + (_dt.date.fromisoformat(RUN).strftime("%A ") + RUN))
    page = page.replace("__RUN__", RUN)
    if RUN != "2026-11-30":
        try:
            _ts = _dt.datetime.strptime(HUB_AS_OF, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc) - _dt.timedelta(hours=5)
            _asof = UI.stamp(_ts)
        except (ValueError, NameError, TypeError):
            _asof = "not pulled today"
        page = page.replace("<p>Every builder on record", f"<p><b>HubSpot as of {_asof}.</b> Every builder on record", 1)
    os.makedirs(BOARD_OUT, exist_ok=True)
    with open(os.path.join(BOARD_OUT, "allocation.html"), "w", encoding="utf-8") as fh:
        import facts as _FW   # Ryan, 2026-12-25 ("A"): no page names a person as the data source; stored text is reworded on the page's copy
        fh.write(_FW.plain_words(page))
    from collections import Counter as _Ct
    bc = _Ct(c["band"] for c in board)
    print(f"allocation board: {len(board)} builders; bands " + " / ".join(str(bc.get(i, 0)) for i in range(1, 9)) +
          f"; rich {sum(1 for c in board if c['hist'])}, minimal {sum(1 for c in board if not c['hist'])}; " +
          ", ".join(f"{k}: {v}" for k, v in _Ct(c["contact_tag"] for c in board).items()) +
          f"; kept Ben {sum(1 for c in board if c['kept'] == 'Ben')}, Mike {sum(1 for c in board if c['kept'] == 'Mike')}")
    print("fund lines:", "loaded" if fund else "MISSING (placeholder text used)")


if __name__ == "__main__":
    main()
