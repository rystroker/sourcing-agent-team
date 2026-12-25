#!/usr/bin/env python3
"""The Signal Explorer's one project file (Ryan, 2026-12-16: "then create a single file that combines all together into 1
- and that lives in the Signal Explorer. Do not treat those separtely unless they've already been allocated to a rep either
currently or in the past.").

One row per project, from both sources: Keenan's lead tabs (runs/<d>/leads.json, the Radar) and the Call List
(runs/<d>/call-list.csv, Projects & land). Two rows are one project when they share a site code (a Radar lead's NL- code on
the Call List) or the same registry builder id and the same project name. Each row carries:
  sources       "Radar" and/or "Call List"
  builder_id    registry id (the one resolver of identity); company_id registry.best_company (the one company resolver)
  approve_id    the id Ryan's Approve click is keyed on: the lead id when the Radar has it, else cl:<site_code>|<builder>
  step, hold    the gate engine's verdict as the Project Ledger holds it (D-067: scripts/ledger_view.py rows, never a
                verdict of its own), gate_sig the gate-by-gate signature; engine_ids every gate-run id folded into the row;
                as_of, rules_hash the ledger's stamp
  allocated     current (a slot in a rep's Rough, runs/<d>/rough-state.json) / past (any slot, exited or removed event in
                data/events/funnel.csv) / none; rep and allocated_on with it. Matched by builder: a rep owns the builder.
  status        what the Explorer shows: "In Ben's Rough", "Was with Mike", or the engine's step

Only allocated = none takes the one path: gate engine -> the Radar's "Ready for your approval" -> the Pool (pool.py offers
nothing else). An allocated project is never queued for approval again; it shows its status only.

    python3 -I scripts/signal_explorer.py --date 2026-12-17            data/signal-explorer/projects.csv + runs/<d>/signal-explorer.csv
    python3 -I scripts/signal_explorer.py --date D --gates G --out DIR  a dry run (writes DIR/signal-explorer.csv only)
    python3 -I scripts/signal_explorer.py --test
Stdlib only."""
import argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
HOME = os.path.join(ROOT, "data", "signal-explorer", "projects.csv")
FUNNEL = os.path.join(ROOT, "data", "events", "funnel.csv")
COLS = ["key", "sources", "builder", "builder_id", "company_id", "project", "site_code", "metro", "county", "lots", "stage",
        "filed", "rank", "approve_id", "lead_ids", "step", "hold", "gate_sig", "approved_at", "allocated", "rep", "allocated_on",
        "status", "rep_status", "rep_status_basis", "prioritizer", "engine_ids", "as_of", "rules_hash"]
SLOT_KINDS = ("slot", "exited", "removed")


def norm(p):
    """A project name for matching: lower case, letters and digits only (phases stay distinct)."""
    return re.sub(r"[^a-z0-9]+", " ", (p or "").lower()).strip()


def nl_code(lead):
    """The NL- site code a Radar lead carries on the Call List (load_approved.site_code, one definition)."""
    import load_approved as LA
    return LA.site_code(lead)


class _UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def allocations(rough, funnel_rows, bid):
    """{builder_id: (kind, rep, date)} with kind current or past; plus the same by site code and company id."""
    cur, past = {}, {}
    for rep, st in ((rough or {}).get("reps") or {}).items():
        for s in st.get("slots") or []:
            if s.get("status") not in (None, "filled", "locked") or not (s.get("builder") or "").strip():
                continue   # an open slot has no builder: never match it (blank-builder rows read "In Mike's Rough", 2026-12-16)
            v = ("current", rep, s.get("entered", ""), s.get("builder", ""), s.get("site_code") or "")
            for k in (bid(s.get("builder", "")), "sc:" + (s.get("site_code") or ""), "co:" + str(s.get("company_id") or "")):
                if k and k not in ("sc:", "co:", "n:"):
                    cur[k] = v
    for e in funnel_rows:
        if e.get("stage") != "rough_record":
            continue
        try:
            d = json.loads(e.get("detail") or "{}")
        except ValueError:
            continue
        if d.get("kind") not in SLOT_KINDS:
            continue
        rec = d.get("rec") or {}
        v = ("past", e.get("rep", ""), e.get("ts", ""), rec.get("builder", ""), rec.get("site_code") or "")
        for k in (e.get("builder_id") or bid(rec.get("builder", "")), "sc:" + (rec.get("site_code") or ""),
                  "co:" + str(rec.get("company_id") or "")):
            if k and k not in ("sc:", "co:", "n:"):
                if k not in past or v[2] < past[k][2]:
                    past[k] = v   # the first time the builder reached a rep
    return cur, past


