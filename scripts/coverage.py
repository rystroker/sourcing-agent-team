#!/usr/bin/env python3 -I
"""Coverage count (D-091 rule 5; Ryan, 2026-12-21: "any time new leads are loaded, I need to be able to wake up in the
morning, with each and every one of them processed and run through all gates").

Every row of the gate run is in exactly one state:
  ready      past every check: your approval, the Pool, with a rep, or a HubSpot / contact step that has an owner
  held       stopped at a gate with a reason (the reason is the hold; a later check that did not run is not owed)
  waiting    passed the free gates and waits on a named owner (Ryan's call, Keenan, Trevor and Keenan's rule)
  unrun      passed the free gates and a check never ran: the state this count exists to catch
and every record of the newest Market Data load has a row in the gate run or a labeled drop by the prioritizer.

    python3 -I scripts/coverage.py --date 2026-12-21     writes runs/<date>/coverage.json, prints the count
    python3 -I scripts/coverage.py --date <d> --todo     also writes runs/<date>/processing-todo.csv, the one check list
    python3 -I scripts/coverage.py --date <d> --report --by "<agent run>" [--why runs/<d>/processing-why.csv]
        the Builder Prioritization and Processing agent ends every processing pass with this: it recounts, rewrites the
        todo with what is still not run, and writes runs/<date>/processing-report.json (score: checks not run; target 0).
        processing-why.csv (id, check, why, waits_on) names why each row still not run is not run and who it waits on.
    python3 -I scripts/coverage.py --test

check_run "coverage" lists every unrun check and every unaccounted record (level "lead": a warning, never a stop of the
publish; the alert ladder reads coverage.json). Until every stage carries market_id (audit leak 8) the load's records
are matched by site code + builder + project name; that line of the count says so.
"""
import glob, datetime as dt, argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREE = ("entity_named", "address", "timely", "homebuilder", "project")     # a hold here ends the lead's checks
CHECKS = {"not_financed": "loan screen", "homebuilder": "web / builder check", "theirs": "site-owner check",
          "contact_on_file": "contact check", "paid_lookup": "contact lookup", "hubspot": "HubSpot read-back"}
UNRUN = re.compile(r"\bnot run\b|not checked yet(?!: checked)|not read back yet|no evidence yet|not checked$", re.I)
# One agent is accountable for every check running (Ryan, 2026-12-22, D-104): Builder Prioritization and
# Processing. OWNER says what each check waits on; HOW is the step on its list (runs/<d>/processing-todo.csv).
ACCOUNTABLE = "Builder Prioritization and Processing"
OWNER = {"loan screen": f"{ACCOUNTABLE} (Elementix loan check)", "web / builder check": f"{ACCOUNTABLE} (web lookup)",
         "site-owner check": f"{ACCOUNTABLE} (Elementix parcel owner)", "contact check": f"{ACCOUNTABLE} (HubSpot pull)",
         "contact lookup": f"{ACCOUNTABLE} (paid Elementix lookup, at the release)",
         "HubSpot read-back": f"{ACCOUNTABLE} (HubSpot read-back, at the release)"}
HOW = {"loan screen": "Elementix loan check, four checks, loans from 3 months before the filing (D-105); Radar lead: lead-loan-checks-<date>.csv then verify_queue.py --merge; board row: decisions-loan.csv",
       "loan re-check": "Elementix loan check again (the stored result is older than rules loan_screen.refresh allows)",
       "web / builder check": "search the builder, read its site; record with web_lookup.py --record",
       "site-owner check": "Elementix parcel owner; merge with verify_queue.py --merge",
       "contact check": "HubSpot pull (pull_queue.py), then leads.py and gates.py",
       "contact lookup": "paid Elementix lookup, only for rows in unlock-queue.csv",
       "HubSpot read-back": "load_approved.py --date <date> --merge (reads company, contact and Lead back); a missing record is created at Ryan's release",
       "held search (Elementix)": "held_research_queue.py --date <date> writes the batch; work it read only per reference/held-research-brief.md; then held_research_merge.py --date <date> and gates.py",
       "held search (web)": "held_research_queue.py --date <date> writes the batch; search the builder per reference/held-research-brief.md; then held_research_merge.py --date <date> and gates.py"}
