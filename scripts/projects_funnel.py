#!/usr/bin/env python3 -I
"""One funnel for every live project (Ryan, 2026-12-10: "A with conditions"; "a" Keenan's confirmed counts at Fit;
"a" shadow first). Stdlib only, no model.

    python3 -I scripts/projects_funnel.py --date 2026-12-10      # writes runs/<date>/qualified.json
    python3 -I scripts/projects_funnel.py --test

Inputs: the live rows of Keenan's Projects & land tab (runs/<date>/candidates.csv, stage "Lots planned or platted,
no homes started", the leads Ryan approved on the Radar left out: they come from the lead tabs) and both lead tabs
(runs/<date>/lead-triage.json "new" + lead-attached.json "worked"). Every builder is gated, worked ones too ("we will
speak to any builder that has a live, qualified project").

One project = one site of one builder, deduped across the tabs: a lead row on a Projects site (same builder, same
project name) is the same project; the lead row wins (it carries Verify facts and contacts).

The 6 gates in the rules' order (intake.gates; Ryan, 2026-12-11: "the order Is Important", free checks first, paid last),
each from scripts/verify_rule.py gates() (one engine): Timely -> Real homebuilder -> Real project -> Not financed ->
Truly theirs -> Reachable. Unknown is waiting, never a pass. A project's stop = its first gate that is not
a pass. Mode "shadow" (rules intake.verify.one_funnel.mode): the file is shown, nothing is dealt from it.
"""
import argparse, collections, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts as F            # noqa: E402
import verify_rule as VR     # noqa: E402
import registry as RG        # noqa: E402

LIVE = "Lots planned or platted, no homes started"
GATE_NAME = {"timely": "Timely", "homebuilder": "Real homebuilder", "project": "Real project",
             "not_financed": "Not financed", "theirs": "Truly theirs", "reachable": "Reachable"}
ORDER = [(GATE_NAME.get(g, g), [g]) for g in VR.GATES]   # one stage per gate, in the rules' order
PASS_SCREEN = {"CLEAR", "NO DATA"}


def pkey(builder_id, project):
    """The dedupe key: the builder (registry id, else its normalized name) and the normalized project name."""
    return (builder_id or "", re.sub(r"[^a-z0-9]+", " ", (project or "").lower()).strip())


def loan_of(key, county, loans):
    """The loan screen for one Projects row (decisions-loan.csv): its status code, else keep/drop/unsure as CLEAR /
    LOAN IN PLACE / UNCLEAR; NO DATA = the check found no records to read; none = not run."""
    r = loans.get(key)
    if r:
        sc = (r.get("status_code") or "").strip().upper()
        if sc:
            return sc
        return {"keep": "CLEAR", "drop": "LOAN IN PLACE", "unsure": "UNCLEAR"}.get((r.get("decision") or "").strip(), "")
    return ""   # Wake is screened like every county (Ryan, 2026-12-22): no record = not run


def project_row(c, today, of, reg):
    """A Projects & land candidate row in the gate engine's row shape (verify_rule.gates)."""
    r = dict(c)
    deed = F._d(c.get("first_lot_deed_on")) if hasattr(F, "_d") else None
    if of.get("developer_plat_from_first_lot_deed") and deed and str(deed) > (c.get("entered_date_iso") or "")[:10]:
        r["entered_date_iso"] = str(deed)   # a developer's plat: the builder's clock starts at its first lot deed
    g, _k, v = F.place(r, today)
    src = (c.get("plat_source") or c.get("note") or "").lower()
    return {"id": c["key"], "builder": c["builder"], "builder_id": reg.resolve(c["builder"]) or "", "project": c["project"],
            "county": c.get("county", ""), "metro": c.get("metro", ""), "lots": c.get("lots_n") or c.get("lots") or "",
            "date": r.get("entered_date_iso") or "", "stage": c.get("type", ""), "checks": [], "_timing": (g, v),
            "date_estimated": "plat book order" if "estimated" in src else "",
            "permits_known": (c.get("homes_permitted") or "").strip() != "" or "plan filed" in (c.get("type") or ""),
            "address": c.get("address", ""), "site_code": c.get("site_code", ""), "source": "Projects & land"}


def cascade(rows):
    """[(row, gates)] -> {gate counts, stops}; each row gets its first non-pass gate (or None)."""
    counts, cur = [], rows
    for name, keys in ORDER:
        keep, why = [], collections.Counter()
        for r, g in cur:
            res = [g[k] for k in keys]
            if all(x[0] == "pass" for x in res):
                keep.append((r, g))
                continue
            x = next((x for x in res if x[0] == "fail"), None) or next(x for x in res if x[0] != "pass")
            why[(x[0], x[1][:70])] += 1
        counts.append({"gate": name, "in": len(cur), "kept": len(keep),
                       "stops": [{"result": a, "why": b, "n": n} for (a, b), n in why.most_common()]})
        cur = keep
    return counts, cur


def stop_of(g):
    for name, keys in ORDER:
        for k in keys:
            if g[k][0] != "pass":
                return name, g[k][0], g[k][1]
    return None, "pass", "qualified"


