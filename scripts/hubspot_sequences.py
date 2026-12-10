#!/usr/bin/env python3 -I
"""Prepare and (only when enabled) apply each rep's HubSpot Loop sequence writes.

Ground rule 2: agents write to HubSpot ONLY for a rep's own Loop sequence (steps and
messages from the rep's dashboard, enrolling that rep's Loop builders, and the Loop company
fields). Nothing is written before Ron grants permissions. Never contacts anyone: sequence
steps are manual tasks; the rep sends.

Subcommands (stdlib only: urllib, json):
  build  --rep ben --messages messages_ben.json --state rough-state.json --out-dir DIR
         [--contacts contacts.json] [--date YYYY-MM-DD]
         Writes spec.json, enrollments.json, property-updates.json, validation.md. No network.
  diff   same inputs; compares with the last applied spec (runs/*/sequences/<rep>/applied.json)
         and prints only what would change. No network.
  apply  build + diff, then writes. OFF unless ALL of: --apply, env HUBSPOT_SEQUENCES_TOKEN,
         rules hubspot.sequences_enabled == true, validation clean. The first apply for a rep
         must be --test-one (that rep's sequence + ONE builder). Full apply is refused until
         an applied.json from a test-one exists for that rep.

contacts.json (optional): {"<company_id>": {"contact_id": "...", "firstname": "...", "email": "..."}}
  one primary contact per builder (from the skip tracer / Ron's load). A builder with no
  contact is listed as blocked, never enrolled.
messages json (read back from the dashboard, README rep-dashboard):
  {"rep","ownerId","texts":{"e1a","e1b","e2a","e2b","e3","vm"} (an older single "e2" fills both 2A and 2B),"savedAt","rev"}; each text is a body string
  or {"subject","body"}. Missing messages fall back to the approved defaults below.

EVERY endpoint and body field below is UNVERIFIED: confirm against developers.hubspot.com
before first apply (the docs host is blocked from the build environment).
"""
import argparse, glob, json, os, re, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, "rules", "prioritization.json")
API = "https://api.hubapi.com"
TOKEN_ENV = "HUBSPOT_SEQUENCES_TOKEN"

# UNVERIFIED: confirm against developers.hubspot.com before first apply (all four paths).
EP_SEQUENCES = "/automation/sequences/2026-09/serviceaccounts/sequences"      # POST create, PUT /<id> update
EP_ENROLL = "/automation/sequences/2026-09/enrollments"                        # POST; alt v4: /automation/v4/sequences/enrollments
EP_ENROLL_V4_ALT = "/automation/v4/sequences/enrollments"
EP_COMPANIES_BATCH = "/crm/v3/objects/companies/batch/update"                  # POST {"inputs":[{"id","properties"}]}

# Steps come from the Loop's one definition (rules "loop", read through scripts/loop.py), never a copy here
# (Ryan, 2026-12-10, systems-engineer change S5: "A"). Only live rep steps become sequence steps; the CEO reply
# stays out while its step is live=false (Ron's item 7).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop as loopdef


def loop_steps(loop=None):
    """[(sequence step n, kind, business day, loop step, email ordinal or None)] from the live rep steps of the Loop."""
    loop = loop or loopdef.definition()
    out, emails = [], 0
    for st in loop["arms"]["loop"]["steps"]:
        if not st.get("live", True) or st.get("owner") != "rep":
            continue
        e = None
        if st["kind"] == "email":
            emails += 1
            e = emails
        out.append((len(out) + 1, st["kind"], st["day"], st["step"], e))
    return out
TASK_NOTE = "Mention the filing: see the company field Filing to mention. Log the call with a disposition."
EMAIL_NOTE = "Manual email, not automated: read the template, edit if needed, mention the filing, send from HubSpot."
SEQ_SETTINGS = {  # UNVERIFIED field names
    "unenrollOnReply": True, "unenrollOnMeetingBooked": True, "applyToAllContactsAtCompany": True,
    "businessDaysOnly": True, "taskQueue": "The Loop",
    # Ryan, 2026-12-02 ("6. on"): each call step pauses the sequence until its task is completed, so the next email never
    # goes out before the call is made.
    "pauseUntilCallTaskCompleted": True,
}

