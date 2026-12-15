#!/usr/bin/env python3 -I
"""The gate engine, in SHADOW (D-038; Ryan, 2026-12-15: "all of these gates need to live in one place - and it should be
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
    runs/<d>/gate-events-shadow.csv the ledger "qualified" events the engine would write (rule_version = rules hash);
                                    not appended to data/events/funnel.csv while in shadow

    python3 -I scripts/gates.py --date 2026-12-15
    python3 -I scripts/gates.py --test
Stdlib only."""
import argparse, collections, csv, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

PRE = ["timely", "homebuilder", "project", "not_financed", "theirs"]          # gates 1-5, free
ORDER = PRE + ["contact_on_file", "paid_lookup", "approval", "hubspot", "owner_set", "enrolled"]
SYM = {"pass": "+", "flag": "?", "held": "x", "n/a": "-", "wait": "."}


def rules_hash():
    """The version stamp on every event (Systems Engineer fix 2): the intake rules and the team file."""
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return hashlib.sha256(json.dumps(P["intake"], sort_keys=True).encode()).hexdigest()[:12]


def _map(result, shadow=False):
    """verify_rule's pass / unknown / fail -> pass / flag / held. A gate in shadow never holds."""
    return {"pass": "pass", "unknown": "flag", "fail": "flag" if shadow else "held"}.get(result, "flag")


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
    held = [k for k in PRE if out[k][0] == "held"]
    allpass = all(out[k][0] == "pass" for k in PRE if not (k == "theirs" and not ctx.get("theirs_holds")))
    c = ctx.get("contact") or ""
    out["contact_on_file"] = ("pass", {"phone": "a phone on file", "email": "a deliverable email on file", "hubspot": "a HubSpot contact"}[c]) \
        if c in ("phone", "email", "hubspot") else ("flag", "every email flagged" if c == "bad" else "none on file (HubSpot checked first)")
    if held:
        out["paid_lookup"] = ("n/a", "held at " + held[0])
    elif out["contact_on_file"][0] == "pass":
        out["paid_lookup"] = ("n/a", "contact already on file")
    elif ctx.get("tried"):
        out["paid_lookup"] = ("flag" if ctx["tried"] != "found" else "pass", "lookup done: " + ctx["tried"])
    elif allpass:
        out["paid_lookup"] = ("wait", "eligible: gates 1-5 pass, none on file")
    else:
        out["paid_lookup"] = ("n/a", "waits until gates 1-5 pass: " + ", ".join(k for k in PRE if out[k][0] == "flag"))
    reach = out["contact_on_file"][0] == "pass" or out["paid_lookup"][0] == "pass"
    if ctx.get("approved"):
        out["approval"] = ("pass", "approved")
    elif held:
        out["approval"] = ("n/a", "held at " + held[0])
    else:
        out["approval"] = ("wait", "ready for your approval") if reach else ("n/a", "not reachable yet")
    hm = ctx.get("hubspot_missing")
    if not ctx.get("approved"):
        out["hubspot"] = ("n/a", "runs after approval")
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
            rows.append({"id": lead["id"], "builder": lead.get("builder", ""), "project": lead.get("project", ""), "what": k,
                         "today": "yes" if old[k] else "no", "engine": "yes" if new[k] else "no", "engine_reason": why})
    return rows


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
    rh, res, diffs, events = rules_hash(), [], [], []
    for x in L:
        if x.get("stage") == "Worked":
            continue   # attached to a worked builder: not a lead through the gates
        r = T.get(x["id"], {})
        wg = F.web_gate(x.get("builder", ""), r.get("hubspot_id") or None, date)
        ctx = {"contact": LD.contact_of(r, EX.get(x["id"]), date) if r else "", "web": (wg[0], wg[1]),
               "tried": (TRIED.get(x["id"]) or {}).get("status", ""), "approved": x["id"] in APR,
               "hubspot_missing": (HSM.get(x["id"], ["not read back yet"]) if x["id"] in APR else None),
               "owner_set": False, "theirs_holds": VR.AC["fail_holds"]}
        out, step = evaluate(x, ctx)
        res.append({"id": x["id"], "builder": x.get("builder", ""), "project": x.get("project", ""), "step": step,
                    "gates": {k: {"result": v[0], "why": v[1]} for k, v in out.items()}})
        diffs += diff(x, out, step, old_view(x, unlock_ids, RL))
        pid = f"{x['builder_id']}|{x['id']}" if x.get("builder_id") else x["id"]
        events.append({"ts": date, "builder_id": x.get("builder_id", ""), "project_id": pid, "stage": "qualified", "outcome": step,
                       "reason": sig(out), "actor": "gates.py (shadow)", "rule_version": rh, "source_ref": f"runs/{date}/leads.json",
                       "event_id": f"qualified:{x['id']}:{date}", "builder": x.get("builder", ""), "project": x.get("project", ""),
                       "detail": json.dumps({"evidence": {k: v[1] for k, v in out.items() if v[0] in ("held", "flag")}})})
    summary = {"date": date, "rules_hash": rh, "leads": len(res), "steps": dict(collections.Counter(r["step"] for r in res).most_common()),
               "by_gate": {k: dict(collections.Counter(r["gates"][k]["result"] for r in res)) for k in ORDER},
               "diffs": dict(collections.Counter(d["what"] + ": today " + d["today"] + " -> engine " + d["engine"] for d in diffs))}
    if write:
        d = os.path.join(ROOT, "runs", date)
        json.dump({**summary, "rows": res}, open(os.path.join(d, "gates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        for name, rows, cols in (("gates-diff.csv", diffs, ["id", "builder", "project", "what", "today", "engine", "engine_reason"]),
                                 ("gate-events-shadow.csv", events, list(events[0]) if events else ["ts"])):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=cols)
                w.writeheader(); w.writerows(rows)
    return summary, diffs


def self_test():
    P = lambda **k: {"id": "a", "gates": {g: {"result": "pass", "why": "ok"} for g in PRE}, **k}
    C = lambda **k: {"contact": "", "web": ("pass", "site"), "tried": "", "approved": False, "hubspot_missing": None, "theirs_holds": False, **k}
    o, s = evaluate(P(), C())
    assert o["paid_lookup"][0] == "wait" and s == "paid lookup", (o, s)
    o, s = evaluate(P(), C(contact="hubspot"))
    assert o["paid_lookup"][0] == "n/a" and s == "your approval", "HubSpot checked first: no lookup bought"
    o, s = evaluate(P(), C(web=("hold", "no site")))
    assert o["homebuilder"][0] == "held" and s == "held: homebuilder" and o["paid_lookup"][0] == "n/a", "W & W: checked, no site"
    o, s = evaluate(P(), C(web=("wait", "no lookup yet")))
    assert o["homebuilder"][0] == "flag" and o["paid_lookup"][0] == "n/a", "web not checked: a flag, and no paid lookup yet"
    lots = P(); lots["gates"]["project"] = {"result": "unknown", "why": "lot count not on record"}
    o, s = evaluate(lots, C(contact="phone"))
    assert o["project"][0] == "flag" and s == "your approval", "Gracepoint: lots unknown is a flag, still suggestable"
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
    assert len(rules_hash()) == 12
    print("gates self-test: 14 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    s, d = run(a.date)
    print(json.dumps({k: v for k, v in s.items()}, indent=1))
    print(f"runs/{a.date}/gates.json, gates-diff.csv ({len(d)}), gate-events-shadow.csv")


if __name__ == "__main__":
    main()