OWNER.update({"held search (Elementix)": f"{ACCOUNTABLE} (Elementix search on a held lead)", "held search (web)": f"{ACCOUNTABLE} (web search on a held lead)"})
SEARCH = {"elementix": "held search (Elementix)", "web": "held search (web)"}


def held_searches(date, root=ROOT):
    """{gate id: [check names]} for held leads whose Elementix or web search has not run (Ryan, 2026-12-23: "run every Elementix
    and web search first"; held_groups.owed). Counted only while rules fixes.processing_step is on (the Processing step works
    them); {} otherwise, and for a test root."""
    if root != ROOT:
        return {}
    try:
        P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
        if not ((P.get("fixes") or {}).get("processing_step") or {}).get("on"):
            return {}
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import held_groups as HG
        H = HG.load(date) or {}
    except Exception:
        return {}
    return {y["id"]: [SEARCH[k] for k in y.get("owed") or [] if k in SEARCH]
            for sct in H.get("sections", []) for g in sct["groups"] for y in g["rows"] if any(k in SEARCH for k in y.get("owed") or [])}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def classify(row):
    """-> (state, detail, [unrun check names]) for one gates.json row."""
    step, G = row.get("step", ""), row.get("gates") or {}
    if step.startswith("held:"):
        k = step.split(": ", 1)[1].split(",")[0].strip()
        why = (G.get(k) or {}).get("why", "")
        if k == "not_financed" and UNRUN.search(why):
            return "unrun", "loan screen", ["loan screen"]
        return "held", k, []
    unrun = []
    for k, name in CHECKS.items():
        g = G.get(k) or {}
        if g.get("result") in ("flag", "held", "wait", "unknown") and UNRUN.search(g.get("why", "")):
            unrun.append(name)
    # a released lead's later steps are "runs after ..." by design; only a real unrun wording counts
    if unrun and step not in ("Pool",):
        return "unrun", ", ".join(unrun), unrun
    if step.startswith("waiting on"):
        return "waiting", step[len("waiting on "):], []
    return "ready", step, []


def load_records(date, root=ROOT):
    """The newest Market Data load on or before date: [(market_id, builder, project, site_code)]."""
    cp, mp = os.path.join(root, "data", "market-data", "changes.csv"), os.path.join(root, "data", "market-data", "market.csv")
    if not (os.path.exists(cp) and os.path.exists(mp)):
        return "", []
    adds = [r for r in csv.DictReader(open(cp, encoding="utf-8")) if r.get("field") == "(record added)" and r.get("date", "") <= date]
    if not adds:
        return "", []
    batch = max(r["date"] for r in adds)
    ids = {r["market_id"] for r in adds if r["date"] == batch}
    return batch, [(r["market_id"], r.get("builder", ""), r.get("project", ""), r.get("site_code", ""))
                   for r in csv.DictReader(open(mp, encoding="utf-8")) if r["market_id"] in ids]