# Approved defaults (runs/2026-11-28/loop-email-templates.html).
DEFAULTS = {
    "e1a": {"subject": "{{company.project_name}}", "body": (
        "Hi {{contact.firstname}},\n\nI noticed the {{company.filing_to_mention}} for {{company.project_name}}. Congrats. "
        "We just structured a deal with a project similar to yours: [Rep: one real Avenue One deal like theirs, and what's similar: "
        "lots, market, product. No real match? Delete this sentence.]\n\n"
        "Avenue One has originated over $3Bn of assets. We connect regional and local homebuilders directly with the institutional "
        "capital behind the lenders you know.\n\nWorth a quick call to compare notes on how you're funding the homes?\n\n"
        "Thanks,\n{{sender.firstname}}")},
    "e1b": {"subject": "{{company.project_name}}", "body": (
        "Hi {{contact.firstname}},\n\nAs you develop {{company.project_name}}, we just structured a deal with a project similar to yours: "
        "[Rep: one real Avenue One deal like theirs, and what's similar: lots, market, product. No real match? Delete this sentence.]\n\n"
        "Avenue One has originated over $3Bn of assets. We connect regional and local homebuilders directly with the institutional "
        "capital behind the lenders you know.\n\nWorth a quick call to compare notes on how you're funding the roads, utilities and homes?\n\n"
        "Thanks,\n{{sender.firstname}}")},
    # Emails 2 and 3: the 2026-11-30 add-value rewrite (Ryan, 2026-12-01: "B. Part of the sequence is calling, so the Rep
    # needs to have a dashboard that tells them that."; runs/2026-11-30/loop-emails/emails-2-3-draft.md). 2A's
    # "one facility can sit across the lots" line is confirmed (Ryan, 2026-12-02: "a", our capital can fund it).
    "e2a": {"subject": "One idea for {{company.project_name}}", "body": (
        "Hi {{contact.firstname}},\n\nNo reply needed. One idea as you plan the next starts at {{company.project_name}}:\n\n"
        "Many builders fund homes one loan at a time. It doesn't have to work that way. One facility can sit across the lots, "
        "so a start isn't waiting on a new loan.\n\n"
        "[Rep: one line on a real Avenue One deal set up this way. No real match? Delete this line.]\n\n"
        "{{sender.firstname}}")},
    "e2b": {"subject": "One idea for {{company.project_name}}", "body": (
        "Hi {{contact.firstname}},\n\nNo reply needed. One idea as you plan {{company.project_name}}:\n\n"
        "Land, development and construction can sit in one loan instead of three. Builders often sort that out before the plan "
        "is approved, not after.\n\n"
        "[Rep: one line on a real Avenue One deal set up this way. No real match? Delete this line.]\n\n"
        "{{sender.firstname}}")},
    "e3": {"subject": "{{company.project_name}}: now or later?", "body": (
        "Hi {{contact.firstname}},\n\nIs a conversation about funding {{company.project_name}} worth having now, later "
        "(say [Rep: month]), or not at all?\n\nOne word is plenty. Either way this is my last note for now, and the door is open "
        "whenever it's useful.\n\nAll the best with it,\n{{sender.firstname}}")},
    "vm": {"subject": "", "body": (
        "Hi {{contact.firstname}}, it's {{sender.firstname}} from Avenue One, calling about {{company.project_name}}. "
        "I'll send a short note so you can reply whenever suits you. Thanks.")},
}
REQUIRED_TOKENS = {  # message -> tokens that must appear in subject+body
    "e1a": ["{{contact.firstname}}", "{{company.project_name}}", "{{company.filing_to_mention}}", "{{sender.firstname}}"],
    "e1b": ["{{contact.firstname}}", "{{company.project_name}}", "{{sender.firstname}}"],
    "e2a": ["{{contact.firstname}}", "{{company.project_name}}", "{{sender.firstname}}"],
    "e2b": ["{{contact.firstname}}", "{{company.project_name}}", "{{sender.firstname}}"],
    "e3": ["{{contact.firstname}}", "{{company.project_name}}", "{{sender.firstname}}"],
    "vm": ["{{contact.firstname}}", "{{company.project_name}}", "{{sender.firstname}}"],
}
TAGLINE = re.compile(r"\$3\s?bn", re.I)
RATE = re.compile(r"(\d+(\.\d+)?\s?%|basis points?|\bbps\b|\bapr\b|\binterest rate|\bas low as\b|\bguarantee[sd]?\b|\bpre-?approved?\b|\bfixed rate\b|\bat \d+(\.\d+)? ?percent)", re.I)
INTERNAL = re.compile(r"\b(the rough|rough|corral|loop|control)\b", re.I)
TOKEN_RE = re.compile(r"\{\{\s*([a-z_]+\.[a-z_]+)\s*\}\}")
KNOWN_TOKENS = {"contact.firstname", "company.name", "company.project_name", "company.filing_to_mention", "sender.firstname"}
PLACEHOLDER = re.compile(r"\[Rep:[^\]]*\]")


