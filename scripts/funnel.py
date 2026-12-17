#!/usr/bin/env python3
"""The funnel log (Ryan, 2026-12-08, systems plan step 2: "one funnel event log, the single source of state").

data/events/funnel.csv: one row per stage change, append-only, de-duplicated:
  ts, builder_id, project_id, stage, outcome, reason, rep, actor, rule_version, source_ref
project_id = builder_id + "|" + the site (Keenan's site code, the lead id or deal:<id>). builder_id comes from the
registry (scripts/registry.py), so every source joins on the same key.

Stages, in funnel order:
  triage (script suggestion) · qualified (runs/<d>/leads.json: one event per lead each time its stage or gates change;
  outcome = stage, reason = the 6 gate results, detail = {"pattern": ...}) · triage_decision (Ryan) · attached (worked builder's filing joins its record) ·
  loan_check · placed (Allocation / Radar / Needs contact) · rough (dealt to a rep) · touch (a logged call or email) ·
  left_rough (engaged / disqualified / callback / finished / removed) · check_answered · submitted · capital_review · deal

  python3 -I scripts/funnel.py --sync [--date 2026-12-09]   # read every dated source on disk, append new events
  python3 -I scripts/funnel.py --conversion                 # builders per rep at each stage (the agents' own score)
  python3 -I scripts/funnel.py --status BUILDER             # one builder's timeline
  python3 -I scripts/funnel.py --precision                  # weekly: leads reaching the Pool, by pattern, and how far they got
  python3 -I scripts/funnel.py --test
Today the existing state files are still written as before; this log is built from them. Views move onto it one at a
time (plan step 2), each proven identical before its old file is retired.
"""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402  F.bkey: the one builder key

LOG = os.path.join(ROOT, "data", "events", "funnel.csv")
COLS = ["ts", "builder_id", "project_id", "stage", "outcome", "reason", "rep", "actor", "rule_version", "source_ref", "event_id", "builder", "project",
        "detail",   # detail: JSON, only on rough_record and qualified events (scripts/rough_events.py, systems plan step 6)
        "event_time", "recorded_time", "schema_version"]   # Lead Ledger chunk 2 (v2 contract, schemas/events/funnel.schema.json)
SCHEMA_VERSION = "2"


def _now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
ORDER = ["triage", "qualified", "triage_decision", "attached", "loan_check", "placed", "rough", "touch", "engaged", "check_due", "left_rough", "check_answered",
         "submitted", "capital_review", "deal", "rough_record"]
DEAL_STAGE = {"1158225588": "submitted", "1322133851": "capital_review", "1158225589": "deal"}
import team as T  # noqa: E402  rules/team.json: the reps in one place
REP_IDS = T.tag_by_owner()


def _day(p):
    m = re.search(r"runs/(\d{4}-\d{2}-\d{2})/", p.replace(os.sep, "/"))
    return m.group(1) if m else ""


def _runs(pattern, date=None):
    return [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern))) if not date or _day(p) <= date]


def _ev(ts, builder, cid, site, stage, outcome="", reason="", rep="", actor="script", rule_version="", src="", project=""):
    bid = F.bkey(builder or "", cid or None)
    return {"ts": ts, "builder_id": bid, "project_id": f"{bid}|{site}" if site else bid, "stage": stage, "outcome": outcome,
            "reason": (reason or "")[:200], "rep": rep, "actor": actor, "rule_version": rule_version, "source_ref": src, "event_id": "",
            "builder": (builder or "").strip(), "project": (project or "").strip(), "event_time": ts}


def _site_of(slot):
    k = slot.get("key") or ""
    return k.split("|", 1)[0] if "|" in k else (slot.get("site_code") or slot.get("project") or "")


def _left_reason(r):
    r = (r or "").lower()
    for k in ("engaged", "disqualif", "callback", "finished", "removed", "window closed"):
        if k in r:
            return {"disqualif": "disqualified", "window closed": "window_closed"}.get(k, k)   # Control arm: 10 business days
    return "other"


