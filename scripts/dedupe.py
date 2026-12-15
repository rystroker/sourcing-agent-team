#!/usr/bin/env python3
"""Duplicates, decided in one place: the registry (Ryan, 2026-12-10, "a", the systems-engineer version: "exact keys
auto-link, name and location only raise candidates, Ron's merge list is a generated view").

A builder on our lists (the Call List's call-window builders and every Rough builder) is matched to HubSpot companies by:
  exact keys  -> link (a lookup row "match", source "exact key: <kind>"); a later create is skipped:
     email    a contact email we hold for the builder is on a HubSpot contact of that company
     phone    the same, by the last 10 digits (HubSpot hs_searchable_calculated_phone_number)
     domain   the builder's business email domain (not gmail and the like) is the company's domain
  candidates -> held for a person, never linked:
     name     the name's core (legal suffix and generic words off, "A / B" split) equals a HubSpot company's core
A verdict a person gives (data/registry/dupe-verdicts.csv: builder, company_id, verdict same|different) is final: the
pair is never raised again; "same" links it.

Nothing personal is written: emails and phones become 16-hex hashes before they leave memory; files hold ids, kinds
and hashes only. Read-only on HubSpot; the pull queue runs the queries (reference/pull-queue.json "dedupe").

  python3 -I scripts/dedupe.py --plan  --date D     # runs/D/raw/dedupe/plan.json: the queries
  python3 -I scripts/dedupe.py --build --date D     # evidence, links, runs/D/duplicates.md (held pairs + Ron's merge list)
  python3 -I scripts/dedupe.py --test
Stdlib only."""
import argparse, csv, glob, hashlib, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as REG  # noqa: E402
import pulls as P  # noqa: E402

NAME = "dedupe"
EVID = os.path.join(ROOT, "data", "registry", "dupe-evidence.csv")
VERD = os.path.join(ROOT, "data", "registry", "dupe-verdicts.csv")
EV_COLS = ["date", "builder", "company_id", "kind", "action"]
FREE = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "icloud.com", "att.net", "comcast.net",
        "live.com", "msn.com", "me.com", "bellsouth.net", "verizon.net", "protonmail.com", "ymail.com", "nc.rr.com", "ctc.net",
        "rr.com", "charter.net", "sbcglobal.net", "earthlink.net", "mail.com"}
COMMON = {"new", "clear", "cross", "family", "raleigh", "durham", "designer", "baker", "precision", "triple", "partners",
          "city", "four", "level", "south", "concept"}   # a core this common searches by the full name instead
BAD_TAGS = ("risky", "unknown", "employer", "work at", "invalid")   # an email so tagged is not the builder's: no key
GENERIC = {"homes", "home", "builders", "builder", "building", "construction", "constructions", "custom", "company", "co",
           "group", "development", "developers", "real", "estate", "investments", "investment", "contracting", "contractors",
           "the", "and", "of", "properties", "residential", "design", "build", "enterprises"}


def hkey(v):
    """An email (lower case) or a phone (last 10 digits) -> a 16-hex hash; '' when it is neither."""
    v = (v or "").strip().lower()
    t = re.search(r"\[email:[a-z0-9.-]*:([0-9a-f]{16})\]|\[phone:([0-9a-f]{16})\]", v)
    if t:   # a redaction token (lib/pii.py, 2026-12-15): it carries this same hash, never the value
        return t.group(1) or t.group(2)
    if "@" in v:
        v = re.sub(r"\s*\(.*$", "", v).strip()
    else:
        d = re.sub(r"\D", "", v)
        v = d[-10:] if len(d) >= 10 else ""
    return hashlib.sha256(v.encode()).hexdigest()[:16] if v else ""


def core(name):
    """'SKYLINE HOME BUILDERS LLC' -> 'skyline'; 'MX4 Real Estate & Investments Group / MX4 Construction' -> 'mx4'."""
    first = (name or "").split(" / ")[0]
    words = [w for w in REG.norm(first).split() if w not in GENERIC]
    return " ".join(words)


def _split(v):
    return [x.strip() for x in re.split(r"[;/,]", v or "") if x.strip()]


def list_builders(date):
    """{builder: [known HubSpot ids]}: the Call List's call-window builders and every Rough builder."""
    out = {}
    cl = os.path.join(ROOT, "runs", date, "call-list.csv")
    for r in (P.rd(cl) if hasattr(P, "rd") else csv.DictReader(open(cl, encoding="utf-8"))) if os.path.exists(cl) else []:
        if (r.get("call_window") or "") == "in window":
            out.setdefault(r["builder"], [])
    reg = REG.Registry()
    for b in list(out):
        bid = reg.resolve(b)
        out[b] = [h for h in ((reg.get(bid) or {}).get("hubspot_company_ids") or "").split("|") if h] if bid else []
    return out