def load_rules():
    return json.load(open(RULES, encoding="utf-8"))


def norm_msg(v, default):
    if v is None:
        return dict(default), True
    if isinstance(v, str):
        return {"subject": default["subject"], "body": v}, False
    return {"subject": v.get("subject", default["subject"]), "body": v.get("body", "")}, False


def resolve_messages(path):
    saved = {}
    meta = {"source": "defaults (no saved messages)", "rev": None, "savedAt": None}
    if path:
        d = json.load(open(path, encoding="utf-8"))
        saved = d.get("texts", {})
        meta = {"source": "rep's saved messages", "rev": d.get("rev"), "savedAt": d.get("savedAt")}
    msgs, defaulted = {}, []
    for k, dflt in DEFAULTS.items():
        v = saved.get(k) if k in saved else (saved.get("e2") if k in ("e2a", "e2b") else None)  # older saves had one e2
        msgs[k], was_default = norm_msg(v, dflt)
        if was_default:
            defaulted.append(k)
    return msgs, defaulted, meta


def validate(msgs):
    errs, warns = [], []
    for k, m in msgs.items():
        text = m["subject"] + "\n" + m["body"]
        for t in REQUIRED_TOKENS[k]:
            if t not in text:
                errs.append(f"{k}: required token {t} missing")
        for t in TOKEN_RE.findall(text):
            if t not in KNOWN_TOKENS:
                errs.append(f"{k}: unknown token {{{{{t}}}}}")
        has_tag = bool(TAGLINE.search(text))
        if k in ("e1a", "e1b") and not has_tag:
            errs.append(f"{k}: the $3Bn tagline must be in Email 1")
        if k not in ("e1a", "e1b") and has_tag:
            errs.append(f"{k}: the $3Bn tagline is allowed in Email 1 only")
        for m_ in RATE.finditer(text):
            errs.append(f"{k}: rate or term promise wording '{m_.group(0)}'")
        for m_ in INTERNAL.finditer(text):
            errs.append(f"{k}: internal term '{m_.group(0)}' in builder-facing text")
        if PLACEHOLDER.search(text):
            warns.append(f"{k}: bracketed [Rep: ...] comparable placeholder still present (manual email: rep fills or deletes it before sending)")
        if k in ("e2a", "e2b") and len(m["body"].split()) >= 90:
            warns.append(f"{k}: over the 90-word guide")
        if k == "e3" and len(m["body"].split()) >= 70:
            warns.append("e3: over the 70-word guide")
    return errs, warns


def build_spec(rep, msgs, meta, defaulted, senders):
    first = rep.capitalize()
    steps = []
    live = loop_steps()
    last_email = max((e for *_, e in live if e), default=None)
    for n, kind, day, loop_step, e in live:
        s = {"step": n, "loop_step": loop_step, "type": "call_task" if kind == "call" else "manual_email_task", "delay_business_days": day,
             "task_note": TASK_NOTE if kind == "call" else EMAIL_NOTE,
             "pause_until_task_completed": kind == "call"}   # Ryan, 2026-12-02: "on"
        if kind == "email":
            if e == 1:
                s["templates"] = {"plat recorded": msgs["e1a"], "plan filed": msgs["e1b"]}
                s["template_choice"] = "1A if Call List type is plat recorded, 1B if plan filed (company Project stage / row type)"
            elif e == 2:
                s["templates"] = {"plat recorded": msgs["e2a"], "plan filed": msgs["e2b"]}
                s["template_choice"] = "2A if plat recorded, 2B if plan filed (same rule as Email 1)"
            elif e == 3:
                s["template"] = msgs["e3"]
            if e == last_email:
                s["closes_loop"] = True
        else:
            s["voicemail_followup"] = msgs["vm"]["body"]
        steps.append(s)
    return {
        "name": f"The Loop – {first}",
        "rep": rep,
        "sender_email": senders.get(rep),
        "settings": SEQ_SETTINGS,
        "steps": steps,
        "reply_window_days": "15-20: no new tasks; a reply still unenrolls",
        "messages_source": meta,
        "default_messages_used": defaulted,
    }


