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
    The ledger: scripts/funnel.py qualified() reads gates.json and writes each project's engine result (step, signature,
    evidence, as_of = built_at, rule_version = rules hash) on its "qualified" event, whenever it changes. No side file.
    D-067: every view reads the gate result back from the ledger (scripts/ledger_view.py), so run funnel.py --sync right
    after this script and before pool.py and the pages.
    python3 -I scripts/gates.py --streak   per gate, days in a row with 0 unexplained diffs; ready at cutover_days

    python3 -I scripts/gates.py --date 2026-12-15
    python3 -I scripts/gates.py --test
Stdlib only."""
import argparse, collections, csv, glob, hashlib, json, os, re, sys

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


def named(v):
    """A filing field that names someone: not blank, not "Unknown / likely / possible / (..)", not a placeholder."""
    v = re.sub(r"^plat pdf:\s*", "", (v or "").strip(), flags=re.I)
    return bool(v) and not re.match(r"^(\(|unknown|none|n/?a\b|likely|possible|owner name)", v, re.I)


def evaluate(lead, ctx):
    """One lead -> {gate: (result, why)} in ORDER, and its next step. Pure: everything comes in lead and ctx.
    lead: a leads.json row. ctx: contact (phone/email/hubspot/bad/''), web ('pass'/'hold'/'wait', why), tried (a finished
    paid lookup's status or ''), approved (bool), hubspot_missing (list or None when not approved), owner_set (bool),
    theirs_holds (bool: rules address_check.fail_holds)."""
    g, out = lead.get("gates") or {}, {}
    for k in PRE:
        r, why = (g.get(k) or {}).get("result", "unknown"), (g.get(k) or {}).get("why", "not checked")
        out[k] = (_map(r, shadow=(k == "theirs" and not ctx.get("theirs_holds"))), why)
    # Ryan, 2026-12-16 ("a"; expert panel 7 of 7): gate 0, a company or person is named on the filing (builder, builder
    # entity, lot-deed buyer or plat owner); otherwise held until a lot deed records the buyer
    if "entity_named" in out:
        nm = next((v for v in [lead.get("builder", "")] + list(ctx.get("entity_names") or []) if named(v)), "")
        out["entity_named"] = ("pass", "named: " + nm) if nm else ("held", "no company named (returns when a lot deed records the buyer)")
    # Ryan, 2026-12-17 ("we need to add an address gate to the gate engine", "hold leads with no location on record"; "A"):
    # gate 2. A street address passes; lat/long only passes, labeled; neither is held until Keenan adds one (D-058)
    if "address" in out:
        kind, txt = ctx["location"] if ctx.get("location") else ("street", "location not checked")
        out["address"] = ("pass", txt) if kind == "street" else ("pass", "coordinates only: " + txt) if kind == "coords" else \
            ("pass", "no house number: confirm the site with the builder (" + txt + ")") if kind == "nohouse" else \
            ("held", "no location on record (no street address or lat/long; returns when a lead upload carries one)")
        if out["address"][0] == "held" and ctx.get("rep_site_known"):
            # Ryan, 2026-12-17 ("pass rep-confirmed projects"): the rep's Quick check confirmed the project and its stage
            # and financing is not lined up: the rep knows the site
            out["address"] = ("pass", "site known to the rep (" + ctx["rep_site_known"] + "); no location on record")
        if out["address"][0] == "pass" and ctx.get("address_flags"):
            out["address"] = ("pass", out["address"][1] + " · FLAG " + "; ".join(ctx["address_flags"]))
    # D-063 (Ryan, 2026-12-17, "stop the deed search, use lat/long for loan and parcel checks"; "A"): a row located only by
    # coordinates, or whose address is not at the site, takes the Loan and Parcel results read on a map area around its
    # lat/long (verify_queue AREA_COLS) in place of D-051's flagged "no address" pass
    ar = ctx.get("area")
    if ar and "address" in out and out["address"][0] == "pass" and \
            (out["address"][1].startswith("coordinates only") or "address not at site" in out["address"][1]):
        lr = (ar.get("loan") or "").upper()
        out["not_financed"] = ("held", "map area: open construction loans cover the lots") if lr == "LOAN IN PLACE" else \
            ("pass", f"map area: loan check {lr}") if lr in ("CLEAR", "NO DATA") else ("flag", f"map area: loan check {lr.lower() or 'not run'}")
        if ar.get("theirs"):
            t_r, t_w = ar["theirs"]
            out["theirs"] = (_map(t_r, shadow=not ctx.get("theirs_holds")), "map area: " + t_w)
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
    # CLAUDE.md Loan screen: "Lot, land, A&D, tract loans and bank lines rank with a 'loan intel' flag", and LOAN INTEL is
    # one of the Priority Projects passes (Ryan, 2026-12-07, "A: 3 groups"): a pass, flagged, like NO ADDRESS. UNCLEAR stays a flag
    if out["not_financed"][0] == "flag" and re.search(r"loan check loan intel", str(out["not_financed"][1]), re.I):
        out["not_financed"] = ("pass", ("map area: " if str(out["not_financed"][1]).startswith("map area") else "")
                               + "LOAN INTEL: lot/land/bank-line loan found, no construction loan on the site (flagged)")
    # Ryan, 2026-12-17 ("B": "Let it reach Ready with an 'UNCLEAR' flag, and the rep asks about financing on the call";
    # D-072): a loan on or near the site whose type is unreadable passes, flagged
    if out["not_financed"][0] == "flag" and re.search(r"loan check (unclear|unsure)", str(out["not_financed"][1]), re.I):
        out["not_financed"] = ("pass", ("map area: " if str(out["not_financed"][1]).startswith("map area") else "")
                               + "UNCLEAR: a loan on or near the site, type unreadable (flagged; the rep asks about financing on the call)")
    # CLAUDE.md cost lever 2 (Ryan's rule, ryan-principles): "only 'loan screen not run' holds a row". A flag never stops
    # "ready for your approval", so a loan screen or loan check that never ran is held here instead, for every origin; it
    # returns when the morning screen runs. NO ADDRESS (D-051) and Wake "no mortgage data" have other reasons and still pass.
    if out["not_financed"][0] == "flag" and re.match(r"loan (screen|check) not run", str(out["not_financed"][1]), re.I):
        out["not_financed"] = ("held", "loan screen not run (held until screened; returns when the morning screen runs)")
    HR = GE.get("hold_when_researched") or []
    if "builder" in HR and ctx.get("builder_researched") and out["homebuilder"][0] == "flag" \
            and str(out["homebuilder"][1]).startswith("builder not confirmed"):
        out["homebuilder"] = ("held", "builder not confirmed (research done; returns when the filing changes)")
    if "lot_count" in HR and ctx.get("lots_researched") and out["project"][0] == "flag" and "lot count" in str(out["project"][1]):
        out["project"] = ("held", "lot count not on record (search done; returns when the filing changes)")
    # Short-term flagged pass (Ryan, 2026-12-21: "a short term solution that passes through more leads but with a flag to
    # the reps what's missing"; scope "A": only leads with some record evidence). A lead stopped here for lack of proof
    # (rules intake.builder_evidence.flagged_pass.reasons), never one with evidence against, passes, flagged, when county
    # records or research show building activity (ctx builder_evidence, from scripts/builder_signals.py).
    FP = (_P["intake"].get("builder_evidence") or {}).get("flagged_pass") or {}
    if FP.get("on") and ctx.get("builder_evidence") and out["homebuilder"][0] in ("held", "flag") \
            and any(str(out["homebuilder"][1]).startswith(x) for x in FP.get("reasons", [])):
        miss = "no website found" if "no website" in str(out["homebuilder"][1]) else "builder not confirmed"
        out["homebuilder"] = ("pass", f"FLAG {miss}: confirm they build homes · " + ctx["builder_evidence"])
    if GE.get("lots_source_only") and out["project"][0] == "flag" and "lot count" in str(out["project"][1]):
        # Ryan, 2026-12-16 (relayed by the Lead Verify Triage thread): "the Signal Explorer is where all the data lives - if
        # lot count is not in there, assume we don't have access to that data": no portal search; held until the filing changes
        out["project"] = ("held", "lot count not on record (Signal Explorer; returns when the filing changes)")
    held = [k for k in PRE if out[k][0] == "held"]
    allpass = all(out[k][0] == "pass" for k in PRE if not (k == "theirs" and not ctx.get("theirs_holds")))
    c, tried = ctx.get("contact") or "", ctx.get("tried") or ""
    # a contact the paid lookup found is a contact on file (CLAUDE.md: the lookup fills the missing contact)
    # Ryan, 2026-12-25 ("get the 21 short leads into the pool"; 2026-12-14: "just make sure the rep knows its only a phone #"):
    # a paid lookup that found a named person and a phone but no good email is a contact, flagged PHONE ONLY
    # (rules intake.placement.phone_only_ok); the rep asks for the email on the call
    phone_only = bool(_P["intake"]["placement"].get("phone_only_ok")) and tried == "bad_email" and bool(ctx.get("lookup_has_phone"))
    by_lookup = c not in ("phone", "email", "hubspot") and (tried == "found" or phone_only)
    out["contact_on_file"] = ("pass", {"phone": "a phone on file", "email": "a deliverable email on file", "hubspot": "a HubSpot contact"}[c]) \
        if c in ("phone", "email", "hubspot") else \
        ("pass", "PHONE ONLY: the paid lookup found a person and a phone, no good email" if phone_only else "found by the paid lookup (Elementix)") if by_lookup else \
        ("flag", "every email flagged" if c == "bad" else "none on file (HubSpot checked first)")
    # CLAUDE.md: "Still no contact -> the Signal Radar 'Needs contact' group, not Allocation": a lookup that ran and found
    # nothing never makes the lead reachable
    no_contact = out["contact_on_file"][0] != "pass" and bool(tried) and tried != "found" and not phone_only
    # Ryan, 2026-12-16: "run the paid lookup only all other tests have passed, but we are missing contact Info. This happens
    # In the Signal Radar, and Is the last step before It can be released to the Allocation Pool": the lookup comes after
    # your click, only when every gate passes and no contact is on file (rules gate_engine.steps: paid_lookup after approval)
    # reachable through the lookup only while it has not run yet, and only for a loan result the lookup may buy for
    # (rules intake.placement.unlock_loan_results; Ryan, 2026-12-09). From 2026-12-21 (Ryan: "yes") the list holds LOAN INTEL
    # and UNCLEAR too: they pass the loan gate, flagged, and without a contact they could never reach approval
    lk = re.match(r"(?:map area: )?(LOAN INTEL|UNCLEAR):", str(out["not_financed"][1]))
    # D-107 (Ryan, 2026-12-23: "yes, approve alone launches the chain", paid contact "for anything missed"): a lead the
    # sales manager approved by hand is not sent back to wait on a flag; without this an approved lead with a flag and no
    # contact could never be looked up and never be read back (Keystone, Plattner: "not read back" for 28 runs)
    lookup_ok = (allpass or (bool(ctx.get("approved")) and ctx.get("approved_by") != "rule")) and not held and not tried and \
        (not lk or lk.group(1) in _P["intake"]["placement"].get("unlock_loan_results", []))
    flags = ", ".join(k for k in PRE if out[k][0] == "flag")
    parts = ctx.get("contact_parts")
    # never for a lead already through its HubSpot gate (in the Pool or with a rep): it is not pulled back for a lookup
    released = bool(ctx.get("approved")) and ctx.get("hubspot_missing") is not None and not ctx.get("hubspot_missing")
    partial = bool((_P["intake"].get("contacts") or {}).get("complete_partial")) and out["contact_on_file"][0] == "pass" \
        and not by_lookup and bool(parts) and parts[0] != parts[1] and not released
    if held:
        out["paid_lookup"] = ("n/a", "held at " + held[0])
    elif by_lookup:
        out["paid_lookup"] = ("pass", "lookup done: phone only" if phone_only else "lookup done: found")
    elif partial and lookup_ok:
        # D-099 (Ryan, 2026-12-21: "A - and use that same lookup to validate the email or phone we have on file")
        out["paid_lookup"] = ("wait", f"eligible: completes the contact (no {'email' if parts[0] else 'phone'} on file) and checks the "
                                      f"{'phone' if parts[0] else 'email'} on file")
    elif out["contact_on_file"][0] == "pass":
        out["paid_lookup"] = ("n/a", "contact already on file")
    elif tried:
        out["paid_lookup"] = ("flag", "lookup done: " + tried)
    elif not lookup_ok:
        out["paid_lookup"] = ("n/a", "waits until every gate passes: " + flags)
    elif not ctx.get("approved") and _P["intake"]["placement"].get("unlock_requires") == "approved":
        out["paid_lookup"] = ("n/a", "after your approval: every gate passes, none on file")
    else:
        # D-070 (Ryan, 2026-12-17: "a contact lookup comes after all other checks have been implemented, no after Sale
        # Manager approval"): eligible once every gate passes and nothing is on file, before the approval click
        out["paid_lookup"] = ("wait", "eligible: every gate passes, none on file")
    reach = out["contact_on_file"][0] == "pass" or lookup_ok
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
    elif no_contact:
        out["approval"] = ("n/a", "needs contact: the paid lookup found none (" + tried + ")")
    else:
        out["approval"] = ("n/a", "web check first") if web_unrun else ("n/a", "builder confirmed first") if builder_unconf else \
            ("n/a", "lot count first") if lots_unrun else \
            (("wait", "ready for your approval") if reach else ("n/a", "not reachable yet"))
    hm = ctx.get("hubspot_missing")
    if not ctx.get("approved") and no_contact and not held:
        # the exact missing fact (Ryan, 2026-12-23: "be specific about the particular information that might be needed"):
        # the lookup ran; "runs after approval" read as a check still owed (trunk, 2026-12-24)
        out["hubspot"] = ("n/a", {"bad_email": "needs a deliverable email: the contact lookup ran and found a phone but no good email (the county record or a lead upload)",
                                  "no_officer": "needs a contact: the contact lookup ran and found no officer on record (the county record or a lead upload)"}
                          .get(tried, f"needs a contact: the contact lookup ran and found none ({tried}) (the county record or a lead upload)"))
    elif not ctx.get("approved"):
        out["hubspot"] = ("n/a", "runs after approval")
    elif out["project"][0] == "held":
        out["hubspot"] = ("n/a", "held at project")
    elif out["paid_lookup"][0] == "wait":
        out["hubspot"] = ("n/a", "after the contact lookup")
    elif no_contact and not held:
        out["hubspot"] = ("n/a", "needs contact first")
    elif hm == ["not read back yet"] and ctx.get("loader_where") in ("Needs email", "Needs contact") and out["paid_lookup"][0] != "wait":
        # one engine (Ryan, 2026-12-24, "A"): the release ran and stopped the lead for a missing fact; that is the state
        out["hubspot"] = ("n/a", "phone only: a deliverable email is needed before HubSpot can hold the contact (the county record or a lead upload)"
                          if ctx["loader_where"] == "Needs email" else "no phone or email found: a contact is needed first (the county record or a lead upload)")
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
    if no_contact and not (nxt and nxt[1][0] == "held"):
        return out, "Needs contact"
    if not nxt and ctx.get("approved") and out["hubspot"][0] == "n/a" and ctx.get("loader_where") in ("Needs email", "Needs contact"):
        return out, "Needs contact"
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


# ---- One door (Ryan, 2026-12-16: "way too much iteration ... older, past project decisions are affecting the new gate
# process"; plan "one door", agreed by the System Engineer and the GTM Strategist; Ryan: ranked projects are approved
# "Radar, like all leads"). Ranked / next-up projects from the call list get engine rows too, keyed "cl:<site_code>|<builder>".

def _int(x):
    try:
        return int(float(str(x).replace(",", "").strip()))
    except (TypeError, ValueError):
        return None


def contact_sources(date):
    """(board pull by builder key, board pull by company id, phones.csv on record, Keenan's leads tab) for contact_any."""
    import facts as F
    d = os.path.join(ROOT, "runs", date)
    p = os.path.join(d, "launch", "board-hubspot.json")
    b = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    by_name, by_id = {}, {}
    for k, v in b.items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        ok = any((c.get("phone") or c.get("email")) for c in (v.get("contacts") or []))
        by_name[F.bkey(k)] = by_name.get(F.bkey(k), False) or ok
        cid = str(v.get("hubspot_company_id") or v.get("company_id") or "")
        if cid:
            by_id[cid] = by_id.get(cid, False) or ok
    # contacts this team wrote count at once (trunk, 2026-12-25: Intact Construction read "Needs HubSpot: contact" right after
    # its contact was created, because only the board pull was read): facts.hubspot_contacts, the one home, reads the write
    # ledger too, so a lead reaches the Pool in the same run that creates its records
    try:
        ids_, keys_ = F.hubspot_contacts(date)
        for i in ids_:
            by_id[i] = True
        for k in keys_:
            by_name[k] = True
    except (OSError, ValueError, KeyError):
        pass
    return by_name, by_id, F.contacts_on_record(os.path.join(d, "phones.csv")), F.lead_contacts()


def contact_any(builder, company_id, src):
    """'hubspot' when a phone or email is on record anywhere we read (the live HubSpot board pull, the call list's
    phones.csv, Keenan's leads tab), else ''. One definition, used by the engine for ranked projects (pick_gates retired)."""
    import facts as F
    by_name, by_id, on, leads = src
    ok = by_id.get(str(company_id or "")) or by_name.get(F.bkey(builder)) or F.reachable(company_id, on) \
        or any(leads.get(F.bkey(builder), (False, False)))
    return "hubspot" if ok else ""


_PARTS = {}


def part_sources(date):
    """(board pull by builder key, by company id): {key: [phone on any contact, email on any contact]} from the live HubSpot
    board pull. D-099 (Ryan, 2026-12-21): a contact with a phone but no email (or the reverse) gets the lookup."""
    if date in _PARTS:
        return _PARTS[date]
    import facts as F
    p = os.path.join(ROOT, "runs", date, "launch", "board-hubspot.json")
    b = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    by_name, by_id = {}, {}
    for k, v in b.items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        cs = v.get("contacts") or []
        pe = [any(c.get("phone") for c in cs), any(c.get("email") for c in cs)]
        cid = str(v.get("hubspot_company_id") or v.get("company_id") or "")
        for d_, key in ((by_name, F.bkey(k)), (by_id, cid)):
            if key:
                o = d_.setdefault(key, [False, False])
                o[0], o[1] = o[0] or pe[0], o[1] or pe[1]
    _PARTS[date] = (by_name, by_id)
    return _PARTS[date]


def contact_parts(builder, company_id, src, date):
    """(phone on file, email on file) over every source contact_any reads, or None when nothing is on file."""
    import facts as F
    _, _, on, leads = src
    pn, pi_ = part_sources(date)
    xs = [pi_.get(str(company_id or "")), pn.get(F.bkey(builder)), on.get(str(company_id or "")), leads.get(F.bkey(builder))]
    xs = [x for x in xs if x]
    return (any(x[0] for x in xs), any(x[1] for x in xs)) if xs and any(x[0] or x[1] for x in xs) else None


def location(address, lat, lon):
    """("street" | "coords" | "none", text): a street address the parcel lookup can match (verify_rule.usable_address),
    else lat/long from the Signal Explorer, else none (D-058)."""
    import verify_rule as VR
    a = (address or "").strip()
    if VR.usable_address(a):
        return "street", a
    # Ryan, 2026-12-17 ("no house number would not stop a lead from moving through, it should be flagged to the rep
    # however"; "A"): a street with no house number ("Mason Rd (no house number)", "near 221 Bishop Blvd") passes, flagged
    if a and re.search(r"[a-z]{3}", a, re.I) and not re.match(r"^\s*(no (street )?address|no house number\s*$|unknown|none|n/?a\b)", a, re.I):
        return "nohouse", a
    try:
        la, lo = float(lat), float(lon)
        if la and lo:
            return "coords", f"{la:.5f}, {lo:.5f}"
    except (TypeError, ValueError):
        pass
    return "none", a or "no address or lat/long"


_LOC = {}


def site_locations(date):
    """{lead id or "sc:<site_code>" or "sc:<site_code>|<builder>": (address, lat, lon)} from the newest consolidated sheet
    and the run's candidates.csv (the call list's addresses and coordinates)."""
    if date in _LOC:
        return _LOC[date]
    out = {}
    cp = sorted(p for p in glob.glob(os.path.join(ROOT, "data", "sheet-*", "consolidated.csv")) if p.split(os.sep)[-2][6:] <= date)
    if cp:
        for c in csv.DictReader(open(cp[-1], encoding="utf-8")):
            v = (c.get("address", ""), c.get("lat", ""), c.get("lon", ""))
            if c.get("lead_id"):
                out[c["lead_id"]] = v
            if c.get("site_code"):
                out.setdefault("sc:" + c["site_code"], v)
    cd = os.path.join(ROOT, "runs", date, "candidates.csv")
    if os.path.exists(cd):
        for c in csv.DictReader(open(cd, encoding="utf-8")):
            if c.get("site_code"):
                out["sc:" + c["site_code"] + "|" + c.get("builder", "")] = (c.get("address", ""), c.get("lat", ""), c.get("lon", ""))
    _LOC[date] = out
    return out


def address_flags(site_lat, site_lon, county, f):
    """D-059 (Ryan, 2026-12-17, "A: Yes, flag both"): flags only, never a hold. f = the lead's Verify facts row (parcel pull).
    'address not at site' when the matched parcel sits over max_m from the Signal Explorer lat/long; 'wrong county' when the
    parcel's county is not the lead's. Blank when the parcel was not read or carries no coordinates."""
    import math
    out = []
    try:
        pa, po, la, lo = float(f.get("parcel_lat")), float(f.get("parcel_lon")), float(site_lat), float(site_lon)
        r = math.radians
        d = 2 * 6371000 * math.asin(math.sqrt(math.sin(r(la - pa) / 2) ** 2 + math.cos(r(pa)) * math.cos(r(la)) * math.sin(r(lo - po) / 2) ** 2))
        if d > GE.get("address_validation", {}).get("max_m", 300):
            out.append(f"address not at site: the parcel is {d / 1000:.1f} km from the site's lat/long (loan and parcel use the map area)")
    except (TypeError, ValueError):
        pass
    pc, lc = norm_county(f.get("parcel_county")), norm_county(county)
    if pc and lc and pc != lc:
        out.append(f"wrong county: parcel in {f.get('parcel_county')}, lead in {county}")
    return out


def norm_county(c):
    return re.sub(r"\s+county$", "", str(c or "").strip().lower().split("|")[0]).strip()


def best_location(*vals):
    """The best of several (address, lat, lon) sources: a street address first, then coordinates."""
    ks = [location(*v) for v in vals if v]
    return next((k for k in ks if k[0] == "street"), None) or next((k for k in ks if k[0] == "nohouse"), None) or \
        next((k for k in ks if k[0] == "coords"), None) or (ks[0] if ks else ("none", "no address or lat/long"))


_RC = {}


def rep_confirmed(date):
    """The rep's Quick checks (runs/<d>/launch/engage-checks.json) that confirm a project's site for the Address gate
    (rules intake.gate_engine.rep_confirmed_site): project Right, stage Right or fixed to a stage before building, and
    financing not one of financing_not."""
    if date in _RC:
        return _RC[date]
    pj = os.path.join(ROOT, "runs", date, "launch", "engage-checks.json")
    docs = [d.get("data", d) for d in (json.load(open(pj, encoding="utf-8")).get("docs", []) if os.path.exists(pj) else [])]
    _RC[date] = [x for x in docs if confirms(x)]
    return _RC[date]


def confirms(x):
    """A Quick check that confirms the site: rules intake.gate_engine.rep_confirmed_site."""
    import gate_feedback as GF
    RC = GE.get("rep_confirmed_site") or {}
    return bool(RC) and (x.get("kind") or "check") == "check" and x.get("project_ok") in RC.get("project_ok", []) \
        and x.get("stage_ok") in RC.get("stage_ok", []) and GF.label(x)[0] == "timely" and (x.get("financing") or "") not in RC.get("financing_not", [])


def rep_site_known(date, builder, project, company_id=""):
    """'<rep>, Quick check <date>' when a confirming Quick check matches this builder and project, else ''."""
    import gate_feedback as GF
    probe = {"builder": builder, "project": project, "company_id": company_id or ""}
    for x in rep_confirmed(date):
        if GF.match(x, [probe]):
            return f"{str(x.get('rep', '')).title()}, Quick check {str(x.get('at', ''))[:10]}"
    return ""


def ranked_rows(date):
    """Every call-list row that is not a Radar lead (NL- codes are leads already; SE): ranked, next up, stale filing,
    unverified stage. The engine's timely gate decides; nothing reaches a rep around it."""
    p = os.path.join(ROOT, "runs", date, "call-list.csv")
    if not os.path.exists(p):
        return []
    return [r for r in csv.DictReader(open(p, encoding="utf-8"))
            if not (r.get("site_code") or "").startswith("NL-") and r.get("builder")]


RUN_DATE = {"d": ""}   # set by run(): the run date the ranked adapter dates "lots bought" against


def _today_of(r):
    import datetime as dt
    return dt.date.fromisoformat(RUN_DATE["d"] or dt.date.today().isoformat())


def ranked_lead(r):
    """Adapter (SE): a call-list row -> a leads.json-shaped row with verify_rule results for the 5 free gates."""
    import facts as F
    lots = _int(r.get("lots")) or _int(str(r.get("units") or "").split(" ")[0])   # the project's own lots (lots_in_play is a share)
    win = (r.get("call_window") or "").strip()
    ls = (r.get("loan_screened") or "").strip()
    lb = F.lots_bought(r.get("site_code", ""), r["builder"], r.get("project", ""), _today_of(r)) if win == "not in a window" else None
    g = {"timely": ({"result": "pass", "why": F.lots_bought_why(lb), "group": "lots_bought_no_plat"} if lb else
                    {"result": "pass" if win == "in window" else "fail",
                    "why": f"call window: {win or 'not on record'}" + (" (infill: no filing in its window)" if win == "infill" else "")}),
         "homebuilder": ({"result": "fail", "why": "held name (not a builder, or not yet mapped)"} if F.is_held(r["builder"])
                         else {"result": "pass", "why": "on the master ranking (a mapped builder)"}),
         "project": project_gate(lots, r["builder"], r.get("project", "")),
         "not_financed": ({"result": "pass", "why": "loan screen: no site-tied loan"} if ls == "yes" else
                          {"result": "unknown", "why": "loan screen not run" if ls in ("", "no") else f"loan screen: {ls}"}),
         "theirs": {"result": "pass", "why": "registry not-theirs applied upstream"}}
    # The Data refresh does not rebuild the Call List (morning only), so a row screened after the morning build still reads
    # "not run" in call-list.csv. Read the day's loan screen record itself, as the Projects & land rows do (2026-12-21).
    if ls in ("", "no") and RUN_DATE["d"]:
        lg = pl_loan_gate(r, pl_loan_screens(RUN_DATE["d"]).get(f"{(r.get('site_code') or '').strip()}|{r['builder'].strip()}"))
        if lg:
            g["not_financed"] = lg
    timing = F.financing_need(*F.need_step(dict(r, entered_date_iso=r.get("entered_date_iso") or r.get("entered_stage_on", "")),
                                             _today_of(r), F.plat_dates()))   # F34: one timing, written by the gate
    return {"id": f"cl:{r.get('site_code', '')}|{r['builder']}", "builder": r["builder"], "project": r.get("project", ""),
            "gates": g, "origin": "ranked", "timing": timing, "site_code": r.get("site_code", ""), "metro": r.get("metro") or r.get("market", ""),
            "lots": lots, "stage": r.get("stage", ""), "company_hint": (r.get("hubspot_company_id") or "").strip(), "rank": r.get("rank", ""),
            "entity_names": entity_names_of(r)}


def ranked_results(date, APR, src=None, xs=None):
    """Engine rows for ranked projects. Approval is Ryan's Radar click on this id (same gate as any lead). HubSpot gate:
    a company, a contact and the project's Lead on record (the release makes the Lead; D-035)."""
    import facts as F, registry as REG
    src = src or contact_sources(date)
    import release_creates as RC
    LED, DONE = RC.ledger(), ("created", "verified", "linked", "owner_set")
    TRIED = F.lookups(date)   # D-070: a project row's paid lookup outcome (data/registry/contact-lookups.csv), as for Radar leads
    out = []
    for x in (xs if xs is not None else [ranked_lead(r) for r in ranked_rows(date)]):
        cid = REG.best_company(name=x["builder"], hubspot_id=x["company_hint"] or None) or x["company_hint"]
        wg = F.web_gate(x["builder"], cid or None, date)
        c = contact_any(x["builder"], cid, src)
        cparts = contact_parts(x["builder"], cid, src, date) if c else None
        # D-035: the company, a contact and the project's Lead (made by the release, hubspot_sync.loaded_projects)
        # a land row (no site code) has its Lead keyed by its engine id's land slug, as hubspot_sync.loaded_projects makes it
        # (2026-12-24: Garman Ponder, HAT Aero, Moody Stewart and the Everrange leads had Leads read back but showed "Needs HubSpot: Lead")
        sc_ = x["site_code"] or ("L-" + x["id"][len("pl:land:"):].split("|", 1)[0] if x["id"].startswith("pl:land:") else "")
        lk = f"AO-{REG.resolve(name=x['builder']) or ''}-{sc_}"
        miss = [m for m, ok in (("company", bool(cid)), ("contact", bool(c)), ("Lead", (LED.get(lk) or {}).get("status") in DONE)) if not ok]
        ctx = {"contact": c, "web": (wg[0], wg[1]), "tried": (TRIED.get(x["id"]) or {}).get("status", ""), "approved": x["id"] in APR,
               "lookup_has_phone": (TRIED.get(x["id"]) or {}).get("has_phone") == "yes",
               "hubspot_missing": miss if x["id"] in APR else None, "owner_set": False, "theirs_holds": False, "contact_parts": cparts,
               # Ryan, 2026-12-23 (Keenan's package item 6): the naming gate reads the same names as on a lead-tab lead
               "entity_names": list(x.get("entity_names") or [])}
        SL = site_locations(date)
        # audit 2026-12-21 (D-091): a row with no site code (land, Keenan's new tabs) has no "sc:" key, so its own address or
        # lat/long on the sheet row was never read and it was held "no location on record" (37 rows on 2026-12-21)
        ctx["location"] = best_location(SL.get("sc:" + x["site_code"] + "|" + x["builder"]), SL.get("sc:" + x["site_code"]) if x["site_code"] else None,
                                        x.get("own_location"))
        ctx["rep_site_known"] = rep_site_known(date, x["builder"], x["project"], cid)
        import builder_signals as BS
        ctx["builder_evidence"] = BS.evidence(F.bkey(x["builder"]), (held_findings().get(x["id"]) or {}).get("builder_role", ""))
        o, step = evaluate(x, ctx)
        out.append({"id": x["id"], "builder": x["builder"], "project": x["project"], "step": step, "sig": sig(o), "origin": x.get("origin", "ranked"),
                    "site_code": x["site_code"], "metro": x["metro"], "lots": x["lots"], "rank": x["rank"], "company_id": cid,
                    "approved_at": APR.get(x["id"], ""), **{k: x[k] for k in ("county", "type", "prioritizer", "timing") if k in x},
                    "evidence": {k: v[1] for k, v in o.items() if v[0] in ("held", "flag")},
                    "gates": {k: {"result": v[0], "why": v[1]} for k, v in o.items()}})
    return out


# ---- All 318 Projects & land rows (Ryan, 2026-12-16, "A", relayed by the Lead Verify Triage thread; his earlier words:
# "use all 318 Projects & land rows"). A Projects & land row not already on the call list (a cl: row or a Radar lead's NL- code)
# gets its own engine row "pl:<site_code>|<builder>" ("pl:land:<project>|<builder>" when the sheet has no site code).
# The prioritizer's verdict on it (runs/<d>/candidates.csv: candidate, or the drop reason) feeds the same free gates.

def sheet_rows(date):
    """Keenan's Projects & land rows from the newest sheet snapshot on or before date (data/sheet-<d>/consolidated.csv)."""
    ps = sorted(p for p in glob.glob(os.path.join(ROOT, "data", "sheet-*", "consolidated.csv"))
                if os.path.basename(os.path.dirname(p))[6:] <= date)
    if not ps:
        return []
    import facts as F
    rows = [r for r in csv.DictReader(open(ps[-1], encoding="utf-8")) if r.get("source_tab") == "Projects & land" and r.get("builder")]
    have = {((r.get("site_code") or "").strip() or "land:" + (r.get("project") or "").strip().lower(), F.bkey(r["builder"])) for r in rows}
    return rows + F.extra_project_rows(os.path.dirname(ps[-1]), have, keep_blank=True)   # Keenan's new tabs (facts.READ_TABS); no builder = held, with a row


def pl_id(r):
    site = (r.get("site_code") or "").strip()
    return f"pl:{site or 'land:' + re.sub(r'[^a-z0-9]+', '-', (r.get('project') or '').lower()).strip('-')}|{r['builder']}"


def pl_rows(date):
    """[(sheet row, candidates.csv row or None)] for every Projects & land row the call list does not already carry."""
    import facts as F
    on_list = {((r.get("site_code") or "").strip(), F.bkey(r.get("builder") or "")) for r in csv.DictReader(open(os.path.join(ROOT, "runs", date, "call-list.csv"), encoding="utf-8"))} \
        if os.path.exists(os.path.join(ROOT, "runs", date, "call-list.csv")) else set()
    cp = os.path.join(ROOT, "runs", date, "candidates.csv")
    C = {((c.get("site_code") or "").strip(), c["builder"].strip(), (c.get("project") or "").strip()): c
         for c in csv.DictReader(open(cp, encoding="utf-8"))} if os.path.exists(cp) else {}
    out = []
    for r in sheet_rows(date):
        site = (r.get("site_code") or "").strip()
        if site and (site, F.bkey(r["builder"])) in on_list:
            continue   # the call list carries it (cl:); a project is site_code + builder, so other builders on the site stay
        out.append((r, C.get((site, r["builder"].strip(), (r.get("project") or "").strip()))))
    return out


def recent_activity(r, today):
    """D-065: the newest dated activity on Keenan's row inside rules intake.gate_engine.timely_activity.days, as
    "lot purchase 2026-10-08", or "" (fields and window are rule parameters)."""
    import datetime as dt
    ta = GE.get("timely_activity") or {}
    names = {"latest_lot_purchase_on": "lot purchase", "site_latest_home_permit_on": "home permit", "latest_loan_on": "loan",
             "first_lot_deed_on": "lot deed", "site_first_home_permit_on": "home permit"}
    best = None
    for f in ta.get("fields") or []:
        m = re.match(r"(\d{4}-\d{2}-\d{2})", (r.get(f) or "").strip())
        if not m:
            continue
        d = dt.date.fromisoformat(m.group(1))
        if 0 <= (today - d).days <= int(ta.get("days") or 0) and (best is None or d > best[0]):
            best = (d, names.get(f, f))
    return f"{best[1]} {best[0].isoformat()}" if best else ""


def project_gate(lots, builder, project):
    """Gate 3 on a ranked row: 5+ lots on record pass; no count on record passes on an approved estimate, labeled "est."
    with its basis (Ryan, 2026-12-23, package item 5: rules gate_engine.lot_estimates); else not on record."""
    import facts as F
    if lots:
        return {"result": "pass", "why": f"{lots} lots"} if lots >= 5 else {"result": "fail", "why": f"{lots} lots (buy box 5+)"}
    est = F.lots_estimate(builder, project)
    if est:
        return ({"result": "pass", "why": F.lots_est_why(est), "lots_est": est[0]} if est[0] >= 5 else
                {"result": "fail", "why": f"est. {est[0]} lots (buy box 5+)"})
    return {"result": "unknown", "why": "lot count not on record"}


def entity_names_of(r):
    """The names that can name a project besides its builder column, as on the lead-tab path (Ryan, 2026-12-17: the
    builder entity, the lot-deed buyer, the plat owner). Ranked rows read them too (Ryan, 2026-12-23, package item 6)."""
    return [(r.get(k) or "").strip() for k in ("builder_entity", "land_deed_buyer", "plat_pdf_owner")]


def pl_lead(r, c, today=None, plat_on=None):
    """Adapter: a Projects & land row (+ its prioritizer verdict) -> a leads.json-shaped row with the 5 free gates."""
    import datetime as dt, facts as F
    today = today or dt.date.today()
    drop, det = ((c or {}).get("drop_reason") or "").strip(), ((c or {}).get("drop_detail") or "").strip()
    stage, typ = (r.get("stage") or "").strip(), (r.get("type") or "").strip()
    lots = _int((c or {}).get("lots_n")) if c else _int(r.get("lots"))
    po = plat_on
    if drop == "homes_mostly_permitted" or stage == "Building homes":
        timely = {"result": "fail", "why": "already building" + (f": {det}" if drop == "homes_mostly_permitted" and det else " (not prioritized)")}
    elif typ.startswith("Builder land"):
        timely = {"result": "fail", "why": "land, no plan or plat on record (not dealt until a land opener is approved)"}
    elif stage == "Stalled":
        timely = {"result": "fail", "why": "stalled on the county record" + (f" ({det})" if drop == "stage_not_a_fit" and det else "")}
    elif c is None:
        timely = {"result": "unknown", "why": "not in today's prioritizer output"}
    else:
        ta = GE.get("timely_activity") or {}
        sd = (r.get("plat_recorded_on") or "").strip()[:10]
        if ta.get("plat_date_from_sheet") and plat_on is not None and re.match(r"\d{4}-\d{2}-\d{2}$", sd):
            key = ((r.get("site_code") or "").strip(), (r.get("builder") or "").strip())
            if not re.match(r"\d{4}-\d{2}-\d{2}$", plat_on.get(key, "") or ""):
                po = {**plat_on, key: sd}   # D-065: the sheet's own plat date when the plat-date file has none
        g_, _k, v = F.window(c, today, po)
        timely = ({"result": "pass", "why": f"in window: {v}"} if g_ in F.IN_WINDOW else
                  {"result": "fail", "why": (f"infill: {v}" if g_ in F.INFILL else v) or "no call window"})
    lb = F.lots_bought(r.get("site_code", ""), r["builder"], r.get("project", ""), today, row=r) \
        if timely["result"] in ("fail", "unknown") and not timely["why"].startswith(("already building", "land,", "stalled")) else None
    if lb:
        timely = {"result": "pass", "why": F.lots_bought_why(lb), "group": "lots_bought_no_plat"}
    act = recent_activity(r, today)
    if timely["result"] == "fail" and act and not timely["why"].startswith(("already building", "land,")) \
            and not timely["why"].startswith("infill"):
        # D-065 (Ryan, 2026-12-17, "a"): a held project with a lot purchase, home permit or loan on the county record in the
        # last 12 months is active, not stalled, old or undated; it goes on to the loan screen
        timely = {"result": "pass", "why": f"active on the county record: {act} (was: {timely['why']})"}
    if drop in ("builder_unverified", "excluded"):
        hb = {"result": "fail", "why": det or drop.replace("_", " ")}
    elif F.is_held(r["builder"]):
        hb = {"result": "fail", "why": "held name (not a builder, or not yet mapped)"}
    else:
        hb = {"result": "pass", "why": "builder named on the county record"}
    proj = project_gate(lots, r["builder"], r.get("project", ""))
    g = {"timely": timely, "homebuilder": hb, "project": proj,
         "not_financed": {"result": "unknown", "why": "loan screen not run (it runs in the call window)"},
         "theirs": {"result": "pass", "why": "builder named on the county record"}}
    # F34 (Ryan, 2026-12-23: "go ahead and fix the timeline"): the gate writes the one timing every view reads
    timing = F.financing_need(*F.need_step(c, today, po)) if c else None
    if not timing and lb:   # passed on a lot purchase with no plat date: name it; no estimate without a filing date
        timing = {"label": "Lots bought", "date": lb[0].isoformat(), "need_on": "", "kind": "Construction",
                  "basis": f"{lb[1].capitalize()} {lb[0].isoformat()} on the county record; no plat date, so no financing estimate"}
    return {"id": pl_id(r), "builder": r["builder"], "project": r.get("project", ""), "gates": g, "origin": "projects & land", "timing": timing,
            "site_code": (r.get("site_code") or "").strip(), "metro": r.get("metro", ""), "county": r.get("county", ""),
            "lots": lots, "stage": stage, "type": typ, "company_hint": "", "rank": "",
            "own_location": (r.get("address", ""), r.get("lat", ""), r.get("lon", "")),   # the row's own location (no site code needed)
            "entity_names": entity_names_of(r),
            "prioritizer": (c or {}).get("status", "") + (f": {drop}" if drop else "")}


FINDINGS = os.path.join(ROOT, "data", "verify", "held-findings.csv")


def held_findings():
    """{project id: row} from data/verify/held-findings.csv: Elementix findings on held projects (Ryan, 2026-12-17: "run all
    350 Elementix ... searches now"). Company names, counts and dates only; never a person's name, phone or email."""
    return {r["id"]: r for r in csv.DictReader(open(FINDINGS, encoding="utf-8"))} if os.path.exists(FINDINGS) else {}


def overlay_findings(r, f):
    """Keenan's row with a newer dated lot purchase or first lot deed from Elementix filled in (the gate reads the newest
    dated activity; D-065). A finding never removes or backdates what Keenan's sheet holds."""
    if not f:
        return r
    out = dict(r)
    for k in ("latest_lot_purchase_on", "first_lot_deed_on"):
        v = (f.get(k) or "").strip()[:10]
        if re.match(r"\d{4}-\d{2}-\d{2}$", v) and v > ((out.get(k) or "").strip()[:10] if re.match(r"\d{4}", out.get(k) or "") else ""):
            out[k] = v
    return out


def pl_loan_screens(date):
    """{site_code|builder: decisions-loan.csv row} from runs/<date>/decisions-loan.csv (the loan screen's one record)."""
    p = os.path.join(ROOT, "runs", date, "decisions-loan.csv")
    return {(r.get("key") or "").strip(): r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def pl_loan_gate(r, ls):
    """The loan gate for a Projects & land row from its loan screen (same four checks as the call list; drop only when open
    construction loans cover 3/4 of the lots), or None when it was never screened. A county the rules list as having no mortgage records passes."""
    if (r.get("county") or "").strip() in (_P.get("loan_screen") or {}).get("counties_without_mortgage_data", []):
        return {"result": "pass", "why": f"no mortgage records ({r['county'].strip()} County)"}
    if not ls:
        return None
    st, dec = (ls.get("status_code") or "").strip().upper(), (ls.get("decision") or "").strip().lower()
    if dec == "drop" and (ls.get("loan_kind") or "").strip() == "construction" and (ls.get("still_open") or "").strip() != "no":
        return {"result": "fail", "why": "loan screen: open construction loans cover the lots"}
    if dec == "keep" and st in ("", "CLEAR"):
        return {"result": "pass", "why": "loan check CLEAR"}
    return {"result": "unknown", "why": "loan check " + (st.lower() or dec or "unsure")}


def pl_results(date, APR, src=None):
    """Engine rows for the Projects & land rows the call list does not carry (same gates, same approval click).
    Their loan gate reads the day's loan screen (runs/<date>/decisions-loan.csv, key site_code|builder); before
    2026-12-17 it was always "not run", so no Projects & land row could ever pass it."""
    import datetime as dt, facts as F
    today, plat_on = dt.date.fromisoformat(date), F.plat_dates()
    LS, xs, HF = pl_loan_screens(date), [], held_findings()
    for r, c in pl_rows(date):
        r = overlay_findings(r, HF.get(pl_id(r)))
        x = pl_lead(r, c, today, plat_on)
        # a row with no site code is keyed by its engine id ("land:<project>|<builder>"), never by "|<builder>" alone
        g = pl_loan_gate(r, LS.get(pl_id(r)[3:]) or (LS.get(f"{(r.get('site_code') or '').strip()}|{r['builder'].strip()}") if (r.get("site_code") or "").strip() else None))
        if g:
            x["gates"]["not_financed"] = g
        xs.append(x)
    return ranked_results(date, APR, src, xs=xs)


def run(date, write=True):
    RUN_DATE["d"] = date
    import facts as F, leads as LD, unlock_queue as UQ, verify_rule as VR
    L = json.load(open(os.path.join(ROOT, "runs", date, "leads.json"), encoding="utf-8"))["leads"]
    for x_ in L:   # a leads.json written before 2026-12-25 holds the old wording (facts.plain_words): reworded as read
        for v_ in (x_.get("gates") or {}).values():
            if isinstance(v_, dict) and v_.get("why"):
                v_["why"] = F.plain_words(v_["why"])
    up = os.path.join(ROOT, "runs", date, "unlock-queue.csv")
    unlock_ids = {r["id"] for r in csv.DictReader(open(up, encoding="utf-8"))} if os.path.exists(up) else set()
    T = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "runs", date, "lead-triage.json"), encoding="utf-8"))["rows"]}
    EX, TRIED, APR = LD.elementix_contacts(date), F.lookups(date), UQ.approvals(date)
    lp = os.path.join(ROOT, "runs", date, "radar-loaded.json")   # the release run's D-035 read-back, per approved lead
    RL = {r["id"]: r for r in json.load(open(lp, encoding="utf-8"))["rows"]} if os.path.exists(lp) else {}
    HSM = {i: (r.get("hubspot") or {}).get("missing") for i, r in RL.items() if r.get("hubspot") is not None}
    ap_ = os.path.join(ROOT, "data", "registry", "auto-approvals.csv")   # approved by the rule (D-117), not by the sales manager
    AUTO = {r_.get("id") or r_.get("lead_id") or "": "rule" for r_ in csv.DictReader(open(ap_, encoding="utf-8"))} if os.path.exists(ap_) else {}
    import verify_queue as VQ
    FS = {f["id"]: f for f in csv.DictReader(open(VQ.STORE, encoding="utf-8"))} if os.path.exists(VQ.STORE) else {}
    cp = sorted(p for p in glob.glob(os.path.join(ROOT, "data", "sheet-*", "consolidated.csv")) if p.split(os.sep)[-2][6:] <= date)
    CONS = {c["lead_id"]: c for c in csv.DictReader(open(cp[-1], encoding="utf-8")) if c.get("lead_id")} if cp else {}
    rh, res, diffs = rules_hash(), [], []
    for x in L:
        if x.get("stage") == "Worked":
            continue   # attached to a worked builder: not a lead through the gates
        r = T.get(x["id"], {})
        wg = F.web_gate(x.get("builder", ""), r.get("hubspot_id") or None, date)
        ctx = {"contact": LD.contact_of(r, EX.get(x["id"]), date) if r else "", "web": (wg[0], wg[1]),
               "contact_parts": LD.contact_parts(r, EX.get(x["id"]), date) if r else None,
               "tried": (TRIED.get(x["id"]) or {}).get("status", ""), "approved": x["id"] in APR,
               "lookup_has_phone": (TRIED.get(x["id"]) or {}).get("has_phone") == "yes",
               "hubspot_missing": (HSM.get(x["id"], ["not read back yet"]) if x["id"] in APR else None),
               "owner_set": False, "theirs_holds": VR.AC["fail_holds"],
               "loader_where": (RL.get(x["id"]) or {}).get("where", ""), "approved_by": AUTO.get(x["id"], "")}
        cx = CONS.get(x["id"].split(";")[0]) or {}
        fx = FS.get(x["id"]) or {}
        # Ryan, 2026-12-17 ("run all 350 Elementix ... searches now"): a company that owns the site on the county record
        # (Elementix parcel owner, verify facts) names the filing; an individual owner does not
        ctx["entity_names"] = [cx.get("builder_entity", ""), cx.get("land_deed_buyer", ""), cx.get("plat_pdf_owner", "") or r.get("plat_owner", ""),
                               fx.get("owner_name", "") if (fx.get("owner_type") or "").strip().lower() not in ("", "individual", "person") else ""]
        ctx["location"] = best_location((x.get("address") or r.get("address", ""), "", ""), (cx.get("address", ""), cx.get("lat", ""), cx.get("lon", "")),
                                        (fx.get("parcel_address", ""), fx.get("parcel_lat", ""), fx.get("parcel_lon", "")))
        ctx["rep_site_known"] = rep_site_known(date, x.get("builder", ""), x.get("project", ""), r.get("hubspot_id") or "")
        f_ = FS.get(x["id"]) or {}
        ctx["address_flags"] = address_flags(cx.get("lat", ""), cx.get("lon", ""), cx.get("county") or x.get("county", ""), f_)
        if (f_.get("area_checked_on") or "").strip():   # D-063: the map-area facts
            f2 = dict(f_, parcel_match="exact", owner_name=f_.get("area_owner", ""), owner_type=f_.get("area_owner_type", ""),
                      owner_entity_id="", owner_people="", owner_since="", checked_on=f_["area_checked_on"])
            th = VR.theirs(x, f2, VR.tie_inputs(x, f2, date))[:2] if (f_.get("area_owner") or "").strip() not in ("", "none") else None
            ctx["area"] = {"loan": f_.get("area_loan_result", ""), "theirs": th}
        same = bool(r) and f_.get("fingerprint") == VQ.fingerprint(r)   # the research ran on this filing as it stands
        ctx["builder_researched"] = same and bool((f_.get("builder_role") or "").strip())
        import builder_signals as BS
        ctx["builder_evidence"] = BS.evidence(F.bkey(x.get("builder", "")), f_.get("builder_role", "")) if x.get("builder") else ""
        ctx["lots_researched"] = same and bool((f_.get("lots_checked_on") or "").strip())
        out, step = evaluate(x, ctx)
        timing = F.financing_need(r.get("date_label") or r.get("stage") or "", (r.get("date") or "")[:10]) if r else None   # F34
        res.append({"id": x["id"], "builder": x.get("builder", ""), "project": x.get("project", ""), "step": step, "sig": sig(out), "timing": timing,
                    "company_id": (r.get("hubspot_id") or "").strip() or None,
                    "evidence": {k: v[1] for k, v in out.items() if v[0] in ("held", "flag")},
                    "gates": {k: {"result": v[0], "why": v[1]} for k, v in out.items()}})
        diffs += diff(x, out, step, old_view(x, unlock_ids, RL))
    for r_ in res:
        r_.setdefault("origin", "lead")
        r_.setdefault("approved_at", APR.get(r_["id"], ""))
    src_ = contact_sources(date)
    res += pl_results(date, APR, src_)   # all 318 Projects & land rows (Ryan, 2026-12-16, "A")
    res += ranked_results(date, APR, src_)   # one door: ranked projects through the same gates (no diffs: no "today" path for them)
    import gate_every_project as GEP   # fix 1 (rules fixes.gate_every_project, mode "live"): every other qualifying project row
    if GEP.is_live():
        res += GEP.live_rows(date, res, APR, src_)
    apply_allocation(res, date)
    apply_manager_holds(res, date)
    import datetime as _dt   # the one "as of" stamp: funnel.qualified carries it onto the ledger (detail.as_of, D-067)
    built = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    summary = {"date": date, "built_at": built, "rules_hash": rh, "mode": GE["mode"], "leads": len(res), "steps": dict(collections.Counter(r["step"] for r in res).most_common()),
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


def manager_holds(date):
    """{lead id as the Radar stores it: date} for leads the sales manager put on Hold or rejected on the Signal Radar
    (newest radar-triage.json on or before date; decision Hold or Reject, D-110)."""
    ps = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "radar-triage.json")) if x.split(os.sep)[-2] <= date)
    try:
        docs = json.load(open(ps[-1], encoding="utf-8")).get("docs", []) if ps else []
    except ValueError:
        docs = []
    return {str(d.get("id")): (d.get("at") or "")[:10] for d in docs if (d.get("decision") or "") in ("Hold", "Reject")}


