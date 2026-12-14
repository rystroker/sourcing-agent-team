#!/usr/bin/env python3 -I
"""Daily HubSpot company lookup for every builder a rep or Ryan can act on (Ryan, 2026-12-09: "the missing HubSpot IDs
Is problematic, It tells me that the seamless Integration does not work"). Read-only; the HubSpot connector runs the
queries (scripted pull, systems plan step 4).

Why: the Dec 9 audit found 10 of 25 Rough builders with no company on their card. Three breaks: the card never read the
registry; nothing asked HubSpot about companies made after allocation (TruForge Dec 4, TL Hardin and South Creek
Construction Dec 8); and a name tie picked the wrong record (South Creek Homes, an ownerless Impression Homes LLC).

  1. python3 -I scripts/pull_company_match.py --plan --date <today>
     Actionable builders: every Rough (slots, exits, removals) via facts.rough_state, Radar leads placed on Allocation
     (runs/<d>/radar-loaded.json), and the Allocation board (runs/<d>/launch/board-hubspot.json). Three queries:
       known  - the companies the registry already ties to them (name, owner, last contact): to pick between records
       recent - every company created since the Rough began (new records the registry has never seen)
       names  - companies whose name is one of the builders' names, as written
  2. Run each with query_crm_data (verbosityLevel LOW); scripts/pull_queue.py --harvest saves each record's content,
     one per line, to runs/<d>/raw/company-match/<name>.jsonl (format records_jsonl).
  3. python3 -I scripts/pull_company_match.py --build --date <today>
     Grades each builder: match (one or more records whose name is the builder's), wrong (a tied record whose name is
     another company's while a matching record exists), none ("not in HubSpot, checked <date>": created on Release,
     Ryan 2026-12-09). Writes data/registry/hubspot-lookup.csv (rows for today's builders replaced, others kept) and
     runs/<d>/company-match.csv, then rebuilds the registry. Exits 1, writing nothing, if a result is missing or cut off.

    python3 -I scripts/pull_company_match.py --test
Stdlib only."""
import argparse, csv, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
import pulls as P  # noqa: E402
import registry as REG  # noqa: E402

NAME = "company-match"
KNOWN_BATCH = 60   # ids per "known" query (the connector refuses a result over ~100 KB)
SINCE = "2026-11-24"   # a week before the Rough's first day: records made for it
FIELDS = "hs_object_id, name, domain, hubspot_owner_id, createdate, notes_last_contacted, state, hs_merged_object_ids"   # state: Ryan, 2026-12-11 (Impression Homes TX vs NC); merged ids: 2026-12-13 (RiverWILD)
SQL = {
    "known": "SELECT " + FIELDS + " FROM COMPANY WHERE hs_object_id IN ({ids}) LIMIT 500",
    "recent": "SELECT " + FIELDS + " FROM COMPANY WHERE createdate >= '{since}' ORDER BY createdate DESC LIMIT 500",
    "names": "SELECT " + FIELDS + " FROM COMPANY WHERE name IN ({names}) LIMIT 500",
}


def actionable(date):
    """{builder name: [registry company ids]} for every builder a rep or Ryan can act on today."""
    names = set()
    st = F.rough_state(date, exact=False)
    for r in ((st or {}).get("reps") or {}).values():
        for grp in ("slots", "exited", "removed"):
            for s in r.get(grp) or []:
                if (s.get("builder") or "").strip():
                    names.add(s["builder"].strip())
    run = os.path.join(ROOT, "runs", date)
    p = os.path.join(run, "radar-loaded.json")
    if os.path.exists(p):
        for x in json.load(open(p, encoding="utf-8")).get("rows", []):
            if x.get("where") == "Allocation" and x.get("builder"):
                names.add(x["builder"].strip())
    p = os.path.join(run, "launch", "board-hubspot.json")
    if os.path.exists(p):
        names |= {k.strip() for k in json.load(open(p, encoding="utf-8")) if not k.startswith("_")}
    reg = REG.Registry()
    out = {}
    for b in sorted(names):
        bid = reg.resolve(b)
        out[b] = [h for h in (reg.get(bid).get("hubspot_company_ids") or "").split("|") if h] if bid else []
    return out


