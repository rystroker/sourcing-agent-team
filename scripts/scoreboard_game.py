#!/usr/bin/env python3 -I
"""Scoreboard as a game (mock, Ryan 2026-12-14: "think of this as a video game scoreboard, incentivizing each rep to out do
the other"). Points only for what counts; calls and emails score nothing. Point values and the guard are in rules/weekly-goals.json
"points" (Ryan, 2026-12-14, option E: the panel median 1/3/3/6 plus the Capital Review guard).

    python3 -I scripts/scoreboard_game.py --date 2026-12-14 --out <file.html>

Every count is HubSpot's, from the files the morning run wrote (scoreboard_page.build and scoreboard-deals.json)."""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scoreboard_page as SP   # noqa: E402

# Ryan, 2026-12-15: "Remove Capital Review and LOI as a counted stage for points - this is a top of funnel focus".
ALL_LABELS = [("engaged", "New builder engaged"), ("submissions", "Project submission"), ("capital_review", "Capital Review"),
          ("loi", "Deal (LOI issued)")]
LABELS = [(k, l) for k, l in ALL_LABELS
          if k in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "weekly-goals.json"), encoding="utf-8"))["points"]]


def deal_counts(deals, owner, a, b):
    """Deal-stage counts for one rep in [a, b], from the deal pull (HubSpot stage dates). The guard: a submission banks its
    points once the project has reached Capital Review; it is pending while the deal is open before Capital Review; it drops
    if the deal went Lost/Dead or HOLD without reaching Capital Review."""
    xs = [x for x in (deals or {}).get("cohort", []) if x.get("owner_id") == owner]
    subs = [x for x in xs if x.get("submitted") and a <= x["submitted"] <= b]
    # a submission scores when it enters New Submission; it drops if the deal went Lost/Dead or HOLD before Capital Review
    dropped = [x for x in subs if not x.get("capital_review") and x.get("stage") in ("Lost/Dead", "HOLD")]
    return {"submissions": len(subs) - len(dropped), "pending": 0, "dropped": len(dropped),
            "capital_review": sum(1 for x in xs if x.get("capital_review") and a <= x["capital_review"] <= b),
            "loi": sum(1 for x in xs if x.get("loi") and a <= x["loi"] <= b)}


def game(D, date):
    """The head-to-head for one run date: points per rep this round and last round, from HubSpot counts."""
    G = D["goal"]
    import glob as _g   # the newest deal pull on or before the date, as the page's deal list reads it
    fs = sorted(f for f in _g.glob(os.path.join(SP.ROOT, "runs", "*", "scoreboard-deals.json")) if f.split(os.sep)[-2] <= date)
    deals = SP.jl(fs[-1]) if fs else None
    PT = SP.jl(os.path.join(SP.ROOT, "rules", "weekly-goals.json"))["points"]
    w0, w1 = G["window"]
    p0 = (dt.date.fromisoformat(w0) - dt.timedelta(days=28)).isoformat()
    p1 = (dt.date.fromisoformat(w0) - dt.timedelta(days=1)).isoformat()
    owner = {r["tag"]: r["owner_id"] for r in SP.T.reps("page")}
    pts = lambda c: sum(c[k] * PT[k] for k, _l in LABELS)
    reps = []
    for tag, _n, short in SP.REPS:
        R = G["reps"][tag]
        now = dict(deal_counts(deals, owner[tag], w0, w1), engaged=R["engaged"] or 0)
        last = dict(deal_counts(deals, owner[tag], p0, p1), engaged=(R["prev"].get("engaged") or 0))
        reps.append({"tag": tag, "name": short, "now": now, "last": last, "score": pts(now), "last_score": pts(last)})
    reps.sort(key=lambda r: (-r["score"], -r["last_score"]))
    # Ryan, 2026-12-15: "each week Is a "level" - so each week should have a winner (looking back at the prior 3 weeks as
    # well)". Levels 1 to 4 are the weeks of this round; the 3 weeks before it show who won them, on the same rules.
    today = dt.date.fromisoformat(date)
    weeks = []
    for i, (kind, src) in enumerate([("past", b) for b in G["reps"][SP.REPS[0][0]]["before"]] +
                                    [("level", w) for w in G["reps"][SP.REPS[0][0]]["weeks"]]):
        mon, sun = src["week"]
        row = {"kind": kind, "level": i - 2 if kind == "level" else None, "week": [mon, sun],
               "status": "future" if dt.date.fromisoformat(mon) > today else "live" if dt.date.fromisoformat(mon) <= today <= dt.date.fromisoformat(sun) else "done",
               "reps": []}
        for tag, _n, short in SP.REPS:
            R = G["reps"][tag]
            w = (R["before"] if kind == "past" else R["weeks"])[i if kind == "past" else i - 3]
            eng = w.get("engaged") if kind == "past" else (len(w.get("engaged") or []) if not w.get("future") else 0)
            c = dict(deal_counts(deals, owner[tag], mon, sun), engaged=eng or 0)
            row["reps"].append({"tag": tag, "name": short, "counts": c, "score": pts(c), "engaged_tracked": eng is not None})
        if row["status"] != "future":
            top = max(r["score"] for r in row["reps"])
            ws = [r["name"] for r in row["reps"] if r["score"] == top]
            row["winner"] = None if top == 0 else ws[0] if len(ws) == 1 else "tie"
        weeks.append(row)
    cur = next((w for w in weeks if w["status"] == "live"), None)
    won = {short: sum(1 for w in weeks if w["kind"] == "level" and w["status"] == "done" and w.get("winner") == short) for _t, _n, short in SP.REPS}
    return {"points": PT, "labels": LABELS, "round": G["window_no"], "window": [w0, w1], "last_window": [p0, p1],
            "days_left": (dt.date.fromisoformat(w1) - dt.date.fromisoformat(date)).days + 1, "reps": reps,
            "weeks": weeks, "level": cur, "level_days_left": (dt.date.fromisoformat(cur["week"][1]) - today).days + 1 if cur else None,
            "levels_won": won}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D = SP.build(a.date)
    G = D["goal"]
    g = game(D, a.date)
    PT, reps = g["points"], g["reps"]
    POINTS = [(k, l, PT[k]) for k, l in LABELS]
    w0, w1 = g["window"]
    p0, p1 = g["last_window"]
    lead = reps[0]["score"] - reps[1]["score"]
    lead_last = max(reps, key=lambda r: r["last_score"])
    gd = lambda d: dt.date.fromisoformat(d).strftime("%b %-d")
    days_left = g["days_left"]
    pend = lambda c: (f"<small> · {c['pending']} pending</small>" if c["pending"] else "") + (f"<small> · {c['dropped']} dropped</small>" if c["dropped"] else "")
    card = lambda r, i: f"""<div class="p{' lead' if i == 0 and lead > 0 else ''}"><div class="nm">{r['name']}</div>
<div class="sc">{r['score']}</div><div class="pts">points</div>
<table>{''.join(f"<tr><td>{l}{pend(r['now']) if k == 'submissions' else ''}</td><td class='n'>{r['now'][k]}</td><td class='x'>× {v}</td></tr>" for k, l, v in POINTS)}</table>
<div class="lr">Last round: <b>{r['last_score']}</b></div></div>"""
    status = (f"{reps[0]['name']} leads by {lead}" if lead > 0 else "Tied at " + str(reps[0]["score"]))
    html = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scoreboard</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&display=swap">
