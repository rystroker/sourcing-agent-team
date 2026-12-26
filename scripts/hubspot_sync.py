#!/usr/bin/env python3
"""HubSpot sync: one reconcile from what HubSpot should hold to what it holds (Ryan, 2026-12-10: "If the contact has been
Identified, and we've already paid for that contact Info, then It should be stored In HubSpot, no matter whether It's
assigned or not"; "the agent doesn't set the owner field, the allocation release should set the owner").

The repo holds keys and decisions; people's details live in HubSpot. Every write is one op in the ledger
(data/hubspot-writes.csv: ids only, never a phone or email). Ops, smallest set that closes the gap:
  create_company   a builder with a paid contact, or released by Ryan (release gate passes), and no HubSpot company.
                   Owner = the released rep, else blank. Its wanted contacts go in the same call, associated.
  create_contact   a paid contact (or a released builder's contact) not yet on the builder's existing company.
  set_owner        a company this team created with a blank owner, once Ryan releases the builder: owner = that rep.
                   The owner field only, nothing else.
Wanted state:
  - every paid Elementix contact (runs/*/lead-contacts-elementix.csv, a git-ignored working file from 2026-12-10), with
    its key: the Elementix person id when the file carries one, else <lead id>|<slot>;
  - every builder Ryan released to Ben or Mike (runs/<d>/launch/picks.json) that passes release_creates.gate.
What HubSpot has: the ledger (our own writes), company ids on the Call List, the registry lookup and the board pull
(contacts by email and phone, so a contact already there is never written twice).

    python3 -I scripts/hubspot_sync.py --plan --date D      -> runs/D/hubspot-creates.json (the ops; release_creates.py runs them)
    python3 -I scripts/hubspot_sync.py --test
Stdlib only; no connector call."""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import release_creates as RC  # noqa: E402  ledger, contact_props, company_name, gate, picks
import registry as REG  # noqa: E402
import team as TM  # noqa: E402
import facts as F  # noqa: E402

DONE = ("created", "verified", "linked", "owner_set")   # an op in one of these is in HubSpot (owner_set: an owner change on it)
OPEN = RC.OPEN


def _runs(pattern, date):
    return [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern))) if p.split(os.sep)[-2] <= date]


def paid_contacts(date):
    """[(lead id, builder, contact key, name, title, phones, emails, source)] for every Elementix contact we paid for."""
    out, seen = [], set()
    for p in _runs("lead-contacts-elementix.csv", date):
        for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
            for n in "12":
                name = (r.get(f"contact_{n}_name") or "").strip()
                if not name or not ((r.get(f"contact_{n}_phones") or "").strip() or (r.get(f"contact_{n}_emails") or "").strip()):
                    continue
                ck = "c:" + ((r.get(f"contact_{n}_person_id") or "").strip() or f"{r['id']}|{n}")
                if ck in seen:
                    continue
                seen.add(ck)
                out.append({"lead": r["id"], "builder": r.get("builder", ""), "key": ck, "name": name, "title": r.get(f"contact_{n}_title", ""),
                            "phones": r.get(f"contact_{n}_phones", ""), "emails": r.get(f"contact_{n}_emails", ""),
                            "person_id": (r.get(f"contact_{n}_person_id") or "").strip(),
                            "source": f"Elementix contact we paid for ({p.split(os.sep)[-2]})"})
    return out


def ledger_ops():
    """{key: newest ledger row}; a row with no op is a release create from before the sync (company + its contacts)."""
    return RC.ledger()


def company_of(builder, k, L, cl_ids, look, board_ids=None):
    """The builder's HubSpot company id, or '': our own write first, then the registry's pick (registry.best_company: a
    lookup row marked chosen, the rep's record, the latest activity; the Call List id as the hint), then a lookup match."""
    led = L.get(k)
    if led and led.get("status") in DONE and led.get("company_id"):
        return led["company_id"]
    bi = (board_ids or {}).get(k)
    if bi:   # the record the reps work: the one on the board pull
        return bi
    rows = [r for rs in look.values() for r in rs]
    best = REG.best_company(builder, hubspot_id=cl_ids.get(builder) or cl_ids.get(k) or None, lookup=rows)
    if best:
        return best
    for x in look.get(builder, []) + look.get(k, []):
        if x.get("verdict") in ("match", "chosen") and x.get("company_id"):
            return x["company_id"]
    return ""


def board_ids(date):
    """{builder key: HubSpot company id} from the newest board pull (the records the reps work)."""
    bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if x.split(os.sep)[-3] <= date)
    return {RC.key_of(b): str(v["hubspot_company_id"]) for x in bp[-1:] for b, v in json.load(open(x, encoding="utf-8")).items()
            if not b.startswith("_") and isinstance(v, dict) and v.get("hubspot_company_id")}


def board_contacts(date):
    """{company id: set of normalized phones and emails} from the newest board pull: contacts HubSpot already holds."""
    out = {}
    bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if x.split(os.sep)[-3] <= date)
    for x in bp[-1:]:
        for b, v in json.load(open(x, encoding="utf-8")).items():
            if not b.startswith("_") and isinstance(v, dict) and v.get("hubspot_company_id"):
                s = out.setdefault(str(v["hubspot_company_id"]), set())
                for c in v.get("contacts") or []:
                    s |= {_n(c.get("phone")), _n(c.get("email"))} - {""}
    return out


def board_contact_ids(date):
    """{company id: [{id, name, title, phone, email}]} from the newest board pull: the contacts HubSpot holds on each company,
    with their HubSpot ids (pull_board_hubspot.py keeps them from 2026-12-18). A pull from before then has no ids: skipped."""
    out = {}
    bp = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json")) if x.split(os.sep)[-3] <= date)
    for x in bp[-1:]:
        for b, v in json.load(open(x, encoding="utf-8")).items():
            if not b.startswith("_") and isinstance(v, dict) and v.get("hubspot_company_id"):
                cs = [c for c in v.get("contacts") or [] if str(c.get("id") or "").strip()]
                if cs:
                    out.setdefault(str(v["hubspot_company_id"]), []).extend(cs)
    return out


def primary_contact(contacts):
    """The id of the contact the call sheets put first under "Who to call" (callsheet_feed.best_contacts: phone, then a
    deliverable work email, then seniority; a general line or personal email ranks lower), or "" when none has an id."""
    import callsheet_feed as CF
    rows = [(str(c["id"]).strip(), {"firstname": c.get("name", ""), "jobtitle": c.get("title", ""), "phone": c.get("phone", ""),
                                    "email": c.get("email", "")}) for c in contacts or [] if str(c.get("id") or "").strip()]
    best = CF.best_contacts(rows, n=1) if rows else []
    return best[0]["source"].rsplit(" ", 1)[-1] if best else ""


def lead_contact(cid, L, board_ids_):
    """(contact id, where it came from) for a Lead on company cid (D-035): (1) a contact our ledger wrote or linked on it,
    (2) else the primary of the contacts HubSpot already holds on it (the newest board pull), else ("", "")."""
    con = next((x["contact_ids"].split(",")[0] for x in L.values() if x.get("company_id") == cid and x.get("contact_ids")
                and x.get("status") in DONE), "")
    if con:
        return con, "ledger"
    con = primary_contact((board_ids_ or {}).get(cid))
    return (con, "HubSpot board pull") if con else ("", "")