def month_name(iso):
    names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    try:
        return names[int(iso[5:7]) - 1]
    except (ValueError, IndexError, TypeError):
        return None


def build_enrollments(rep, state, contacts, props, senders, date):
    r = state["reps"].get(rep)
    if not r:
        raise SystemExit(f"rep {rep} not in rough-state.json")
    d = date or state["date"]
    enroll, blocked, updates = [], [], []
    sender = senders.get(rep)
    for s in r["slots"]:
        if s.get("status") != "filled" or s.get("arm") != "loop" or s.get("entered") != d:
            continue  # Control builders are never enrolled; only newly entered Loop builders
        cid = s.get("company_id")
        c = (contacts or {}).get(cid or "")
        reasons = []
        if not cid:
            reasons.append("company id not on record")
        if not c or not c.get("contact_id"):
            reasons.append("primary contact not on record (skip tracer / Ron's load)")
        if not sender:
            reasons.append("rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)")
        month = month_name(s.get("filed") or "")
        filing = f"{s['type']} in {month}" if s.get("type") and month else None
        if not filing:
            reasons.append("filing to mention not on record (type or filed date missing)")
        row = {"builder": s["builder"], "company_id": cid, "site_code": s.get("site_code"), "loop_start": s.get("loop_start"),
               "contact_id": (c or {}).get("contact_id"), "sender_email": sender, "project": s.get("project"),
               "filing_to_mention": filing, "type": s.get("type")}
        if reasons:
            blocked.append({**row, "blocked_because": reasons})
            continue
        enroll.append(row)
        updates.append({"id": cid, "properties": {
            props["loop_arm"]: "Loop", props["loop_start_date"]: s.get("loop_start"),
            props["project_name"]: s.get("project"), props["filing_to_mention"]: filing}, "builder": s["builder"]})
    return enroll, blocked, updates


def last_applied(rep, before_date):
    paths = sorted(glob.glob(os.path.join(ROOT, "runs", "*", "sequences", rep, "applied.json")))
    paths = [p for p in paths if p.split(os.sep)[-4] <= before_date]
    return (json.load(open(paths[-1], encoding="utf-8")), paths[-1]) if paths else (None, None)


def diff(spec, enroll, updates, prev):
    out = []
    if not prev:
        out.append("no earlier applied spec: everything below is new")
        out.append(f"CREATE sequence '{spec['name']}' with {len(spec['steps'])} steps")
        prev = {"spec": {"steps": [], "name": None}, "enrolled_company_ids": [], "property_updates": {}}
    ps = prev["spec"]
    if ps.get("name") and ps["name"] != spec["name"]:
        out.append(f"RENAME sequence '{ps['name']}' -> '{spec['name']}'")
    if ps.get("settings") is not None and ps["settings"] != spec["settings"]:
        out.append("CHANGE sequence settings")
    old = {s["step"]: s for s in ps.get("steps", [])}
    for s in spec["steps"]:
        o = old.get(s["step"])
        if o is None:
            if ps.get("steps"):
                out.append(f"ADD step {s['step']}")
        elif o != s:
            for k in sorted(set(o) | set(s)):
                if o.get(k) != s.get(k):
                    out.append(f"CHANGE step {s['step']} {k}: {json.dumps(o.get(k))[:90]} -> {json.dumps(s.get(k))[:90]}")
    done = set(prev.get("enrolled_company_ids", []))
    for e in enroll:
        if e["company_id"] not in done:
            out.append(f"ENROLL {e['builder']} (company {e['company_id']}, contact {e['contact_id']})")
    for u in updates:
        if prev.get("property_updates", {}).get(u["id"]) != u["properties"]:
            out.append(f"SET company properties for {u['builder']}: {json.dumps(u['properties'])}")
    if len(out) == 0 or (len(out) == 1 and out[0].startswith("no earlier")):
        pass
    return out or ["no changes since the last applied spec"]


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def prepare(a, rules):
    msgs, defaulted, meta = resolve_messages(a.messages)
    errs, warns = validate(msgs)
    props = rules["hubspot"]["properties"]
    senders = rules["hubspot"].get("sequences", {}).get("sender_emails", {})
    state = json.load(open(a.state, encoding="utf-8"))
    contacts = json.load(open(a.contacts, encoding="utf-8")) if a.contacts else {}
    spec = build_spec(a.rep, msgs, meta, defaulted, senders)
    enroll, blocked, updates = build_enrollments(a.rep, state, contacts, props, senders, a.date)
    if not a.contacts:
        warns.append("no --contacts file: no builder has a primary contact, so none can be enrolled")
    return spec, enroll, blocked, updates, errs, warns, state


