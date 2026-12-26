#!/usr/bin/env python3 -I
"""One file for every lead, every day (systems plan for leads, chunk 2; Ryan, 2026-12-10: "start chunk 2").

runs/<date>/leads.json holds each of Keenan's leads once, with:
  gates     the 6 gates (PLAN.md section 11), each pass / fail / unknown with its reason (scripts/verify_rule.gates)
  stage     one vocabulary, by who acts next: Worked · Not a fit · Checking · Ready · Pool · Needs contact
            (no "Waiting on Keenan": Ryan, 2026-12-15, "nothing should be waiting on Keenan"; Claude owns every fix)
  pattern   the one reason that puts it there (a blocking check, a rule code, a missing fact)
  owner     who acts next (Claude, Keenan, Ryan, a rep, nobody)
  unlock    its place in line for a paid contact lookup, or null (scripts/unlock_queue.queue, the one home of that rule)
  was       the older fields it maps from (suggest, verify, codes, placed, loan, checks), so nothing is lost in the move
The Radar, the Pool, the unlock queue and Keenan's fix list are views of this file. It reads only what the intake chain
already wrote (lead-triage.json, lead-attached.json, verify/verdicts.csv, data/verify/facts.csv, radar-loaded.json,
lead-contacts-elementix.csv, the HubSpot board pull, the parcel owner in data/verify/facts.csv) and decides nothing new: a
difference between this file and those views is a bug, and check_run "leads" reports it.

    python3 -I scripts/leads.py --date 2026-12-09       after load_approved.py, before unlock_queue.py
    python3 -I scripts/leads.py --test
Stdlib only."""
import argparse, collections, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
import verify_rule as VR  # noqa: E402  the engine: the 6 gates
import unlock_queue as UQ  # noqa: E402  the one home of the unlock rule

STAGES = ["Worked", "Not a fit", "Checking", "Ready", "Pool", "Needs contact"]
NON_BLOCKING = set(VR._P["intake"]["triage"]["non_blocking_checks"])


def newest(pattern, date):
    c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern))) if p.split(os.sep)[-2 - pattern.count("/")] <= date]   # runs/<d>/[sub/]file
    return c[-1] if c else None


