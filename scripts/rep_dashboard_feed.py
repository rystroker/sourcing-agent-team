#!/usr/bin/env python3 -I
"""Per-rep dashboard feed files, deterministic, no model. Stdlib only.

Usage:  python3 -I scripts/rep_dashboard_feed.py --date 2026-11-30
Reads:  runs/<date>/rough-state.json (scripts/rough.py), runs/<date>/comparables/comparables.csv (optional),
        research/warm/warm-ranked.csv (optional, the Corral placeholder)
Writes: runs/<date>/rep-dashboard/<rep>/{today,hand,comparables,corral}.json and rep-dashboard/manifest.json
        (shapes: runs/2026-11-28/rep-dashboard/README.md; collection = file name, doc id = rep tag)
If the state is not approved (no rough-approved.json), writes NOTHING and says so: no dashboard data without an
approved allocation. Pushing to the artifact databases is the Strategist's last step (/daily), never this script.
"""
import argparse, csv, json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough as R
import callbacks as cbk


def filing_text(r):
    return ("plat recorded " if r.get("type") == "plat recorded" else "plan filed ") + str(r.get("filed")) + f" ({r.get('days')} days ago)"


def next_label(s):
    for p in s["plays"]:
        if not p["done"] and p.get("live", True):
            return f"Day {p['day']} {p['kind']}"
    return None


def hand_row(s, today):
    d = R.days_since(s["filed"], today)
    row = {"slot": s["slot"], "builder": s["builder"], "project": s["project"], "metro": s["metro"], "type": s["type"],
           "filed": s["filed"], "days": d, "lots": s["lots"], "arm": s["arm"], "day": s["day"] or None,
           "lastTouch": s["last_touch"], "outcome": "", "key": s["key"], "flag": s["flag"]}
    bits = [filing_text({"type": s["type"], "filed": s["filed"], "days": d})] if s["type"] and s["filed"] else []
    if s["lots"]:
        bits.append(f"{s['lots']} lots")
    if s.get("noLoan"):
        bits.append("no construction loan on record")
    row["why"] = ", ".join(bits)     # facts only: filing, lots, and the loan line only when the screen says no construction loan
    if s.get("noLoan"):
        row["noLoan"] = True            # only when the loan screen ran and found no construction loan
    if s["arm"] == "loop":
        sm = s.get("loop_summary") or {}          # scripts/loop.py's summary: live steps only (Ryan, 2026-12-10)
        k, n, over = s["steps_done"], sm.get("live_steps") or len(s["plays"]), sm.get("overdue") or 0
        nxt = next_label(s)
        row["step"] = ("Not started. Next: " + nxt) if k == 0 else (f"Step {k} of {n} done" + (f"; next: {nxt}" if nxt else "; loop complete"))
        row["status"] = f"behind: {over} overdue" if over else ("loop complete" if sm.get("finished") else "on track")
    else:
        row["step"] = f"Control: {s['touches']} of {(s.get('loop_summary') or {}).get('live_steps') or 7} touches logged"
        row["status"] = "control"
    return row


def play_item(s, p, today):
    f = filing_text({"type": s["type"], "filed": s["filed"], "days": R.days_since(s["filed"], today)})
    step = p["label"] + (f", {p['days_late']} business day{'s' if p['days_late'] != 1 else ''} late" if p["status"] == "overdue" else "")
    return {"kind": p["kind"], "builder": s["builder"], "project": s["project"], "filing": f, "step": step}