def _n(v):
    v = (v or "").strip().lower()
    d = re.sub(r"\D", "", v)
    return v if "@" in v else (d[-10:] if len(d) >= 10 else "")


def picked_new(builder):
    """True when the sales manager picked "Create new" for this builder (D-108; data/registry/company-picks.csv, written by
    scripts/company_match.py --apply): a possible duplicate the release run found no longer holds the create."""
    p = os.path.join(ROOT, "data", "registry", "company-picks.csv")
    k = RC.key_of(builder)
    return os.path.exists(p) and any(r.get("choice") == "new" and RC.key_of(r.get("builder", "")) == k
                                     for r in csv.DictReader(open(p, encoding="utf-8")))


def held_dupes():
    """{builder: 'company ids (why)'} for pairs scripts/dedupe.py holds and nobody has settled (data/registry)."""
    ev = os.path.join(ROOT, "data", "registry", "dupe-evidence.csv")
    vd = os.path.join(ROOT, "data", "registry", "dupe-verdicts.csv")
    if not os.path.exists(ev):
        return {}
    done = {(r["builder"], r["company_id"]) for r in csv.DictReader(open(vd, encoding="utf-8"))} if os.path.exists(vd) else set()
    out = {}
    for r in csv.DictReader(open(ev, encoding="utf-8")):
        if r.get("action") == "held" and (r["builder"], r["company_id"]) not in done:
            out[r["builder"]] = (out.get(r["builder"], "") + ("; " if r["builder"] in out else "") + f"{r['company_id']} ({r['kind']})")
    return out


def pool_rows(cl):
    """The Allocation list: every Call List builder with a project in its call window (Ryan, 2026-12-10: "I'm trying to
    create a system that adds companies when leads are identified ... create a company without yet allocating to a rep")."""
    held = F.held_by_ryan()   # a held name never gets a HubSpot company (Ryan, 2026-12-01: Rock Service Station)
    return {b: r for b, r in cl.items() if (r.get("call_window") or "") == "in window" and not F.is_held(b, held)}


def pending_rows(date):
    """{builder: {site_code}} for leads waiting at the Pool's HubSpot gate (D-035): newest radar-loaded.json, 'Needs HubSpot'.
    They get their company, contacts and Lead the same way a Pool builder does, so they can enter the Pool."""
    c = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "radar-loaded.json")) if x.split(os.sep)[-2] <= date)
    rows = json.load(open(c[-1], encoding="utf-8")).get("rows", []) if c else []
    out = {(r.get("builder_on_board") or r["builder"]): {"site_code": r.get("site_code", ""), "call_window": "in window"}
           for r in rows if r.get("where") == "Needs HubSpot"}
    # every origin (2026-12-24): a Projects & land, land or call-list row the gate engine puts at Needs HubSpot never passes
    # through radar-loaded.json, so its company and contact were never planned (Riverside Homes of North Florida, Stylecraft)
    g = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "gates.json")) if x.split(os.sep)[-2] <= date)
    for r in (json.load(open(g[-1], encoding="utf-8")).get("rows", []) if g else []):
        if r.get("step") == "Needs HubSpot" and r.get("builder") and r.get("origin") != "lead":
            out.setdefault(r["builder"], {"site_code": r.get("site_code", "") or "", "call_window": "in window"})
    return out


