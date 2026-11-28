#!/usr/bin/env python3 -I
"""Pick the opener hook for each Call List row. Code before models: the plain cases are a rule
on the row's type and stage; only ambiguous rows (homes already permitted, unverified stage,
or no matching type) go to Jev as hook_choice.

    python3 -I scripts/hooks.py --date 2026-11-27 [--call-list runs/<date>/call-list.csv] [--site S-48201-0417 ...]

Writes runs/<date>/hooks.csv (one row per Call List row considered) and prints it as a table.
Columns: rank, builder, site_code, key, hook, how, opener, flag, jev_choice, jev_p, jev_gated, jev_mode.
- hook: finished_lots | land_development | none
- how: rule | jev | jev-below-gate | jev-shadow | dry-run
- opener: hook (use the hook's opener) | neutral (use the fallback line)
Live + auto -> Jev's hook; live + escalate -> neutral + flag "hook unsure";
shadow -> neutral, Jev's answer recorded beside it. Rows the rule decides never call Jev.
"""
import argparse, csv, datetime as dt, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import jev_decide  # noqa: E402

NO_HOMES = "Lots planned or platted, no homes started"
COLS = ["rank", "builder", "site_code", "key", "hook", "how", "opener", "flag", "jev_choice", "jev_p", "jev_gated", "jev_mode"]


def permitted(r):
    try:
        return int(float(r.get("homes_permitted") or 0))
    except ValueError:
        return 0


def by_rule(r):
    """The plain cases. Returns a hook or None when the row is ambiguous."""
    if r.get("section") == "unverified stage" or permitted(r) > 0 or r.get("stage", "").strip() != NO_HOMES:
        return None
    t = r.get("type", "").strip().lower()
    if t == "plat recorded":
        return "finished_lots"
    if t == "plan filed":
        return "land_development"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--call-list", default="")
    ap.add_argument("--site", action="append", default=[], help="only these site codes (default: every ranked row)")
    ap.add_argument("--agent", default="outreach-prep")
    a = ap.parse_args()
    cl = a.call_list or os.path.join(ROOT, "runs", a.date, "call-list.csv")
    rows = list(csv.DictReader(open(cl, newline="", encoding="utf-8")))
    if a.site:
        rows = [r for r in rows if r.get("site_code") in set(a.site)]
    else:
        rows = [r for r in rows if r.get("section") == "ranked"]
    out, outs = [], []
    for r in rows:
        rec = {c: "" for c in COLS}
        rec.update(rank=r.get("rank", ""), builder=r.get("builder", ""), site_code=r.get("site_code", ""), key=r.get("key", ""))
        h = by_rule(r)
        if h:
            rec.update(hook=h, how="rule", opener="hook")
        else:
            state = {"row": {k: r.get(k, "") for k in ("type", "stage", "entered_stage_on", "homes_permitted", "section", "lots")}}
            j = jev_decide.decide("hook_choice", f"{r.get('key', '')}|hook", state, date=a.date, agent=a.agent)
            outs.append(j)
            rec.update(jev_choice=j["choice"], jev_p=j["p_choice"], jev_gated=j["gated"], jev_mode=j["mode"])
            if j["dry_run"]:
                rec.update(hook="none", how="dry-run", opener="neutral", flag="hook unsure: Jev unavailable")
            elif j["mode"] == "shadow":
                rec.update(hook="none", how="jev-shadow", opener="neutral", flag="ambiguous row; Jev in shadow")
            elif j["act"]:
                rec.update(hook=j["choice"], how="jev", opener="hook" if j["choice"] != "none" else "neutral")
            else:
                rec.update(hook="none", how="jev-below-gate", opener="neutral", flag="hook unsure")
        out.append(rec)
    outp = os.path.join(ROOT, "runs", a.date, "hooks.csv")
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
    print("| " + " | ".join(COLS) + " |"); print("|" + "---|" * len(COLS))
    for rec in out:
        print("| " + " | ".join(str(rec[c]) for c in COLS) + " |")
    n_rule = sum(1 for x in out if x["how"] == "rule")
    print(f"rows {len(out)}: {n_rule} by rule, {len(out) - n_rule} ambiguous (to Jev); wrote {os.path.relpath(outp, ROOT)}")
    print(jev_decide.summary(outs), file=sys.stderr)


if __name__ == "__main__":
    main()