def rep_status(kind, rep, sig):
    """(Rep status, basis): In a Rough (a slot now) / Allocated (a slot before, or a current rep owns it in HubSpot) /
    Touched (a rep's logged outreach, or a HubSpot lifecycle of Working or later) / "—" (none on record in today's pulls).
    Ryan, 2026-12-16 ("A", relayed by the Lead Verify Triage thread)."""
    sig = sig or {}
    if kind == "current":
        return "In a Rough", f"slot in {rep.title()}'s Rough"
    if kind == "past":
        return "Allocated", f"was in {rep.title()}'s Rough"
    if sig.get("owner"):
        return "Allocated", f"HubSpot owner {sig['owner']}"
    if sig.get("touched"):
        return "Touched", sig["touched"]
    return "—", sig.get("none") or "no rep owner or logged touch in today's HubSpot pulls"


def _along(step):
    """0 = furthest along the gates (Pool), larger = earlier; a held row is last."""
    order = ("Pool", "Needs HubSpot", "your approval", "paid lookup", "Needs contact")
    return order.index(step) if step in order else (len(order) if step.startswith("waiting") else len(order) + 1 + (not step))


def build(leads, call_rows, gates_rows, rough, funnel_rows, bid, company, code_of=nl_code, signals=None):
    """Pure: the combined rows (each with its engine "gates" dict in memory; the CSV keeps gate_sig).
    signals: {builder_id or "co:<company id>": {"owner": rep name, "touched": basis}} for the Rep status."""
    G = {g["id"]: g for g in gates_rows}
    signals = signals or {}
    items = []
    for l in leads:
        items.append({"src": "Radar", "id": l["id"], "builder": l.get("builder", ""), "builder_id": l.get("builder_id") or bid(l.get("builder", "")),
                      "project": l.get("project", ""), "site_code": code_of(l), "metro": l.get("metro", ""), "county": l.get("county", ""),
                      "lots": l.get("lots", ""), "stage": l.get("window", ""), "filed": l.get("date", ""), "rank": "", "hint": ""})
    for r in call_rows:
        if not r.get("builder"):
            continue
        items.append({"src": "Call List", "id": f"cl:{r.get('site_code', '')}|{r['builder']}", "builder": r["builder"],
                      "builder_id": bid(r["builder"]), "project": r.get("project", ""), "site_code": r.get("site_code", ""),
                      "metro": r.get("metro") or r.get("market", ""), "county": r.get("county", ""),
                      "lots": r.get("lots") or str(r.get("units") or "").split(" ")[0], "stage": r.get("type") or r.get("stage", ""),
                      "filed": r.get("entered_stage_on", ""), "rank": r.get("rank", ""), "hint": (r.get("hubspot_company_id") or "").strip()})
    for g in gates_rows:   # every other Projects & land row (Ryan, 2026-12-16, "A": "use all 318 Projects & land rows")
        if str(g.get("id", "")).startswith("pl:"):
            items.append({"src": "Projects & land", "id": g["id"], "builder": g.get("builder", ""), "builder_id": bid(g.get("builder", "")),
                          "project": g.get("project", ""), "site_code": g.get("site_code", ""), "metro": g.get("metro", ""),
                          "county": g.get("county", ""), "lots": g.get("lots") or "", "stage": g.get("type") or "", "filed": "",
                          "rank": "", "hint": "", "prioritizer": g.get("prioritizer", "")})
    uf = _UF()
    for i, it in enumerate(items):
        uf.find(i)
        # a Projects & land row with a site code is its own project (phases share a name); by name only when it has no code
        byname = norm(it["project"]) and not (it["src"] == "Projects & land" and it["site_code"])
        sk = ("sc:" + it["site_code"] + ("|" + it["builder_id"] if it["src"] == "Projects & land" else "")) if it["site_code"] else ""
        for k in (sk, "bp:" + it["builder_id"] + "|" + norm(it["project"]) if byname else ""):
            if k:
                uf.union(i, k)
    groups = collections.defaultdict(list)
    for i, it in enumerate(items):
        groups[uf.find(i)].append(it)
    cur, past = allocations(rough, funnel_rows, bid)
    out = []
    for grp in groups.values():
        radar = [x for x in grp if x["src"] == "Radar"]
        first = radar[0] if radar else grp[0]
        cl = next((x for x in grp if x["src"] == "Call List"), None)
        # the engine verdict: the Radar lead's when it has one (the approval path), else the call-list project's
        # When the same project is in the engine twice with no Radar lead (a call-list row and a Projects & land row), the row
        # furthest along is the verdict (2026-12-25: Ashley Homes and Riverside Homes of North Florida were approved and at
        # Needs HubSpot on their Projects & land row, but the call-list copy, held for an address it does not carry, was read
        # first, so no Lead was ever planned and neither could reach the Pool)
        g = next((G[x["id"]] for x in radar if x["id"] in G), None) or \
            min((G[x["id"]] for x in grp if x["id"] in G), key=lambda v: _along(v.get("step", "")), default=None) or {}
        cid = g.get("company_id") or company(first["builder"], (cl or first)["hint"])
        bidv = first["builder_id"]
        site = (cl or first)["site_code"]
        a = None
        for k in (bidv, "sc:" + site, "co:" + str(cid or "")):
            if k in cur:
                a = cur[k]
                break
        if not a:
            for k in (bidv, "sc:" + site, "co:" + str(cid or "")):
                if k in past:
                    a = past[k]
                    break
        kind, rep, on, slot_b, slot_s = a or ("none", "", "", "", "")
        step = g.get("step", "")
        status = (f"In {rep.title()}'s Rough" if kind == "current" else f"Was with {rep.title()}" if kind == "past"
                  else step or ("worked (attached to a builder already with a rep)" if radar else "not scored"))
        rs, rsb = rep_status(kind, rep, signals.get(bidv) or signals.get("co:" + str(cid or "")))
        eids = [x["id"] for x in grp if x["id"] in G]
        out.append({"key": f"{site}|{first['builder']}" if site else first["id"], "engine_ids": ";".join(eids),
                    "as_of": g.get("as_of", ""), "rules_hash": g.get("rules_hash", ""),
                    "sources": " + ".join(s for s in ("Radar", "Call List", "Projects & land") if any(x["src"] == s for x in grp)),
                    "builder": first["builder"], "builder_id": bidv, "company_id": cid or "", "project": first["project"],
                    "site_code": site, "metro": (cl or first)["metro"] or first["metro"], "county": first["county"] or (cl or {}).get("county", ""),
                    "lots": first["lots"] or (cl or {}).get("lots", ""), "stage": first["stage"], "filed": first["filed"],
                    "rank": (cl or {}).get("rank", ""), "approve_id": g.get("id") or first["id"],
                    "lead_ids": " ".join(x["id"] for x in radar), "step": step,
                    "hold": "" if step == "Pool" else step, "gate_sig": g.get("sig", ""), "approved_at": g.get("approved_at", ""),
                    "allocated": kind, "rep": rep, "allocated_on": on, "allocated_builder": slot_b, "allocated_site": slot_s, "status": status, "gates": g.get("gates") or {},
                    "rep_status": rs, "rep_status_basis": rsb,
                    "prioritizer": next((x.get("prioritizer", "") for x in grp if x.get("prioritizer")), ""),
                    "origin": g.get("origin") or ("lead" if radar else "ranked")})
    out.sort(key=lambda r: (r["allocated"] != "none", r["metro"], r["builder"].lower(), r["project"].lower()))
    return out