def builder_contacts(date):
    """{builder: {"emails": [...], "phones": [...]}} from the contact files we hold (Keenan's lead tab; paid Elementix)."""
    out = {}
    files = [os.path.join(ROOT, "runs", date, "new-leads-contacts.csv")] + sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-contacts-elementix.csv")))
    for p in files:
        if not os.path.exists(p) or p.split(os.sep)[-2] > date:
            continue
        for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
            b = r.get("builder", "")
            c = out.setdefault(b, {"emails": [], "phones": []})
            for n in "12":
                c["emails"] += [e for e in _split(r.get(f"contact_{n}_emails")) if "@" in e and not any(t in e.lower() for t in BAD_TAGS)]
                c["phones"] += [x for x in _split(r.get(f"contact_{n}_phones")) if len(re.sub(r"\D", "", x)) >= 10]
    return out


def own_domain(builder, dom):
    """A domain is the builder's own only when it carries the builder's name (exeterbuilding.test for Exeter Building;
    not an employer's domain)."""
    words = [w for w in core(builder).split() if len(w) >= 3] or REG.norm(builder).split()[:1]
    d = re.sub(r"[^a-z0-9]", "", dom.split(".")[0])
    return any(w.replace(" ", "") in d for w in words)


def plan(date):
    bs = list_builders(date)
    cons = builder_contacts(date)
    emails = sorted({re.sub(r"\s*\(.*$", "", e).strip().lower() for b in bs for e in cons.get(b, {}).get("emails", [])})
    phones = sorted({re.sub(r"\D", "", x)[-10:] for b in bs for x in cons.get(b, {}).get("phones", [])})
    domains = sorted({e.split("@")[1] for b in bs for e in (re.sub(r"\s*\(.*$", "", x).strip().lower() for x in cons.get(b, {}).get("emails", []))
                      if "@" in e and e.split("@")[1] not in FREE and own_domain(b, e.split("@")[1])})
    cores = sorted({(core(b) if core(b).split()[0] not in COMMON else REG.norm(b.split(" / ")[0]))
                    for b in bs if len(core(b)) >= 3})
    q = {}
    if emails:
        q["contacts_email"] = (f"SELECT hs_object_id, email, phone, mobilephone, associatedcompanyid FROM CONTACT WHERE email IN ({P.sql_list(emails)}) LIMIT 500")
    # phones: HubSpot blocks its normalized phone field from queries (2026-12-10); a phone counts when a contact found by
    # email carries it. A phone-only match is the next step (see the open-items register).
    if domains:
        q["company_domain"] = f"SELECT hs_object_id, name, domain FROM COMPANY WHERE domain IN ({P.sql_list(domains)}) LIMIT 500"
    n = 5   # one LIKE per core; 2026-12-14: 20 LIKEs per query timed out in HubSpot's search twice; 5 per query
    for i in range(0, len(cores), n):
        likes = " OR ".join(f"name LIKE '%{c.replace(chr(39), '')}%'" for c in cores[i:i + n])
        q[f"company_name_{i // n}"] = f"SELECT hs_object_id, name, domain FROM COMPANY WHERE {likes} LIMIT 500"
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "builders": sorted(bs), "queries": q}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    print(f"{len(bs)} list builders; {len(emails)} emails, {len(phones)} phones, {len(domains)} domains, {len(cores)} name cores; {len(q)} queries")
    for n, s in q.items():
        print(f"\n[{n}]\n{s}")
    return 0


