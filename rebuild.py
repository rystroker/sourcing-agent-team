#!/usr/bin/env python3
"""Rebuild the allocation board from SPEC.md + inputs/ (stdlib only)."""
import csv, json, re, math, os, sys
from datetime import date, datetime
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, "inputs")
TODAY = date(2026, 12, 3)

def rd(name):
    with open(os.path.join(IN, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def s(x): return (x or "").strip()

FMTS = ["%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d %H:%M:%S", "%d-%b-%Y", "%b %d, %Y"]
def pdate(x):
    x = s(x)
    if not x: return None
    for f in FMTS:
        try: return datetime.strptime(x, f).date()
        except ValueError: pass
    return None

def num(x):
    x = s(x).replace(",", "")
    if not x: return None
    try: return float(x)
    except ValueError: return None

rules = json.load(open(os.path.join(IN, "rules.json")))
markets = set(rules["market_order"])
MINLOTS = rules["lot_band"]["min"]
CW = rules["call_window"]
unverified = {r["key"].strip() for r in rules["builder_unverified"]["rows"]}

projects = rd("projects.csv")
builders = rd("builders.csv")
excluded = {s(b["builder"]): s(b["excluded"]) for b in builders}
for p in projects:
    p["builder"] = s(p["builder"]); p["site_code"] = s(p["site_code"])
    p["key"] = p["site_code"] + "|" + p["builder"]

def lots_of(p):
    v = num(p["lots"]); return v

TIER_PLAT = "Lots planned or platted, no homes started"
SUB, PLAN, LAND = "Project (subdivided)", "Project (plan filed)", "Builder land (not subdivided)"

# ---------- Step 1
def base_ok(p):  # in-market, not unverified, builder not excluded
    return p["metro"] in markets and p["key"] not in unverified and not excluded.get(p["builder"], "")

buybox = set()
for p in projects:
    if p["metro"] in markets and not excluded.get(p["builder"], "") and p["type"] in (SUB, PLAN) \
       and p["stage"] == TIER_PLAT and (lots_of(p) or 0) >= MINLOTS:
        buybox.add(p["site_code"])

def qualifies(p):
    if p["metro"] not in markets: return False
    if p["key"] in unverified: return False
    if excluded.get(p["builder"], ""): return False
    lots = lots_of(p)
    t, st = p["type"], p["stage"]
    is4b = t == LAND and s(p["tract_of_site"]) in buybox and s(p["tract_of_site"]) != ""
    if not is4b and (lots is None or lots < MINLOTS): return False
    if t == SUB and st == TIER_PLAT: pass
    elif t == PLAN and st == TIER_PLAT: pass
    elif t in (SUB, PLAN) and st == "Building homes": pass
    elif is4b: pass
    else: return False
    if st == "Building homes" and lots and (num(p["homes_permitted"]) or 0) / lots >= 0.5: return False
    return True

# ---------- Step 2
def lead_stage(note):
    m = re.search(r"lead stage:\s*([^;]*)", note or "")
    return m.group(1).strip() if m else None

def months(d):
    if d is None: return ""
    days = max(0, (TODAY - d).days)
    return 0 if days == 0 else math.ceil(days * 12 / 365)

def classify(p):
    """returns dict: step, date(step date for display/months), group, reason, key"""
    t, st = p["type"], p["stage"]
    lots = lots_of(p) or 0
    ed, rv, rec = pdate(p["entered_stage_on"]), pdate(p["plat_review_on"]), pdate(p["plat_recorded_on"])
    out = dict(step=None, sdate=None, group=5, reason="", key=(9, 0))
    def nodate(step, key):
        out.update(step=step, sdate=None, group=5, reason="no date on record", key=key); return out
    def plat(step, d, shown):
        out.update(step=step, sdate=shown)
        opens, closes, age = d.toordinal() + 30, d.toordinal() + 120, (TODAY - d).days
        t0 = TODAY.toordinal()
        if t0 < opens: out.update(group=4, key=(0, opens - t0))
        elif t0 <= closes: out.update(group=1, key=(0, closes - t0))
        elif age <= 365: out.update(group=2, key=(0, age))
        else:
            n = months(d); out.update(group=5, reason=f"plat {n} months old, nothing started", key=(7, age))
        return out
    if st == "Building homes":
        if ed is None: return nodate("Building", (9, 0))
        permitted, sold = num(p["homes_permitted"]) or 0, num(p["homes_sold"]) or 0
        started = max(permitted, sold); age = (TODAY - ed).days
        out.update(step="Building", sdate=ed)
        if lots > 0 and started * 2 < lots: out.update(group=3, key=(-(lots - started), age))
        else: out.update(group=5, reason="over half started", key=(5, age))
        return out
    if t == PLAN:
        ls = lead_stage(p["note"])
        if ls == "Plans in review":
            if ed is None: return nodate("Plan in review", (9, 0))
            d = ed; out.update(step="Plan in review", sdate=d)
            age = (TODAY - d).days; t0 = TODAY.toordinal()
            opens, closes = d.toordinal() + 53, d.toordinal() + 143
            if t0 < opens: out.update(group=4, key=(0, opens - t0))
            elif age > 365: out.update(group=5, reason="in review over 12 months", key=(6, age))
            elif t0 <= closes: out.update(group=1, key=(0, closes - t0))
            else: out.update(group=1, reason="still in review, past typical approval", key=(1, age))
            return out
        if ls == "Plan approved":
            if ed is None: return nodate("Plan approved", (8, 0))
            age = (TODAY - ed).days; out.update(step="Plan approved", sdate=ed)
            if age <= 365: out.update(group=2, key=(1, age))
            else: out.update(group=5, reason="over 12 months ago", key=(6, age))
            return out
        if rv is not None:
            return plat("Plat in review", rv + __import__("datetime").timedelta(days=CW["plat_review_to_record_days"]), rv)
        return nodate("Plan approved", (8, 0))
    # subdivided / land
    if rec is not None: return plat("Platted", rec, rec)
    if rv is not None:
        return plat("Plat in review", rv + __import__("datetime").timedelta(days=CW["plat_review_to_record_days"]), rv)
    return nodate("Platted", (9, 0))

qual = [p for p in projects if qualifies(p)]
print("qualifying projects:", len(qual), file=sys.stderr)
byb = defaultdict(list)
for p in qual:
    p["c"] = classify(p); byb[p["builder"]].append(p)

# ---------- Step 3
rough = defaultdict(set)
for r in rd("rough-slots.csv"): rough[s(r["builder"])].add(s(r["project"]))

def pick_lead(b, ps):
    def k(p):
        c = p["c"]; ing = 0 if c["group"] in (1, 2, 4) else 1
        pre = 1
        if b in rough: pre = 0 if s(p["project"]) in rough[b] else 2
        sd = c["sdate"].toordinal() if c["sdate"] else 0
        return (pre, ing, c["group"], c["key"], -sd, -(lots_of(p) or 0), s(p["project"]))
    return min(ps, key=k)

# ---------- Step 4 helpers
pmap = defaultdict(list)
for r in rd("parent-builder-map.csv"): pmap[s(r["entity_on_sheet"])].append(r)
notb = {s(r["builder"]) for r in rd("not-a-builder.csv")}
hub = {s(r["builder"]) for r in rd("hubspot-companies.csv")}
RE_ENT = re.compile(r"\b(llc|l\.l\.c|lp|l\.p|llp|ltd|lllp)\b", re.I)
RE_BLD = re.compile(r"home|builder|build|construct|communit|residential|custom|develop|design|propert|realty|craft|contract", re.I)

def not_builder(name):
    rows = pmap.get(name, [])
    if any(s(r["class"]) == "builder" and s(r["confidence"]).lower() in ("high", "medium") for r in rows): return False
    if any(s(r["class"]) in ("developer", "land_banker", "other") for r in rows): return True
    if name in notb: return True
    if RE_ENT.search(name) and not RE_BLD.search(name) and name not in hub: return True
    return False

# ---------- Step 6 helpers
loanscr = {s(r["builder"]): s(r["loan_screened"]) for r in rd("loan-screen.csv")}
decis = {s(r["key"]): r for r in rd("loan-decisions.csv")}
def lender_check(detail):
    detail = s(detail)
    if not detail: return "lender not on record"
    cnt = Counter(); order = []
    for loan in detail.split("||"):
        f = loan.split(";")
        if len(f) < 2: continue
        l = re.sub(r"\([^)]*\)", "", f[1]).strip()
        if not l: continue
        if l not in cnt: order.append(l)
        cnt[l] += 1
    if not cnt: return "lender not on record"
    top = max(order, key=lambda l: (cnt[l], -order.index(l)))
    n = len(order) - 1
    return top + (f" +{n}" if n else "")

SCREEN = {"yes": "CLEAR", "unsure": "UNSURE", "no data": "NO DATA", "no entity": "NO ENTITY"}

# ---------- Step 5 helpers
pidx = {p["key"]: p for p in projects}
undated = set()
for r in rd("undated-builders.csv"):
    k = s(r["site_code"]) + "|" + s(r["builder"])
    p = pidx.get(k)
    if p is None or pdate(p["plat_review_on"]) is None: undated.add(s(r["builder"]))

def whole(x):
    v = num(x); return "" if v is None else int(round(v))

rows = []
for b in builders:
    name = s(b["builder"])
    if s(b["excluded"]): continue
    if name in byb:
        lead = pick_lead(name, byb[name]); c = lead["c"]
        if not_builder(name): g = "Not a builder, or not yet mapped to one"
        elif c["group"] == 3: g = "Active Projects in Construction"
        elif c["group"] == 5 and not c["reason"].startswith("no date"): g = "Probably too late"
        elif c["group"] == 5: g = "No date on record"
        else: g = None
        loan = ""
        if g is None:
            d = decis.get(lead["key"])
            if d and s(d["decision"]) == "drop":
                g = "Priority LOAN IN PLACE"; loan = lender_check(d["mortgage_detail"])
            else:
                if name in loanscr: loan = SCREEN.get(loanscr[name], "NOT RUN")
                g = "Priority Projects" if loan == "CLEAR" else "Priority UNCLEAR LOAN"
        rows.append([name, g, lead["project"], whole(lead["lots"]), c["step"], months(c["sdate"]), loan])
    else:
        if name in undated: g, st = "No date on record", "No date"
        else: g, st = "Dated, but no live project of 5+ lots in scope", "Out of scope"
        rows.append([name, g, "", whole(b["lots_all"]), st, "", ""])

with open(os.path.join(HERE, "rebuilt-board.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["builder", "group", "lead_project", "lots", "stage_name", "months", "loan_check"])
    w.writerows(rows)
print(Counter(r[1] for r in rows), len(rows), file=sys.stderr)
