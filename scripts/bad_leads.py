#!/usr/bin/env python3 -I
"""Bad leads: what happens after a rep presses "Bad lead" on the Call Sheets tab. Stdlib only, no model.

Ryan, 2026-12-18 ("a", via the main trunk): the lead leaves the rep's list, the slot refills next morning, Ryan reviews.
Flow shown to him: leaves the Rough -> Ryan's "Bad leads" review list (daily note + GTM page) -> agree: Held at Gate with
the rep's reason (data reasons No date / No address / No contact come back when the data arrives; Not a builder / Wrong
company / Too late stay held and feed the gates) . disagree: back to the Allocation Pool.

Inputs (both pulled by the morning run, never edited here):
  rep reports   runs/<d>/launch/engage-checks.json   (Sourcing app db engage_checks, kind bad_lead; scripts/rep_inputs.py)
  Ryan's review runs/<d>/raw/loan-requests/         (GTM app db loan_requests, kind bad_lead_review; this card's buttons)

Status of a report (the newest report per rep, builder and project; a withdrawn one (undone) is gone):
  pending    no review yet for this report                -> out of the Rough, held from the refill, on Ryan's list
  agreed     Ryan agreed                                   -> held (reason kept); data reasons say "back when the data arrives"
  disagreed  Ryan disagreed                                -> not held: the builder can be allocated again
  data_arrived  agreed on No date / No address / No contact, and the gate run now has that field (changed since the
             report and passing)                           -> not held: back in the Allocation Pool

  python3 -I scripts/bad_leads.py --remove --date <d>   take pending reports' builders out of the reps' Roughs (rough_remove.py)
  python3 -I scripts/bad_leads.py --md --date <d>       write runs/<d>/bad-leads.md (Ryan's review list)
  python3 -I scripts/bad_leads.py --test
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rep_inputs as RI   # noqa: E402

DATA_REASONS = ("No date", "No address", "No contact")   # come back when the data arrives (agreed)
STAY_HELD = ("Not a builder", "Wrong company", "Too late")   # stay held and feed the gates (agreed)


def reports_path(date):
    ps = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "engage-checks.json")))
          if os.path.basename(os.path.dirname(os.path.dirname(p))) <= date]
    return ps[-1] if ps else ""


def reviews_dir(date):
    ds = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "raw", "loan-requests")))
          if os.path.basename(os.path.dirname(os.path.dirname(p))) <= date]
    return ds[-1] if ds else ""


def report_key(r):
    return RI.doc_id({**r, "kind": "bad_lead"})


def read_reviews(path):
    """{report key: newest review} from a saved loan_requests pull (folder of doc files, or a JSON list / wrapper)."""
    docs = []
    if path and os.path.isdir(path):
        for root, _d, fs in os.walk(path):
            for f in fs:
                if ".json" in f:
                    try:
                        docs.append(json.load(open(os.path.join(root, f), encoding="utf-8")))
                    except (OSError, ValueError):
                        pass
    elif path and os.path.exists(path):
        raw = json.load(open(path, encoding="utf-8"))
        docs = [d.get("data", d) for d in (raw if isinstance(raw, list) else raw.get("documents") or raw.get("docs") or [])]
    out = {}
    for x in docs:
        if x.get("kind") != "bad_lead_review" or x.get("decision") not in ("agree", "disagree") or not x.get("key"):
            continue
        if x["key"] not in out or str(x.get("at")) > str(out[x["key"]].get("at")):
            out[x["key"]] = x
    return out


# Data reasons come back when the data arrives (Ryan, 2026-12-18 flow): the gate result for that field, from the gate run
# (runs/<d>/gates.json), changed since the report and now passes. A field that already "passed" when the rep flagged it
# does not release the lead: the rep's judgment stands until the record itself changes.
GATE_FIELD = {"No address": ("gate", "address"), "No date": ("gate", "timely"), "No contact": ("evidence", "contact_on_file")}
GATES_GLOB = os.path.join(ROOT, "runs", "*", "gates.json")


def _norm(s):
    return " ".join("".join(ch if ch.isalnum() else " " for ch in str(s or "").lower()).split())


def _gates_on(date):
    """{(builder, project): lead} from the newest gate run dated on or before date; {} when none."""
    ps = [p for p in sorted(glob.glob(GATES_GLOB)) if os.path.basename(os.path.dirname(p)) <= date]
    if not ps:
        return {}
    try:
        leads = json.load(open(ps[-1], encoding="utf-8")).get("leads") or []
    except (OSError, ValueError):
        return {}
    return {(_norm(x.get("builder")), _norm(x.get("project"))): x for x in leads if isinstance(x, dict)}


def _field(lead, reason):
    kind, name = GATE_FIELD[reason]
    if kind == "gate":
        g = (lead.get("gates") or {}).get(name) or {}
        return (g.get("result") or "", g.get("why") or "")
    ev = str((lead.get("evidence") or {}).get(name) or "")
    return ("pass" if ev and not ev.lower().startswith("none") else "held", ev)


def data_arrived(r, date):
    """True when an agreed data-reason lead's missing field has changed since the report and now passes."""
    if r.get("reason") not in GATE_FIELD:
        return False
    k = (_norm(r.get("builder")), _norm(r.get("project")))
    then, now = _gates_on(str(r.get("at"))[:10]).get(k), _gates_on(date).get(k)
    if not now or not then:
        return False   # no gate record to compare: stays held (Ryan can Disagree to release it)
    v_now = _field(now, r["reason"])
    return v_now[0] == "pass" and v_now != _field(then, r["reason"])


