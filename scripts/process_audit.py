#!/usr/bin/env python3 -I
"""Process audit (read-only): trace every raw lead from the Market Data table to the Allocation Pool and test each one
against the intended process (research/bpp-agent/process-spec.md).

Ryan, 2026-12-22: "There cannot be fixes until there a deep audit"; the agent's first job is "a seamless process that takes
new raw leads, delivers them through all gates, every time ... all leads that pass through the gates end up in the
Alocation pool". This script is that audit's Part 1 and, later, the Job 1 score.

    python3 -I scripts/process_audit.py --date 2026-12-22          writes research/bpp-agent/trace-<date>.csv, -totals.md, -totals.json
    python3 -I scripts/process_audit.py --date 2026-12-22 --out DIR
    python3 -I scripts/process_audit.py --date 2026-12-23 --score   the daily Job 1 scores -> runs/<date>/job1-score.json
    python3 -I scripts/process_audit.py --date 2026-12-23 --score --baseline   also research/bpp-agent/job1-baseline-<date>.json
    python3 -I scripts/process_audit.py --test

Job 1 scores (fix 10; Ryan, 2026-12-23: "add all 6 to the plan"; switch rules fixes.job1_scores.on):
  checks not run (target 0) · passed every gate and in the Pool, share (target 100%) · hand fixes that day (target 0):
  a commit on main that writes run data (rules fixes.job1_scores.hand_fix_paths) and was not made by a scheduled run
  (run_commit_patterns) · approved leads short of the Pool past 24 hours with no named reason (decision 4, target 0).

Reads (never writes): data/market-data/market.csv and changes.csv (the loaded records), runs/<d>/candidates.csv (the
prioritizer), runs/<d>/leads.json (labels before the gates), every runs/2026-12-*/gates.json up to <d> (the gate history),
data/events/funnel.csv (approvals, placements, loan checks, with dates). No contact value is read: only the columns in KEEP.

Each record gets one spec state (process-spec.md "States") and one status:
  in_spec   where the spec says it may be, inside its time limit
  terminal  a labeled end state (dropped, stopped with a label, held until the filing changes)
  overdue   past the spec's time limit for its state
  illegal   in a state or transition the spec does not allow
  no_owner  in a state the spec gives no owner or no time limit (a gap in the process itself)
"""
import argparse, collections, csv, datetime as dt, glob, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import coverage as CV   # classify(): the same ready / held / waiting / unrun test check_run uses

KEEP = ["market_id", "record_type", "source_tab", "metro", "county", "builder", "project", "site_code", "lots", "stage", "data_loaded_on"]
BEFORE_POOL = ["entity_named", "address", "timely", "homebuilder", "project", "not_financed", "theirs", "contact_on_file", "approval", "hubspot"]
OK = {"pass", "flag", "n/a"}
# process-spec.md: state -> (owner, limit). Owner "" or limit "" = none on record.
SPEC = {"dropped": ("Ryan's rules (prioritizer)", "terminal"), "stopped_labeled": ("Ryan's rules (intake.worked)", "terminal"),
        "gated:held": ("BPP agent (D-104)", "terminal until the filing changes (D-049)"),
        "gated:waiting": ("named owner", ""), "gated:not_run": ("BPP agent (D-104)", "2 gate runs / 24 h (D-091 rule 6)"),
        "ready": ("Ryan (D-048)", "Ryan's pace"), "needs_contact": ("", ""),
        "needs_hubspot": ("release run; Ron; Ryan for duplicates", "next morning run after approval (D-035)"),
        "pool": ("Strategist via Ryan", "next morning's Rough fill"), "allocated": ("REPS", "terminal"),
        "never_gated": ("BPP agent (D-104)", "next morning run after the load (D-091, D-094)"),
        "no_row": ("BPP agent (D-104)", "next morning run after the load (D-091, D-094)")}
# stages a builder's other project is never gated for, by rule (CLAUDE.md "What we fund and who we call")
BY_RULE = {"Building": "projects already building are not prioritized", "Sold / built out": "projects already building are not prioritized",
           "Land": "land is not dealt to reps until Ryan approves a land opener"}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def gate_id(project_id):
    """funnel.csv project_id is '<builder_id>|<gate id>'."""
    return project_id.split("|", 1)[1] if "|" in (project_id or "") else (project_id or "")


