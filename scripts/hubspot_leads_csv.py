#!/usr/bin/env python3
"""One HubSpot Lead per qualified project: runs/<date>/qualified.json -> runs/<date>/hubspot-leads.csv.

Columns are the MVP fields (mvp == yes) of Ron's lead field spec
(runs/2026-12-10/outreach-alignment/lead-fields-for-ron.csv on claude/outreach-alignment-2026-12-10).
Ron's team creates these Leads once he grants Lead-create permission; this script writes a file only and calls
nothing.

Every value comes from the repo: lead rows from runs/<date>/lead-triage.json, else lead-attached.json (match by id);
Projects & land rows from runs/<date>/candidates.csv (match by key). A value not on record stays blank; nothing is
estimated. No phone number or email address is ever written (contacts live in HubSpot, never in git): every value is
scanned and any that looks like one is blanked.

  python3 -I scripts/hubspot_leads_csv.py --date 2026-12-10
  python3 -I scripts/hubspot_leads_csv.py --test
"""
import argparse, csv, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# mvp == yes rows of lead-fields-for-ron.csv, in spec order
COLUMNS = ["ao_project_key", "project_name", "site_code", "street", "city", "county", "state", "market",
           "number_of_lots", "project_type", "signal_type", "signal_date", "loan_check", "qualified_date"]

LOAN_OPTIONS = ["CLEAR", "NO ADDRESS", "NO DATA", "LOAN INTEL", "UNCLEAR", "LOAN IN PLACE"]
SIGNAL_OPTIONS = ["Plat recorded", "Plan filed", "Plan approved", "Lot purchase deed", "Loan paid off"]
TYPE_BY_LEAD_KIND = {"Finished lots": "Finished lots (plat recorded)",
                     "Land development": "Land development (plan filed)"}
TYPE_BY_PROJECT_TYPE = {"Project (subdivided)": "Finished lots (plat recorded)",
                        "Project (plan filed)": "Land development (plan filed)",
                        "Builder land (not subdivided)": "Builder land (no plan)"}