def statuses(reports_file, reviews_path, date=None):
    """[report + {key, status, review_at}] newest first. A review counts only for the report it was made on (same report_at).
    status: pending | agreed | disagreed | data_arrived (agreed on a data reason, and the data has since arrived)."""
    rev = read_reviews(reviews_path)
    out = []
    for r in RI.bad_leads(reports_file) if reports_file else []:
        k = report_key(r)
        v = rev.get(k)
        st = v["decision"] + "d" if v and str(v.get("report_at")) == str(r.get("at")) else "pending"
        st = {"agreed": "agreed", "disagreed": "disagreed"}.get(st, "pending")
        if st == "agreed" and date and data_arrived(r, date):
            st = "data_arrived"
        out.append({**r, "key": k, "status": st, "review_at": (v or {}).get("at", "") if st != "pending" else ""})
    return out


def held(date):
    """{builder name: reason} the refill must skip: pending and agreed reports (facts.held_names reads this)."""
    out = {}
    for r in statuses(reports_path(date), reviews_dir(date), date):
        if r["status"] == "pending":
            out[r["builder"]] = f"Bad lead from {r['rep']}: {r['reason']} (waiting on Ryan's review)"
        elif r["status"] == "agreed":
            tail = "back when the data arrives" if r["reason"] in DATA_REASONS else "held"
            out[r["builder"]] = f"Bad lead, Ryan agreed: {r['reason']} ({tail})"
    return out


def remove(date, dry=False):
    """Take each pending report's builder out of that rep's Rough (scripts/rough_remove.py; recorded via rough_events)."""
    import facts as F
    st = F.rough_state(date) or {}
    in_rough = {(t, F.bkey(s["builder"])): s["builder"] for t, rep in (st.get("reps") or {}).items() for s in rep.get("slots", [])
                if s.get("status") == "filled" and s.get("builder")}   # the Rough's own spelling, matched on the one builder key
    done, skipped = [], []
    for r in statuses(reports_path(date), reviews_dir(date)):
        if r["status"] != "pending":
            continue
        name = in_rough.get((r["rep"], F.bkey(r["builder"])))
        if not name:
            skipped.append(f"{r['builder']} ({r['rep']}): not in the Rough today (My Engaged Builders or already out)")
            continue
        cmd = [sys.executable, "-I", os.path.join(ROOT, "scripts", "rough_remove.py"), "--date", date, "--builder", name,
               "--quote", f"Ryan, 2026-12-18, \"a\": a Bad lead leaves the rep's list. Bad lead from {r['rep']} ({str(r['at'])[:10]}): {r['reason']}" + (f" - {r['note']}" if r.get("note") else ""),
               "--why", "bad_lead", "--allow-seed"]   # Ryan's "a" (2026-12-18) covers every builder a rep sends back, his own picks too
        if dry:
            done.append(r["builder"])
            continue
        p = subprocess.run(cmd, capture_output=True, text=True)
        (done if p.returncode == 0 else skipped).append(r["builder"] if p.returncode == 0 else f"{r['builder']}: {(p.stderr or p.stdout).strip()[-200:]}")
    return done, skipped


