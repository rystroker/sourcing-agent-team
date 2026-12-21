#!/usr/bin/env python3 -I
"""Which leads may get a paid Elementix contact unlock today (Ryan, 2026-12-09: "Buy contacts only leads that have their
loan check cleared (except for land deals currently that don't have an address - until keenan gives us APN etc, Then
Option B" = up to 25 a day). Rules: rules/prioritization.json placement.unlock_loan_results and
the daily cap has one home, .claude/guardrails.json capped.Elementix.per_day, enforced by scripts/tool_guard.py
(null since 2026-12-21 = no daily cap, Ryan "c"; every unlock is still written to data/elementix-unlocks.csv).

A lead is on the queue only when all of these hold:
  - Ryan approved it on the Signal Radar (placement.unlock_requires "approved"; Ryan, 2026-12-14: "the contact check
    should only be triggered once new leads are approved to go to the Allocation Pool"); oldest approval first;
  - it is a live lead (not held by our checks, not already worked);
  - no earlier lookup ended in a placement.unlock_terminal status (data/registry/contact-lookups.csv): never pay twice;
  - no phone or email on Keenan's tab, in HubSpot or from an earlier Elementix lookup;
  - its loan check result is one of placement.unlock_loan_results (CLEAR, or NO ADDRESS: a plan-stage lead with no
    address until Keenan adds the APN or lat/long).
Before any unlock, the free re-read still runs first (release.md 2b): get_contact_status, then get_contact_info.

    python3 -I scripts/unlock_queue.py --date 2026-12-10      writes runs/<date>/unlock-queue.csv, prints the count
    python3 -I scripts/unlock_queue.py --test
Stdlib only."""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402  one home: a contact already in HubSpot (facts.in_hubspot)
P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
PL = P["intake"]["placement"]
COLS = ["order", "id", "builder", "project", "metro", "window", "loan", "suggest", "why"]


def newest(pattern, date):
    c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern))) if p.split(os.sep)[-2] <= date]
    return c[-1] if c else None


