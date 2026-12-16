#!/usr/bin/env python3 -I
"""The gate engine, live since D-048 (2026-12-16; first built in shadow, D-038; Ryan, 2026-12-15: "all of these gates need to live in one place - and it should be
integrated with the project ledger"). It changes nothing anyone sees: it reads what the morning run already wrote and
reports where the D-038 order would decide differently from today's code.

D-038 order (Ryan, 2026-12-15): "The elementix contact lookup should run after all the other gates have passed, and it's
been checked that we don't have the contact info in HubSpot. The HubSpot record setup happens after the Sales Mgr has
approved the lead to go to the Allocation Pool"; gates filter only, the GTM Strategist prioritizes.

    1 timely · 2 homebuilder (web inside) · 3 project · 4 not_financed · 5 theirs      free, every morning
    contact_on_file (HubSpot first, then Keenan's tab)
    paid_lookup     only when gates 1-5 all pass and nothing is on file
    approval        the sales manager
    hubspot         company + contact + Lead, read back (D-035)                          after approval
    owner_set       the rep on company, contact and Lead (MCP)                            on allocation
    enrolled        the rep's own Loop sequence (HubSpot API: the MCP cannot enroll)      after the owner is set

Results: pass · flag (can't be measured yet: missing data, an outage, expired evidence; the lead still moves) · held (the
data is there and the lead misses the metric). An outage or a check not run is a flag, never a hold (Systems Engineer fix 5).
The engine is a pure function of its inputs (evaluate); main() only gathers inputs and writes:
    runs/<d>/gates.json             every lead, every gate, the next step
    runs/<d>/gates-diff.csv         each lead where the engine and today's code disagree, with the reason
    The ledger: scripts/funnel.py qualified() reads gates.json and writes each lead's engine result (step, signature,
    evidence, rule_version = rules hash) on its "qualified" event, whenever it changes. No side file.
    python3 -I scripts/gates.py --streak   per gate, days in a row with 0 unexplained diffs; ready at cutover_days

    python3 -I scripts/gates.py --date 2026-12-15
    python3 -I scripts/gates.py --test
Stdlib only."""
import argparse, collections, csv, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

_P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
GE = _P["intake"]["gate_engine"]   # the one home of the order, the outcome map and the cutover rule
ORDER = [s["id"] for s in GE["steps"]]
PRE = [s["id"] for s in GE["steps"] if s["when"] == "before_approval" and s["cost"] == "free" and s["id"] != "contact_on_file"]   # gates 1-5
SYM = {"pass": "+", "flag": "?", "held": "x", "n/a": "-", "wait": "."}


def rules_hash():
    """The version stamp on every event (Systems Engineer fix 2): the intake rules and the team file."""
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return hashlib.sha256(json.dumps(P["intake"], sort_keys=True).encode()).hexdigest()[:12]


def _map(result, shadow=False):
    """verify_rule's pass / unknown / fail -> pass / flag / held. A gate in shadow never holds."""
    m = GE["outcome_map"].get(result, "flag")
    return "flag" if (shadow and m == "held") else m