def variants(b):
    """The builder's name as HubSpot may hold it: as written, the part in brackets, and without legal suffixes."""
    vs = {b.strip()}
    m = re.search(r"\((.*?)\)", b)
    if m:
        vs |= {m.group(1).strip(), re.sub(r"\s*\(.*?\)", "", b).strip()}
    for v in list(vs):
        base = re.sub(r",?\s+(llc|inc\.?|l\.l\.c\.)$", "", v, flags=re.I).strip()
        vs |= {base, base + " LLC", base + ", LLC", base + " Inc"}   # HubSpot's name IN is case-insensitive
    return sorted(x for x in vs if x)


def same_name(builder, company):
    """True when a HubSpot company name is this builder's: equal once normalized, or one is the other plus extra
    words, with at least two words in common ("TL Hardin" = "TL Hardin Group"; "South Creek Homes" != "South Creek Construction")."""
    a, b = REG.norm(builder), REG.norm(company)
    if not a or not b:
        return False
    for x in [a] + ([REG.paren(builder)] if REG.paren(builder) else []):
        if x == b:
            return True
        short, long_ = sorted((x.split(), b.split()), key=len)
        if len(short) >= 2 and long_[:len(short)] == short and not set(long_[len(short):]) & {"homes", "construction", "builders", "development", "communities"}:
            return True
    return False


def plan(date):
    bs = actionable(date)
    if not bs:
        print(f"no actionable builders on {date}")
        return 1
    ids = sorted({i for v in bs.values() for i in v}) or ["0"]
    names = sorted({v for b in bs for v in variants(b)})
    q = {k: t.format(ids=P.sql_list(ids), names=P.sql_list(names), since=SINCE) for k, t in SQL.items() if k != "known"}
    # 2026-12-14: one "known" query over ~400 ids came back too large for the connector to return (153 KB): batches of 60
    for i in range(0, len(ids), KNOWN_BATCH):
        q[f"known-{i // KNOWN_BATCH}"] = SQL["known"].format(ids=P.sql_list(ids[i:i + KNOWN_BATCH]))
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "since": SINCE, "builders": bs, "queries": q}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    print(f"{len(bs)} actionable builders; {sum(1 for v in bs.values() if not v)} with no company in the registry; {len(q)} queries")
    for n, s in q.items():
        print(f"\n[{n}] runs/{date}/raw/{NAME}/{n}.jsonl (records_jsonl)\n{s}")
    return 0