def elementix_contacts(date):
    """{lead id: contact row} from every lead-contacts-elementix.csv on or before date (newest wins)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv"))):
        if p.split(os.sep)[-2] <= date:
            out.update({r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))})
    return out


def contact_of(r, ex, date):
    """phone / email / hubspot / bad / '' for one lead (the reachable gate's input)."""
    if r.get("phone"):
        return "phone"
    if r.get("email"):
        return "email"
    if F.in_hubspot(r, date):
        return "hubspot"
    if ex and F.has_contact(ex):
        if not F.usable_contact(ex):   # one definition (facts.usable_contact): all emails flagged = bad, even with a phone
            return "bad"
        return "phone" if any((ex.get(f"contact_{n}_phones") or "").strip() for n in "12") else "email"
    return ""


def contact_parts(r, ex, date):
    """(phone on file, email on file) for one lead, or None when nothing is on file or the parts are not known (a HubSpot
    contact read only as "has a contact"). D-099: exactly one of the two = the lookup completes it."""
    p = bool(r.get("phone")) or bool(ex and any((ex.get(f"contact_{n}_phones") or "").strip() for n in "12"))
    e = bool(r.get("email")) or bool(ex and any(F.email_ok(x) for n in "12" for x in (ex.get(f"contact_{n}_emails") or "").split(";") if x.strip()))
    if not (p or e) or (p != e and F.in_hubspot(r, date)):
        return None   # HubSpot may hold the other half: not known here, so no paid lookup on a guess
    return (p, e)


def stage_of(r, verdict, placed):
    """(stage, pattern, owner, next step) from the older fields; the mapping in PLAN.md (leads plan)."""
    blocking = [c for c in (r.get("checks") or []) if c not in NON_BLOCKING]
    codes = [c for c in (verdict.get("codes") or "").split(";") if c and c != "OK"]
    if placed.get("where") == "Allocation":
        return "Pool", "loan " + (placed.get("loan") or "CLEAR"), "REPS (allocation)", "dealt from the Pool to a Rough"
    if placed.get("where") == "Radar" and (placed.get("why") or "").startswith("Needs review: web presence"):
        return "Checking", "Needs review: web presence", "Ryan", "review the web lookup: release it anyway, or Not a fit"
    if placed.get("where") == "Radar" and (placed.get("why") or "").startswith("web presence not checked"):
        return "Checking", "web presence not checked yet", "Claude", "web lookup on the next release run, then the loan check"
    if placed.get("where") == "Needs email":   # Ryan, 2026-12-14: phone only; the rep is told, HubSpot needs an email
        return "Needs contact", "phone only: needs an email", "Ryan", "get a good email (a lead upload, Ron or the rep's first call)"
    if placed.get("where") == "Needs contact":
        bad = "bad contact" in (placed.get("why") or "")
        return "Needs contact", "bad contact info" if bad else "no contact found", "Claude", "contact lookup or analysis"
    s = r.get("suggest")
    if s == "Hold":
        return "Not a fit", (blocking[0] if blocking else "rule: " + ";".join(codes)), "nobody", "watch for a new filing"
    if s == "Approve":
        return "Ready", "rule passes", "Claude (load)", "loads to the Pool on the next load"
    fixes = verdict.get("fixes") or ""
    if verdict.get("rule") == "Clear path":
        return "Checking", codes[0] if codes else "fix", "Claude", fixes
    return "Checking", "no facts yet", "Claude", "gather facts (morning run)"


def build(date):
    tp = newest("lead-triage.json", date)
    if not tp:
        raise SystemExit(f"no lead-triage.json on or before {date}")
    T = json.load(open(tp, encoding="utf-8"))
    rows = T["rows"]
    ap = os.path.join(os.path.dirname(tp), "lead-attached.json")
    attached = json.load(open(ap, encoding="utf-8"))["rows"] if os.path.exists(ap) else []
    vp = newest("verify/verdicts.csv", date)
    V = {v["id"]: v for v in csv.DictReader(open(vp, encoding="utf-8"))} if vp else {}
    FA = UQ.facts_loans()
    lp = newest("radar-loaded.json", date)
    PLC = {x["id"]: x for x in json.load(open(lp, encoding="utf-8"))["rows"]} if lp else {}
    EX = elementix_contacts(date)
    import datetime as dt
    day = dt.date.fromisoformat(date)
    web = {}   # the website fact per lead (facts.web_presence; Ryan 2026-12-10): yes / no / unknown + source kind, never the domain
    for r in rows + attached:
        web[r["id"]] = F.web_presence(r.get("builder", ""), r.get("hubspot_id") or None, date)
    TRIED = F.lookups(date)   # Ryan, 2026-12-14 audit: each paid lookup's outcome, so a lead is never bought twice
    APR = UQ.approvals(date)
    # Ryan, 2026-12-14: no paid contact before the web check passes. The loader decided it (facts.web_gate, one home) and
    # wrote it on radar-loaded.json as "web"; a lead the loader has not seen yet waits too when its approval is gated.
    gate = lambda r: (PLC.get(r["id"]) or {}).get("web") or ("wait" if F.web_gated(APR.get(r["id"])) else "pass")
    uq = {x["id"]: x for x in UQ.queue(rows, FA, UQ.found_contacts(date), UQ.PL["unlock_loan_results"], lambda r: F.in_hubspot(r, date),
                                         web=lambda r: web[r["id"]][0], approved=APR, tried=TRIED, gate=gate)}
    out = []
    for r in rows:
        f, v, pl = FA.get(r["id"], {}), V.get(r["id"], {}), PLC.get(r["id"], {})
        st, pat, own, nxt = stage_of(r, v, pl)
        if st == "Needs contact":
            # Ryan, 2026-12-14 audit: Needs contact always names what happened and who acts next
            t_ = TRIED.get(r["id"]) or {}
            if t_.get("status") in UQ.PL.get("unlock_terminal", []):
                pat = {"none_found": "lookup found no phone or email", "no_entity": "lookup found no matching entity",
                       "no_officer": "lookup found no officer", "bad_email": "lookup found only a flagged email"}[t_["status"]] + f" ({t_['date']})"
                own, nxt = "Ryan", "Elementix found none (only Elementix supplies contacts for raw leads; Ryan, 2026-12-15): mark Not a fit or hold"
            elif r["id"] in uq:
                own, nxt = "Claude", "contact lookup on the next Release run (or the morning run)"
        g = VR.gates(r, f, day, contact_of(r, EX.get(r["id"]), date), VR.tie_inputs(r, f, date))
        _shadow = set() if VR.AC["fail_holds"] else {"theirs"}
        _failed = [k for k in VR.GATES if g[k][0] == "fail" and k not in _shadow]
        if st in ("Pool", "Ready") and _failed:
            # Ryan, 2026-12-10: the Pool holds only leads that pass every gate. One approved earlier that now fails a gate
            # waits in Checking, named, instead of being dealt (Heaven Dream: timely; SHAIL: theirs)
            st, pat, own, nxt = "Checking", "approved, now fails: " + ", ".join(_failed), "Ryan", "re-check the gate before release: " + "; ".join(g[k][1] for k in _failed)
        out.append({"id": r["id"], "builder": r.get("builder", ""), "builder_id": r.get("builder_id", ""), "project": r.get("project", ""),
                    "county": r.get("county", ""), "metro": r.get("metro", ""), "window": r.get("window", ""), "order": r.get("order"),
                    "date": r.get("date", ""), "lots": r.get("lots", ""), "stage": st, "pattern": pat, "owner": own, "next": nxt,
                    "gates": {k: {"result": g[k][0], "why": g[k][1]} for k in VR.GATES},
                    "web_presence": {"value": web[r["id"]][0], "source": web[r["id"]][1]},
                    "unlock": uq[r["id"]]["order"] if r["id"] in uq else None,
                    "unlock_row": {k: uq[r["id"]][k] for k in UQ.COLS} if r["id"] in uq else None,
                    "was": {"suggest": r.get("suggest"), "verify": r.get("verify", ""), "codes": r.get("verify_codes", ""),
                            "fixes": r.get("verify_fixes", ""), "placed": r.get("placed", ""), "loan": r.get("loan", ""),
                            "checks": r.get("checks") or []}})
    for a in attached:
        out.append({"id": a["id"], "builder": a.get("builder", ""), "builder_id": a.get("builder_id", ""), "project": a.get("project", ""),
                    "county": a.get("county", ""), "metro": a.get("metro", ""), "window": a.get("window", ""), "order": a.get("order"),
                    "date": a.get("date", ""), "lots": a.get("lots", ""), "stage": "Worked", "pattern": a.get("why", ""),
                    "owner": {"rough": "the rep", "call sheet": "the rep", "owner cleanup": "Ron"}.get(a.get("where"), "nobody"),
                    "next": "joins the builder's record (" + a.get("where", "") + ")", "gates": {},
                    "web_presence": {"value": web[a["id"]][0], "source": web[a["id"]][1]}, "unlock": None, "unlock_row": None,
                    "was": {"attached": a.get("where", ""), "why": a.get("why", "")}})
    meta = {"date": date, "snap": T.get("snap"), "source": os.path.relpath(tp, ROOT),
            "stages": dict(collections.Counter(x["stage"] for x in out)),
            "web_presence": {v: sum(1 for x in out if x["web_presence"]["value"] == v) for v in F.WEB_KINDS}, "leads": out}
    meta["stages"] = {s: meta["stages"].get(s, 0) for s in STAGES}
    d = os.path.join(ROOT, "runs", date)
    os.makedirs(d, exist_ok=True)
    json.dump(meta, open(os.path.join(d, "leads.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return meta


def views_agree(date, run=None):
    """Findings where an older view disagrees with leads.json (check_run "leads"); run: the run folder (default runs/<date>)."""
    run = run or os.path.join(ROOT, "runs", date)
    p = os.path.join(run, "leads.json")
    if not os.path.exists(p):
        return []
    L = {x["id"]: x for x in json.load(open(p, encoding="utf-8"))["leads"]}
    bad = []
    tp = os.path.join(run, "lead-triage.json")
    if os.path.exists(tp):
        for r in json.load(open(tp, encoding="utf-8"))["rows"]:
            x = L.get(r["id"])
            if not x:
                bad.append(f"{r['id']} {r.get('builder', '')}: on the triage list, not in leads.json")
            elif x["was"].get("suggest") != r.get("suggest"):
                bad.append(f"{r['id']} {r.get('builder', '')}: triage says {r.get('suggest')}, leads.json says {x['was'].get('suggest')}")
    up = os.path.join(run, "unlock-queue.csv")
    if os.path.exists(up):
        q = [r["id"] for r in csv.DictReader(open(up, encoding="utf-8"))]
        want = [i for i, _ in sorted(((x["id"], x["unlock"]) for x in L.values() if x["unlock"]), key=lambda t: t[1])]
        # The queue also carries the gate engine's project rows (pl:, cl:; D-070), which leads.json never holds, and with the
        # engine live it keeps only the leads at step "paid lookup". So: every LEAD on the queue must be flagged for a
        # lookup in leads.json, in the same order (2026-12-21: a queue of project rows alone failed this check).
        # With the engine live it also adds leads it puts at "paid lookup" that leads.json did not flag (a flagged pass at
        # the homebuilder gate, a phone-only contact). So: the leads both name must be in the same order.
        ql = [i for i in q if i in set(want)]
        if ql != [i for i in want if i in set(ql)]:
            bad.append(f"unlock-queue.csv ({len(ql)} leads) is in a different order from leads.json ({len(want)})")
    shadow = set() if VR.AC["fail_holds"] else {"theirs"}   # gate 3 shows but holds nothing until Ryan turns it on
    for x in L.values():
        failed = [k for k, g in x["gates"].items() if g["result"] == "fail" and k not in shadow]
        if x["stage"] in ("Pool", "Ready") and failed:
            bad.append(f"{x['id']} {x['builder']}: {x['stage']} with a failed gate (" + ", ".join(failed) + ")")
    return bad


def self_test():
    r = {"id": "a", "suggest": "Hold", "checks": ["3 lots, under 5", "no contact on record"]}
    assert stage_of(r, {}, {})[:2] == ("Not a fit", "3 lots, under 5")
    assert stage_of({"suggest": "Verify"}, {"rule": "Clear path", "codes": "BUILDER_UNCONFIRMED", "fixes": "Confirm the builder builds homes (Claude)"}, {})[:3] == ("Checking", "BUILDER_UNCONFIRMED", "Claude")
    assert stage_of({"suggest": "Verify"}, {"rule": "Clear path", "codes": "LOTS_UNKNOWN", "fixes": "Read the lot count (Claude)"}, {})[0] == "Checking"
    assert stage_of({"suggest": "Verify"}, {}, {})[1] == "no facts yet"
    assert stage_of({"suggest": "Approve"}, {}, {"where": "Allocation", "loan": "CLEAR"})[0] == "Pool"
    assert stage_of({"suggest": "Approve"}, {}, {"where": "Needs contact", "why": "bad contact info"})[1] == "bad contact info"
    assert contact_of({"phone": True}, None, "2026-12-09") == "phone"
    assert contact_of({}, {"contact_1_emails": "a@b.test (risky)"}, "1900-01-01") == "bad"
    assert contact_of({}, {"contact_1_emails": "a@b.test (deliverable)"}, "1900-01-01") == "email"
    assert F.web_presence("Nonexistent Builder Zzq", None, "1900-01-01") == ("unknown", "no data")
    print("leads self-test: 10 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    m = build(a.date)
    print(f"leads.json: {len(m['leads'])} leads · " + " · ".join(f"{s} {n}" for s, n in m["stages"].items())
          + " · website " + ", ".join(f"{k} {n}" for k, n in m["web_presence"].items()) + f"; runs/{a.date}/leads.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