def plan_ops(date, L=None, cl=None, look=None, pk=None, board=None, paid=None, owners=None, bids=None, pool=None, loaded=None,
             con_ids=None):
    """-> list of op dicts (status ready / blocked / held, with why). Pure given its inputs (the self-test passes them)."""
    L = RC.ledger() if L is None else L
    cl = cl if cl is not None else {r["builder"]: r for r in RC.rd(os.path.join(ROOT, "runs", date, "call-list.csv"))}
    cl_k = {RC.key_of(b): r for b, r in cl.items()}
    cl_ids = {**{b: r.get("hubspot_company_id", "") for b, r in cl.items() if r.get("hubspot_company_id")},
              **{k: r.get("hubspot_company_id", "") for k, r in cl_k.items() if r.get("hubspot_company_id")}}
    if look is None:
        look = {}
        for r in REG.load_lookup():
            look.setdefault(r["builder"], []).append(r)
    pk = RC.picks(date) if pk is None else pk
    board = board_contacts(date) if board is None else board
    paid = paid_contacts(date) if paid is None else paid
    owners = TM.field("owner_id") if owners is None else owners
    bids = board_ids(date) if bids is None else bids
    ac = RC.address_checks(date) if os.path.isdir(os.path.join(ROOT, "runs")) else {}
    ops, by_builder = [], {}
    for c in paid:
        by_builder.setdefault(RC.key_of(c["builder"]), {"builder": c["builder"], "contacts": [], "lead": c["lead"]})["contacts"].append(c)
    pool = {**pool_rows(cl), **pending_rows(date)} if pool is None else pool
    _reg = REG.Registry() if os.path.exists(REG.REG) else None
    _rid = lambda b: (_reg.resolve(b) if _reg else "") or ""
    for b, r in pool.items():   # one trigger: a builder on the Allocation list needs a HubSpot company, rep or not
        _nm = lambda x: F.norm(str(x).split(" / ")[0])
        same = [k_ for k_, w_ in by_builder.items()
                if (_rid(b) and _rid(w_["builder"]) == _rid(b)) or _nm(w_["builder"]) == _nm(b)]
        k0 = same[0] if same else RC.key_of(b)   # one builder under two spellings stays one company (MX4, 2026-12-10)
        by_builder.setdefault(k0, {"builder": b, "contacts": [], "lead": ""})["pool"] = r.get("site_code", "")
    _held_ = F.held_by_ryan()
    by_builder = {k_: w_ for k_, w_ in by_builder.items() if not F.is_held(w_["builder"], _held_)}
    released = {}
    for b, p in pk.items():
        if b and p.get("pick") in ("Ben", "Mike") and p.get("released_at"):
            k = RC.key_of(b)
            released[k] = (b, p)
            by_builder.setdefault(k, {"builder": b, "contacts": [], "lead": ""})
    for k, w in sorted(by_builder.items()):
        b = w["builder"]
        rel = released.get(k)
        cid = company_of(b, k, L, cl_ids, look, bids)
        have = board.get(cid, set()) if cid else set()
        wanted = []
        for c in w["contacts"]:
            props, note, held = RC.contact_props(c["name"], c["title"], c["phones"], c["emails"], c["source"])
            wanted.append({"key": c["key"], "person_id": c["person_id"], "properties": props, "note": note, "held": held})
        if rel:   # a released builder also wants Keenan's contacts on its company (today's release path)
            row = cl.get(rel[0]) or cl_k.get(k) or {}
            # A paid contact is wanted once, under its own key (above): the per-person dedupe below drops this copy.
            # (Was: skip any "Source: Elementix" note, which also dropped officer names Elementix gave Keenan's tab
            # that were never a paid unlock, so a released builder got a company with no contact: LEMA, 2026-12-11.)
            for i, c in enumerate(RC.contacts_for(rel[0], row.get("site_code", "")) if RC.DATE else []):
                wanted.append({"key": f"c:{k}|release|{i + 1}", "person_id": "", **c})
        elif "pool" in w:   # a Pool builder brings the contacts on Keenan's lead tab (deliverable email only)
            for i, c in enumerate(RC.contacts_for(b, w["pool"]) if RC.DATE else []):
                wanted.append({"key": f"c:{k}|pool|{i + 1}", "person_id": "", **c})
        seen_d, dd = set(), []
        for c in wanted:   # one person once per builder, whichever list named them
            d_ = {_n(c["properties"].get("phone")), _n(c["properties"].get("email"))} - {""}
            if not (d_ & seen_d):
                dd.append(c)
            seen_d |= d_
        wanted = dd
        todo = []
        for c in wanted:
            led = L.get(c["key"])
            if led and led.get("status") in OPEN:
                continue   # written or in progress
            if {_n(c["properties"].get("phone")), _n(c["properties"].get("email"))} & have - {""}:
                continue   # HubSpot already has this person on the company
            todo.append(c)
        rep = (rel[1]["pick"].lower() if rel else "")
        owner = owners.get(rep, "") if rel else ""
        dup = held_dupes().get(b) if not cid else None
        _lc = L.get(k) or {}
        if not cid and not dup and _lc.get("status") == "failed" and _fix(_lc.get("note"))[1].startswith("Ryan") and not picked_new(b):
            dup = re.sub(r"^possible duplicate:\s*", "", _lc.get("note", ""))   # a live duplicate search already found it (JS / Envision): Ryan links or creates
        if dup:   # scripts/dedupe.py holds a "same builder?" pair: no create until a person settles it
            ops.append({"op": "create_company", "key": k, "builder": b, "status": "held", "why": "possible duplicate: " + dup})
            continue
        if not cid:
            why = ""
            if rel and not w["contacts"]:
                row = cl.get(rel[0]) or cl_k.get(k)
                st, why = RC.gate(row, rel[1], False, ac.get(k) or ac.get(b), L.get(k))
                if st != "ready":
                    ops.append({"op": "create_company", "key": k, "builder": b, "status": "blocked", "why": why})
                    continue
            ready = [c for c in todo if not c["held"]]
            if not ready and not rel and "pool" not in w:
                ops += [_held(k, b, c) for c in todo if c["held"]]
                continue   # a paid contact we cannot write (no deliverable email): no empty company
            led = L.get(k)
            if led and led.get("status") in OPEN:
                continue
            ops.append({"op": "create_company", "key": k, "builder": b, "status": "ready", "why": "", "owner_id": owner, "rep": rep,
                        "company": {**RC.COMPANY_DEFAULTS, "name": RC.company_name(b), "hubspot_owner_id": owner,
                                    "description": f"AO key: {k}. " + (f"Released to {rel[1]['pick']} {rel[1]['released_at'][:10]}. " if rel else
                                                   ("In the Allocation Pool; no rep yet. " if "pool" in w else "Contact paid for in Elementix; no rep yet. ")) + "Source: Avenue One sourcing."},
                        "contacts": [{"key": c["key"], "person_id": c["person_id"], "properties": c["properties"], "note": c["note"]} for c in ready],
                        "search": _search(k, b, ready)})
            ops += [_held(k, b, c) for c in todo if c["held"]]
            continue
        for c in todo:
            if c["held"]:
                ops.append(_held(k, b, c))
            else:
                ops.append({"op": "create_contact", "key": c["key"], "builder": b, "status": "ready", "why": "", "company_id": cid,
                            "contact": {"properties": c["properties"], "note": c["note"]}, "person_id": c["person_id"],
                            "search": _search(k, b, [c])})
        led = L.get(k)
        ours_blank = led and led.get("status") in DONE and led.get("company_id") == cid and not led.get("owner_id")
        if rel and ours_blank and owner and (L.get(k + "|owner") or {}).get("status") not in OPEN:
            ops.append({"op": "set_owner", "key": k + "|owner", "builder": b, "status": "ready", "why": "", "company_id": cid,
                        "owner_id": owner, "rep": rep})
    loaded = loaded_projects(date) if loaded is None else loaded
    con_ids = board_contact_ids(date) if con_ids is None else con_ids
    ops += lead_ops(loaded, L, lambda b_: company_of(b_, RC.key_of(b_), L, cl_ids, look, bids), released, owners, con_ids)
    # D-035: a Lead is associated to its primary contact, so it waits while that builder's contact is still to be written
    # (the release runbook plans again after the contact creates)
    con_due = {o["builder"] for o in ops if o["op"] in ("create_company", "create_contact") and o["status"] == "ready"}
    for o in ops:
        if o["op"] == "create_lead" and o["status"] in ("ready", "blocked") and not o.get("contact_id") and o["builder"] in con_due \
                and not o.get("why", "").startswith(("Lead not planned", "waiting on the company")):
            o.update(status="blocked", why="after its contact is created: plan again once the contact creates are read back")
    return ops


# ---------------------------------------------------------------- Leads (D-001, D-002, D-004, D-025)
# Ryan, 2026-12-11: "the lead Is created when It Is sent to the Allocation Pool" (owner blank); 2026-12-14: "Allow owner
# update" (the rep is set on the Lead at assignment; the only update ever made to a Lead). One Lead per project; the key is
# its signal_id "AO-<builder id>-<site code>" (LEMA's, 2026-12-11). Ron's 5 Lead fields: project_name, filing_date,
# filing_to_mention, loop_track, signal_id.
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def loaded_projects(date):
    """[{signal_id, id, builder, builder_id, project, site_code, kind, filed, label}] for every Radar lead loaded to the
    Allocation Pool or waiting at its HubSpot gate (D-035; newest runs/<d>/radar-loaded.json on or before date), with its
    stage facts from lead-triage.json; and every approved call-list project (the Signal Explorer's one file)."""
    def newest(name):
        c = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", name)) if x.split(os.sep)[-2] <= date)
        return json.load(open(c[-1], encoding="utf-8")) if c else {}
    tri = {r["id"]: r for r in newest("lead-triage.json").get("rows", [])}
    bid = {l["id"]: l.get("builder_id", "") for l in newest("leads.json").get("leads", [])}
    out = []
    for r in newest("radar-loaded.json").get("rows", []):
        if r.get("where") not in ("Allocation", "Needs HubSpot") or not r.get("site_code"):
            continue
        t, b_id = tri.get(r["id"], {}), bid.get(r["id"]) or (tri.get(r["id"]) or {}).get("builder_id", "")
        if not b_id:
            continue
        out.append({"signal_id": f"AO-{b_id}-{r['site_code']}", "id": r["id"], "builder": r.get("builder_on_board") or r["builder"],
                    "project": r.get("project", ""), "site_code": r["site_code"], "kind": t.get("kind", ""),
                    "filed": t.get("date", ""), "label": t.get("date_label", "")})
    # one door (Ryan, 2026-12-16, "combines all together into 1"): a call-list project Ryan approved on the Radar (id
    # cl:<site_code>|<builder>) gets its Lead the same way, from the Signal Explorer's one project file; never one already
    # allocated to a rep (it keeps its rep history)
    import signal_explorer as SE
    seen = {p["signal_id"] for p in out}
    sheet, plat_on, lands = None, None, None
    import gates as G
    for r in SE.load(date):
        if not (r.get("approve_id", "").startswith(("cl:", "pl:")) and r.get("approved_at") and r.get("allocated") == "none"
                and r.get("step") in ("Pool", "Needs HubSpot") and r.get("builder_id")
                and (r.get("site_code") or r["approve_id"].startswith("pl:land:"))):
            continue
        # a land row (no site code; Garman Ponder, HAT Aero, Moody Stewart, 2026-12-23: "no Lead planned") gets a Lead too,
        # keyed by its engine id's land slug: signal_id "AO-<builder id>-L-<slug>" (Ryan, Job 1: every passed lead reaches the Pool)
        land = "" if r.get("site_code") else r["approve_id"][len("pl:land:"):].split("|", 1)[0]
        k = f"AO-{r['builder_id']}-{r['site_code'] or 'L-' + land}"
        if k in seen:
            continue
        seen.add(k)
        if sheet is None:
            import gates as G
            sheet = {((s.get("site_code") or "").strip(), (s.get("builder") or "").strip()): s for s in G.sheet_rows(date)}
            # a Call List project (cl:) comes from the snapshot's projects.csv, which the consolidated list does not always
            # carry (Stonemanor, S-48201-00509, 2026-12-21: approved, no Lead planned). Same snapshot, same columns.
            ps = sorted(x for x in glob.glob(os.path.join(ROOT, "data", "sheet-*", "projects.csv")) if os.path.basename(os.path.dirname(x))[6:] <= date)
            if ps:
                for s_ in csv.DictReader(open(ps[-1], encoding="utf-8")):
                    sheet.setdefault(((s_.get("site_code") or "").strip(), (s_.get("builder") or "").strip()), s_)
            plat_on = F.plat_dates()
        # the Explorer's "stage" for a Projects & land row is its type ("Project (subdivided)") and its "filed" is blank (or,
        # for a call-list row, entered_stage_on, which can be a lot deed): read stage and filing date from Keenan's row
        if land and lands is None:
            lands = {G.pl_id(s): s for s in G.sheet_rows(date) if not (s.get("site_code") or "").strip() and s.get("builder")}
        f = project_filing(lands.get(r["approve_id"]) if land else sheet.get((r["site_code"].strip(), r["builder"].strip())), plat_on)
        out.append({"signal_id": k, "id": r["approve_id"], "builder": r["builder"], "project": r.get("project", ""),
                    "site_code": r["site_code"] or "L-" + land, **f})
    return out


