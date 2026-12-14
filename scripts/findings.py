#!/usr/bin/env python3 -I
"""The findings ledger: one append-only record of every effort to validate a lead, project or builder (Ryan,
2026-12-14: "There needs to be a master database where any effort to validate leads and projects is memorialized, so we
can learn from all of the work that we're doing"; plan approved; D-032 "A. Yes, new use" for loan dates).

A second stream beside the Lead Ledger's funnel log (data/events/funnel.csv): the funnel log says what happened to a lead
(stage changes); this file says what we checked and found, with two clocks:
  evidence_date   when it happened in the world (a loan recorded 2026-11-10)
  checked_on / recorded_time   when we learned it (2026-12-14)
Rows: check (one attempt and its result), fact (something the check found, parent_id = the check), estimate, actual.
A recheck points to the check it replaces with supersedes; "current" is a query (current()), never an overwrite.

One writer: record(). It scrubs free text (phones, emails, people's names, house numbers; ISO dates kept), drops a
lender's name unless Elementix types the lender as a company, validates against schemas/events/finding.schema.json (via
scripts/events.py validate) and rules/findings.json, drops a finding_id already in the file, and appends. Never rewrites.

  python3 -I scripts/findings.py --test
  python3 -I scripts/findings.py --report                  # rows, checks, scrub hits, orphan supersedes
  python3 -I scripts/findings.py --chain LEAD_ID           # one lead's timeline: filing, checks, facts
Stdlib only. Keys only: builder_id B<8 hex>, project_id = builder_id|lead id (as in the funnel log).
"""
import argparse, collections, csv, datetime as dt, hashlib, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
LEDGER = os.path.join(ROOT, "data", "events", "findings.csv")
RULES = os.path.join(ROOT, "rules", "findings.json")
SCHEMA = os.path.join(ROOT, "schemas", "events", "finding.schema.json")

COLS = ["finding_id", "row", "parent_id", "supersedes", "supersede_reason",
        "evidence_date", "evidence_date_basis", "checked_on", "recorded_time", "recorded_time_basis",
        "builder_id", "project_id", "lead_id", "filing_id", "ext_ids",
        "signal_kind", "signal_date", "county", "stage_at_check",
        "check", "method", "address_basis", "searched", "result", "confidence",
        "obs", "value", "prior_value", "site_tie", "loan_kind", "still_open", "lender_type", "lender_id", "lender_name",
        "est_basis", "capped",
        "source", "evidence_ref", "source_ref", "actor", "by", "rule_version", "cost_calls", "cost_unlocks",
        "note"]
ID_SKIP = {"finding_id", "recorded_time", "recorded_time_basis"}   # the id is the content, not when it was written

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<![\d-])(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\d-])")
HOUSE = re.compile(r"(?<![/\d-])\b\d{1,6}\s+(?=(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z']+|[A-Z]{2,})(?:\s+(?:[A-Z][A-Za-z']+|[A-Z]{2,}))*\s+"
                   r"(?i:Rd|Road|Dr|Drive|St|Street|Ave|Avenue|Ln|Lane|Ct|Court|Blvd|Hwy|Highway|Way|Cir|Circle|Pkwy|Pl|Trl|Trail|Ter)\b)")


def rules(path=RULES):
    return json.load(open(path, encoding="utf-8"))


def schema(path=SCHEMA):
    return json.load(open(path, encoding="utf-8"))


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def scrub(text, names=()):
    """Free text without phones, emails, people's names or house numbers; ISO dates and street names stay."""
    t = EMAIL.sub("[email]", str(text or ""))
    t = PHONE.sub("[phone]", t)
    t = HOUSE.sub("", t)
    for n in sorted({x.strip() for x in names if x and len(x.strip()) > 2}, key=len, reverse=True):
        t = re.sub(re.escape(n), "[name]", t, flags=re.I)
    return re.sub(r"\s{2,}", " ", t).strip()


def scrub_hits(text):
    """What scrub() would still remove: a written note must have none."""
    t = str(text or "")
    return [k for k, rx in (("email", EMAIL), ("phone", PHONE), ("house number", HOUSE)) if rx.search(t)]


def finding_id(r):
    body = json.dumps({k: (r.get(k) or "") for k in COLS if k not in ID_SKIP}, sort_keys=True)
    return "F" + hashlib.sha1(body.encode("utf-8")).hexdigest()[:10]