def count(date, root=ROOT, run=None, now=None):
    run = run or os.path.join(root, "runs", date)
    gp = os.path.join(run, "gates.json")
    if not os.path.exists(gp):
        return {"date": date, "ran": False, "why": "no gates.json: the gate run did not run"}
    rows = json.load(open(gp, encoding="utf-8")).get("rows", [])
    out = {"date": date, "ran": True, "rows": len(rows), "states": collections.Counter(), "held": collections.Counter(),
           "waiting": collections.Counter(), "unrun_by_check": collections.Counter(), "unrun": [], "load": {}}
    for r in rows:
        st, det, un = classify(r)
        out["states"][st] += 1
        if st == "held":
            out["held"][det] += 1
        elif st == "waiting":
            out["waiting"][det] += 1
        elif st == "unrun":
            for u in un:
                out["unrun_by_check"][u] += 1
            out["unrun"].append({"id": r.get("id", ""), "builder": r.get("builder", ""), "project": r.get("project", ""),
                                 "checks": un, "owner": "; ".join(sorted({OWNER.get(u, "") for u in un}))})
    hs = held_searches(date, root)   # a held lead whose search has not run is a check not run, not a hold (Job 1)
    for r in rows:
        un = hs.get(r.get("id", ""))
        if un and classify(r)[0] == "held":
            out["states"]["held"] -= 1
            out["states"]["unrun"] += 1
            out["held"][classify(r)[1]] -= 1
            for u in un:
                out["unrun_by_check"][u] += 1
            out["unrun"].append({"id": r.get("id", ""), "builder": r.get("builder", ""), "project": r.get("project", ""),
                                 "checks": un, "owner": "; ".join(sorted({OWNER.get(u, "") for u in un}))})
    batch, recs = load_records(date, root)
    if recs:
        by_name = collections.defaultdict(list)
        for r in rows:
            by_name[(norm(r.get("builder")), norm(r.get("project")))].append(r)
        proj = {norm(r.get("project")) for r in rows}
        cand = {}
        cp = os.path.join(run, "candidates.csv")
        if os.path.exists(cp):
            for c in csv.DictReader(open(cp, encoding="utf-8")):
                cand[(norm(c.get("builder")), norm(c.get("project")))] = c.get("drop_reason") or c.get("status") or ""
        gated = dropped = 0
        missing = []
        for mid, b, p, sc in recs:
            if by_name.get((norm(b), norm(p))) or (not norm(b) and norm(p) in proj):
                gated += 1
            elif cand.get((norm(b), norm(p))):
                dropped += 1
            else:
                missing.append({"market_id": mid, "builder": b, "project": p})
        out["load"] = {"batch": batch, "records": len(recs), "gated": gated, "dropped_with_a_label": dropped, "no_row": missing,
                       "matched_by": "site code + builder + project name (market_id is not carried yet)"}
    for k in ("states", "held", "waiting", "unrun_by_check"):
        out[k] = dict(out[k])
    out["rechecks_due"] = rechecks_due(date, root, run)
    prev = previous(date, root, run)
    out["gates_built_at"] = json.load(open(gp, encoding="utf-8")).get("built_at", "")
    out["counted_at"] = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    carry(out, prev)
    out["ladder"] = ladder(out)
    out["alert"] = alert(out, prev)
    return out


AMBER_RUNS, PUSH_HOURS = 2, 24   # the alert ladder (D-091 rule 6): amber after 2 counts in a row, to Ryan after 24 hours


def carry(c, prev):
    """Each not-run row keeps how long it has been not run: `runs` (gate runs counted in a row) and `since` (first count
    that saw it), carried from the count before by lead id. A second count of the same gate run adds no run."""
    was = {u.get("id"): u for u in (prev.get("unrun") or []) if u.get("id")}
    # a count written before the ladder existed has no gate-run stamp: not a run to add
    same = not prev.get("gates_built_at") or prev.get("gates_built_at") == c.get("gates_built_at")
    for u in c["unrun"]:
        w = was.get(u["id"]) or {}
        u["runs"] = (w.get("runs") or 1) + (0 if same else 1) if w else 1
        u["since"] = w.get("since") or c["counted_at"]


def hours(a, b):
    f = lambda x: dt.datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ")
    try:
        return (f(b) - f(a)).total_seconds() / 3600
    except Exception:
        return 0.0


