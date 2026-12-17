#!/usr/bin/env python3 -I
"""The Quick check feedback loop for the Timely gate (Ryan, 2026-12-17: "this is the exact and critical feedback loop that
needs to feed the gate tuning"; "Keep a running quick check feedback table at the top of the GTM Strategist Tab, next to a
dynamic timely gate settings, along with a notification panel that shows a very visual notification when theres been
feedback that suggest a settings change"). Rules: rules/prioritization.json intake.gate_engine.feedback.

Each rep Quick check (db engage_checks, exported to runs/<d>/launch/engage-checks.json) is labeled from the rep's own
answers, never from ours:
  not timely  the project is not theirs, there is no qualifying project, or the stage (as confirmed or fixed) is building
  timely      the project is right and its stage is before building (platted, plan approved, plan in review...)
  unclear     the rep did not ask the stage
It is set against the engine's Timely verdict for that project (the Project Ledger's, D-067; today's data) and, for each of the 4
Timely settings, whether that setting would have passed it. A setting that agrees with suggest_min_net more labels than
today's, over at least suggest_min_labels labels, is a suggested change. Reads only; writes nothing.

    python3 -I scripts/gate_feedback.py --date 2026-12-17
    python3 -I scripts/gate_feedback.py --test
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FB = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["intake"]["gate_engine"]["feedback"]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def label(x, fb=FB):
    """(label, basis) from the rep's answers only."""
    proj = str(x.get("project") or "")
    if x.get("project_ok") == "Not theirs":
        return "not timely", "rep: not their project"
    if proj.lower().startswith("no qualifying project"):
        return "not timely", "rep: no qualifying project"
    st = x.get("stage_fix") if x.get("stage_ok") == "Fix" else x.get("stage_ours") if x.get("stage_ok") == "Right" else None
    if not st:
        return "unclear", "rep did not ask the stage"
    if str(st).strip().lower() in fb["building_stages"]:
        return "not timely", f"rep: stage is {st}"
    return "timely", f"rep: stage {st}" + (" (fixed)" if x.get("stage_ok") == "Fix" else " (confirmed)")


def timely_code(g):
    """The engine's Timely result reduced to pass / flag / building / past (gates_page._code)."""
    import gates_page as GP
    return GP._code("timely", (g.get("gates") or {}).get("timely") or {})


def match(x, rows):
    """The engine row for this check: same company (or builder name), then the same project name; one candidate only."""
    cid, b, p = str(x.get("company_id") or ""), norm(x.get("builder")), norm(x.get("project"))
    c = [r for r in rows if (cid and str(r.get("company_id") or "") == cid) or (b and norm(r.get("builder"))[:14] == b[:14])]
    if p:
        same = [r for r in c if norm(r.get("project")) == p] or [r for r in c if p[:12] and norm(r.get("project")).startswith(p[:12])]
        if len(same) == 1:
            return same[0]
    return c[0] if len(c) == 1 else None


GATE_NAMES = {"entity_named": "Entity named", "address": "Address", "timely": "Timely", "homebuilder": "Builder research",
              "project": "Lot count", "not_financed": "Loan check", "theirs": "Parcel owner", "allocated": "Already with a rep"}


def full_verdict(lab, g):
    """The engine's whole verdict on the checked project: held_at (the gate holding it, '' when it passes every gate),
    and full_agree: a timely project the engine holds at a gate other than "allocated" is a disagreement at that gate;
    a not-timely project the engine passes is a disagreement ("passes"); unclear or no project = None."""
    if not g or lab not in ("timely", "not timely"):
        return {"held_at": "", "full_agree": None}
    st = str(g.get("step") or "")
    k = st.split(": ", 1)[1] if st.startswith("held: ") else ""
    passes = not k or k == "allocated"
    return {"held_at": GATE_NAMES.get(k, k), "full_agree": passes == (lab == "timely")}