def load(date, root=ROOT):
    j = lambda *p: os.path.join(root, *p)
    market = [{k: r.get(k, "") for k in KEEP} for r in csv.DictReader(open(j("data/market-data/market.csv"), encoding="utf-8"))]
    added = {}
    cp = j("data/market-data/changes.csv")
    if os.path.exists(cp):
        for r in csv.DictReader(open(cp, encoding="utf-8")):
            if r.get("field") == "(record added)":
                added.setdefault(r["market_id"], r["date"])
    cand = {}
    for c in csv.DictReader(open(j("runs", date, "candidates.csv"), encoding="utf-8")):
        k = (norm(c["builder"]), norm(c["project"]))
        if k not in cand or c["section"] != "dropped":
            cand[k] = {"section": c["section"], "drop_reason": c.get("drop_reason", "")}
    leads = {}
    lp = j("runs", date, "leads.json")
    if os.path.exists(lp):
        for l in json.load(open(lp, encoding="utf-8")).get("leads", []):
            leads.setdefault((norm(l.get("builder")), norm(l.get("project"))), {"stage": l.get("stage", ""), "pattern": str(l.get("pattern", ""))})
    hist = collections.defaultdict(dict)
    for gp in sorted(glob.glob(j("runs", "2026-12-*", "gates.json"))):
        day = os.path.basename(os.path.dirname(gp))
        if day <= date:
            for r in json.load(open(gp, encoding="utf-8")).get("rows", []):
                hist[r["id"]][day] = {"step": r.get("step", ""), "gates": r.get("gates") or {}, "row": r}
    events = collections.defaultdict(list)
    fp = j("data", "events", "funnel.csv")
    if os.path.exists(fp):
        for e in csv.DictReader(open(fp, encoding="utf-8")):
            if e["stage"] in ("triage_decision", "placed", "loan_check", "qualified") and e["ts"] >= "2026-12-01":
                events[gate_id(e["project_id"])].append((e["ts"], e["stage"], e["outcome"]))
    return {"date": date, "market": market, "added": added, "cand": cand, "leads": leads, "hist": hist, "events": events}


def spec_state(step, cls):
    if step == "Pool":
        return "pool"
    if step == "Needs contact":
        return "needs_contact"
    if step == "Needs HubSpot" and cls != "unrun":
        return "needs_hubspot"
    if step == "held: allocated":
        return "allocated"
    return {"held": "gated:held", "waiting": "gated:waiting", "unrun": "gated:not_run", "ready": "ready"}[cls]


def et_day(ts):
    """An ISO UTC timestamp -> its US Eastern date (the run date convention); a bare date passes through."""
    if not ts:
        return ""
    if len(ts) <= 10:
        return ts
    try:
        t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return ts[:10]
    return (t - dt.timedelta(hours=5)).date().isoformat()   # EST; the audit window has no DST change