def ladder(c):
    """{"amber": [...], "push": [...]}: not-run rows by rung. amber = not run for AMBER_RUNS gate runs in a row (the Radar
    chip and the first line of the Strategist's note); push = not run for PUSH_HOURS or more, or a whole check down
    (JUMP or more rows waiting on the same check): Ryan is told now."""
    row = lambda u: {"id": u["id"], "builder": u["builder"], "project": u["project"], "checks": u["checks"], "owner": u["owner"],
                     "runs": u["runs"], "hours": round(hours(u["since"], c["counted_at"]), 1)}
    down = {k for k, v in c["unrun_by_check"].items() if v >= JUMP}
    push = [row(u) for u in c["unrun"] if hours(u["since"], c["counted_at"]) >= PUSH_HOURS or down & set(u["checks"])]
    ids = {u["id"] for u in push}
    return {"amber": [row(u) for u in c["unrun"] if u["runs"] >= AMBER_RUNS and u["id"] not in ids], "push": push,
            "checks_down": sorted(down)}


JUMP = 5   # a rise of this many "check not run" rows over the last count is an alert (trunk, 2026-12-22: 13 not run alerted nobody)


def rechecks_due(date, root=ROOT, run=None):
    """Loan re-checks that are overdue on the board's Priority projects (rules loan_screen.refresh; D-103: the
    weekly re-check is on the one check list, so a morning that skips it is counted here)."""
    run = run or os.path.join(root, "runs", date)
    if not os.path.exists(os.path.join(run, "launch", "allocation.html")):
        return []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python3 -I: the script folder is not on the path
        import board_loan_queue as Q
        return [{"builder": r["builder"], "project": r["project"], "why": r["why"], "blocking": r["blocking"]} for r in Q.queue(date, run)]
    except Exception as e:   # the count never fails the run over the queue; it says so
        return [{"builder": "", "project": "", "why": f"re-check queue unreadable: {e}", "blocking": "no"}]


def previous(date, root=ROOT, run=None):
    """The count before this one: this run's coverage.json as it stands (an earlier count today), else the newest earlier day's."""
    here = os.path.join(run or os.path.join(root, "runs", date), "coverage.json")
    ps = [here] if os.path.exists(here) else []
    ps += sorted((q for q in glob.glob(os.path.join(root, "runs", "*", "coverage.json")) if q.split(os.sep)[-2] < date), reverse=True)[:1]
    for q in ps:
        try:
            return json.load(open(q, encoding="utf-8"))
        except Exception:
            continue
    return {}


def alert(c, prev):
    """Reasons to alert Ryan now, [] when none: a jump in rows with a check not run, or loan re-checks overdue."""
    out = []
    was, now = len(prev.get("unrun") or []), len(c["unrun"])
    if prev.get("ran") and now - was >= JUMP:
        out.append(f"checks not run rose from {was} to {now}: " + ", ".join(f"{k} {v}" for k, v in sorted(c["unrun_by_check"].items())))
    if c.get("rechecks_due"):
        out.append(f"{len(c['rechecks_due'])} loan re-check{'s' if len(c['rechecks_due']) != 1 else ''} overdue (Elementix)")
    L = c.get("ladder") or {}
    for k in L.get("checks_down", []):
        out.append(f"{k}: {c['unrun_by_check'][k]} leads waiting on it (the check looks down)")
    old = [u for u in L.get("push", []) if u["hours"] >= PUSH_HOURS]
    if old:
        out.append(f"{len(old)} lead{'s' if len(old) != 1 else ''} with a check not run for {PUSH_HOURS}+ hours: "
                   + "; ".join(f"{u['builder'] or u['project']} ({', '.join(u['checks'])}; owner: {u['owner']})" for u in old[:5]))
    return out