def apply_manager_holds(res, date, holds=None):
    """The sales manager's own Hold stands (trunk, 2026-12-25: W & W Builders and Hayden Marshburn, held by Ryan on 2026-12-16,
    read "your approval" and "Moving to Pool" once the rule approved by itself, D-117). A lead he held or rejected and has not
    approved since is held at approval, named as his, and the rule never approves it; it returns when he approves it."""
    holds = manager_holds(date) if holds is None else holds
    did = lambda k: re.sub(r"[^A-Za-z0-9_.~:@+-]", "_", str(k))[:200]
    n = 0
    for r in res:
        at = holds.get(r["id"]) or holds.get(did(r["id"]))
        if at is None or r.get("approved_at") or str(r.get("step", "")).startswith("held") or r.get("step") in ("Pool",):
            continue
        r["gates"]["approval"] = {"result": "held", "why": f"held by the sales manager on the Signal Radar ({at or 'date not on record'}); returns when he approves it"}
        r["step"] = "held: approval"
        r.setdefault("evidence", {})["approval"] = r["gates"]["approval"]["why"]
        n += 1
    return n


def apply_allocation(res, date):
    """Ryan, 2026-12-16: "Do not treat those separtely unless they've already been allocated to a rep either currently or in
    the past": a project allocated to a rep is never queued for approval again. The Signal Explorer groups each project
    (Radar lead + call-list + Projects & land rows) and reads its allocation; an unapproved row of an allocated group that
    the engine has not held is held at "allocated", so every Ready count (engine, Lead gates page, Radar) agrees."""
    import signal_explorer as SE
    try:
        inp = list(SE.inputs(date))
    except (OSError, KeyError, ValueError):
        return 0
    inp[2] = res
    rows = SE.build(*inp[:7], code_of=inp[7], signals=inp[8])
    alloc = {}
    for x in rows:
        if x.get("allocated") in ("current", "past"):
            for i in [x.get("approve_id") or ""] + (x.get("lead_ids") or "").split():
                if i:
                    alloc[i] = x.get("status") or x["allocated"]
    n = 0
    for r in res:
        a = alloc.get(r["id"])
        if a and not r.get("approved_at") and not str(r["step"]).startswith("held") and r["step"] not in ("Pool", "Needs HubSpot", "paid lookup"):
            r["gates"]["allocated"] = {"result": "held", "why": f"{a}: already allocated (rep history kept, not re-queued)"}
            r["step"], n = "held: allocated", n + 1
            r.setdefault("evidence", {})["allocated"] = r["gates"]["allocated"]["why"]
    return n


