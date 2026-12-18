#!/usr/bin/env python3
"""The one door (Ryan, 2026-12-16: "way too much iteration ... older, past project decisions are affecting the new gate
process"; plan "one door", agreed by the System Engineer and the GTM Strategist). runs/<d>/pool.json holds one row per
project, from the Signal Explorer's one project file (scripts/signal_explorer.py: Radar leads and every call-list project,
deduped, with the gate engine's verdict and who it was allocated to), and every consumer reads it: the Allocation Pool board, load_picks.py, rough.py's refill. Nothing reaches a rep around it.

  offer         yes when the engine's step is "Pool" (approved on the Radar, every gate passed, HubSpot in place) and the
                project was never allocated to a rep (Ryan, 2026-12-16: "Do not treat those separtely unless they've already
                been allocated to a rep either currently or in the past"); else hold "allocated: current|past (rep)"
  hold          the step that holds it otherwise ("held: timely", "your approval", "Needs HubSpot", ...)
  passes_free   every free gate passes and a contact is on file (what a builder already in a Rough is checked against;
                its approval came from Ryan's pick before the cutover)
  offer_builder the builder's best offered project (lowest call-list rank, then the Radar order)
  company_id    registry.best_company (one resolver); builder_id the registry id
  approved_at   Ryan's Radar click; a board pick older than it is void (generalizes the board's "since")

    python3 -I scripts/pool.py --date 2026-12-17            after gates.py, before rough.py and load_picks.py
    python3 -I scripts/pool.py --date 2026-12-16 --out <dir>  a dry run writes there
    python3 -I scripts/pool.py --test
Stdlib only."""
import argparse, collections, csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
PRE = ["timely", "homebuilder", "project", "not_financed", "theirs"]


