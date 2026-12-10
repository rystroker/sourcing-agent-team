#!/usr/bin/env python3 -I
"""Every logged CALL and EMAIL on the builders dealt to a Rough, since the Rough began, pulled by script (systems plan
step 4; Ryan, 2026-12-09: "Pulls are scripts with schemas; nothing typed by hand"). scripts/rough_log.py and
scripts/funnel.py read runs/<date>/rough-activity-hubspot.csv for touches. Read-only; the HubSpot connector runs the
queries.

  1. python3 -I scripts/pull_rough_activity.py --plan --date <today>
     Lists every builder dealt to any Rough (a slot, exited or removed) in the newest rough-state.json on or before
     today, with its HubSpot company ids (the slot's, plus any the registry holds for that builder) and its name (exact
     name match, case-insensitive, catches a company the Rough has no id for and duplicate records). Writes
     runs/<today>/raw/rough-activity/plan.json with two queries (calls, emails since 2026-12-01) and prints them.
  2. Run each with query_crm_data (verbosityLevel LOW) and save its "Dataset TSV" block, header line included, verbatim
     to runs/<today>/raw/rough-activity/<name>.tsv (no rows: an empty file).
  3. python3 -I scripts/pull_rough_activity.py --build --date <today>
     Keeps rows whose company is one of the plan's ids or names (an activity on two companies fans out; the others are
     dropped; an inbound row's "who" stays blank: HubSpot's assignee is not the sender), maps call dispositions to names (reference/hubspot.md), and writes runs/<today>/rough-activity-hubspot.csv
     (builder,company_id,date,kind,direction,who,what,outcome,id) after it validates against
     schemas/pulls/rough-activity-hubspot.csv.json. Exits 1, writing nothing, if a result is missing, cut off at 500 rows
     or invalid (an unknown disposition id: add it to reference/hubspot.md and pull_history.DISP).
Stdlib only."""
import argparse, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
import pulls as P  # noqa: E402
from pull_history import DISP  # noqa: E402  one map of call disposition ids

NAME = "rough-activity"
OUT = "rough-activity-hubspot.csv"
SINCE = "2026-12-01"   # the Rough's first day (rough.py CHECK_FROM)
COLS = ["builder", "company_id", "date", "kind", "direction", "who", "what", "outcome", "id"]
WHERE = "(COMPANY.hs_object_id IN ({ids}) OR COMPANY.name IN ({names})) AND hs_timestamp >= '{since}'"
CWHERE = "CONTACT.associatedcompanyid IN ({ids}) AND hs_timestamp >= '{since}'"
SQL = {
    "calls": "SELECT hs_object_id, hs_timestamp, hs_call_direction, hubspot_owner_id, hs_call_disposition, COMPANY.hs_object_id, "
             "COMPANY.name FROM CALL WHERE " + WHERE + " ORDER BY hs_timestamp DESC LIMIT 500",
    "emails": "SELECT hs_object_id, hs_timestamp, hs_email_direction, hubspot_owner_id, COMPANY.hs_object_id, COMPANY.name "
              "FROM EMAIL WHERE " + WHERE + " ORDER BY hs_timestamp DESC LIMIT 500",
    # Ryan, 2026-12-10 (South Creek: Mike's Dec 8 email sat on the contact, not the company): a touch logged on a contact
    # counts for the builder whose company is that contact's primary company.
    "contact_calls": "SELECT hs_object_id, hs_timestamp, hs_call_direction, hubspot_owner_id, hs_call_disposition, "
                     "CONTACT.associatedcompanyid FROM CALL WHERE " + CWHERE + " ORDER BY hs_timestamp DESC LIMIT 500",
    "contact_emails": "SELECT hs_object_id, hs_timestamp, hs_email_direction, hubspot_owner_id, CONTACT.associatedcompanyid "
                      "FROM EMAIL WHERE " + CWHERE + " ORDER BY hs_timestamp DESC LIMIT 500",
}
KIND = {"calls": "call", "emails": "email", "contact_calls": "call", "contact_emails": "email"}


def rough_builders(date):
    """{builder name: [company ids]} for every builder dealt to a Rough, from the newest rough-state.json <= date."""
    st = F.rough_state(date, exact=False)   # through facts.py (systems plan step 6)
    if not st:
        return {}, None
    p = F.rough_view_path(st["date"])
    import registry as REG
    reg = REG.Registry()
    out = {}
    for r in (st.get("reps") or {}).values():
        for grp in ("slots", "exited", "removed"):
            for s in r.get(grp) or []:
                b = (s.get("builder") or "").strip()
                if not b:
                    continue
                ids = out.setdefault(b, [])
                cid = str(s.get("company_id") or "").strip()
                if cid and cid not in ids:
                    ids.append(cid)
                bid = reg.resolve(b, cid or None)
                for h in (reg.get(bid).get("hubspot_company_ids") or "").split("|") if bid else []:
                    if h and h not in ids:
                        ids.append(h)
    return out, os.path.relpath(p, ROOT)