def self_test():
    P = lambda **k: {"id": "a", "builder": "Acme Homes", "gates": {g: {"result": "pass", "why": "ok"} for g in PRE}, **k}
    C = lambda **k: {"contact": "", "web": ("pass", "site"), "tried": "", "approved": False, "hubspot_missing": None, "theirs_holds": False, **k}
    o, s = evaluate(P(), C())
    assert o["paid_lookup"][0] == "wait" and s == "paid lookup", "D-070: no contact, every gate passes = the paid lookup, before the click"
    o, s = evaluate(P(), C(tried="found"))
    assert o["paid_lookup"][0] == "pass" and s == "your approval", "D-070: after a found lookup, ready for approval"
    if (_P["intake"].get("contacts") or {}).get("complete_partial"):   # D-099
        o, s = evaluate(P(), C(contact="phone", contact_parts=(True, False)))
        assert o["paid_lookup"][0] == "wait" and "no email on file" in o["paid_lookup"][1] and s == "paid lookup", "phone only: the lookup completes it"
        o, s = evaluate(P(), C(contact="email", contact_parts=(False, True)))
        assert o["paid_lookup"][0] == "wait" and "no phone on file" in o["paid_lookup"][1], "email only: the lookup completes it"
        o, s = evaluate(P(), C(contact="hubspot", contact_parts=(True, True)))
        assert o["paid_lookup"][0] == "n/a" and s == "your approval", "phone and email on file: no lookup"
        o, s = evaluate(P(), C(contact="phone", contact_parts=(True, False), tried="none_found"))
        assert o["paid_lookup"][0] != "wait" and s == "your approval", "never bought twice: after a lookup the phone-only lead moves on"
        o, s = evaluate(P(), C(contact="phone"))
        assert o["paid_lookup"][0] == "n/a", "parts unknown: no lookup"
        o, s = evaluate(P(), C(contact="email", contact_parts=(False, True), approved=True, hubspot_missing=[]))
        assert o["paid_lookup"][0] == "n/a" and s == "Pool", "a lead already in the Pool is never pulled back for a lookup"
        o, s = evaluate(P(), C(contact="phone", contact_parts=(True, False), approved=True, hubspot_missing=["Lead"]))
        assert o["paid_lookup"][0] == "wait" and s == "paid lookup", "approved, not yet in HubSpot, phone only: the lookup first"
        o, s = evaluate(P(), C(contact="phone", contact_parts=(True, False), approved=True, tried="none_found",
                               hubspot_missing=["not read back yet"], loader_where="Needs email"))
        assert o["hubspot"][0] == "n/a" and "deliverable email" in o["hubspot"][1] and s == "Needs contact", \
            "one engine (2026-12-24): the release stopped it for a missing email; a missing fact, never 'not read back yet'"
    o, s = evaluate(P(), C(approved=True, hubspot_missing=["contact"]))
    assert o["paid_lookup"][0] == "wait" and s == "paid lookup" and o["hubspot"][0] == "n/a", "after the click: the lookup is the last step before release"
    fl = P(); fl["gates"]["not_financed"] = {"result": "unknown", "why": "loan check not run"}
    o, s = evaluate(fl, C(approved=True, hubspot_missing=["contact"]))
    assert o["paid_lookup"][0] == "n/a", "a gate not passed: never bought, even after the click"
    o, s = evaluate(P(), C(contact="hubspot"))
    assert o["paid_lookup"][0] == "n/a" and s == "your approval", "HubSpot checked first: no lookup bought"
    # Ryan, 2026-12-17 ("I don't see all checks complete"): the three incomplete-looking Ready rows
    o, s = evaluate(P(), C(tried="no_officer"))   # Empire Homes / Dellrose
    assert s == "Needs contact" and o["approval"][0] == "n/a" and o["paid_lookup"][0] == "flag", "a lookup that found none is never Ready"
    o, s = evaluate(P(), C(tried="no_officer", approved=True, hubspot_missing=["contact"]))
    assert s == "Needs contact" and o["hubspot"][0] == "n/a", "approved, lookup found none: Needs contact, not Needs HubSpot"
    o, s = evaluate(P(), C(tried="found"))   # Upright Builders, Mendoza Home Builders
    assert o["contact_on_file"] == ("pass", "found by the paid lookup (Elementix)") and o["paid_lookup"][0] == "pass" and s == "your approval"
    li = P(); li["gates"]["not_financed"] = {"result": "unknown", "why": "loan check loan intel"}   # Knotts, Ravenna, Signorelli ...
    o, s = evaluate(li, C(contact="hubspot"))
    assert o["not_financed"][0] == "pass" and o["not_financed"][1].startswith("LOAN INTEL") and s == "your approval", "loan intel: a pass, flagged"
    _ULR = _P["intake"]["placement"].get("unlock_loan_results", [])
    assert evaluate(li, C())[0]["paid_lookup"][0] == ("wait" if "LOAN INTEL" in _ULR else "n/a"), "loan intel buys a contact only when the rules list it (unlock_loan_results)"
    un = P(); un["gates"]["not_financed"] = {"result": "unknown", "why": "loan check unclear"}
    o, s = evaluate(un, C(contact="hubspot"))
    assert o["not_financed"][0] == "pass" and o["not_financed"][1].startswith("UNCLEAR:") and s == "your approval", "D-072: Ready, flagged"
    assert evaluate(un, C())[0]["paid_lookup"][0] == ("wait" if "UNCLEAR" in _ULR else "n/a"), "UNCLEAR buys a contact only when the rules list it (unlock_loan_results)"
    if ((_P["intake"].get("builder_evidence") or {}).get("flagged_pass") or {}).get("on"):
        o, s = evaluate(P(), C(contact="phone", web=("hold", "web lookup: no website found"), builder_evidence="county records: 5 home sales"))
        assert o["homebuilder"][0] == "pass" and o["homebuilder"][1].startswith("FLAG no website found") and s == "your approval", "no website + record evidence: passes, flagged"
        o, s = evaluate(P(), C(contact="phone", web=("hold", "web lookup: no website found")))
        assert s == "held: homebuilder", "no website and no record evidence: still held"
        o, s = evaluate(P(), C(contact="phone", web=("hold", "web lookup says not a homebuilder"), builder_evidence="county records: 5 home sales"))
        assert s == "held: homebuilder", "evidence against is never passed by the flagged pass"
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
    assert evaluate(P(builder=""), C(contact="phone"))[1] == "held: entity_named", "gate 0: nobody named = held"
    assert location("12 Oak St", "", "") == ("street", "12 Oak St") and location("", "35.1", "-80.2")[0] == "coords"
    assert location("no house number", "", "")[0] == "none" and location("no address on record", "", "")[0] == "none"
    assert pl_loan_gate({"county": "Collin"}, {"decision": "keep", "status_code": "CLEAR"})["result"] == "pass" and pl_loan_gate({"county": "Collin"}, None) is None, \
        "a call-list row screened after the morning build reads the loan screen record (2026-12-21)"
    assert best_location(None, None, ("", "35.1", "-80.1"))[0] == "coords" and best_location(None, None, ("12 Oak St, Cary, NC 27511", "", ""))[0] == "street", \
        "a row with no site code is located by its own address or lat/long (audit 2026-12-21)"
    assert location("Mason RD, Richmond (no house number)", "", "")[0] == "nohouse" and location("near 221 Bishop Blvd", "", "")[0] == "nohouse"
    assert evaluate(P(), C(contact="phone", location=("nohouse", "Mason Rd")))[0]["address"][1].startswith("no house number"), "passes, flagged"
    fl = address_flags("35.0", "-80.0", "Mecklenburg", {"parcel_lat": "35.05", "parcel_lon": "-80.0", "parcel_county": "Union County"})
    assert len(fl) == 2 and fl[0].startswith("address not at site") and fl[1].startswith("wrong county"), fl
    assert address_flags("35.0", "-80.0", "Union", {"parcel_lat": "35.001", "parcel_lon": "-80.0", "parcel_county": "Union County"}) == []
    o_, s_ = evaluate(P(), C(contact="phone", location=("street", "1 Main St"), address_flags=fl))
    assert s_ == "your approval" and "FLAG address not at site" in o_["address"][1], "D-059: a flag, never a hold"
    co = C(contact="phone", location=("coords", "35.1, -80.2"))
    assert evaluate(P(), dict(co, area={"loan": "LOAN IN PLACE", "theirs": None}))[1] == "held: not_financed", "D-063: map-area loan in place holds"
    o_, s_ = evaluate(P(), dict(co, area={"loan": "CLEAR", "theirs": ("pass", "parcel owner X is the builder (name)")}))
    assert s_ == "your approval" and o_["not_financed"][1].startswith("map area") and o_["theirs"][1].startswith("map area")
    assert evaluate(P(), dict(C(contact="phone", location=("street", "1 Main St")), area={"loan": "LOAN IN PLACE"}))[1] == "your approval", "street rows keep their own checks"
    assert evaluate(P(), C(contact="phone", location=("none", "")))[1] == "held: address", "D-057: no location on record = held"
    o_, s_ = evaluate(P(), C(contact="phone", location=("none", ""), rep_site_known="Ben, Quick check 2026-12-11"))
    assert s_ == "your approval" and o_["address"][1].startswith("site known to the rep"), "rep-confirmed site passes, flagged"
    qc = {"kind": "check", "project_ok": "Right", "stage_ok": "Right", "stage_ours": "Plan approved", "financing": "Not yet, still looking"}
    assert confirms(qc) and not confirms(dict(qc, financing="Yes, lined up")) and not confirms(dict(qc, stage_ok="Not asked"))
    assert not confirms(dict(qc, stage_ok="Fix", stage_fix="Building")) and not confirms(dict(qc, project_ok="Not theirs"))
    o_, s_ = evaluate(P(), C(contact="phone", location=("coords", "35.10000, -80.20000")))
    assert s_ == "your approval" and o_["address"][1].startswith("coordinates only"), "lat/long only passes, labeled"
    assert evaluate(P(builder=""), C(contact="phone", entity_names=["", "Acme Land LLC", ""]))[1] == "your approval", "a lot-deed buyer counts"
    # Ryan, 2026-12-23 (package item 6): a ranked row carries the same names
    assert entity_names_of({"builder": "", "land_deed_buyer": " Pond 900 LLC "}) == ["", "Pond 900 LLC", ""]
    assert pl_lead({"builder": "", "land_deed_buyer": "Pond 900 LLC", "stage": "Stalled"}, None)["entity_names"][1] == "Pond 900 LLC"
    # Ryan, 2026-12-23 (package item 5): an approved estimate passes gate 3, labeled; a count on record always wins
    import facts as F_
    F_._LB["est"] = {("oak ph 4", F_.bkey("Acme Homes")): {"lots_est": "8", "basis": "10 ac plat"},
                     ("elm", F_.bkey("Acme Homes")): {"lots_est": "3", "basis": "2 ac"}}
    if (GE.get("lot_estimates") or {}).get("on"):
        pg = project_gate(None, "Acme Homes", "Oak Ph 4")
        assert pg["result"] == "pass" and pg["why"].startswith("est. 8 lots (10 ac plat") and pg["lots_est"] == 8, pg
        assert project_gate(None, "Acme Homes", "Elm")["result"] == "fail", "an estimate under 5 is outside the buy box"
        assert project_gate(12, "Acme Homes", "Oak Ph 4")["why"] == "12 lots", "a count on record wins over an estimate"
    assert project_gate(None, "Other Co", "Oak Ph 4")["result"] == "unknown"
    F_._LB.pop("est", None)
    th = P(); th["gates"]["theirs"] = {"result": "fail", "why": "another builder"}
    assert evaluate(th, C())[0]["theirs"][0] == "flag" and evaluate(th, C(theirs_holds=True))[0]["theirs"][0] == "held"
    lf = P(); lf["gates"]["not_financed"] = {"result": "unknown", "why": "loan check not run"}
    assert evaluate(lf, C(contact="phone"))[1] == "held: not_financed", "lever 2: only 'loan screen not run' holds a row"
    for ls, step in (("no", "held: not_financed"), ("yes", "your approval")):
        rx = ranked_lead({"builder": "Acme Homes", "site_code": "S-9", "lots": "20", "call_window": "in window", "loan_screened": ls})
        assert evaluate(rx, C(contact="hubspot"))[1] == step, f"Signal Explorer project, loan_screened={ls}: {step}"
    un = P(); un["gates"]["not_financed"] = {"result": "unknown", "why": "loan screen: unsure"}
    assert evaluate(un, C(contact="phone"))[1] == "your approval", "an unsure screen stays a flag (Priority UNCLEAR), not a hold"
    o, s = evaluate(P(), C(contact="phone", approved=True, hubspot_missing=["contact"]))
    assert o["hubspot"][0] == "flag" and s == "Needs HubSpot"
    o, s = evaluate(P(), C(contact="phone", approved=True, hubspot_missing=[]))
    assert o["hubspot"][0] == "pass" and s == "Pool"
    assert evaluate(P(), C(tried="none_found"))[0]["paid_lookup"][0] == "flag", "never bought twice"
    assert evaluate(P(), C(contact="phone", approved=True, hubspot_missing=[], owner_set=True))[0]["enrolled"][0] == "n/a"
    assert ORDER[:len(PRE)] == PRE and ORDER[-1] == "enrolled" and "approval" in ORDER, "order read from rules gate_engine"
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
    # Projects & land adapter (Ryan, 2026-12-16, "A"): building, stalled and land rows fail Timely; ids keep builder + site
    import datetime as dt
    row = {"builder": "Elm", "project": "Ash Ph 2", "site_code": "S-1", "stage": "Building homes", "type": "Project (subdivided)", "lots": "40"}
    x = pl_lead(row, {"status": "dropped", "drop_reason": "homes_mostly_permitted", "drop_detail": "30 of 40 lots already permitted", "lots_n": "40"},
                dt.date(2026, 12, 16), {})
    assert x["id"] == "pl:S-1|Elm" and x["gates"]["timely"]["result"] == "fail" and "30 of 40" in x["gates"]["timely"]["why"]
    land = pl_lead({**row, "site_code": "", "stage": "Land, not yet subdivided", "type": "Builder land (not subdivided)", "project": "Oak Rd"}, None,
                   dt.date(2026, 12, 16), {})
    assert land["id"] == "pl:land:oak-rd|Elm" and land["gates"]["timely"]["result"] == "fail" and land["gates"]["project"]["result"] == "pass"
    st = pl_lead({**row, "stage": "Stalled"}, {"status": "dropped", "drop_reason": "outside_lot_band", "drop_detail": "3 lots", "lots_n": "3"},
                 dt.date(2026, 12, 16), {})
    assert st["gates"]["timely"]["why"] == "stalled on the county record" and st["gates"]["project"]["result"] == "fail"
    # D-073 (Ryan, 2026-12-17, "b", undoes D-065): only filing dates date Timely; recent activity no longer passes a stalled row
    act = pl_lead({**row, "stage": "Stalled", "latest_lot_purchase_on": "2026-10-08", "latest_loan_on": "2026-11-01"}, {"status": "dropped", "lots_n": "20"}, dt.date(2026, 12, 16), {})
    if (GE.get("timely_activity") or {}).get("fields"):
        assert act["gates"]["timely"]["result"] == "pass" and act["gates"]["timely"]["why"].startswith("active on the county record")
    else:
        assert act["gates"]["timely"]["result"] == "fail" and act["gates"]["timely"]["why"] == "stalled on the county record", act["gates"]["timely"]
    old = pl_lead({**row, "stage": "Stalled", "latest_lot_purchase_on": "2024-01-02"}, {"status": "dropped", "lots_n": "20"}, dt.date(2026, 12, 16), {})
    assert old["gates"]["timely"]["result"] == "fail"
    bld = pl_lead({**row, "latest_loan_on": "2026-10-01"}, {"status": "dropped", "drop_reason": "homes_mostly_permitted", "drop_detail": "30 of 40", "lots_n": "40"}, dt.date(2026, 12, 16), {})
    assert bld["gates"]["timely"]["result"] == "fail"   # already building stays held
    assert pl_loan_gate({"county": "Harris"}, None) is None
    assert pl_loan_gate({"county": "Harris"}, {"status_code": "CLEAR", "decision": "keep"})["result"] == "pass"
    assert pl_loan_gate({"county": "Harris"}, {"decision": "drop", "loan_kind": "construction", "still_open": "yes"})["result"] == "fail"
    assert pl_loan_gate({"county": "Harris"}, {"decision": "drop", "loan_kind": "lot_or_land"})["result"] == "unknown"
    assert pl_loan_gate({"county": "Wake"}, None) is None   # Wake is screened like any county (Ryan, 2026-12-22)
    ov = overlay_findings({"latest_lot_purchase_on": "not yet"}, {"latest_lot_purchase_on": "2026-11-02"})
    assert ov["latest_lot_purchase_on"] == "2026-11-02" and overlay_findings({"first_lot_deed_on": "2026-05-01"}, {"first_lot_deed_on": "2025-01-01"})["first_lot_deed_on"] == "2026-05-01"
    mh = [{"id": "pi:1", "step": "your approval", "gates": {"approval": {"result": "wait", "why": "ready for your approval"}}},
          {"id": "pi:2", "step": "your approval", "approved_at": "2026-12-20", "gates": {"approval": {"result": "pass", "why": "approved"}}},
          {"id": "pi:3", "step": "your approval", "gates": {"approval": {"result": "wait", "why": ""}}}]
    assert apply_manager_holds(mh, "2026-12-25", {"pi:1": "2026-12-16", "pi:2": "2026-12-16"}) == 1 and mh[0]["step"] == "held: approval" \
        and "sales manager" in mh[0]["gates"]["approval"]["why"] and mh[1]["step"] == "your approval" and mh[2]["step"] == "your approval", \
        "the sales manager's Hold stands until he approves; an approval after it wins; others are untouched"
    print("gates self-test: 51 passed")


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
