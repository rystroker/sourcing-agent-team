#!/usr/bin/env python3 -I
"""Build the rep call sheet data (one object per builder) from a rep's plan and saved HubSpot pulls.

Stdlib only. Read-only: it never calls HubSpot; the pulls are saved first as JSON/TSV under
runs/<date>/rep-dashboard/callsheet-pulls/ (see submission-facts.md for the queries).

Usage:
  python3 -I scripts/callsheet_feed.py --date 2026-11-28 --plan ben-monday-plan.csv --out ben-callsheet.json
  python3 -I scripts/callsheet_feed.py --date 2026-11-28 --plan mike-monday-plan.csv --out mike-callsheet.json --pulls callsheet-pulls-mike

Inputs (all under runs/<date>/):
  rep-dashboard/<plan>                         the rep's ordered plan (has hubspot_company_id)
  dryruns/no-relationship-weight/call-list.csv the plan's source Call List (lead row per builder), else call-list.csv
  call-list.csv                                key -> project names for other screened projects
  decisions-loan.csv, decisions-loan-v2*.csv   Elementix loan screen (v2 files override the first run)
  loan-status-[a-z].csv                        per-loan detail where it was pulled
  rep-dashboard/callsheet-pulls/
    contacts_raw.json      CONTACT search, associated with the plan's companies
    contact_company.tsv    contact id -> company id (query_crm_data on CONTACT with COMPANY.hs_object_id)
    contacts_extra.json    contacts of alternate companies (optional)
    companies.json         company name, lifecycle, last contacted
    deals.tsv              Builder Deal Pipeline deals on those companies
    hubspot_intel.json     latest logged activity per company with a short gist, lender and structure mentions, flags
"""
import argparse, csv, glob, json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOR = "not on record"
CALL = "the call must get this"
STAGE = {"1158225588": "New Submission", "1322133851": "Capital Review", "1158225589": "LOI Issued",
         "1158225591": "Document Gathering", "1158225592": "Underwriting", "1319909426": "Clear to Close",
         "1319909427": "Funded - Active", "1158225593": "Funded - Closed", "1158225664": "Lost/Dead", "1387982883": "HOLD"}
LIFECYCLE = {"lead": "1 - Known", "marketingqualifiedlead": "2 - Sales Ready", "1191618385": "3 - Working",
             "salesqualifiedlead": "4 - Engaged", "opportunity": "5 - Pipeline", "customer": "6 - Customer",
             "1395504544": "Recycle", "164524984": "Disqualified"}
SHEET = "Keenan's sheet (snapshot 2026-11-24) via the Call List"


def rcsv(p, **kw):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, **kw))


def seniority(title):
    t = (title or "").lower()
    if re.search(r"vice president|\bvp\b", t):
        return 2 if "financ" in t else 1
    if re.search(r"owner|founder|\bceo\b|chief|president|principal|partner|managing member|\bcfo\b|\bcoo\b", t):
        return 2
    if re.search(r"director of (land|development)|finance", t):
        return 1
    return 0


def contact_rows(raw, extra, cmap):
    """company id -> list of contact dicts"""
    out = {}
    for r in raw:
        cid = cmap.get(str(r["id"]))
        if cid:
            out.setdefault(cid, []).append((r["id"], r["properties"]))
    for r in extra:
        out.setdefault(r["company_id"], []).append((r["id"], r["properties"]))
    return out