def todo(c):
    """The one check list (D-104): one row per lead and check not run, plus each overdue loan re-check, with how
    to run it. The Builder Prioritization and Processing agent works it until it is empty."""
    out = [{"id": u["id"], "builder": u["builder"], "project": u["project"], "check": k, "how": HOW.get(k, ""),
            "runs_not_run": u.get("runs", 1), "since": u.get("since", "")} for u in c.get("unrun", []) for k in u["checks"]]
    out += [{"id": "", "builder": r["builder"], "project": r["project"], "check": "loan re-check", "how": HOW["loan re-check"] + ": " + r["why"],
             "runs_not_run": "", "since": ""} for r in c.get("rechecks_due") or []]
    return out


def stale(date, root=ROOT, run=None):
    """Why the count is missing or behind the gate run, "" when it is current (the health check reads this)."""
    run = run or os.path.join(root, "runs", date)
    gp, cp = os.path.join(run, "gates.json"), os.path.join(run, "coverage.json")
    if not os.path.exists(gp):
        return "no gate run today"
    if not os.path.exists(cp):
        return "the coverage count did not run after today's gate run"
    try:
        c, g = json.load(open(cp, encoding="utf-8")), json.load(open(gp, encoding="utf-8"))
    except Exception as e:
        return f"coverage.json or gates.json unreadable: {e}"
    if c.get("gates_built_at") != g.get("built_at", ""):
        return f"the coverage count is behind the gate run (counted {c.get('gates_built_at') or 'an older run'}, gates built {g.get('built_at', '')})"
    return ""


def findings(date, root=ROOT, run=None):
    c = count(date, root, run)
    if not c.get("ran"):
        return [f"coverage: {c['why']}"]
    bad = [f"{u['builder'] or '(no builder)'} · {u['project']} ({u['id']}): {', '.join(u['checks'])} not run; owner: {u['owner']}" for u in c["unrun"]]
    for m in (c.get("load") or {}).get("no_row", []):
        bad.append(f"Market Data record {m['market_id']} ({m['builder'] or 'no builder'} · {m['project']}), load of {c['load']['batch']}: "
                   "no row in the gate run and no labeled drop")
    return bad


TODO_FIELDS = ["id", "builder", "project", "check", "how", "runs_not_run", "since"]


def todo_key(rows):
    """sha256 of the todo's identity (id, builder, project, check), order-free: the per-run columns do not count."""
    import hashlib
    keys = sorted("|".join((r.get(k) or "") for k in ("id", "builder", "project", "check")) for r in rows)
    return hashlib.sha256("\n".join(keys).encode()).hexdigest()[:16]


def read_todo(run):
    p = os.path.join(run, "processing-todo.csv")
    if not os.path.exists(p):
        return None
    return list(csv.DictReader(open(p, encoding="utf-8")))


def report(before, after, why, by, at):
    """Pure. The processing report (D-104): what the pass worked, what is still not run and why. score = checks not run."""
    k = lambda r: (r.get("id") or "", r.get("builder") or "", r.get("project") or "", r.get("check") or "")
    after_keys = {k(r) for r in after}
    W = {((w.get("id") or ""), (w.get("check") or "")): w for w in why}
    still = []
    for r in after:
        w = W.get((r.get("id") or "", r.get("check") or "")) or {}
        still.append({**{f: r.get(f, "") for f in ("id", "builder", "project", "check")},
                      "why": (w.get("why") or "").strip(), "waits_on": (w.get("waits_on") or "").strip()})
    return {"at": at, "by": by, "score": len(after), "score_line": f"checks not run = {len(after)} (target 0)",
            "before": len(before), "worked": [dict((f, r.get(f, "")) for f in ("id", "builder", "project", "check"))
                                              for r in before if k(r) not in after_keys],
            "still_not_run": still, "todo_key": todo_key(after)}