def judge_gated(gid, D, date):
    """-> dict for one gate row: state, status, why, and its history."""
    h = D["hist"][gid]
    today = h[date]
    step, G = today["step"], today["gates"]
    cls, det, _ = CV.classify(today["row"])
    state = spec_state(step, cls)
    days = sorted(h)
    since = date
    for d in reversed(days):
        if h[d]["step"] == step:
            since = d
        else:
            break
    runs_here = sum(1 for d in days if d >= since)
    ev = sorted(D["events"].get(gid, []))
    approved = et_day(today["row"].get("approved_at", "")) or next((t for t, s, o in ev if s == "triage_decision" and o == "Approve"), "")
    out = {"gate_id": gid, "origin": today["row"].get("origin", ""), "first_gated": days[0], "step_today": step,
           "state": state, "stopped_at": det if cls in ("held", "waiting", "unrun") else "", "step_since": since,
           "gate_runs_at_step": runs_here, "approved_on": approved,
           "why": ((G.get(det.split(",")[0].strip()) or {}).get("why", "") if det else "")[:200],
           "steps_by_day": " | ".join(f"{d[5:]}:{h[d]['step']}" for d in days)}
    status, why = "in_spec", ""
    if state == "pool":
        bad = [k for k in BEFORE_POOL if (G.get(k) or {}).get("result") not in OK]
        if bad:
            status, why = "illegal", "in the Pool with " + ", ".join(f"{k}={G[k].get('result')}" for k in bad if k in G)
    elif state == "gated:not_run":
        if runs_here >= CV.AMBER_RUNS or since < date:
            status, why = "overdue", f"check not run for {runs_here} gate run(s) since {since} (limit: 2 runs / 24 h, D-091 rule 6)"
    elif state == "needs_hubspot":
        if approved and approved < date:
            status, why = "overdue", f"approved {approved}; HubSpot records not read back by the next morning run (D-035)"
    elif state in ("gated:held", "allocated"):
        status = "terminal"
    elif state in ("gated:waiting", "needs_contact"):
        status, why = "no_owner", ("no time limit on record" if state == "gated:waiting" else "no owner and no time limit on record")
    # a transition the spec does not allow: Pool on an earlier day, then neither Pool, allocated nor held by a failed gate
    left = [d for d in days if h[d]["step"] == "Pool"]
    if left and state not in ("pool", "allocated", "gated:held") and status != "illegal":
        status, why = "illegal", f"left the Pool after {left[-1]} for '{step}' without a failed gate"
    out.update(status=status, status_why=why, owner=SPEC[state][0], limit=SPEC[state][1])
    return out


def trace(D):
    date = D["date"]
    today = {g: h for g, h in D["hist"].items() if date in h}
    by_name, by_proj = collections.defaultdict(list), collections.defaultdict(list)
    for g, h in today.items():
        r = h[date]["row"]
        by_name[(norm(r.get("builder")), norm(r.get("project")))].append(g)
        by_proj[norm(r.get("project"))].append(g)
    rows, used = [], set()
    for m in D["market"]:
        k = (norm(m["builder"]), norm(m["project"]))
        ids = by_name.get(k) or ([] if k[0] else by_proj.get(k[1], []))
        row = dict(m, load_date=m["data_loaded_on"][:10] or D["added"].get(m["market_id"], ""))
        c = D["cand"].get(k)
        row["prioritizer"] = (c["section"] + (": " + c["drop_reason"] if c["drop_reason"] else "")) if c else ""
        if ids:
            first = next((g for g in ids if g not in used), ids[0])   # each gate row is traced once; extras get their own row below
            used.add(first)
            row.update(judge_gated(first, D, date), gate_rows=len(ids))
        elif c and c["section"] == "dropped":
            row.update(state="dropped", status="terminal", status_why=c["drop_reason"])
        elif c and c["section"] == "other project" and m["stage"] in BY_RULE:
            row.update(state="stopped_labeled", status="terminal", status_why=f"other project, stage {m['stage']}: {BY_RULE[m['stage']]}")
        elif k in D["leads"] and D["leads"][k]["stage"] in ("Worked", "Not a fit"):
            L = D["leads"][k]
            row.update(state="stopped_labeled", status="terminal", status_why=f"{L['stage']}: {L['pattern']}")
        else:
            st = "never_gated" if c else "no_row"
            row.update(state=st, status="illegal",
                       status_why=("passed the prioritizer (" + c["section"] + "), no gate row" if c else "no row at any stage") + " (D-048 one path)")
        row.setdefault("owner", SPEC[row["state"]][0]); row.setdefault("limit", SPEC[row["state"]][1])
        rows.append(row)
    for g in today:
        if g not in used:
            r = today[g][date]["row"]
            row = {"market_id": "", "record_type": "(gate row with no Market Data record of its own)", "builder": r.get("builder", ""), "project": r.get("project", "")}
            row.update(judge_gated(g, D, date), gate_rows=1)
            rows.append(row)
    return rows, today