def best_contacts(rows, n=2):
    scored = []
    for cid, p in rows:
        name = " ".join(x for x in [p.get("firstname"), p.get("lastname")] if x and x.strip()).strip()
        email = p.get("email") or ""
        generic = (not name) or bool(re.match(r"(info|sales|team|stoneworksgeneral)@", email)) or name.lower().endswith(" none")
        phones = [x for x in [p.get("phone"), p.get("mobilephone")] if x and x.strip()]
        phone = phones[0].strip() if phones else ""
        if len(phones) == 2 and re.sub(r"\D", "", phones[0])[-10:] != re.sub(r"\D", "", phones[1])[-10:]:
            phone = f"{phones[0].strip()} (mobile {phones[1].strip()})"
        bounced = str(p.get("hs_email_bounce") or "0") not in ("", "0")
        last = (p.get("notes_last_contacted") or "")[:10]
        personal = bool(re.search(r"@(gmail|yahoo|aol|hotmail|outlook|sprintpcs)\.", email.lower()))
        s = (3 if phone else 0) - (1 if personal else 0) + (1 if email and not bounced else 0) + seniority(p.get("jobtitle")) - (2 if generic else 0)
        flags = []
        if p.get("lifecyclestage") == "164524984":
            flags.append("contact lifecycle Disqualified in HubSpot")
        if bounced:
            flags.append("email has bounced before")
        if generic:
            flags.append("general company line, not a named person")
        if personal:
            flags.append("personal email domain")
        scored.append((s, last, dict(
            name=name or NOR, title=(p.get("jobtitle") or NOR).lstrip("/").replace("/t", ""), phone=phone or NOR,
            email=email or NOR, last_activity=last or NOR, flags=flags, source=f"HubSpot contact {cid}")))
    scored.sort(key=lambda x: (-x[0], x[1] == "", [-ord(c) for c in x[1]]))
    return [c for _, _, c in scored[:n]]