def evaluate(lead, ctx):
    """One lead -> {gate: (result, why)} in ORDER, and its next step. Pure: everything comes in lead and ctx.
    lead: a leads.json row. ctx: contact (phone/email/hubspot/bad/''), web ('pass'/'hold'/'wait', why), tried (a finished
    paid lookup's status or ''), approved (bool), hubspot_missing (list or None when not approved), owner_set (bool),
    theirs_holds (bool: rules address_check.fail_holds)."""
    g, out = lead.get("gates") or {}, {}
    for k in PRE:
        r, why = (g.get(k) or {}).get("result", "unknown"), (g.get(k) or {}).get("why", "not checked")
        out[k] = (_map(r, shadow=(k == "theirs" and not ctx.get("theirs_holds"))), why)
    w, wwhy = ctx.get("web") or ("wait", "web check not run")
    if out["homebuilder"][0] != "held":   # web presence is a check inside gate 2
        if w == "hold":
            out["homebuilder"] = ("held", "web: " + wwhy)
        elif w != "pass" and out["homebuilder"][0] == "pass":
            out["homebuilder"] = ("flag", "web not checked yet: " + wwhy)
    # Ryan, 2026-12-16 ("yes, hold both until the filing changes"; D-049): research that ran on this filing and found
    # nothing holds the lead instead of leaving it waiting; it re-enters when the filing changes (verify_queue fingerprint)
    if GE.get("no_address") == "pass_flagged":
        # Ryan, 2026-12-16 ("a"): a lead with no address can never get a loan or parcel check; as on the Allocation board
        # (Ryan, 2026-12-07), the loan gate passes with a NO ADDRESS flag and the parcel-owner gate is n/a; the rep confirms the site
        if out["not_financed"][0] == "flag" and "no address" in str(out["not_financed"][1]).lower():
            out["not_financed"] = ("pass", "NO ADDRESS: no loan check possible (flagged; the rep confirms the site)")
        if out["theirs"][0] == "flag" and ("no address" in str(out["theirs"][1]).lower() or "no street address" in str(out["theirs"][1]).lower()):
            out["theirs"] = ("pass", "n/a: no address, no parcel to read (flagged; the rep confirms the site)")
    HR = GE.get("hold_when_researched") or []
    if "builder" in HR and ctx.get("builder_researched") and out["homebuilder"][0] == "flag" \
            and str(out["homebuilder"][1]).startswith("builder not confirmed"):
        out["homebuilder"] = ("held", "builder not confirmed (research done; returns when the filing changes)")
    if "lot_count" in HR and ctx.get("lots_researched") and out["project"][0] == "flag" and "lot count" in str(out["project"][1]):
        out["project"] = ("held", "lot count not on record (search done; returns when the filing changes)")
    if GE.get("lots_source_only") and out["project"][0] == "flag" and "lot count" in str(out["project"][1]):
        # Ryan, 2026-12-16 (relayed by the Lead Verify Triage thread): "the Signal Explorer is where all the data lives - if
        # lot count is not in there, assume we don't have access to that data": no portal search; held until the filing changes
        out["project"] = ("held", "lot count not on record (Signal Explorer; returns when the filing changes)")
    held = [k for k in PRE if out[k][0] == "held"]
    allpass = all(out[k][0] == "pass" for k in PRE if not (k == "theirs" and not ctx.get("theirs_holds")))
    c = ctx.get("contact") or ""
    out["contact_on_file"] = ("pass", {"phone": "a phone on file", "email": "a deliverable email on file", "hubspot": "a HubSpot contact"}[c]) \
        if c in ("phone", "email", "hubspot") else ("flag", "every email flagged" if c == "bad" else "none on file (HubSpot checked first)")
    # Ryan, 2026-12-16: "run the paid lookup only all other tests have passed, but we are missing contact Info. This happens
    # In the Signal Radar, and Is the last step before It can be released to the Allocation Pool": the lookup comes after
    # your click, only when every gate passes and no contact is on file (rules gate_engine.steps: paid_lookup after approval)
    lookup_ok = allpass and not held
    flags = ", ".join(k for k in PRE if out[k][0] == "flag")
    if held:
        out["paid_lookup"] = ("n/a", "held at " + held[0])
    elif out["contact_on_file"][0] == "pass":
        out["paid_lookup"] = ("n/a", "contact already on file")
    elif ctx.get("tried"):
        out["paid_lookup"] = ("flag" if ctx["tried"] != "found" else "pass", "lookup done: " + ctx["tried"])
    elif not lookup_ok:
        out["paid_lookup"] = ("n/a", "waits until every gate passes: " + flags)
    elif not ctx.get("approved"):
        out["paid_lookup"] = ("n/a", "after your approval: every gate passes, none on file")
    else:
        out["paid_lookup"] = ("wait", "eligible: approved, every gate passes, none on file")
    reach = out["contact_on_file"][0] == "pass" or out["paid_lookup"][0] == "pass" or lookup_ok
    # the main trunk, 2026-12-15: no approved lead waits for a web lookup. A lead is offered for approval only once its web
    # check has run (pass, or checked and inconclusive); one never looked up waits on the web check first
    web_unrun = w == "wait" and not str(wwhy).startswith("checked")
    # Ryan, 2026-12-16 (D-040 pilot, "Lots required for Ready"): the release's buy box needs 5+ lots on record, so a lead with
    # no lot count waits for it instead of being offered for approval (rules gate_engine.ready_requires)
    lots_unrun = "lot_count" in GE.get("ready_requires", []) and out["project"][0] == "flag" and "lot count" in str(out["project"][1])
    # Ryan, 2026-12-16 ("require builder confirmed to reach Ready"): a builder not yet confirmed (gate 2 a flag, web check
    # already run) waits for Claude's research instead of being offered for approval; a hard "not" stays held
    builder_unconf = "builder_confirmed" in GE.get("ready_requires", []) and out["homebuilder"][0] == "flag" and not web_unrun \
        and str(out["homebuilder"][1]).startswith("builder not confirmed") and reach
    if ctx.get("approved") and lots_unrun:
        # Ryan, 2026-12-16 (Habitech, Envision): "then they should be filtered out and not passed through to the allocation
        # pool". An approved lead with no lot count is held at project, as the release's buy box holds it (D-043)
        out["project"] = ("held", "lot count not on record (buy box 5+): approved, not loaded")
    if ctx.get("approved"):
        out["approval"] = ("pass", "approved")
    elif held:
        out["approval"] = ("n/a", "held at " + held[0])
    else:
        out["approval"] = ("n/a", "web check first") if web_unrun else ("n/a", "builder confirmed first") if builder_unconf else \
            ("n/a", "lot count first") if lots_unrun else \
            (("wait", "ready for your approval") if reach else ("n/a", "not reachable yet"))
    hm = ctx.get("hubspot_missing")
    if not ctx.get("approved"):
        out["hubspot"] = ("n/a", "runs after approval")
    elif out["project"][0] == "held":
        out["hubspot"] = ("n/a", "held at project")
    elif out["paid_lookup"][0] == "wait":
        out["hubspot"] = ("n/a", "after the contact lookup")
    elif hm:
        out["hubspot"] = ("flag", "Needs HubSpot: " + ", ".join(hm))
    else:
        out["hubspot"] = ("pass", "company, contact and Lead read back")
    out["owner_set"] = ("pass", "owner set") if ctx.get("owner_set") else ("n/a", "on allocation")
    # the HubSpot API's one write (Ryan, 2026-12-15): the rep's own Loop sequence, once the owner is set and sequences are on
    out["enrolled"] = ("pass", "in the rep's Loop sequence") if ctx.get("enrolled") else \
        ("n/a", "after the owner is set" if not ctx.get("owner_set") else "waits for sequences to be switched on")
    nxt = next(((k, out[k]) for k in ORDER if out[k][0] in ("held",)), None) or \
        next(((k, out[k]) for k in ORDER if out[k][0] == "wait"), None) or \
        next(((k, out[k]) for k in ORDER[ORDER.index("hubspot"):] if out[k][0] == "flag"), None)
    if not nxt and not ctx.get("approved") and out["approval"][1] == "web check first":
        return out, "waiting on web check"
    if not nxt and not ctx.get("approved") and out["approval"][1] == "builder confirmed first":
        return out, "waiting on builder"
    if not nxt and not ctx.get("approved") and out["approval"][1] == "lot count first":
        return out, "waiting on lot count"
    step = ("held: " + nxt[0]) if nxt and nxt[1][0] == "held" else \
        ({"paid_lookup": "paid lookup", "approval": "your approval"}.get(nxt[0], nxt[0]) if nxt and nxt[1][0] == "wait" else
         ("Needs HubSpot" if nxt else ("Pool" if ctx.get("approved") else "waiting on " + (", ".join(k for k in PRE if out[k][0] == "flag" and not (k == "theirs" and not ctx.get("theirs_holds"))) or "contact"))))
    return out, step