def collect(date=None):
    rel = lambda p: os.path.relpath(p, ROOT)
    out = []
    for p in _runs("lead-triage.json", date):
        d = _day(p)
        for r in json.load(open(p, encoding="utf-8")).get("rows", []):
            out.append(_ev(d, r.get("builder"), r.get("hubspot_id"), r.get("id"), "triage", r.get("suggest"), "; ".join(r.get("checks") or []), src=rel(p)))
    out += qualified(date)
    for p in _runs("lead-attached.json", date):
        for r in json.load(open(p, encoding="utf-8")).get("rows", []):
            out.append(_ev(_day(p), r.get("builder"), r.get("hubspot_id"), r.get("id"), "attached", r.get("where"), r.get("why"), src=rel(p)))
    for p in _runs("radar-triage.json", date):
        for x in json.load(open(p, encoding="utf-8")).get("docs", []):
            out.append(_ev((x.get("at") or _day(p))[:10], x.get("builder"), None, x.get("id"), "triage_decision", x.get("decision") or "Retracted",
                           actor="Ryan", src=rel(p)))
    names = {}
    for p in _runs("lead-triage.json", date):
        for r in json.load(open(p, encoding="utf-8")).get("rows", []):
            names[r["id"]] = (r.get("builder"), r.get("hubspot_id"))
    for p in _runs("lead-loan-checks*.csv", date):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            b, h = names.get(r["id"], ("", None))
            out.append(_ev(r.get("checked_on") or _day(p), b, h, r["id"], "loan_check", r.get("result"), r.get("lender"), src=rel(p)))
    for p in _runs("radar-loaded.json", date):
        for r in json.load(open(p, encoding="utf-8")).get("rows", []):
            out.append(_ev(_day(p), r.get("builder"), None, r.get("id"), "placed", r.get("where"), r.get("why"), src=rel(p)))
    import rough_events as RE   # the Rough is replayed from this log (step 6), one view per day it changed
    _rr = FN_load_cached()
    for d_ in sorted({e["ts"] for e in _rr if e.get("stage") == RE.STAGE and (not date or e["ts"] <= date)}):
        p = os.path.join(ROOT, "runs", d_, "rough-state.json")   # the view's name, for the event's source; not read
        st = RE.replay(d_, events=_rr)
        for rep, R in (st.get("reps") or {}).items():
            for s in R.get("slots", []) + R.get("exited", []):   # a record Ryan removed is its own entry, below
                if not s.get("builder") or not (s.get("entered") or s.get("loop_start")):
                    continue
                site, ent = _site_of(s), s.get("entered") or s.get("loop_start")
                e = _ev(ent, s["builder"], s.get("company_id"), site, "rough", s.get("arm", ""), rep=rep, src=rel(p), project=s.get("project", ""))
                e["event_id"] = f"entry:{rep}:{e['builder_id']}:{ent}"
                out.append(e)
            for s in R.get("slots", []):   # an engaged builder whose slot waits on the rep's Quick check
                if s.get("status") == "locked" and s.get("builder"):
                    out.append(_ev(s.get("locked_on") or _day(p), s["builder"], s.get("company_id"), _site_of(s), "check_due", "locked",
                                   rep=rep, src=rel(p), project=s.get("project", "")))
            for s in R.get("exited", []):
                if s.get("event_date") and "engaged" in (s.get("reason") or ""):
                    out.append(_ev(s["event_date"], s.get("builder"), s.get("company_id"), _site_of(s), "engaged", "", rep=rep, actor="HubSpot",
                                   src=rel(p), project=s.get("project", "")))
                if s.get("left_on"):
                    out.append(_ev(s["left_on"], s.get("builder"), s.get("company_id"), _site_of(s), "left_rough", _left_reason(s.get("reason")),
                                   s.get("reason"), rep=rep, src=rel(p), project=s.get("project", "")))
                if (s.get("check") or {}).get("financing") or (s.get("check") or {}).get("q1"):
                    out.append(_ev((s["check"].get("at") or s.get("left_on") or "")[:10], s.get("builder"), s.get("company_id"), _site_of(s),
                                   "check_answered", s["check"].get("financing") or s["check"].get("q1"), rep=rep, actor="rep", src=rel(p)))
            for s in R.get("removed", []):   # a builder dealt and then removed by Ryan: its own entry, closed by the removal
                ent = (s.get("entered") or "")[:10]
                if not s.get("builder") or not ent:
                    continue
                e = _ev(ent, s["builder"], s.get("company_id"), _site_of(s), "rough", s.get("arm", ""), rep=rep, src=rel(p), project=s.get("project", ""))
                e["event_id"] = f"entry:removed:{rep}:{e['builder_id']}:{ent}"
                x = _ev((s.get("removed_on") or ent)[:10], s.get("builder"), s.get("company_id"), _site_of(s),
                        "left_rough", "removed", s.get("quote", "")[:120], rep=rep, actor="Ryan", src=rel(p), project=s.get("project", ""))
                x["event_id"] = f"exit:removed:{rep}:{e['builder_id']}:{ent}"
                out += [e, x]
    rough_b = {}
    for e in sorted((e for e in out if e["stage"] == "rough"), key=lambda e: e["ts"]):
        rough_b.setdefault(e["builder_id"], (e["rep"], e["ts"]))   # touches count from the builder's first Rough entry
    hp = _runs("builder-history.csv", date)
    seen_t = set()
    for p in hp[-1:] + _runs("rough-activity-hubspot.csv", date):
        for h in csv.DictReader(open(p, encoding="utf-8")):
            e = _ev(h["date"][:10], h.get("builder"), h.get("company_id"), "", "touch", f'{h.get("kind")} {h.get("direction")}'.strip(),
                    h.get("outcome") or "", actor=h.get("who") or ("builder" if h.get("direction") == "in" else ""), src=rel(p))
            if e["builder_id"] not in rough_b or e["ts"] < rough_b[e["builder_id"]][1]:
                continue   # touches count from the day the builder was dealt to a Rough
            k = h.get("id") or (e["builder_id"], e["ts"], e["outcome"], e["reason"])
            if k in seen_t:
                continue
            seen_t.add(k)
            e["rep"] = rough_b[e["builder_id"]][0]
            e["event_id"] = h.get("id") or ""   # the HubSpot activity id: two calls on one day stay two touches
            out.append(e)
    dp = sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "builder-deals-*.csv")))
    dp = [p for p in dp if not date or re.search(r"(\d{4}-\d{2}-\d{2})", p).group(1) <= date]
    for p in dp[-1:]:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            stg = DEAL_STAGE.get(r.get("dealstage"))
            if stg:
                out.append(_ev((r.get("createdate") or "")[:10], r.get("company_name"), r.get("company_id"), f'deal:{r["deal_id"]}', stg,
                               r.get("dealname"), rep=REP_IDS.get(r.get("hubspot_owner_id"), ""), actor="HubSpot", src=os.path.relpath(p, ROOT)))
    return [e for e in out if e["ts"] and e["builder_id"] not in ("", "n:")]


