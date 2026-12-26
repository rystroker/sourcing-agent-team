#!/usr/bin/env python3 -I
"""HubSpot facts for the companies behind Keenan's lead tabs, pulled by script (systems plan step 4; Ryan, 2026-12-09:
"Pulls are scripts with schemas; nothing typed by hand"). scripts/lead_triage.py worked_index reads the file to keep a
worked builder's filing off the triage list (Ryan, 2026-12-08). Read-only; the HubSpot connector runs the queries.

  1. python3 -I scripts/pull_lead_hubspot.py --plan --date <today> [--snap <sheet snapshot>]
     Lists the company ids: Keenan's in_hubspot link on each lead row, a High match in the Radar's
     dashboards/gtm-strategist/radar/data/hubspot_matches.json for the lead's builder, and any HubSpot id the registry
     (data/registry/builders.csv) holds for that builder. Writes runs/<today>/raw/lead-hubspot/plan.json with one
     query per 150 companies (lifecyclestage, engagement_status, lead_disposition, hubspot_owner_id,
     num_associated_deals) and prints them.
  2. Run each with query_crm_data (verbosityLevel LOW). The result is one JSON record per company: save each record's
     "content" string verbatim, one per line, to runs/<today>/raw/lead-hubspot/<name>.jsonl (no records: an empty file).
  3. python3 -I scripts/pull_lead_hubspot.py --build --date <today>
     Writes runs/<today>/lead-hubspot.json ({"_pulled_at","_date","_source","_query","_not_returned","companies":{id:
     {lifecyclestage, engagement_status, lead_disposition, owner_id, deals}}}) after it validates against
     schemas/pulls/lead-hubspot.json.json. Exits 1, writing nothing, if a result is missing, cut off or invalid.
Stdlib only."""
import argparse, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
import pulls as P  # noqa: E402

CHUNK = 150
NAME = "lead-hubspot"
# A plain COMPANY select returns one JSON record per company with internal values (lifecyclestage '1191618385', owner
# id digits); HubSpot leaves out properties with no value, so a missing key = blank (deals: 0). One query per 150 ids.
SQL = {"companies": "SELECT hs_object_id, lifecyclestage, engagement_status, lead_disposition, hubspot_owner_id, "
                    "num_associated_deals FROM COMPANY WHERE hs_object_id IN ({ids}) LIMIT 500"}
LEAD_FILES = ("new-leads-*.json", "held-leads-*.json", "tab-*leads*.json")


def lead_tabs(snap):
    """[(file group, rows as dicts)] for every lead tab in data/sheet-<snap>/raw that carries Keenan's in_hubspot column.
    Split files (held-leads-00, -01) share the first file's header."""
    out = []
    raw = os.path.join(ROOT, "data", f"sheet-{snap}", "raw")
    for pat in LEAD_FILES:
        groups = {}
        for p in sorted(glob.glob(os.path.join(raw, pat))):
            groups.setdefault(re.sub(r"-\d+\.json$", "", os.path.basename(p)), []).append(p)
        for g, ps in groups.items():
            rows = []
            for p in ps:
                rows += json.load(open(p, encoding="utf-8"))
            if not rows or "in_hubspot" not in rows[0]:
                continue
            h = rows[0]
            out.append((g, [dict(zip(h, r + [""] * (len(h) - len(r)))) for r in rows[1:] if any(str(c).strip() for c in r)]))
    return out


def newest_snap(date):
    snaps = sorted({p.split(os.sep)[-3][len("sheet-"):] for pat in LEAD_FILES
                    for p in glob.glob(os.path.join(ROOT, "data", "sheet-*", "raw", pat))})
    snaps = [s for s in snaps if s <= date and lead_tabs(s)]
    return snaps[-1] if snaps else None


def company_ids(snap):
    """{company id: why} for every lead row's builder."""
    import registry as REG
    reg = REG.Registry()
    hm = os.path.join(ROOT, "dashboards", "gtm-strategist", "radar", "data", "hubspot_matches.json")
    high = {}
    if os.path.exists(hm):
        d = json.load(open(hm, encoding="utf-8"))
        for x in REG.drop_wrong_matches(d["rows"] if isinstance(d, dict) else d):
            if x.get("match_confidence") == "High" and x.get("hubspot_record_id"):
                high.setdefault(F.norm(x.get("builder")), str(x["hubspot_record_id"]))
    ids = {}
    for g, rows in lead_tabs(snap):
        for r in rows:
            b = (r.get("builder") or "").strip()
            m = re.search(r"/record/0-2/(\d+)", r.get("in_hubspot") or "")
            if m:
                ids.setdefault(m.group(1), f"link on the lead upload ({g})")
            if F.norm(b) in high:
                ids.setdefault(high[F.norm(b)], "High match in hubspot_matches.json")
            bid = reg.resolve(b, m.group(1) if m else None)
            for h in (reg.get(bid).get("hubspot_company_ids") or "").split("|") if bid else []:
                if h:
                    ids.setdefault(h, f"registry {bid}")
    return ids


