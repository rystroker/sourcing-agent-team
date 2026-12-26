#!/usr/bin/env python3 -I
"""The GTM Strategist Dashboard's daily board file (Ryan, 2026-12-02: "OK, build steps 1 to 4").

Reads only files the morning run already wrote and writes one JSON the dashboard page loads:

    runs/<date>/strategist-board.json

  decisions  the Strategist's decisions for Ryan, in order (priorities.md, "Decisions, in order")
  summary    one row: builders in a call window, Rough slots filled / allowed, Loop steps overdue
  flow       the count at each step from Keenan's sheet to a reply (HubSpot steps are live on the page)
  builders   one row per builder in a call window or in a Rough (call-list.csv + rough-state.json)
  plays      the six Loop steps of every Rough builder (rough-state.json)
  projects   each listed builder's qualifying projects (call-list.csv `projects`)
  fixes      what is broken, by owner: Ron's list (ron-hubspot.md) plus runs/<date>/fix-list.csv
  rules      the rules in force the page shows, folded

Every number is read from a file; nothing is estimated. Stdlib only.

    python3 -I scripts/strategist_board.py --date 2026-12-02
    python3 -I scripts/strategist_board.py --date 2026-12-02 --check   # counts agree with rough-state and the Call List
"""
import argparse, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTAL = "20687613"



