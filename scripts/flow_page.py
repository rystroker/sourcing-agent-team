#!/usr/bin/env python3 -I
"""The Flow tab of the Sourcing app (Ryan, 2026-12-04: "two separate tabs"; plan
/root/.claude/plans/iterative-whistling-wilkinson.md). Weekly, whole team: where the pipeline narrows.

    python3 -I scripts/flow_page.py --date 2026-12-04

Reads runs/<date>/flow-table.json (scripts/flow_table.py, written on Fridays; the newest table on or before the date
is shown), every earlier runs/*/flow-table.json for the week-over-week view, and the board's groups
(runs/<date>/launch/allocation.html) for why builders drop at the narrowest step. Writes runs/<date>/launch/flow.html.
Stdlib only, no connector call. Nothing is estimated: a missing count reads "not on record".
"""
import argparse, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DROP_ORDER = ["Active Projects in Construction", "Probably too late", "No date on record", "Not a builder, or not yet mapped to one"]


def board(run):
    p = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(p):
        return []
    s = open(p, encoding="utf-8").read()
    i = s.find("const D=")
    return json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else []


def build(date):
    tables = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "flow-table.json")) if p.split(os.sep)[-2] <= date)
    hist = [json.load(open(p, encoding="utf-8")) for p in tables]
    cur = hist[-1] if hist else None
    run = os.path.join(ROOT, "runs", cur["date"] if cur else date)
    cards = [c for c in board(run) if not c.get("oos")]
    groups = {}
    for c in cards:
        groups[c["group_label"]] = groups.get(c["group_label"], 0) + 1
    drops = [{"group": g, "count": groups.get(g, 0)} for g in DROP_ORDER if groups.get(g)]
    return {"date": date, "current": cur, "history": [{"date": h["date"], "rows": h["rows"]} for h in hist],
            "drops": drops, "in_window_board": sum(v for k, v in groups.items() if k.startswith("Priority")),
            "qualifying_board": len(cards)}