def grade(builders, recs, date):
    """-> lookup rows. recs: {company_id: {name, domain, owner, created, last}} from the three queries."""
    rows = []
    for b, known in sorted(builders.items()):
        matching = [cid for cid, r in recs.items() if same_name(b, r["name"])]
        tied = [cid for cid in known if cid in recs]
        for cid in sorted(set(matching) | set(tied)):
            r = recs[cid]
            verdict = "match" if cid in matching else ("wrong" if matching else "match")
            rows.append({"builder": b, "company_id": cid, "company_name": r["name"], "domain": r.get("domain", ""),
                         "owner_id": r.get("owner", ""), "created": r.get("created", ""), "last_activity": r.get("last", ""),
                         "verdict": verdict, "checked_on": date, "source": "hubspot lookup", "state": r.get("state", "")})
        if not matching and not tied:
            rows.append({"builder": b, "company_id": "", "company_name": "", "domain": "", "owner_id": "", "created": "",
                         "last_activity": "", "verdict": "none", "checked_on": date,
                         "source": "not in HubSpot: created on Release (Ryan, 2026-12-09)"})
    return rows


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    miss = [n for n in pl["queries"] if not os.path.exists(os.path.join(d, n + ".jsonl"))]
    if miss:
        print("NOT PULLED: " + ", ".join(miss) + " (nothing written)")
        return 1
    recs = {}
    # Lead thread, 2026-12-11: results saved before the query read company state would write the lookup with no state
    # and undo the state rule (Impression Homes back to Texas). A result whose query asks for state but where no record
    # carries one is an old copy: nothing is written.
    for n, q in pl["queries"].items():
        if "state" in q.split("FROM")[0]:
            _rs = [json.loads(l).get("properties", {}) for l in open(os.path.join(d, n + ".jsonl"), encoding="utf-8") if l.strip()]
            if len(_rs) > 5 and not any("state" in r for r in _rs):
                print(f"STALE: {n} has no company state on any record (an old copy; re-pull) (nothing written)")
                return 1
    for n in pl["queries"]:
        rs = [json.loads(l).get("properties", {}) for l in open(os.path.join(d, n + ".jsonl"), encoding="utf-8") if l.strip()]
        if len(rs) >= P.MAX_ROWS:
            print(f"CUT OFF at 500 rows: {n} (nothing written)")
            return 1
        for r in rs:
            cid = (r.get("hs_object_id") or "").strip()
            if cid:
                recs[cid] = {"name": html.unescape((r.get("name") or "").strip()), "domain": (r.get("domain") or "").strip(),
                             "owner": (r.get("hubspot_owner_id") or "").strip(), "state": F.state_code(r.get("state")),
                             "created": (r.get("createdate_iso") or "")[:10], "last": (r.get("notes_last_contacted_iso") or "")[:10]}
    # HubSpot's own merge list on each surviving record feeds the merge map (registry.live_id; Ryan, 2026-12-13, RiverWILD)
    REG.add_merges([(o.strip(), cid) for n in pl["queries"] for l in open(os.path.join(d, n + ".jsonl"), encoding="utf-8") if l.strip()
                    for cid, pr in [((json.loads(l).get("properties", {}).get("hs_object_id") or "").strip(), json.loads(l).get("properties", {}))]
                    for o in (pr.get("hs_merged_object_ids") or "").split(";") if cid and o.strip()], date)
    rows = grade(pl["builders"], recs, date)
    write(rows, date)
    return 0


def write(rows, date):
    today = {r["builder"] for r in rows}
    keep = [r for r in REG.load_lookup() if r["builder"] not in today]
    os.makedirs(os.path.dirname(REG.LOOKUP), exist_ok=True)
    for path, data in ((REG.LOOKUP, keep + rows), (os.path.join(ROOT, "runs", date, "company-match.csv"), rows)):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=REG.LOOKUP_COLS); w.writeheader(); w.writerows(data)
    REG.build(date)
    n = lambda v: len({r["builder"] for r in rows if r["verdict"] == v})
    print(f"company-match: {len(today)} builders; linked {n('match')}; wrong record set aside {n('wrong')}; "
          f"not in HubSpot {n('none')} ({', '.join(sorted(r['builder'] for r in rows if r['verdict'] == 'none')) or 'none'})")


def self_test():
    recs = {"62139887013": {"name": "TruForge Homes", "owner": "404745642"},
            "62247136864": {"name": "TL Hardin", "owner": "81820750"},
            "56020387354": {"name": "South Creek Homes"}, "62247134311": {"name": "South Creek Construction", "owner": "81820750"},
            "17254236760": {"name": "IMPRESSION HOMES LLC"}, "44952823968": {"name": "Impression Homes", "owner": "404745642", "last": "2026-12-03"}}
    b = {"TruForge Homes": [], "TL Hardin Group": [], "South Creek Construction": ["56020387354"],
         "Impression Homes": ["17254236760"], "Level Up Contracting": []}
    rows = grade(b, recs, "2026-12-09")
    v = {(r["builder"], r["company_id"]): r["verdict"] for r in rows}
    ok = [v[("TruForge Homes", "62139887013")] == "match", v[("TL Hardin Group", "62247136864")] == "match",
          v[("South Creek Construction", "56020387354")] == "wrong", v[("South Creek Construction", "62247134311")] == "match",
          v[("Impression Homes", "44952823968")] == "match", v[("Level Up Contracting", "")] == "none",
          not same_name("South Creek Construction", "South Creek Homes")]
    print("company-match self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--build", action="store_true"); g.add_argument("--test", action="store_true")
    a = ap.parse_args()
    sys.exit(self_test() if a.test else plan(a.date) if a.plan else build(a.date))