def facts_loans():
    p = os.path.join(ROOT, "data", "verify", "facts.csv")
    return {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def found_contacts(date):
    ids = set()
    for p in glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv")):
        if p.split(os.sep)[-2] <= date:
            ids |= {r["id"] for r in csv.DictReader(open(p, encoding="utf-8")) if F.usable_contact(r)}
    return ids


def approvals(date):
    """{lead id: approved at}: Ryan's Radar approvals and the Verify rule's (load_approved.approved_calls, the one home)."""
    import load_approved as LA   # late: load_approved imports lead_triage, which this module need not load at import
    try:
        calls = LA.approved_calls(date)[0]
    except SystemExit:
        return {}
    return {i: c.get("at") or "" for i, c in calls.items() if c.get("decision") == "Approve"}


def queue(rows, facts, have, allowed, in_hs=lambda r: False, web=lambda r: "unknown", approved=None, tried=None, gate=lambda r: "pass"):
    out, approved, tried = [], approved or {}, tried or {}
    need_ok = PL.get("unlock_requires", "suggested") == "approved"
    for r in rows:
        if need_ok and r["id"] not in approved:
            continue
        if r.get("suggest") == "Hold" or r.get("placed") == "Allocation":
            continue
        if r.get("phone") or r.get("email") or r["id"] in have or in_hs(r):
            continue
        if (tried.get(r["id"]) or {}).get("status") in PL.get("unlock_terminal", []) + ["found"]:
            continue   # a finished lookup (found, or a dead end) is never bought again
        if gate(r) != "pass":   # Ryan, 2026-12-14: the web presence check comes before the loan check and any paid contact
            continue
        f = facts.get(r["id"], {})
        loan = r.get("loan") if r.get("loan") not in ("", "Not run", None) else (f.get("loan_result") or "Not run")
        if loan not in allowed:
            continue
        out.append({"id": r["id"], "builder": r.get("builder", ""), "project": r.get("project", ""), "metro": r.get("metro", ""),
                    "window": r.get("window", ""), "_order": int(r.get("order") or 9), "_web": F.web_last(web(r)), "_at": approved.get(r["id"], ""), "loan": loan, "suggest": r.get("suggest", ""),
                    "why": "no contact on record; loan " + loan + {"NO ADDRESS": " (no address: plan stage, waiting on Keenan's APN)",
                                                                   "NO DATA": " (Wake County: no mortgage records; last in line)"}.get(loan, "")})
    # the list's order is the priority (Ryan, 2026-12-09: "we would deprioritize no data"): CLEAR, NO ADDRESS, then NO DATA
    # web: a builder with no website (only freemail, no company domain) sorts last inside its loan and window group
    # (Ryan, 2026-12-10; rules intake.web_presence: a fact that lowers rank, never a gate)
    by = {"approved": lambda x: x["_at"], "loan": lambda x: allowed.index(x["loan"]), "window": lambda x: x["_order"], "web": lambda x: x["_web"], "builder": lambda x: x["builder"]}
    out.sort(key=lambda x: tuple(by[k](x) for k in PL.get("unlock_order", ["loan", "window", "builder"])))   # rules intake.placement
    for i, x in enumerate(out, 1):
        x.pop("_order", None); x.pop("_web", None); x.pop("_at", None)
        x["order"] = i
    return out


def self_test():
    rows = [{"id": "a", "suggest": "Verify", "loan": "CLEAR", "phone": False, "email": False},
            {"id": "b", "suggest": "Verify", "loan": "NO ADDRESS", "phone": False, "email": False},
            {"id": "c", "suggest": "Verify", "loan": "UNCLEAR", "phone": False, "email": False},
            {"id": "d", "suggest": "Hold", "loan": "CLEAR", "phone": False, "email": False},
            {"id": "e", "suggest": "Verify", "loan": "CLEAR", "phone": True, "email": False},
            {"id": "f", "suggest": "Verify", "loan": "Not run", "phone": False, "email": False},
            {"id": "g", "suggest": "Verify", "loan": "Not run", "phone": False, "email": False}]
    rows.append({"id": "h", "suggest": "Verify", "loan": "NO DATA", "phone": False, "email": False})
    same = {r["id"]: "2026-12-01T00:00:00Z" for r in rows}   # every lead approved at the same moment: the older order holds
    q = queue(rows, {"g": {"loan_result": "CLEAR"}}, set(), ["CLEAR", "NO ADDRESS", "NO DATA"], approved=same)
    got = [x["id"] for x in q]
    assert got == ["a", "g", "b", "h"], got
    two = [{"id": i, "builder": i, "suggest": "Verify", "loan": "CLEAR", "order": 1} for i in ("nw", "ok", "un")]
    q = queue(two, {}, set(), ["CLEAR"], web=lambda r: {"nw": "no", "ok": "yes"}.get(r["id"], "unknown"), approved={i: "x" for i in ("nw", "ok", "un")})
    assert [x["id"] for x in q] == ["ok", "un", "nw"] or "web" not in PL.get("unlock_order", []), [x["id"] for x in q]
    assert "_web" not in q[0] and "_at" not in q[0]
    # Ryan, 2026-12-14: only approved leads, oldest approval first; a finished lookup is never bought twice; the Verify
    # fact "has_contact" no longer keeps a lead off (the loader's definition, facts.usable_contact, is the only one)
    three = [{"id": i, "builder": i, "suggest": "Verify", "loan": "CLEAR", "order": 1} for i in ("new", "old", "nope", "done", "cap")]
    q = queue(three, {"old": {"has_contact": "yes"}}, set(), ["CLEAR"],
              approved={"new": "2026-12-14", "old": "2026-12-08", "done": "2026-12-01", "cap": "2026-12-09"},
              tried={"done": {"status": "none_found"}, "cap": {"status": "cap"}})
    if PL.get("unlock_requires") == "approved":
        assert [x["id"] for x in q] == ["old", "cap", "new"], [x["id"] for x in q]
    q = queue(three[:1], {}, set(), ["CLEAR"], approved={"new": "2026-12-14"}, gate=lambda r: "hold")
    assert not q, "a lead held by the web check got a paid contact"
    assert not F.usable_contact({"contact_1_emails": "x@y.test (risky)"}) and F.usable_contact({"contact_1_emails": "x@y.test"})
    assert F.usable_contact({"contact_2_phones": "555"}) and not F.usable_contact({})
    assert not F.usable_contact({"contact_1_phones": "555", "contact_1_emails": "x@y.test (risky)"})   # Ryan, 2026-12-09
    print("unlock_queue self-test: 3 passed (approved leads only, oldest approval first; no paid lookup twice; one contact definition)")
    return 0


def record(date):
    """Append each lead's lookup outcome from runs/<date>/lead-contacts-elementix.csv (git-ignored) to the tracked ledger
    data/registry/contact-lookups.csv: status and a short note only, never a phone, email or name. Idempotent per (id, date)."""
    src = os.path.join(ROOT, "runs", date, "lead-contacts-elementix.csv")
    if not os.path.exists(src):
        print(f"no runs/{date}/lead-contacts-elementix.csv: nothing to record"); return 0
    old = list(csv.DictReader(open(F.LOOKUPS, encoding="utf-8"))) if os.path.exists(F.LOOKUPS) else []
    new = []
    for r in csv.DictReader(open(src, encoding="utf-8")):
        st = (r.get("lookup_status") or "").strip()
        if F.usable_contact(r):
            st = "found"
        elif F.has_contact(r):
            st = "bad_email"   # only flagged emails: a re-buy of the same person cannot fix it
        elif st not in ("none_found", "no_entity", "no_officer", "cap"):
            st = "none_found"
        note = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d ().-]{6,}\d", "[removed]", (r.get("lookup_note") or "").strip())[:160]
        hp = any((r.get(f"contact_{n}_phones") or "").strip() for n in "12")
        he = any(F.email_ok(e) for n in "12" for e in (r.get(f"contact_{n}_emails") or "").split(";") if e.strip())
        oc = (r.get("on_file_check") or "").strip().lower()   # D-NEW-fullcontact: agrees / differs / not_found, a label only
        new.append({"id": r["id"], "builder": r.get("builder", ""), "date": date, "status": st, "note": note,
                    "has_phone": "yes" if hp else "no", "has_good_email": "yes" if he else "no",
                    "on_file_check": oc if oc in (P["intake"].get("contacts") or {}).get("on_file_check", []) else ""})
    # one row per (id, date): a re-record replaces today's row (2026-12-14 systems review: the ledger is the contact record)
    keep = [x for x in old if (x["id"], x["date"]) not in {(n["id"], n["date"]) for n in new}]
    with open(F.LOOKUPS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=F.LOOKUP_COLS, extrasaction="ignore"); w.writeheader()
        w.writerows({c: x.get(c, "") or "" for c in F.LOOKUP_COLS} for x in keep + new)
    c = {}
    for x in new:
        c[x["status"]] = c.get(x["status"], 0) + 1
    print(f"{len(new)} lookup outcomes recorded in data/registry/contact-lookups.csv: " + (", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "none new"))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    ap.add_argument("--record", action="store_true", help="after the lookups: write each outcome to data/registry/contact-lookups.csv")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.record:
        return record(a.date)
    # a view of runs/<date>/leads.json (scripts/leads.py, which calls queue() above: the rule's one home)
    lp = os.path.join(ROOT, "runs", a.date, "leads.json")
    if not os.path.exists(lp):
        print(f"no runs/{a.date}/leads.json: run scripts/leads.py --date {a.date} first"); return 1
    q = sorted((x["unlock_row"] for x in json.load(open(lp, encoding="utf-8"))["leads"] if x.get("unlock")), key=lambda r: r["order"])
    # Ryan, 2026-12-16: "run the paid lookup only all other tests have passed, but we are missing contact Info ... the last
    # step before It can be released to the Allocation Pool". With the gate engine live, only a lead it puts at step
    # "paid lookup" (approved, every gate passes, no contact on file) is bought
    GE = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["intake"].get("gate_engine", {})
    gp = os.path.join(ROOT, "runs", a.date, "gates.json")
    if GE.get("mode") == "live":
        if not os.path.exists(gp):
            print(f"no runs/{a.date}/gates.json: run scripts/gates.py --date {a.date} first (the engine decides lookups)"); return 1
        G = [g for g in json.load(open(gp, encoding="utf-8"))["rows"] if g.get("step") == "paid lookup"]
        ok = {g["id"] for g in G}
        q = [r for r in q if r["id"] in ok]
        # D-070: every origin the engine puts at "paid lookup" (Projects & land and ranked projects too, not only Radar leads)
        seen = {r["id"] for r in q}
        def _loan(g):   # the engine row's own loan result (was "CLEAR" for every row)
            w = (g["gates"].get("not_financed") or {}).get("why", "")
            m = re.match(r"(?:map area: )?(LOAN INTEL|UNCLEAR|NO ADDRESS)", w)
            return m.group(1) if m else "NO DATA" if "no mortgage records" in w else "CLEAR"

        def _why(g):    # D-NEW-fullcontact: a phone-only or email-only contact says what the lookup completes and checks
            pw = (g["gates"].get("paid_lookup") or {}).get("why", "")
            return pw.replace("eligible: ", "") if "completes the contact" in pw else \
                "no contact on record; every gate passes (" + (g["gates"].get("not_financed") or {}).get("why", "") + ")"
        q = [dict(r, why=_why(next(g for g in G if g["id"] == r["id"]))) if "completes the contact" in
             (next(g for g in G if g["id"] == r["id"])["gates"].get("paid_lookup") or {}).get("why", "") else r for r in q]
        q += [{"id": g["id"], "builder": g.get("builder", ""), "project": g.get("project", ""), "metro": g.get("metro", ""), "window": "",
               "loan": _loan(g), "suggest": "", "why": _why(g)}
              for g in G if g["id"] not in seen]
        q = [dict(r, order=n) for n, r in enumerate(q, 1)]
    d = os.path.join(ROOT, "runs", a.date)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "unlock-queue.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(q)
    n = json.load(open(os.path.join(ROOT, ".claude", "guardrails.json"), encoding="utf-8"))["capped"]["Elementix"]["per_day"]
    print(f"{len(q)} leads (every gate passed) may get a contact unlock (loan {' or '.join(PL['unlock_loan_results'])}, no contact anywhere); "
          f"{'no daily cap' if n is None else f'up to {n} unlocks today'}; runs/{a.date}/unlock-queue.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