PAGE = r"""<title>Friday Flow</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600&display=swap">
<style>
:root{--bg:#F3F4F6;--panel:#ffffff;--fg:#111317;--muted:#4A5163;--line:#D0D3DC;--accent:#0073E6;--accent-soft:#E5F2FF;--warm:#FA803D;--warm-soft:#FFF1E8;--bad:#C2410C;--ok:#0F7B4F;--hl-bg:#FFF6CC;
--f-body:Inter,system-ui,-apple-system,Segoe UI,sans-serif;--f-head:"Space Grotesk",Inter,system-ui,sans-serif}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--fg);font:14px/1.5 var(--f-body);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 40px}
.sec{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 14px}
.sec>h2{font:600 17px/1.25 var(--f-head);margin:0 0 2px}.sec>.note{color:var(--muted);font-size:13px;margin:0 0 12px}
.finding{font:600 20px/1.35 var(--f-head);margin:0}
.finding b{color:var(--bad)}
.fsub{color:var(--muted);margin:6px 0 0}
.fun{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) 5.5em 5em;gap:6px 12px;align-items:center}
.fun .lab{font-size:13.5px}.fun .lab small{display:block;color:var(--muted);font-size:11.5px}
.fun .track{height:26px;background:var(--bg);border-radius:4px;position:relative}
.fun .track i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:4px;min-width:3px}
.fun .row.narrow .track i{background:var(--bad)}
.fun .num{font:600 18px var(--f-head);text-align:right;font-variant-numeric:tabular-nums}
.fun .pct{font-size:12.5px;color:var(--muted);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.fun .row{display:contents}
.fun .row.narrow .pct{color:var(--bad);font-weight:700}
.fun .gap{grid-column:1/-1;height:0;border-top:1px dashed var(--line);margin:4px 0}
@media(max-width:600px){.fun{grid-template-columns:minmax(0,1fr) 4.5em 4.2em}.fun .track{grid-column:1/-1;order:0}.fun .lab{grid-column:1/2}}
.drops{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.drop{border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.drop b{display:block;font:600 26px var(--f-head);font-variant-numeric:tabular-nums}.drop span{font-size:13px;color:var(--muted)}
.drop a{font-size:12.5px;color:var(--accent);text-decoration:none;font-weight:600}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.kpi{border:1px solid var(--line);border-radius:8px;padding:10px 12px}.kpi .l{font-size:13px;color:var(--muted);font-weight:600}
.kpi .v{font:600 28px/1.1 var(--f-head);margin:4px 0 2px;font-variant-numeric:tabular-nums}.kpi .s{font-size:12px;color:var(--muted)}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{font:600 12px var(--f-body);color:var(--muted);text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:7px 8px;border-bottom:1px solid var(--line)}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.up{color:var(--ok)}.dn{color:var(--bad)}
.banner{background:var(--hl-bg);border-radius:6px;padding:8px 12px;font-size:13px}
.spark{width:120px;height:28px;display:block}
.empty{color:var(--muted);font-style:italic}
</style>
<header class="mhead"><div class="mh-l"><h1>Friday Flow</h1><p class="mh-sub" id="sub"></p></div><div class="mh-r"><span class="mh-sub" id="upd"></span></div></header>
<section class="sec" id="s-find"></section>
<section class="sec" id="s-fun"></section>
<section class="sec" id="s-drop"></section>
<section class="sec" id="s-week"></section>
<section class="sec" id="s-wow"></section>
<section class="sec" id="s-trend" hidden></section>
<script>
{
const D=__DATA__;
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const NR="not on record";const v=x=>x==null?`<span class="empty">${NR}</span>`:e(x.toLocaleString("en-US"));
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const dshort=d=>/^\d{4}-\d{2}-\d{2}/.test(d||"")?MO[+d.slice(5,7)-1]+" "+(+d.slice(8,10)):(d||"");
const C=D.current;
const SHORT={"With a qualifying project (5+ lots, plat or plan)":"With a qualifying project","Project in its call window":"In its call window",
"…with a direct contact on record":"With a direct contact","…loan check CLEAR":"Loan check clear"};
const sh=s=>SHORT[s]||s;
const SRC=r=>/builders\.csv/.test(r.source)?"Keenan's sheet":/candidates/.test(r.source)?"Keenan's sheet, 5+ lots, plat or plan":/call_window/.test(r.source)?"Call window from the filing dates":/allocation/.test(r.source)?"HubSpot and Keenan's new-leads tab":/loan_screened/.test(r.source)?"Elementix loan check":/rough-state/.test(r.source)?"Ben's and Mike's Roughs":/history/.test(r.source)?"HubSpot":/scoreboard/.test(r.source)?"HubSpot, from the Scoreboard":r.source;
if(!C){document.getElementById("s-find").innerHTML=`<p class="empty">No flow table on record yet. The first one is written on a Friday morning run.</p>`;["s-fun","s-drop","s-week","s-wow"].forEach(i=>document.getElementById(i).hidden=true)}
else{
document.getElementById("sub").textContent=`Week of ${dshort(C.week_of)} · Keenan's sheet to a Deal, whole team`;
document.getElementById("upd").textContent=`Updated Fridays · this table ${dshort(C.date)}`+(C.previous?` · last ${dshort(C.previous.split("/")[1])}`:"");
const N=C.narrowest;const pct=(a,b)=>a?Math.round(100*b/a):null;
const drops=D.drops.reduce((a,x)=>a+x.count,0);
document.getElementById("s-find").innerHTML=N?`<p class="finding">${e(sh(N[0]))} → ${e(sh(N[1]).toLowerCase())}: only <b>${pct(N[2],N[3])}%</b> carry through (${v(N[2])} → ${v(N[3])}).</p>
<p class="fsub">This is the biggest loss, so it is what we fix next.${D.drops.length&&N[1]==="Project in its call window"?` Of the ${drops} builders that drop here, ${D.drops.map(d=>`${d.count} ${d.group==="Active Projects in Construction"?"are already building":d.group==="Probably too late"?"are probably too late":d.group==="No date on record"?"have no date on record":"are not a builder or not yet mapped"}`).join(", ")}.`:""}</p>`:`<p class="empty">Narrowest step ${NR}.</p>`;
const now=C.rows.filter(r=>r.period==="now");const mx=Math.max(1,...now.map(r=>r.count||0));
const rough=r=>/Rough/.test(r.stage);
document.getElementById("s-fun").innerHTML=`<h2>The funnel</h2><p class="note">Each bar is a count today; the % is how many carry through from the bar above. The red step is the narrowest.</p>
<div class="fun">${now.map((r,i)=>{const p=i&&!rough(r)?pct(now[i-1].count,r.count):null;const nar=N&&r.stage===N[1];
return `${rough(r)?`<div class="gap"></div>`:""}<div class="row${nar?" narrow":""}"><div class="lab">${e(sh(r.stage))}<small>${e(SRC(r))}</small></div><div class="track"><i style="width:${100*(r.count||0)/mx}%"></i></div><div class="num">${v(r.count)}</div><div class="pct">${rough(r)?"own count":p==null?"":p+"% kept"}</div></div>`}).join("")}</div>
<p class="note" style="margin-top:10px">The Rough is counted on its own: it includes builders picked before their loan check or with an unclear one, so it can be larger than the line above.</p>`;
document.getElementById("s-drop").innerHTML=N&&N[1]==="Project in its call window"?`<h2>Why builders drop between qualifying and the call window</h2><p class="note">Of ${v(D.qualifying_board)} builders with a qualifying project, ${v(D.in_window_board)} are in their call window. The rest, by their group on the Allocation tab. Probably too late: the window has passed (plat or plan over 12 months old, or over half the homes started).</p>
<div class="drops">${D.drops.map(d=>`<div class="drop"><b>${v(d.count)}</b><span>${e(d.group)}</span><br><a href="#allocation">See them on Allocation →</a></div>`).join("")}</div>`:"";
if(!document.getElementById("s-drop").innerHTML)document.getElementById("s-drop").hidden=true;
const wk=C.rows.filter(r=>r.period!=="now");
document.getElementById("s-week").innerHTML=`<h2>Activity and outcomes</h2><p class="note">Rough builders this week, from the HubSpot history pull; outcomes month to date, from the Scoreboard.</p>
<div class="kpis">${wk.map(r=>`<div class="kpi"><div class="l">${e(r.stage)}</div><div class="v">${v(r.count)}</div><div class="s">${e(r.period)}</div></div>`).join("")}</div>`;
const H=D.history;
if(H.length<2){document.getElementById("s-wow").innerHTML=`<h2>Week over week</h2><div class="banner">This is the first table. The change from last Friday shows from the next Friday run.</div>`}
else{const P=H[H.length-2];const pv={};P.rows.forEach(r=>pv[r.stage]=r.count);
document.getElementById("s-wow").innerHTML=`<h2>Week over week</h2><p class="note">${dshort(C.date)} against ${dshort(P.date)}.</p><div class="tw"><table><thead><tr><th>Stage</th><th class="n">This Friday</th><th class="n">Last Friday</th><th class="n">Change</th></tr></thead><tbody>${C.rows.map(r=>{const a=r.count,b=pv[r.stage];const d=a==null||b==null?null:a-b;
return `<tr><td>${e(sh(r.stage))}</td><td class="n">${v(a)}</td><td class="n">${v(b)}</td><td class="n ${d>0?"up":d<0?"dn":""}">${d==null?NR:(d>0?"+":"")+d}</td></tr>`}).join("")}</tbody></table></div>`}
if(H.length>=3){const T=document.getElementById("s-trend");T.hidden=false;
T.innerHTML=`<h2>Trend</h2><p class="note">Each stage across Fridays.</p><div class="tw"><table><tbody>${C.rows.map(r=>{const ys=H.map(h=>(h.rows.find(x=>x.stage===r.stage)||{}).count).filter(y=>y!=null);
if(ys.length<2)return "";const lo=Math.min(...ys),hi=Math.max(...ys),sp=hi-lo||1;const pts=ys.map((y,i)=>`${(i*118/(ys.length-1)+1).toFixed(1)},${(26-(y-lo)*24/sp).toFixed(1)}`).join(" ");
return `<tr><td>${e(sh(r.stage))}</td><td><svg class="spark" viewBox="0 0 120 28" aria-hidden="true"><polyline fill="none" stroke="var(--accent)" stroke-width="2" points="${pts}"/></svg></td><td class="n">${v(ys[ys.length-1])}</td></tr>`}).join("")}</tbody></table></div>`}
}
}
</script>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    data = build(a.date)
    out = os.path.join(ROOT, "runs", a.date, "launch", "flow.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(PAGE.replace("__DATA__", json.dumps(data).replace("<", "\\u003c")))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