def validate(r, R=None, sch=None):
    """-> [(kind, message)]: the schema (through events.validate) and the findings vocabulary."""
    import events as EV
    R, sch = R or rules(), sch or schema()
    errs = [(k, m) for k, m in EV.validate(r, EV.lifecycle(), sch) if k not in ("unknown_stage", "unknown_outcome")]
    if (r.get("builder_id") or "").startswith("n:"):
        errs.append(("name_key", "builder_id is a name key"))
    if r.get("row") not in R["rows"]:
        errs.append(("bad_row", f"row={r.get('row')!r}"))
    c = R["checks"].get(r.get("check") or "")
    if c is None:
        errs.append(("unknown_check", f"check={r.get('check')!r}"))
    else:
        if r.get("method") and r["method"] not in c["methods"]:
            errs.append(("unknown_method", f"{r['check']}: method={r['method']!r}"))
        if r.get("row") == "check" and (r.get("result") or "") not in c["results"]:
            errs.append(("unknown_result", f"{r['check']}: result={r.get('result')!r}"))
    for f, key in (("obs", "obs"), ("site_tie", "site_tie"), ("loan_kind", "loan_kind"), ("still_open", "still_open"),
                   ("searched", "searched"), ("evidence_date_basis", "evidence_date_basis"), ("recorded_time_basis", "recorded_time_basis")):
        if r.get(f) and r[f] not in R[key]:
            errs.append(("bad_" + f, f"{f}={r[f]!r}"))
    if r.get("row") in ("fact", "actual") and not r.get("parent_id"):
        errs.append(("orphan_fact", "a fact needs parent_id (the check that found it)"))
    if r.get("lender_name") and r.get("lender_type") not in R["lender_company_types"]:
        errs.append(("lender_name", "a lender's name only when Elementix types it as a company"))
    for f in ("note", "supersede_reason", "evidence_ref", "value", "prior_value"):
        for h in scrub_hits(r.get(f)):
            errs.append(("scrub_" + f, f"{f} still holds a {h}"))
    return errs


def load(path=LEDGER):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def prepare(row, R=None):
    """One row as it will be written: defaults, scrubbed text, lender name policy, id."""
    R = R or rules()
    names = row.pop("_names", ()) or ()
    company = row.pop("_lender_company", "") == "yes"
    r = {k: ("" if row.get(k) is None else str(row.get(k))) for k in COLS}
    r["recorded_time"] = r["recorded_time"] or now()
    r["recorded_time_basis"] = r["recorded_time_basis"] or "live"
    for f in ("note", "supersede_reason", "evidence_ref", "value", "prior_value"):
        r[f] = scrub(r[f], names)
    r["note"] = r["note"][: R["note_max"]]
    if r["lender_name"] and not (company or r["lender_type"] in R["lender_company_types"]):
        r["lender_name"] = ""
    elif r["lender_name"] and company and r["lender_type"] not in R["lender_company_types"]:
        r["lender_type"] = r["lender_type"] or "Unknown"
    r["finding_id"] = r["finding_id"] or finding_id(r)
    return r


def record(rows, path=LEDGER, R=None):
    """The one writer. -> (written, rejected[(row, errors)]). Appends only; a finding_id already in the file is skipped."""
    R = R or rules()
    sch = schema()
    have = {x["finding_id"] for x in load(path)}
    ok, rejected = [], []
    for row in rows:
        r = prepare(dict(row), R)
        errs = validate(r, R, sch)
        if r.get("lender_name") and errs:
            errs = [e for e in errs if e[0] != "lender_name"]
        if errs:
            rejected.append((r, errs))
        elif r["finding_id"] not in have:
            have.add(r["finding_id"])
            ok.append(r)
    if ok:
        new = not os.path.exists(path) or os.path.getsize(path) == 0
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            if new:
                w.writeheader()
            w.writerows(ok)
    return ok, rejected


def current(check, as_of=None, path=LEDGER, rows=None):
    """lead_id -> the check row in force on as_of (latest checked_on, then recorded_time); superseded rows never win."""
    rows = load(path) if rows is None else rows
    gone = {r["supersedes"] for r in rows if r.get("supersedes")}
    best = {}
    for r in rows:
        if r.get("row") != "check" or r.get("check") != check or (as_of and r.get("checked_on", "") > as_of):
            continue
        if r["finding_id"] in gone and any(x.get("supersedes") == r["finding_id"] and (not as_of or x.get("checked_on", "") <= as_of)
                                          for x in rows):
            continue
        k = r.get("lead_id") or r.get("project_id")
        if k not in best or (r["checked_on"], r["recorded_time"]) > (best[k]["checked_on"], best[k]["recorded_time"]):
            best[k] = r
    return best