def plan(date):
    builders, src = rough_builders(date)
    if not builders:
        print(f"no rough-state.json on or before {date}")
        return 1
    ids = sorted({i for v in builders.values() for i in v})
    names = sorted(builders)
    q = {k: t.format(ids=P.sql_list(ids), names=P.sql_list(names), since=SINCE) for k, t in SQL.items()}
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    os.makedirs(d, exist_ok=True)
    json.dump({"date": date, "since": SINCE, "rough_state": src, "builders": builders, "queries": q},
              open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    noid = [b for b, v in builders.items() if not v]
    print(f"{len(builders)} Rough builders from {src}, {len(ids)} HubSpot companies" +
          (f"; {len(noid)} with no company id, matched by name: {', '.join(noid)}" if noid else "") + f"; {len(q)} queries")
    for name, s in q.items():
        print(f"\n[{name}] save the Dataset TSV to runs/{date}/raw/{NAME}/{name}.tsv\n{s}")
    return 0


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", NAME)
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    miss = P.missing_results(d, pl["queries"])
    if miss:
        print("NOT PULLED: " + ", ".join(miss) + f" ({OUT} not written)")
        return 1
    by_id = {i: b for b, v in pl["builders"].items() for i in v}
    by_name = {F.norm(b): b for b in pl["builders"]}
    rows, seen, seen_b, cut, dropped = [], set(), set(), [], 0
    for name in sorted(pl["queries"], key=lambda n: n.startswith("contact_")):   # company path first
        kind = KIND[name]
        _, recs = P.tsv(os.path.join(d, name + ".tsv"))
        if len(recs) >= P.MAX_ROWS:
            cut.append(name)
        for r in recs:
            cid = (r.get("company_id") or r.get("associatedcompanyid") or "").strip()
            aid = (r.get("hs_object_id") or "").strip()
            b = by_id.get(cid) or by_name.get(F.norm(r.get("company_name")))
            if not b:
                dropped += 1   # the same activity on another associated company
                continue
            if (aid, cid) in seen or (name.startswith("contact_") and (aid, b) in seen_b):
                continue       # a contact-path row already pulled through the company path
            seen.add((aid, cid)); seen_b.add((aid, b))
            if kind == "call":
                direction = "in" if P.code(r.get("hs_call_direction")) == "INBOUND" else "out"
                disp = (r.get("hs_call_disposition") or "").strip()
                outcome = DISP.get(disp, "" if disp in ("", "Unassigned", "--") else disp)
            else:
                direction = "in" if P.code(r.get("hs_email_direction")) == "INCOMING_EMAIL" else "out"
                outcome = ""
            rows.append({"builder": b, "company_id": cid, "date": (r.get("hs_timestamp") or "")[:10], "kind": kind,
                         "direction": direction, "who": "" if direction == "in" else P.label(r.get("hubspot_owner_id")), "what": "", "outcome": outcome, "id": aid})
    if cut:
        print("CUT OFF at 500 rows: " + ", ".join(cut) + f" (split the query by date; {OUT} not written)")
        return 1
    rows.sort(key=lambda r: (r["kind"], r["date"], r["builder"], r["id"]))
    s = P.schema_for(OUT)
    errs = P.validate_rows(rows, s)
    if errs:
        print(f"INVALID ({OUT} not written):\n  - " + "\n  - ".join(errs[:20]))
        return 1
    with open(os.path.join(ROOT, "runs", date, OUT), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    n = lambda k, dr: sum(1 for r in rows if r["kind"] == k and r["direction"] == dr)
    print(f"{OUT}: {len(rows)} activities on {len({r['builder'] for r in rows})} Rough builders since {pl['since']} "
          f"(calls out {n('call', 'out')}, in {n('call', 'in')}; emails out {n('email', 'out')}, in {n('email', 'in')}); "
          f"{dropped} rows for other associated companies dropped")
    return 0


def _test():
    """A touch on a contact counts once for its builder; one already pulled through the company is not counted twice."""
    import tempfile
    global ROOT
    real, ROOT = ROOT, tempfile.mkdtemp()
    try:
        date = "2026-12-10"
        d = os.path.join(ROOT, "runs", date, "raw", NAME); os.makedirs(d)
        q = {k: "x" for k in SQL}
        json.dump({"date": date, "since": SINCE, "builders": {"South Creek Construction": ["62247134311"], "Weaver Homes": ["61859839855"]},
                   "queries": q}, open(os.path.join(d, "plan.json"), "w"))
        W = lambda n, txt: open(os.path.join(d, n + ".tsv"), "w").write(txt)
        W("calls", "Activity ID [hs_object_id]\tActivity date [hs_timestamp]\tDirection [hs_call_direction]\tAssigned [hubspot_owner_id]\t"
                   "Outcome [hs_call_disposition]\tCompany [hs_object_id]\tCompany name [name]\n"
                   "900\t2026-12-09\tOutbound (OUTBOUND)\tMichael Lipman (81820750)\tb2cf5968-551e-4856-9783-52b3da59a7d0\t61859839855\tWeaver Homes\n")
        W("emails", "")
        W("contact_calls", "Activity ID [hs_object_id]\tActivity date [hs_timestamp]\tDirection [hs_call_direction]\tAssigned [hubspot_owner_id]\t"
                           "Outcome [hs_call_disposition]\tAssociated Company [associatedcompanyid]\n"
                           "900\t2026-12-09\tOutbound (OUTBOUND)\tMichael Lipman (81820750)\tb2cf5968-551e-4856-9783-52b3da59a7d0\t61859839855\n")
        W("contact_emails", "Activity ID [hs_object_id]\tActivity date [hs_timestamp]\tAssigned [hubspot_owner_id]\tDirection [hs_email_direction]\t"
                            "Associated Company [associatedcompanyid]\n123009817973\t2026-12-08\tMichael Lipman (81820750)\tOutgoing (EMAIL)\t62247134311\n")
        rc = build(date)
        rows = list(csv.DictReader(open(os.path.join(ROOT, "runs", date, OUT)))) if rc == 0 else []
        ok = [rc == 0, len(rows) == 2, any(r["builder"] == "South Creek Construction" and r["kind"] == "email" for r in rows),
              sum(1 for r in rows if r["id"] == "900") == 1]
    finally:
        ROOT = real
    print("rough-activity self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(_test())
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    sys.exit(plan(a.date) if a.plan else build(a.date))
