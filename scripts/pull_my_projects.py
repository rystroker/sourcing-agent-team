#!/usr/bin/env python3 -I
"""My Projects on the Call Sheets, pulled from HubSpot with every update (Ryan, 2026-12-07: "why is the 'DATA OK' If I'm
also seeing this" -- My Projects read "Not pulled from HubSpot for this run" because the Dec 4 pull was a one-off).
Read-only; the HubSpot connector runs the queries, no script calls HubSpot itself. Same pattern as pull_board_hubspot.py.

  1. python3 -I scripts/pull_my_projects.py --plan --date <today>
     Prints two queries. Run "companies" with query_crm_data (verbosityLevel LOW) and save the tool's raw JSON result
     verbatim to runs/<today>/raw/my-projects/companies.json. Then --plan again prints "deals" with the company ids filled
     in; save its "Dataset TSV" block, header included, to runs/<today>/raw/my-projects/deals.tsv.
  2. python3 -I scripts/pull_my_projects.py --build --date <today>
     Writes companies.csv and deals.csv in the shape scripts/rough_kpi.py my_projects() reads, and pulled.json (UTC).
     Exits 1, writing nothing, if a result is missing: data_health.py then shows "Not pulled today: My Projects" and
     check_run.py "HubSpot fresh" fails.
Stdlib only."""
import argparse, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNERS = {"404745642": "Ben Conte", "81820750": "Michael Lipman"}
LIFE = ("salesqualifiedlead", "opportunity", "customer")
COMPANIES = ("SELECT hs_object_id, name, hubspot_owner_id, lifecyclestage, hs_v2_date_entered_salesqualifiedlead, "
             "hs_last_logged_call_date, hs_last_logged_outgoing_email_date FROM COMPANY WHERE hubspot_owner_id IN ({o}) "
             "AND lifecyclestage IN ({l}) LIMIT 500").format(o=", ".join(f"'{x}'" for x in OWNERS), l=", ".join(f"'{x}'" for x in LIFE))
DEALS = ("SELECT hs_object_id, dealname, dealstage, amount, hubspot_owner_id, hs_v2_date_entered_current_stage, createdate, "
         "COMPANY.hs_object_id FROM DEAL WHERE COMPANY.hs_object_id IN ({ids}) LIMIT 500")


