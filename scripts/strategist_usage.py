#!/usr/bin/env python3 -I
"""GTM Strategist: write runs/<date>/usage.md (tokens per agent and step, plus the Jev table). No model.

    python3 -I scripts/strategist_usage.py --date 2026-11-27 --tokens runs/2026-11-27/usage-tokens.json

usage-tokens.json: {"entries": [{"agent": "gtm-strategist (Fable)", "step": "pass, dashboard, note", "tokens": 120000, "how_measured": "session meter"}, ...],
                    "notes": ["..."]}
Tokens that were not metered are written as "not metered", never estimated. The Jev section is the
output of scripts/merge_decisions.py --date <date>, run here. Stdlib only.
"""
import argparse, datetime as dt, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--tokens", default="")
    ap.add_argument("--transcript", default="", help="session transcript for the meter; default: this session")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    tp = a.tokens or os.path.join(run, "usage-tokens.json")
    t = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {"entries": [], "notes": [f"{os.path.relpath(tp, ROOT)} missing: no agent tokens recorded"]}
    L = [f"# Usage, {a.date}", "", "| Agent / model | Step | Tokens | How measured |", "|---|---|---|---|"]
    total = 0
    for e in t.get("entries", []):
        tok = e.get("tokens")
        if isinstance(tok, (int, float)):
            total += tok; shown = f"{int(tok):,}"
        else:
            shown = "not metered"
        L.append(f"| {e.get('agent','')} | {e.get('step','')} | {shown} | {e.get('how_measured','')} |")
    L += [f"| **metered total** | | **{total:,}** | sum of metered rows only |", ""]
    for n in t.get("notes", []):
        L.append(f"- {n}")
    L += [""]
    # Session meter: every agent in this session, the Strategist included, from the transcript.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import session_usage
        m = session_usage.meter(a.transcript or session_usage.find_transcript())
        L += ["## Session meter (this session's transcript, start to now)", ""] + session_usage.table(m)
        if m["metered"]:
            main_rows = [r for r in m["rows"] if r["agent"] == "main session"]
            L += ["", f"- Session total: **{m['fresh']:,} fresh tokens** (input + cache-creation + output; cache reads apart). "
                      f"Main session (the Strategist in the cloud run): {sum(r['fresh'] for r in main_rows):,}. "
                      "Ceiling and review date: CLAUDE.md, lever 5."]
    except Exception as e:  # the meter must never stop the usage file
        L += ["## Session meter", "", f"Session meter: not metered ({e})."]
    L += [""]  # merge_decisions.py prints its own "## Jev (typed decisions)" heading
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "merge_decisions.py"), "--date", a.date], capture_output=True, text=True)
    L += [(r.stdout.strip() or "merge_decisions.py printed nothing"), ""]
    if r.returncode:
        L += ["merge_decisions.py error: " + r.stderr.strip()[:500], ""]
    doc = os.path.join(run, "jev-doctor.json")
    if os.path.exists(doc):
        d = json.load(open(doc, encoding="utf-8"))
        L.append(f"Doctor: ok={d.get('ok')}, model {d.get('model')}, checked {d.get('checked_at')}, doctor call {d.get('usage', {}).get('input_tokens')} input tokens.")
    out = os.path.join(run, "usage.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