GATE_MARK = {"pass": "+", "fail": "x", "unknown": "?"}


def gate_sig(g):
    """The 6 gate results in one short string, e.g. "homebuilder+ project? theirs? timely+ not_financed+ reachable?"."""
    return " ".join(f"{k}{GATE_MARK.get((v or {}).get('result'), '?')}" for k, v in (g or {}).items())


def _engine(day_dir):
    """{lead id: gates.json row} from the gate engine's run that day (scripts/gates.py), or {} before it ran."""
    p = os.path.join(day_dir, "gates.json")
    if not os.path.exists(p):
        return {}, ""
    g = json.load(open(p, encoding="utf-8"))
    return {r["id"]: r for r in g.get("rows", [])}, g.get("rules_hash", "")


def qualified(date=None):
    """One event per lead per change (leads plan): a lead's first appearance, and each day its stage or gates differ.
    The gate engine rides on the same event (Ryan, 2026-12-15: gates "integrated with the project ledger"): when
    runs/<d>/gates.json exists, rule_version is its rules hash and detail carries {"engine": step, sig, evidence}. An event
    also fires when only the engine's result changed. An event carrying the engine's result has event_id ending ":e<sig
    hash>", so a replay adds nothing and an event logged before the engine ran keeps its plain id. outcome stays the lead's stage until cutover."""
    import hashlib
    out, last = [], {}
    for p in _runs("leads.json", date):
        d, rel = _day(p), os.path.relpath(p, ROOT)
        E, rh = _engine(os.path.dirname(p))
        for x in json.load(open(p, encoding="utf-8")).get("leads", []):
            en = E.get(x["id"])
            sig = (x.get("stage"), gate_sig(x.get("gates")))
            esig = (en or {}).get("sig", "")
            prev = last.get(x["id"])
            if prev and prev[:2] == sig and (not esig or prev[2] == esig):
                continue
            last[x["id"]] = (sig[0], sig[1], esig or (prev[2] if prev else ""))
            e = _ev(d, x.get("builder"), None, x["id"], "qualified", sig[0], sig[1], actor="script", src=rel, project=x.get("project"))
            if x.get("builder_id"):   # already the registry key (lead_triage resolves it)
                e["builder_id"], e["project_id"] = x["builder_id"], f"{x['builder_id']}|{x['id']}"
            if e["builder_id"] in ("", "n:"):   # a filing that names no builder: its own nb: id, as in the table (signal_explorer.ledger_ids)
                nb = "nb:" + re.sub(r"[^A-Za-z0-9_.:-]", "", x["id"])
                e["builder_id"], e["project_id"] = nb, f"{nb}|{x['id']}"
            det = {"pattern": x.get("pattern", "")}
            if en:
                det["engine"] = {"step": en.get("step", ""), "sig": esig, "evidence": en.get("evidence", {})}
                e["rule_version"] = rh
            # an event carrying the engine's result has its own id: a plain one logged before the engine ran stays as it was
            e["event_id"] = f"qualified:{x['id']}:{d}" + (":e" + hashlib.md5(esig.encode()).hexdigest()[:8] if esig else "")
            e["detail"] = json.dumps(det)
            out.append(e)
        # Ryan, 2026-12-17 ("the ledger is the source of truth"): every project's gate result is on the ledger, whatever its
        # origin. Ranked (cl:) and Projects & land (pl:) rows are not in leads.json, so they ride on their engine row. outcome
        # is the lifecycle's word for the step (rules/lifecycle.json qualified); detail.engine keeps the exact step
        import pool as _PL
        for i, en in E.items():
            if en.get("origin") not in ("ranked", "projects & land"):
                continue
            esig, step = en.get("sig", ""), en.get("step", "")
            prev = last.get(i)
            if prev and prev[2] == esig:
                continue
            last[i] = ("", "", esig)
            oc = ("Pool" if step == "Pool" else "Ready" if step == "your approval" else
                  "Not a fit" if step.startswith("held") else "Checking")
            e = _ev(d, en.get("builder"), None, "", "qualified", oc, step, actor="script",
                    src=os.path.relpath(os.path.join(os.path.dirname(p), "gates.json"), ROOT), project=en.get("project"))
            b = _PL.bid(en.get("builder", ""))
            e["builder_id"], e["project_id"] = b, f"{b}|{en.get('site_code') or i}"
            e["rule_version"] = rh
            e["event_id"] = f"qualified:{i}:{d}:e" + hashlib.md5(esig.encode()).hexdigest()[:8]
            e["detail"] = json.dumps({"engine": {"step": step, "sig": esig, "evidence": en.get("evidence", {}), "origin": en.get("origin")}})
            out.append(e)
    return out