ISO = re.compile(r"\d{4}-\d{2}-\d{2}$")


def project_filing(s, plat_on):
    """A Keenan Projects & land row -> {kind, filed, label, basis} for its Lead, with the stage-to-track mapping Radar leads
    use (lead_triage.WINDOW: plat recorded / plat in review -> Finished lots; plan approved / plan filed -> Land
    development) and a filing date only (D-073): the plat-date file, else the sheet's own plat_recorded_on (the gate
    engine's Timely rule, intake.gate_engine.timely_activity.plat_date_from_sheet); never a lot deed, permit or loan.
    No dated filing (or no row, or already building) -> filed "" and refuse set: the Lead is not written (it is create-only)."""
    if not s:
        return {"kind": "", "filed": "", "label": "", "basis": "", "refuse": "no Projects & land row on the sheet snapshot"}
    d = lambda c: (s.get(c) or "").strip()[:10] if ISO.match((s.get(c) or "").strip()[:10]) else ""
    key = ((s.get("site_code") or "").strip(), (s.get("builder") or "").strip())
    if (s.get("stage") or "").strip() == "Building homes":
        return {"kind": "", "filed": "", "label": "", "basis": "", "refuse": "already building homes: not a Lead"}
    pf = (plat_on or {}).get(key, "") if ISO.match((plat_on or {}).get(key, "") or "") else ""
    ta = (F.RULES["intake"].get("gate_engine") or {}).get("timely_activity") or {}
    if not pf and ta.get("plat_date_from_sheet") and d("plat_recorded_on"):
        pf, src = d("plat_recorded_on"), "sheet plat_recorded_on (" + (F.plain_words((s.get("plat_source") or "").strip()) or "source not on record") + ")"
    else:
        src = "plat-date file"
    if pf and src.startswith("sheet") and re.match(r"\s*estimate", s.get("plat_source") or "", re.I):
        # Ryan, 2026-12-18 ("a HubSpot lead should be created once the lead becomes an opportunity, when it's released to the
        # Allocation Pool"; D-002): the Lead is written at release. Ground rule 4: the estimate goes only into the labeled text
        # field (filing_to_mention "... (est.)"); the filing_date field stays blank, since it carries no label
        return {"kind": "Finished lots", "filed": "", "est": pf, "label": "Plat recorded", "basis": src + " · estimate", "refuse": ""}
    if pf:
        return {"kind": "Finished lots", "filed": pf, "label": "Plat recorded", "basis": src, "refuse": ""}
    if d("plat_review_on"):
        return {"kind": "Finished lots", "filed": d("plat_review_on"), "label": "Plat review", "basis": "sheet plat_review_on", "refuse": ""}
    if "plan filed" in (s.get("type") or "").lower():
        if d("plan_approved_on"):
            return {"kind": "Land development", "filed": d("plan_approved_on"), "label": "Plan approved", "basis": "sheet plan_approved_on", "refuse": ""}
        fd, b = (d("plan_filed_on"), "sheet plan_filed_on") if d("plan_filed_on") else (d("entered_stage_on"), "sheet entered_stage_on (type: plan filed)")
        if fd:
            return {"kind": "Land development", "filed": fd, "label": "Plan filed", "basis": b, "refuse": ""}
    st = (s.get("stage") or "").strip().lower()
    kind = "Finished lots" if "plat" in st else "Land development" if "plan" in st else ""
    # Ryan, 2026-12-18 (D-002 restated): a released project gets its Lead; with no filing date the date field stays blank
    return {"kind": kind, "filed": "", "label": "", "basis": "no plat or plan filing date on record (D-073)",
            "refuse": "" if kind else "no plat or plan filing date and no stage on record: no track for the Lead"}


LEAD_PIPELINE = {"hs_pipeline": "lead-pipeline-id", "hs_pipeline_stage": "new-stage-id"}   # as LEMA's Lead (read 2026-12-14)


def lead_props(p, today=None):
    """Ron's 5 fields plus the name, pipeline and stage, in the shape of LEMA's Lead 614298653482 (read back 2026-12-14):
    name "<builder> <YYYY-MM> · <project>", filing_to_mention "plat recorded in August"."""
    m = MONTHS[int(p["filed"][5:7]) - 1] if re.match(r"\d{4}-\d{2}", p.get("filed") or "") else ""
    ym = (today or RC.DATE or "")[:7]
    props = {"hs_lead_name": f'{p["builder"]} {ym} · {p["project"]}'.replace("  ", " "), "project_name": p["project"],
             "signal_id": p["signal_id"], "loop_track": "finished_lots" if p.get("kind") == "Finished lots" else "land_development",
             **LEAD_PIPELINE}
    if p.get("filed"):
        props["filing_date"] = p["filed"]
    if p.get("label") and m:
        props["filing_to_mention"] = f'{p["label"].lower()} in {m}'
    elif p.get("est") and re.match(r"\d{4}-\d{2}", p["est"]):
        props["filing_to_mention"] = f'{(p.get("label") or "filing").lower()} around {MONTHS[int(p["est"][5:7]) - 1]} {p["est"][:4]} (est.)'
    elif not p.get("filed"):
        props["filing_to_mention"] = "filing date not on record"
    return props