def _rough(date):
    """The day's Rough view, through facts.py (systems plan step 6)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import facts as _RF
    st = _RF.rough_state(date)
    if st is None:
        raise SystemExit(f"no Rough view for {date} (runs/{date}/rough-state.json)")
    return st

def rd(p):
    if not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tsv_companies(p):
    """Company ids in a Scoreboard raw pull (last column), skipping comment lines."""
    out = []
    if not os.path.exists(p):
        return out
    with open(p, encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]
    for l in lines[1:]:
        out.append(l.split("\t")[-1].strip())
    return out


def decisions(text):
    m = re.search(r"Decisions, in order[^\n]*\n((?:\d+\..*\n?)+)", text)
    rows = []
    if not m:
        return rows
    for i, line in enumerate(re.findall(r"^\d+\.\s*(.+)$", m.group(1), re.M), 1):
        t = re.match(r"\*\*(.+?)\*\*\s*(.*)", line)
        title, rest = (t.group(1), t.group(2)) if t else (line, "")
        def part(label, nxt):
            mm = re.search(label + r"\s*:?\s*(.*?)(?=" + nxt + r"|$)", rest)
            return mm.group(1).strip().rstrip(".") + "." if mm and mm.group(1).strip() else ""
        rec = re.search(r"(Recommend[^.]*\.)", rest)
        ctx = rest[:rec.start()].strip() if rec else ""
        rows.append({
            "n": i, "title": (title.strip().rstrip(".") + (" " + ctx.rstrip(".") if ctx and not ctx.startswith("Evidence") else "")).strip(),
            "recommend": rec.group(1).strip() if rec else "",
            "evidence": part("Evidence", r"Changes my mind"),
            "changes_my_mind": part("Changes my mind", r"\Z"),
            "text": rest.strip(),
        })
    return rows


def ron_rows(text):
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.match(r"^\d+", cells[0]):
            rows.append({"owner": "Ron Kolias", "item": cells[1], "what": cells[2], "why": cells[3],
                         "urgent": "urgent" in cells[0], "source": "ron-hubspot.md line " + re.match(r"\d+", cells[0]).group(0)})
    return rows


def parse_projects(builder, s):
    out = []
    for seg in [x.strip() for x in (s or "").split(" | ") if x.strip()]:
        bits = [b.strip() for b in seg.split(" · ")]
        lots = next((b for b in bits if re.search(r"\blots?\b", b)), "")
        age = next((b for b in bits if re.fullmatch(r"\d+d", b)), "")
        out.append({"builder": builder, "project": bits[0], "filing": bits[1] if len(bits) > 1 else "",
                    "stage": bits[2] if len(bits) > 2 else "", "days_since_filed": int(age[:-1]) if age else None,
                    "lots": int(re.search(r"\d+", lots).group(0)) if lots else None, "lead": "(lead)" in seg,
                    "detail": seg})
    return out


def build(date):
    run = os.path.join(ROOT, "runs", date)
    cl = rd(os.path.join(run, "call-list.csv"))
    rs = _rough(date)
    pri = open(os.path.join(run, "priorities.md"), encoding="utf-8").read() if os.path.exists(os.path.join(run, "priorities.md")) else ""
    ron = open(os.path.join(run, "ron-hubspot.md"), encoding="utf-8").read() if os.path.exists(os.path.join(run, "ron-hubspot.md")) else ""
    snaps = sorted(d for d in os.listdir(os.path.join(ROOT, "data")) if d.startswith("sheet-") and os.path.exists(os.path.join(ROOT, "data", d, "builders.csv"))) if os.path.isdir(os.path.join(ROOT, "data")) else []   # skip partial pulls
    sheet_builders = len(rd(os.path.join(ROOT, "data", snaps[-1], "builders.csv"))) if snaps else None
    raw = os.path.join(run, "scoreboard-raw")
    replied = set(tsv_companies(os.path.join(raw, "ARM-R.tsv"))) | set(tsv_companies(os.path.join(raw, "ARM-M.tsv")))
    by_name = {r["builder"]: r for r in cl}

    slots = {}
    for rep in rs["reps"].values():
        for s in rep["slots"]:
            if s.get("status") == "filled" and s.get("builder"):
                slots[s["builder"]] = (rep, s)

    names = [r["builder"] for r in cl if r.get("call_window") == "in window"]
    names += [n for n in slots if n not in names]
    builders, plays, projects = [], [], []
    for n in names:
        c = by_name.get(n, {})
        rep, s = slots.get(n, (None, None))
        cid = (s or {}).get("company_id") or c.get("hubspot_company_id") or ""
        over = [p for p in (s or {}).get("plays", []) if p.get("status") == "overdue"]
        nxt = next((p for p in (s or {}).get("plays", []) if not p.get("done") and p.get("status") not in ("control", "off")), None)
        touched = bool(s and (s.get("touches") or 0) > 0)
        rep_l = bool(cid and cid in replied)
        stage = "Replied" if rep_l else "Touched" if touched else "In a Rough" if s else "In a call window, not placed"
        builders.append({
            "builder": n, "rank": int(c["rank"]) if c.get("rank", "").isdigit() else None,
            "rep": rep["name"] if rep else "", "slot": s.get("slot") if s else None,
            "arm": (s.get("arm") or "").capitalize() if s else "",
            "flow_stage": stage, "in_window": c.get("call_window") == "in window", "call_window": c.get("call_window") or "not on today's Call List",
            "metro": (s or {}).get("metro") or c.get("market", ""),
            "lead_project": (s or {}).get("project") or c.get("project", ""),
            "filing": (s or {}).get("type") or c.get("type", ""),
            "filed": (s or {}).get("filed") or c.get("entered_stage_on", ""),
            "lots": int(re.search(r"\d+", str((s or {}).get("lots") or c.get("lots") or "")).group(0)) if re.search(r"\d+", str((s or {}).get("lots") or c.get("lots") or "")) else None,
            "loop_day": s.get("day") if s else None, "touches": s.get("touches") if s else None,
            "calls": s.get("calls") if s else None, "emails": s.get("emails") if s else None,
            "steps_done": s.get("steps_done") if s else None,
            "next_step": nxt["label"].split(": ", 1)[-1] if nxt else "", "next_due": nxt["due"] if nxt else "",
            "overdue_steps": len(over), "days_late": max([p.get("days_late") or 0 for p in over], default=0),
            "last_touch": (s or {}).get("last_touch") or "",
            "replied": rep_l,
            "loop_status": ("Not in a Rough" if not s else
                            ("Control: no touch yet" if not s.get("touches") else "Control: touched") if (s.get("arm") or "") == "control" else
                            ("%d day%s late" % (max([p.get("days_late") or 0 for p in over]), "" if max([p.get("days_late") or 0 for p in over]) == 1 else "s")) if over else "On time"),
            "no_touch_yet": bool(s) and not s.get("touches"),
            "lifecycle": c.get("HubSpot stage", "") or "not on today's Call List",
            "owner": c.get("owner", ""),
            "loan_screen": c.get("loan_screened", ""),
            "flags": (s or {}).get("flag") or c.get("flag", ""),
            "why": c.get("why it ranks here", "") or (s or {}).get("why", ""),
            "company_id": cid,
            "hubspot_url": "https://app.hubspot.com/contacts/%s/record/0-2/%s" % (PORTAL, cid) if cid else "",
        })
        for p in (s or {}).get("plays", []):
            plays.append({"builder": n, "step": p["step"], "label": p["label"], "kind": p["kind"], "due": p["due"],
                          "done": p.get("done") or "", "status": p.get("status", ""), "days_late": p.get("days_late") or 0})
        projects += parse_projects(n, c.get("projects", ""))

    allowed = sum(r.get("allowed") or __import__("facts").rough_size() for r in rs["reps"].values())
    summary = [{
        "in_window": sum(1 for r in cl if r.get("call_window") == "in window"),
        "rough_filled": len(slots), "rough_allowed": allowed,
        "overdue_steps": sum(b["overdue_steps"] for b in builders),
        "builders_overdue": sum(1 for b in builders if b["overdue_steps"]),
    }]
    flow = [
        {"n": 1, "step": "Builders on record", "count": sheet_builders, "source": "Lead data, snapshot " + (snaps[-1][6:] if snaps else "not on record"), "filter": ""},
        {"n": 2, "step": "On the Call List (a qualifying project)", "count": len(cl), "source": "call-list.csv", "filter": ""},
        {"n": 3, "step": "Project in its call window", "count": summary[0]["in_window"], "source": "call-list.csv", "filter": "window"},
        {"n": 4, "step": "In a Rough (%d of them in a call window)" % sum(1 for b in builders if b["rep"] and b["in_window"]), "count": len(slots), "source": "rough-state.json", "filter": "rough"},
        {"n": 5, "step": "Touched since assigned", "count": sum(1 for b in builders if b["touches"]), "source": "HubSpot at the morning run (rough-state.json)", "filter": "touched"},
        {"n": 6, "step": "Replied since assigned", "count": sum(1 for b in builders if b["replied"]), "source": "HubSpot at the morning run (Scoreboard ARM-R, ARM-M)", "filter": "replied"},
    ]
    fixes = ron_rows(ron) + [dict(r, urgent=str(r.get("urgent", "")).lower() in ("yes", "true", "1"))
                             for r in rd(os.path.join(run, "fix-list.csv"))]
    rules = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    rule_rows = [
        {"rule": "Buy box", "value": "5 lots or more, no upper limit; the Projects & land list holds 10 to 75 only", "since": "2026-11-30"},
        {"rule": "Who gets called", "value": "Only builders with a project in its call window; warm only orders them", "since": "2026-11-30"},
        {"rule": "The Rough", "value": "15 builders per rep, rolling refill each morning; does not grow", "since": "2026-12-01"},
        {"rule": "The Loop", "value": "7 touches in 10 business days from the first attempt, 3 calls (days 1, 5, 8)", "since": "2026-12-08"},
        {"rule": "Target", "value": "10 Project submissions a month per rep (open: or pull-through on a finite list)", "since": "2026-11-28"},
        {"rule": "Loan screen", "value": "Only for a project in its call window; drops a row only when construction loans cover 75%+ of its lots", "since": "2026-12-01"},
        {"rule": "Recency window", "value": "24 months", "since": "2026-11-27"},
        {"rule": "Rules version", "value": "rules/prioritization.json " + str(rules.get("version")), "since": ""},
    ]
    return {
        "meta": {"date": date, "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "sheet_snapshot": snaps[-1][6:] if snaps else None, "script": "scripts/strategist_board.py"},
        "decisions": decisions(pri), "summary": summary, "flow": flow, "builders": builders,
        "plays": plays, "projects": projects, "fixes": fixes, "rules": rule_rows,
    }


def check(b, date):
    """The board must agree with its homes: rough-state.json for who is in a Rough, the Call List for the window."""
    run = os.path.join(ROOT, "runs", date)
    rs = _rough(date)
    cl = rd(os.path.join(run, "call-list.csv"))
    errs = []
    filled = {s["builder"] for r in rs["reps"].values() for s in r["slots"] if s.get("status") == "filled"}
    on_board = {x["builder"] for x in b["builders"] if x["rep"]}
    if filled != on_board:
        errs.append("Rough on the board differs from rough-state.json: %s" % sorted(filled ^ on_board))
    win = {r["builder"] for r in cl if r.get("call_window") == "in window"}
    if win != {x["builder"] for x in b["builders"] if x["in_window"]}:
        errs.append("call-window builders differ from call-list.csv")
    if b["summary"][0]["in_window"] != len(win):
        errs.append("summary in_window %s != call-list %s" % (b["summary"][0]["in_window"], len(win)))
    if not b["decisions"]:
        errs.append("no decisions parsed from priorities.md")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    b = build(a.date)
    out = os.path.join(ROOT, "runs", a.date, "strategist-board.json")
    with open(out, "w", encoding="utf-8") as f:
        import facts as F   # _rough() put scripts/ on the path; stored why lines read in the words in force
        json.dump(F.plain_tree(b), f, indent=1, ensure_ascii=False)
    errs = check(b, a.date)
    print("wrote %s: %d decisions, %d builders, %d plays, %d projects, %d fixes" % (
        os.path.relpath(out, ROOT), len(b["decisions"]), len(b["builders"]), len(b["plays"]), len(b["projects"]), len(b["fixes"])))
    for e in errs:
        print("CHECK FAIL:", e)
    if a.check and errs:
        sys.exit(1)


if __name__ == "__main__":
    main()