def inputs(date, gates_path=None):
    import pool as PL, registry as REG
    rd = os.path.join(ROOT, "runs", date)
    leads = json.load(open(os.path.join(rd, "leads.json"), encoding="utf-8"))["leads"]
    cp = os.path.join(rd, "call-list.csv")
    calls = list(csv.DictReader(open(cp, encoding="utf-8"))) if os.path.exists(cp) else []
    gp = gates_path or os.path.join(rd, "gates.json")
    G = json.load(open(gp, encoding="utf-8"))["rows"] if os.path.exists(gp) else []
    if not gates_path:   # D-067: the verdict is the Project Ledger's (funnel.py --sync runs after gates.py, before this)
        import ledger_view as LV
        G = LV.rows(date, G)
    import glob as _g   # the morning run builds the Pool before rough.py writes today's view: read the newest on or before today
    _rp = sorted(p for p in _g.glob(os.path.join(ROOT, "runs", "*", "rough-state.json")) if p.split(os.sep)[-2] <= date)
    rough = json.load(open(_rp[-1], encoding="utf-8")) if _rp else {}
    fun = [e for e in csv.DictReader(open(FUNNEL, encoding="utf-8")) if e.get("ts", "") <= date] if os.path.exists(FUNNEL) else []
    company = lambda b, h="": REG.best_company(name=b, hubspot_id=h or None) or h or ""
    return leads, calls, G, rough, fun, PL.bid, company, nl_code, rep_signals(date, PL.bid)


