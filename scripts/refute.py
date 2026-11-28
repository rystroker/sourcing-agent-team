#!/usr/bin/env python3 -I
"""Refutation check for dashboard suggestions. Each research subagent's finding on a suggestion
goes to Jev as `refute`; code applies the vote rule from rules/decisions.json (default: two of
three findings refuted at the gate holds the suggestion). An empty finding is "unchecked",
never a refutation, so a dashboard is never emptied by researchers who found nothing.

    python3 -I scripts/refute.py --date 2026-11-27 --findings runs/2026-11-27/refute-findings.jsonl

Input, one line per finding:
{"suggestion_id": "S1", "suggestion": "Move to a 4-in-10 cadence ...",
 "finding": {"source": "Study name / vendor", "url": "https://...", "claim": "what it says", "number": "the figure, if any"},
 "researcher": "haiku-1"}

Output: runs/<date>/refutations.csv (one row per suggestion) and a table on stdout with the
"refuted" column for the dashboard (for example "2 of 3", "unchecked", "0 of 2").
status: held | supported | mixed | unchecked; in shadow mode the status is prefixed
"shadow:" and the Strategist keeps the row either way, showing the count.
"""
import argparse, csv, datetime as dt, json, os, sys
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import jev_decide  # noqa: E402

COLS = ["suggestion_id", "suggestion", "findings", "checked", "unchecked", "refuted_votes", "supported_votes",
        "votes_needed", "status", "dashboard_refuted", "mode", "detail"]


def is_empty(f):
    claim = (f or {}).get("claim", "") or ""
    return len(claim.strip()) < 20 and not (f or {}).get("number")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--findings", required=True)
    ap.add_argument("--agent", default="gtm-strategist")
    a = ap.parse_args()
    rule = jev_decide.rule_for("refute")
    need, of, thr, mode = int(rule.get("votes_needed", 2)), int(rule.get("votes_of", 3)), rule["threshold"], rule["mode"]
    lines = [json.loads(l) for l in open(a.findings, encoding="utf-8") if l.strip()]
    per = defaultdict(list); text = {}
    outs = []
    for i, ln in enumerate(lines):
        sid = ln.get("suggestion_id", f"S{i+1}"); text[sid] = ln.get("suggestion", "")
        f = ln.get("finding") or {}
        if is_empty(f):
            per[sid].append({"researcher": ln.get("researcher", ""), "status": "unchecked", "source": f.get("source", "")})
            continue
        key = f"{sid}|{ln.get('researcher', '')}|{(f.get('source') or '')[:40]}"
        j = jev_decide.decide("refute", key, {"suggestion": ln.get("suggestion", ""), "finding": f}, date=a.date, agent=a.agent)
        outs.append(j)
        vote = "unchecked" if j["dry_run"] else ("refuted" if j["choice"] == "refuted" and j["p_choice"] >= thr
                                               else "supported" if j["choice"] == "supported" and j["p_choice"] >= thr else "weak")
        per[sid].append({"researcher": ln.get("researcher", ""), "status": vote, "choice": j["choice"], "p": j["p_choice"],
                         "source": f.get("source", "")})
    out = []
    for sid, votes in per.items():
        checked = [v for v in votes if v["status"] != "unchecked"]
        ref = sum(1 for v in checked if v["status"] == "refuted"); sup = sum(1 for v in checked if v["status"] == "supported")
        if not checked:
            status, shown = "unchecked", "unchecked"
        elif ref >= need:
            status, shown = "held", f"{ref} of {len(checked)}"
        elif sup >= 1 and ref == 0:
            status, shown = "supported", f"0 of {len(checked)}"
        else:
            status, shown = "mixed", f"{ref} of {len(checked)}"
        if mode == "shadow" and status != "unchecked":
            status = "shadow: would be " + status
        detail = "; ".join(f"{v.get('researcher','?')}: {v['status']}" + (f" ({v.get('choice')} p={v.get('p')})" if v.get("p") is not None else "") + (f" [{v['source']}]" if v.get("source") else "") for v in votes)
        out.append({"suggestion_id": sid, "suggestion": text.get(sid, ""), "findings": len(votes), "checked": len(checked),
                    "unchecked": len(votes) - len(checked), "refuted_votes": ref, "supported_votes": sup,
                    "votes_needed": f"{need} of {of}", "status": status, "dashboard_refuted": shown, "mode": mode, "detail": detail})
    outp = os.path.join(ROOT, "runs", a.date, "refutations.csv")
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
    print("| suggestion | refuted | status | detail |"); print("|---|---|---|---|")
    for r in out:
        print(f"| {r['suggestion_id']}: {r['suggestion'][:60]} | {r['dashboard_refuted']} | {r['status']} | {r['detail']} |")
    print(f"wrote {os.path.relpath(outp, ROOT)}")
    print(jev_decide.summary(outs), file=sys.stderr)


if __name__ == "__main__":
    main()
