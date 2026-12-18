#!/usr/bin/env python3 -I
"""The Project Ledger read back: every view's gate result comes from here (D-067; Ryan, 2026-12-17: "the ledger is the
source of truth - it should be the source of truth"; "yes, the ledger MUST be the source of truth").

The ledger (data/events/funnel.csv) holds one "qualified" event per project per change (scripts/funnel.py qualified: the
gate engine's step, full gate signature, held/flag evidence, as_of and rules hash). This module is the one definition of
  current(date)   per project (the engine id: lead id, cl:..., pl:...), its newest qualified event on or before date: step,
                  gate results, origin, as_of, rules hash. A project whose newest event records a leave is not current.
  leads(date, t)  every lead on the ledger, once: the gate run's projects plus the leads with a rep (Signal Explorer table
                  t says which), each with one plain-words status (lead_status); lead_totals() counts them by group
  totals(cur)     projects, builders (distinct named builders: builder_id, never a no-builder "nb:" id), steps, per-gate held / flag / pass, passed (every free gate passes), ready (your approval),
                  approved (approval gate passes), pool, needs_hubspot, after (Pool + Needs HubSpot), held, as_of, rules_hash
  rows(date)      gates.json-shaped rows whose verdict (step, sig, every gate's result) is the ledger's; text the ledger does
                  not keep (a passing gate's "why", metro, site code, company) is filled from that day's gates.json
The views (Lead gates page, Signal Explorer, Signal Radar, Held view, GTM gate feedback) read rows() and record what they
show with record(); check_run "views_agree" compares each view's totals with totals() and fails on any difference.
Ryan, 2026-12-17 ("The ledger should update all related lead status artifacts"; D-074): the pages that show
these views are listed in reference/lead-status-pages.json. A view built from an older ledger state than today's newest
(its as_of differs) is reported stale, naming its page; a live page with no view recorded today is reported missing; a
snapshot page (live: false, e.g. Gate Tuning) and a retired view name are never compared.

    python3 -I scripts/ledger_view.py --date 2026-12-17      the ledger's totals and each recorded view's, side by side
    python3 -I scripts/ledger_view.py --test
Stdlib only."""
import argparse, collections, copy, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
LOG = os.path.join(ROOT, "data", "events", "funnel.csv")
SYM = {"+": "pass", "?": "flag", "x": "held", "-": "n/a", ".": "wait"}
VIEWS_FILE = "ledger-views.json"   # runs/<d>/: what each view showed, as it was built
PAGES_FILE = os.path.join(ROOT, "reference", "lead-status-pages.json")
FANOUT_FROM = "2026-12-17"   # D-074: from this run date every live page must have recorded its view
COMPARE = ("projects", "builders", "leads", "lead_builders", "lead_status", "passed", "ready", "approved", "pool", "needs_hubspot", "after", "held", "steps", "by_gate", "step_mismatch")


def pre_gates():
    """The free gates before approval (gates 1-5 and the ones added since): what "passed" means on every view."""
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return [s["id"] for s in P["intake"]["gate_engine"]["steps"]
            if s["when"] == "before_approval" and s["cost"] == "free" and s["id"] != "contact_on_file"]


def parse_sig(sig):
    """"timely+ homebuilderx ..." -> {"timely": "pass", "homebuilder": "held", ...}."""
    return {k: SYM[m] for k, m in re.findall(r"([a-z_]+)([+?x.\-])(?=\s|$)", sig or "")}