def sig(out):
    return " ".join(f"{k}{SYM.get(out[k][0], '?')}" for k in ORDER)


def old_view(lead, unlock_ids, loaded=None):
    """What today's code does with the lead: suggested for approval, queued for a paid lookup, in the Pool."""
    return {"suggest": (lead.get("was") or {}).get("suggest") == "Approve", "lookup": lead["id"] in unlock_ids,
            "pool": ((loaded or {}).get(lead["id"]) or {}).get("where") == "Allocation"}


def diff(lead, out, step, old):
    """Disagreements between the engine and today's code, each with the engine's reason."""
    new = {"suggest": out["approval"][1] == "ready for your approval" or out["approval"][0] == "pass",
           "lookup": out["paid_lookup"][0] == "wait", "pool": step == "Pool"}
    rows = []
    for k in ("suggest", "lookup", "pool"):
        if new[k] != old[k]:
            why = out["paid_lookup"][1] if k == "lookup" else (step if not new[k] else "passes every gate before approval")
            r = {"id": lead["id"], "builder": lead.get("builder", ""), "project": lead.get("project", ""), "what": k,
                 "today": "yes" if old[k] else "no", "engine": "yes" if new[k] else "no", "engine_reason": why,
                 "gate": next((g for g in ORDER if g in why), {"suggest": "approval", "lookup": "paid_lookup", "pool": "hubspot"}[k])}
            r["explained"] = "yes" if explained(r) else "no"
            rows.append(r)
    return rows