def lead_ops(loaded, L, cid_of, released, owners, con_ids=None):
    """create_lead for each loaded project with no Lead yet (company first: no company id -> blocked, the lead still sits in
    the Pool); set_lead_owner when its builder is released to a rep and our Lead has no owner. The contact id comes from our
    ledger, else the board pull's contacts on the company (con_ids); none -> blocked (D-035)."""
    ops = []
    for p in loaded:
        k, led = p["signal_id"], L.get(p["signal_id"])
        cid = cid_of(p["builder"])
        if not (led and led.get("status") in OPEN):
            if p.get("refuse") or p.get("kind") not in ("Finished lots", "Land development"):
                # a Lead is create-only: no track (or no row / already building) -> no Lead, rather than one that is wrong for good;
                # a missing or estimated date does not stop it (Ryan, 2026-12-18): the date field stays blank, the text says why
                ops.append({"op": "create_lead", "key": k, "builder": p["builder"], "status": "blocked",
                            "why": "Lead not planned: " + (p.get("refuse") or "no filing date or track on record")})
                continue
            if not cid:
                ops.append({"op": "create_lead", "key": k, "builder": p["builder"], "status": "blocked",
                            "why": "waiting on the company record (Ron item 17 if it has no owner)"})
                continue
            con, src = lead_contact(cid, L, con_ids)
            if not con:
                # D-035: a Lead is associated to its company and primary contact; never company-only (GFO Home and Garman
                # Homes, 2026-12-18, got Leads with no contact). plan_ops says "after its contact is created" when one is due.
                ops.append({"op": "create_lead", "key": k, "builder": p["builder"], "status": "blocked", "company_id": cid,
                            "why": "no contact on the company (D-035): the Lead waits for a contact id (our ledger or the board pull)"})
                continue
            ops.append({"op": "create_lead", "key": k, "builder": p["builder"], "status": "ready", "why": "",
                        "company_id": cid, "contact_id": con, "contact_source": src, "lead": {"properties": lead_props(p)},
                        "filing_basis": p.get("basis", ""), "search": {"lead_signal_id": k}})
            continue
        rel = released.get(RC.key_of(p["builder"]))
        owner = owners.get(rel[1]["pick"].lower(), "") if rel else ""
        ok = (L.get(k + "|owner") or {}).get("status")
        if rel and owner and led.get("status") in DONE and led.get("lead_id") and not led.get("owner_id") and ok not in OPEN:
            ops.append({"op": "set_lead_owner", "key": k + "|owner", "builder": p["builder"], "status": "ready", "why": "",
                        "company_id": led.get("company_id", ""), "lead_id": led["lead_id"], "owner_id": owner, "rep": rel[1]["pick"].lower()})
    return ops


# ---------------------------------------------------------------- the Pool's HubSpot gate (D-035)
# Ryan, 2026-12-15: "before any qualified leads are released fully to the allocated pool, there needs to be a HubSpot check.
# The check is that the company, contact and lead has been established in HubSpot" ("A. Agents create all").
GATE = F.RULES["intake"].get("hubspot_gate") or {}
_CTX = {}


def _ctx(date):
    if date not in _CTX:
        look = {}
        for r in REG.load_lookup():
            look.setdefault(r["builder"], []).append(r)
        lids = {}   # {signal_id: Lead id} from every row of the key: a later owner change keeps the id only in its note (LEMA)
        for r in RC.rd(RC.LEDGER):
            m = r.get("lead_id") or (re.search(r"\bLead (\d{9,})", r.get("note") or "") or [None, ""])[1]
            if m and r["key"].startswith("AO-") and r.get("status") in DONE + ("failed",):
                lids[r["key"]] = m
        _CTX[date] = {"paid_here": {c["lead"] for c in paid_contacts(date)}, "lookups": F.lookups(date), "L": RC.ledger(), "look": look, "bids": board_ids(date), "board": board_contacts(date), "dupes": held_dupes(),
                      "lids": lids}
    return _CTX[date]


def _fix(note):
    """(why, who fixes it) for a failed or held HubSpot write, from its ledger note."""
    n = (note or "").strip()
    if re.search(r"duplicate|same builder|unclear company match", n, re.I):
        return n, "Sales manager: pick the company"
    if re.search(r"record creator|requires? an? .*owner|owner is required|hubspot_owner_id is required", n, re.I):
        return n, "Ron item 17"
    return n or "HubSpot write failed", "Strategist"


def readiness(builder, signal_id, date, ctx=None, lead_id=""):
    """-> {company_id, contact_ids, lead_id, missing: [company|contact|lead], why, fix}. Ids from our ledger, the board pull
    and the registry only (no connector call); a record HubSpot holds that none of these know reads as missing, and the
    next release run's live duplicate search links it instead of writing it twice."""
    c = ctx or _ctx(date)
    L, k = c["L"], RC.key_of(builder)
    need = GATE.get("requires") or ["company", "contact", "lead"]
    cid = company_of(builder, k, L, {}, c["look"], c["bids"])
    cons = sorted({x for r in L.values() if cid and r.get("company_id") == cid and r.get("status") in DONE
                   for x in (r.get("contact_ids") or "").split(",") if x.strip()})
    has_con = bool(cons) or bool(cid and c["board"].get(cid))
    led = L.get(signal_id) or {}
    lid = (led.get("lead_id", "") if led.get("status") in DONE else "") or c.get("lids", {}).get(signal_id, "")
    miss = [m for m, ok in (("company", cid), ("contact", has_con), ("lead", lid)) if m in need and not ok]
    why, fix = "", ""
    if "company" in miss:
        led_c = L.get(k) or {}
        if c["dupes"].get(builder):
            why, fix = "possible duplicate: " + c["dupes"][builder], "Sales manager: pick the company"
        elif led_c.get("status") == "failed":
            why, fix = _fix(led_c.get("note"))
        else:
            why, fix = "no HubSpot company yet: the release run creates it", "Strategist"
    elif "contact" in miss:
        bad = [r for kk, r in L.items() if kk.startswith("c:") and r.get("status") == "failed"
               and RC.key_of(r.get("builder", "")) == k]
        lk = c.get("lookups", {}).get(lead_id) or {}
        if bad:
            why, fix = _fix(bad[-1].get("note"))
        elif lk.get("status") == "found" and lead_id not in c.get("paid_here", set()):
            # the contact was paid for, but its file is git-ignored and sits on another machine (Cross Custom, Phil Stone)
            why, fix = "the paid contact sits only in a file on Ryan's Mac: run the HubSpot sync there", "Strategist (Mac)"
        else:
            why, fix = "no contact on the HubSpot company yet: the release run creates it", "Strategist"
    elif "lead" in miss:
        why, fix = (_fix(led.get("note")) if led.get("status") == "failed" else
                    ("no HubSpot Lead for this project yet: the release run creates it", "Strategist"))
    return {"company_id": cid, "contact_ids": ",".join(cons), "lead_id": lid, "missing": miss, "why": why, "fix": fix}


def _held(k, b, c):
    return {"op": "create_contact", "key": c["key"], "builder": b, "status": "held", "why": c["held"],
            "name": f'{c["properties"].get("firstname", "")} {c["properties"].get("lastname", "")}'.strip()}