def md(date):
    rows = statuses(reports_path(date), reviews_dir(date), date)
    pend = [r for r in rows if r["status"] == "pending"]
    out = [f"# Bad leads, {date}", "",
           f"**{len(pend)} waiting on your review** · {sum(r['status'] == 'agreed' for r in rows)} agreed · "
           f"{sum(r['status'] in ('disagreed', 'data_arrived') for r in rows)} back in the Pool (you disagreed, or the missing data arrived). Review them on the GTM page (Bad leads card).", "",
           "- Pending: out of the rep's Rough, held from the refill until you decide.",
           "- Agree: stays held with the rep's reason (No date / No address / No contact come back when the data arrives).",
           "- Disagree: back to the Allocation Pool.", ""]
    if rows:
        out += ["| Status | Sent | Rep | Builder | Project | Reason | Note |", "|---|---|---|---|---|---|---|"]
        for r in sorted(rows, key=lambda r: (r["status"] != "pending", str(r.get("at"))), reverse=False):
            out.append(f"| {r['status']} | {str(r.get('at'))[:10]} | {r.get('rep')} | {r.get('builder')} | {r.get('project') or 'not on record'} | "
                       f"{r.get('reason')} | {(r.get('note') or '').replace('|', '/')} |")
    p = os.path.join(ROOT, "runs", date, "bad-leads.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
    return p, len(pend), len(rows)


def _test():
    import tempfile
    base = {"kind": "bad_lead", "builder": "Niblock Homes", "company_id": "1", "rep": "ben", "by": "u", "project": "Cordera",
            "reason": "Too late", "at": "2026-12-18T19:00:00Z"}
    other = {**base, "builder": "Pinnacle Homes USA", "company_id": "2", "project": "Providence Road", "reason": "No address"}
    third = {**base, "builder": "SSC", "company_id": "3", "rep": "mike", "project": "Roberta Road", "reason": "Not a builder"}
    with tempfile.TemporaryDirectory() as t:
        rp = os.path.join(t, "ec.json")
        json.dump({"docs": [{"id": RI.doc_id(x), "data": x} for x in (base, other, third)]}, open(rp, "w"))
        rv = os.path.join(t, "lr")
        os.makedirs(rv)
        json.dump({"kind": "bad_lead_review", "key": report_key(other), "report_at": other["at"], "decision": "agree",
                   "at": "2026-12-19T12:00:00Z"}, open(os.path.join(rv, "a.json"), "w"))
        json.dump({"kind": "bad_lead_review", "key": report_key(third), "report_at": third["at"], "decision": "disagree",
                   "at": "2026-12-19T12:00:00Z"}, open(os.path.join(rv, "b.json"), "w"))
        # a review made on an earlier report of the same lead does not decide a newer report
        json.dump({"kind": "bad_lead_review", "key": report_key(base), "report_at": "2026-12-01T00:00:00Z", "decision": "disagree",
                   "at": "2026-12-02T12:00:00Z"}, open(os.path.join(rv, "c.json"), "w"))
        s = {r["builder"]: r["status"] for r in statuses(rp, rv)}
        assert s == {"Niblock Homes": "pending", "Pinnacle Homes USA": "agreed", "SSC": "disagreed"}, s
        # Pinnacle (agreed, No address): released only when the address gate changes after the report and passes
        global GATES_GLOB
        old = GATES_GLOB
        for d_, res, why in (("2026-12-18", "held", "no location on record"), ("2026-12-20", "pass", "100 Providence Rd")):
            os.makedirs(os.path.join(t, d_))
            json.dump({"leads": [{"builder": "Pinnacle Homes USA", "project": "Providence Road", "gates": {"address": {"result": res, "why": why}}}]},
                      open(os.path.join(t, d_, "gates.json"), "w"))
        GATES_GLOB = os.path.join(t, "*", "gates.json")
        try:
            st19 = {r["builder"]: r["status"] for r in statuses(rp, rv, "2026-12-19")}
            st20 = {r["builder"]: r["status"] for r in statuses(rp, rv, "2026-12-20")}
        finally:
            GATES_GLOB = old
        assert st19["Pinnacle Homes USA"] == "agreed" and st20["Pinnacle Homes USA"] == "data_arrived", (st19, st20)
        assert st20["Niblock Homes"] == "pending", "a stay-held reason never auto-releases"
        json.dump({"docs": [{"id": RI.doc_id(base), "data": {**base, "undone": True}}]}, open(rp, "w"))
        assert statuses(rp, rv) == [], "a withdrawn report is gone"
    print("bad_leads self-test: ok (pending / agreed / disagreed / data arrived, review tied to its report, undo)")
    return 0


def main():
    a = sys.argv[1:]
    if a == ["--test"]:
        return _test()
    if len(a) == 3 and a[0] == "--md" and a[1] == "--date":
        p, n, tot = md(a[2])
        print(f"bad leads: {n} waiting on review of {tot} -> {p}")
        return 0
    if len(a) >= 3 and a[0] == "--remove" and a[1] == "--date":
        done, skipped = remove(a[2], dry="--dry" in a)
        print(f"bad leads removed from the Rough: {len(done)}" + (" (dry run)" if "--dry" in a else "") + ("; " + ", ".join(done) if done else ""))
        for s in skipped:
            print("  not removed:", s)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