def rep_signals(date, bid):
    """{builder_id | "co:<id>": {"owner", "touched"}} from today's HubSpot pulls: the board pull (owner, last outreach),
    the master ranking (owner, lifecycle) and the builder history (a rep's outbound call or email). Read-only files."""
    import glob, team as T
    names = {r["hubspot_name"] for r in T.reps()} | set(T.field("owner_id").values())
    by_id = {v: r["hubspot_name"] for r in T.reps() for v in [r["owner_id"]]}
    out = {}

    def put(keys, **kw):
        for k in keys:
            if k and k not in ("co:", "n:"):
                d = out.setdefault(k, {})
                for a, b in kw.items():
                    if b and not d.get(a):
                        d[a] = b

    def newest(name):
        ps = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", name)) if p.split(os.sep)[-2 if "launch" not in name else -3] <= date)
        return ps[-1] if ps else None
    bp = newest(os.path.join("launch", "board-hubspot.json"))
    for k, v in (json.load(open(bp, encoding="utf-8")) if bp else {}).items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        own = v.get("owner") if v.get("owner") in names else by_id.get(str(v.get("owner") or ""), "")
        lo = (v.get("last_outreach") or "").strip()
        put([bid(v.get("hubspot_company_name") or k), bid(k), "co:" + str(v.get("hubspot_company_id") or "")],
            owner=own, touched=f"last outreach {lo} (HubSpot)" if lo else "")
    mp = newest("master-ranking.csv")
    for r in (csv.DictReader(open(mp, encoding="utf-8")) if mp else []):
        own = r.get("owner") if r.get("owner") in names else by_id.get(r.get("owner") or "", "")
        lc = (r.get("lifecycle") or "").strip()
        put([bid(r.get("builder", "")), "co:" + (r.get("hubspot_company_id") or "")], owner=own,
            touched=f"HubSpot lifecycle {lc}" if lc[:1] in "3456789" else "")
    hp = newest("builder-history.csv")
    for r in (csv.DictReader(open(hp, encoding="utf-8")) if hp else []):
        if r.get("direction") == "out" and r.get("kind") in ("call", "email") and r.get("who") in names:
            put([bid(r.get("builder", "")), "co:" + (r.get("company_id") or "")], touched=f"{r['kind']} by {r['who']} {r.get('date', '')[:10]}")
    return out


def run(date, gates_path=None, out_dir=None):
    rows = build(*inputs(date, gates_path))
    paths = [os.path.join(out_dir, "signal-explorer.csv")] if out_dir else [HOME, os.path.join(ROOT, "runs", date, "signal-explorer.csv")]
    for p in paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    return rows


