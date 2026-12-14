#!/usr/bin/env python3 -I
"""Scoreboard as a game (mock, Ryan 2026-12-14: "think of this as a video game scoreboard, incentivizing each rep to out do
the other"). Points only for what counts; calls and emails score nothing. Point values are a DRAFT for Ryan.

    python3 -I scripts/scoreboard_game.py --date 2026-12-14 --out <file.html>

Every count is HubSpot's, from the files the morning run wrote (scoreboard_page.build and scoreboard-deals.json)."""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scoreboard_page as SP   # noqa: E402

POINTS = [("engaged", "New builder engaged", 1), ("submissions", "Project submission", 3),
          ("capital_review", "Capital Review", 5), ("loi", "Deal (LOI issued)", 10)]   # draft, Ryan to approve


def lois(deals, owner, a, b):
    return sum(1 for x in (deals or {}).get("cohort", []) if x.get("owner_id") == owner and x.get("loi") and a <= x["loi"] <= b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D = SP.build(a.date)
    G = D["goal"]
    deals = SP.jl(os.path.join(SP.ROOT, "runs", a.date, "scoreboard-deals.json"))
    w0, w1 = G["window"]
    p0 = (dt.date.fromisoformat(w0) - dt.timedelta(days=28)).isoformat()
    p1 = (dt.date.fromisoformat(w0) - dt.timedelta(days=1)).isoformat()
    owner = {r["tag"]: r["owner_id"] for r in SP.T.reps("page")}
    reps = []
    for tag, _n, short in SP.REPS:
        R = G["reps"][tag]
        now = {"engaged": R["engaged"] or 0, "submissions": R["submissions"] or 0, "capital_review": R["capital_review"] or 0,
               "loi": lois(deals, owner[tag], w0, w1)}
        P = R["prev"]
        last = {"engaged": P.get("engaged") or 0, "submissions": P.get("submissions") or 0, "capital_review": P.get("capital_review") or 0,
                "loi": lois(deals, owner[tag], p0, p1)}
        pts = lambda c: sum(c[k] * v for k, _l, v in POINTS)
        reps.append({"name": short, "now": now, "last": last, "score": pts(now), "last_score": pts(last)})
    reps.sort(key=lambda r: (-r["score"], -r["last_score"]))
    lead = reps[0]["score"] - reps[1]["score"]
    lead_last = max(reps, key=lambda r: r["last_score"])
    gd = lambda d: dt.date.fromisoformat(d).strftime("%b %-d")
    days_left = (dt.date.fromisoformat(w1) - dt.date.fromisoformat(a.date)).days + 1
    card = lambda r, i: f"""<div class="p{' lead' if i == 0 and lead > 0 else ''}"><div class="nm">{r['name']}</div>
<div class="sc">{r['score']}</div><div class="pts">points</div>
<table>{''.join(f"<tr><td>{l}</td><td class='n'>{r['now'][k]}</td><td class='x'>× {v}</td></tr>" for k, l, v in POINTS)}</table>
<div class="lr">Last round: <b>{r['last_score']}</b></div></div>"""
    status = (f"{reps[0]['name']} leads by {lead}" if lead > 0 else "Tied at " + str(reps[0]["score"]))
    html = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scoreboard</title>
<style>
:root{{--bg:#0B1020;--panel:#141B33;--t:#F4F6FB;--t2:#9AA3BD;--gold:#F5B700;--line:#26304F}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#0B1020}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--t);font:500 16px/1.4 Inter,system-ui,sans-serif;padding:24px 16px}}
.w{{max-width:760px;margin:0 auto}}h1{{font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:var(--t2);margin:0;text-align:center}}
.rd{{text-align:center;color:var(--t2);font-size:13px;margin:4px 0 18px}}
.st{{text-align:center;font-size:26px;font-weight:800;margin:0 0 18px}}
.vs{{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch}}.v{{align-self:center;color:var(--t2);font-weight:800}}
.p{{background:var(--panel);border:2px solid var(--line);border-radius:16px;padding:18px;text-align:center}}.p.lead{{border-color:var(--gold)}}
.p.lead .nm::before{{content:"👑 "}}.nm{{font-size:20px;font-weight:800}}.sc{{font-size:72px;font-weight:900;line-height:1;margin-top:8px;font-variant-numeric:tabular-nums}}
.pts{{color:var(--t2);font-size:12px;letter-spacing:.12em;text-transform:uppercase}}
table{{width:100%;margin-top:14px;border-collapse:collapse;font-size:14px}}td{{padding:5px 0;border-top:1px solid var(--line);text-align:left;color:var(--t2)}}
td.n{{text-align:right;color:var(--t);font-weight:700;font-variant-numeric:tabular-nums}}td.x{{text-align:right;width:3.2em;color:var(--t2)}}
.lr{{margin-top:12px;color:var(--t2);font-size:13px}}.lr b{{color:var(--t)}}
.ft{{color:var(--t2);font-size:12px;text-align:center;margin-top:18px}}
@media(max-width:520px){{.vs{{grid-template-columns:1fr}}.v{{display:none}}.sc{{font-size:56px}}}}
</style></head><body><div class="w"><h1>Scoreboard</h1>
<div class="rd">Round {G['window_no']} · {gd(w0)} to {gd(w1)} · {days_left} days left</div>
<div class="st">{status}</div>
<div class="vs">{card(reps[0], 0)}<div class="v">VS</div>{card(reps[1], 1)}</div>
<div class="ft">Points: engaged 1 · submission 3 · Capital Review 5 · Deal 10. Calls and emails score nothing.<br>
Last round ({gd(p0)} to {gd(p1)}) winner: {lead_last['name']}, {lead_last['last_score']} points. Every count from HubSpot.</div>
</div></body></html>"""
    open(a.out, "w", encoding="utf-8").write(html)
    print(a.out, [(r["name"], r["score"], r["last_score"], r["last"]) for r in reps])


if __name__ == "__main__":
    sys.exit(main())
