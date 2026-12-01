#!/usr/bin/env python3 -I
"""Master ranking, as the logic ends up (Ryan, 2026-11-30: "I want to show them how the logic ends up looking in terms
of ranking"). Reads the allocation board's data (runs/2026-11-30/launch/allocation.html, built from Keenan's 30 Nov sheet)
and writes runs/2026-11-30/launch/ranking.html: the rule ladder, the two clocks, then every in-scope builder in rank order.
Stdlib only."""
import html, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(ROOT, "runs", "2026-11-30", "launch")
s = open(os.path.join(L, "allocation.html"), encoding="utf-8").read()
i = s.find("const D=") + 8
D, _ = json.JSONDecoder().raw_decode(s[i:])
e = lambda x: html.escape(str(x if x is not None else ""))
inscope = [r for r in D if not r.get("oos") and r["band"] != 7]
held = sum(1 for r in D if r["band"] == 7)
oos = sum(1 for r in D if r.get("oos"))
G = [(1, "In the window", "Construction loan now or next. Plats with no permit yet, approved plans, plans in review.",
      "Fresh plats first, then approved plans, then plans in review, then older plats."),
     (3, "Active Projects in Construction", "Subdivisions with homes started and under half the lots permitted or sold. Each new phase needs construction money.",
      "Most unbuilt lots first."),
     (5, "No date on record", "Platted, but the county record has no plat date (Gaston, Franklin, York, Union, Lancaster, Lincoln and some others).",
      "Kept, never dropped. Moves up when Keenan adds the date."),
     (6, "Probably too late", "Over half the lots started, or a plat old enough that building should have begun.",
      "Kept, never dropped: a permit is not proof the capital is placed.")]
cnt = {g: sum(1 for r in inscope if r["band"] == g) for g, *_ in G}
def ct(r):
    p = any(c.get("phone") for c in r["contacts"]); m = any(c.get("email") for c in r["contacts"])
    return "YES" if p and m else "YES, no email" if p else "YES, no phone" if m else "NO"
rows, n = [], 0
for g, name, *_ in G:
    rows.append(f'<tr class="g"><td colspan="6">{e(name)} <span>{cnt[g]}</span></td></tr>')
    for r in [x for x in inscope if x["band"] == g]:
        n += 1
        rows.append(f'<tr><td class="n">{n}</td><td class="b">{e(r["builder"])}<small>{e(r["project"])}</small></td>'
                    f'<td class="l">{e(r["lots"])}</td><td>{e(r["stage_short"])}</td><td>{e(r["market"])}</td><td>{ct(r)}</td></tr>')
ladder = "".join(f'<li><b>{k + 1}</b><div><h3>{e(nm)} <span>{cnt[g]} builders</span></h3><p>{e(what)}</p><p class="o">Order inside: {e(order)}</p></div></li>'
                 for k, (g, nm, what, order) in enumerate(G))