def report_findings(run):
    """check_run "processing" (D-104): the todo is empty, or the agent's report covers exactly this todo and names
    why each row is still not run and who it waits on. -> [finding]."""
    T = read_todo(run)
    if not T:
        return []
    rp = os.path.join(run, "processing-report.json")
    n = len(T)
    if not os.path.exists(rp):
        return [f"processing: {n} check(s) on processing-todo.csv and no processing report: send the Builder Prioritization and "
                f"Processing agent \"processing {os.path.basename(run.rstrip('/'))}\" (D-104)"]
    try:
        R = json.load(open(rp, encoding="utf-8"))
    except ValueError as e:
        return [f"processing: processing-report.json unreadable: {e}"]
    if R.get("todo_key") != todo_key(T):
        return [f"processing: processing-todo.csv changed after the last processing report ({R.get('at', '?')}): "
                f"{n} check(s) not worked; send the agent \"processing {os.path.basename(run.rstrip('/'))}\" (D-104)"]
    return [f"processing: {r['builder'] or '(no builder)'} · {r['project']} ({r['id']}): {r['check']} still not run and no reason or owner named"
            for r in R.get("still_not_run", []) if not (r.get("why") and r.get("waits_on"))]


def line(c):
    if not c.get("ran"):
        return f"COVERAGE {c['date']}: NOT RUN ({c['why']})"
    s, n = c["states"], len(c["unrun"])
    head = f"COVERAGE {c['date']}: {c['rows']} in = {s.get('ready', 0)} ready + {s.get('held', 0)} held (reason) + {s.get('waiting', 0)} waiting (owner) + {n} with a check not run"
    L = c.get("load") or {}
    if L:
        head += f" · load of {L['batch']}: {L['records']} records = {L['gated']} gated + {L['dropped_with_a_label']} dropped with a label + {len(L['no_row'])} with no row"
    if c.get("rechecks_due"):
        head += f" · {len(c['rechecks_due'])} loan re-checks overdue"
    if c.get("alert"):
        head += " · ALERT: " + "; ".join(c["alert"])
    return head