def money(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return NOR
    return f"${v:,.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--plan", default="ben-monday-plan.csv")
    ap.add_argument("--out", default="ben-callsheet.json")
    ap.add_argument("--pulls", default="callsheet-pulls", help="pull folder under rep-dashboard/ (callsheet-pulls-mike for Mike)")
    a = ap.parse_args()
    run = os.path.join(R, "runs", a.date)
    dash = os.path.join(run, "rep-dashboard")
    pulls = os.path.join(dash, a.pulls)

    plan = rcsv(os.path.join(dash, a.plan))
    src = os.path.join(run, "dryruns/no-relationship-weight/call-list.csv")
    cl_lead = rcsv(src if os.path.exists(src) else os.path.join(run, "call-list.csv"))
    lead = {}
    for r in cl_lead:
        lead.setdefault(r["builder"], r)
    key_project = {r["key"]: r["project"] for r in rcsv(os.path.join(run, "call-list.csv")) + cl_lead}
    cand_p = os.path.join(run, "candidates.csv")
    cand = {r["key"]: r for r in rcsv(cand_p)} if os.path.exists(cand_p) else {}
    for kk, r in cand.items():
        key_project.setdefault(kk, r["project"])

    loan = {}
    for f in [os.path.join(run, "decisions-loan.csv")] + sorted(glob.glob(os.path.join(run, "decisions-loan-v2*.csv"))):
        for r in rcsv(f):
            r["_file"] = os.path.basename(f)
            loan[r["key"]] = r  # later files (v2) override
    status = {}
    for f in sorted(glob.glob(os.path.join(run, "loan-status-[a-z].csv"))):
        for r in rcsv(f):
            status.setdefault(r["key"], []).append(r)

    raw = json.load(open(os.path.join(pulls, "contacts_raw.json")))["results"]
    ex_p = os.path.join(pulls, "contacts_extra.json")
    extra = json.load(open(ex_p))["results"] if os.path.exists(ex_p) else []
    cmap = {r["contact_id"]: r["company_id"] for r in rcsv(os.path.join(pulls, "contact_company.tsv"), delimiter="\t")}
    by_co = contact_rows(raw, extra, cmap)
    cos = json.load(open(os.path.join(pulls, "companies.json")))["companies"]
    deals = rcsv(os.path.join(pulls, "deals.tsv"), delimiter="\t")
    intel = json.load(open(os.path.join(pulls, "hubspot_intel.json")))["companies"]

    out = []
    for p in plan:
        b, cid = p["builder"], p["hubspot_company_id"].strip()
        L = lead.get(b, {})
        it = intel.get(cid, {})
        row = dict(p)
        row["key"] = L.get("key", NOR)
        row["project_set"] = L.get("projects") or NOR
        row["stage"] = L.get("stage") or NOR
        row["hubspot_company_name"] = cos.get(cid, {}).get("name", NOR) if cid else NOR
        row["hubspot_lifecycle"] = LIFECYCLE.get(cos.get(cid, {}).get("lifecyclestage", ""), NOR) if cid else NOR
        flags = list(it.get("flags", []))

        # 1. contacts
        if not cid:
            row["contacts"] = NOR
            flags.append("no HubSpot company: contacts not on record (Skip Tracing is on hold)")
        else:
            rows = list(by_co.get(cid, []))
            alt = it.get("alt_company_id")
            if alt:
                rows += [(i, pp) for i, pp in by_co.get(alt, [])]
            row["contacts"] = best_contacts(rows) or NOR

        # 2. last note
        last = it.get("last") if cid else None
        if last:
            row["last_note"] = dict(date=last["date"], type=last["type"], direction=last["direction"], logged_by=last["by"],
                                    gist=last["gist"], source=f"HubSpot {last['type']} {last['id']}")
        else:
            row["last_note"] = NOR
            if it.get("import_note"):
                flags.append(f"only an imported Drive-link note is on record (HubSpot note {it['import_note']['id']}, {it['import_note']['date']})")
        if it.get("alt_company_id") and intel.get(it["alt_company_id"], {}).get("last"):
            al = intel[it["alt_company_id"]]["last"]
            row["last_note_alt_company"] = dict(date=al["date"], type=al["type"], direction=al["direction"], gist=al["gist"],
                                                source=f"HubSpot {al['type']} {al['id']} (company {it['alt_company_id']})")

        # 3. past projects
        if not cid:
            row["past_projects"] = dict(count=0, recent=[], note=NOR + " (no HubSpot company)")
        else:
            ds = sorted([d for d in deals if d["company_id"] == cid], key=lambda d: d["createdate"], reverse=True)
            row["past_projects"] = dict(count=len(ds), recent=[dict(
                name=d["dealname"], stage=re.sub(r"\s*\(\d+\)$", "", d["dealstage"]), created=d["createdate"],
                amount=money(d["amount"]) if d["amount"] else NOR, units=d["number_of_units"] or NOR,
                lost_reason=d["closed_lost_reason"] or None, source=f"HubSpot deal {d['deal_id']}") for d in ds[:3]],
                note=None if ds else "no Builder Deal Pipeline record (HubSpot)")

        # 4. financing line (Elementix via the loan screen files; never Elementix directly)
        k = row["key"]
        parts = []
        if k in loan:
            r = loan[k]
            reason = re.split(r"(?<=[a-z0-9\)])\. ", r["reason"])[0].rstrip(".")
            bank = f"; bank line: {r['bank_facilities'][:160]}" if r.get("bank_facilities") and not r["bank_facilities"].startswith("none") else ""
            parts.append(f"{p['project']}: screen says {r['decision']} ({r['confidence']}): {reason}{bank} "
                         f"(Elementix, {r['source'].split(', ')[-1]}, {r['_file']})")
        elif L.get("p_financed_basis") and L["p_financed_basis"] != "not screened":
            parts.append(f"{p['project']}: p_financed {L.get('p_financed')} ({L['p_financed_basis']}; Call List {a.date})")
        if k in status:
            st = status[k]
            lenders = sorted({s["lender"].split(" (")[0] for s in st})
            parts.append(f"{len(st)} recorded loans tied to the project, lenders {', '.join(lenders)} (Elementix via loan-status, {a.date})")
        others = [kk for kk in loan if kk.endswith("|" + b) and kk != k]
        if others and k not in loan and k not in status:
            m = re.search(r"loan screen not possible \(([^)]+)\)|not loan-screened \([^)]+\)", L.get("flag", ""))
            parts.append(f"{p['project']}: not screened ({m.group(0) if m else 'not screened'})")
        for kk in others[:2]:
            r = loan[kk]
            parts.append(f"other project {key_project.get(kk, kk.split('|')[0])}: {r['decision']} ({r['confidence']}) (Elementix, {r['_file']})")
        if not parts and L.get("p_financed_basis") == "not screened":
            m = re.search(r"loan screen not possible \(([^)]+)\)|not loan-screened \([^)]+\)", L.get("flag", ""))
            parts.append(f"not on record (loan screen not run: {m.group(0) if m else 'not screened'})")
        row["financing_line"] = "; ".join(parts) if parts else NOR
        row["lender_mentions_hubspot"] = it.get("lender", []) or NOR

        # 5. submission facts
        cons = row["contacts"] if isinstance(row["contacts"], list) else []
        dm = next((c for c in cons if c["phone"] != NOR and seniority(c["title"]) >= 1 and "general" not in " ".join(c["flags"])), None)
        lend_have = []
        if k in loan and loan[k]["decision"] in ("drop", "unsure"):
            lend_have.append(f"recorded loan(s) on or near the site (Elementix screen: {loan[k]['decision']})")
        if k in loan and loan[k].get("bank_facilities") and not loan[k]["bank_facilities"].startswith("none"):
            lend_have.append("bank line in the metro (Elementix)")
        for m in it.get("lender", []):
            lend_have.append(f"{m['text']} ({m['source']})")
        struct = it.get("structure", [])
        addr = (cand.get(k, {}).get("address") or "").strip()
        addr_note = f"address on record: {addr}" if addr else "street address and parcel: " + CALL
        row["submission_facts"] = {
            "project_and_location": dict(status="have" if addr else "partial", value=f"{p['project']}, {p['market']}; {addr_note}", source=SHEET),
            "lots_or_units": dict(status="have" if p["lots"] else "call", value=f"{p['lots']} lots on the record; confirm how many this loan covers" if p["lots"] else CALL, source=SHEET if p["lots"] else None),
            "site_stage": dict(status="have", value=f"{p['type']} filed {p['filed']} ({p['days_since_filed']} days); {row['stage']}", source=SHEET + " (dated county record)"),
            "loan_type_and_structure": dict(status="partial" if struct else "call",
                                            value="; ".join(s["text"] for s in struct) + "; product and recourse still to confirm" if struct else CALL + " (construction, A&D or AD&C; recourse)",
                                            source="; ".join(s["source"] for s in struct) or None),
            "loan_amount_requested": dict(status="call", value=CALL + " (and total project cost / budget)", source=None),
            "timing": dict(status="call", value=CALL + " (when the money is needed; target close)", source=None),
            "current_lender": dict(status="partial" if lend_have else "call", value="; ".join(lend_have) + "; confirm who finances this project" if lend_have else CALL, source="Elementix / HubSpot as named" if lend_have else None),
            "decision_maker": dict(status="have" if dm else "call", value=f"{dm['name']}, {dm['title']}, {dm['phone']}" if dm else CALL + " (no senior contact with a phone on record)", source=dm["source"] if dm else None),
        }
        for v in row["submission_facts"].values():
            if v["status"] == "call":
                v["status"] = CALL
        row["flags"] = flags
        out.append(row)

    with open(os.path.join(dash, a.out), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    # self-check counts
    def has(r, fld):
        return isinstance(r["contacts"], list) and any(c[fld] != NOR for c in r["contacts"])
    n = len(out)
    print(f"builders {n}; with HubSpot company {sum(1 for r in out if r['hubspot_company_id'])}")
    print(f">=1 contact with phone {sum(has(r, 'phone') for r in out)}; with email {sum(has(r, 'email') for r in out)}; "
          f"with last note {sum(1 for r in out if r['last_note'] != NOR)}; with past projects {sum(1 for r in out if r['past_projects']['count'])}; "
          f"financing line on record {sum(1 for r in out if not r['financing_line'].startswith(NOR))}")
    print("decision maker on record", sum(1 for r in out if r["submission_facts"]["decision_maker"]["status"] == "have"))


if __name__ == "__main__":
    main()
