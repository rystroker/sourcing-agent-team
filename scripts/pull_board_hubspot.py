#!/usr/bin/env python3 -I
"""HubSpot facts for every builder on the allocation board, pulled fresh with every board or call-sheet update
(Ryan, 2026-12-03: "that is absolutely critical upon any update of this artifcat / dashboard"). Read-only; the
HubSpot connector runs the queries, no script calls HubSpot itself. Same pattern as pull_history.py.

  1. python3 -I scripts/pull_board_hubspot.py --plan --date <today>
     Collects the HubSpot company id of every board builder (newest board, the 2026-11-30 board file, the history
     pull, the Rough) and writes runs/<today>/raw/board-hubspot/plan.json with the queries, 150 companies each:
     owners-N, touched-N (last contacted, deals), contacts-N. Prints them.
  2. Run each with query_crm_data (verbosityLevel LOW) and save its "Dataset TSV" block, header line included,
     verbatim to runs/<today>/raw/board-hubspot/<name>.tsv (an empty result: an empty file).
  3. python3 -I scripts/pull_board_hubspot.py --build --date <today>
     Writes runs/<today>/launch/board-hubspot.json with "_pulled_at" (UTC) and one entry per builder. Exits 1, and
     writes nothing, if any query result is missing: the board is then not republished (check_run.py "HubSpot fresh").
Stdlib only."""
import argparse, csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as REG  # noqa: E402  relink: the one relink step for merged-away HubSpot ids
CHUNK = 150
CONTACT_CHUNK = 50   # 2026-12-14: a contacts query over 150 companies came back too large for the connector to return (56 KB)
# Aggregate forms return a compact "Dataset TSV" (a plain COMPANY select returns JSON records instead); the reporting
# API keeps at most 2 GROUP BY dimensions. The board reads owner, last contacted and contacts (make_launch_sheets.py).
SQL = {
    "owners": "SELECT hs_object_id, hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_object_id IN ({ids}) GROUP BY hs_object_id, hubspot_owner_id",
    "touched": "SELECT hs_object_id, MAX(notes_last_contacted), MAX(num_associated_deals) FROM COMPANY WHERE hs_object_id IN ({ids}) GROUP BY hs_object_id",
    "contacts": "SELECT hs_object_id, firstname, lastname, jobtitle, phone, mobilephone, email, COMPANY.hs_object_id FROM CONTACT WHERE COMPANY.hs_object_id IN ({ids}) LIMIT 500",
}


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def board_cards(date):
    c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "allocation.html"))) if p.split(os.sep)[-3] <= date]
    if not c:
        return []
    s = open(c[-1], encoding="utf-8").read()
    i = s.find("const D=")
    return json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else []


def builder_ids(date):
    ids = {}
    old = os.path.join(ROOT, "runs", "2026-11-30", "launch", "board-hubspot.json")
    for b, v in (REG.relink(json.load(open(old, encoding="utf-8"))) if os.path.exists(old) else {}).items():   # the one relink step
        if not b.startswith("_") and v.get("hubspot_company_id"):
            ids[b] = v["hubspot_company_id"]
    for c in board_cards(date):
        m = re.search(r"/company/(\d+)", c.get("hs") or "")
        if m:
            ids[c["sheet_builder"]] = m.group(1)
    hp = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "builder-history.csv")) if p.split(os.sep)[-2] <= date)
    for h in (rd(hp[-1]) if hp else []):
        if h.get("company_id"):
            ids.setdefault(h["builder"], h["company_id"])
    sys.path.insert(0, os.path.join(ROOT, "scripts")); import facts as _RF   # the Rough through facts.py (step 6)
    _st = _RF.rough_state(date)
    if _st:
        for r in _st.get("reps", {}).values():
            for s in r.get("slots", []):
                if s.get("builder") and s.get("company_id"):
                    ids[s["builder"]] = s["company_id"]
    # every company this team wrote (data/hubspot-writes.csv): paid contacts live in HubSpot, and cards read them from here
    led = os.path.join(ROOT, "data", "hubspot-writes.csv")
    for r in (rd(led) if os.path.exists(led) else []):
        if r.get("company_id") and r.get("status") in ("created", "verified", "linked") and r.get("builder"):
            ids.setdefault(r["builder"], r["company_id"])
    # every lead the gate engine has past its free gates (waiting, Ready, released), by the company the registry resolved
    # for it: a released lead whose board card carries no HubSpot link was never pulled, so the Lead planner saw no
    # contact id for a company that holds contacts (Brock Built, Astoria, Biltmore; 2026-12-21)
    gp = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "gates.json")) if p.split(os.sep)[-2] <= date)
    for g in (json.load(open(gp[-1], encoding="utf-8")).get("rows", []) if gp else []):
        if g.get("company_id") and g.get("builder") and not str(g.get("step", "")).startswith("held"):
            ids.setdefault(g["builder"], str(g["company_id"]))
    return ids