def write_outputs(a, spec, enroll, blocked, updates, errs, warns, state):
    d = a.out_dir
    write_json(os.path.join(d, "spec.json"), spec)
    write_json(os.path.join(d, "enrollments.json"), {"enroll": enroll, "blocked": blocked})
    write_json(os.path.join(d, "property-updates.json"), {"inputs": updates})
    lines = [f"# Sequence validation: {spec['name']}", "", f"Rough state date: {state['date']}. Messages: {spec['messages_source']['source']}."
             + (f" Defaults used for: {', '.join(spec['default_messages_used'])}." if spec["default_messages_used"] else ""), "",
             "Result: " + ("FAIL" if errs else "PASS (no errors)"), ""]
    lines += ["## Errors (apply is refused)"] + ([f"- {e}" for e in errs] or ["- none"])
    lines += ["", "## Warnings"] + ([f"- {w}" for w in warns] or ["- none"])
    lines += ["", "## Checks run", "- all required tokens present per message; only known tokens used",
              "- $3Bn tagline in Email 1 (1A and 1B) only", "- no rate, term or approval promises", "- no internal terms (The Rough, Corral, Loop, Control) in builder-facing text",
              "", f"## Enrollment: {len(enroll)} ready, {len(blocked)} blocked", ""]
    for b in blocked:
        lines.append(f"- {b['builder']}: " + "; ".join(b["blocked_because"]))
    lines += ["", "Nothing was sent or written to HubSpot. Endpoints and fields are UNVERIFIED (see script header)."]
    open(os.path.join(d, "validation.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


def http(method, path, body, token):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method=method,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HubSpot {method} {path} failed: {e.code} {e.read()[:300].decode('utf-8', 'replace')}")


def apply_writes(a, rules, spec, enroll, updates, errs, date):
    if not a.apply:
        raise SystemExit("apply is OFF: pass --apply")
    token = os.environ.get(TOKEN_ENV)
    if not token:
        raise SystemExit(f"apply refused: environment variable {TOKEN_ENV} is not set")
    if rules["hubspot"].get("sequences_enabled") is not True:
        raise SystemExit("apply refused: rules hubspot.sequences_enabled is not true (Ryan switches it on after Ron grants permissions)")
    if errs:
        raise SystemExit("apply refused: validation errors, see validation.md")
    prev, _ = last_applied(a.rep, date)
    if not a.test_one and not (prev and prev.get("test_one")):
        raise SystemExit(f"apply refused: the first apply for {a.rep} must be --test-one (one sequence, one builder) and be confirmed in HubSpot by Ron")
    if a.test_one:
        enroll = enroll[:1]
        updates = [u for u in updates if enroll and u["id"] == enroll[0]["company_id"]]
    # UNVERIFIED: body shape for create/update. Confirm against developers.hubspot.com before first apply.
    seq_id = (prev or {}).get("sequence_id")
    # Ryan 2026-12-01: "The openers can be used as default drafts, but we want the sale reps to be able to adjust them".
    # While the rep edits templates in HubSpot itself, an existing sequence is never rewritten: our defaults load once,
    # at creation. --rewrite-sequence (only when the rep's own dashboard is the source again) is the one way to PUT.
    if seq_id:
        if a.rewrite_sequence:
            http("PUT", f"{EP_SEQUENCES}/{seq_id}", spec, token)
        else:
            print(f"sequence {seq_id} exists: left as the rep has it (no --rewrite-sequence); enrolling only")
    else:
        seq_id = (http("POST", EP_SEQUENCES, spec, token) or {}).get("id")
    enrolled = []
    done = set((prev or {}).get("enrolled_company_ids", []))
    for e in enroll:
        if e["company_id"] in done:
            continue
        # UNVERIFIED body: {"sequenceId","contactId","senderEmail"}; v4 alt path EP_ENROLL_V4_ALT.
        http("POST", EP_ENROLL, {"sequenceId": seq_id, "contactId": e["contact_id"], "senderEmail": e["sender_email"]}, token)
        enrolled.append(e["company_id"])
    if updates:
        # UNVERIFIED: batch update body {"inputs":[{"id","properties"}]}.
        http("POST", EP_COMPANIES_BATCH, {"inputs": [{"id": u["id"], "properties": u["properties"]} for u in updates]}, token)
    rec = {"rep": a.rep, "date": date, "test_one": bool(a.test_one) or bool((prev or {}).get("test_one")), "sequence_id": seq_id, "spec": spec,
           "enrolled_company_ids": sorted(done | set(enrolled)), "property_updates": {**(prev or {}).get("property_updates", {}), **{u["id"]: u["properties"] for u in updates}}}
    write_json(os.path.join(a.out_dir, "applied.json"), rec)
    print(f"applied for {a.rep}: sequence {seq_id}, enrolled {len(enrolled)}, company updates {len(updates)}")


def selftest():
    """The spec equals the Loop's live rep steps, day for day; the CEO step stays out while live=false."""
    loop = loopdef.definition()
    want = [(st["kind"], st["day"]) for st in loop["arms"]["loop"]["steps"] if st.get("live", True) and st.get("owner") == "rep"]
    msgs = {k: dict(v) for k, v in DEFAULTS.items()}
    spec = build_spec("ben", msgs, {"source": "test"}, [], {})
    got = [("call" if s["type"] == "call_task" else "email", s["delay_business_days"]) for s in spec["steps"]]
    assert got == want, f"sequence {got} != loop {want}"
    assert spec["steps"][-1].get("closes_loop"), "the last email closes the loop"
    assert sum(1 for s in spec["steps"] if s.get("closes_loop")) == 1
    errs, _ = validate(msgs)
    assert not errs, errs
    print(f"hubspot_sequences self-test: ok ({len(got)} steps = the Loop's live rep steps: " + ", ".join(f"D{d} {k}" for k, d in got) + ")")
    return 0


def main():
    if sys.argv[1:] == ["--test"]:
        return selftest()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["build", "diff", "apply"])
    ap.add_argument("--rep", required=True)
    ap.add_argument("--messages", help="saved messages JSON read back from the dashboard (default: approved defaults)")
    ap.add_argument("--state", required=True, help="rough-state.json")
    ap.add_argument("--contacts")
    ap.add_argument("--date", help="entered-on date to enroll (default: the state's date)")
    ap.add_argument("--out-dir", required=True, help="runs/<date>/sequences/<rep>")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--test-one", action="store_true")
    ap.add_argument("--rewrite-sequence", action="store_true", help="PUT our spec over an existing sequence (overwrites the rep's own template edits)")
    a = ap.parse_args()
    rules = load_rules()
    spec, enroll, blocked, updates, errs, warns, state = prepare(a, rules)
    write_outputs(a, spec, enroll, blocked, updates, errs, warns, state)
    date = a.date or state["date"]
    prev, _ = last_applied(a.rep, date)
    if a.cmd in ("diff", "apply"):
        print("\n".join(diff(spec, enroll, updates, prev)))
    if a.cmd == "build":
        print(f"{a.rep}: spec, {len(enroll)} enrollments ({len(blocked)} blocked), {len(updates)} property updates; validation {'FAIL' if errs else 'PASS'} ({len(warns)} warnings); nothing written to HubSpot")
    if a.cmd == "apply":
        apply_writes(a, rules, spec, enroll, updates, errs, date)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