def load(date=None):
    """The combined rows (newest dated copy on or before date, else the home file); [] when none."""
    import glob
    c = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "signal-explorer.csv")) if not date or p.split(os.sep)[-2] <= date)
    p = c[-1] if c else HOME
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def summary(rows, leads_n, calls_n, pl_n=0):
    c = collections.Counter(r["allocated"] for r in rows)
    both = [r for r in rows if r["sources"] == "Radar + Call List"]
    return {"rows": len(rows), "inputs": leads_n + calls_n + pl_n, "folded_projects": leads_n + calls_n + pl_n - len(rows),
            "projects_and_land_rows": pl_n, "rep_status": dict(collections.Counter(r.get("rep_status", "") for r in rows)),
            "projects_in_both": len(both),
            "builders_in_both": len({r["builder_id"] for r in rows if "Radar" in r["sources"]} & {r["builder_id"] for r in rows if "Call List" in r["sources"]}),
            "allocated_current": c["current"], "allocated_past": c["past"], "allocated_none": c["none"],
            "ready_for_approval": sum(1 for r in rows if r["allocated"] == "none" and r["step"] == "your approval")}


def ledger_ids(r):
    """The ledger project_ids this row may already be recorded under: builder_id|site_code, |lead id, |key."""
    b = r.get("builder_id") or ""
    if not b or b.startswith("n:"):   # a filing that names no builder: its own id until the homebuilder gate names one
        b = "nb:" + re.sub(r"[^A-Za-z0-9_.:-]", "", (r.get("lead_ids") or r.get("site_code") or r.get("key") or "").split(",")[0].strip())
    xs = [r.get("site_code") or ""] + [x.strip() for x in (r.get("lead_ids") or "").replace(";", ",").split(",")] + [r.get("key") or ""]
    return [f"{b}|{x}" for x in xs if x]


def memorialize(rows, date, path=None):
    """Ryan, 2026-12-16: "all 628 need to be memorialized on the ledger. don't wait for the switch over". Every combined
    row with no event on the ledger gets one "ingested" event (outcome new), so the Project Ledger holds every
    project in the Signal Explorer. Idempotent: a row already on the ledger, or recorded earlier, is skipped."""
    import funnel as FN
    path = path or FUNNEL
    have = {e.get("project_id") for e in csv.DictReader(open(path, encoding="utf-8"))} if os.path.exists(path) else set()
    new = []
    for r in rows:
        ids = ledger_ids(r)
        if not ids or any(i in have for i in ids):
            continue
        e = FN._ev(date, r.get("builder") or "", r.get("company_id") or None, "", "ingested", "new", rep="",
                   actor="script", src="signal-explorer", project=r.get("project") or "")
        e["builder_id"], e["project_id"] = ids[0].split("|")[0], ids[0]
        e["event_id"] = "ing:" + (r.get("key") or ids[0])
        new.append(e); have.add(ids[0])
    if new:
        FN.append(new, path)
    return new


