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
  step, hold    the gate engine's verdict (runs/<d>/gates.json), gate_sig the gate-by-gate signature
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
        "status"]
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
            v = ("current", rep, s.get("entered", ""))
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
        v = ("past", e.get("rep", ""), e.get("ts", ""))
        for k in (e.get("builder_id") or bid(rec.get("builder", "")), "sc:" + (rec.get("site_code") or ""),
                  "co:" + str(rec.get("company_id") or "")):
            if k and k not in ("sc:", "co:", "n:"):
                if k not in past or v[2] < past[k][2]:
                    past[k] = v   # the first time the builder reached a rep
    return cur, past


def build(leads, call_rows, gates_rows, rough, funnel_rows, bid, company, code_of=nl_code):
    """Pure: the combined rows (each with its engine "gates" dict in memory; the CSV keeps gate_sig)."""
    G = {g["id"]: g for g in gates_rows}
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
    uf = _UF()
    for i, it in enumerate(items):
        uf.find(i)
        for k in ("sc:" + it["site_code"] if it["site_code"] else "", "bp:" + it["builder_id"] + "|" + norm(it["project"]) if norm(it["project"]) else ""):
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
        g = next((G[x["id"]] for x in radar if x["id"] in G), None) or next((G[x["id"]] for x in grp if x["id"] in G), None) or {}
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
        kind, rep, on = a or ("none", "", "")
        step = g.get("step", "")
        status = (f"In {rep.title()}'s Rough" if kind == "current" else f"Was with {rep.title()}" if kind == "past"
                  else step or ("worked (attached to a builder already with a rep)" if radar else "not scored"))
        out.append({"key": f"{site}|{first['builder']}" if site else first["id"],
                    "sources": " + ".join(s for s in ("Radar", "Call List") if any(x["src"] == s for x in grp)),
                    "builder": first["builder"], "builder_id": bidv, "company_id": cid or "", "project": first["project"],
                    "site_code": site, "metro": (cl or first)["metro"] or first["metro"], "county": first["county"] or (cl or {}).get("county", ""),
                    "lots": first["lots"] or (cl or {}).get("lots", ""), "stage": first["stage"], "filed": first["filed"],
                    "rank": (cl or {}).get("rank", ""), "approve_id": g.get("id") or first["id"],
                    "lead_ids": " ".join(x["id"] for x in radar), "step": step,
                    "hold": "" if step == "Pool" else step, "gate_sig": g.get("sig", ""), "approved_at": g.get("approved_at", ""),
                    "allocated": kind, "rep": rep, "allocated_on": on, "status": status, "gates": g.get("gates") or {},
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
    rp = os.path.join(rd, "rough-state.json")
    rough = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {}
    fun = [e for e in csv.DictReader(open(FUNNEL, encoding="utf-8")) if e.get("ts", "") <= date] if os.path.exists(FUNNEL) else []
    company = lambda b, h="": REG.best_company(name=b, hubspot_id=h or None) or h or ""
    return leads, calls, G, rough, fun, PL.bid, company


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


def summary(rows, leads_n, calls_n):
    c = collections.Counter(r["allocated"] for r in rows)
    both = [r for r in rows if r["sources"] == "Radar + Call List"]
    return {"rows": len(rows), "inputs": leads_n + calls_n, "folded_projects": leads_n + calls_n - len(rows),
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
    rows = build(leads, calls, G, rough, fun, bid, lambda b, h="": "", code_of=lambda l: "NL-" + l["id"])
    by = {r["builder"]: r for r in rows}
    ok = len(rows) == 4 and by["Acme"]["sources"] == "Radar + Call List" and by["Acme"]["approve_id"] == "L1"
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
    print(json.dumps({**summary(rows, len(li[0]), len(li[1])), "ledger_received": len(led)}))