def evaluate(bs, cons, hits, companies, verdicts):
    """Pure. bs {builder: [ids]}; cons {builder: {emails, phones}}; hits {hash or 'd:'+domain: {company ids}};
    companies {id: name}; verdicts {(builder, id): same|different}. -> [(builder, company_id, kind, action)]"""
    out = []
    for b, ids in sorted(bs.items()):
        c = cons.get(b, {"emails": [], "phones": []})
        exact, other = {}, {}
        for e in c["emails"]:
            dom = re.sub(r"\s*\(.*$", "", e).strip().lower().split("@")[-1]
            for cid in hits.get(hkey(e), ()):
                if dom in FREE or own_domain(b, dom):
                    exact.setdefault(cid, "email")
                else:   # an address at another company (Alan Banks at Keystone; someone@bigemployer.test): a person decides
                    other.setdefault(cid, "email at another company")
            if dom and dom not in FREE and own_domain(b, dom):
                for cid in hits.get("d:" + dom, ()):
                    exact.setdefault(cid, "domain")
        for x in c["phones"]:
            for cid in hits.get(hkey(x), ()):
                if cid in other:
                    continue   # the same person whose email sits at another company: a person decides
                exact.setdefault(cid, "phone")
        for cid, kind in sorted(exact.items()):
            v = verdicts.get((b, cid))
            if cid in ids or v == "different":
                continue
            out.append((b, cid, kind, "link"))
        for cid, kind in sorted(other.items()):
            v = verdicts.get((b, cid))
            if cid in ids or cid in exact or v == "different":
                continue
            out.append((b, cid, kind, "link" if v == "same" else "held"))
        cb = core(b)
        for cid, nm in sorted(companies.items()):
            if cid in ids or cid in exact or cid in other or not cb or core(nm) != cb:
                continue
            if len(cb.split()) == 1 and cb in COMMON and REG.norm(nm) != REG.norm(b.split(" / ")[0]):
                continue   # "raleigh", "new": too common to raise on the core alone
            v = verdicts.get((b, cid))
            if v == "different":
                continue
            out.append((b, cid, "name", "link" if v == "same" else "held"))
    return out


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    miss = [n for n in pl["queries"] if not os.path.exists(os.path.join(d, n + ".jsonl"))]
    if miss:
        print("NOT PULLED: " + ", ".join(miss))
        return 1
    hits, companies = {}, {}
    for n in pl["queries"]:
        recs = [json.loads(l).get("properties", {}) for l in open(os.path.join(d, n + ".jsonl"), encoding="utf-8") if l.strip()]
        if len(recs) >= P.MAX_ROWS:
            print(f"CUT OFF at 500 rows: {n} (nothing written)")
            return 1
        for r in recs:
            if n == "contacts_email":
                cid = (r.get("associatedcompanyid") or "").strip()
                if cid:
                    for v in (r.get("email"), r.get("phone"), r.get("mobilephone")):
                        if hkey(v):
                            hits.setdefault(hkey(v), set()).add(cid)
                    companies.setdefault(cid, html.unescape(r.get("associatedcompanyid_formatted") or ""))
            else:
                cid = (r.get("hs_object_id") or "").strip()
                if cid:
                    companies[cid] = html.unescape(r.get("name", ""))
                    if n == "company_domain" and r.get("domain"):
                        hits.setdefault("d:" + r["domain"].strip().lower(), set()).add(cid)
    bs = {b: ids for b, ids in list_builders(date).items() if b in set(pl["builders"])}
    verdicts = {(r["builder"], r["company_id"]): r["verdict"] for r in (csv.DictReader(open(VERD, encoding="utf-8")) if os.path.exists(VERD) else [])}
    ev = evaluate(bs, builder_contacts(date), hits, companies, verdicts)
    write(date, ev, companies)
    return 0