def build(docs, rows, fb=FB):
    out = []
    for x in docs:
        if (x.get("kind") or "check") != "check":
            continue
        lab, basis = label(x, fb)
        g = match(x, rows)
        code = timely_code(g) if g else ""
        passes = {s["setting"]: (code not in s["holds"]) if code else None for s in fb["timely_settings"]}
        out.append({"at": str(x.get("at", ""))[:10], "rep": str(x.get("rep", "")).title(), "builder": x.get("builder", ""),
                    "project": x.get("project", ""), "label": lab, "basis": basis, "financing": x.get("financing") or "",
                    "gate_why": ((g or {}).get("gates", {}).get("timely") or {}).get("why", "") if g else "project no longer in today's run",
                    "code": code, "passes": passes, **full_verdict(lab, g)})
    out.sort(key=lambda r: r["at"], reverse=True)
    lab = [r for r in out if r["label"] in ("timely", "not timely") and r["code"]]
    agree = {s["setting"]: sum(1 for r in lab if r["passes"][s["setting"]] == (r["label"] == "timely")) for s in fb["timely_settings"]}
    t = fb["today_timely_setting"]
    best = max(agree, key=lambda k: (agree[k], -abs(k - t)))
    suggest = None
    if len(lab) >= fb["suggest_min_labels"] and agree[best] - agree[t] >= fb["suggest_min_net"]:
        suggest = {"to": best, "label": next(s["label"] for s in fb["timely_settings"] if s["setting"] == best), "gain": agree[best] - agree[t]}
    watch = [r for r in lab if r["passes"][t] != (r["label"] == "timely")]
    # Ryan, 2026-12-17 ("given the quick check feedback, do our new gates better represent actual opportunities?"): grade
    # each answer against the engine's whole verdict too, so a wrong hold at any gate shows (JR Homes held at Address)
    full = [r for r in out if r["full_agree"] is not None]
    by_gate = {}
    for r in full:
        if not r["full_agree"]:
            by_gate.setdefault(r["held_at"] or "passes", []).append(r["builder"])
    return {"rows": out, "labeled": len(lab), "agree": agree, "today": t, "suggest": suggest, "watch": watch,
            "full_graded": len(full), "full_agree": sum(1 for r in full if r["full_agree"]), "by_gate": by_gate,
            "settings": fb["timely_settings"], "min_labels": fb["suggest_min_labels"], "min_net": fb["suggest_min_net"]}


def load(date):
    pj = os.path.join(ROOT, "runs", date, "launch", "engage-checks.json")
    docs = [d.get("data", d) for d in (json.load(open(pj, encoding="utf-8")).get("docs", []) if os.path.exists(pj) else [])]
    gp = os.path.join(ROOT, "runs", date, "gates.json")
    rows = json.load(open(gp, encoding="utf-8"))["rows"] if os.path.exists(gp) else []
    if rows:   # D-067: the verdict is the Project Ledger's (scripts/ledger_view.py); gates.json fills the text only
        import ledger_view as LV
        rows = LV.rows(date, rows)
    return {**build(docs, rows), "gate_rows": rows}


def self_test():
    rows = [{"builder": "Acme Homes", "project": "Oak Ridge", "company_id": "1", "gates": {"timely": {"result": "fail", "why": "no date on record"}}},
            {"builder": "Bell Homes", "project": "Elm Park", "company_id": "2", "gates": {"timely": {"result": "fail", "why": "already building"}}},
            {"builder": "Cole Homes", "project": "Ash Lane", "company_id": "3", "gates": {"timely": {"result": "pass", "why": "in window"}}}]
    ck = lambda **k: {"kind": "check", "at": "2026-12-10", "rep": "ben", "project_ok": "Right", "stage_ok": "Right", "stage_ours": "Platted", **k}
    assert label(ck())[0] == "timely"
    assert label(ck(stage_ok="Fix", stage_fix="Building"))[0] == "not timely"
    assert label(ck(project_ok="Not theirs"))[0] == "not timely"
    assert label(ck(stage_ok="Not asked"))[0] == "unclear"
    docs = [ck(builder="Acme Homes", project="Oak Ridge", company_id="1"),                                   # held past, rep timely: false hold
            ck(builder="Bell Homes", project="Elm Park", company_id="2", stage_ok="Fix", stage_fix="Building"),  # held building, agree
            ck(builder="Cole Homes", project="Ash Lane", company_id="3")]                                      # pass, agree
    m = build(docs, rows)
    assert m["labeled"] == 3 and m["agree"][2] == 2 and m["agree"][3] == 3 and len(m["watch"]) == 1
    assert m["suggest"] is None, "under suggest_min_labels: watch only, no suggestion"
    m = build(docs * 3, rows)
    assert m["suggest"] and m["suggest"]["to"] == 3 and m["suggest"]["gain"] == 3, m["suggest"]
    assert match({"builder": "Nobody", "project": "X"}, rows) is None
    ra = [dict(rows[2], step="held: address")]
    m = build([ck(builder="Cole Homes", project="Ash Lane", company_id="3")], ra)
    assert m["rows"][0]["held_at"] == "Address" and m["full_agree"] == 0 and m["by_gate"] == {"Address": ["Cole Homes"]}, m["by_gate"]
    assert build([ck(builder="Cole Homes", project="Ash Lane", company_id="3")], [dict(rows[2], step="held: allocated")])["full_agree"] == 1
    print("gate_feedback self-test: 9 passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        self_test()
    else:
        m = load(a.date)
        print(json.dumps({k: m[k] for k in ("labeled", "agree", "today", "suggest")}, indent=1),
              "\nwatch:", [(r["builder"], r["label"], r["gate_why"]) for r in m["watch"]])