def _search(k, b, cons):
    return {"company_description_contains": f"AO key: {k}", "company_names": sorted({b, RC.company_name(b)}),
            "contact_emails": [c["properties"]["email"] for c in cons if c["properties"].get("email")],
            "contact_phones": [c["properties"]["phone"] for c in cons if c["properties"].get("phone")]}


def lead_plan_dry(date, ids):
    """Print the Lead each approve id would get (Ron's 5 fields, track basis), or why none; no file, no connector call."""
    RC.DATE = date
    got = {p["id"]: p for p in loaded_projects(date)}
    for i in ids:
        p = got.get(i)
        if not p:
            print(f"{i}: not loaded (not approved, already allocated, or past the Pool)")
        elif p.get("refuse") or p.get("kind") not in ("Finished lots", "Land development"):
            print(f"{i}: NO LEAD ({p.get('refuse') or 'no filing date'}) signal_id={p['signal_id']} basis={p.get('basis', '')}")
        else:
            print(f"{i}: " + json.dumps({k: v for k, v in lead_props(p, date).items() if not k.startswith("hs_pipeline")}) + f" basis={p.get('basis', '')}")
    return 0


def hold_open_picks(ops, date, picks=None):
    """D-108 (Ryan, 2026-12-23: "the cutoff for bringing in the manager is 85%"): a builder whose HubSpot company is still
    the sales manager's pick on the Radar (runs/<d>/company-picks.json "picks", no state yet) gets no company create: on
    2026-12-24 the plan marked create_company "ready" for builders with a candidate waiting on that pick (a duplicate in the
    making). Its other ops wait behind it as planned."""
    if picks is None:
        cp = os.path.join(ROOT, "runs", date, "company-picks.json")
        try:
            picks = json.load(open(cp, encoding="utf-8")).get("picks", []) if os.path.exists(cp) else []
        except ValueError:
            picks = []
    norm = lambda v: re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", (v or "").lower())).strip()
    # every card on the picker is open (a pick made leaves the list: company_match.build skips builders in company-picks.csv).
    # Was: "not x['state']", but a card's "state" is the US state of the project, so a card with a known state never held
    # its create (Riverside Homes of North Florida, JS Development: "ready" beside an open pick, 2026-12-25). Contact and Lead
    # creates wait too: they would land on the record the pick may replace (Stylecraft: a Florida record for a Texas project).
    open_ = {norm(x.get("builder")) for x in picks if x.get("candidates")}
    for o in ops:
        if o.get("op") in ("create_company", "create_contact", "create_lead") and o.get("status") == "ready" \
                and norm(o.get("builder")) in open_ and not picked_new(o.get("builder")):
            o["status"], o["why"] = "held", "waiting on the sales manager's HubSpot company pick (Radar: Pick the HubSpot company; D-108)"
    return ops


def hold_tokens(ops):
    """A redaction token is never a value (trunk, 2026-12-25: a create plan carried an email token and the value was restored
    by hand). A ready op whose payload still holds a [phone:...] or [email:...] token is held: the creating subagent reads
    the real value itself (Elementix get_contact_info on the unlocked person; Keenan's from data/market-data), then plans again."""
    for o in ops:
        if o.get("status") == "ready" and RC.PII.TOKEN.search(json.dumps({k: v for k, v in o.items() if k not in ("why", "search")}, ensure_ascii=False)):
            o["status"], o["why"] = "held", "a contact token, not a value, is in the payload: read the real value (private copy, Elementix or Market Data), then plan again"
    return ops


