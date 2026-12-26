#!/usr/bin/env python3 -I
"""Create on Release (Ryan, 2026-12-09): "If at realease, then the sales manager Is respoisble for creating the entry,
which works for our system" and "yes, 'realeased builders' are those who have a target project that has a loan check,
has been allocated AND If platted, has a address that Is also checked".

Revised 2026-12-09 for data consistency (Ryan approved the plan: ledger first, idempotency key, live duplicate check,
one unit, read-back, inputs from data files, contact field policy).

A builder is created in HubSpot (company + its contacts, owner = the rep) only when all of these hold:
  1. not in HubSpot: no company id on the Call List, and the registry lookup has no match / chosen row for it
  2. released: Ryan picked Ben or Mike and released it (runs/<d>/launch/picks.json, released_at set)
  3. a target project at a plan or plat stage (runs/<d>/call-list.csv: type)
  4. a loan check: the Call List row is loan-screened ("not screened" fails)
  5. if platted: its address passed the address check (gate 3 "theirs" passes on one of its leads in runs/<d>/leads.json)
  6. not already in the ledger (data/hubspot-writes.csv) as intent / created / verified

The key is the builder's registry id (scripts/registry.py), written on the HubSpot company's description as "AO key: <key>".

    python3 -I scripts/release_creates.py --plan --date D
        -> runs/D/hubspot-creates.json: per builder the gate, the live duplicate-search terms, and the exact create payload
    python3 -I scripts/release_creates.py --intent --key K --date D          before the create call (refused if K is open)
    python3 -I scripts/release_creates.py --record --key K --status created --company-id C --contact-ids a,b --date D
    python3 -I scripts/release_creates.py --record --key K --status linked  --company-id C --date D   (duplicate found)
    python3 -I scripts/release_creates.py --record --key K --status verified|failed --note "..." --date D   (read-back)
    python3 -I scripts/release_creates.py --test
Stdlib only; no connector call. The agent runs the HubSpot calls (runbook: .claude/skills/daily/release.md)."""
import argparse, csv, datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import pii as PII  # noqa: E402  contact values: tokens in the repo, full copy private (2026-12-15)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as REG  # noqa: E402
import team as TM  # noqa: E402
import facts as F  # noqa: E402  one home: facts.email_ok (deliverable email)
PHONE_ONLY_OK = bool(F.RULES["intake"]["placement"].get("phone_only_ok"))   # Ryan, 2026-12-25: phone-only contacts are written, flagged

LEDGER = os.path.join(ROOT, "data", "hubspot-writes.csv")
LEDGER_COLS = ["time_utc", "key", "builder", "status", "company_id", "contact_ids", "owner_id", "note", "op", "person_id", "lead_id"]
# op: create_company / create_contact / set_owner (blank on rows before 2026-12-10: a release create, company + contacts).
# person_id: the Elementix person a contact was paid for. lead_id: the HubSpot Lead (op create_lead; key = its signal_id;
# added 2026-12-14 on the expert panel's finding that the Lead id sat only in a note). Ids only: never a phone or an email.
OPEN = ("intent", "created", "verified", "linked", "owner_set")   # a key in any of these is never created again
# owner_set: an owner change logged under the record's own key (2026-12-14, LEMA): the record exists; without it here the
# plan would create the contact and the Lead a second time
STAGES = re.compile(r"plan|plat", re.I)
# HubSpot's record-creator settings (found 2026-12-09 on the first creates): a company needs company_sub_type, a contact
# needs a1_team and an email.
COMPANY_DEFAULTS = {"company_sub_type": "Homebuilder"}
CONTACT_DEFAULTS = {"a1_team": "Sourcing"}
# state: one home, facts.state_of (rules loan_screen.state_by_county, then state_by_metro)
# the email field takes only facts.email_ok emails: untagged or "(deliverable)" (any other tag = not for the email field)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


# ---------------------------------------------------------------- ledger
def ledger():
    """{key: newest row}."""
    out = {}
    for r in rd(LEDGER):
        out[r["key"]] = r
    return out


