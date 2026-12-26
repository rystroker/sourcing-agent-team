#!/usr/bin/env python3 -I
"""Fix 1, gate every qualifying project row (BPP fix plan rank 1, step 4; RC4; D-048 "one path for every lead", D-091).

Today the gate engine (scripts/gates.py) reads three inputs: the Radar leads, the Projects & land rows of the sheet's
consolidated list, and each builder's best Call List row. Every other qualifying project row never gets a gate row:
on 2026-12-22, 134 prioritizer rows ("other project" / "stale filing"), and on 2026-12-23 Keenan's load of 33 Market
Data records (32 Jacksonville), which no step reads at all.

This script runs those rows through the SAME gate chain (gates.pl_lead -> gates.ranked_results -> gates.evaluate) and,
while rules fixes.gate_every_project.mode is "count_only" (fix plan condition 3), only COUNTS: it writes
    research/bpp-agent/fix1-count-<date>.md    how many pass each gate, and the in-window ones by name
    research/bpp-agent/fix1-count-<date>.csv   one row per record: its gates and its step
and never touches runs/<d>/gates.json, the ledger, the Ready list or a rep's Rough. Going live (rows joining gates.json,
new in-window leads first on Ryan's Ready list, condition 5) is a separate switch flip after Ryan has seen the count.

    python3 -I scripts/gate_every_project.py --date 2026-12-23
    python3 -I scripts/gate_every_project.py --test
Stdlib only."""
import argparse, collections, csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
OUT = os.path.join(ROOT, "research", "bpp-agent")
GATES = ("timely", "homebuilder", "project", "not_financed", "theirs", "entity_named", "address")


def switch():
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return (P.get("fixes") or {}).get("gate_every_project") or {"on": False, "mode": "count_only"}