def plan(date):
    ids = builder_ids(date)
    uniq = sorted(set(ids.values()))
    q = {}
    for kind, tpl in SQL.items():
        size = CONTACT_CHUNK if kind == "contacts" else CHUNK
        for n in range(0, len(uniq), size):
            q[f"{kind}-{n // size}"] = tpl.format(ids=",".join(f"'{i}'" for i in uniq[n:n + size]))
    d = os.path.join(ROOT, "runs", date, "raw", "board-hubspot")
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "builders": ids, "queries": q}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    print(f"{len(ids)} board builders, {len(uniq)} HubSpot companies, {len(q)} queries")
    for name, s in q.items():
        print(f"\n[{name}] save the Dataset TSV to runs/{date}/raw/board-hubspot/{name}.tsv\n{s}")


def label(v):
    """'Michael Lipman (81820750)' -> 'Michael Lipman'; 'Unassigned' -> ''."""
    v = (v or "").strip()
    m = re.match(r"(.*?)\s*\(([^()]*)\)\s*$", v)
    v = m.group(1).strip() if m else v
    return "" if v in ("Unassigned", "--") else v


def tsv(path):
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip()]
    if not lines:
        return []
    hdr = lines[0].split("\t")
    key = lambda h: (re.search(r"\[([^\]]+)\]", h) or [None, h])[1]
    names = [key(h) for h in hdr]
    names[-1] = "company" if names.count("hs_object_id") > 1 else names[-1]
    return [dict(zip(names, l.split("\t"))) for l in lines[1:] if len(l.split("\t")) >= len(hdr)]


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", "board-hubspot")
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    missing = [n for n in pl["queries"] if not os.path.exists(os.path.join(d, n + ".tsv"))]
    if missing:
        print("NOT PULLED: " + ", ".join(missing) + " (board-hubspot.json not written; the board is not republished)")
        return 1
    co, people = {}, {}
    for n in pl["queries"]:
        kind = n.split("-")[0]
        for r in tsv(os.path.join(d, n + ".tsv")):
            if kind == "contacts":
                people.setdefault(r.get("company", "").strip(), []).append(r)
            else:
                co.setdefault(r["hs_object_id"].strip(), {}).update(r)
    old = os.path.join(ROOT, "runs", "2026-11-30", "launch", "board-hubspot.json")
    prev = REG.relink(json.load(open(old, encoding="utf-8"))) if os.path.exists(old) else {}   # the one relink step
    out = {"_pulled_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "_date": date}
    nohit = []
    n_ = lambda v: int(float(v)) if re.match(r"^\d+(\.0+)?$", (v or "").strip()) else 0
    for b, i in sorted(pl["builders"].items()):
        c = co.get(i)
        if not c:
            nohit.append(b)
            if prev.get(b):   # keep what was on record, and say why it is not today's
                out[b] = dict(prev[b], note=f"HubSpot company {i} was not returned on {date} (merged or deleted?): ask Ron. "
                                            "Contacts as of 2026-11-30.", carried_from="2026-11-30")
            continue
        ks = []
        for p_ in people.get(i, []):
            nm = " ".join(x for x in (label(p_.get("firstname")), label(p_.get("lastname"))) if x)
            ph = label(p_.get("phone")) or label(p_.get("mobilephone"))
            # the contact's HubSpot id rides along: a Lead is associated to its company's primary contact (D-035;
            # 2026-12-18: GFO Home and Garman Homes got Leads with no contact because the board kept no contact id)
            ks.append({"id": (p_.get("hs_object_id") or "").strip(), "name": nm, "title": label(p_.get("jobtitle")).lstrip("/"),
                       "phone": ph, "email": label(p_.get("email"))})
        lc = label(c.get("MAX|notes_last_contacted") or c.get("notes_last_contacted"))[:10]
        out[b] = {"hubspot_company_id": i, "hubspot_company_name": (prev.get(b) or {}).get("hubspot_company_name") or b,
                  "owner": label(c.get("hubspot_owner_id")) or "no owner", "last_outreach": lc,
                  "open_or_past_deals": n_(c.get("MAX|num_associated_deals") or c.get("num_associated_deals")), "contacts": ks,
                  "contacts_with_phone": sum(1 for k in ks if k["phone"]),
                  "contacts_with_email_only": sum(1 for k in ks if k["email"] and not k["phone"]), "note": ""}
    p = os.path.join(ROOT, "runs", date, "launch", "board-hubspot.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import pulls as P   # a rebuild from the same saved results keeps the pull time (systems plan step 5)
    json.dump(P.keep_stamp(p, out, raw_dir=d), open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"board-hubspot.json: {len(out) - 2} builders, pulled {out['_pulled_at']}" + (f"; {len(nohit)} ids not returned by HubSpot: {', '.join(nohit[:8])}" if nohit else ""))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    sys.exit(plan(a.date) if a.plan else build(a.date))