def precision(events=None):
    """Per ISO week a lead first reached the Pool: leads by pattern, and how many of their builders were dealt, engaged,
    submitted (the agents' own score: share of builders handed to reps that become Project submissions)."""
    ev = load() if events is None else events
    first = {}
    for e in sorted((e for e in ev if e["stage"] == "qualified" and e["outcome"] == "Pool"), key=lambda e: e["ts"]):
        first.setdefault(e["project_id"], e)
    reached = {s: {e["builder_id"] for e in ev if e["stage"] == s} for s in ("rough", "submitted")}
    reached["engaged"] = {e["builder_id"] for e in ev if e["stage"] == "left_rough" and e["outcome"] == "engaged"}
    rows = {}
    for e in first.values():
        y, w, _ = __import__("datetime").date.fromisoformat(e["ts"]).isocalendar()
        pat = json.loads(e.get("detail") or "{}").get("pattern", "")
        r = rows.setdefault((f"{y}-W{w:02d}", pat), {"pooled": 0, "dealt": 0, "engaged": 0, "submitted": 0})
        r["pooled"] += 1
        for s, k in (("rough", "dealt"), ("engaged", "engaged"), ("submitted", "submitted")):
            r[k] += e["builder_id"] in reached[s]
    return rows


def key(e):
    if e.get("event_id"):
        return ("id", e["event_id"])
    if e["stage"] in ("rough", "left_rough"):   # one entry and one exit per builder, rep and day, whichever file reported it
        return (e["project_id"], e["stage"], e["rep"], e["ts"][:10], e["outcome"] if e["stage"] == "left_rough" else "")
    return (e["project_id"], e["stage"], e["outcome"], e["ts"][:10], e["reason"][:60])