def _iso(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", (v or "").strip())
    return m.group(1) if m else ""


def ungated(date, covered=None):
    """The records with no gate row, by the lead trace's own rules (scripts/process_audit.py): state never_gated (passed
    the prioritizer, no gate row) and no_row (no row at any stage).
    covered=None: read today's gates.json through the trace (count-only).
    covered=set of (builder, project) keys: the rows the gate run is building right now (live), so the live run never
    reads its own output from the previous run (a row gated once would otherwise drop out and come back on alternate runs)."""
    import process_audit as PA
    if covered is None:
        rows, _ = PA.trace(PA.load(date))
        return [r for r in rows if r.get("state") in ("never_gated", "no_row")]
    D = PA.load(date)
    projects = {p for _, p in covered}
    out = []
    for m in D["market"]:
        k = (PA.norm(m["builder"]), PA.norm(m["project"]))
        if k in covered or (not k[0] and k[1] in projects):
            continue
        c = D["cand"].get(k)
        if c and c["section"] == "dropped":
            continue
        if c and c["section"] == "other project" and m["stage"] in PA.BY_RULE:
            continue
        if k in D["leads"] and D["leads"][k]["stage"] in ("Worked", "Not a fit"):
            continue
        out.append(dict(m, state="never_gated" if c else "no_row",
                        load_date=(m.get("data_loaded_on") or "")[:10] or D["added"].get(m["market_id"], "")))
    return out


def workbook_rows(date):
    """{lead_id or market_id: row} from Keenan's newest workbook copy on or before date (consolidated projects list):
    the only file that carries a load the sheet snapshot has not taken in yet (2026-12-23: the Jacksonville tab)."""
    ps = sorted(p for p in glob.glob(os.path.join(ROOT, "data", "workbook", "*", "consolidated-projects-list.csv"))
                if p.split(os.sep)[-2] <= date)
    out = {}
    for p in ps:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            for i in (r.get("lead_id") or "").split(";"):
                if i.strip():
                    out[i.strip()] = r
    return out


def candidate_of(t, C, M, W):
    """(sheet-like row, prioritizer row or a stand-in, source) for one traced record."""
    import process_audit as PA
    k = (PA.norm(t["builder"]), PA.norm(t["project"]))
    if t["state"] == "never_gated":
        c = C.get(k)
        return c, c, "candidates.csv (" + (c or {}).get("section", "?") + ")"
    w = W.get(t.get("market_id", "")) or {}
    m = M.get(t.get("market_id", "")) or {}
    r = {**m, **{a: b for a, b in w.items() if b}}
    r.setdefault("type", "Lead (filing)" if m.get("record_type") == "Lead filing" else "")
    lots = r.get("lots") or ""
    sub = re.search(r"lead stage:\s*([^;]+)", r.get("note") or "")
    # Not in the prioritizer's input at all, so there is no verdict to read: a stand-in with the same fields the timely
    # gate reads (stage, type, dated step, lots), labeled, so the count says which rows were timed this way
    c = dict(r, entered_date_iso=_iso(r.get("entered_stage_on") or r.get("stage_date") or r.get("signal_date")),
             lots_n=int(lots) if re.match(r"^\d+$", lots) else "", substage=sub.group(1).strip() if sub else "",
             status="not in the prioritizer input", drop_reason="", drop_detail="")
    return r, c, ("workbook " + w.get("source_tab", "") if w else "market.csv only")


def _leads(date, ts, live):
    """Engine-shaped leads (gates.pl_lead, the Projects & land adapter) for the traced records ts, and their notes."""
    import gates as G, facts as F, process_audit as PA
    G.RUN_DATE["d"] = date
    today, plat_on = dt.date.fromisoformat(date), F.plat_dates()
    C = {}   # the trace's own key and rule: a non-dropped row wins (never_gated = passed the prioritizer)
    for c in csv.DictReader(open(os.path.join(ROOT, "runs", date, "candidates.csv"), encoding="utf-8")):
        k = (PA.norm(c["builder"]), PA.norm(c.get("project")))
        if k not in C or c["section"] != "dropped":
            C[k] = c
    M = {m["market_id"]: m for m in csv.DictReader(open(os.path.join(ROOT, "data", "market-data", "market.csv"), encoding="utf-8"))}
    W = workbook_rows(date)
    LS, HF = G.pl_loan_screens(date), G.held_findings()
    gated_sites = collections.defaultdict(set)
    gp = os.path.join(ROOT, "runs", date, "gates.json")
    for g in (json.load(open(gp, encoding="utf-8")).get("rows") or []) if os.path.exists(gp) else []:
        if g.get("site_code"):
            gated_sites[g["site_code"]].add(g.get("builder", ""))
    xs, meta, seen = [], {}, set()
    for t in ts:
        r, c, src = candidate_of(t, C, M, W)
        if not r or not (r.get("builder") or "").strip():
            meta["(no builder) " + t.get("market_id", "")] = {"trace": t, "source": src, "skipped": "no builder named"}
            continue
        r = G.overlay_findings(r, HF.get(G.pl_id(r)))
        x = G.pl_lead(r, c, today, plat_on)
        lg = G.pl_loan_gate(r, LS.get(G.pl_id(r)[3:]) or (LS.get(f"{(r.get('site_code') or '').strip()}|{r['builder'].strip()}")
                                                         if (r.get("site_code") or "").strip() else None))
        if lg:
            x["gates"]["not_financed"] = lg
        if not live:
            x["id"] = "fx1:" + x["id"][3:]   # its own id space while count-only: never confused with a live pl: row
        if x["id"] in seen:
            continue   # one row per project id (two market records of the same site and builder)
        seen.add(x["id"])
        x["origin"] = "every project (fix 1)" if live else "fix1 count-only"
        xs.append(x)
        other = sorted(b for b in gated_sites.get(x["site_code"], ()) if b and F.bkey(b) != F.bkey(x["builder"]))
        meta[x["id"]] = {"trace": t, "source": src, "load": t.get("load_date", ""), "other_builder_gated": "; ".join(other)}
    return xs, meta


def run(date):
    """Count-only: the ungated records through the same chain, with no approvals; nothing is written to gates.json."""
    import gates as G
    xs, meta = _leads(date, ungated(date), live=False)
    return G.ranked_results(date, {}, None, xs=xs), meta


def live_rows(date, res, APR, src):
    """Live (fixes.gate_every_project.mode "live"; called by gates.run before apply_allocation): engine rows for every
    qualifying project row the run has not already built, with Ryan's approvals read like any other row."""
    import gates as G, process_audit as PA
    have = {r["id"] for r in res}
    covered = {(PA.norm(r.get("builder")), PA.norm(r.get("project"))) for r in res}
    xs, _ = _leads(date, ungated(date, covered), live=True)
    return G.ranked_results(date, APR, src, xs=[x for x in xs if x["id"] not in have])


def is_live():
    sw = switch()
    return bool(sw.get("on")) and sw.get("mode") == "live"


def step_of(r):
    """The engine's step, with a loan screen that never ran named as such: once gated, the row joins the Processing check
    list (D-104) and the loan screen runs in its call window; it is not a failed check."""
    nf = r["gates"].get("not_financed") or {}
    if r["step"] == "held: not_financed" and str(nf.get("why", "")).startswith("loan screen not run"):
        return "waits: loan screen (not run yet)"
    return r["step"]


def in_window(r):
    w = (r["gates"].get("timely") or {})
    return w.get("result") == "pass" and not w.get("why", "").startswith("active on the county record")


def write(date, res, meta):
    os.makedirs(OUT, exist_ok=True)
    cols = ["id", "builder", "project", "metro", "county", "lots", "step", "source", "load", "other_builder_gated", "timing"] + \
           [f"{g}_result" for g in GATES] + [f"{g}_why" for g in GATES]
    with open(os.path.join(OUT, f"fix1-count-{date}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in res:
            m = meta.get(r["id"], {})
            tm = r.get("timing") or {}
            w.writerow({"id": r["id"], "builder": r["builder"], "project": r["project"], "metro": r.get("metro", ""),
                        "county": r.get("county", ""), "lots": r.get("lots", ""), "step": step_of(r), "source": m.get("source", ""),
                        "load": m.get("load", ""), "other_builder_gated": m.get("other_builder_gated", ""),
                        "timing": (tm.get("label", "") + " " + tm.get("date", "") + (" → need " + tm["need_on"] if tm.get("need_on") else "")).strip(),
                        **{f"{g}_result": (r["gates"].get(g) or {}).get("result", "") for g in GATES},
                        **{f"{g}_why": (r["gates"].get(g) or {}).get("why", "") for g in GATES}})
    groups = (("134 never gated (prioritizer rows)", [r for r in res if meta[r["id"]]["trace"]["state"] == "never_gated"]),
              ("No row at any stage (incl. the 12-23 lead upload)", [r for r in res if meta[r["id"]]["trace"]["state"] == "no_row"]))
    L = [f"# Fix 1 count-only, {date}: every qualifying project row through the gates", "",
         f"**{len(res)} records with no gate row today run through the same gate chain; "
         f"{sum(in_window(r) for r in res)} are in their call window; "
         f"{sum(r['step'] not in ('',) and not str(r['step']).startswith('held') for r in res)} pass every free gate. Nothing written to gates.json.**", "",
         "Switch: `fixes.gate_every_project` " + json.dumps(switch()) + ". Count-only (fix plan condition 3): no lead reaches the Ready list "
         "or a rep until Ryan has seen this count.", "", "## Per gate", "",
         "| Group | Records | " + " | ".join(GATES) + " | Not held (any step) |", "|---|---|" + "---|" * (len(GATES) + 1)]
    for name, rs in groups + (("All", res),):
        cell = []
        for g in GATES:
            cn = collections.Counter((r["gates"].get(g) or {}).get("result", "-") for r in rs)
            cell.append(f"{cn.get('pass', 0)} pass · {cn.get('held', 0)} held · {cn.get('flag', 0) + cn.get('wait', 0)} flag")
        L.append(f"| {name} | {len(rs)} | " + " | ".join(cell) + f" | {sum(not str(r['step']).startswith('held') for r in rs)} |")
    L += ["", "## Where each would stop (step)", "", "| Step | 134 never gated | No row | All |", "|---|---|---|---|"]
    a, b = (collections.Counter(step_of(r) for r in rs) for _, rs in groups)
    for s, n in collections.Counter(step_of(r) for r in res).most_common():
        L.append(f"| {s} | {a.get(s, 0)} | {b.get(s, 0)} | {n} |")
    L += ["", "## In their call window (would go first on Ryan's Ready list, condition 5)", "",
          "| Builder | Project | Metro | Lots | Timely | Step | Timing |", "|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in res if in_window(r)), key=lambda r: (str(step_of(r)).startswith("held"), r["builder"])):
        tm = r.get("timing") or {}
        L.append(f"| {r['builder']} | {r['project']} | {r.get('metro', '')} | {r.get('lots', '') or 'n/r'} | {r['gates']['timely']['why']} | {step_of(r)} | "
                 f"{(tm.get('label', '') + ' ' + tm.get('date', '')).strip() or '—'} |")
    load = [r for r in res if (meta[r["id"]].get("load") or "") == date]
    if load:
        L += ["", f"## The {date} lead upload ({len(load)} of the Market Data records loaded {date})", "",
              "| Step | Records |", "|---|---|"] + [f"| {s} | {n} |" for s, n in collections.Counter(step_of(r) for r in load).most_common()]
    skipped = [v for v in meta.values() if v.get("skipped")]
    if any((v["trace"].get("load_date") or "") == date for v in skipped):
        L.append(f"| no builder named (not gated: gate 0 needs a named company) | {sum((v['trace'].get('load_date') or '') == date for v in skipped)} |")
    multi = [r for r in res if meta[r["id"]].get("other_builder_gated")]
    L += ["", "## Notes", "",
          f"- Source of each row: " + "; ".join(f"{s} {n}" for s, n in collections.Counter(meta[r['id']]['source'] for r in res).most_common()) + ".",
          "- Rows not in the prioritizer input are timed by a labeled stand-in built from the same fields the timely gate reads "
          "(stage, type, dated step, lots); none of them had a verdict to read.",
          f"- {len(multi)} sites already have a gate row under another builder name (multi-builder sites); counted on their own here.",
          f"- Not run, no builder named on any source ({len(skipped)}): " + "; ".join(f"{v['trace'].get('project', '')} ({v['trace'].get('market_id', '')})" for v in skipped) + ".",
          "- \"waits: loan screen\" = the live engine holds a row whose loan screen never ran (gates.py); once gated it joins the "
          "Processing check list (D-104) and is screened in its call window. It is not a failed check.", "- Count from `scripts/gate_every_project.py`; per record: "
          f"`research/bpp-agent/fix1-count-{date}.csv`."]
    open(os.path.join(OUT, f"fix1-count-{date}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return L[2]


def self_test():
    ok = True
    def t(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    tr = {"state": "no_row", "market_id": "jax:1", "builder": "Acme Homes LLC", "project": "Oak Run"}
    M = {"jax:1": {"market_id": "jax:1", "record_type": "Lead filing", "builder": "Acme Homes LLC", "project": "Oak Run",
                   "stage": "Plan filed", "stage_date": "2026-10-15", "lots": ""}}
    W = {"jax:1": {"lead_id": "jax:1", "source_tab": "Jacksonville (2026-12-23)", "type": "Project (plan filed)",
                   "stage": "Lots planned or platted, no homes started", "entered_stage_on": "2026-10-15", "lots": "28", "builder": "Acme Homes LLC"}}
    r, c, src = candidate_of(tr, {}, M, W)
    t("workbook row wins over market.csv", r["type"] == "Project (plan filed)" and r["lots"] == "28")
    t("stand-in carries the dated step and lots", c["entered_date_iso"] == "2026-10-15" and c["lots_n"] == 28)
    t("stand-in is labeled", c["status"] == "not in the prioritizer input" and src.startswith("workbook"))
    r2, c2, _ = candidate_of({"state": "never_gated", "builder": "B", "project": "P"}, {("b", "p"): {"builder": "B", "section": "other project"}}, {}, {})
    t("prioritizer row is used as is", c2 is r2 and c2["section"] == "other project")
    t("never touches gates.json", "gates.json\"), \"w\"" not in open(__file__, encoding="utf-8").read().replace("'", "\""))
    t("in_window excludes the D-065 activity pass", not in_window({"gates": {"timely": {"result": "pass", "why": "active on the county record: x"}}}))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if self_test() else 1)
    sw = switch()
    if sw.get("on") and sw.get("mode") != "count_only":
        sys.exit("fixes.gate_every_project is live: the gate run itself carries these rows (scripts/gates.py); no count to write")
    res, meta = run(a.date)
    print(write(a.date, res, meta))
    print(f"wrote research/bpp-agent/fix1-count-{a.date}.md and .csv")


if __name__ == "__main__":
    main()