def migrate():
    """One time (2026-12-10): the ledger header gains op and person_id; every row keeps its values."""
    if not os.path.exists(LEDGER):
        return
    with open(LEDGER, newline="", encoding="utf-8") as f:
        head = next(csv.reader(f), [])
    if head != LEDGER_COLS:
        rows = rd(LEDGER)
        with open(LEDGER, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=LEDGER_COLS)
            w.writeheader()
            w.writerows({c: r.get(c, "") or "" for c in LEDGER_COLS} for r in rows)


def append(row):
    migrate()
    new = not os.path.exists(LEDGER)
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LEDGER_COLS)
        if new:
            w.writeheader()
        w.writerow({c: row.get(c, "") for c in LEDGER_COLS})


# ---------------------------------------------------------------- inputs (data files, not the rendered page)
def key_of(builder):
    return REG.resolve(builder) or "n:" + REG.norm(builder)


def picks(date):
    p = os.path.join(ROOT, "runs", date, "launch", "picks.json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    d = d.get("docs", d) if isinstance(d, dict) else d
    return {(x.get("data") or x).get("builder"): (x.get("data") or x) for x in d}


def split(v):
    return [x.strip() for x in re.split(r";|\s/\s|,\s*(?=\S+@|\+?\d)", v or "") if x.strip()]


def contact_props(name, title, phones, emails, source):
    """HubSpot contact properties under the field policy: phone with its type; only an untagged or deliverable email in
    the email field; every other email and the source go in a note. -> (props, held_reason)."""
    # a redaction token is never a value: the repo copy of a contact file holds tokens, the private full copy the values.
    # A plan built without the full copy drops the token here, so a token can never be written to HubSpot (2026-12-25)
    tokens = any(PII.TOKEN.search(x) for x in split(phones) + split(emails))
    phones = " / ".join(x for x in split(phones) if not PII.TOKEN.search(x))
    emails = " / ".join(x for x in split(emails) if not PII.TOKEN.search(x))
    first, _, last = (name or "").strip().partition(" ")
    good = [re.sub(r"\s*\(.*?\)", "", e) for e in split(emails) if F.email_ok(e)]
    other = [e for e in split(emails) if not F.email_ok(e)]
    ph = split(phones)
    props = {"firstname": first, "lastname": last, "jobtitle": (title or "")[:100], **CONTACT_DEFAULTS}
    if ph:
        props["phone"] = re.sub(r"\s*\(.*?\)", "", ph[0])
        if len(ph) > 1:
            props["mobilephone"] = re.sub(r"\s*\(.*?\)", "", ph[1])
    if good:
        props["email"] = good[0]
    note = f"Source: {source}." + (f" Unverified emails: {'; '.join(other)}." if other else "")
    if ph and not good:   # Ryan, 2026-12-14: "just make sure the rep knows its only a phone #"
        note = "PHONE ONLY: no good email on record; ask for one on the call. " + note
    # Ryan, 2026-12-25: a phone-only contact is written, flagged PHONE ONLY (rules intake.placement.phone_only_ok); HubSpot
    # takes a contact without an email, and the live duplicate search then matches on name and phone
    held = "" if good or (ph and PHONE_ONLY_OK) else "no deliverable email and no phone: contact held (the county record or a lead upload)"
    if tokens:   # never a partial write: a contact with a tokenized email must not be written as phone only
        held = "contact values are tokens in this checkout: read the real values (private copy, Market Data or Elementix), then plan again"
    return props, note, held


_TMAP = {}


def token_values():
    """{token: value} from the D-083 tables in this checkout (Keenan's contacts: data/market-data, data/master-leads,
    data/workbook), built once, in memory. A cloud container has no private copy of a run's contact files, so the repo
    copy holds tokens; this turns Keenan's back into values at plan time (trunk, 2026-12-25). A paid Elementix contact is
    not in those tables: its token stays, and the plan says to re-read the unlocked person."""
    if not _TMAP:
        import glob
        ps = [os.path.join(ROOT, "data", "market-data", "market.csv"), os.path.join(ROOT, "data", "master-leads", "leads.csv")] \
            + sorted(glob.glob(os.path.join(ROOT, "data", "workbook", "*", "*.csv")))
        _TMAP.update(PII.token_map([p for p in ps if os.path.exists(p)]) or {"": ""})
    return _TMAP


def contacts_for(builder, site_code):
    """Keenan's contacts for a loaded lead (new-leads-contacts.csv) or one waiting at the Pool's HubSpot gate
    (hubspot-pending.csv, D-035)."""
    out = []
    for r in rd(PII.full_path(os.path.join(ROOT, "runs", DATE, "new-leads-contacts.csv"))) + rd(PII.full_path(os.path.join(ROOT, "runs", DATE, "hubspot-pending.csv"))):
        if r.get("site_code") == site_code or r.get("builder") == builder:
            src = "Elementix" if "Elementix" in (r.get("builder_basis") or "") else "Keenan's lead tab"
            for n in "12":
                if (r.get(f"contact_{n}_name") or "").strip():
                    tm = token_values()
                    ph_, em_ = PII.restore(r.get(f"contact_{n}_phones"), tm), PII.restore(r.get(f"contact_{n}_emails"), tm)
                    props, note, held = contact_props(r[f"contact_{n}_name"], r.get(f"contact_{n}_title"), ph_, em_, f"{src}, {DATE}")
                    if PII.TOKEN.search(ph_ + " " + em_) and not (props.get("phone") or props.get("email")):
                        # a value this checkout cannot restore (a paid Elementix contact): never a partial or empty write
                        pid = (re.search(r"/(?:person|people)/([0-9a-f-]{8,})", r.get("elementix_url") or "") or [None, ""])[1]
                        out.append({"properties": props, "note": note, "held": "contact value not in this checkout: re-read the unlocked person"
                                    + (f" {pid}" if pid else "") + " from Elementix (get_contact_info, no new credit), write runs/<date>/lead-contacts-elementix.csv, then plan again"})
                    elif props.get("phone") or props.get("email"):
                        out.append({"properties": props, "note": note, "held": held})
            break
    return out


def company_name(builder, entity=""):
    """The board name without its bracketed note; a family label ("Famori family (Videlle Builders LLC)") takes the
    company in the brackets."""
    m = re.search(r"\(([^)]*)\)", entity or builder)
    if re.search(r"\bfamily\b", builder, re.I) and m:
        return m.group(1).strip()
    return re.sub(r"\s*\(.*?\)", "", builder).split(" / ")[0].strip()   # "A / B": two names for one builder, the first


def gate(row, pick, in_hubspot, addr, led):
    """-> (status, why)."""
    why = []
    if led and led.get("status") in OPEN:
        why.append(f"already in the ledger ({led['status']} {led.get('company_id', '')})")
    if in_hubspot:
        why.append("already in HubSpot")
    if not (pick and pick.get("released_at") and pick.get("pick") in ("Ben", "Mike")):
        why.append("not released by Ryan")
    if not row:
        why.append("not on today's Call List")
    else:
        if not (row.get("project") and STAGES.search(row.get("type", ""))):
            why.append("no target project at a plan or plat stage")
        # build_call_list writes "no" for a project never screened (check_run: "ranked but never loan-screened"); only a
        # screened result passes: yes, unsure (a loan found, kind unread) or no data (Wake County)
        if (row.get("loan_screened") or "").strip().lower() in ("", "no", "no entity"):
            why.append("loan check not run")
        if re.search(r"plat recorded", row.get("type", ""), re.I) and (addr or {}).get("verdict") != "pass":
            why.append("platted: address not checked yet" if not addr else f"platted: address check {addr.get('verdict')}")
    return ("ready", "") if not why else ("blocked", "; ".join(why))


def address_checks(date):
    """{builder key or name: {"verdict": pass / fail / unknown}} from gate 3 on the builder's leads (newest leads.json on or
    before date); a pass on any of its leads counts (the engine decides: verify_rule.theirs)."""
    import glob
    ps = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "leads.json")) if x.split(os.sep)[-2] <= date)
    out = {}
    for x in (json.load(open(ps[-1], encoding="utf-8")).get("leads", []) if ps else []):
        v = ((x.get("gates") or {}).get("theirs") or {}).get("result")
        for k in filter(None, (x.get("builder_id"), x.get("builder"))):
            if v and (k not in out or v == "pass"):
                out[k] = {"verdict": v}
    return out