def _rank(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 1e9


def build(gates_rows, resolve=None, builder_id=None):
    """gates.json rows -> pool rows (pure). resolve(builder, hint) -> company id; builder_id(builder) -> registry id."""
    resolve = resolve or (lambda b, h="": h or "")
    builder_id = builder_id or (lambda b: b.upper())
    out = []
    for i, g in enumerate(gates_rows):
        G = g.get("gates") or {}
        held_free = [k for k in PRE if (G.get(k) or {}).get("result") == "held"]
        contact = (G.get("contact_on_file") or {}).get("result") == "pass"
        alloc = g.get("allocated") or "none"   # Ryan, 2026-12-16: a project allocated to a rep, now or before, is never re-offered
        offer = g.get("step") == "Pool" and alloc == "none"
        site = g.get("site_code") or (g["id"].split(":", 1)[1].split("|", 1)[0] if str(g["id"]).startswith(("cl:", "pl:")) and not str(g["id"]).startswith("pl:land:") else "")
        out.append({"key": f"{site}|{g.get('builder', '')}" if site else g["id"], "lead_id": g["id"], "origin": g.get("origin", "lead"),
                    "builder": g.get("builder", ""), "builder_id": builder_id(g.get("builder", "")),
                    "company_id": g.get("company_id") or resolve(g.get("builder", ""), ""),
                    "project": g.get("project", ""), "site_code": site, "metro": g.get("metro", ""), "lots": g.get("lots"),
                    "rank": g.get("rank", ""), "order": i, "step": g.get("step", ""),
                    "allocated": alloc, "rep": g.get("rep", ""), "allocated_builder": g.get("allocated_builder", ""), "allocated_site": g.get("allocated_site", ""),
                    "offer": "yes" if offer else "no",
                    "hold": "" if offer else (f"allocated: {alloc} ({g.get('rep', '')})" if alloc != "none" else g.get("step") or "not scored"),
                    "passes_free": bool(not held_free and contact), "free_hold": (held_free[0] if held_free else ("" if contact else "contact_on_file")),
                    "approved_at": g.get("approved_at", ""), "offer_builder": False})
    best = {}
    for r in out:
        if r["offer"] == "yes":
            k = r["builder_id"]
            if k not in best or (_rank(r["rank"]), r["order"]) < (_rank(best[k]["rank"]), best[k]["order"]):
                best[k] = r
    for r in best.values():
        r["offer_builder"] = True
    return out


def load(date):
    """pool.json rows for date, or None when the file is missing (consumers then fall back and say so)."""
    p = os.path.join(ROOT, "runs", date, "pool.json")
    return json.load(open(p, encoding="utf-8"))["rows"] if os.path.exists(p) else None


def by_builder(rows):
    """{registry builder id: [rows]} for consumers that start from a builder name."""
    d = collections.defaultdict(list)
    for r in rows or []:
        d[r["builder_id"]].append(r)
    return d


def bid(name):
    """The registry builder id for a name (the one resolver of identity), or its normalized form."""
    import facts as F
    try:
        import registry as REG
        return REG.resolve(name=name) or F.bkey(name)
    except Exception:
        return F.bkey(name)


def entry_offer(rows, builder, at=None, row=None):
    """What a Rough slot keeps from the gate engine's offer at the moment it enters (check_run one_door reads it from the
    rough_record event on the ledger, since a later same-day Data refresh rewrites pool.json; 2026-12-18). None = no row."""
    from datetime import datetime, timezone
    if row is None:
        rs = by_builder(rows).get(bid(builder), []) if rows else []
        row = next((r for r in rs if r.get("offer_builder")), None) or next((r for r in rs if r.get("offer") == "yes"), None)
    if not row:
        return None
    return {"key": row.get("key", ""), "lead_id": row.get("lead_id", ""), "offer": row.get("offer", ""), "step": row.get("step", ""),
            "hold": row.get("hold", ""), "company_id": str(row.get("company_id") or ""), "at": at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def run(date, out_dir=None, gates_path=None):
    """pool.json from the Signal Explorer's one project file (signal_explorer.py: both sources, deduped, with allocation)."""
    import registry as REG, signal_explorer as SE
    se_rows = SE.run(date, gates_path, out_dir)
    if not out_dir:   # every project in the table is on the Project Ledger the moment it appears (Ryan, 2026-12-17)
        SE.memorialize(se_rows, date)
    G = [{**r, "id": r["approve_id"]} for r in se_rows]
    rows = build(G, resolve=lambda b, h="": REG.best_company(name=b, hubspot_id=h or None) or h or "", builder_id=bid)
    d = out_dir or os.path.join(ROOT, "runs", date)
    os.makedirs(d, exist_ok=True)
    summ = {"date": date, "projects": len(rows), "offer_yes": sum(r["offer"] == "yes" for r in rows),
            "builders_offered": sum(r["offer_builder"] for r in rows),
            "holds": dict(collections.Counter((r["hold"] or "offered").split(" (")[0] if r["hold"].startswith(("held", "allocated")) else (r["hold"] or "offered") for r in rows).most_common())}
    json.dump({**summ, "rows": rows}, open(os.path.join(d, "pool.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return summ, rows


def sweep(rows, out_csv):
    """One company per builder (SE): every pool builder with more than one matched HubSpot company in
    data/registry/hubspot-lookup.csv and no `chosen` row gets a proposed `chosen` (its market's state first, then the newest
    activity). Written to out_csv for the cutover; never applied here. Returns the rows proposed."""
    import facts as F
    lp = os.path.join(ROOT, "data", "registry", "hubspot-lookup.csv")
    L = list(csv.DictReader(open(lp, encoding="utf-8"))) if os.path.exists(lp) else []
    ST = {"houston": "TX", "austin": "TX", "williamson": "TX", "dallas": "TX", "charlotte": "NC", "raleigh": "NC", "atlanta": "GA", "forsyth": "GA"}
    want = {}
    for r in rows:
        st = next((v for k, v in ST.items() if k in str(r.get("metro", "")).lower()), "")
        want.setdefault(F.bkey(r["builder"]), (r["builder"], st))
    by = collections.defaultdict(list)
    for r in L:
        by[F.bkey(r.get("builder", ""))].append(r)
    out = []
    for k, (b, st) in want.items():
        rs = [r for r in by.get(k, []) if r.get("verdict") in ("match", "chosen")]
        ids = {r["company_id"] for r in rs if r.get("company_id")}
        if len(ids) < 2 or any(r.get("verdict") == "chosen" for r in rs):
            continue
        pick = sorted(rs, key=lambda r: ((r.get("state") or "") == st, r.get("last_activity") or ""), reverse=True)[0]
        for r in rs:
            out.append({**r, "proposed": "chosen" if r["company_id"] == pick["company_id"] else "wrong" if (st and r.get("state") and r["state"] != st) else "match",
                        "basis": f"market state {st or 'unknown'}; newest activity {pick.get('last_activity') or 'none'}"})
    if out:
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    return out


def slot_verdicts(date, state):
    """{(rep, builder): (passes, hold)} for every filled Rough slot: its own project's call-list row run through the engine's
    free gates and contact (gates.ranked_lead adapter; NL- rows included, since a loaded Radar lead leaves the lead list).
    A builder already in a Rough had Ryan's pick as its approval before the cutover."""
    import gates as G, registry as REG, facts as F
    p = os.path.join(ROOT, "runs", date, "call-list.csv")
    cl = list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
    src, out = G.contact_sources(date), {}
    for tag, rep in (state.get("reps") or {}).items():
        for s in rep.get("slots") or []:
            if s.get("status") != "filled":
                continue
            row = next((r for r in cl if r.get("site_code") and r.get("site_code") == s.get("site_code")), None) or \
                next((r for r in cl if F.bkey(r.get("builder", "")) == F.bkey(s["builder"])), None)
            if not row:
                out[(tag, s["builder"])] = (False, "not on today's call list")
                continue
            x = G.ranked_lead(row)
            if str(row.get("site_code") or "").startswith("NL-"):   # a Radar lead: it passed the engine's timely gate when approved
                x["gates"]["timely"] = {"result": "pass", "why": "Radar lead approved through the gate engine"}
            cid = s.get("company_id") or REG.best_company(name=x["builder"], hubspot_id=x["company_hint"] or None) or ""
            o, _ = G.evaluate(x, {"contact": G.contact_any(x["builder"], cid, src), "web": F.web_gate(x["builder"], cid or None, date)[:2],
                                  "tried": "", "approved": True, "hubspot_missing": [], "owner_set": True, "theirs_holds": False})
            held = [k for k in PRE if o[k][0] == "held"]
            ok = not held and o["contact_on_file"][0] == "pass"
            out[(tag, s["builder"])] = (ok, "" if ok else (f"{held[0]}: {o[held[0]][1]}" if held else "no phone or email on record"))
    return out


def self_test():
    P = lambda r: {"result": r, "why": ""}
    g = lambda i, b, step, rank="", free="pass", ct="pass": {"id": i, "builder": b, "step": step, "rank": rank, "origin": "ranked",
                                                          "gates": {**{k: P(free) for k in PRE}, "contact_on_file": P(ct)}}
    rows = build([g("cl:S1|A", "A", "Pool", "5"), g("cl:S2|A", "A", "Pool", "2"), g("x1", "B", "your approval"),
                  g("cl:S3|C", "C", "held: timely", free="held"), g("cl:S4|D", "D", "your approval", ct="flag")])
    ok = [r["offer_builder"] for r in rows] == [False, True, False, False, False]
    ok &= rows[2]["offer"] == "no" and rows[2]["hold"] == "your approval" and rows[2]["passes_free"]
    ok &= not rows[3]["passes_free"] and rows[3]["free_hold"] == "timely"
    ok &= not rows[4]["passes_free"] and rows[4]["free_hold"] == "contact_on_file"
    ok &= rows[0]["key"] == "S1|A" and rows[2]["key"] == "x1"
    al = build([{**g("cl:S5|E", "E", "Pool", "1"), "allocated": "past", "rep": "mike"}])[0]
    ok &= al["offer"] == "no" and al["hold"] == "allocated: past (mike)" and not al["offer_builder"]
    print("pool self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--out", default=None); ap.add_argument("--test", action="store_true")
    ap.add_argument("--sweep", default=None, help="write the registry sweep's proposed chosen rows to this CSV (applied at the cutover)")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    s, rows = run(a.date, a.out)
    if a.sweep:
        s["sweep_proposed_builders"] = len({r["builder"] for r in sweep(rows, a.sweep)})
    print(json.dumps(s))