def plan(date):
    RC.DATE = date
    ops = hold_tokens(hold_open_picks(plan_ops(date), date))
    p = os.path.join(ROOT, "runs", date, "hubspot-creates.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({"date": date, "rows": ops}, open(p, "w", encoding="utf-8"), indent=1)
    from collections import Counter
    c = Counter((o["op"], o["status"]) for o in ops)
    for o in ops:
        who = o.get("name") or ", ".join(f'{x["properties"].get("firstname", "")} {x["properties"].get("lastname", "")}'.strip()
                                         for x in (o.get("contacts") or ([o["contact"]] if o.get("contact") else [])))
        print(f'{o["status"]:8} {o["op"]:15} {o["builder"][:40]:40} {who[:40]:40} {o.get("why", "")[:60]}')
    print(" · ".join(f"{op} {st} {n}" for (op, st), n in sorted(c.items())) + f" -> {os.path.relpath(p, ROOT)}")
    return 0


def self_test():
    paid = [{"lead": "L1", "builder": "New Builder", "key": "c:p1", "name": "Ann Lee", "title": "Owner", "phones": "919-555-0101",
             "emails": "ann@nb.test (deliverable)", "person_id": "p1", "source": "Elementix"},
            {"lead": "L2", "builder": "Known Builder", "key": "c:p2", "name": "Bo Ray", "title": "", "phones": "919-555-0102",
             "emails": "bo@kb.test", "person_id": "p2", "source": "Elementix"},
            {"lead": "L3", "builder": "Known Builder", "key": "c:p3", "name": "Cy Day", "title": "", "phones": "919-555-0103",
             "emails": "cy@kb.test", "person_id": "p3", "source": "Elementix"},
            {"lead": "L4", "builder": "Risky Builder", "key": "c:p4", "name": "Di Fox", "title": "", "phones": "",
             "emails": "di@x.test (risky)", "person_id": "p4", "source": "Elementix"},
            # Ryan, 2026-12-25: a phone with no good email is written, flagged PHONE ONLY (rules intake.placement.phone_only_ok)
            {"lead": "L5", "builder": "Phone Builder", "key": "c:p5", "name": "Ed Gil", "title": "", "phones": "919-555-0105",
             "emails": "ed@x.test (risky)", "person_id": "p5", "source": "Elementix"}]
    kk = RC.key_of("Known Builder")
    look = {"Known Builder": [{"verdict": "match", "company_id": "900"}]}
    board = {"900": {"9195550103"}}   # Cy Day is already on the company in HubSpot
    ops = plan_ops("2026-12-10", L={}, cl={}, look=look, pk={}, board=board, paid=paid, owners={"ben": "404745642"}, bids={}, loaded=[])
    by = {(o["op"], o["builder"], o["status"]) for o in ops}
    ok = [("create_company", "New Builder", "ready") in by,
          [o for o in ops if o["op"] == "create_company"][0]["company"]["hubspot_owner_id"] == "",
          ("create_contact", "Known Builder", "ready") in by and sum(o["builder"] == "Known Builder" for o in ops) == 1,
          ("create_contact", "Risky Builder", "held") in by and not any(o["op"] == "create_company" and o["builder"] == "Risky Builder" for o in ops),
          ("create_company", "Phone Builder", "ready") in by and any(o["builder"] == "Phone Builder" and o.get("contacts")
              and o["contacts"][0]["note"].startswith("PHONE ONLY") and "email" not in o["contacts"][0]["properties"] for o in ops)]
    nk = RC.key_of("New Builder")
    L = {nk: {"key": nk, "status": "verified", "company_id": "901", "owner_id": ""}, "c:p1": {"status": "verified"}, "c:p2": {"status": "verified"}}
    look2 = {**look, "New Builder": [{"verdict": "chosen", "company_id": "901"}]}
    pk = {"New Builder": {"builder": "New Builder", "pick": "Ben", "released_at": "2026-12-11T10:00:00Z"}}
    ops2 = plan_ops("2026-12-11", L=L, cl={}, look=look2, pk=pk, board=board, paid=paid[:3], owners={"ben": "404745642"}, bids={}, loaded=[])
    ok += [[(o["op"], o["owner_id"]) for o in ops2 if o["status"] == "ready"] == [("set_owner", "404745642")],
           not plan_ops("2026-12-11", L={**L, nk + "|owner": {"status": "verified"}}, cl={}, look=look2, pk=pk, board=board,
                        paid=paid[:3], owners={"ben": "404745642"}, bids={}, loaded=[]),   # re-run on the result: nothing left to do
           not [o for o in plan_ops("2026-12-11", L={**L, nk: {**L[nk], "owner_id": "81820750"}}, cl={}, look=look2, pk=pk, board=board,
                                    paid=paid[:3], owners={"ben": "404745642"}, bids={}, loaded=[]) if o["op"] == "set_owner"]]   # never over an owner
    # the Pool trigger (Ryan, 2026-12-10): a builder on the Allocation list with no HubSpot company gets one, owner blank,
    # contact or not; one already in HubSpot, or with an open ledger row, gets nothing
    pool = {"Pool Builder": {"call_window": "in window", "site_code": "S-1"}, "Known Builder": {"call_window": "in window", "site_code": "S-2"},
            "Busy Builder": {"call_window": "in window", "site_code": "S-3"}, "Late Builder": {"call_window": "too late", "site_code": "S-4"}}
    Lp = {RC.key_of("Busy Builder"): {"status": "intent"}}
    ops3 = plan_ops("2026-12-10", L=Lp, cl=pool, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=[])
    cc = [o for o in ops3 if o["op"] == "create_company"]
    ok += [[o["builder"] for o in cc] == ["Pool Builder"], cc and cc[0]["company"]["hubspot_owner_id"] == "" and
           "Allocation Pool" in cc[0]["company"]["description"]]
    # Leads (Ryan, 2026-12-11 / 2026-12-14): one per loaded project, after its company; owner set at release, once
    lp = [{"signal_id": "AO-B1-NL-1", "id": "x", "builder": "Known Builder", "builder_id": "B1", "project": "Oaks", "site_code": "NL-1",
           "kind": "Finished lots", "filed": "2026-10-01", "label": "Plat recorded"},
          {"signal_id": "AO-B2-NL-2", "id": "y", "builder": "No Co Builder", "builder_id": "B2", "project": "Elms", "site_code": "NL-2",
           "kind": "Land development", "filed": "", "label": ""}]
    L4 = {"c:p2": {"status": "verified", "company_id": "900", "contact_ids": "77"}}
    o4 = [o for o in plan_ops("2026-12-14", L=L4, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lp) if o["op"] == "create_lead"]
    ok += [[(o["builder"], o["status"]) for o in o4] == [("Known Builder", "ready"), ("No Co Builder", "blocked")],
           o4[0]["company_id"] == "900" and o4[0]["contact_id"] == "77" and o4[0]["lead"]["properties"]["filing_to_mention"] == "plat recorded in October"
           and o4[0]["lead"]["properties"]["hs_pipeline"] == "lead-pipeline-id"
           and o4[0]["lead"]["properties"]["loop_track"] == "finished_lots" and "hubspot_owner_id" not in o4[0]["lead"]["properties"]]
    L5 = {**L4, "AO-B1-NL-1": {"status": "verified", "company_id": "900", "lead_id": "555", "owner_id": ""}}
    pk5 = {"Known Builder": {"builder": "Known Builder", "pick": "Ben", "released_at": "2026-12-14T10:00:00Z"}}
    # pool={}: without it the planner reads the real run's pending rows for that date, and two real companies made this fail
    o5 = plan_ops("2026-12-14", L=L5, cl={}, look=look, pk=pk5, board=board, paid=[], owners={"ben": "404745642"}, bids={}, loaded=lp[:1], pool={})
    ok += [[(o["op"], o.get("lead_id"), o.get("owner_id")) for o in o5 if o["status"] == "ready"] == [("set_lead_owner", "555", "404745642")],
           not [o for o in plan_ops("2026-12-14", L={**L5, "AO-B1-NL-1|owner": {"status": "verified"}}, cl={}, look=look, pk=pk5, board=board,
                                    paid=[], owners={"ben": "404745642"}, bids={}, loaded=lp[:1], pool={}) if o["status"] == "ready"]]
    # 2026-12-14 (LEMA): a key whose newest row is an owner change is still in HubSpot: never created again
    L6 = {**L4, "AO-B1-NL-1": {"status": "owner_set", "company_id": "900", "lead_id": "", "owner_id": ""}}
    ok += [not [o for o in plan_ops("2026-12-14", L=L6, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lp[:1])
                if o["op"] == "create_lead"]]
    # D-035: the Pool's gate reads company, contact and Lead; a Lead id kept only in a note counts; a duplicate goes to Ryan
    cx = {"L": {"n:gate builder": {"status": "verified", "company_id": "700", "contact_ids": "71"}}, "look": {}, "bids": {},
          "board": {}, "dupes": {}, "lids": {"AO-B7-NL-7": "614"}, "lookups": {}, "paid_here": set()}
    _ko = RC.key_of
    RC.key_of = lambda b: "n:gate builder"
    try:
        r1 = readiness("Gate Builder", "AO-B7-NL-7", "2026-12-15", ctx=cx)
        r2 = readiness("Gate Builder", "AO-B7-NL-8", "2026-12-15", ctx=cx)
        cx["L"] = {"n:gate builder": {"status": "failed", "note": "possible duplicate: Some Homes 1 (owner Ben)"}}
        r3 = readiness("Gate Builder", "AO-B7-NL-7", "2026-12-15", ctx=cx)
    finally:
        RC.key_of = _ko
    ok += [r1["missing"] == [] and r1["lead_id"] == "614", r2["missing"] == ["lead"] and r2["fix"] == "Strategist",
           r3["missing"][0] == "company" and r3["fix"] == "Sales manager: pick the company", _fix("hubspot_owner_id is required by this portal")[1] == "Ron item 17"]
    # Projects & land / call-list Leads (2026-12-18 release): stage and filing date come from Keenan's row, never the
    # Explorer's type or a lot deed; no dated filing (or an estimated plat) -> no Lead, since a Lead is create-only
    po = {("S-9", "Plat Co"): "2026-08-11"}
    sub = {"type": "Project (subdivided)", "stage": "Lots planned or platted, no homes started", "entered_stage_on": "2026-09-29",
           "first_lot_deed_on": "2026-09-29", "plat_recorded_on": "not found", "plat_review_on": "not found"}
    f1 = project_filing({**sub, "site_code": "S-9", "builder": "Plat Co"}, po)
    f2 = project_filing({**sub, "site_code": "S-8", "builder": "Sheet Co", "plat_recorded_on": "2026-07-01", "plat_source": "Recorded: plat filing"}, po)
    f3 = project_filing({**sub, "site_code": "S-7", "builder": "Deed Co"}, po)
    f4 = project_filing({**sub, "site_code": "S-6", "builder": "Est Co", "plat_recorded_on": "2025-12-18", "plat_source": "ESTIMATE: parcel date"}, po)
    f5 = project_filing({**sub, "type": "Project (plan filed)", "site_code": "S-5", "builder": "Plan Co", "entered_stage_on": "2026-07-23"}, po)
    f6 = project_filing({**sub, "type": "Project (plan filed)", "site_code": "S-4", "builder": "Rev Co", "plat_review_on": "2026-11-02"}, po)
    ok += [(f1["kind"], f1["filed"], f1["label"]) == ("Finished lots", "2026-08-11", "Plat recorded"),
           (f2["kind"], f2["filed"]) == ("Finished lots", "2026-07-01"),
           # never the 09-29 lot deed; Ryan 2026-12-18: no date or an estimate still gets its Lead at release, date field blank
           f3["filed"] == "" and not f3["refuse"] and f3["kind"] == "Finished lots" and f4["filed"] == "" and f4["est"] == "2025-12-18"
           and not f4["refuse"] and "filing_date" not in lead_props({**f4, "signal_id": "s", "builder": "Est Co", "project": "P"}, "2026-12-18")
           and lead_props({**f4, "signal_id": "s", "builder": "Est Co", "project": "P"}, "2026-12-18")["filing_to_mention"] == "plat recorded around December 2025 (est.)"
           and lead_props({**f3, "signal_id": "s", "builder": "Deed Co", "project": "P"}, "2026-12-18")["filing_to_mention"] == "filing date not on record",
           (f5["kind"], f5["filed"], f5["label"]) == ("Land development", "2026-07-23", "Plan filed"),
           (f6["kind"], f6["filed"], f6["label"]) == ("Finished lots", "2026-11-02", "Plat review"),
           project_filing({**sub, "stage": "Building homes", "plat_recorded_on": "2026-07-01"}, {})["refuse"] != "",
           lead_props({**f1, "signal_id": "AO-B9-S-9", "builder": "Plat Co", "project": "P"}, "2026-12-18")["loop_track"] == "finished_lots",
           lead_props({**f5, "signal_id": "AO-B5-S-5", "builder": "Plan Co", "project": "P"}, "2026-12-18")["loop_track"] == "land_development"]
    lr = [{"signal_id": "AO-B3-S-7", "id": "pl:S-7|Deed Co", "builder": "Known Builder", "project": "Q", "site_code": "S-7", **f3},
          {"signal_id": "AO-B4-NL-4", "id": "z", "builder": "Known Builder", "project": "R", "site_code": "NL-4", "kind": "Finished lots",
           "filed": "", "label": "Plat recorded"}]
    o7 = [o for o in plan_ops("2026-12-18", L=L4, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lr) if o["op"] == "create_lead"]
    ok += [len(o7) == 2 and not any("Lead not planned" in (o.get("why") or "") for o in o7)
           and all("filing_date" not in o["lead"]["properties"] for o in o7 if o.get("lead"))]
    # D-035 (2026-12-18, GFO Home / Garman Homes): the Lead's contact comes from our ledger, else the primary of the
    # contacts HubSpot holds on the company (board pull, ids kept), else the Lead is blocked, never company-only
    bc = {"900": [{"id": "301", "name": "Sal Es", "title": "New Home Sales Ambassador", "phone": "", "email": "s@kb.test"},
                  {"id": "302", "name": "Ceo Ann", "title": "Chief Executive Officer", "phone": "919-555-0109", "email": "a@kb.test"},
                  {"id": "", "name": "No Id", "title": "Owner", "phone": "919-555-0108", "email": "n@kb.test"}]}
    lp1 = lp[:1]
    o8 = [o for o in plan_ops("2026-12-18", L={}, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lp1, con_ids=bc)
          if o["op"] == "create_lead"]
    o9 = [o for o in plan_ops("2026-12-18", L={}, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lp1, con_ids={})
          if o["op"] == "create_lead"]
    o10 = [o for o in plan_ops("2026-12-18", L=L4, cl={}, look=look, pk={}, board=board, paid=[], owners={}, bids={}, loaded=lp1, con_ids=bc)
           if o["op"] == "create_lead"]
    o11 = [o for o in plan_ops("2026-12-18", L={}, cl={}, look=look, pk={}, board=board, paid=paid[1:2], owners={}, bids={}, loaded=lp1,
                               con_ids={}) if o["op"] == "create_lead"]
    import pull_board_hubspot as PB
    tp = os.path.join(os.environ.get("TMPDIR") or "/tmp", "hs-sync-test-contacts.tsv")
    open(tp, "w", encoding="utf-8").write("Record ID [hs_object_id]\tFirst Name [firstname]\tCompany [hs_object_id]\n55\tAnn\t900\n")
    try:
        tr = PB.tsv(tp)
    finally:
        os.remove(tp)
    ok += [len(o8) == 1 and o8[0]["status"] == "ready" and o8[0]["contact_id"] == "302" and o8[0]["contact_source"] == "HubSpot board pull",
           len(o9) == 1 and o9[0]["status"] == "blocked" and o9[0]["why"].startswith("no contact on the company (D-035)") and "lead" not in o9[0],
           len(o10) == 1 and o10[0]["contact_id"] == "77" and o10[0]["contact_source"] == "ledger",
           len(o11) == 1 and o11[0]["status"] == "blocked" and o11[0]["why"].startswith("after its contact is created"),
           primary_contact(bc["900"][2:]) == "" and primary_contact([]) == "",
           tr == [{"hs_object_id": "55", "firstname": "Ann", "company": "900"}]]
    # the two Projects & land rows Ryan released 2026-12-18 (release-2026-12-18T14:22:46.847Z), from that day's data
    if os.path.exists(os.path.join(ROOT, "runs", "2026-12-18", "signal-explorer.csv")):
        got = {p["id"]: p for p in loaded_projects("2026-12-18")}
        g, m = got.get("pl:S-48491-00134|GFO Home") or {}, got.get("pl:S-37135-00029|GARMAN HOMES LLC") or {}
        gp = lead_props(g, "2026-12-18") if g.get("filed") else {}
        ok += [gp.get("filing_date") == "2026-08-11" and gp.get("loop_track") == "finished_lots"
               and gp.get("signal_id") == "AO-Bccf5a504-S-48491-00134" and gp.get("filing_to_mention") == "plat recorded in August",
               m.get("kind") == "Finished lots" and m.get("filed") == "" and m.get("est") == "2025-12-18" and not m.get("refuse")
               and lead_props(m, "2026-12-18").get("filing_to_mention") == "plat recorded around December 2025 (est.)"]
    tk = hold_tokens([{"op": "create_contact", "status": "ready", "properties": {"email": "[email:nb.test:0123456789abcdef]"}},
                      {"op": "create_contact", "status": "ready", "properties": {"phone": "[phone:0123456789abcdef]"}},
                      {"op": "create_contact", "status": "ready", "properties": {"phone": "919-555-0101"}}])
    ok.append([o["status"] for o in tk] == ["held", "held", "ready"])   # a token is never written to HubSpot
    print("hubspot_sync self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--test", action="store_true")
    ap.add_argument("--lead-plan", nargs="+", metavar="ID", help="dry run: print the planned Lead fields for these approve ids; writes nothing")
    a = ap.parse_args()
    if a.lead_plan:
        sys.exit(lead_plan_dry(a.date, a.lead_plan))
    sys.exit(self_test() if a.test else plan(a.date))