def _load(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def current(date=None, events=None, path=None):
    """{engine id: project} from each project's newest "qualified" event on or before date (ts, then the order logged)."""
    import funnel as FN
    ev = _load(path or LOG) if events is None else events
    best = {}
    for n, e in enumerate(ev):
        if e.get("stage") != "qualified" or (date and (e.get("ts") or "") > date):
            continue
        q = FN.qid(e)
        if q and (e.get("ts", ""), n) >= best.get(q, (("", -1), None))[0]:
            best[q] = ((e.get("ts", ""), n), e)
    out = {}
    for q, (_, e) in best.items():
        try:
            d = json.loads(e.get("detail") or "{}")
        except ValueError:
            continue
        en = d.get("engine")
        if not en:
            continue   # a leave, an attached lead (Worked) or an event from before the engine ran: not in the gate run
        res, evid = parse_sig(en.get("sig")), en.get("evidence") or {}
        gates = {k: {"result": r, "why": evid.get(k, "")} for k, r in res.items()}
        step = en.get("step", "")
        if step == "held: allocated":   # apply_allocation's hold rides on the step, not on the signature
            gates["allocated"] = {"result": "held", "why": evid.get("allocated", "already allocated")}
        out[q] = {"id": q, "builder": e.get("builder", ""), "project": e.get("project", ""), "builder_id": e.get("builder_id", ""),
                  "project_id": e.get("project_id", ""), "step": step, "sig": en.get("sig", ""), "gates": gates, "evidence": evid,
                  "origin": en.get("origin") or "lead", "as_of": d.get("as_of") or e.get("ts", ""), "rules_hash": e.get("rule_version", ""),
                  "ts": e.get("ts", "")}
    return out


def totals(cur, pre=None):
    """The one definition of every count a view shows (cur: current() or rows())."""
    pre = pre or pre_gates()
    xs = list(cur.values()) if isinstance(cur, dict) else list(cur)
    steps = collections.Counter(x.get("step", "") for x in xs)
    by = collections.defaultdict(lambda: collections.Counter())
    for x in xs:
        for k, v in (x.get("gates") or {}).items():
            by[k][v.get("result", "")] += 1
    asof = max((x.get("as_of", "") for x in xs), default="")
    rh = max(((x.get("as_of", ""), x.get("rules_hash", "")) for x in xs if x.get("rules_hash")), default=("", ""))[1]
    return {"projects": len(xs), "steps": dict(sorted(steps.items())),
            "builders": len({x.get("builder_id") for x in xs if x.get("builder_id") and not str(x["builder_id"]).startswith("nb:") and x.get("builder")}),
            "by_gate": {k: {r: c[r] for r in ("held", "flag", "pass") if c[r]} for k, c in sorted(by.items())},
            "passed": sum(all(((x.get("gates") or {}).get(k) or {"result": "pass"})["result"] == "pass" for k in pre) for x in xs),
            "ready": steps["your approval"], "approved": by["approval"]["pass"], "pool": steps["Pool"],
            "needs_hubspot": steps["Needs HubSpot"], "after": steps["Pool"] + steps["Needs HubSpot"],
            "held": sum(c for s, c in steps.items() if s.startswith("held")), "as_of": asof, "rules_hash": rh}


def rows(date, gates_rows=None, events=None, path=None):
    """gates.json-shaped rows, one per current ledger project, in the gate run's order. The verdict is the ledger's; a
    gate's "why" and the row's other fields come from gates.json only where the ledger agrees on that gate's result."""
    cur = current(date, events, path)
    if gates_rows is None:
        gp = os.path.join(ROOT, "runs", date, "gates.json")
        gates_rows = json.load(open(gp, encoding="utf-8")).get("rows", []) if os.path.exists(gp) else []
    G = {g["id"]: g for g in gates_rows}
    order = [g["id"] for g in gates_rows if g["id"] in cur] + sorted(i for i in cur if i not in G)
    out = []
    for i in order:
        L, g = cur[i], copy.deepcopy(G.get(i) or {})
        gates = {}
        for k, v in L["gates"].items():
            gv = (g.get("gates") or {}).get(k) or {}
            gates[k] = {"result": v["result"], "why": gv.get("why", "") if gv.get("result") == v["result"] else v["why"]}
        g.update({"id": i, "step": L["step"], "sig": L["sig"], "gates": gates, "evidence": L["evidence"], "origin": g.get("origin") or L["origin"],
                  "as_of": L["as_of"], "rules_hash": L["rules_hash"], "ledger_ts": L["ts"]})
        for k in ("builder", "project"):
            g[k] = g.get(k) or L[k]
        out.append(g)
    return out


def stamp(date, events=None, path=None):
    """The one "as of" and rules hash every view shows: the ledger's newest gate result on or before date."""
    t = totals(current(date, events, path))
    return t["as_of"], t["rules_hash"]


def record(date, view, shown, run_dir=None):
    """Write what a view showed (its own counts, computed from what it displays) to runs/<d>/ledger-views.json."""
    d = run_dir or os.path.join(ROOT, "runs", date)
    p = os.path.join(d, VIEWS_FILE)
    try:
        cur = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    except ValueError:
        cur = {}
    cur[view] = shown
    os.makedirs(d, exist_ok=True)
    json.dump(cur, open(p, "w", encoding="utf-8"), indent=1, sort_keys=True)
    return p


def compare(view_totals, ledger_totals):
    """[(key, view value, ledger value)] for every count the view recorded that differs from the ledger."""
    out = []
    for k in COMPARE:
        if k not in view_totals:
            continue
        lv = 0 if k == "step_mismatch" else ledger_totals.get(k)
        vv = view_totals[k]
        if k == "by_gate":   # only the gates the view shows
            lv = {g: ledger_totals["by_gate"].get(g, {}) for g in vv}
        if k == "steps":
            lv = {s: ledger_totals["steps"].get(s, 0) for s in set(vv) | set(ledger_totals["steps"])}
            vv = {s: vv.get(s, 0) for s in lv}
        if vv != lv:
            out.append((k, vv, lv))
    return out


# Ryan, 2026-12-18: "then show all leads, including those sent to the reps. and show that status in the ALL LEADS tab".
# Every lead on the ledger = every gate-run project (current) + every ledger lead with a rep (allocated to a rep now or
# before, or worked under a builder already with a rep), which never enters the gate run. One status per lead, one group.
LEAD_GROUPS = ("held", "waiting", "ready", "needs", "pool", "with a rep now", "with a rep before")
HELD_NAME = {"entity_named": "Company named", "address": "Address", "timely": "1 Timely", "homebuilder": "2 Homebuilder",
             "project": "3 Project", "not_financed": "4 Not financed", "theirs": "5 Owns the land", "contact_on_file": "Contact on file",
             "paid_lookup": "Paid contact lookup", "approval": "Your approval", "allocated": "Already allocated"}


def lead_status(step, alloc="none", rep="", why=""):
    """(group, plain-words status) for one lead. alloc: current / past / worked / none (worked = attached under a builder
    already with a rep: rep is that rep's first name when its HubSpot owner is one, else ""; why = the ledger's pattern)."""
    if alloc == "current" or (alloc == "worked" and rep):
        return "with a rep now", f"With {rep or 'a rep'} now"
    if alloc in ("past", "worked"):
        return "with a rep before", f"With a rep before ({rep or ('rep has left' if 'left' in (why or '') else 'rep not on record')})"
    st = step or ""
    if st.startswith("held"):
        g = st.split(":", 1)[1].strip() if ":" in st else ""
        return "held", "Held: " + HELD_NAME.get(g, g.replace("_", " ").capitalize() or "a gate")
    if st == "your approval":
        return "ready", "Ready for your approval"
    if st == "Pool":
        return "pool", "In the Pool"
    if st in ("Needs contact", "Needs HubSpot"):
        return "needs", st
    return "waiting", "Waiting on data"


def _row_rep(r):
    """A Signal Explorer row's rep tie: (alloc, rep first name). worked = a Radar lead attached under a builder with a rep."""
    import team as TM
    first = {x["tag"]: x["first"] for x in TM.reps()}
    a = r.get("allocated") or "none"
    if a in ("current", "past"):
        return a, first.get(r.get("rep") or "", (r.get("rep") or "").title())
    if (r.get("status") or "").startswith("worked"):
        m = re.match(r"HubSpot owner (.+)", r.get("rep_status_basis") or "")
        by = {x["hubspot_name"]: x["first"] for x in TM.reps()}
        return "worked", by.get(m.group(1).strip(), "") if m else ""
    return "none", ""


def _ids(r):
    return [i for i in dict.fromkeys([r.get("approve_id") or ""] + (r.get("lead_ids") or "").split() + (r.get("engine_ids") or "").split(";")) if i]


def leads(date, table, events=None, path=None):
    """Every lead on the Project Ledger, once: [{id, row (table index or None), split, builder, builder_id, project, step,
    alloc, rep, group, status}] in the Signal Explorer table's order. A table row folding several ledger leads gives one entry
    each (split). A lead not in the gate run counts only when the ledger holds a "qualified" event for it and its row is
    with a rep; a ledger project no table row carries gets an entry of its own (row None)."""
    import funnel as FN
    ev = _load(path or LOG) if events is None else events
    cur = current(date, ev)
    newest = {}
    for e in ev:
        q = FN.qid(e)
        if q and (not date or (e.get("ts") or "") <= date) and (e.get("ts", "") >= newest.get(q, {}).get("ts", "")):
            newest[q] = e
    out, seen = [], set()
    for n, r in enumerate(table):
        a, rep = _row_rep(r)
        ids = [i for i in _ids(r) if i not in seen and (i in cur or (a != "none" and i in newest))]
        for i in ids:
            seen.add(i)
            L = cur.get(i)
            e = newest.get(i, {})
            try:
                why = json.loads(e.get("detail") or "{}").get("pattern", "")
            except ValueError:
                why = ""
            b, bid = (L["builder"], L["builder_id"]) if L else (e.get("builder", "") or r.get("builder", ""), e.get("builder_id", ""))
            # a rep is matched by builder: in a row folding two builders on one site, the other builder's lead is not that rep's
            other = len(ids) > 1 and b and bid != r.get("builder_id") and b.strip().lower() != (r.get("builder") or "").strip().lower()
            ai, ri = ("none", "") if other and L else (a, rep)
            g, s = lead_status(L["step"] if L else "", ai, ri, why)
            out.append({"id": i, "row": n, "split": len(ids) > 1, "builder": b, "builder_id": bid if b else "",
                        "project": (L or e).get("project", "") or r.get("project", ""), "step": L["step"] if L else "",
                        "alloc": ai, "rep": ri, "group": g, "status": s, "in_gate_run": bool(L)})
    for i in sorted(set(cur) - seen):
        L = cur[i]
        g, s = lead_status(L["step"])
        out.append({"id": i, "row": None, "split": False, "builder": L["builder"], "builder_id": L["builder_id"] if L["builder"] else "",
                    "project": L["project"], "step": L["step"], "alloc": "none", "rep": "", "group": g, "status": s, "in_gate_run": True})
    return out


def lead_totals(ls):
    """The All Leads counts: leads, lead_builders (distinct named builders), lead_status (per group), with_rep (not in the gate run)."""
    c = collections.Counter(x["group"] for x in ls)
    return {"leads": len(ls), "lead_builders": len({x["builder_id"] for x in ls if x["builder_id"] and not str(x["builder_id"]).startswith("nb:")}),
            "lead_status": {k: c[k] for k in LEAD_GROUPS}, "with_rep_not_run": sum(1 for x in ls if not x["in_gate_run"])}


def all_totals(date, run_dir=None, events=None, path=None):
    """totals() of the gate run plus lead_totals() of every lead (the day's Signal Explorer table says which are with a rep;
    with no table, the gate run's projects only): what every view is compared with."""
    ev = _load(path or LOG) if events is None else events
    tp = os.path.join(run_dir or os.path.join(ROOT, "runs", date), "signal-explorer.csv")
    T = totals(current(date, ev))
    T.update(lead_totals(leads(date, _load(tp), ev)))
    return T


def explorer_totals(table, cur):
    """The Signal Explorer's own counts: the engine ids its rows carry, and rows whose step is not the ledger's."""
    ids, off = set(), 0
    for r in table:
        a = r.get("approve_id") or ""
        for i in [a] + (r.get("lead_ids") or "").split() + (r.get("engine_ids") or "").split(";"):
            if i in cur:
                ids.add(i)
        if a in cur and (r.get("step") or "") != cur[a]["step"]:
            off += 1
    return {"projects": len(ids), "step_mismatch": off}


def pages(path=None):
    """reference/lead-status-pages.json: (pages, retired view names)."""
    try:
        P = json.load(open(path or PAGES_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        return [], {}
    return P.get("pages") or [], P.get("retired_views") or {}


def check(date, run_dir=None, events=None, path=None, pages_path=None):
    """check_run "views_agree": one line per view count that differs from the ledger's, per view built from an older
    ledger state (as_of), and per live lead-status page with no view recorded for the day."""
    d = run_dir or os.path.join(ROOT, "runs", date)
    ev = _load(path or LOG) if events is None else events
    cur = current(date, ev)
    T = all_totals(date, d, ev)   # every lead, with a rep included (Ryan, 2026-12-18)
    bad = []
    PG, retired = pages(pages_path)
    page_of = {v: p for p in PG for v in p.get("views") or []}
    tp = os.path.join(d, "signal-explorer.csv")
    if os.path.exists(tp) and cur:   # a table from before the engine ran has no ledger verdicts to compare
        for k, v, lv in compare(explorer_totals(_load(tp), cur), T):
            bad.append(f"Signal Explorer: {k} {v} vs ledger {lv}")
    p = os.path.join(d, VIEWS_FILE)
    shown = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    for p in PG:
        if p.get("live") and p.get("views") and cur and date >= FANOUT_FROM and not any(v in shown for v in p["views"]):
            bad.append(f"{p['name']}: not built from today's ledger ({', '.join(p['views'])} not recorded); run "
                       + (p.get("build") or "its builder").replace("<d>", date) + f" and publish {p['file'].replace('<d>', date)} to {p['url']}")
    for view, vt in sorted(shown.items()):
        pg = page_of.get(view)
        if view in retired or (pg and not pg.get("live")):
            continue   # a retired name, or a dated research snapshot: never compared (D-074)
        if vt.get("as_of") and T["as_of"] and vt["as_of"] != T["as_of"]:
            bad.append(f"{pg['name'] + ' (' + view + ')' if pg else view}: stale, built from the ledger as of {vt['as_of']}; the ledger is at "
                       f"{T['as_of']}. Rebuild and republish it in the same run (scripts/lead_pages.py)")
            continue
        for k, v, lv in compare(vt, T):
            bad.append(f"{view}: {k} {json.dumps(v, sort_keys=True)[:160]} vs ledger {json.dumps(lv, sort_keys=True)[:160]}")
        if vt.get("rules_hash") and T["rules_hash"] and vt["rules_hash"] != T["rules_hash"]:
            bad.append(f"{view}: rules {vt['rules_hash']} vs ledger {T['rules_hash']}")
    return bad


def self_test():
    import tempfile
    sig = "entity_named+ address+ timely+ homebuilder+ project+ not_financed+ theirs? contact_on_file+ paid_lookup- approval. hubspot- owner_set- enrolled-"
    assert parse_sig(sig)["approval"] == "wait" and parse_sig(sig)["theirs"] == "flag" and len(parse_sig(sig)) == 13
    E = lambda ts, i, step, s=sig, n="", ev=None: {"ts": ts, "stage": "qualified", "builder": "B", "builder_id": "BB", "project": "P", "rule_version": "h" + ts[-1],
                                                     "event_id": f"qualified:{i}:{ts}:e00000000{n}",
                                                     "detail": json.dumps({"engine": {"id": i, "step": step, "sig": s, "evidence": ev or {}}, "as_of": ts + "T10:00:00Z"})}
    held = sig.replace("timely+", "timelyx")
    ev = [E("2026-12-15", "L1", "Pool"), E("2026-12-15", "cl:S|B", "your approval"),
          E("2026-12-16", "L1", "held: timely", held, ev={"timely": "past the window"}),
          {"ts": "2026-12-16", "stage": "qualified", "event_id": "qualified:cl:S|B:2026-12-16:left", "detail": json.dumps({"left": "x", "id": "cl:S|B"})},
          {"ts": "2026-12-14", "stage": "qualified", "event_id": "qualified:L9:2026-12-14", "outcome": "Pool", "detail": "{}"}]
    c15, c16 = current("2026-12-15", ev), current("2026-12-16", ev)
    assert set(c15) == {"L1", "cl:S|B"} and set(c16) == {"L1"}, "a leave and a pre-engine event are not current"
    assert c16["L1"]["gates"]["timely"] == {"result": "held", "why": "past the window"}
    t = totals(c15)
    assert (t["projects"], t["passed"], t["ready"], t["pool"], t["after"]) == (2, 0, 1, 1, 1), t  # theirs is a flag: not every free gate passes
    t16 = totals(c16)
    assert t["builders"] == 1, "two projects of one builder are one builder"
    assert t16["held"] == 1 and t16["by_gate"]["timely"] == {"held": 1} and t16["as_of"] == "2026-12-16T10:00:00Z" and t16["rules_hash"] == "h6"
    R = rows("2026-12-16", [{"id": "L1", "metro": "Houston", "step": "Pool", "gates": {"timely": {"result": "pass", "why": "in window"}}},
                            {"id": "X", "step": "Pool", "gates": {}}], events=ev)
    assert [r["id"] for r in R] == ["L1"] and R[0]["step"] == "held: timely" and R[0]["metro"] == "Houston"
    assert R[0]["gates"]["timely"]["why"] == "past the window", "a result the ledger changed keeps the ledger's why"
    # every lead (Ryan, 2026-12-18): the gate run's projects plus ledger leads with a rep; one status each; a lead with a rep
    # but no ledger event, and a left project not with a rep, are not leads; in a row folding two builders, the rep is one builder's
    l2 = dict(E("2026-12-16", "L2", "your approval"), builder="Z", builder_id="ZZ")
    ev2 = ev + [l2]
    tb = [{"approve_id": "L1", "engine_ids": "L1;L2", "builder": "Z", "builder_id": "ZZ", "allocated": "current", "rep": "mike"},
          {"approve_id": "L9", "builder": "C", "allocated": "past", "rep": "ben"}, {"approve_id": "LX", "allocated": "current", "rep": "mike"},
          {"approve_id": "cl:S|B", "allocated": "none"}]
    LS = leads("2026-12-16", tb, ev2)
    assert [(x["id"], x["status"]) for x in LS] == [("L1", "Held: 1 Timely"), ("L2", "With Mike now"), ("L9", "With a rep before (Ben)")], LS
    lt = lead_totals(LS)
    assert lt["leads"] == 3 and lt["lead_builders"] == 2 and lt["with_rep_not_run"] == 1 and lt["lead_status"]["held"] == 1, lt
    tb[1] = {"approve_id": "L9", "builder": "C", "allocated": "none", "status": "worked (attached to a builder already with a rep)",
             "rep_status_basis": "HubSpot owner Ben Conte"}
    assert leads("2026-12-16", tb, ev2)[2]["status"] == "With Ben now", "worked under Ben's builder: with Ben now"
    assert lead_status("Pool") == ("pool", "In the Pool") and lead_status("Needs contact")[0] == "needs" and lead_status("waiting on theirs")[0] == "waiting"
    assert lead_status("", "worked", "", "HubSpot owner has left")[1] == "With a rep before (rep has left)"
    # views_agree: a view that shows what the ledger holds passes; a planted mismatch is caught
    d = tempfile.mkdtemp()
    record("2026-12-16", "Lead gates page", {"projects": 1, "held": 1, "ready": 0, "by_gate": {"timely": {"held": 1}}}, d)
    assert check("2026-12-16", d, ev) == []
    record("2026-12-16", "Signal Radar", {"ready": 2}, d)
    with open(os.path.join(d, "signal-explorer.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["approve_id", "lead_ids", "step"]); w.writeheader(); w.writerow({"approve_id": "L1", "step": "Pool"})
    bad = check("2026-12-16", d, ev)
    assert any(b.startswith("Signal Radar: ready 2 vs ledger 0") for b in bad) and any("Signal Explorer: step_mismatch 1" in b for b in bad), bad
    # D-074: a view from an older ledger state is stale (named by its page); a live page with no view is
    # missing; a snapshot page's view and a retired name are skipped
    pg = os.path.join(d, "pages.json")
    json.dump({"pages": [{"key": "gates", "name": "Lead gates", "live": True, "views": ["Lead gates page"], "file": "f", "url": "u", "build": "b"},
                         {"key": "gtm", "name": "GTM app", "live": True, "views": ["Signal Radar", "Gone"], "file": "f", "url": "u"},
                         {"key": "tuning", "name": "Gate Tuning", "live": False, "views": ["Tuning"], "file": "f", "url": "u"},
                         {"key": "x", "name": "Never built", "live": True, "views": ["Nowhere"], "file": "f", "url": "u"}],
               "retired_views": {"Old name": "x"}}, open(pg, "w"))
    d2 = tempfile.mkdtemp()
    record("2026-12-17", "Lead gates page", {"projects": 1, "as_of": "2026-12-15T10:00:00Z"}, d2)   # older ledger state
    record("2026-12-17", "Signal Radar", {"ready": 0, "as_of": "2026-12-16T10:00:00Z"}, d2)
    record("2026-12-17", "Tuning", {"projects": 803}, d2)
    record("2026-12-17", "Old name", {"projects": 803}, d2)
    bad = check("2026-12-17", d2, ev, pages_path=pg)
    assert any(b.startswith("Lead gates (Lead gates page): stale") for b in bad), bad
    assert any(b.startswith("Never built: not built") for b in bad) and not any("GTM app: not built" in b for b in bad), bad
    assert not any("Tuning" in b or "Old name" in b for b in bad), bad
    assert len(bad) == 2, bad
    print("ledger_view self-test: 14 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    T = totals(current(a.date))
    print(json.dumps({k: T[k] for k in ("projects", "passed", "ready", "approved", "pool", "needs_hubspot", "held", "as_of", "rules_hash")}))
    A = all_totals(a.date)
    print("every lead:", json.dumps({k: A[k] for k in ("leads", "lead_builders", "lead_status", "with_rep_not_run")}))
    p = os.path.join(ROOT, "runs", a.date, VIEWS_FILE)
    for v, vt in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}).items():
        print(v, json.dumps({k: vt[k] for k in ("projects", "passed", "ready", "after", "held", "step_mismatch") if k in vt}))
    bad = check(a.date)
    print("views agree with the ledger" if not bad else "\n".join(bad))


if __name__ == "__main__":
    sys.exit(main() or 0)