def plan(date):
    """The ops HubSpot needs (scripts/hubspot_sync.py: one reconcile; paid contacts, release creates, release owners)."""
    import hubspot_sync as HS
    return HS.plan(date)


def intent(date, k):
    led = ledger().get(k)
    if led and led["status"] in OPEN:
        print(f"REFUSED: {k} is already {led['status']} ({led.get('company_id', '')}); resume from that, do not create again")
        return 1
    pl = {r["key"]: r for r in json.load(open(os.path.join(ROOT, "runs", date, "hubspot-creates.json"), encoding="utf-8"))["rows"]}
    r = pl.get(k)
    if not r or r["status"] != "ready":
        print(f"REFUSED: {k} is not ready in today's plan ({(r or {}).get('why', 'not planned')})")
        return 1
    append({"time_utc": now(), "key": k, "builder": r["builder"], "status": "intent", "owner_id": r.get("owner_id", ""),
            "company_id": r.get("company_id", ""), "op": r.get("op", ""), "person_id": r.get("person_id", ""), "lead_id": r.get("lead_id", ""),
            "note": f"{r.get('op', 'create')}: live duplicate search to run, then write; plan {date}"})
    print(f"intent logged: {k} {r['builder']}")
    return 0


def record(date, k, status, cid="", contact_ids="", note="", lead_id=""):
    prev = ledger().get(k)
    if not prev:
        print(f"REFUSED: no intent row for {k}")
        return 1
    op = prev.get("op", "")
    if status in ("created", "linked") and not (cid or prev.get("company_id")):
        print("REFUSED: --company-id is required")
        return 1
    if status == "created" and op == "create_contact" and not contact_ids:
        print("REFUSED: --contact-ids is required for a contact")
        return 1
    if status in ("created", "linked") and op == "create_lead" and not (lead_id or prev.get("lead_id")):
        print("REFUSED: --lead-id is required for a Lead")
        return 1
    append({"time_utc": now(), "key": k, "builder": prev["builder"], "status": status, "company_id": cid or prev.get("company_id", ""),
            "contact_ids": contact_ids or prev.get("contact_ids", ""), "owner_id": prev.get("owner_id", ""), "note": note,
            "op": op, "person_id": prev.get("person_id", ""), "lead_id": lead_id or prev.get("lead_id", "")})
    if status == "created" and op == "create_company":   # its contacts went in the same call: each contact key is done too
        pp = os.path.join(ROOT, "runs", date, "hubspot-creates.json")
        pl = {r["key"]: r for r in (json.load(open(pp, encoding="utf-8"))["rows"] if os.path.exists(pp) else [])}
        ids = [x for x in (contact_ids or "").split(",") if x]
        for i, c in enumerate((pl.get(k) or {}).get("contacts") or []):
            if not (i < len(ids) and ids[i]):
                continue   # a contact the create did not write stays open (2026-12-10: contacts still need an owner)
            append({"time_utc": now(), "key": c["key"], "builder": prev["builder"], "status": "created", "company_id": cid,
                    "contact_ids": ids[i] if i < len(ids) else "", "op": "create_contact", "person_id": c.get("person_id", ""),
                    "note": f"created with company {cid}"})
    if status in ("created", "linked") and op in ("", "create_company"):
        rows = [r for r in REG.load_lookup() if not (r["builder"] == prev["builder"] and r.get("verdict") == "none")]
        rows.append({"builder": prev["builder"], "company_id": cid, "company_name": prev["builder"], "domain": "",
                     "owner_id": prev.get("owner_id", ""), "created": date if status == "created" else "", "last_activity": "",
                     "verdict": "chosen", "checked_on": date, "source": "created on release" if status == "created" else "linked on release"})
        with open(REG.LOOKUP, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=REG.LOOKUP_COLS); w.writeheader(); w.writerows(rows)
        REG.build(date)
    print(f"{k} {prev['builder']}: {status} {cid}")
    return 0