def plan(date, snap=None):
    snap = snap or newest_snap(date)
    if not snap:
        print(f"no sheet snapshot with lead tabs on or before {date}")
        return 1
    ids = company_ids(snap)
    uniq = sorted(ids)
    q = {}
    for n in range(0, len(uniq), CHUNK):
        part = P.sql_list(uniq[n:n + CHUNK])
        for kind, tpl in SQL.items():
            q[f"{kind}-{n // CHUNK}"] = tpl.format(ids=part)
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "snap": snap, "companies": ids, "queries": q}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    why = {}
    for v in ids.values():
        k = v.split(" (")[0].split(" B")[0]
        why[k] = why.get(k, 0) + 1
    print(f"{len(uniq)} lead companies from data/sheet-{snap} (" + ", ".join(f"{k} {n}" for k, n in why.items()) + f"); {len(q)} queries")
    for name, s in q.items():
        print(f"\n[{name}] save each record's content, one per line, to runs/{date}/raw/{NAME}/{name}.jsonl\n{s}")
    return 0


def _int(v):
    v = (v or "").strip()
    return int(float(v)) if re.match(r"^\d+(\.\d+)?$", v) else 0


def records(path):
    """A saved .jsonl result -> {company id: properties}. Each line is one record's "content", verbatim."""
    out = {}
    for n, l in enumerate(open(path, encoding="utf-8"), start=1):
        if not l.strip():
            continue
        try:
            x = json.loads(l)
        except ValueError as e:
            raise SystemExit(f"{path} line {n}: not a saved record ({e}); save each record's content verbatim")
        pr = x.get("properties", x)
        if pr.get("hs_object_id"):
            out[str(pr["hs_object_id"]).strip()] = pr
    return out


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    miss = [n for n in pl["queries"] if not os.path.exists(os.path.join(d, n + ".jsonl"))]
    if miss:
        print("NOT PULLED: " + ", ".join(miss) + f" ({NAME}.json not written)")
        return 1
    co, cut = {}, []
    for name in pl["queries"]:
        recs = records(os.path.join(d, name + ".jsonl"))
        if len(recs) >= P.MAX_ROWS:
            cut.append(name)
        for cid, pr in recs.items():
            co[cid] = {"lifecyclestage": (pr.get("lifecyclestage") or "").strip(),
                       "engagement_status": (pr.get("engagement_status") or "").strip(),
                       "lead_disposition": (pr.get("lead_disposition") or "").strip(),
                       "owner_id": (pr.get("hubspot_owner_id") or "").strip(), "deals": _int(pr.get("num_associated_deals"))}
    if cut:
        print("CUT OFF at 500 rows: " + ", ".join(cut) + f" (lower CHUNK; {NAME}.json not written)")
        return 1
    out = {"_pulled_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "_date": date,
           "_source": f"HubSpot COMPANY query_crm_data, read-only; companies behind the lead upload (data/sheet-{pl['snap']})",
           "_query": pl["queries"], "_not_returned": sorted(set(pl["companies"]) - set(co)),
           "companies": {k: co[k] for k in sorted(co) if k in pl["companies"]}}
    s = P.schema_for(NAME + ".json")
    errs = P.check(out, s["schema"])
    if errs:
        print(f"INVALID ({NAME}.json not written):\n  - " + "\n  - ".join(errs[:20]))
        return 1
    p = os.path.join(ROOT, "runs", date, NAME + ".json")
    json.dump(P.keep_stamp(p, out), open(p, "w", encoding="utf-8"), indent=1)
    print(f"{NAME}.json: {len(out['companies'])} companies, pulled {out['_pulled_at']}"
          + (f"; {len(out['_not_returned'])} ids not returned by HubSpot (merged or deleted): {', '.join(out['_not_returned'])}" if out["_not_returned"] else ""))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--snap", help="sheet snapshot with the lead tabs (default: newest on or before --date)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    sys.exit(plan(a.date, a.snap) if a.plan else build(a.date))