def chain(lead_id, path=LEDGER, rows=None):
    """One lead's timeline as text lines, ordered by the date each thing happened (evidence) or was learned (checks)."""
    rows = [r for r in (load(path) if rows is None else rows) if r.get("lead_id") == lead_id]
    if not rows:
        return []
    out, sig = [], next((r for r in rows if r.get("signal_date")), None)
    items = []
    if sig:
        items.append((sig["signal_date"], f"{sig['signal_date']}  {sig.get('signal_kind') or 'filing'} (the signal)"))
    for r in rows:
        if r["row"] == "check":
            s = f"{r['checked_on']}  {r['check']} check ({r.get('method') or '-'}{', not searched' if r.get('searched') == 'no' else ''}): {r['result']}"
            items.append((r["checked_on"], s))
        else:
            s = (f"{r.get('evidence_date') or '?'}  {r.get('obs') or r['row']}: {r.get('value') or ''} "
                 f"{('(' + ', '.join(x for x in (r.get('site_tie'), r.get('loan_kind'), r.get('lender_type')) if x) + ')')} "
                 f"found {r['checked_on']}").replace("  (", " (").replace("()", "").strip()
            items.append((r.get("evidence_date") or r["checked_on"], s))
    for _, s in sorted(items, key=lambda x: x[0]):
        out.append(s)
    return out


def report(path=LEDGER):
    rows, R, sch = load(path), rules(), schema()
    bad = [(r.get("finding_id"), e) for r in rows for e in validate(r, R, sch)]
    ids = {r["finding_id"] for r in rows}
    orphans = [r["finding_id"] for r in rows if (r.get("supersedes") and r["supersedes"] not in ids)
               or (r.get("parent_id") and r["parent_id"] not in ids)]
    dup = [k for k, n in collections.Counter(r["finding_id"] for r in rows).items() if n > 1]
    return {"rows": len(rows), "by_check": dict(collections.Counter((r["check"], r["row"]) for r in rows).most_common()),
            "invalid": bad, "orphans": orphans, "duplicates": dup}


def problems(path=LEDGER):
    """For check_run: every row valid, no orphan supersedes or parent, no duplicate id. [] when the ledger is clean."""
    r = report(path)
    out = [f"finding {fid}: {k}: {m}" for fid, (k, m) in r["invalid"]]
    out += [f"finding {x}: supersedes or parent_id points to no finding" for x in r["orphans"]]
    out += [f"finding {x}: written twice" for x in r["duplicates"]]
    return out


def _jsii(path):
    """The case that started this (Ryan, 2026-12-14): JSII Builders, plan filed 2026-09-24 in York County, SC."""
    base = {"builder_id": "Bad32990f", "project_id": "Bad32990f|pi:4934479", "lead_id": "pi:4934479", "signal_kind": "plan filed",
            "signal_date": "2026-09-24", "county": "York", "stage_at_check": "Plan filed", "actor": "script", "check": "loan"}
    w1, _ = record([dict(base, row="check", method="site", searched="no", result="NO ADDRESS", checked_on="2026-12-09",
                         address_basis="approximate", source="runs/2026-12-09 loan check (Elementix)", by="loan screen",
                         recorded_time="2026-12-09T15:00:00Z",
                         note="near 916 JASON LYLE DR, York County SC is not an address in Elementix: no site-level check possible")], path)
    c1 = w1[0]["finding_id"]
    w2, _ = record([dict(base, row="check", method="builder_level", searched="yes", result="UNCLEAR", checked_on="2026-12-14",
                         supersedes=c1, supersede_reason="builder-level check (site not testable)", confidence="medium",
                         source="Elementix get_entity_mortgages", evidence_ref="entity:7ac4dd99-d7bd-5f05-a362-f30458c3c7a9",
                         by="Strategist (Radar thread)", recorded_time="2026-12-14T23:10:00Z",
                         note="2 open private-money loans recorded 2026-11-09/10 on 4152 Reid Rd, the project's street; call 704-555-0100 or jsii@example.com",
                         _names=["Craig Weinstock"])], path)
    c2 = w2[0]["finding_id"]
    facts = [dict(base, row="fact", parent_id=c2, obs="loan_recorded", evidence_date=d, evidence_date_basis="recorded", checked_on="2026-12-14",
                  site_tie="same_street", loan_kind="unsure", still_open="unknown", lender_type="Private Money",
                  lender_id="9ccc5c62-8a8d-513e-b98f-d495eae3dde6", lender_name="i Fund Cities", evidence_ref=ref,
                  source="Elementix", recorded_time="2026-12-14T23:10:00Z")
             for d, ref in (("2026-11-09", "doc:f46479b3-59e0-497e-b19b-587eedd4352d"), ("2026-11-10", "doc:1ef8e2af-0e64-4b17-a873-602c45ec46c1"))]
    w3, _ = record(facts, path)
    return c1, c2, w2[0], w3