def load(path=LOG):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def FN_load_cached():
    return load()


def migrate(path=LOG):
    """One time (step 6): the header gains the detail column. Every row keeps its values; nothing else changes."""
    if not os.path.exists(path):
        return False
    with open(path, newline="", encoding="utf-8") as f:
        head = next(csv.reader(f), [])
    if head == COLS:
        return False
    rows = load(path)
    extra = [c for c in head if c not in COLS]   # never drop a column this code does not know (chunk 2, guard 2)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + extra)
        w.writeheader()
        w.writerows({c: r.get(c, "") or "" for c in COLS + extra} for r in rows)
    return True


def append(events, path=LOG):
    """Append events as given (no de-duplication beyond the caller's). Never rewrites a row."""
    migrate(path)
    first = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if first:
            w.writeheader()
        rt = _now()   # v2: every new row says when it was recorded; event_time defaults to ts (a date when only the date is known)
        w.writerows({c: (e.get(c, "") or "") or {"event_time": e.get("ts", ""), "recorded_time": rt,
                                                   "schema_version": SCHEMA_VERSION}.get(c, "") for c in COLS} for e in events)


def sync(date=None, path=LOG, events=None):
    """Append events not yet in the log. Never rewrites a row."""
    have = {key(e) for e in load(path)}
    new = [e for e in (collect(date) if events is None else events) if key(e) not in have]
    seen = set()
    new = [e for e in new if not (key(e) in seen or seen.add(key(e)))]
    new.sort(key=lambda e: (e["ts"], ORDER.index(e["stage"]) if e["stage"] in ORDER else 99))
    append(new, path)
    return new


def conversion(events=None):
    """Builders per rep reaching each Rough stage: dealt → touched → engaged → submitted → capital review → deal."""
    ev = load() if events is None else events
    dealt = {}
    for e in ev:
        if e["stage"] == "rough" and e["rep"]:
            dealt.setdefault(e["rep"], {}).setdefault(e["builder_id"], e["ts"])
    rows = {}
    for rep, bs in dealt.items():
        def reached(stage, outcome=None, after=True):
            return {e["builder_id"] for e in ev if e["builder_id"] in bs and e["stage"] == stage and (outcome is None or e["outcome"] == outcome)
                    and (not after or e["ts"] >= bs[e["builder_id"]])}
        removed = {e["builder_id"] for e in ev if e["stage"] == "left_rough" and e["outcome"] == "removed" and e["rep"] == rep} - set(bs)
        base = set(bs)   # dealt = has a Rough entry; a builder Ryan removed and never re-dealt has none
        rows[rep] = {"dealt": len(base), "touched": len(reached("touch") & base), "engaged": len(reached("left_rough", "engaged") & base),
                     "submitted": len(reached("submitted") & base), "capital_review": len(reached("capital_review") & base),
                     "deal": len(reached("deal") & base), "removed_by_ryan": len(removed)}
    return rows