def companies(raw):
    p = os.path.join(raw, "companies.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    out = []
    for x in d.get("results", []):
        c = json.loads(x["content"]) if isinstance(x.get("content"), str) else x
        out.append(c.get("properties", c))
    return out


def day(v):
    """A HubSpot date: ISO text, or epoch milliseconds."""
    v = str(v or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", v):
        return v[:10]
    if v.isdigit():
        return dt.datetime.fromtimestamp(int(v) / 1000, dt.timezone.utc).date().isoformat()
    return ""


def tsv(p):
    lines = [l for l in open(p, encoding="utf-8").read().splitlines() if l.strip()]
    if not lines:
        return []
    head = [re.search(r"\[([^\]]+)\]", h).group(1) if "[" in h else h for h in lines[0].split("\t")]
    rows = []
    for l in lines[1:]:
        r = dict(zip(head, l.split("\t")))
        # two columns share the name hs_object_id: the deal id comes first, the company id second
        vals = l.split("\t")
        ids = [vals[i] for i, h in enumerate(head) if h == "hs_object_id"]
        r["deal_id"], r["company_id"] = (ids + ["", ""])[:2]
        rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    raw = os.path.join(ROOT, "runs", a.date, "raw", "my-projects")
    os.makedirs(raw, exist_ok=True)
    cs = companies(raw)
    if a.plan:
        q = {"companies": COMPANIES}
        print("[companies] save the raw JSON result to", os.path.relpath(os.path.join(raw, "companies.json"), ROOT))
        print(COMPANIES)
        if cs is not None:
            q["deals"] = DEALS.format(ids=",".join(f"'{c['hs_object_id']}'" for c in cs))
            print("\n[deals] save the Dataset TSV to", os.path.relpath(os.path.join(raw, "deals.tsv"), ROOT))
            print(q["deals"])
        json.dump({"date": a.date, "queries": q}, open(os.path.join(raw, "plan.json"), "w"), indent=1)   # scripts/pull_queue.py reads it
        return 0
    dp = os.path.join(raw, "deals.tsv")
    if cs is None or not os.path.exists(dp):
        print("NOT PULLED TODAY: My Projects (companies.json or deals.tsv missing); nothing written", file=sys.stderr)
        return 1
    # the board's own builder name for a HubSpot company (board pull, then the Rough's slots), so a builder whose HubSpot
    # name differs from Keenan's ("JR Homes of Alabama LLC" / "JR Homes") still matches its project
    rev = {}
    bp = os.path.join(ROOT, "runs", a.date, "launch", "board-hubspot.json")
    if os.path.exists(bp):
        rev = {v.get("hubspot_company_id"): k for k, v in json.load(open(bp, encoding="utf-8")).items()
               if isinstance(v, dict) and v.get("hubspot_company_id")}
    sys.path.insert(0, os.path.join(ROOT, "scripts")); import facts as _RF   # the Rough through facts.py (step 6)
    _st = _RF.rough_state(a.date)
    if _st:
        for r in _st.get("reps", {}).values():
            for sl in r.get("slots", []):
                if sl.get("company_id") and sl.get("builder"):
                    rev.setdefault(str(sl["company_id"]), sl["builder"])
    def _outs():
        return [open(os.path.join(raw, n), "rb").read() if os.path.exists(os.path.join(raw, n)) else None for n in ("companies.csv", "deals.csv")]
    _before = _outs()
    with open(os.path.join(raw, "companies.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company_id", "name", "owner_id", "lifecyclestage", "engaged_date", "last_call", "last_email", "num_deals", "sheet_builder"])
        deals = tsv(dp)
        nd = {}
        for d in deals:
            nd[d["company_id"]] = nd.get(d["company_id"], 0) + 1
        for c in cs:
            # engaged date: the system stage date (reference/hubspot.md: the custom engaged_date is stale); the company
            # name doubles as sheet_builder so rough_kpi can match a builder by name when its id is not on the ranking
            w.writerow([c["hs_object_id"], c.get("name", ""), c.get("hubspot_owner_id", ""), c.get("lifecyclestage", ""),
                        day(c.get("hs_v2_date_entered_salesqualifiedlead_iso") or c.get("hs_v2_date_entered_salesqualifiedlead")),
                        day(c.get("hs_last_logged_call_date_iso") or c.get("hs_last_logged_call_date")),
                        day(c.get("hs_last_logged_outgoing_email_date_iso") or c.get("hs_last_logged_outgoing_email_date")),
                        nd.get(c["hs_object_id"], 0), rev.get(c["hs_object_id"]) or c.get("name", "")])
    with open(os.path.join(raw, "deals.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["deal_id", "company_id", "dealname", "dealstage", "amount", "owner_id", "entered_current_stage", "createdate"])
        for d in deals:
            st = re.search(r"\((\d+)\)", d.get("dealstage", ""))
            ow = re.search(r"\((\d+)\)", d.get("hubspot_owner_id", ""))
            w.writerow([d["deal_id"], d["company_id"], d.get("dealname", "").strip(), st.group(1) if st else d.get("dealstage", ""),
                        "" if d.get("amount") == "Unassigned" else d.get("amount", ""), ow.group(1) if ow else "",
                        day(d.get("hs_v2_date_entered_current_stage")), day(d.get("createdate"))])
    new = {"date": a.date, "pulled_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "companies": len(cs), "deals": len(deals)}
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import pulls as P   # same saved results, same pull time (systems plan step 5)
    pj = os.path.join(raw, "pulled.json")
    P.keep_stamp(pj, new, "pulled_at", raw_dir=raw)   # the query time of the saved results (Ryan, 2026-12-11)
    json.dump(new, open(pj, "w"))
    print(f"My Projects pull: {len(cs)} companies, {len(deals)} deal links; runs/{a.date}/raw/my-projects/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