def selftest():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "findings.csv")
    c1, c2, w2, w3 = _jsii(p)
    rows = load(p)
    again_w, _ = record([dict(r) for r in rows], p)
    bad_n, rej = record([{"row": "check", "check": "loan", "result": "CLEAR", "method": "site", "checked_on": "2026-12-14",
                          "builder_id": "n:acme", "project_id": "n:acme", "actor": "script", "source": "test"}], p)
    orphan_w, rej2 = record([{"row": "fact", "check": "loan", "obs": "loan_recorded", "checked_on": "2026-12-14",
                              "builder_id": "Bad32990f", "project_id": "Bad32990f|x", "actor": "script", "source": "test"}], p)
    tl = chain("pi:4934479", p)
    cases = [
        ("the JSII case writes 4 rows (2 checks, 2 loan facts)", len(rows) == 4),
        ("on 12-10 the loan check in force is NO ADDRESS (not searched)",
         current("loan", "2026-12-10", p)["pi:4934479"]["result"] == "NO ADDRESS"),
        ("on 12-14 it is UNCLEAR, which supersedes it", current("loan", "2026-12-14", p)["pi:4934479"]["result"] == "UNCLEAR"
         and w2["supersedes"] == c1),
        ("the loan dates survive the scrub", "2026-11-09/10" in w2["note"]),
        ("a phone and an email are removed", "704-555" not in w2["note"] and "@" not in w2["note"]),
        ("a house number is removed, the street stays", "4152" not in w2["note"] and "Reid Rd" in w2["note"]),
        ("a private lender keeps its id, not its name", all(f["lender_name"] == "" and f["lender_id"] for f in w3)),
        ("facts point to the check that found them", all(f["parent_id"] == c2 for f in w3)),
        ("writing the same rows twice adds 0 rows", not again_w and len(load(p)) == 4),
        ("a name key is rejected", not bad_n and any(k == "name_key" or k == "bad_builder_id" for k, _ in rej[0][1])),
        ("a fact with no parent is rejected", not orphan_w and any(k == "orphan_fact" for k, _ in rej2[0][1])),
        ("the timeline reads filing, loans, then the two checks", len(tl) == 5 and "plan filed" in tl[0] and "2026-11-09" in tl[1]
         and "NO ADDRESS" in tl[3] and "UNCLEAR" in tl[4]),
        ("the ledger it wrote is clean", problems(p) == []),
        ("scrub_hits finds a phone", scrub_hits("call 919 555 0100") == ["phone"]),
    ]
    ok = True
    for n, g in cases:
        print(("PASS " if g else "FAIL ") + n)
        ok &= bool(g)
    import events as EV
    print("findings self-test " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--chain", default="")
    a = ap.parse_args()
    if a.test:
        return selftest()
    if a.chain:
        print("\n".join(chain(a.chain)) or f"no findings for {a.chain}")
        return 0
    r = report()
    print(f"{r['rows']} findings; {len(r['invalid'])} invalid; {len(r['orphans'])} orphan links; {len(r['duplicates'])} written twice")
    for (c, row), n in r["by_check"].items():
        print(f"  {c} {row}: {n}")
    for fid, (k, m) in r["invalid"][:10]:
        print(f"  INVALID {fid}: {k}: {m}")
    return 1 if (r["invalid"] or r["orphans"] or r["duplicates"]) else 0


if __name__ == "__main__":
    sys.exit(main())