def build(date):
    today = dt.date.fromisoformat(date)
    run = os.path.join(ROOT, "runs", date)
    of = VR.OF
    reg = RG.Registry() if hasattr(RG, "Registry") else RG._registry()
    import leads as LS, unlock_queue as UQ
    FA, EX = UQ.facts_loans(), LS.elementix_contacts(date)
    T = json.load(open(os.path.join(run, "lead-triage.json"), encoding="utf-8"))["rows"]
    A = json.load(open(os.path.join(run, "lead-attached.json"), encoding="utf-8"))["rows"]
    loans = {r["key"]: r for r in csv.DictReader(open(os.path.join(run, "decisions-loan.csv"), encoding="utf-8"))}
    on_record = F.contacts_on_record(os.path.join(run, "phones.csv"))
    lead_ct = F.lead_contacts(date)
    out, seen = [], set()
    for r, src in [(x, "lead tab") for x in T] + [(x, "lead tab (worked)") for x in A]:
        f = FA.get(r["id"], {})
        g = VR.gates(r, f, today, LS.contact_of(r, EX.get(r["id"]), date), VR.tie_inputs(r, f, date))
        bid = r.get("builder_id") or reg.resolve(r.get("builder")) or ""
        seen.add(pkey(bid, r.get("project")))
        out.append(({**r, "builder_id": bid, "source": src}, g))
    dup = 0
    for c in csv.DictReader(open(os.path.join(run, "candidates.csv"), encoding="utf-8")):
        if c.get("stage") != LIVE or c.get("site_code", "").startswith("NL-"):
            continue   # NL-: a lead Ryan approved on the Radar (load_approved.py --merge); it is gated from its lead tab
        r = project_row(c, today, of, reg)
        if pkey(r["builder_id"], r["project"]) in seen:
            dup += 1
            continue
        seen.add(pkey(r["builder_id"], r["project"]))
        r["loan"] = loan_of(c["key"], c.get("county"), loans)
        hub = RG.best_company(c["builder"]) if hasattr(RG, "best_company") else ""
        ph_em = on_record.get(hub, (False, False)) if hub else (False, False)
        contact = "phone" if ph_em[0] else "email" if ph_em[1] else ("phone" if any(lead_ct.get(F.bkey(c["builder"]), (False, False))) else "")
        g = VR.gates(r, {}, today, contact, VR.tie_inputs(r, {}, date))
        out.append((r, g))
    counts, qual = cascade(out)
    items = []
    for r, g in out:
        st, res, why = stop_of(g)
        items.append({"id": r["id"], "builder": r.get("builder", ""), "builder_id": r.get("builder_id", ""),
                      "project": r.get("project", ""), "county": r.get("county", ""), "metro": r.get("metro", ""),
                      "lots": r.get("lots", ""), "source": r.get("source", ""), "stop": st, "stop_result": res, "stop_why": why,
                      "gates": {k: {"result": g[k][0], "why": g[k][1]} for k in VR.GATES}})
    meta = {"date": date, "mode": of.get("mode", "shadow"),
            "inputs": {"projects_live": sum(1 for x in items if x["source"] == "Projects & land"),
                       "lead_tabs": sum(1 for x in items if x["source"] != "Projects & land"), "deduped": dup},
            "cascade": counts, "qualified": [x for x in items if x["stop"] is None],
            "qualified_builders": sorted({x["builder"] for x in items if x["stop"] is None}), "projects": items}
    json.dump(meta, open(os.path.join(run, "qualified.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return meta


def self_test():
    g = {k: ("pass", "ok") for k in VR.GATES}
    assert stop_of(g) == (None, "pass", "qualified")
    g2 = {**g, "timely": ("unknown", "waiting: the date is an estimate")}
    assert stop_of(g2)[0] == "Timely" and stop_of(g2)[1] == "unknown"
    g3 = {**g, "theirs": ("fail", "another builder")}
    c, q = cascade([({"id": 1}, g), ({"id": 2}, g2), ({"id": 3}, g3)])
    assert [x["kept"] for x in c] == [2, 2, 2, 2, 1, 1] and len(q) == 1, c
    # Ryan, 2026-12-11: "the order Is Important": free checks first, paid last; the reported stop is the first miss
    assert [x["gate"] for x in c] == ["Timely", "Real homebuilder", "Real project", "Not financed", "Truly theirs", "Reachable"]
    g4 = {**g, "homebuilder": ("fail", "land developer"), "reachable": ("unknown", "no contact")}
    assert stop_of(g4)[0] == "Real homebuilder"
    assert pkey("B1", "Oak Ridge, Phase 2") == pkey("B1", "oak ridge phase 2")
    assert loan_of("x", "Wake", {}) == "" and loan_of("k", "", {"k": {"decision": "drop"}}) == "LOAN IN PLACE"
    print("projects_funnel self-test: PASS")
    return 0


def main():
    if "--test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    m = build(a.date)
    print(f"one funnel ({m['mode']}): {m['inputs']['projects_live']} Projects rows + {m['inputs']['lead_tabs']} lead rows "
          f"({m['inputs']['deduped']} Projects rows deduped onto leads)")
    for x in m["cascade"]:
        print(f"  {x['gate']:9} {x['in']:4} -> {x['kept']:4}" + (f"   top stop: {x['stops'][0]['why']} ({x['stops'][0]['n']})" if x["stops"] else ""))
    print(f"qualified: {len(m['qualified'])} projects, {len(m['qualified_builders'])} builders; runs/{a.date}/qualified.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