def self_test():
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "f.csv")
    e1 = {"ts": "2026-12-01", "builder_id": "B1", "project_id": "B1|S", "stage": "rough", "outcome": "loop", "reason": "", "rep": "ben",
          "actor": "script", "rule_version": "", "source_ref": "x"}
    e2 = dict(e1, ts="2026-12-02", stage="touch", outcome="call out", project_id="B1")
    e3 = dict(e1, ts="2026-12-03", stage="left_rough", outcome="engaged")
    assert len(sync(path=p, events=[e1, e2])) == 2
    assert len(sync(path=p, events=[e1, e2, e3])) == 1, "append-only: known events are not written twice"
    c = conversion(load(p))["ben"]
    assert (c["dealt"], c["touched"], c["engaged"]) == (1, 1, 1)
    q = os.path.join(tempfile.mkdtemp(), "runs")
    G = lambda r: {"homebuilder": {"result": r}, "reachable": {"result": "unknown"}}
    for d, st, g in (("2026-12-09", "Checking", "unknown"), ("2026-12-10", "Checking", "unknown"), ("2026-12-11", "Pool", "pass")):
        os.makedirs(os.path.join(q, d)); json.dump({"leads": [{"id": "L1", "builder": "B1", "stage": st, "gates": G(g), "pattern": "loan CLEAR"}]},
                                                   open(os.path.join(q, d, "leads.json"), "w"))
    global ROOT
    keep, ROOT = ROOT, os.path.dirname(q)
    try:
        qe = qualified()
    finally:
        ROOT = keep
    assert [(e["ts"], e["outcome"]) for e in qe] == [("2026-12-09", "Checking"), ("2026-12-11", "Pool")], "one event per change"
    assert qe[1]["reason"] == "homebuilder+ reachable?"
    # the gate engine rides on the event (2026-12-15): rule_version + detail.engine; an engine-only change fires; replay is idempotent
    json.dump({"rules_hash": "abc123def456", "rows": [{"id": "L1", "step": "Pool", "sig": "timely+ approval+", "evidence": {}}]},
              open(os.path.join(q, "2026-12-11", "gates.json"), "w"))
    os.makedirs(os.path.join(q, "2026-12-12")); json.dump({"leads": [{"id": "L1", "builder": "B1", "stage": "Pool", "gates": G("pass"), "pattern": "loan CLEAR"}]},
                                                       open(os.path.join(q, "2026-12-12", "leads.json"), "w"))
    json.dump({"rules_hash": "abc123def456", "rows": [{"id": "L1", "step": "Needs HubSpot", "sig": "timely+ hubspot?", "evidence": {"hubspot": "x"}}]},
              open(os.path.join(q, "2026-12-12", "gates.json"), "w"))
    keep, ROOT = ROOT, os.path.dirname(q)
    try:
        qe2 = qualified()
    finally:
        ROOT = keep
    eng = [e for e in qe2 if e["rule_version"]]
    assert [(e["ts"], json.loads(e["detail"])["engine"]["step"]) for e in eng] == [("2026-12-11", "Pool"), ("2026-12-12", "Needs HubSpot")], eng
    assert all(":e" in e["event_id"] for e in eng) and qe2[0]["event_id"] == "qualified:L1:2026-12-09"
    p2 = os.path.join(tempfile.mkdtemp(), "f.csv")
    assert len(sync(path=p2, events=qe2)) == 3 and len(sync(path=p2, events=qe2)) == 0, "a second replay adds 0 rows"
    pr = precision(qe)
    assert list(pr.values()) == [{"pooled": 1, "dealt": 0, "engaged": 0, "submitted": 0}]
    print("funnel self-test: 9 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync", action="store_true"); ap.add_argument("--date")
    ap.add_argument("--conversion", action="store_true"); ap.add_argument("--status"); ap.add_argument("--precision", action="store_true"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.sync:
        new = sync(a.date)
        from collections import Counter
        print(f"{len(new)} new events → {os.path.relpath(LOG, ROOT)} ({len(load())} in all): "
              + ", ".join(f"{k} {v}" for k, v in sorted(Counter(e['stage'] for e in new).items(), key=lambda kv: ORDER.index(kv[0]))))
    if a.conversion:
        for rep, r in conversion().items():
            print(rep, r)
    if a.precision:
        print("week | pattern | pooled | dealt | engaged | submitted")
        for (wk, pat), r in sorted(precision().items()):
            print(f"{wk} | {pat} | {r['pooled']} | {r['dealt']} | {r['engaged']} | {r['submitted']}")
    if a.status:
        bid = F.bkey(a.status)
        for e in load():
            if e["builder_id"] == bid:
                print(e["ts"], e["stage"], e["outcome"], e["rep"], e["reason"][:80])


if __name__ == "__main__":
    sys.exit(main() or 0)
