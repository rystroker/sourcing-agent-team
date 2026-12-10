#!/usr/bin/env python3 -I
"""Skip Tracing judgment calls through Jev: who is the person (contact_role) and whether two
sources for a phone or email are really independent (source_independence). The verified /
likely / unverified label is a RULE applied here in code; Jev never sees a number or an email.

    python3 -I scripts/contacts_input.py --date 2026-11-27 --people runs/2026-11-27/contacts/S-48201-0417.people.json

Input (written by the skip-tracing agent, one file per builder):
{
 "builder": "Example Homes", "site_code": "S-48201-0417", "builder_entity": "Example Homes LLC",
 "people": [
  {"name": "Jane Doe", "title": "President", "role": "principal",        # role = the agent's own call, optional
   "records": ["signed the 2024-03-01 deed for Example Homes LLC as manager (Elementix doc 123)"],
   "entities": ["Example Homes LLC"], "replied": false,
   "details": [
     {"kind": "mobile", "value": "...",                                  # value never leaves this machine
      "sources": [{"origin": "Elementix associated people", "ref": "person id", "date": "2026-11-27"},
                  {"origin": "TX Secretary of State filing", "ref": "file no.", "date": "2026-11-27"}]},
     {"kind": "email", "value": "...", "inferred": true, "sources": []}
   ]}
 ]
}

Output: runs/<date>/contacts/<site_code>.decided.json, a markdown table on stdout for the
Contacts rows, and the Decisions line on stderr. Rules (rules/decisions.json):
- role: live + auto -> Jev's choice; live + escalate -> "unsure" (needs a person);
        shadow -> the agent's own role (or "unsure"), with Jev's answer beside it.
- confidence: replied -> verified; two or more sources -> verified when they are independent
  (live: Jev must say so at the gate; shadow: the count rule stands, Jev's view is shown);
  one source -> likely; none, or marked inferred -> unverified. Never verified on one source.
"""
import argparse, datetime as dt, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import jev_decide  # noqa: E402

ROLE_CHOICES = ("principal", "finance", "other", "unsure")
# the labels and what each means live in rules/prioritization.json intake.contacts.confidence (leads plan chunk 3)
CONFIDENCE = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["intake"]["contacts"]["confidence"]


def person_state(p, builder, entity):
    return {"builder": {"name": builder, "entity": entity},
            "person": {"name": p.get("name", ""), "title": p.get("title", ""), "records": p.get("records", [])},
            "entities": p.get("entities", [])}


def sources_state(detail):
    # origin, ref and date only: never the value itself
    return {"detail_kind": detail.get("kind", ""),
            "sources": [{"origin": s.get("origin", ""), "ref": s.get("ref", ""), "date": s.get("date", "")}
                        for s in detail.get("sources", [])]}


def label(detail, replied, jev):
    n = len(detail.get("sources", []))
    if replied and n >= 1:
        return "verified", "person replied to us from it"
    if detail.get("inferred") or n == 0:
        return "unverified", "inferred or no source"
    if n == 1:
        return "likely", "one public record"
    # two or more sources: independent?
    if jev is None:
        return "verified", f"{n} sources (independence not checked)"
    if jev["mode"] == "live":
        if jev["act"] and jev["choice"] == "independent":
            return "verified", f"{n} independent sources (Jev p={jev['p_choice']})"
        if jev["act"] and jev["choice"] == "not_independent":
            return "likely", f"{n} sources with one origin (Jev p={jev['p_choice']})"
        return "likely", f"{n} sources, independence unsure (Jev {jev['choice']} p={jev['p_choice']}, below gate)"
    return "verified", f"{n} sources (count rule); Jev shadow: {jev['choice']} p={jev['p_choice']}"


def self_test():
    d1 = {"sources": [{"origin": "a"}]}
    d2 = {"sources": [{"origin": "a"}, {"origin": "b"}]}
    cases = [(d1, True, None, "verified"), ({"sources": []}, False, None, "unverified"), ({"inferred": True, "sources": [{}]}, False, None, "unverified"),
             (d1, False, None, "likely"), (d2, False, {"mode": "live", "act": True, "choice": "not_independent", "p_choice": 0.9}, "likely")]
    for d, rep, j, want in cases:
        got = label(d, rep, j)[0]
        assert got == want, (d, got, want)
        assert got in CONFIDENCE, f"label {got} has no rules entry"
    assert set(CONFIDENCE) == {"verified", "likely", "unverified"}
    print(f"contacts_input self-test: {len(cases) + 1} passed (never verified on one source)")


def main():
    if "--test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--people", required=True, help="<site_code>.people.json written by the agent")
    ap.add_argument("--agent", default="skip-tracing")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    doc = json.load(open(a.people, encoding="utf-8"))
    builder, site, entity = doc.get("builder", ""), doc.get("site_code", ""), doc.get("builder_entity", "")
    outs, people_out = [], []
    for p in doc.get("people", []):
        key = f"{site}|{builder}|{p.get('name', '')}"
        rj = jev_decide.decide("contact_role", key, person_state(p, builder, entity), date=a.date, agent=a.agent)
        outs.append(rj)
        agent_role = p.get("role", "unsure") if p.get("role", "unsure") in ROLE_CHOICES else "unsure"
        if rj["mode"] == "live":
            role, role_how = (rj["choice"], f"Jev p={rj['p_choice']}") if rj["act"] else ("unsure", f"needs a person (Jev {rj['choice']} p={rj['p_choice']}, below gate)")
        else:
            role, role_how = agent_role, f"agent's call; Jev shadow: {rj['choice']} p={rj['p_choice']}"
        details_out = []
        for d in p.get("details", []):
            ij = None
            if len(d.get("sources", [])) >= 2 and not p.get("replied"):
                ij = jev_decide.decide("source_independence", f"{key}|{d.get('kind', '')}", sources_state(d), date=a.date, agent=a.agent)
                outs.append(ij)
            conf, why = label(d, p.get("replied", False), ij)
            details_out.append({"kind": d.get("kind", ""), "value": d.get("value", ""), "confidence": conf, "why": why,
                                "sources": d.get("sources", []),
                                "jev": None if ij is None else {k: ij[k] for k in ("choice", "p_choice", "gated", "mode", "act")}})
        people_out.append({"name": p.get("name", ""), "title": p.get("title", ""), "role": role, "role_how": role_how,
                           "needs_a_person": role == "unsure" and rj["mode"] == "live",
                           "jev_role": {k: rj[k] for k in ("choice", "p_choice", "gated", "mode", "act")},
                           "replied": p.get("replied", False), "details": details_out})
    outp = a.out or os.path.join(os.path.dirname(os.path.abspath(a.people)), f"{site}.decided.json")
    with open(outp, "w", encoding="utf-8") as f:
        json.dump({"builder": builder, "site_code": site, "date": a.date, "people": people_out,
                   "decisions_line": jev_decide.summary(outs)}, f, indent=1)
    print(f"| name | title | role | how | detail | confidence | why |")
    print(f"|---|---|---|---|---|---|---|")
    for p in people_out:
        if not p["details"]:
            print(f"| {p['name']} | {p['title']} | {p['role']} | {p['role_how']} | none | | |")
        for d in p["details"]:
            print(f"| {p['name']} | {p['title']} | {p['role']} | {p['role_how']} | {d['kind']} | {d['confidence']} | {d['why']} |")
    print(f"wrote {os.path.relpath(outp, ROOT)}")
    print(jev_decide.summary(outs), file=sys.stderr)


if __name__ == "__main__":
    main()