SIGNAL_BY_PROJECT_TYPE = {"Project (subdivided)": "Plat recorded", "Project (plan filed)": "Plan filed"}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]\d{4}\b")
STATE_ZIP_RE = re.compile(r"^([A-Z]{2})(?:\s+\d{5}(?:-\d{4})?)?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_states():
    """state_by_county and state_by_metro from rules/prioritization.json (loan_screen)."""
    try:
        ls = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["loan_screen"]
        return ls.get("state_by_county", {}), ls.get("state_by_metro", {})
    except (OSError, KeyError, ValueError):
        return {}, {}


def split_address(addr):
    """(street, city, state) from a site address on record. Only the clear shapes:
    'STREET, CITY, ST [ZIP]' and 'STREET, X County, ST'. Anything else leaves street and city blank."""
    parts = [p.strip() for p in (addr or "").split(",") if p.strip()]
    if len(parts) < 2:
        return "", "", ""
    m = STATE_ZIP_RE.match(parts[-1])
    state = m.group(1) if m else ""
    if len(parts) == 3 and m:
        city = "" if parts[1].lower().endswith(" county") else parts[1]
        return parts[0], city, state
    return "", "", state


def loan_from(item, rec):
    """The loan check code: the record's own code if it is a spec option, else read from the not_financed gate."""
    code = (rec.get("loan") or "").strip().upper()
    if code in LOAN_OPTIONS:
        return code
    why = ((item.get("gates") or {}).get("not_financed") or {}).get("why", "")
    for opt in sorted(LOAN_OPTIONS, key=len, reverse=True):
        if re.search(r"\b" + re.escape(opt) + r"\b", why):
            return opt
    return ""


def clean(v):
    """Blank any value that looks like a phone number or email address."""
    s = "" if v is None else str(v).strip()
    return "" if EMAIL_RE.search(s) or PHONE_RE.search(s) else s


def row_for(item, lead, cand, date, states):
    by_county, by_metro = states
    county = (item.get("county") or "").strip()
    metro = (item.get("metro") or "").strip()
    lots = item.get("lots")
    r = dict.fromkeys(COLUMNS, "")
    if cand is not None:  # Projects & land row
        site = (cand.get("site_code") or "").strip()
        r["site_code"] = site
        r["ao_project_key"] = f'{item.get("builder_id", "")}|{site or item["id"]}' if item.get("builder_id") else ""
        addr = cand.get("address", "")
        ptype = (cand.get("type") or "").strip()
        r["project_type"] = TYPE_BY_PROJECT_TYPE.get(ptype, "")
        r["signal_type"] = SIGNAL_BY_PROJECT_TYPE.get(ptype, "")
        d = (cand.get("entered_date_iso") or "").strip()
        r["signal_date"] = d if r["signal_type"] and DATE_RE.match(d) else ""
        if lots in (None, ""):
            lots = cand.get("lots_n", "")
        rec = {"loan": ""}
    else:  # lead row (lead-triage.json / lead-attached.json)
        rec = lead or {}
        r["ao_project_key"] = f'{item["builder_id"]}|{item["id"]}' if item.get("builder_id") else ""
        addr = rec.get("address", "")
        r["project_type"] = TYPE_BY_LEAD_KIND.get((rec.get("kind") or "").strip(), "")
        label = (rec.get("date_label") or "").strip()
        r["signal_type"] = label if label in SIGNAL_OPTIONS else ""
        d = (rec.get("date") or "").strip()
        # a hearing/agenda date is not the filing date: leave the signal date blank rather than name it
        not_signal = "not the filing date" in (rec.get("source") or "")
        r["signal_date"] = d if r["signal_type"] and DATE_RE.match(d) and not not_signal else ""
    street, city, st = split_address(addr)
    r["street"], r["city"] = street, city
    r["state"] = st or by_county.get(county, "") or by_metro.get(metro, "")
    r["project_name"] = item.get("project", "")
    r["county"] = f"{county} County" if county else ""
    r["market"] = metro
    r["number_of_lots"] = str(lots) if isinstance(lots, int) or (isinstance(lots, str) and lots.isdigit()) else ""
    r["loan_check"] = loan_from(item, rec)
    r["qualified_date"] = date
    return {k: clean(v) for k, v in r.items()}


def build(run_dir, date, states=None):
    states = states or load_states()
    q = json.load(open(os.path.join(run_dir, "qualified.json"), encoding="utf-8"))
    leads = {}
    for name in ("lead-attached.json", "lead-triage.json"):  # triage wins on a shared id
        p = os.path.join(run_dir, name)
        if os.path.exists(p):
            for x in json.load(open(p, encoding="utf-8")).get("rows", []):
                if x.get("id"):
                    leads[x["id"]] = x
    cands = {}
    cp = os.path.join(run_dir, "candidates.csv")
    if os.path.exists(cp):
        cands = {c["key"]: c for c in csv.DictReader(open(cp, encoding="utf-8"))}
    rows, missing = [], []
    for item in q.get("qualified", []):
        is_proj = item.get("source") == "Projects & land"
        cand = cands.get(item["id"]) if is_proj else None
        lead = None if is_proj else leads.get(item["id"])
        if (is_proj and cand is None) or (not is_proj and lead is None):
            missing.append(item["id"])
        if is_proj and cand is None:
            cand = {}
        rows.append(row_for(item, lead, cand, date, states))
    out = os.path.join(run_dir, "hubspot-leads.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return out, rows, missing


def self_test():
    d = tempfile.mkdtemp(prefix="hubspot-leads-test-")
    gates = {"not_financed": {"result": "pass", "why": "loan check CLEAR"}}
    q = {"qualified": [
        {"id": "pi:999", "builder": "Testbrook Homes", "builder_id": "Btest001", "project": "Maple Test Ph 1",
         "county": "Testcounty", "metro": "Charlotte", "lots": 12, "source": "lead tab", "gates": gates},
        {"id": "S-00000-0001|Testbrook Homes", "builder": "Testbrook Homes", "builder_id": "Btest001",
         "project": "Oak Test", "county": "York", "metro": "Charlotte", "lots": 30, "source": "Projects & land",
         "gates": {"not_financed": {"result": "pass", "why": "loan check NO DATA"}}},
        {"id": "pi:998", "builder": "Nobody Homes", "builder_id": "", "project": "Ghost", "county": "Harris",
         "metro": "Houston", "lots": "", "source": "lead tab", "gates": {}}]}
    json.dump(q, open(os.path.join(d, "qualified.json"), "w"))
    json.dump({"rows": [{"id": "pi:999", "kind": "Finished lots", "date_label": "Plat recorded", "date": "2026-11-01",
                         "address": "1 Test Ln, Testville, NC 28000", "loan": "CLEAR", "source": "plat (test)",
                         "phone": "704-555-0100", "email": "x@example.com"}]},
              open(os.path.join(d, "lead-triage.json"), "w"))
    with open(os.path.join(d, "candidates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "site_code", "address", "type", "entered_date_iso", "lots_n"])
        w.writeheader()
        w.writerow({"key": "S-00000-0001|Testbrook Homes", "site_code": "S-00000-0001",
                    "address": "9 Oak Rd, York County, SC", "type": "Project (subdivided)",
                    "entered_date_iso": "2026-10-01", "lots_n": "30"})
    out, rows, missing = build(d, "2026-12-31", ({"York": "SC"}, {"Charlotte": "NC", "Houston": "TX"}))
    a, b, c = rows
    assert a["ao_project_key"] == "Btest001|pi:999" and a["street"] == "1 Test Ln" and a["city"] == "Testville"
    assert a["state"] == "NC" and a["county"] == "Testcounty County" and a["market"] == "Charlotte"
    assert a["project_type"] == "Finished lots (plat recorded)" and a["signal_type"] == "Plat recorded"
    assert a["signal_date"] == "2026-11-01" and a["loan_check"] == "CLEAR" and a["qualified_date"] == "2026-12-31"
    assert a["number_of_lots"] == "12" and a["site_code"] == ""
    assert b["ao_project_key"] == "Btest001|S-00000-0001" and b["site_code"] == "S-00000-0001"
    assert b["city"] == "" and b["state"] == "SC" and b["loan_check"] == "NO DATA" and b["signal_date"] == "2026-10-01"
    assert c["ao_project_key"] == "" and c["state"] == "TX" and c["loan_check"] == "" and missing == ["pi:998"]
    text = open(out).read()
    assert "555" not in text and "@" not in text and list(csv.reader(open(out)))[0] == COLUMNS
    assert clean("call 704-555-0100") == "" and clean("a@b.test") == "" and clean("13419 HUNTERSVILLE RD") != ""
    assert split_address("BRIGGS RD CAMERON, NC 28326 (no house number)") == ("", "", "")
    print(f"self-test passed: {len(rows)} leads written: {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", help="run date YYYY-MM-DD (reads and writes runs/<date>/)")
    ap.add_argument("--test", action="store_true", help="self-test on a fictional item")
    a = ap.parse_args()
    if a.test:
        self_test()
        if not a.date:
            return
    if not a.date:
        ap.error("--date is required")
    run = os.path.join(ROOT, "runs", a.date)
    out, rows, missing = build(run, a.date)
    if missing:
        print(f"no source row for {len(missing)} qualified item(s), fields left blank: {', '.join(missing)}",
              file=sys.stderr)
    print(f"{len(rows)} leads written: {out}")


if __name__ == "__main__":
    main()