def self_test():
    G = lambda **k: {"result": "pass", "why": "ok", **k}
    base = {k: G() for k in ("entity_named", "address", "timely", "homebuilder", "project", "not_financed", "theirs", "contact_on_file")}
    row = lambda step, **g: {"id": "x", "builder": "B", "project": "P", "step": step, "gates": {**base, **g}}
    assert classify(row("your approval"))[0] == "ready"
    assert classify(row("held: timely", not_financed=G(result="held", why="loan screen not run (it runs in the call window)")))[0] == "held", \
        "held at a free gate: a later check that did not run is not owed"
    assert classify(row("held: not_financed", not_financed=G(result="held", why="loan screen not run (held until screened)"))) == ("unrun", "loan screen", ["loan screen"])
    assert classify(row("waiting on theirs", theirs=G(result="flag", why="address check not run yet")))[0] == "unrun", "a waiting row with an unrun check is unrun"
    assert classify(row("waiting on theirs", theirs=G(result="flag", why="parcel owner X not tied to the builder")))[0] == "waiting"
    assert classify(row("waiting on homebuilder", homebuilder=G(result="flag", why="web not checked yet: checked: no website of its own confirmed")))[0] == "waiting", \
        "a web check that ran and was inconclusive is a call for a person, not an unrun check"
    assert classify(row("waiting on homebuilder", homebuilder=G(result="flag", why="web not checked yet: not checked yet")))[0] == "unrun"
    assert classify(row("Needs HubSpot", hubspot=G(result="flag", why="Needs HubSpot: not read back yet")))[0] == "unrun"
    c13 = {"unrun": [{}] * 13, "unrun_by_check": {"HubSpot read-back": 12, "web / builder check": 1}, "rechecks_due": []}
    assert alert(c13, {"ran": True, "unrun": [{}] * 7})[0].startswith("checks not run rose from 7 to 13"), "2026-12-22: 7 -> 13 alerted nobody"
    assert alert(c13, {"ran": True, "unrun": [{}] * 10}) == [] and alert(c13, {}) == [], "a small rise, or no earlier count, is no alert"
    assert alert({**c13, "rechecks_due": [{}] * 19}, {"ran": True, "unrun": [{}] * 13}) == ["19 loan re-checks overdue (Elementix)"]
    mk = lambda at, built, un, prev: (lambda c: (carry(c, prev), c.update(ladder=ladder(c)), c)[-1])(
        {"unrun": [dict(u) for u in un], "unrun_by_check": collections.Counter(k for u in un for k in u["checks"]),
         "counted_at": at, "gates_built_at": built, "rechecks_due": []})
    U = [{"id": "a", "builder": "B", "project": "P", "checks": ["HubSpot read-back"], "owner": "Radar release run"}]
    c1 = mk("2026-12-22T10:00:00Z", "g1", U, {})
    assert c1["unrun"][0]["runs"] == 1 and c1["ladder"] == {"amber": [], "push": [], "checks_down": []}, "first sight: no rung"
    c1b = mk("2026-12-22T10:05:00Z", "g1", U, c1)
    assert c1b["unrun"][0]["runs"] == 1, "a second count of the same gate run is not a second run"
    c2 = mk("2026-12-22T12:00:00Z", "g2", U, c1b)
    assert [u["id"] for u in c2["ladder"]["amber"]] == ["a"] and not c2["ladder"]["push"], "two gate runs in a row: amber"
    c3 = mk("2026-12-23T10:30:00Z", "g3", U, c2)
    assert [u["id"] for u in c3["ladder"]["push"]] == ["a"] and not c3["ladder"]["amber"] and "24+ hours" in alert(c3, c2)[0], "24 hours: Ryan is told"
    c4 = mk("2026-12-22T10:00:00Z", "g1", [dict(U[0], id=str(i)) for i in range(5)], {})
    assert c4["ladder"]["checks_down"] == ["HubSpot read-back"] and len(c4["ladder"]["push"]) == 5 and "looks down" in alert(c4, {})[0]
    assert mk("2026-12-23T12:00:00Z", "g4", [], c3)["ladder"]["push"] == [], "a check that ran leaves the ladder"
    T = todo({"unrun": [{"id": "a", "builder": "B", "project": "P", "checks": ["loan screen", "HubSpot read-back"], "runs": 2, "since": "s"}],
              "rechecks_due": [{"builder": "C", "project": "Q", "why": "last checked 2026-12-10", "blocking": "no"}]})
    assert [t["check"] for t in T] == ["loan screen", "HubSpot read-back", "loan re-check"] and all(t["how"] for t in T), "one row per lead and check, each with how to run it"
    assert all(v.startswith(ACCOUNTABLE) for v in OWNER.values()) and set(OWNER) <= set(HOW), "one accountable agent; every check has a how"
    import tempfile
    B = [{"id": "a", "builder": "B", "project": "P", "check": "loan screen"}, {"id": "b", "builder": "C", "project": "Q", "check": "web / builder check"}]
    R = report(B, B[1:], [{"id": "b", "check": "web / builder check", "why": "no website found", "waits_on": "Keenan"}], "t", "now")
    assert R["score"] == 1 and [w["id"] for w in R["worked"]] == ["a"] and R["still_not_run"][0]["waits_on"] == "Keenan", "the report says what was worked and what waits on whom"
    assert todo_key(B) == todo_key(list(reversed(B))) == todo_key([dict(r, runs_not_run="9") for r in B]), "the todo key ignores order and per-run columns"
    with tempfile.TemporaryDirectory() as d:
        wr = lambda rows: (lambda f: (csv.DictWriter(f, fieldnames=TODO_FIELDS, extrasaction="ignore").writeheader(),
                                      csv.DictWriter(f, fieldnames=TODO_FIELDS, extrasaction="ignore").writerows(rows), f.close()))(open(os.path.join(d, "processing-todo.csv"), "w", newline=""))
        assert report_findings(d) == [], "no todo file: nothing owed"
        wr([]); assert report_findings(d) == [], "an empty todo: nothing owed"
        wr(B); assert "no processing report" in report_findings(d)[0], "a todo with no report fails"
        json.dump(report(B, B, [], "t", "now"), open(os.path.join(d, "processing-report.json"), "w"))
        assert len(report_findings(d)) == 2 and all("no reason" in f for f in report_findings(d)), "a row left without why and owner fails"
        json.dump(report(B, B, [dict(r, why="w", waits_on="o") for r in B], "t", "now"), open(os.path.join(d, "processing-report.json"), "w"))
        assert report_findings(d) == [], "every row still not run has a why and an owner: pass"
        wr(B + [{"id": "c", "builder": "D", "project": "R", "check": "contact check"}])
        assert "changed after the last processing report" in report_findings(d)[0], "a new todo row after the report fails until the agent runs"
    print("coverage self-test: 27 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--test", action="store_true")
    ap.add_argument("--todo", action="store_true", help="also write runs/<date>/processing-todo.csv: the one check list")
    ap.add_argument("--report", action="store_true", help="end of a processing pass: recount, rewrite the todo, write processing-report.json")
    ap.add_argument("--by", help="who ran the pass (with --report)")
    ap.add_argument("--why", help="CSV id,check,why,waits_on for each row still not run (with --report)")
    ap.add_argument("--health", action="store_true", help="exit 1 when the count is missing or behind today's gate run")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.health:
        why = stale(a.date)
        print(f"coverage: {why}" if why else "coverage: current")
        return 1 if why else 0
    c = count(a.date)
    c["line"] = line(c)
    c["checks_not_run"] = len(todo(c)) if c.get("ran") else None   # the agent's daily score (D-104): target 0
    json.dump(c, open(os.path.join(ROOT, "runs", a.date, "coverage.json"), "w", encoding="utf-8"), indent=1)
    run = os.path.join(ROOT, "runs", a.date)
    before = (read_todo(run) or []) if a.report else []
    if a.todo or a.report:
        T = todo(c) if c.get("ran") else []
        with open(os.path.join(run, "processing-todo.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=TODO_FIELDS)
            w.writeheader(); w.writerows(T)
        print(f"PROCESSING {a.date}: {len(T)} check(s) to run ({ACCOUNTABLE}); runs/{a.date}/processing-todo.csv")
    if a.report:
        why = list(csv.DictReader(open(a.why, encoding="utf-8"))) if a.why and os.path.exists(a.why) else []
        at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        R = report(before, T, why, a.by or ACCOUNTABLE, at)
        json.dump(R, open(os.path.join(run, "processing-report.json"), "w", encoding="utf-8"), indent=1)
        print(f"PROCESSING REPORT {a.date}: worked {len(R['worked'])} of {R['before']}; SCORE {R['score_line']}")
        for r in R["still_not_run"]:
            print(f"  still not run: {r['builder'] or '(no builder)'} · {r['project']}: {r['check']}; why: {r['why'] or 'NOT GIVEN'}; waits on: {r['waits_on'] or 'NOT GIVEN'}")
    else:
        print(f"SCORE {a.date} ({ACCOUNTABLE}): checks not run = {c['checks_not_run']} (target 0)")
    print(c["line"])
    for u in c.get("unrun", [])[:40]:
        print(f"  not run: {u['builder'] or '(no builder)'} · {u['project']}: {', '.join(u['checks'])} (owner: {u['owner']})")
    for k, word in (("push", "TELL RYAN NOW"), ("amber", "amber")):
        for u in (c.get("ladder") or {}).get(k, []):
            print(f"  {word}: {u['builder'] or '(no builder)'} · {u['project']}: {', '.join(u['checks'])} not run for {u['runs']} run(s), {u['hours']} h (owner: {u['owner']})")
    for m in (c.get("load") or {}).get("no_row", []):
        print(f"  no row: {m['market_id']} {m['builder'] or '(no builder)'} · {m['project']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