total = len(inscope)
page = f'''<title>Master Ranking Projects</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap">
<style>
/* VOICE work: the ranking explained to two reps on a desktop screen share
   IDEA a ladder: four groups in the order a rep calls them, then the ranked list itself
   PICTURE the two clocks (plat, plan) drawn as bars with the 90-day call window, beside the ladder
   COLOUR Avenue One: white, Dark Blue #004080 band, Primary Blue #0073E6, Yellow #FFE666 once (the window)
   TYPE Montserrat 700 + 400
   LAYOUT desktop: band, ladder left and clocks right, full ranked table below; narrow: stacked */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#111317);--ink:light-dark(#111317,#F3F4F6);--muted:light-dark(#4A5163,#B3B8C6);--line:light-dark(#D0D3DC,#343946);--blue:light-dark(#0073E6,#4CA6FF);--dark:#004080;--soft:light-dark(#E5F2FF,#002952);--grey:light-dark(#E8E9EE,#343946);--yellow:#FFE666}}
:root[data-theme=light]{{color-scheme:light}}
:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 Montserrat,system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(22px,3vw,40px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1500px;margin:0 auto}}
.top{{background:var(--dark);color:#fff;margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + 28px)}}
h1{{font-size:clamp(30px,3.6vw,44px);line-height:1.05;letter-spacing:-.02em;margin:0 0 8px}}
.top p{{margin:0;max-width:75ch;color:#E5F2FF}}
h2{{font-size:24px;margin:0 0 12px;line-height:1.2}}
.two{{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(20px,4vw,56px)}}
.ladder{{list-style:none;margin:0;padding:0}}
.ladder li{{display:grid;grid-template-columns:48px minmax(0,1fr);gap:16px;padding:12px 0;border-bottom:1px solid var(--line)}}
.ladder li>b{{width:44px;height:44px;border-radius:50%;border:5px solid var(--blue);display:grid;place-items:center;color:var(--blue);font-size:19px}}
.ladder li:first-child>b{{background:var(--yellow);border-color:var(--dark);color:#111317}}
.ladder h3{{margin:2px 0 4px;font-size:19px}}
.ladder h3 span{{font-weight:400;color:var(--muted);font-size:16px;margin-left:6px}}
.ladder p{{margin:0;font-size:16px}}
.ladder p.o{{color:var(--muted);font-size:15px;margin-top:4px}}
.clock{{margin:0 0 18px}}
.clock h3{{margin:0 0 6px;font-size:18px}}
.bar{{display:flex;height:44px;border-radius:6px;overflow:hidden;border:1px solid var(--line);font-size:14px;font-weight:600}}
.bar div{{display:flex;align-items:center;justify-content:center;padding:0 6px;text-align:center;line-height:1.15}}
.bar .w{{background:var(--blue);color:#fff}}
.bar .q{{background:var(--grey)}}
.ticks{{position:relative;height:22px;font-size:14px;color:var(--muted);margin-top:4px}}.ticks span{{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap}}.ticks span:first-child{{transform:none}}.ticks span:last-child{{transform:translateX(-100%)}}
.note{{font-size:15px;color:var(--muted);margin:10px 0 0}}
.scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th{{position:sticky;top:0;background:var(--soft);text-align:left;padding:8px 10px;font-size:14px}}
td{{padding:6px 10px;border-top:1px solid var(--line);vertical-align:top}}
td.n,td.l{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.b{{font-weight:600}}
td.b small{{display:block;font-weight:400;color:var(--muted);font-size:13px}}
tr.g td{{background:var(--dark);color:#fff;font-weight:700;padding:9px 10px}}
tr.g td span{{font-weight:400;margin-left:8px;color:#B3D8FF}}
@media(max-width:900px){{.two{{grid-template-columns:minmax(0,1fr)}}}}
</style>
<header class="band top"><div class="wrap">
<h1>Master ranking: how the order is set</h1>
<p>{total} builders with a live project of 5 or more lots, ranked by where each project sits against its call window. Built today from Keenan's 30 Nov sheet. {oos:,} more builders are on his list but out of scope, and {held} bare LLC or LP names are held until Keenan's parent-builder map names the builder behind them.</p>
</div></header>
<section class="band"><div class="wrap two">
<div><h2>Four groups, called in this order</h2><ol class="ladder">{ladder}</ol></div>
<div><h2>The two clocks behind "in the window"</h2>
<div class="clock"><h3>Plat recorded</h3>
<div class="bar"><div class="q" style="flex:30">Before</div><div class="w" style="flex:90">Call window · 90 days</div><div class="q" style="flex:60">Past typical first permit</div></div>
<div class="ticks"><span style="left:0">Plat</span><span style="left:16.7%">+30</span><span style="left:66.7%">+120: typical first permit</span><span style="left:100%">+180 days</span></div></div>
<div class="clock"><h3>Plan filed</h3>
<div class="bar"><div class="q" style="flex:53">In review</div><div class="w" style="flex:90">Call window · 90 days</div><div class="q" style="flex:47">Plat next</div></div>
<div class="ticks"><span style="left:0">Filed</span><span style="left:27.9%">+53</span><span style="left:75.3%">+143: typical approval</span><span style="left:100%">+190 days</span></div></div>
<p class="note">Typical first permit: 120 days after the plat (39 builder-platted projects of 10 to 70 lots, Mecklenburg). Typical approval: 143 days after filing (Charlotte). The 90-day lead is Ryan's assumption. An approved plan has no approval date on record, so its window shows as open now. Only a recorded plat date counts as a plat date.</p>
</div></div></section>
<section class="band" style="padding-top:0"><div class="wrap">
<h2>The ranking</h2>
<div class="scroll"><table><thead><tr><th>#</th><th>Builder · lead project</th><th>Lots</th><th>Stage</th><th>Market</th><th>Contact</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>
<p class="note">Lead project is the builder's project with the best place against its window; the board shows the rest. Contact: YES when a phone and an email are on record. Sources: county records via Keenan's sheet (30 Nov), HubSpot, and public records for 8 builders found today.</p>
</div></section>
'''
open(os.path.join(L, "ranking.html"), "w", encoding="utf-8").write(page)
print("ranking.html:", total, "in scope;", cnt, "; out of scope", oos)
