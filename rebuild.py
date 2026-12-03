#!/usr/bin/env python3
"""Rebuild of the allocation board from SPEC.md (v0, 2026-12-03). Stdlib only.

Usage: python3 rebuild.py  -> writes rebuilt-board.csv (and prints checks)
"""
import csv
import json
import math
import os
import re
from collections import Counter, OrderedDict
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "inputs")
TODAY = date(2026, 12, 3)

SUB, PLAN, LAND = "Project (subdivided)", "Project (plan filed)", "Builder land (not subdivided)"
PLATTED_STAGE, BUILDING = "Lots planned or platted, no homes started", "Building homes"

G_NAB = "Not a builder, or not yet mapped to one"
G_CONS = "Active Projects in Construction"
G_LATE = "Probably too late"
G_NODATE = "No date on record"
G_LOAN = "Priority LOAN IN PLACE"
G_PRIO = "Priority Projects"
G_UNCL = "Priority UNCLEAR LOAN"
G_OUT = "Dated, but no live project of 5+ lots in scope"


def read(name):
    with open(os.path.join(INP, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def t(s):
    return (s or "").strip()


DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d %H:%M:%S", "%d-%b-%Y", "%b %d, %Y"]


def pdate(s):
    s = t(s)
    if not s:
        return None
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def num(s):
    """Number with commas stripped; None when blank/unparseable."""
    s = t(s).replace(",", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def whole(x):
    return "" if x is None else str(int(round(x)))


def lead_stage(note):
    m = re.search(r"lead stage:\s*([^;]*)", note or "")
    return t(m.group(1)) if m else None


# ---------------------------------------------------------------- inputs
rules = json.load(open(os.path.join(INP, "rules.json"), encoding="utf-8"))
LOT_MIN = rules["lot_band"]["min"]
MARKETS = set(rules["market_order"])
CW = rules["call_window"]
PLAT_PERMIT = CW["plat_to_first_permit_days"]      # 120
PLAN_APPROVAL = CW["plan_to_approval_days"]         # 143
LEAD = CW["lead_days"]                              # 90
STALE = CW["stale_days"]                            # 365
REVIEW_TO_RECORD = CW["plat_review_to_record_days"]  # 24
RECENCY_ZERO = rules["priority_score"]["recency_zero_days"]  # 730
UNVERIFIED = {t(r["key"].split("|")[0]) + "|" + t(r["key"].split("|", 1)[1]) for r in rules["builder_unverified"]["rows"]}

# Tier strings, read from rules.json
tiers = {x["tier"]: x for x in rules["tiers"]}
T1 = tiers[1]["match"]
T3 = tiers[3]["match"]
T4a = tiers[4]["match_any"][0]
MAX_PERMIT_SHARE = T4a["max_permitted_share"]  # 0.5
T4b = tiers[4]["match_any"][1]

projects = read("projects.csv")
builders = read("builders.csv")
bmap = OrderedDict((t(b["builder"]), b) for b in builders)
excluded = {k for k, b in bmap.items() if t(b["excluded"])}
pbm = {t(r["entity_on_sheet"]): r for r in read("parent-builder-map.csv")}
nab = {t(r["builder"]) for r in read("not-a-builder.csv")}
hubspot = {t(r["builder"]) for r in read("hubspot-companies.csv")}
screen = {t(r["builder"]): t(r["loan_screened"]) for r in read("loan-screen.csv")}
decisions = {t(r["key"]): r for r in read("loan-decisions.csv")}
rough = {t(r["builder"]): t(r["project"]) for r in read("rough-slots.csv")}
undated = read("undated-builders.csv")


def key(p):
    return t(p["site_code"]) + "|" + t(p["builder"])


# ---------------------------------------------------------------- step 1
inmarket = [p for p in projects if t(p["metro"]) in MARKETS]


def lots_of(p):
    return num(p["lots"])


def buy_box(p):
    l = lots_of(p)
    return (l is not None and l >= LOT_MIN and t(p["type"]) in (SUB, PLAN)
            and t(p["stage"]) == PLATTED_STAGE and t(p["builder"]) not in excluded)


BUYBOX_SITES = {t(p["site_code"]) for p in inmarket if buy_box(p) and t(p["site_code"])}


def tier_of(p):
    ty, st = t(p["type"]), t(p["stage"])
    if ty in T1["type"] and st in T1["stage"]:
        return "1"
    if ty in T3["type"] and st in T3["stage"]:
        return "3"
    if ty in T4a["type"] and st in T4a["stage"]:
        return "4a"
    if ty in T4b["type"] and t(p["tract_of_site"]) and t(p["tract_of_site"]) in BUYBOX_SITES:
        return "4b"
    return None


drop_counts = Counter()
qualifying = []
for p in inmarket:
    if key(p) in UNVERIFIED:
        drop_counts["1 builder_unverified"] += 1
        continue
    if t(p["builder"]) in excluded:
        drop_counts["2 excluded"] += 1
        continue
    tier = tier_of(p)
    l = lots_of(p)
    if tier != "4b" and (l is None or l < LOT_MIN):
        drop_counts["3 lots"] += 1
        continue
    if tier is None:
        drop_counts["4 no tier"] += 1
        continue
    if t(p["stage"]) == BUILDING:
        permitted = num(p["homes_permitted"]) or 0
        if l and permitted / l >= MAX_PERMIT_SHARE:
            drop_counts["5 mostly permitted"] += 1
            continue
    p["_tier"] = tier
    qualifying.append(p)


# ---------------------------------------------------------------- step 2
def step_of(p):
    """Return (step_name, date or None, review_date_flag)."""
    ty, st = t(p["type"]), t(p["stage"])
    if st == BUILDING:
        return "Building", pdate(p["entered_stage_on"])
    if ty == PLAN:
        ls = lead_stage(p["note"])
        if ls == "Plans in review":
            return "Plan in review", pdate(p["entered_stage_on"])
        if ls == "Plan approved":
            return "Plan approved", pdate(p["entered_stage_on"])
        rv = pdate(p["plat_review_on"])
        if rv:
            return "Plat in review", rv
        return "Plan approved", None
    rec = pdate(p["plat_recorded_on"])
    if rec:
        return "Platted", rec
    rv = pdate(p["plat_review_on"])
    if rv:
        return "Plat in review", rv
    return "Platted", None


def window(p, step, d):
    """Return (group, reason, key tuple)."""
    if d is None:
        if step == "Plan approved":
            return 5, "no date on record", (8, 0)
        return 5, "no date on record", (9, 0)
    if step in ("Platted", "Plat in review"):
        if step == "Plat in review":
            d = date.fromordinal(d.toordinal() + REVIEW_TO_RECORD)
        opens = d.toordinal() + (PLAT_PERMIT - LEAD)
        closes = d.toordinal() + PLAT_PERMIT
        age = TODAY.toordinal() - d.toordinal()
        now = TODAY.toordinal()
        if now < opens:
            return 4, "not yet open", (0, opens - now)
        if now <= closes:
            return 1, "in the window", (0, closes - now)
        if age <= STALE:
            return 2, "just past", (0, age)
        return 5, "plat %d months old, nothing started" % (age * 12 // 365), (7, age)
    if step == "Plan in review":
        opens = d.toordinal() + (PLAN_APPROVAL - LEAD)
        closes = d.toordinal() + PLAN_APPROVAL
        age = TODAY.toordinal() - d.toordinal()
        now = TODAY.toordinal()
        if now < opens:
            return 4, "not yet open", (0, opens - now)
        if age > STALE:
            return 5, "in review over 12 months", (6, age)
        if now <= closes:
            return 1, "in the window", (0, closes - now)
        return 1, "still in review, past typical approval", (1, age)
    if step == "Plan approved":
        age = TODAY.toordinal() - d.toordinal()
        if age <= STALE:
            return 2, "plan approved", (1, age)
        return 5, "over 12 months ago", (6, age)
    if step == "Building":
        age = TODAY.toordinal() - d.toordinal()
        lots = lots_of(p) or 0
        started = max(num(p["homes_permitted"]) or 0, num(p["homes_sold"]) or 0)
        if lots > 0 and started * 2 < lots:
            return 3, "building lot by lot", (-(lots - started), age)
        return 5, "over half started", (5, age)
    raise ValueError(step)


for p in qualifying:
    step, d = step_of(p)
    g, reason, k = window(p, step, d)
    p["_step"], p["_date"], p["_group"], p["_reason"], p["_key"] = step, d, g, reason, k


# ---------------------------------------------------------------- step 3
def recency(p):
    d = pdate(p["entered_stage_on"])
    if d is None:
        return 0
    return max(0, RECENCY_ZERO - (TODAY - d).days)


def sort_tuple(p):
    b = t(p["builder"])
    base = (0 if p["_group"] in (1, 2, 4) else 1, p["_group"], p["_key"])
    if b in rough:
        base = (0 if t(p["project"]) == rough[b] else 2,) + base
    return base + (-recency(p), -(lots_of(p) or 0), t(p["project"]))


by_builder = OrderedDict()
for p in qualifying:
    by_builder.setdefault(t(p["builder"]), []).append(p)
lead = {b: min(ps, key=sort_tuple) for b, ps in by_builder.items()}

rough_unmatched = [b for b in rough if b in by_builder and not any(t(p["project"]) == rough[b] for p in by_builder[b])]


# ---------------------------------------------------------------- step 4 / 6 helpers
LLC_RE = re.compile(r"\b(llc|l\.l\.c|lp|l\.p|llp|ltd|lllp)\b", re.I)
BUILDERISH_RE = re.compile(r"home|builder|build|construct|communit|residential|custom|develop|design|propert|realty|craft|contract", re.I)


def not_a_builder(name):
    m = pbm.get(name)
    if m and t(m["class"]) == "builder" and t(m["confidence"]) in ("high", "medium"):
        return False
    if m and t(m["class"]) in ("developer", "land_banker", "other"):
        return True
    if name in nab:
        return True
    if LLC_RE.search(name) and not BUILDERISH_RE.search(name) and name not in hubspot:
        return True
    return False


SCREEN_MAP = {"yes": "CLEAR", "unsure": "UNSURE", "no data": "NO DATA", "no entity": "NO ENTITY"}


def screen_check(name):
    if name not in screen:
        return ""
    return SCREEN_MAP.get(screen[name], "NOT RUN")


def lender_check(detail):
    counts = OrderedDict()
    for loan in (detail or "").split("||"):
        fields = loan.split(";")
        if len(fields) < 2:
            continue
        lender = t(re.sub(r"\([^)]*\)", "", fields[1]))
        lender = re.sub(r"\s+", " ", lender)
        if not lender:
            continue
        counts[lender] = counts.get(lender, 0) + 1
    if not counts:
        return "lender not on record"
    best = max(counts.items(), key=lambda kv: kv[1])[0]  # max keeps the first seen on ties
    n = len(counts) - 1
    return best + (" +%d" % n if n else "")


def months(d):
    if d is None:
        return ""
    days = max(0, (TODAY - d).days)
    return str(-(-days * 12 // 365))  # integer ceil; 0 when days = 0


# ---------------------------------------------------------------- board
rows = []


def lead_row(b):
    p = lead[b]
    g = p["_group"]
    loan = screen_check(b)
    if not_a_builder(b):
        group = G_NAB
    elif g == 3:
        group = G_CONS
    elif g == 5 and not p["_reason"].startswith("no date"):
        group = G_LATE
    elif g == 5:
        group = G_NODATE
    else:
        dec = decisions.get(key(p))
        if dec and t(dec["decision"]) == "drop":
            group, loan = G_LOAN, lender_check(dec["mortgage_detail"])
        elif loan == "CLEAR":
            group = G_PRIO
        else:
            group = G_UNCL
    return {
        "builder": b, "group": group, "lead_project": t(p["project"]),
        "lots": whole(lots_of(p)), "stage_name": p["_step"], "months": months(p["_date"]),
        "loan_check": loan,
    }


proj_by_key = {}
for p in projects:
    proj_by_key.setdefault(key(p), []).append(p)


def undated_no_review(b):
    for u in undated:
        if t(u["builder"]) != b:
            continue
        k = t(u["site_code"]) + "|" + b
        ps = proj_by_key.get(k, [])
        # "has no plat_review_on in projects.csv": true when no matching row carries a dated plat_review_on
        if not any(pdate(x["plat_review_on"]) for x in ps):
            return True
    return False


def i(x):
    return int(num(x) or 0)


def no_project_row(b):
    r = bmap[b]
    if undated_no_review(b):
        group, stage = G_NODATE, "No date"
    else:
        group, stage = G_OUT, "Out of scope"
    if all(i(r[c]) == 0 for c in ("projects_2_4", "projects_5_9", "projects_10_75", "projects_76_plus", "projects_no_lot_count")):
        lp = "no project of 2 or more lots on the sheet"
    elif i(r["projects_lots_planned_platted"]) == 0 and i(r["projects_building"]) == 0:
        lp = "no live project (sold out, built out or stalled)"
    else:
        lp = "no live project of 5 or more lots"
    return {"builder": b, "group": group, "lead_project": lp, "lots": whole(num(r["lots_all"])),
            "stage_name": stage, "months": "", "loan_check": screen_check(b)}


for b, r in bmap.items():
    if b in excluded:
        continue
    rows.append(lead_row(b) if b in lead else no_project_row(b))
new_leads = [b for b in lead if b not in bmap]
for b in new_leads:
    rows.append(lead_row(b))

COLS = ["builder", "group", "lead_project", "lots", "stage_name", "months", "loan_check"]
with open(os.path.join(HERE, "rebuilt-board.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)

if __name__ == "__main__":
    print("in-market projects:", len(inmarket))
    print("drops:", dict(sorted(drop_counts.items())))
    print("qualifying projects:", len(qualifying), "(spec check 534)")
    print("tiers:", dict(Counter(p["_tier"] for p in qualifying)))
    print("builders with qualifying project:", len(lead))
    print("rows:", len(rows), "(spec check 1,395)  from builders.csv:", len(rows) - len(new_leads),
          " new-lead builders:", len(new_leads), new_leads)
    print("groups:")
    for g, n in Counter(r["group"] for r in rows).most_common():
        print("  %4d  %s" % (n, g))
    print("rough-slot builders whose named project is not among their qualifying projects:", rough_unmatched)
    print("rough-slot builders with no qualifying project:", [b for b in rough if b not in by_builder])