def comparables_doc(path, builders):
    rows = {}
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        b = r["builder"]
        sent = (r.get("email_sentence") or "").strip()
        if b not in builders or r.get("section") != "ranked" or not sent or sent.lower().startswith("no real match"):
            continue
        rows.setdefault((b, r["project"]), []).append({"sentence": sent, "source": r.get("source", ""), "flags": r.get("flags", "")})
    return {"sample": False, "rows": [{"builder": b, "project": p, "items": it} for (b, p), it in rows.items()]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--state", default=None)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--comparables", default=None)
    ap.add_argument("--warm", default=os.path.join(ROOT, "research", "warm", "warm-ranked.csv"))
    a = ap.parse_args()
    today = date.fromisoformat(a.date)
    run = a.run_dir or os.path.join(ROOT, "runs", a.date)
    # the day's Rough view, through facts.py (systems plan step 6); --state names a file for dry runs
    st = (json.load(open(a.state, encoding="utf-8")) if os.path.exists(a.state) else None) if a.state else R.F.rough_state(a.date)
    if not st or not st.get("approved"):
        print(R.NOT_APPROVED + ": no rep dashboard feed written")
        return 0
    out = a.out_dir or os.path.join(run, "rep-dashboard")
    comp = a.comparables or os.path.join(run, "comparables", "comparables.csv")
    manifest, skipped = [], []
    for tag, rep in st["reps"].items():
        d = os.path.join(out, tag)
        os.makedirs(d, exist_ok=True)
        filled = [s for s in rep["slots"] if s["status"] == "filled"]
        # hand
        hand = {"sample": False, "date": a.date, "allowed": rep["allowed"], "used": len(filled),
                "rows": [hand_row(s, today) for s in filled]}
        # today
        due, over = [], []
        for s in filled:
            if s["arm"] != "loop":
                continue
            for p in s["plays"]:
                if p["status"] == "due":
                    due.append(play_item(s, p, today))
                elif p["status"] == "overdue":
                    over.append(play_item(s, p, today))
        known = {s["company_id"]: s for s in filled + rep["exited"] if s.get("company_id")}
        cbs = []
        if rep.get("callbacks") is not None:
            rows = [dict(c, callback_date=date.fromisoformat(c["callback_date"])) for c in rep["callbacks"]]
            for c in cbk.classify(rows, today, holidays=R.HOLIDAYS):
                s = known.get(c["company_id"], {})
                due_txt = "today" if c["status"] == "due today" else (f"overdue ({c['days_overdue']} days)" if c["status"] == "overdue" else c["callback_date"].isoformat())
                cbs.append({"builder": c["builder"], "project": s.get("project", ""), "note": c["outcome"] or "callback date set in HubSpot", "due": due_txt})
        today_doc = {"sample": False, "date": a.date, "due": due, "overdue": over, "callbacks": cbs,
                     "callbacks_status": "ok" if rep.get("callbacks") is not None else "not on record"}
        docs = {"today": today_doc, "hand": hand}
        # comparables
        if os.path.exists(comp):
            docs["comparables"] = comparables_doc(comp, {s["builder"] for s in filled})
        else:
            skipped.append(f"{tag}: comparables (no comparables.csv for {a.date})")
        # corral placeholder
        if os.path.exists(a.warm):
            rows = []
            for r in csv.DictReader(open(a.warm, newline="", encoding="utf-8")):
                if r.get("current_owner") == rep["name"] and r.get("lead_project"):
                    rows.append({"builder": r["builder"], "project": r["lead_project"], "lifecycle": r.get("lifecycle", ""),
                                 "lastReplyOrMeeting": r.get("last_reply_or_meeting", ""), "why": r.get("why_worth_a_call", "")})
            docs["corral"] = {"sample": False, "placeholder": True, "rows": rows}
        else:
            skipped.append(f"{tag}: corral (no research/warm/warm-ranked.csv)")
        for coll, doc in docs.items():
            p = os.path.join(d, coll + ".json")
            json.dump(doc, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
            manifest.append({"rep": tag, "file": os.path.relpath(p, ROOT) if p.startswith(ROOT) else p, "collection": coll, "doc_id": tag})
    json.dump({"date": a.date, "files": manifest, "skipped": skipped}, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    print(f"{len(manifest)} feed files written to {out}" + (f"; skipped: {skipped}" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
