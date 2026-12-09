#!/usr/bin/env python3 -I
"""Create on Release (Ryan, 2026-12-09): "If at realease, then the sales manager Is respoisble for creating the entry,
which works for our system" and "yes, 'realeased builders' are those who have a target project that has a loan check,
has been allocated AND If platted, has a address that Is also checked".

A builder is created in HubSpot (company + its contacts, owner = the rep) only when all of these hold:
  1. not in HubSpot: the daily lookup found no company (data/registry/hubspot-lookup.csv verdict "none")
  2. released: Ryan picked Ben or Mike and released it (shared app db "picks", released_at set; runs/<d>/launch/picks.json)
  3. a target project: the card names a project at a plan or plat stage
  4. a loan check: the project's loan check has run (any result; "not screened" fails)
  5. if platted: its address passed the address check (runs/<d>/address-checks.csv verdict "pass"; Riverway, 2026-12-09)

    python3 -I scripts/release_creates.py --plan --date <d>    writes runs/<d>/hubspot-creates.csv (ready / blocked + why)
    python3 -I scripts/release_creates.py --log --date <d> --builder "<name>" --company-id <id>
        after an agent made the record (manage_crm_objects create, guarded by scripts/tool_guard.py): records the new id in
        the lookup (verdict "chosen", source "created on release") and appends runs/<d>/hubspot-writes.csv
    python3 -I scripts/release_creates.py --test
Stdlib only; no connector call."""
import argparse, csv, datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as REG  # noqa: E402
import team as TM  # noqa: E402

COLS = ["builder", "rep", "owner_id", "company_name", "project", "stage", "loan_check", "address", "address_check",
        "contacts", "status", "why"]
STAGES = re.compile(r"plan|plat", re.I)
# HubSpot's record-creator settings (found 2026-12-09 on the first creates): a company needs company_sub_type, a contact
# needs a1_team and an email. A contact with no usable email is not created; it goes to Ryan.
COMPANY_DEFAULTS = {"company_sub_type": "Homebuilder"}
CONTACT_DEFAULTS = {"a1_team": "Sourcing"}


def app_cards(date):
    p = os.path.join(ROOT, "runs", date, "launch", "app.html")
    s = open(p, encoding="utf-8").read()
    m = re.search(r"const\s+S\s*=\s*(?=\{\"order\")", s)
    S = json.JSONDecoder().raw_decode(s, m.end())[0]
    return {(c["builder"], tag): c for tag, v in S["reps"].items() for c in v.get("cards", [])}


def picks(date):
    p = os.path.join(ROOT, "runs", date, "launch", "picks.json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    d = d.get("docs", d) if isinstance(d, dict) else d
    return {(x.get("data") or x).get("builder"): (x.get("data") or x) for x in d}


def address_checks(date):
    p = os.path.join(ROOT, "runs", date, "address-checks.csv")
    return {r["builder"]: r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def gate(card, pick, lookup_none, addr):
    """-> (status, why)."""
    why = []
    if not lookup_none:
        why.append("already in HubSpot (or not looked up today)")
    if not (pick and pick.get("released_at") and pick.get("pick") in ("Ben", "Mike")):
        why.append("not released by Ryan")
    stage = card.get("stage_name") or ""
    if not (card.get("project") and STAGES.search(stage)):
        why.append("no target project at a plan or plat stage")
    lc = str(card.get("loan_check") or "").strip()
    if not lc or re.search(r"not (screened|run)", lc, re.I):
        why.append("loan check not run")
    if re.search(r"^platted$|plat recorded", stage, re.I):
        if (addr or {}).get("verdict") != "pass":
            why.append("platted: address not checked yet" if not addr else f"platted: address check {addr.get('verdict')}")
    return ("ready", "") if not why else ("blocked", "; ".join(why))


def plan(date):
    cards = app_cards(date)
    none = {r["builder"] for r in REG.load_lookup() if r.get("verdict") == "none" and r.get("checked_on") == date}
    pk, ac = picks(date), address_checks(date)
    owners = TM.field("owner_id")
    rows = []
    for (b, tag), c in sorted(cards.items()):
        if b not in none:
            continue
        st, why = gate(c, pk.get(b), True, ac.get(b))
        contacts = [{k: x.get(k, "") for k in ("name", "title", "phone", "email")} for x in c.get("contacts", []) if x.get("name")]
        rows.append({"builder": b, "rep": tag, "owner_id": owners.get(tag, ""), "company_name": re.sub(r"\s*\(.*?\)", "", b).strip(),
                     "project": c.get("project", ""), "stage": c.get("stage_name", ""), "loan_check": c.get("loan_check", ""),
                     "address": c.get("addr", ""), "address_check": (ac.get(b) or {}).get("verdict", "not run"),
                     "contacts": json.dumps(contacts), "status": st, "why": why})
    out = os.path.join(ROOT, "runs", date, "hubspot-creates.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['status']:8} {r['rep']:5} {r['builder']} · {r['project']} · {r['stage']} · loan {r['loan_check']}" + (f" · {r['why']}" if r["why"] else ""))
    print(f"{sum(r['status'] == 'ready' for r in rows)} ready, {sum(r['status'] == 'blocked' for r in rows)} blocked -> {os.path.relpath(out, ROOT)}")
    return 0


def log(date, builder, cid):
    rows = REG.load_lookup()
    rows = [r for r in rows if not (r["builder"] == builder and r.get("verdict") == "none")]
    cr = next((r for r in csv.DictReader(open(os.path.join(ROOT, "runs", date, "hubspot-creates.csv"), encoding="utf-8")) if r["builder"] == builder), {})
    rows.append({"builder": builder, "company_id": cid, "company_name": cr.get("company_name", builder), "domain": "",
                 "owner_id": cr.get("owner_id", ""), "created": date, "last_activity": "", "verdict": "chosen",
                 "checked_on": date, "source": "created on release"})
    with open(REG.LOOKUP, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=REG.LOOKUP_COLS); w.writeheader(); w.writerows(rows)
    wp = os.path.join(ROOT, "runs", date, "hubspot-writes.csv")
    new = not os.path.exists(wp)
    with open(wp, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time_utc", "action", "builder", "company_id", "owner_id", "why"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "create company + contacts",
                    builder, cid, cr.get("owner_id", ""), "created on release (Ryan, 2026-12-09)"])
    REG.build(date)
    print(f"logged {builder} -> {cid}; registry rebuilt")
    return 0


def self_test():
    rel = {"pick": "Ben", "released_at": "2026-12-07T20:54:26Z"}
    ok = [gate({"project": "P", "stage_name": "Plan approved", "loan_check": "UNCLEAR"}, rel, True, None)[0] == "ready",
          "address" in gate({"project": "P", "stage_name": "Platted", "loan_check": "CLEAR"}, rel, True, None)[1],
          gate({"project": "P", "stage_name": "Platted", "loan_check": "CLEAR"}, rel, True, {"verdict": "pass"})[0] == "ready",
          "loan check" in gate({"project": "P", "stage_name": "Plan approved", "loan_check": "not screened"}, rel, True, None)[1],
          "released" in gate({"project": "P", "stage_name": "Plan approved", "loan_check": "CLEAR"}, {"pick": "Ben"}, True, None)[1],
          "already" in gate({"project": "P", "stage_name": "Plan approved", "loan_check": "CLEAR"}, rel, False, None)[1]]
    print("release-creates self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--builder"); ap.add_argument("--company-id")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--log", action="store_true"); g.add_argument("--test", action="store_true")
    a = ap.parse_args()
    sys.exit(self_test() if a.test else plan(a.date) if a.plan else log(a.date, a.builder, a.company_id))