def explained(r):
    """A diff the D-038 design intends (rules gate_engine.expected_diffs): counted, never blocking the cutover."""
    t = f'{r["what"]}: today {r["today"]} -> engine {r["engine"]} {r["engine_reason"]}'
    return any(x in t for x in GE.get("expected_diffs", []))


def streak(paths=None):
    """{gate: consecutive days, newest first, with 0 unexplained diffs} over every runs/*/gates-diff.csv; and the gates
    whose streak reached cutover_days ("ready to switch": the next chunk, on Ryan's yes)."""
    import glob
    ps = sorted(paths if paths is not None else glob.glob(os.path.join(ROOT, "runs", "*", "gates-diff.csv")), reverse=True)
    out = {}
    for g in ORDER:
        n = 0
        for p in ps:
            bad = [r for r in csv.DictReader(open(p, encoding="utf-8")) if r.get("explained") != "yes" and r.get("gate", r.get("what")) == g]
            if bad or "explained" not in (open(p, encoding="utf-8").readline()):
                break
            n += 1
        out[g] = n
    return out, [g for g, n in out.items() if n >= GE["cutover_days"]]


def run(date, write=True):
    import facts as F, leads as LD, unlock_queue as UQ, verify_rule as VR
    L = json.load(open(os.path.join(ROOT, "runs", date, "leads.json"), encoding="utf-8"))["leads"]
    up = os.path.join(ROOT, "runs", date, "unlock-queue.csv")
    unlock_ids = {r["id"] for r in csv.DictReader(open(up, encoding="utf-8"))} if os.path.exists(up) else set()
    T = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "runs", date, "lead-triage.json"), encoding="utf-8"))["rows"]}
    EX, TRIED, APR = LD.elementix_contacts(date), F.lookups(date), UQ.approvals(date)
    lp = os.path.join(ROOT, "runs", date, "radar-loaded.json")   # the release run's D-035 read-back, per approved lead
    RL = {r["id"]: r for r in json.load(open(lp, encoding="utf-8"))["rows"]} if os.path.exists(lp) else {}
    HSM = {i: (r.get("hubspot") or {}).get("missing") for i, r in RL.items() if r.get("hubspot") is not None}
    import verify_queue as VQ
    FS = {f["id"]: f for f in csv.DictReader(open(VQ.STORE, encoding="utf-8"))} if os.path.exists(VQ.STORE) else {}
    rh, res, diffs = rules_hash(), [], []
    for x in L:
        if x.get("stage") == "Worked":
            continue   # attached to a worked builder: not a lead through the gates
        r = T.get(x["id"], {})
        wg = F.web_gate(x.get("builder", ""), r.get("hubspot_id") or None, date)
        ctx = {"contact": LD.contact_of(r, EX.get(x["id"]), date) if r else "", "web": (wg[0], wg[1]),
               "tried": (TRIED.get(x["id"]) or {}).get("status", ""), "approved": x["id"] in APR,
               "hubspot_missing": (HSM.get(x["id"], ["not read back yet"]) if x["id"] in APR else None),
               "owner_set": False, "theirs_holds": VR.AC["fail_holds"]}
        f_ = FS.get(x["id"]) or {}
        same = bool(r) and f_.get("fingerprint") == VQ.fingerprint(r)   # the research ran on this filing as it stands
        ctx["builder_researched"] = same and bool((f_.get("builder_role") or "").strip())
        ctx["lots_researched"] = same and bool((f_.get("lots_checked_on") or "").strip())
        out, step = evaluate(x, ctx)
        res.append({"id": x["id"], "builder": x.get("builder", ""), "project": x.get("project", ""), "step": step, "sig": sig(out),
                    "evidence": {k: v[1] for k, v in out.items() if v[0] in ("held", "flag")},
                    "gates": {k: {"result": v[0], "why": v[1]} for k, v in out.items()}})
        diffs += diff(x, out, step, old_view(x, unlock_ids, RL))
    summary = {"date": date, "rules_hash": rh, "mode": GE["mode"], "leads": len(res), "steps": dict(collections.Counter(r["step"] for r in res).most_common()),
               "by_gate": {k: dict(collections.Counter(r["gates"][k]["result"] for r in res)) for k in ORDER},
               "diffs": dict(collections.Counter(d["what"] + ": today " + d["today"] + " -> engine " + d["engine"] for d in diffs)),
               "unexplained": sum(d["explained"] == "no" for d in diffs)}
    if write:
        d = os.path.join(ROOT, "runs", date)
        json.dump({**summary, "rows": res}, open(os.path.join(d, "gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        for name, rows, cols in (("gates-diff.csv", diffs, ["id", "builder", "project", "what", "gate", "today", "engine", "engine_reason", "explained"]),):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=cols)
                w.writeheader(); w.writerows(rows)
    return summary, diffs


def self_test():
    P = lambda **k: {"id": "a", "gates": {g: {"result": "pass", "why": "ok"} for g in PRE}, **k}
    C = lambda **k: {"contact": "", "web": ("pass", "site"), "tried": "", "approved": False, "hubspot_missing": None, "theirs_holds": False, **k}
    o, s = evaluate(P(), C())
    assert o["paid_lookup"][0] == "n/a" and s == "your approval", "Ryan 2026-12-16: no contact, every gate passes = Ready; no lookup before the click"
    o, s = evaluate(P(), C(approved=True, hubspot_missing=["contact"]))
    assert o["paid_lookup"][0] == "wait" and s == "paid lookup" and o["hubspot"][0] == "n/a", "after the click: the lookup is the last step before release"
    fl = P(); fl["gates"]["not_financed"] = {"result": "unknown", "why": "loan check not run"}
    o, s = evaluate(fl, C(approved=True, hubspot_missing=["contact"]))
    assert o["paid_lookup"][0] == "n/a", "a gate not passed: never bought, even after the click"
    o, s = evaluate(P(), C(contact="hubspot"))
    assert o["paid_lookup"][0] == "n/a" and s == "your approval", "HubSpot checked first: no lookup bought"
    o, s = evaluate(P(), C(web=("hold", "no site")))
    assert o["homebuilder"][0] == "held" and s == "held: homebuilder" and o["paid_lookup"][0] == "n/a", "W & W: checked, no site"
    o, s = evaluate(P(), C(web=("wait", "no lookup yet")))
    assert o["homebuilder"][0] == "flag" and o["paid_lookup"][0] == "n/a", "web not checked: a flag, and no paid lookup yet"
    lots = P(); lots["gates"]["project"] = {"result": "unknown", "why": "lot count not on record"}
    o, s = evaluate(lots, C(contact="phone"))
    assert (o["project"][0], s) == (("held", "held: project") if GE.get("lots_source_only") else
                                    ("flag", "waiting on lot count" if "lot_count" in GE.get("ready_requires", []) else "your approval")), \
        "Gracepoint: lots unknown is a flag; since 2026-12-16 it waits for the lot count before approval"
    if "lot_count" in GE.get("ready_requires", []):
        o, s_ = evaluate(lots, C(contact="phone", approved=True, hubspot_missing=["Lead"]))
        assert o["project"][0] == "held" and s_ == "held: project" and o["hubspot"][0] == "n/a", "Habitech: approved, no lots = held, not Needs HubSpot"
    if "builder_confirmed" in GE.get("ready_requires", []):
        bu = P(); bu["gates"]["homebuilder"] = {"result": "unknown", "why": "builder not confirmed: land company only"}
        assert evaluate(bu, C(contact="phone"))[1] == "waiting on builder", "Cotton Oaks: builder not confirmed waits, not Ready"
        assert evaluate(bu, C(contact="phone", web=("wait", "no lookup yet")))[1] == "waiting on web check", "web check comes first"
    if GE.get("hold_when_researched"):
        bu = P(); bu["gates"]["homebuilder"] = {"result": "unknown", "why": "builder not confirmed: land company only"}
        assert evaluate(bu, C(contact="phone", builder_researched=True))[1] == "held: homebuilder", "D-049: researched, nothing found = held"
        lo = P(); lo["gates"]["project"] = {"result": "unknown", "why": "lot count not on record"}
        assert evaluate(lo, C(contact="phone", lots_researched=True))[1] == "held: project", "D-049: lot search done = held"
        assert evaluate(lo, C(contact="phone"))[1] == ("held: project" if GE.get("lots_source_only") else "waiting on lot count"), \
            "no lot count in the Signal Explorer: held (lots_source_only), else waiting until searched"
    if GE.get("no_address") == "pass_flagged":
        na = P(); na["gates"]["not_financed"] = {"result": "unknown", "why": "loan check no address"}
        na["gates"]["theirs"] = {"result": "unknown", "why": "no exact parcel: no address on record"}
        o, s = evaluate(na, C(contact="phone"))
        assert o["not_financed"][0] == "pass" and o["theirs"][0] == "pass" and s == "your approval", "Keystone: no address passes, flagged"
    th = P(); th["gates"]["theirs"] = {"result": "fail", "why": "another builder"}
    assert evaluate(th, C())[0]["theirs"][0] == "flag" and evaluate(th, C(theirs_holds=True))[0]["theirs"][0] == "held"
    lf = P(); lf["gates"]["not_financed"] = {"result": "unknown", "why": "loan check not run"}
    assert evaluate(lf, C())[0]["not_financed"][0] == "flag", "an outage or a check not run is never a hold"
    o, s = evaluate(P(), C(contact="phone", approved=True, hubspot_missing=["contact"]))
    assert o["hubspot"][0] == "flag" and s == "Needs HubSpot"
    o, s = evaluate(P(), C(contact="phone", approved=True, hubspot_missing=[]))
    assert o["hubspot"][0] == "pass" and s == "Pool"
    assert evaluate(P(), C(tried="none_found"))[0]["paid_lookup"][0] == "flag", "never bought twice"
    assert evaluate(P(), C(contact="phone", approved=True, hubspot_missing=[], owner_set=True))[0]["enrolled"][0] == "n/a"
    assert ORDER[:5] == PRE and ORDER[-1] == "enrolled" and "approval" in ORDER, "order read from rules gate_engine"
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        H = "id,builder,project,what,gate,today,engine,engine_reason,explained\n"
        for day, body in (("2026-12-13", "a,B,P,pool,approval,yes,no,x,no\n"), ("2026-12-14", ""), ("2026-12-15", "b,B,P,lookup,paid_lookup,no,yes,y,yes\n")):
            os.makedirs(os.path.join(d, day)); open(os.path.join(d, day, "gates-diff.csv"), "w").write(H + body)
        st, ready = streak(sorted(__import__("glob").glob(os.path.join(d, "*", "gates-diff.csv"))))
        assert st["paid_lookup"] == 3 and st["approval"] == 2 and "paid_lookup" in ready and "approval" not in ready, st
    o, s = evaluate(P(), C(contact="phone", web=("wait", "no lookup yet")))
    assert o["approval"][1] == "web check first" and s == "waiting on web check", "never offered for approval before its web check"
    o, s = evaluate(P(), C(contact="phone", web=("wait", "checked: no website of its own confirmed")))
    assert s == "your approval", "a checked, inconclusive web lookup is a flag, not a wait"
    if "lot_count" in GE.get("ready_requires", []):
        nl = P(); nl["gates"]["project"] = {"result": "unknown", "why": "lot count not on record"}
        o, s = evaluate(nl, C(contact="phone"))
        assert s == ("held: project" if GE.get("lots_source_only") else "waiting on lot count") and o["approval"][0] == "n/a", \
            "no lot count: not offered for approval (D-040 pilot); held when the Signal Explorer is the only source"
    assert len(rules_hash()) == 12
    print("gates self-test: 19 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--streak", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.streak:
        st, ready = streak()
        for g, n in st.items():
            print(f"{g:16} {n} day(s) with 0 unexplained diffs" + ("  READY TO SWITCH (Ryan's yes)" if g in ready else ""))
        return 0
    s, d = run(a.date)
    print(json.dumps({k: v for k, v in s.items()}, indent=1))
    print(f"runs/{a.date}/gates.json, gates-diff.csv ({len(d)}, {sum(x['explained'] == 'no' for x in d)} unexplained)")


if __name__ == "__main__":
    main()