def totals(rows, gate_today, date):
    rec = collections.Counter(r["state"] for r in rows)
    st = collections.Counter(r["status"] for r in rows)
    seen, gate = set(), collections.Counter()
    gate_status = collections.Counter()
    for r in rows:
        g = r.get("gate_id")
        if g and g not in seen:
            seen.add(g); gate[r["state"]] += 1; gate_status[(r["state"], r["status"])] += 1
    passed = gate["pool"] + gate["needs_contact"] + gate["needs_hubspot"]
    T = {"date": date, "records": len(rows), "records_by_state": dict(rec), "records_by_status": dict(st),
         "gate_rows": len(gate_today), "gate_rows_by_state": dict(gate),
         "gate_rows_by_state_status": {f"{a} / {b}": n for (a, b), n in sorted(gate_status.items())},
         "gated_records": sum(1 for r in rows if r.get("gate_id")), "gate_rows_traced": len(seen),
         "job1": {"checks_not_run": gate["gated:not_run"], "passed_every_gate": passed, "in_pool": gate["pool"],
                  "pool_share": round(gate["pool"] / passed, 3) if passed else None}}
    return T


def render(T):
    g, r = T["gate_rows_by_state"], T["records_by_state"]
    G = lambda k: g.get(k, 0)
    R = lambda k: r.get(k, 0)
    gated_rec = T["gated_records"]
    lines = [f"# Process audit trace, {T['date']}", "",
             "Generated by `scripts/process_audit.py` (read-only). Spec: `research/bpp-agent/process-spec.md`.", "",
             "## Leads (gate rows): in = Pool + held + waiting + not run (+ the states between)", "",
             f"{T['gate_rows']} in = {G('pool')} Pool + {G('needs_hubspot')} needs HubSpot + {G('needs_contact')} needs contact + "
             f"{G('ready')} ready for approval + {G('gated:held')} held + {G('allocated')} held as allocated before + "
             f"{G('gated:waiting')} waiting + {G('gated:not_run')} not run "
             f"= {G('pool') + G('needs_hubspot') + G('needs_contact') + G('ready') + G('gated:held') + G('allocated') + G('gated:waiting') + G('gated:not_run')}"
             + ("" if T["gate_rows"] == T["gate_rows_traced"] else f" (traced {T['gate_rows_traced']}: MISMATCH)"), "",
             "## Raw records (Market Data): every record in exactly one state", "",
             f"{T['records']} records = {R('dropped')} dropped with a label + {R('stopped_labeled')} stopped before the gates with a label + "
             f"{R('never_gated')} passed the prioritizer, never gated + {R('no_row')} no row at any stage + {gated_rec} reached a gate row "
             f"= {R('dropped') + R('stopped_labeled') + R('never_gated') + R('no_row') + gated_rec}",
             f"({gated_rec} gated records map onto {T['gate_rows_traced']} gate rows: {gated_rec - T['gate_rows_traced']} records share a gate row "
             "with another record of the same builder and project)", "",
             "## Against the spec", "", "| State / status (gate rows) | Leads |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in T["gate_rows_by_state_status"].items()]
    lines += ["", "| Status (all records) | Records |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(T["records_by_status"].items())]
    J = T["job1"]
    lines += ["", "## Job 1 today", "",
              f"- Checks not run: **{J['checks_not_run']}** (target 0)",
              f"- Passed every gate and in the Pool: **{J['in_pool']} of {J['passed_every_gate']}**"
              + (f" ({round(100 * J['pool_share'])}%)" if J["pool_share"] is not None else "") + " (target 100%; ready-for-approval not counted)",
              "- Hand fixes: counted in Part 2", ""]
    return "\n".join(lines)


def self_test():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "data/market-data")); os.makedirs(os.path.join(d, "data/events"))
        for day in ("2026-12-20", "2026-12-21"):
            os.makedirs(os.path.join(d, "runs", day))
        M = [("m1", "A Homes", "Oak"), ("m2", "B Homes", "Elm"), ("m3", "C Homes", "Ash"), ("m4", "D Homes", "Fir"),
             ("m5", "E Homes", "Yew"), ("m6", "F Homes", "Bay"), ("m7", "G Homes", "Box"), ("m8", "H Homes", "Elm"), ("m9", "I Homes", "Gum")]
        with open(os.path.join(d, "data/market-data/market.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=KEEP); w.writeheader()
            for mid, b, p in M:
                w.writerow({"market_id": mid, "builder": b, "project": p})
        open(os.path.join(d, "data/market-data/changes.csv"), "w").write("recorded_at,date,market_id,field,old,new,by,cause\n")
        with open(os.path.join(d, "runs/2026-12-21/candidates.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["builder", "project", "section", "drop_reason"]); w.writeheader()
            w.writerow({"builder": "B Homes", "project": "Elm", "section": "dropped", "drop_reason": "outside_lot_band"})
            w.writerow({"builder": "C Homes", "project": "Ash", "section": "other project"})
        json.dump({"leads": [{"builder": "I Homes", "project": "Gum", "stage": "Worked", "pattern": "HubSpot Engaged"}]},
                  open(os.path.join(d, "runs/2026-12-21/leads.json"), "w"))
        P = lambda **g: {k: {"result": g.get(k, "pass"), "why": ""} for k in BEFORE_POOL}
        rows20 = [{"id": "g5", "builder": "E Homes", "project": "Yew", "step": "Pool", "gates": P()},
                  {"id": "g6", "builder": "F Homes", "project": "Bay", "step": "Needs HubSpot",
                   "gates": P(hubspot="held"), "approved_at": "2026-12-20T02:00:00Z"},
                  {"id": "g7", "builder": "G Homes", "project": "Box", "step": "held: not_financed",
                   "gates": {"not_financed": {"result": "held", "why": "loan screen not run (held until screened)"}}}]
        rows21 = [{"id": "g1", "builder": "A Homes", "project": "Oak", "step": "Pool", "gates": P(theirs="held")},
                  {"id": "g4", "builder": "D Homes", "project": "Fir", "step": "Pool", "gates": P()},
                  {"id": "g5", "builder": "E Homes", "project": "Yew", "step": "Needs contact", "gates": P()},
                  dict(rows20[1]), dict(rows20[2])]
        json.dump({"rows": rows20}, open(os.path.join(d, "runs/2026-12-20/gates.json"), "w"))
        json.dump({"rows": rows21}, open(os.path.join(d, "runs/2026-12-21/gates.json"), "w"))
        open(os.path.join(d, "data/events/funnel.csv"), "w").write("ts,builder_id,project_id,stage,outcome\n")
        D = load("2026-12-21", d)
        rows, today = trace(D)
        S = {r["market_id"]: (r["state"], r["status"]) for r in rows}
        cases = [("a UTC approval after midnight is the Eastern day before", et_day("2026-12-22T02:33:34Z") == "2026-12-21"),
                 ("a Pool lead with a held gate is illegal", S["m1"] == ("pool", "illegal")),
                 ("a dropped record is terminal", S["m2"] == ("dropped", "terminal")),
                 ("passed the prioritizer, no gate row: illegal", S["m3"] == ("never_gated", "illegal")),
                 ("a clean Pool lead is in spec", S["m4"] == ("pool", "in_spec")),
                 ("leaving the Pool without a failed gate is illegal", S["m5"] == ("needs_contact", "illegal")),
                 ("needs HubSpot past the next morning is overdue", S["m6"] == ("needs_hubspot", "overdue")),
                 ("a check not run for 2 runs is overdue", S["m7"] == ("gated:not_run", "overdue")),
                 ("a record in no file is illegal", S["m8"] == ("no_row", "illegal")),
                 ("a worked builder's lead is stopped with a label", S["m9"] == ("stopped_labeled", "terminal"))]
        T = totals(rows, today, "2026-12-21")
        txt = render(T)
        cases += [("the gate-row sum reconciles", "5 in = " in txt and "MISMATCH" not in txt),
                  ("the record sum reconciles", f"{len(M)} records = " in txt and txt.split(f"{len(M)} records = ")[1].split("\n")[0].endswith(f"= {len(M)}")),
                  ("job 1 pool share", T["job1"]["in_pool"] == 2 and T["job1"]["passed_every_gate"] == 4)]
        C = {"hand_fix_paths": ["runs/", "data/publish-ledger.csv"], "hand_fix_exclude": ["decisions-in-force.json", "/dryruns/"],
             "run_commit_patterns": [r"^Data refresh", r"^Merge", r"^Release \d"]}
        cases += [("a ledger record by hand is a hand fix", is_hand_fix("Publish ledger: record live", ["data/publish-ledger.csv"], C)),
                  ("a scheduled refresh is not", not is_hand_fix("Data refresh: full HubSpot refresh", ["runs/2026-12-22/a.csv"], C)),
                  ("a decision render is not", not is_hand_fix("D-105: ...", ["runs/2026-12-22/decisions-in-force.json", "data/decisions.csv"], C)),
                  ("a dry run is not", not is_hand_fix("Alert ladder", ["runs/2026-12-22/dryruns/x/input.csv"], C)),
                  ("the release run's own commit is not", not is_hand_fix("Release 9:45pm ET: 8 to Allocation", ["runs/2026-12-22/a.csv"], C)),
                  ("a thread's 'Release re-checks' commit is", is_hand_fix("Release re-checks a loan result", ["data/verify/facts.csv", "runs/x/y.csv"], C))]
        MR = metrics_rows({"computed_at": "t", "checks_not_run": 2, "pool_share": 0.38, "gate_rows_by_state": {"pool": 9}}, "2026-12-23", "abc")
        cases += [("daily metrics: one row per metric, stamped with the rules", any(r["metric"] == "leads_pool" and r["value"] == 9 for r in MR) and all(r["rules"] == "abc" for r in MR))]
        ok = True
        for name, good in cases:
            print(("PASS " if good else "FAIL ") + name)
            ok &= bool(good)
        print("process_audit self-test " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1


def job1_cfg(root=ROOT):
    R = json.load(open(os.path.join(root, "rules", "prioritization.json"), encoding="utf-8"))
    return (R.get("fixes") or {}).get("job1_scores") or {}, {k: bool(v.get("on")) for k, v in (R.get("fixes") or {}).items()}


def is_hand_fix(subject, paths, cfg):
    """Pure. A commit is a hand fix when it writes run data and no scheduled run made it."""
    if any(re.match(p, subject) for p in cfg.get("run_commit_patterns", [])):
        return False
    hit = [p for p in paths if any(p.startswith(h) for h in cfg.get("hand_fix_paths", []))
           and not any(x in p for x in cfg.get("hand_fix_exclude", []))]
    return bool(hit)


def hand_fixes(date, cfg, root=ROOT):
    """Commits on the checked-out branch during the US Eastern day <date> that are hand fixes: [{commit, subject, files}]."""
    import subprocess
    d = dt.date.fromisoformat(date)
    since, until = f"{d.isoformat()}T05:00:00Z", f"{(d + dt.timedelta(days=1)).isoformat()}T05:00:00Z"
    out = subprocess.run(["git", "log", "--no-merges", f"--since={since}", f"--until={until}", "--name-only", "--format=@@%h|%s"],
                         cwd=root, capture_output=True, text=True).stdout
    res, cur = [], None
    for line in out.splitlines():
        if line.startswith("@@"):
            h, _, subj = line[2:].partition("|")
            cur = {"commit": h, "subject": subj, "files": []}
            res.append(cur)
        elif line.strip() and cur is not None:
            cur["files"].append(line.strip())
    return [dict(c, files=c["files"][:5]) for c in res if is_hand_fix(c["subject"], c["files"], cfg)]


def score(date, root=ROOT):
    """The Job 1 scores for one run date, from the trace and git. -> dict (written to runs/<date>/job1-score.json)."""
    cfg, switches = job1_cfg(root)
    D = load(date, root)
    rows, today = trace(D)
    T = totals(rows, today, date)
    J = T["job1"]
    G = T["gate_rows_by_state_status"]
    past24 = G.get("needs_hubspot / overdue", 0)
    hf = hand_fixes(date, cfg, root)
    out = {"date": date, "computed_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "checks_not_run": J["checks_not_run"], "passed_every_gate": J["passed_every_gate"], "in_pool": J["in_pool"],
           "pool_share": J["pool_share"], "approved_past_24h_no_reason": past24, "hand_fixes": len(hf), "hand_fix_commits": hf,
           "never_gated": T["records_by_state"].get("never_gated", 0), "gate_rows_by_state": T["gate_rows_by_state"],
           "switches": switches, "targets": cfg.get("targets", {})}
    share = f"{round(100 * J['pool_share'])}%" if J["pool_share"] is not None else "n/a"
    out["line"] = (f"JOB 1 {date}: checks not run {J['checks_not_run']} (target 0) · in the Pool {J['in_pool']} of {J['passed_every_gate']} "
                   f"passed ({share}; target 100%) · hand fixes {len(hf)} (target 0) · approved past 24 h {past24}"
                   + ("" if all(switches.values()) else " · switched off: " + ", ".join(k for k, v in switches.items() if not v)))
    return out


METRIC_COLS = ["date", "metric", "value", "rules", "computed_at"]


def metrics_rows(S, date, rules):
    """Pure. One row per metric for the day, as computed that day (Ryan, 2026-12-23: "keep in mind that the GTM Strategist
    may need certain histories of metrics")."""
    keys = ("checks_not_run", "passed_every_gate", "in_pool", "pool_share", "hand_fixes", "approved_past_24h_no_reason", "never_gated")
    out = [{"date": date, "metric": k, "value": "" if S.get(k) is None else S[k], "rules": rules, "computed_at": S["computed_at"]} for k in keys]
    out += [{"date": date, "metric": f"leads_{k}", "value": v, "rules": rules, "computed_at": S["computed_at"]}
            for k, v in sorted((S.get("gate_rows_by_state") or {}).items())]
    return out


def record_metrics(S, date, root=ROOT):
    """data/metrics/daily.csv: earlier days are never touched; a re-run the same day replaces only that day's rows."""
    import hashlib
    p = os.path.join(root, "data", "metrics", "daily.csv")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rules = hashlib.sha256(open(os.path.join(root, "rules", "prioritization.json"), "rb").read()).hexdigest()[:12]
    old = [r for r in csv.DictReader(open(p, encoding="utf-8"))] if os.path.exists(p) else []
    keep = [r for r in old if r["date"] != date]
    new = metrics_rows(S, date, rules)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, METRIC_COLS, lineterminator="\n"); w.writeheader(); w.writerows(keep + new)
    return len(new)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--out", default=os.path.join(ROOT, "research", "bpp-agent"))
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--score", action="store_true", help="the daily Job 1 scores -> runs/<date>/job1-score.json")
    ap.add_argument("--baseline", action="store_true", help="with --score: also save research/bpp-agent/job1-baseline-<date>.json")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if not a.date:
        ap.error("--date")
    if a.score:
        cfg, _ = job1_cfg()
        if not cfg.get("on"):
            print("JOB 1: scores switched off (rules fixes.job1_scores.on)")
            return 0
        S = score(a.date)
        json.dump(S, open(os.path.join(ROOT, "runs", a.date, "job1-score.json"), "w", encoding="utf-8"), indent=1)
        import master_leads as ML
        if ML.foundation_on():
            n = record_metrics(S, a.date)
            print(f"  daily metrics: {n} values stored for {a.date} -> data/metrics/daily.csv")
        if a.baseline:
            json.dump(S, open(os.path.join(a.out, f"job1-baseline-{a.date}.json"), "w", encoding="utf-8"), indent=1)
        print(S["line"])
        for c in S["hand_fix_commits"]:
            print(f"  hand fix: {c['commit']} {c['subject'][:90]}")
        return 0
    D = load(a.date)
    rows, today = trace(D)
    cols = ["state", "status", "status_why", "market_id", "record_type", "source_tab", "metro", "county", "builder", "project",
            "site_code", "lots", "stage", "load_date", "prioritizer", "gate_id", "gate_rows", "origin", "first_gated", "step_today",
            "stopped_at", "why", "step_since", "gate_runs_at_step", "approved_on", "owner", "limit", "steps_by_day"]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"trace-{a.date}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["status"], r["state"], r.get("builder", ""), r.get("project", ""))))
    T = totals(rows, today, a.date)
    json.dump(T, open(os.path.join(a.out, f"trace-{a.date}-totals.json"), "w"), indent=1)
    md = render(T)
    open(os.path.join(a.out, f"trace-{a.date}-totals.md"), "w").write(md + "\n")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