def self_test():
    bid = lambda n: "B" + norm(n).replace(" ", "")
    leads = [{"id": "L1", "builder": "Acme", "builder_id": "Bacme", "project": "Oak Hill", "county": "Harris", "metro": "Houston"},
             {"id": "L2", "builder": "Zed", "builder_id": "Bzed", "project": "Pine", "county": "Wake", "metro": "Raleigh"}]
    calls = [{"builder": "Acme", "project": "Oak  Hill", "site_code": "P-1", "metro": "Houston", "rank": "3"},   # same project by name
             {"builder": "Zed", "project": "Pine", "site_code": "NL-L2", "metro": "Raleigh"},                     # L2 on the Call List
             {"builder": "Cato", "project": "Ash", "site_code": "S-9", "metro": "Charlotte"},
             {"builder": "Dune", "project": "Fir", "site_code": "S-7", "metro": "Charlotte"}]
    G = [{"id": "L1", "step": "your approval", "sig": "s"}, {"id": "cl:S-9|Cato", "step": "your approval"}, {"id": "cl:S-7|Dune", "step": "Pool"}]
    rough = {"reps": {"ben": {"slots": [{"builder": "Cato", "site_code": "S-1", "entered": "2026-12-10"}]}}}
    fun = [{"stage": "rough_record", "builder_id": "Bdune", "rep": "mike", "ts": "2026-12-02",
            "detail": json.dumps({"kind": "exited", "rec": {"builder": "Dune"}})}]
    # Projects & land rows (Ryan, 2026-12-16, "A"): two builders on one site are two projects; a third shares Cato's name
    G += [{"id": "pl:S-9|Elm", "builder": "Elm", "project": "Ash", "site_code": "S-9", "step": "held: timely", "origin": "projects & land"},
          {"id": "pl:S-9|Fox", "builder": "Fox", "project": "Ash", "site_code": "S-9", "step": "held: timely", "origin": "projects & land"}]
    sig = {"Belm": {"owner": "Ben Conte"}, "Bfox": {"touched": "HubSpot lifecycle 3 - Working"}}
    rows = build(leads, calls, G, rough, fun, bid, lambda b, h="": "", code_of=lambda l: "NL-" + l["id"], signals=sig)
    by = {r["builder"]: r for r in rows}
    ok = len(rows) == 6 and by["Elm"]["sources"] == "Projects & land" and by["Elm"]["rep_status"] == "Allocated"
    ok &= by["Fox"]["rep_status"] == "Touched" and by["Cato"]["rep_status"] == "In a Rough" and by["Acme"]["rep_status"] == "—"
    ok &= by["Dune"]["rep_status"] == "Allocated"
    rows = [r for r in rows if r["builder"] not in ("Elm", "Fox")]
    ok &= len(rows) == 4 and by["Acme"]["sources"] == "Radar + Call List" and by["Acme"]["approve_id"] == "L1"
    ok &= by["Acme"]["site_code"] == "P-1" and by["Acme"]["allocated"] == "none"
    ok &= by["Cato"]["allocated"] == "current" and by["Cato"]["rep"] == "ben" and by["Cato"]["status"] == "In Ben's Rough"
    ok &= by["Dune"]["allocated"] == "past" and by["Dune"]["status"] == "Was with Mike"
    ok &= by["Zed"]["status"].startswith("worked") and by["Zed"]["sources"] == "Radar + Call List"
    s = summary(rows, 2, 4)
    ok &= s["folded_projects"] == 2 and s["allocated_current"] == 1 and s["ready_for_approval"] == 1
    import tempfile
    tp = os.path.join(tempfile.mkdtemp(), "funnel.csv")
    m1 = memorialize(rows, "2026-12-16", tp); m2 = memorialize(rows, "2026-12-16", tp)
    ok &= len(m1) == len(rows) and m2 == [] and all(e["stage"] == "ingested" for e in m1)
    # the same project twice with no Radar lead: the row furthest along is the verdict (Ashley Homes, 2026-12-25)
    G2 = [{"id": "cl:|Gum", "step": "held: address"},
          {"id": "pl:land:oak|Gum", "builder": "Gum", "project": "Oak", "site_code": "", "step": "Needs HubSpot", "approved_at": "2026-12-25", "origin": "projects & land"}]
    r2 = build([], [{"builder": "Gum", "project": "Oak", "site_code": "", "metro": "Jacksonville"}], G2, {"reps": {}}, [], bid, lambda b, h="": "")
    ok &= len(r2) == 1 and r2[0]["step"] == "Needs HubSpot" and r2[0]["approve_id"] == "pl:land:oak|Gum" and r2[0]["approved_at"] == "2026-12-25"
    print("signal_explorer self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--gates", default=None); ap.add_argument("--out", default=None)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    li = inputs(a.date, a.gates)
    rows = run(a.date, a.gates, a.out)
    led = [] if a.out else memorialize(rows, a.date)   # a dry run (--out) writes nothing to the ledger
    npl = sum(1 for g in li[2] if str(g.get("id", "")).startswith("pl:"))
    print(json.dumps({**summary(rows, len(li[0]), len(li[1]), npl), "ledger_received": len(led)}))