def self_test():
    rel = {"pick": "Ben", "released_at": "2026-12-07T20:54:26Z"}
    row = {"project": "P", "type": "plan filed", "loan_screened": "yes"}
    props, note, held = contact_props("Craig Weinstock", "MM", "713-555-0103 (mobile); 713-555-0104 (mobile)",
                                      "cw@att.test (risky); cw@nov.test (work at NOV, not the builder)", "Elementix")
    props2, _, held2 = contact_props("Sandra Soto", "Mgr", "713-555-0105 (mobile)", "s@hotmail.test (deliverable)", "Elementix")
    ok = [gate(row, rel, False, None, None)[0] == "ready",
          "address" in gate({**row, "type": "plat recorded"}, rel, False, None, None)[1],
          gate({**row, "type": "plat recorded"}, rel, False, {"verdict": "pass"}, None)[0] == "ready",
          "loan check" in gate({**row, "loan_screened": ""}, rel, False, None, None)[1],
          "released" in gate(row, {"pick": "Ben"}, False, None, None)[1],
          "already in HubSpot" in gate(row, rel, True, None, None)[1],
          "ledger" in gate(row, rel, False, None, {"status": "intent"})[1],
          gate(row, rel, False, None, {"status": "failed"})[0] == "ready",
          # Ryan, 2026-12-25: phone only is written, flagged; nothing to reach the person by is still held
          "email" not in props and not held and props["phone"] == "713-555-0103" and "risky" in note and note.startswith("PHONE ONLY"),
          bool(contact_props("No Reach", "MM", "", "nr@att.test (risky)", "Elementix")[2]),
          props2.get("email") == "s@hotmail.test" and not held2,
          # a redaction token is never written: a tokens-only plan holds the contact
          bool(contact_props("Tok En", "MM", "[phone:0123456789abcdef]", "[email:x.test:0123456789abcdef]", "Elementix")[2]),
          "email" not in contact_props("Tok En", "MM", "713-555-0106", "[email:x.test:0123456789abcdef]", "Elementix")[0],
          "tokens" in contact_props("Tok En", "MM", "713-555-0106", "[email:x.test:0123456789abcdef]", "Elementix")[2],
          company_name("Famori family", "Famori family (Videlle Builders LLC)") == "Videlle Builders LLC",
          company_name("W & W Builders (Craig Weinstock)") == "W & W Builders",
          company_name("MX4 Real Estate & Investments Group / MX4 Construction") == "MX4 Real Estate & Investments Group",
          split("9193678615 / 9199203573") == ["9193678615", "9199203573"]]
    # plan-time restore (2026-12-25): a token the D-083 tables know becomes its value; one they do not know holds the
    # contact with the re-read instruction, never a partial write
    global DATE, rd
    d0, rd0, tm0 = DATE, rd, dict(_TMAP)
    try:
        DATE = "2099-01-01"
        _TMAP.clear(); _TMAP.update({"[phone:" + PII.vhash("713-555-0142") + "]": "713-555-0142"})
        known = {"builder": "T Homes", "site_code": "S1", "contact_1_name": "Ann Lee", "contact_1_phones": "[phone:" + PII.vhash("713-555-0142") + "]",
                 "contact_1_emails": "", "builder_basis": "", "elementix_url": ""}
        paid = {"builder": "U Homes", "site_code": "S2", "contact_1_name": "Bo Ray", "contact_1_phones": "[phone:0123456789abcdef]",
                "contact_1_emails": "[email:x.test:0123456789abcdef]", "builder_basis": "Elementix officer", "elementix_url": "https://app.elementix.com/person/0a1b2c3d-0000"}
        rd = lambda p: [known, paid] if p.endswith("new-leads-contacts.csv") else []
        k_, p_ = contacts_for("T Homes", "S1"), contacts_for("U Homes", "S2")
        ok += [len(k_) == 1 and k_[0]["properties"].get("phone") == "713-555-0142" and not k_[0]["held"],
               len(p_) == 1 and "re-read the unlocked person 0a1b2c3d-0000" in p_[0]["held"] and "phone" not in p_[0]["properties"]]
    finally:
        DATE, rd = d0, rd0
        _TMAP.clear(); _TMAP.update(tm0)
    print("release-creates self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


DATE = ""
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--key"); ap.add_argument("--status", choices=["created", "linked", "verified", "failed"])
    ap.add_argument("--company-id", default=""); ap.add_argument("--contact-ids", default=""); ap.add_argument("--note", default="")
    ap.add_argument("--lead-id", default="")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--intent", action="store_true")
    g.add_argument("--record", action="store_true"); g.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    if a.plan:
        sys.exit(plan(a.date))
    if a.intent:
        sys.exit(intent(a.date, a.key))
    sys.exit(record(a.date, a.key, a.status, a.company_id, a.contact_ids, a.note, a.lead_id))