def write(date, ev, companies):
    old = list(csv.DictReader(open(EVID, encoding="utf-8"))) if os.path.exists(EVID) else []
    seen = {(r["builder"], r["company_id"], r["kind"]) for r in old}
    new = [{"date": date, "builder": b, "company_id": c, "kind": k, "action": a} for b, c, k, a in ev if (b, c, k) not in seen]
    with open(EVID, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EV_COLS); w.writeheader(); w.writerows(old + new)
    links = [x for x in ev if x[3] == "link"]
    if links:   # exact key (or a person's "same") -> the registry links the record
        rows = REG.load_lookup()
        have = {(r["builder"], r["company_id"]) for r in rows}
        for b, c, k, _ in links:
            if (b, c) not in have:
                rows.append({"builder": b, "company_id": c, "company_name": companies.get(c, ""), "domain": "", "owner_id": "",
                             "created": "", "last_activity": "", "verdict": "match", "checked_on": date, "source": f"exact key: {k}"})
        with open(REG.LOOKUP, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=REG.LOOKUP_COLS); w.writeheader(); w.writerows(rows)
        REG.build(date)
    reg = REG.Registry()
    held = [x for x in ev if x[3] == "held"]
    multi = []
    for b in sorted({x[0] for x in ev} | set(list_builders(date))):
        bid = reg.resolve(b)
        ids = [h for h in ((reg.get(bid) or {}).get("hubspot_company_ids") or "").split("|") if h] if bid else []
        if len(ids) > 1:
            multi.append((b, ids))
    L = [f"# Possible duplicates, {date}", "", "Generated by `scripts/dedupe.py` from the registry. Exact keys (contact email, "
         "phone, business domain) link records on their own; a shared name is only a candidate. Settle a pair in "
         "`data/registry/dupe-verdicts.csv` (same / different): it is never asked again.", "",
         f"## Held for Ryan: same builder? ({len(held)})", "", "| Builder | HubSpot company | Why |", "|---|---|---|"]
    L += [f"| {b} | {companies.get(c, '')} ({c}) | {'same name core' if k == 'name' else k} |" for b, c, k, _ in held] or ["| none | | |"]
    L += ["", f"## Linked today by an exact key ({len(links)})", "", "| Builder | HubSpot company | Key |", "|---|---|---|"]
    L += [f"| {b} | {companies.get(c, '')} ({c}) | {k} |" for b, c, k, _ in links] or ["| none | | |"]
    L += ["", f"## Ron's merge list: builders with 2+ HubSpot records ({len(multi)})", "", "| Builder | Records |", "|---|---|"]
    L += [f"| {b} | {', '.join(ids)} |" for b, ids in multi] or ["| none | |"]
    out = os.path.join(ROOT, "runs", date, "duplicates.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{len(links)} linked by exact key, {len(held)} held, {len(multi)} on Ron's merge list -> {os.path.relpath(out, ROOT)}")


def _test():
    bs = {"Evans Coghill Homes": [], "SKYLINE HOME BUILDERS LLC": [], "Exeter Building Company": ["1"], "Tiara Homes": []}
    cons = {"Evans Coghill Homes": {"emails": ["pat@keystoneexample.test (deliverable)"], "phones": []},
            "Tiara Homes": {"emails": ["owner@tiaraexample.test"], "phones": ["555-010-0001"]},
            "Exeter Building Company": {"emails": ["info@exeterbuilding.test"], "phones": []}}
    hits = {hkey("pat@keystoneexample.test"): {"48"}, hkey("5550100001"): {"77"}, "d:exeterbuilding.test": {"1"}}
    companies = {"391": "Skyline Homes", "48": "Keystone Custom Homes", "500": "Skyline Partners Capital"}
    ev = evaluate(bs, cons, hits, companies, {})
    ok = [("Evans Coghill Homes", "48", "email at another company", "held") in ev, ("SKYLINE HOME BUILDERS LLC", "391", "name", "held") in ev,
          not any(x[0] == "Exeter Building Company" for x in ev),                    # already linked: nothing raised
          ("Tiara Homes", "77", "phone", "link") in ev,
          not any(x[1] == "500" for x in ev),                                         # 'skyline partners capital' core differs
          core("MX4 Real Estate & Investments Group / MX4 Construction") == "mx4", core("SKYLINE HOME BUILDERS LLC") == "skyline",
          len(hkey("Owner@Tiaraexample.test (deliverable)")) == 16 and hkey("x") == "",
          own_domain("Exeter Building Company", "exeterbuilding.test"), not own_domain("CMC Enterprises", "bigemployer.test")]
    ev2 = evaluate(bs, cons, hits, companies, {("SKYLINE HOME BUILDERS LLC", "391"): "different"})
    ok += [not any(x[1] == "391" for x in ev2)]
    ev3 = evaluate({"CMC Enterprises": []}, {"CMC Enterprises": {"emails": ["someone@bigemployer.test"], "phones": []}},
                   {hkey("someone@bigemployer.test"): {"9"}}, {}, {})
    ok += [ev3 == [("CMC Enterprises", "9", "email at another company", "held")]]
    ev4 = evaluate({"Evans Coghill Homes": [], "Raleigh Custom Homes": []},
                   {"Evans Coghill Homes": {"emails": ["pat@keystoneexample.test"], "phones": ["555-010-0002"]}},
                   {hkey("pat@keystoneexample.test"): {"48"}, hkey("5550100002"): {"48"}}, {"61": "Build Raleigh LLC"}, {})
    ok += [ev4 == [("Evans Coghill Homes", "48", "email at another company", "held")]]   # phone does not link it; no Raleigh pair                                                                 # another employer's address links nothing                                       # a person's verdict is final
    print("dedupe self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--build", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    sys.exit(_test() if a.test else plan(a.date) if a.plan else build(a.date) if a.build else ap.print_help())