<style>
:root{{--bg:#004080;--panel:#002952;--t:#FFFFFF;--t2:#B3D8FF;--gold:#FFE666;--line:#0059B2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--t);font:400 16px/1.4 Montserrat,system-ui,sans-serif;padding:24px 16px}}
.w{{max-width:760px;margin:0 auto}}h1{{font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:var(--t2);margin:0;text-align:center}}
.rd{{text-align:center;color:var(--t2);font-size:13px;margin:4px 0 18px}}
.st{{text-align:center;font-size:26px;font-weight:800;margin:0 0 18px}}
.vs{{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch}}.v{{align-self:center;color:var(--t2);font-weight:800}}
.p{{background:var(--panel);border:2px solid var(--line);border-radius:16px;padding:18px;text-align:center}}.p.lead{{border-color:var(--gold)}}
.p.lead .nm::before{{content:"👑 "}}.nm{{font-size:20px;font-weight:800}}.sc{{font-size:72px;font-weight:700;line-height:1;margin-top:8px;font-variant-numeric:tabular-nums}}
.pts{{color:var(--t2);font-size:12px;letter-spacing:.12em;text-transform:uppercase}}
table{{width:100%;margin-top:14px;border-collapse:collapse;font-size:14px}}td{{padding:5px 0;border-top:1px solid var(--line);text-align:left;color:var(--t2)}}
td.n{{text-align:right;color:var(--t);font-weight:700;font-variant-numeric:tabular-nums}}td.x{{text-align:right;width:3.2em;color:var(--t2)}}td small{{color:var(--t2);font-size:12px}}
.lr{{margin-top:12px;color:var(--t2);font-size:13px}}.lr b{{color:var(--t)}}
.ft{{color:var(--t2);font-size:12px;text-align:center;margin-top:18px}}
@media(max-width:520px){{.vs{{grid-template-columns:1fr}}.v{{display:none}}.sc{{font-size:56px}}}}
</style></head><body><div class="w"><h1>Scoreboard</h1>
<div class="rd">Round {G['window_no']} · {gd(w0)} to {gd(w1)} · {days_left} days left</div>
<div class="st">{status}</div>
<div class="vs">{card(reps[0], 0)}<div class="v">VS</div>{card(reps[1], 1)}</div>
<div class="ft">Points: engaged {PT['engaged']} · submission {PT['submissions']} · Capital Review {PT['capital_review']} · Deal {PT['loi']}. Calls and emails score nothing.<br>
A submission's points count once the project reaches Capital Review; until then it is pending, and it drops if the deal is lost or put on HOLD first.<br>
Last round ({gd(p0)} to {gd(p1)}) winner: {lead_last['name']}, {lead_last['last_score']} points. Every count from HubSpot.</div>
</div></body></html>"""
    open(a.out, "w", encoding="utf-8").write(html)
    print(a.out, [(r["name"], r["score"], r["last_score"], r["last"]) for r in reps])


if __name__ == "__main__":
    sys.exit(main())
