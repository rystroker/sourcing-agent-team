#!/usr/bin/env python3 -I
"""Ryan's private Sourcing app: the four shared tabs plus Radar and GTM Strategist, which only Ryan has (Ryan,
2026-12-04: "go with A, but add the Radar as a Tab that only the GTM Strategist has"; "When I am in the GTM Dashboard,
and I click on the "Flow" tab ... I want to remain in the GTM Dash").

    python3 -I scripts/make_gtm_app.py --date 2026-12-04

Reads the same module pages as scripts/make_app.py (runs/<date>/launch/allocation.html, call-sheets/shared.html,
launch/scoreboard.html, launch/flow.html), so the four tabs carry the same numbers the reps see from the same run.
Adds two modules built here:
  radar  the Builder Stage Radar (dashboards/gtm-strategist/radar/: its page, scripts and the three data files frozen at
         24 Nov 2026), run through a small stand-in for the dashboard runtime (dash.data / calc / draw, d3 format/group/
         min/max), so the Radar's own code is unchanged;
  gtm    Ryan's decisions and the HubSpot Implementation list (the newest runs/<d>/gtm-decisions.json on or before
         the date, written by the Strategist each morning; the page says when it is not today's).
Writes runs/<date>/launch/gtm-app.html. make_app.py calls build() every time it writes app.html, so the two
always come from the same run (Ryan, 2026-12-04: "both dashboards should always be in lock step"). Published only to Ryan's private artifact; never to the shared app's link.
make_app.py is imported, not changed. Stdlib only.
"""
import argparse, collections, csv, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_app as A  # noqa: E402
import registry as REG  # noqa: E402

ROOT = A.ROOT
RADAR = os.path.join(ROOT, "dashboards", "gtm-strategist", "radar")
DECISIONS_DEFAULT = os.path.join(ROOT, "dashboards", "gtm-strategist", "v1.1", "decisions.json")

SHIM = r"""
const d3=(()=>{const loc=(v,o)=>(+v).toLocaleString("en-US",o);
const F={",":v=>loc(v,{maximumFractionDigits:6}),",.1f":v=>loc(v,{minimumFractionDigits:1,maximumFractionDigits:1}),
",.2f":v=>loc(v,{minimumFractionDigits:2,maximumFractionDigits:2}),".0%":v=>Math.round(+v*100)+"%"};
const ok=v=>v!=null&&!Number.isNaN(+v);
return {format:s=>{if(!F[s])throw new Error("d3.format "+s+" not in the Radar stand-in");return F[s]},
group:(a,f)=>{const m=new Map();for(const x of a){const k=f(x);if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m},
min:a=>{let r;for(const v of a)if(ok(v)&&(r===undefined||+v<r))r=+v;return r},
max:a=>{let r;for(const v of a)if(ok(v)&&(r===undefined||+v>r))r=+v;return r}}})();
const dash=(()=>{const SRC=__RADAR_DATA__,calcs={},cache={},draws={};
function data(id){if(id in SRC)return {status:"ok",data:SRC[id],columns:SRC[id].length?Object.keys(SRC[id][0]):[]};
if(id in calcs){if(!(id in cache)){const c=calcs[id];cache[id]=c.fn(...c.inputs.map(i=>data(i).data))}return {status:"ok",data:cache[id]}}
return {status:"missing",data:[]}}
function run(n){const f=draws[n];if(!f)return;document.querySelectorAll('[data-draw="'+n+'"]').forEach(el=>{try{f(el)}catch(e){console.error("Radar draw "+n,e)}})}
let t=0;const all=()=>Object.keys(draws).forEach(run);
window.addEventListener("resize",()=>{clearTimeout(t);t=setTimeout(()=>{if(APP.active==="radar")all()},120)});
return {data,calc:(id,o)=>{calcs[id]=o},draw:(n,f)=>{if(f)draws[n]=f;else run(n)},_all:all,colors:[],
params:()=>({}),setParams(){},resetParams(){},setLink(){},onData:f=>f()}})();
"""


TRIAGE_CSS = """
#triage{margin:0 0 18px}#triage .k-card{margin:0}
#triage .tg-bar{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:0 0 12px}
#triage .tg-rel{display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;margin-left:auto}#triage .tg-relb{background:var(--k-action);color:#FFFFFF;border-color:var(--k-action);font-weight:600}#triage .tg-relb:disabled{background:var(--k-surface);color:var(--k-text-2);border-color:var(--k-border)}#triage .tg-rel small{font-size:12px;color:var(--k-text-2)}#triage .tg-tally{font-size:13px;color:var(--k-text-2)}#triage .tg-tally b{font:600 15px var(--k-f-num);color:var(--k-text)}
#triage .tg-row td{vertical-align:top}#triage .tg-b{font-weight:600}#triage .tg-p{display:block;color:var(--k-text-2);font-size:12.5px}
#triage .tg-d{white-space:nowrap}#triage .tg-d small,#triage .tg-g small{display:block;color:var(--k-text-2);font-size:12px;white-space:normal}
#triage .tg-acts{display:flex;gap:4px;flex-wrap:nowrap}#triage .tg-acts .k-btn{min-height:30px;padding:0 9px;font-size:12px}
#triage .tg-acts .k-btn[data-v=Hold][aria-pressed=true],#triage .tg-acts .k-btn[data-v=Out][aria-pressed=true]{background:var(--k-neutral);border-color:var(--k-neutral)}
#triage .tg-more{background:var(--k-surface-2)}#triage .tg-more td{font-size:12.5px;color:var(--k-text-2)}#triage .tg-more b{color:var(--k-text)}
#triage .tg-tog{all:unset;cursor:pointer;color:var(--k-action);font-size:12px;font-weight:600}
#triage .tg-ci{display:inline-flex;align-items:center;gap:2px;margin-right:8px;color:var(--k-text-2);opacity:.7}#triage .tg-ci.on{color:var(--k-ok);opacity:1}#triage .tg-ci b{font-size:12px}#triage .tg-cis{display:inline-flex;gap:2px;margin:0 6px 0 0;align-items:center;vertical-align:middle}#triage .tg-cc{background:var(--k-surface-2)}#triage .tg-ck{display:inline-block;min-width:18px;font-weight:700;font-size:16px;text-align:center}#triage{--tg-pass:#067647;--tg-warn:#FDB022;--tg-warn-ink:#B54708}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) #triage{--tg-pass:#75E0A7;--tg-warn-ink:#FDB022}}:root[data-theme="dark"] #triage{--tg-pass:#75E0A7;--tg-warn-ink:#FDB022}#triage .tg-ck.ok{color:var(--tg-pass)}#triage .tg-1row>td.tg-co{white-space:normal;min-width:160px}#triage .tg-co>div{flex-wrap:wrap!important}#triage .tg-ck.bad{color:var(--k-bad)}#triage .k-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}#triage .tg-cil{display:inline;font-size:12px;color:var(--k-muted,inherit);margin:0 4px}#triage details.k-cn summary{cursor:pointer}
#triage .tg-flow{font:500 13px var(--k-f-body,Inter);margin-left:12px;white-space:nowrap}
#triage .tg-cov{position:relative;margin-left:auto;min-width:0;max-width:100%}#triage .tg-covc{display:inline-flex;align-items:center;gap:6px;max-width:100%;padding:3px 10px;border:1px solid var(--k-border);border-radius:var(--k-r-pill);font:600 12.5px var(--k-f-body);color:var(--k-text);background:var(--k-surface);list-style:none}#triage summary.tg-covc{cursor:pointer}#triage summary.tg-covc::-webkit-details-marker{display:none}#triage .tg-covc svg{flex:none}#triage .tg-covc.ok{color:var(--tg-pass);border-color:var(--tg-pass)}#triage .tg-covc.warn{border-color:var(--tg-warn);background:color-mix(in srgb,var(--tg-warn) 18%,var(--k-surface))}#triage .tg-covt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:min(70vw,640px)}#triage .tg-covc small{color:var(--k-action);font-weight:600}
#triage .tg-covp{position:absolute;right:0;top:calc(100% + 6px);z-index:20;width:max-content;max-width:min(92vw,900px);max-height:60vh;overflow:auto;background:var(--k-surface);border:1px solid var(--k-border-2);border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.18);padding:10px 14px;font-size:12.5px;text-align:left}#triage .tg-covp p{margin:0 0 6px;font-weight:600}#triage .tg-covp table{border-collapse:collapse}#triage .tg-covp th,#triage .tg-covp td{text-align:left;font-size:12.5px;line-height:17px;padding:4px 14px 4px 0;border-bottom:1px solid var(--k-border);vertical-align:top}
@media(max-width:700px){#triage .tg-cov{margin-left:0}#triage .tg-covp{position:static;width:auto;max-width:100%;margin-top:6px}#triage .tg-covp thead{display:none}#triage .tg-covp table,#triage .tg-covp tbody,#triage .tg-covp tr,#triage .tg-covp td{display:block}#triage .tg-covp tr{border-bottom:1px solid var(--k-border);padding:5px 0}#triage .tg-covp td{border:0;padding:0}#triage .tg-covp td:first-child{font-weight:600}}
#triage .tg-msg{font-size:12.5px;color:var(--k-text-2);margin:8px 0 0}
#triage tr.tg-done td{opacity:.55}
#triage tr.tg-gh td{background:var(--k-surface-2);border-top:2px solid var(--k-border)}
#triage .tg-ghi{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px}#triage .tg-ghi>b{font-size:14px}#triage .tg-ghi>span{color:var(--k-text-2);font-size:12.5px}
#triage .tg-ghi .k-btn{margin-left:auto}
/* Ryan, 2026-12-14: "each row should be 65% of the smallest row (height) across all rows ... shrink the approve / hold / not a fit
   buttons" (smallest was 34.5px, so 22px); "the check section columns need to be centered horizontally", headers Web, Loan, Contact,
   "all tightened as tight as Is comfortable". One line per row: Other's chips sit side by side */
#triage .tg-1row>td{padding:1px 8px 1px 0;height:22px;line-height:18px;vertical-align:middle}
#triage .tg-1row .tg-acts .k-btn,#triage .tg-1row .k-btn.k-sm{min-height:0;height:19px;padding:0 7px;font-size:11px;line-height:17px}
#triage th.tg-cc,#triage td.tg-cc{text-align:center;padding-left:6px;padding-right:6px}#triage .tg-1row>td.tg-co{white-space:nowrap;min-width:0}
#triage .tg-co>div{flex-wrap:nowrap!important}#triage .tg-1row .k-chip{padding:1px 6px;font-size:12px;line-height:16px}
#triage .tg-co small{display:inline-block;max-width:170px;overflow:hidden;text-overflow:ellipsis;vertical-align:middle;cursor:help}
#triage th:last-child,#triage .tg-1row>td:last-child{position:sticky;right:0;z-index:1;background:var(--k-surface);box-shadow:-6px 0 6px -6px rgba(0,0,0,.25)}#triage tr.tg-done>td:last-child{opacity:1}#triage tr.tg-done .tg-acts{opacity:.55}
/* Ryan, 2026-12-14: one look in every view: fixed column widths (Verify, Held, Needs contact, Needs email line up) */
#triage .tg-tlv{font:600 13px var(--k-f-num);font-variant-numeric:tabular-nums;cursor:help;border-bottom:1px dotted currentColor}#triage .tg-tl0{color:var(--tg-pass)}#triage .tg-tl1{color:var(--tg-warn-ink)}#triage .tg-tl2,#triage .tg-tl3,#triage .tg-tl4{color:var(--k-text-3)}#triage .tg-ty{display:inline-block;font:600 11px/16px var(--k-f-body);padding:1px 8px;border-radius:var(--k-r-pill);color:#fff}#triage .tg-ty-c{background:#4A5163;color:#FFFFFF}#triage .tg-ty-d{background:#E4E7EC;color:#111317}
#triage .tg-sort{all:unset;cursor:pointer;font:inherit;color:inherit;white-space:nowrap}#triage td.tg-os,#triage th:first-child{padding-right:16px}#triage .tg-sort:hover{color:var(--k-text)}#triage .tg-si{opacity:.45;font-size:10px}#triage th[aria-sort=ascending] .tg-si,#triage th[aria-sort=descending] .tg-si{opacity:1}#triage .tg-wt{color:var(--k-text-2);font-size:12px}#triage .tg-sort:focus-visible{outline:2px solid var(--k-action);outline-offset:2px;border-radius:2px}#triage th[aria-sort=ascending] .tg-sort,#triage th[aria-sort=descending] .tg-sort{color:var(--k-action)}
/* Ryan, 2026-12-18: "the column between contact and "your call" is not clear and cannot be seen": at 1,544px the sticky
   Your call column covered it. Later the same day the Open items column was removed (only leads past every gate show) */
#triage table.tg-fix{table-layout:fixed;min-width:1220px}
#triage th.tg-co,#triage td.tg-co{text-align:left}#triage table.tg-fix .tg-1row>td.tg-co{white-space:normal;overflow:visible}#triage .tg-co>div{flex-wrap:wrap!important;row-gap:2px}#triage td.tg-co .k-chip{white-space:normal;line-height:15px}#triage td.tg-co>div>span{max-width:100%}
#triage table.tg-fix .tg-1row>td{overflow:hidden;text-overflow:ellipsis}#triage table.tg-fix .tg-1row .tg-b{display:inline-flex;max-width:100%;min-width:0;gap:4px;align-items:center}#triage .tg-bn{overflow:hidden;text-overflow:ellipsis;min-width:0}#triage .tg-b a{flex:none}#triage table.tg-fix .tg-cis{white-space:nowrap}
#triage .tg-ck{font-size:14px;line-height:18px;min-width:14px}#triage .tg-ck svg{width:15px;height:13px;vertical-align:-1px}#triage .tg-ci svg{width:14px;height:14px}#triage .tg-cis,#triage .tg-ci{margin-right:2px}
#triage .tg-reqd,#triage .tg-reqd[disabled]{opacity:1;background:var(--k-neutral-soft);color:var(--k-text-2);border-color:var(--k-border);cursor:default}   /* Ryan, 2026-12-07: grey once requested */
#triage small.tg-on{color:var(--k-ok);font-weight:700}#triage small.tg-stay{color:var(--k-warn);font-weight:700}   /* Ryan, 2026-12-07: where an approved lead went */
#triage .tg-gb{font-size:13px;color:var(--k-text-2);display:flex;align-items:center;gap:6px}#triage .tg-gb select{font:inherit;color:var(--k-text);background:var(--k-surface);border:1px solid var(--k-border-2);border-radius:6px;min-height:32px;padding:0 8px}
"""

TRIAGE_JS = r"""
/* 2026-12-14: this Radar layout (one Checks column, 8 columns, grade as one word) was published to the GTM app at 19:42Z by
   a session that never pushed its code; ported here from the live page (Ryan via the trunk thread: "B", copy it so nothing
   is lost), with the phone/email icons folded into the Checks column. */
(function(){const T=__TRIAGE__,R=T.rows,root=document.getElementById("triage");if(!root)return;
const e=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
const did=k=>String(k).replace(/[^A-Za-z0-9_.~:@+-]/g,"_").slice(0,200);
/* D-108 (Ryan, 2026-12-23: "the cutoff for bringing in the manager is 85%"; "build the match picker today, don't wait"):
   a HubSpot company match under 0.85, or with no identity signal, waits for the sales manager's pick. One tap per builder:
   one of the top candidates, or Create new. Saved to the app's store (company_picks); the next run records it
   (scripts/company_match.py --apply) and the release links or creates. A pick can be changed until that run records it. */
const PK=T.picks||[];let CP={};
function pickHtml(){if(!PK.length)return "";const left=PK.filter(p=>!CP[p.b]).length;
return `<details class="tg-pk"><summary>Pick the HubSpot company <span>${left} of ${PK.length} waiting on the sales manager · tap to open</span></summary><p class="tg-pkh">The match is under 85% sure, so the sales manager chooses here. Tap the record that is this builder, or Create new.</p>${PK.map(p=>{const ch=CP[p.b]||"";
return `<div class="tg-pki"><div class="tg-pkb"><b>${e(p.b)}</b><small>${p.n} lead${p.n===1?"":"s"} · ${e(p.why)}</small></div><div class="tg-pkc">${p.c.map(c=>`<button type="button" class="tg-pkx" data-pick="${e(p.b)}" data-cid="${e(c[0])}" aria-pressed="${ch===c[0]}"><b>${e(c[1])}</b> <span class="tg-pks">${Math.round(c[2]*100)}% sure</span><small>${e([c[3],c[4]].filter(Boolean).join(" · "))}${c[5]?" · "+e(c[5]):""}</small></button><a class="k-link tg-pkl" href="${e(c[6])}" target="_blank" rel="noopener">Open in HubSpot</a>`).join("")}
<button type="button" class="tg-pkx tg-pkn" data-pick="${e(p.b)}" data-cid="new" aria-pressed="${ch==="new"}"><b>Create new</b><small>none of these is this builder</small></button></div></div>`}).join("")}</details>`}
/* Ryan, 2026-12-25 ("You've completely changed the format of the signal radar"): six pick cards filled four phone screens
   above the lead table. The block is one line, closed by default, and stays open while he picks */
function drawPicks(){const el=root.querySelector(".tg-picks");if(!el)return;const was=(el.querySelector("details.tg-pk")||{}).open;el.innerHTML=`<style>.tg-pk{border:1px solid var(--k-line,#ddd);border-radius:8px;padding:8px 12px;margin:0 0 12px}.tg-pk summary{cursor:pointer;font-weight:600;font-size:15px}.tg-pk summary span{font-weight:400;color:var(--k-text-2);font-size:13px;margin-left:6px}.tg-pk[open] summary{margin-bottom:4px}.tg-pkh{margin:0 0 8px;color:var(--k-text-2);font-size:13px}.tg-pki{display:flex;flex-wrap:wrap;gap:8px 16px;padding:8px 0;border-top:1px solid var(--k-line,#eee)}.tg-pkb{flex:1 1 220px;min-width:0}.tg-pkb small{display:block;color:var(--k-text-2)}.tg-pkc{display:flex;flex-wrap:wrap;gap:6px;align-items:flex-start;flex:2 1 420px}.tg-pkx{display:flex;flex-direction:column;align-items:flex-start;gap:2px;text-align:left;border:1px solid var(--k-line,#ccc);background:none;border-radius:6px;padding:6px 10px;font:inherit;cursor:pointer;max-width:340px}.tg-pkx small{color:var(--k-text-2);font-size:12px}.tg-pkx[aria-pressed=true]{border-color:var(--k-action);background:var(--k-action-soft)}.tg-pks{font-size:12px;color:var(--k-text-2)}.tg-pkl{font-size:12px;align-self:center;margin-right:8px}</style>${pickHtml()}`;const d=el.querySelector("details.tg-pk");if(d&&was)d.open=true}
/* Ryan, 2026-12-18: "I only need an approve button right now. remove the others." Hold / Not a fit stay in V so a call
   saved earlier still reads as Held / Not a fit in Opportunity Status; only Approve is drawn */
/* Ryan, 2026-12-18 ("there should be no open items showing in the signal radar. If the gates are followed, all checks
   should have already been run"; "remove the waiting column too. A"): the Radar shows only leads that passed every gate.
   Waiting on data moves to the background line; the Open items column is gone (otherCk stays for the hover helpers) */
const V={Approve:"Approve",Hold:"Hold",Out:"Not a fit"};
/* Ryan, 2026-12-06: "allow the ability to group by common stage or filiing"; the loan check is the next step, started by
   the Sales Manager per group ("Do not run a loan check yet"): a request is saved for Claude, nothing runs from the page */
const GB={window:["Filing",r=>r.window,r=>r.order],stage:["Stage on the upload",r=>r.stage||"not on record",r=>0],metro:["Market",r=>r.metro,r=>0],none:["No grouping",r=>"All leads",r=>0]};
let LIVE=[],D={},Q={},OV={},RES={},REL=null,DB=null,UID="",view="Approve",metro="",gb="none",open={},lim={},shut={sent:true};
try{D=JSON.parse(localStorage.getItem("triage")||"{}")||{}}catch(_){D={}}
function msg(t){const m=root.querySelector(".tg-msg");if(m)m.textContent=t}
function tone(k){return k==="Finished lots"?"ok":k==="Land development"?"neutral":"warn"}
function ltone(l){return /^CLEAR/i.test(l)?"ok":/LOAN IN PLACE|DROP/i.test(l)?"bad":/UNSURE|UNCLEAR|NO |ENTITY|address/i.test(l)?"warn":"neutral"}
/* Ryan, 2026-12-07: "once they are approved on the radar, kick them automatically to the loan check. Those that don't clear
   the loan check, keep them on the radar tab": Approve queues the loan check; CLEAR goes to Allocation on the next load */
/* Ryan, 2026-12-07: a plan-stage lead with no address or coordinates skips the loan check ("No address") until Keenan adds lat/long */
function loanOf(r){return r.loan&&r.loan!=="Not run"?r.loan:!r.site_known?"No address":Q[r.id]?"Requested":"Not run"}
function placeHtml(r){if(RES[r.id])return `<small class="tg-on" title="${e(RES[r.id])}">${e(RES[r.id])}</small>`;
if(r.placed==="Needs email"||r.placed==="Needs contact"||r.placed==="Needs HubSpot")return "";
if(D[r.id]!=="Approve"||!r.loan||r.loan==="Not run")return "";
if(r.placed==="Allocation")return `<small class="tg-on" title="On Allocation">On Allocation</small>`;
if(!/IN PLACE|DROP/i.test(r.loan))return `<small title="Goes to Allocation on the next load">Goes to Allocation on the next load</small>`;
return `<small class="tg-stay" title="Stays on the Signal Radar">Stays on the Signal Radar</small>`}
/* Ryan, 2026-12-14: "the web presence check should happen before the loan check. and we need to show that check in a column
   on the signal radar". Passed: the site it read. Held: the reason, and Release anyway (Ryan's review). Not checked: it runs
   when the lead is released. The release run decides; the page only shows it and saves Ryan's override. */
const WSRC={"hubspot domain":"company website in HubSpot","contact email":"company email on file","web lookup":"website found",
"known to us (HubSpot relationship)":"known to us in HubSpot"};
function webHtml(r){const w=r.wg||["wait","not checked yet",""],[st,why0,url]=w,ov=OV[r.id],why=WSRC[why0]||why0;
if(st==="pass"||ov)return Kit.chip(ov?"Passed (you released it)":"Passed","ok")+`<small>${url&&/^https:\/\//.test(url)?`<a class="k-link" href="${e(url)}" target="_blank" rel="noopener">${e(why)} ↗</a>`:e(why)}</small>`;
if(st==="hold")return Kit.chip("Needs review","warn")+`<small>${e(why.replace(/^web lookup: /,""))}${D[r.id]!=="Approve"?" · approve to release anyway":""}</small>`+(D[r.id]==="Approve"?`<button type="button" class="k-btn k-sm" data-ov="${e(r.id)}">Release anyway</button>`:"");
return Kit.chip("Not checked","neutral")+`<small>${why0.indexOf("personal email")>=0?"personal email only · ":""}checked when released</small>`}
/* Ryan, 2026-12-07 ("A"): leads that reached Allocation leave the working list for a collapsed "Sent to Allocation" group */
/* Ryan, 2026-12-14: "add a 'Needs Email' to these groups and put them there": approved leads waiting on a contact are their
   own views (Needs contact, Needs email), never pinned above the suggestions */
/* Ryan, 2026-12-15 (D-035): "before any qualified leads are released fully to the allocated pool, there needs to be a HubSpot
   check": a lead whose company, contact or Lead is not yet in HubSpot waits in its own view, Needs HubSpot */
const WAIT=["Needs contact","Needs email","Needs HubSpot"];
/* Ryan, 2026-12-15 ("align", "a"): the tabs come from the gate engine when it scored the leads (gate_step on the rows) */
const ENG=R.some(r=>r.gate_step);
const OFF=r=>r.placed==="Allocation"||WAIT.includes(r.placed);
/* Ryan, 2026-12-15 ("B"), then 2026-12-18 ("A"): one tab where Ryan makes a call (Ready for your approval); waiting on data, held by rule, waiting on a
   contact and waiting on HubSpot run in the background, one click away. "Only Elementix can provide emails or Contacts
   from raw leads (Ron or Keenan cannot)" */
const inView=(r,k)=>k==="Approve"&&RES[r.id]&&D[r.id]==="Approve"?false:k==="Contact"?r.placed==="Needs contact"||r.placed==="Needs email":WAIT.includes(k)?r.placed===k:r.suggest===k&&!OFF(r);
const FIXL={"Sales manager: pick the company":"Pick the company · Sales manager","Ryan: link or new":"Pick the company · Sales manager","Strategist":"HubSpot create · Strategist","Strategist (Mac)":"Sync on Ryan's Mac · Strategist","Ron item 17":"Owner rule · Ron (item 17)"};
function hsWait(r){const m=(r.hs_missing||[]).join(", "),f=r.placed_fix||"Strategist";
const dup=f.indexOf("Ryan")===0,mm=m.replace(/\blead\b/,"Lead");
return `${Kit.chip(FIXL[f]||f,dup?"bad":"warn")}<small class="tg-wt tg-hs" ${HV} title="${e((dup?"Missing: "+mm+". ":"")+(r.placed_why||""))}">${dup?"Possible duplicate in HubSpot":"Missing: "+e(mm||"records")}</small>`}
function rows(){return R.filter(r=>inView(r,view)&&(!metro||r.metro===metro))}
/* Ryan, 2026-12-08: "if there is no contact identified, it should go back to the Signal Radar holding tank": approved,
   loan checked, but no phone or email from Keenan's tab or the Elementix lookup. Leaves when a contact appears. */
/* Ryan, 2026-12-14: grade shows one word, the rest on hover; a Contact check column */
const gw=g=>{g=String(g||"").trim();if(!g)return "—";if(/^not graded/i.test(g))return "Ungraded";const w=g.split(/[\s:;,·]+/)[0];return w.charAt(0).toUpperCase()+w.slice(1)};
const ctOf=r=>r.placed==="Needs contact"?["None found","bad","Approved, but no phone or email from the lead upload or the contact lookup"]:r.placed==="Needs email"?["Phone only","warn","Phone found; no good email"]:r.phone&&r.email?["Phone + email","ok","Phone and email on the lead upload"]:r.phone?["Phone only","warn","Phone on the lead upload; no email"]:r.email?["Email only","warn","Email on the lead upload; no phone"]:["None","bad","No phone or email on the lead upload; the contact lookup runs at Release"];
const HV='style="cursor:help;border-bottom:1px dotted currentColor"';
/* Ryan, 2026-12-14: "just show checkbox for phone number and/or email - show an icon for each if passed". Booleans from
   facts.contact_state (Keenan's tab, HubSpot, the lookup ledger); never a number or an address on the page */
function conHtml(r){const c=r.contact||{},src=(c.src||[]).join(", ")||"none on record",
ic=(on,svg,lab)=>`<span class="tg-ci${on?" on":""}" role="img" aria-label="${lab}${on?" on record":" not on record"}" title="${lab}${on?" on record ("+e(src)+")":(lab==="Email"&&c.phone?": no good email":" not on record")}">${svg}${on?'<b aria-hidden="true">✓</b>':""}</span>`;
return ic(c.phone,'<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',"Phone")+
ic(c.email,'<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm0 4.2V18h16V8.2l-8 5-8-5zM4.6 6 12 10.6 19.4 6z"/></svg>',"Email")+(c.phone&&!c.email?'<small class="tg-cil">Phone only</small>':c.email&&!c.phone?'<small class="tg-cil">Email only</small>':"")}
/* Ryan, 2026-12-14 (via the trunk): "I want to see a column for each check, web presence, loan check and contact check.
   Each must show a green check or a red X, If the check was run". Then: "Only show 'no address' If Its a plat filing, a plan
   won't have an address. Show that In 'Other' checks. Highlight the Check Columns using the same color, all next to each
   other. If there Is no County Data, say 'No County Data' In other". Blank = not run; the detail is on hover. */
const ckOk=(tt)=>`<span class="tg-ck ok" role="img" tabindex="0" aria-label="Passed: ${e(tt)}" title="${e(tt)}">✓</span>`,
ckBad=(tt)=>`<span class="tg-ck bad" role="img" tabindex="0" aria-label="Failed: ${e(tt)}" title="${e(tt)}">✗</span>`,
ckWarn=(tt,pre="Unclear")=>`<span class="tg-ck warn" role="img" tabindex="0" aria-label="${pre}: ${e(tt)}" title="${e(tt)}"><svg viewBox="0 0 20 18" width="18" height="16" aria-hidden="true"><path d="M1.5 1.5h17L10 16.5z" fill="var(--tg-warn)" stroke="var(--tg-warn-ink)" stroke-width="1.5" stroke-linejoin="round"/></svg></span>`,
ckNo=(tt)=>`<span class="tg-ck no" title="${e(tt)}"><span class="k-sr">Not run: ${e(tt)}</span></span>`;
const isPlat=r=>/^plat/i.test(r.window||"")||/^plat/i.test(r.stage||"");
/* UX Lead, 2026-12-22 (D-091; Ryan: status "via check marks, yield signs"): a check that never ran shows the yield sign in its
   own column (HubSpot read-back and any check with no column: in Your call), so it never looks like a pass */
const UNC={web:/web/i,loan:/loan screen/i,contact:/contact/i};
function unrun(r,col){const h=(r.unrun||[]).filter(([c])=>col==="call"?!Object.values(UNC).some(x=>x.test(c)):UNC[col].test(c));
return h.length?ckWarn(h.map(([c,o])=>c.charAt(0).toUpperCase()+c.slice(1)+" not run yet · owner: "+o).join("; "),"Not run"):""}
function webCk(r){if(unrun(r,"web"))return unrun(r,"web");const w=r.wg||["wait","",""],why=WSRC[w[1]]||w[1]||"";
/* Ryan, 2026-12-21: passed without proof they build homes: a yield sign, never the clean check mark */
if(r.bf)return ckWarn("Homebuilder not confirmed ("+r.bf.missing+"). "+r.bf.evidence.charAt(0).toUpperCase()+r.bf.evidence.slice(1)+". "+(w[0]==="hold"&&!OV[r.id]?"Release still holds it until you press Release anyway.":"Passes this check so a rep can confirm."),"Check");
if(!String(r.builder||"").trim())return ckNo("No builder name on the lead upload: nothing to look up");
if(w[0]==="pass")return ckOk("Passed: "+why);
if(w[0]==="hold")return ckBad("Needs review: "+String(why).replace(/^web lookup: /,"")+(OV[r.id]?" · Released anyway by you":""));
if(/^checked/.test(why))return ckWarn("No site of its own found. Approve only if you know them.","Check");
return ckNo("Not checked yet")}
/* Loan: CLEAR, ENTITY MATCH and LOAN INTEL pass (they release the lead today); LOAN IN PLACE fails (it holds the lead).
   UNCLEAR shows a yellow yield sign (Ryan, 2026-12-14: "Yellow Yield Sign"); approved, it releases to the Pool's Priority UNCLEAR group (load_approved.py).
   NO ADDRESS and NO DATA are not a result: blank here, the reason in Other */
function loanCk(r){if(unrun(r,"loan"))return unrun(r,"loan");const l=loanOf(r),d=r.loan_detail||r.loan_note||"";
if(/^(CLEAR|ENTITY|LOAN INTEL)/i.test(l))return ckOk(l+(d?" · "+d:""));
if(/UNCLEAR|UNSURE/i.test(l))return ckWarn(l+(d?" · "+d:""));
if(/LOAN IN PLACE|DROP/i.test(l))return ckBad(l+(d?" · "+d:""));
return ckNo(l==="Requested"?"Loan check requested":/NO DATA/i.test(l)?"No county mortgage data":/address/i.test(l)?"No address to check":"Not run yet; runs at Release")}
/* Contact: passed = a phone or email on record (icons show which); failed = the lookup ran and found none */
const conTip=r=>{const c=r.contact||{},gc=r.gate_contact||[];return c.phone&&c.email?"Phone and email on record":c.phone?"Phone only, no good email":c.email?"Email only, no phone":gc[0]==="pass"?gc[1]:r.placed==="Needs contact"?(r.looked===false?"Contact lookup not run yet":"Looked up: no usable contact"):"Not checked yet"},
otherTip=r=>{const d=document.createElement("div");d.innerHTML=otherCk(r);return [...d.querySelectorAll(".k-chip,small")].map(x=>x.textContent.trim()).filter(Boolean).join(" · ")};
function conCk(r){if(unrun(r,"contact"))return unrun(r,"contact");const c=r.contact||{};
/* Ryan, 2026-12-14 ("a"): phone only or email only is a yellow yield sign, not a pass, so Needs email matches its group */
if(c.phone&&c.email)return `<span class="tg-cis">${ckOk("Phone and email on record")}${conHtml(r).replace(/<b aria-hidden="true">✓<\/b>/g,"")}</span>`;
if(c.phone||c.email)return `<span class="tg-cis">${ckWarn(c.phone?"Phone only, no good email":"Email only, no phone","Check")}${conHtml(r).replace(/<b aria-hidden="true">✓<\/b>/g,"")}</span>`;
const gc=r.gate_contact||[];if(gc[0]==="pass")return ckOk(gc[1]==="a HubSpot contact"?"Contact on file in HubSpot":gc[1]==="found by the paid lookup (Elementix)"?"Found by the paid lookup (Elementix)":gc[1]);
if(r.placed==="Needs contact"&&r.looked!==false)return ckBad("No usable contact from the lead upload, HubSpot or the paid contact lookup");
if(r.placed==="Needs contact")return ckNo("No contact on file; the contact lookup has not run");
return ckNo("Not checked yet; the contact lookup runs at Release")}
/* UX Lead, 2026-12-14: Other's chips are short labels; the full reason is on hover */
const SHORT={"lot count not on record":"No lot count","builder not on record":"No builder","not a home-building project":"Not homebuilding","already building":"Already building"};
const shortCk=c=>{const k=String(c).replace(/\s*\(.*$/,"").replace(/:.*$/,"").trim();return SHORT[k.toLowerCase()]||(k.length>20?k.slice(0,18)+"…":k)};
function otherCk(r){const P=[],l=loanOf(r),w=r.wg||["wait","",""],t=(x,y,tt)=>P.push(`<span title="${e(tt||"")}" style="cursor:help">${Kit.chip(x,y)}</span>`);
/* Ryan, 2026-12-16: "make the Approve button read "Approved ✓" when pressed" (press again to undo) */
/* Ryan, 2026-12-15 ("align"): what the gate engine says this lead is held at or waiting on, first in the row */
const GN={timely:"Timely",homebuilder:"Homebuilder",project:"Project",not_financed:"Not financed",theirs:"Owns the land"},gn=s=>String(s).split(/,\s*/).map(k=>GN[k]||k).join(", ");
if(r.gate_why&&r.suggest==="Hold")t("Held: "+gn(String(r.gate_step||"").replace(/^held: /,"")),"bad",r.gate_why);
else if(r.gate_why&&r.suggest==="Verify")t("Waiting: "+gn(String(r.gate_why).replace(/^waiting on /,"")),"neutral",r.gate_why);
if(/address/i.test(l)&&isPlat(r))t("No address","warn","Plat filing with no address or coordinates on record; the loan check can't run until a lead upload carries them");
if(/NO DATA/i.test(l))t("No County Data","neutral","This county has no mortgage records; the loan check can't run");
(r.checks||[]).filter(c=>!/no contact|address|lot count not on record/i.test(c)).forEach(c=>t(shortCk(c),"warn",c));
/* Ryan, 2026-12-14 ("a"): show what a "Clear path" lead is waiting on and who clears it, not the verdict; lot count is the Lots column.
   Ryan, 2026-12-15: "nothing should be waiting on Keenan": Claude clears every fix */
if(r.verify==="Clear path"){const FX={BUILDER_UNCONFIRMED:"Confirm builder · Claude",LOAN_UNCLEAR:"Read loan · Strategist",PRODUCT_OR_STAGE:"Confirm stage · Claude",NO_DATE:"Date filing · Claude"},fx=String(r.verify_fixes||"").split("; ");
String(r.verify_codes||"").split(";").forEach((c,k)=>{if(FX[c])t(FX[c],"warn",fx[k]||c)})}
else if(r.verify&&r.verify!=="Approve")t("Verify: "+r.verify,r.verify==="Reconsider"?"bad":"warn",r.verify_fixes||"");
const ov=w[0]==="hold"&&D[r.id]==="Approve"&&!OV[r.id]?`<button type="button" class="k-btn k-sm" data-ov="${e(r.id)}">Release anyway</button>`:"";
return (P.length?`<div style="display:inline-flex;flex-wrap:nowrap;gap:4px">${P.join("")}</div>`:"")+ov+placeHtml(r)}
/* Ryan, 2026-12-14: "add a first column for each section called Opportunity Status", then "a": where the lead is on the
   Radar. New (no call yet) · Approved (waiting for Release) · Released (the release run has it) · Needs email / Needs contact
   (approved, waiting on a contact) · Needs HubSpot (D-035: company, contact or Lead not yet in HubSpot) · On Allocation · Held · Not a fit */
function osOf(r){if(r.placed==="Allocation")return ["On Allocation","ok"];if(r.placed==="Needs email")return ["Needs email","warn"];
if(r.placed==="Needs contact")return ["Needs contact","warn"];if(r.placed==="Needs HubSpot")return ["Needs HubSpot","warn"];const d=D[r.id]||"";if(d==="Approve")return RES[r.id]?["Released","ok"]:Q[r.id]?["Release queued","ok"]:["Approved","ok"];
if(d==="Hold")return ["Held","neutral"];if(d==="Out")return ["Not a fit","bad"];return ["New","neutral"]}
/* Ryan, 2026-12-14: "Timeline": days to the financing need (+X ahead, -X past), then Construction or Development; the hover
   says it is an estimate. Green 0 to +lead days (the calling window), amber up to lead days past, grey otherwise */
const TLW=__TLW__;
const tlBand=v=>v==null?4:v>=0&&v<=TLW?0:v<0&&v>=-TLW?1:v>TLW?2:3;
/* Ryan, 2026-12-18: "the signal radar should only have one row per lead. remove the second rows that show the detail":
   the stage-and-Timely line (2026-12-17) moves from its own row to this cell's hover */
function tlHtml(r){const t=r.tl||[null,"",""],v=t[0],b=tlBand(v),tip=[t[2],r.tl_line].filter(Boolean).join(" · ");
return `<span class="tg-tlv tg-tl${b}" tabindex="0" role="img" aria-label="${e((v==null?(t[3]||"No date"):(v>=0?v+" days to the financing need":(-v)+" days past the financing need"))+" ("+t[1]+"). "+tip)}" title="${e(tip)}">${v==null?(t[3]?`<small style="display:inline-block;white-space:normal;line-height:1.15;font-size:11.5px">${e(t[3])}</small>`:"—"):(v>0?"+":v<0?"−":"")+Math.abs(v)}</span>`}
/* Ryan, 2026-12-14: "split the Project Type from the Timeline, and make it a label with a color": Construction (plat, blue) or
   Development (plan, purple), the call sheets' plat / plan colors. Ryan, 2026-12-15 (comment: "change the color of these labels
   to two different shades of grey"; "A"): Construction dark grey with white text, Development light grey with dark text */
const typeHtml=r=>{const t=(r.tl||[])[1]||"";return t?`<span class="tg-ty tg-ty-${t==="Construction"?"c":"d"}">${e(t)}</span>`:"—"};
const osHtml=r=>{const[t,tone]=osOf(r);return Kit.chip(t,tone)};
/* Ryan, 2026-12-18: "remove the grade column" (the grade stays in the data; only the column is gone) */
function rowHtml(r){const d=D[r.id]||"",hs=r.hubspot_url&&/^https:\/\//.test(r.hubspot_url);return `<tr class="tg-row tg-1row${d?" tg-done":""}"><td class="tg-os">${osHtml(r)}</td><td title="${e(r.builder)}${r.builder_basis?" · "+e(r.builder_basis):""}"><span class="tg-b"><span class="tg-bn">${e(r.builder)}</span>${hs?`<a class="k-link" href="${e(r.hubspot_url)}" target="_blank" rel="noopener" title="Open in HubSpot">↗</a>`:""}</span></td><td class="tg-1" title="${e(r.project)}${r.address&&r.address!==r.project?" · "+e(r.address):""}${r.source?" · Source: "+e(r.source):""}">${e(r.project||r.address||"—")}</td>
<td>${e(r.metro)}</td><td class="tg-tl">${tlHtml(r)}</td><td>${typeHtml(r)}</td><td class="n">${r.lots===""?`<span title="Lot count not on record" style="cursor:help">?</span>`:String(r.lots_source||"").indexOf("our")===0?`<span title="From our research, not the county record" style="cursor:help">${e(r.lots)}</span>`:e(r.lots)}</td>
<td class="tg-cc">${webCk(r)}</td><td class="tg-cc">${loanCk(r)}</td><td class="tg-cc" title="${e(unrun(r,"contact")?"":conTip(r))}">${conCk(r)}</td>
<td>${unrun(r,"call")}${r.placed==="Needs HubSpot"?hsWait(r):r.placed==="Needs contact"||r.placed==="Needs email"?`<small class="tg-wt" title="${r.placed==="Needs email"?"Phone only: no good email":r.looked===false?"The contact lookup has not run yet":"The contact lookup ran: no usable phone or email"}">${r.placed==="Needs email"?"No email":r.looked===false?"Not looked up":"None usable"}</small>`:inView(r,"Verify")?`<small class="tg-wt">Gate open</small>`:`<div class="tg-acts">${["Approve"].map(v=>`<button type="button" class="k-btn" data-id="${e(r.id)}" data-v="${v}" aria-pressed="${d===v}"${d===v&&v==="Approve"?' title="Approved: press to undo"':""}>${d===v&&v==="Approve"?"Approved ✓":V[v]}</button>`).join("")}</div>`}</td></tr>
${false?`<tr class="tg-more"><td colspan="11"><b>Market:</b> ${e(r.metro)} / ${e(r.county)} · <b>Why now:</b> ${e(r.window)}${r.date_label?" ("+e(r.date_label)+")":""} · <b>Grade:</b> ${e(r.grade||"not graded")}${r.grade_reason?" ("+e(r.grade_reason)+")":""}${(r.checks||[]).length?` · <b>Our checks:</b> ${e(r.checks.join("; "))}`:""}${r.verify?` · <b>Verify:</b> ${e(r.verify)}${r.verify_fixes?" ("+e(r.verify_fixes)+")":""}`:""} · <b>Address:</b> ${e(r.address||"not on record")} · <b>Stage on the upload:</b> ${e(r.stage||"not on record")} · <b>Builder:</b> ${e(r.builder_confidence)}${r.builder_basis?" ("+e(r.builder_basis)+")":""}${r.plat_owner?` · <b>Plat:</b> ${e(r.plat_owner)}`:""} · <b>New to our list:</b> ${e(r.new_to_list||"not said")}${r.on_call_sheet?` · <b>Call sheet:</b> ${e(r.on_call_sheet)}`:""}${r.in_rough?` · <b>In ${e(r.in_rough)}'s Rough</b>`:""} · <b>Contact:</b> ${r.phone?"phone":r.email?"email":"none on the lead upload"} · <b>Source:</b> ${e(r.source)}${r.loaded_on?` · loaded ${e(r.loaded_on)}`:""}${r.loan_detail?`<br><b>Loan check:</b> ${e(r.loan_detail)}`:""}</td></tr>`:""}`}
/* Ryan, 2026-12-07: "Once projects have been approved to Allocation, there's no need to show them in the Radar Signal tab"; the record is the progress log on the GTM Strategist tab */
function sentHtml(){return "";const S=R.filter(r=>r.placed==="Allocation");if(!S.length)return "";const c=!!shut.sent;
return `<tr class="tg-gh"><td colspan="11"><div class="tg-ghi"><button type="button" class="tg-tog" data-shut="sent" aria-expanded="${!c}">${c?"Show":"Hide"}</button><b>Sent to Allocation</b><span>${S.length} lead${S.length===1?"":"s"} · approved; the Loan check column shows each one's status</span></div></td></tr>`+(c?"":S.map(rowHtml).join(""))}
/* Ryan, 2026-12-09: "lets just have a Approval Release button on that Signal Radar page". The page queues the release
   (db loan_requests, kind "release"); Ryan, 2026-12-14 (D-029): the button starts the on-demand "Radar release" run (the
   hourly Publisher was retired 2026-12-11); it runs the web check, the loan check, the contact lookup and
   the load to Allocation, then marks it done. Call sheets still change only in the morning. */
/* Ryan, 2026-12-17 ("why does it say release 5 approvals"): Release counts only approvals on rows the gates still pass;
   an approval on a project now held at a gate (or already with a rep) never counts and never releases */
const pend=()=>R.filter(r=>D[r.id]==="Approve"&&!OFF(r)&&r.suggest==="Approve"&&!RES[r.id]).map(r=>r.id);
const hm=t=>{try{return new Date(t).toLocaleTimeString("en-US",{hour:"numeric",minute:"2-digit",timeZone:"America/New_York"})}catch(_){return ""}};
/* Ryan, 2026-12-14 (D-029): "Release button launches the run, morning run as backstop". The button saves the release, then
   starts the on-demand task "Radar release" through the Claude Code Remote connector (as Ryan). If that cannot start, the
   release waits for the 6:02 am run, and the page says so. The run writes its result lines back to this doc. */
const TASK=T.task||"";let FIRE="";
async function fireRun(docId){if(!TASK){FIRE="morning";draw();return}
try{const m=window.claude&&window.claude.use?await window.claude.use("mcp"):null;if(!m){FIRE="morning";draw();return}
await m.callTool("Claude Code Remote","fire_trigger",{trigger_id:TASK,text:"Release doc "+docId});FIRE="started";draw()}
catch(er){const c=(er&&er.code)||"";FIRE=c==="server_unavailable"||c==="upstream_error"||c==="cancelled"?"unsure":"morning";
if(c==="approval_required")msg("Allow the Release run on this page, then press Release again. Otherwise it runs at 6:02 am on the next weekday.");
else if(c==="server_not_connected"||c==="needs_reauth")msg("The Release run can't start from this page (Settings → Connectors). It runs at 6:02 am on the next weekday.");
draw()}}
function relHtml(){const n=pend().length,q=REL&&(REL.status==="requested"||REL.status==="running");
const st=REL&&REL.status==="running"?`Running since ${e(hm(REL.started_at||REL.at))} ET · results appear here when it finishes`:
REL&&REL.status==="requested"?`Saved ${e(hm(REL.at))} ET · `+(FIRE==="started"?"running now (about 15 min)":FIRE==="unsure"?"the run may have started; this line updates when it does":"runs at 6:02 am on the next weekday (the morning run)"):
REL&&REL.status==="done"?`Released ${e(hm(REL.done_at||REL.at))} ET${REL.result?" · "+e(REL.result):""}`:
REL&&REL.status==="blocked"?`Stopped ${e(hm(REL.done_at||REL.at))} ET${REL.result?" · "+e(REL.result):""}`:"";
const old=REL&&(REL.status==="done"||REL.status==="blocked")&&Date.now()-new Date(REL.done_at||REL.at).getTime()>12*3600e3;
/* Ryan, 2026-12-23 ("make approve one click today, don't wait"; D-107): Approve starts the release by itself; this button shows only
   when an approval did not start (a retry), and a release line older than 12 hours is not shown */
if(!q&&!n&&(!st||old))return "";if(old&&!q)return `<span class="tg-rel"><button type="button" class="k-btn tg-relb" data-rel="1">Retry release (${n})</button></span>`;
return `<span class="tg-rel">${q?`<button type="button" class="k-btn tg-relb" data-rel="1" disabled>${REL.status==="running"?"Release running":"Release saved"}</button>`:n?`<button type="button" class="k-btn tg-relb" data-rel="1">Retry release (${n})</button>`:""}${st?`<small>${st}</small>`:""}</span>`}
/* Ryan, 2026-12-14: "allow the ability to sort by each column": a header click sorts the rows inside every group by what the
   column shows; again reverses; a third click returns to the triage order. Checks sort pass, unclear, fail; blanks (not run, not on record) always last */
const COLS=[["Opportunity Status"],["Builder"],["Project / address"],["Market"],["Timeline","","Days to the estimated financing need: + ahead, − past (hover a number for its basis)"],["Project type"],["Lots","n"],["Web","tg-cc","Web presence check"],["Loan","tg-cc","Loan check"],["Contact","tg-cc","Contact check"],["Your call"]];
let SRT={c:4,d:1};   /* default: Timeline, calling window first (Ryan, 2026-12-14) */
function sortKey(r,i){const lab=COLS[i][0];if(lab==="Timeline"){const v=(r.tl||[])[0];return v==null?null:tlBand(v)*1e5+Math.abs(v)}if(lab==="Date")return r.date||null;if(lab==="Lots")return +r.lots>0?+r.lots:null;
const t=document.createElement("tbody");t.innerHTML=rowHtml(r);const c=t.rows[0]&&t.rows[0].cells[i];if(!c)return "";
if(/tg-cc/.test(c.className)&&lab!=="Open items"){const k=c.querySelector(".tg-ck");return !k?null:k.classList.contains("ok")?0:k.classList.contains("warn")?1:k.classList.contains("bad")?2:null}
if(lab==="Your call"){const p=c.querySelector("[aria-pressed=true]");return (p?p.textContent:c.textContent||"").trim().toLowerCase()||null}
return (c.textContent||"").trim().toLowerCase()||null}
function sortRows(a){if(SRT.c<0)return a;const K=new Map(a.map(r=>[r.id,sortKey(r,SRT.c)]));
return a.slice().sort((x,y)=>{const p=K.get(x.id),q=K.get(y.id);if(p==null||q==null)return (p==null)-(q==null);return (p<q?-1:p>q?1:0)*SRT.d})}
/* Ryan, 2026-12-25 ("You've completely changed the format of the signal radar"): with auto-Pool nothing waits for an
   approval, so the page opened on an empty list. Until he taps a view it opens on the first list that has leads */
let autoView=true;
function draw(){if(autoView){const v=["Approve","Needs HubSpot","Contact","Verify","Hold"].find(k=>R.some(r=>inView(r,k)));if(v)view=v}
drawPicks();const all=R.filter(r=>!OFF(r)).length,dec=k=>R.filter(r=>D[r.id]===k&&!OFF(r)).length;
const mets=[...new Set(R.filter(r=>inView(r,view)).map(r=>r.metro))].sort();
const L=rows(),[gl,gk,go]=GB[gb],G=new Map();L.forEach(r=>{const k=gk(r);if(!G.has(k))G.set(k,{o:go(r),rows:[]});G.get(k).rows.push(r)});G.forEach(g=>{g.rows=sortRows(g.rows)});
const groups=[...G.entries()].sort((a,b)=>a[1].o-b[1].o||b[1].rows.length-a[1].rows.length||String(a[0]).localeCompare(b[0]));
const body=groups.map(([k,g])=>{const n=lim[view+gb+k]||25,run=g.rows.filter(r=>r.loan&&r.loan!=="Not run").length,req=g.rows.filter(r=>loanOf(r)==="Requested").length,todo=g.rows.filter(r=>loanOf(r)==="Not run");
const sk=view+gb+k,closed=!!shut[sk];
return (gb==="none"?"":`<tr class="tg-gh"><td colspan="11"><div class="tg-ghi"><button type="button" class="tg-tog" data-shut="${e(sk)}" aria-expanded="${!closed}">${closed?"Show":"Hide"}</button><b>${e(k)}</b><span>${g.rows.length} lead${g.rows.length===1?"":"s"}</span>
${req?`<button type="button" class="k-btn k-sm tg-reqd" disabled>Loan check requested (${req})</button>`:""}</div></td></tr>`)+
(closed&&gb!=="none"?"":g.rows.slice(0,n).map(rowHtml).join("")+(g.rows.length>n?`<tr><td colspan="11"><button type="button" class="k-btn k-sm" data-lim="${e(sk)}">Show all ${g.rows.length}</button></td></tr>`:""))}).join("");
root.querySelector(".tg-body").innerHTML=`<style>.tg-bg{display:inline-flex;flex-wrap:wrap;align-items:baseline;gap:4px}.tg-bgl{border:0;background:none;padding:2px 4px;border-radius:4px;font:inherit;color:var(--k-text-2);cursor:pointer}.tg-bgl:hover{color:var(--k-action);text-decoration:underline}.tg-bgl[aria-pressed=true]{color:var(--k-text);background:var(--k-action-soft)}.tg-bgl small{font-size:12px}.tg-1row>td{white-space:nowrap;vertical-align:middle}.tg-1row .tg-b{display:inline-block;max-width:220px;overflow:hidden;text-overflow:ellipsis;vertical-align:middle}.tg-1row>td.tg-1{max-width:240px;overflow:hidden;text-overflow:ellipsis;cursor:help}.tg-1row small{display:inline;margin-left:6px}.tg-1row .tg-acts{display:inline-flex;flex-wrap:nowrap;gap:4px}.tg-1row td .tg-hs{display:block;margin:2px 0 0;white-space:normal}</style><div class="tg-bar"><div class="k-seg" role="group" aria-label="Your call">${["Approve"].map((k,i)=>`<button type="button" data-view="${k}" aria-pressed="${view===k}">${k==="Approve"?(ENG?(T.auto_pool?"Moving to Pool":"Ready for your approval"):"Suggest approve"):(ENG?"Waiting on data":"Verify first")}<span>${R.filter(r=>inView(r,k)).length}</span></button>`).join("")}</div>
<div class="k-seg" role="group" aria-label="Market"><button type="button" data-metro="" aria-pressed="${!metro}">All</button>${mets.map(m=>`<button type="button" data-metro="${e(m)}" aria-pressed="${metro===m}">${e(m)}</button>`).join("")}</div>
<label class="tg-gb">Group by <select data-gb="1">${Object.keys(GB).map(k=>`<option value="${k}"${gb===k?" selected":""}>${GB[k][0]}</option>`).join("")}</select></label>
<span class="tg-tally tg-bg">In the background: ${[["Verify","waiting on data","a gate still open"],["Contact","waiting on a contact","phone or email missing"],["Needs HubSpot","waiting on HubSpot","Strategist"],["Hold",ENG?"held at a gate":"held by rule","review"]].map(([k,l,w])=>`<button type="button" class="tg-bgl" data-view="${k}" aria-pressed="${view===k}"><b>${R.filter(r=>inView(r,k)).length}</b> ${l} <small>(${w})</small></button>`).join(" · ")}${dec("Out")?` · <b>${dec("Out")}</b> not a fit`:""}</span>${relHtml()}</div>
<div class="k-tw"><table class="k-table tg-fix"><colgroup><col style="width:122px"><col style="width:240px"><col style="width:240px"><col style="width:80px"><col style="width:76px"><col style="width:108px"><col style="width:44px"><col style="width:44px"><col style="width:44px"><col style="width:130px"><col style="width:92px"></colgroup><thead><tr>${COLS.map(([lab,cls,tip],i)=>`<th${cls?` class="${cls}"`:""} aria-sort="${SRT.c===i?(SRT.d>0?"ascending":"descending"):"none"}"><button type="button" class="tg-sort" data-sort="${i}"${tip?` title="${tip}"`:""}>${lab}<span aria-hidden="true" class="tg-si">${SRT.c===i?(SRT.d>0?" ▲":" ▼"):" ⇅"}</span></button></th>`).join("")}</tr></thead><tbody>
${body||`<tr><td colspan="11">${view==="Needs HubSpot"?"None waiting on HubSpot.":view==="Contact"?"None waiting on a contact.":view==="Approve"?`No lead has passed every gate yet. ${R.filter(r=>inView(r,"Verify")).length} waiting on data are in the background line.`:"No leads here."}</td></tr>`}${sentHtml()}</tbody></table></div>`;}
root.addEventListener("change",ev=>{if(ev.target.dataset.gb){gb=ev.target.value;draw()}});
root.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;
if(b.dataset.pick){const bd=b.dataset.pick,cid=b.dataset.cid,p=PK.find(x=>x.b===bd)||{c:[]},c=p.c.find(x=>x[0]===cid);if(!DB){msg("A pick needs the saved store, which is not available here; tell Claude in chat instead.");return}
const was=CP[bd];CP[bd]=cid;draw();DB.collection("company_picks").doc(did("pick-"+bd)).set({builder:bd,choice:cid,name:c?c[1]:"",score:c?c[2]:null,at:new Date().toISOString(),by:UID})
.then(()=>msg(cid==="new"?`${bd}: a new HubSpot company will be created at the next run.`:`${bd}: linked to ${c?c[1]:cid} at the next run.`))
.catch(er=>{if(was)CP[bd]=was;else delete CP[bd];draw();msg("The pick was not saved ("+((er&&er.code)||"error")+").")});return}
if(b.dataset.sort!=null){const i=+b.dataset.sort;SRT=SRT.c!==i?{c:i,d:1}:SRT.d>0?{c:i,d:-1}:{c:4,d:1};draw();return}
if(b.dataset.view){autoView=false;view=b.dataset.view;metro="";draw();return}if(b.dataset.metro!=null&&!b.dataset.v){metro=b.dataset.metro;draw();return}
if(b.dataset.lim){lim[b.dataset.lim]=1e9;draw();return}if(b.dataset.shut){shut[b.dataset.shut]=!shut[b.dataset.shut];draw();return}
if(b.dataset.open){open[b.dataset.open]=!open[b.dataset.open];draw();return}
if(b.dataset.rel){startRelease();return}
if(b.dataset.req!=null){const k=b.dataset.req,gk=GB[gb][1],ids=rows().filter(r=>gk(r)===k&&loanOf(r)==="Not run").map(r=>r.id);if(!ids.length)return;
if(!DB){msg("A loan check request needs the saved store, which is not available here; tell Claude in chat instead.");return}
const at=new Date().toISOString();ids.forEach(i=>Q[i]=at);draw();
DB.collection("loan_requests").doc(did(gb+"-"+k+"-"+at)).set({group_by:GB[gb][0],group:k,view,metro:metro||"All",ids,at,by:UID,status:"requested"})
.then(()=>msg(`Loan check requested for ${ids.length} lead${ids.length===1?"":"s"} (${k}). Claude runs it on your word and the results fill this column.`))
.catch(er=>{ids.forEach(i=>delete Q[i]);draw();msg("The request was not saved ("+((er&&er.code)||"error")+").")});return}
if(b.dataset.ov){const id=b.dataset.ov,r=R.find(x=>x.id===id)||{};if(!DB){msg("Releasing after review needs the saved store; tell Claude in chat instead.");return}
OV[id]=1;draw();DB.collection("triage").doc(did(id)).set({id,decision:"Approve",override:"web",builder:r.builder||"",project:r.project||"",at:new Date().toISOString(),by:UID})
.then(()=>{msg(`${r.builder||"Lead"}: released after your web review. Its checks start in 20 seconds.`);clearTimeout(RT);RT=setTimeout(startRelease,20000)}).catch(er=>{delete OV[id];draw();msg("Not saved ("+((er&&er.code)||"error")+").")});return}
if(b.dataset.v){const id=b.dataset.id,v=D[id]===b.dataset.v?"":b.dataset.v;if(v)D[id]=v;else delete D[id];try{localStorage.setItem("triage",JSON.stringify(D))}catch(_){}draw();
const r=R.find(x=>x.id===id)||{},at=new Date().toISOString();if(DB){DB.collection("triage").doc(did(id)).set({id,decision:v,builder:r.builder||"",project:r.project||"",at,by:UID}).catch(er=>msg("A choice was not saved ("+((er&&er.code)||"error")+"); it stays in this browser."));
/* Ryan, 2026-12-23 (D-107, "make approve one click today"): Approve alone starts the release; approvals made within 20 s go in one run */
if(v==="Approve"){clearTimeout(RT);RT=setTimeout(startRelease,20000);msg(`Approved: ${r.builder||"lead"}. Its release starts in 20 seconds (web, loan, contact, HubSpot, Allocation); click Approve again to undo before then.`)}}}});
let RT=0;function startRelease(){RT=0;const ids=pend();if(!ids.length)return;if(!DB){msg("Releasing needs the saved store, which is not available here; tell Claude in chat instead.");return}
const same=LIVE.find(x=>x.ids.slice().sort().join()===ids.slice().sort().join());if(same){msg("These leads are already being released (started "+hm(same.started_at||same.at)+" ET). Results show here when it finishes.");return}
const at=new Date().toISOString(),docId=did("release-"+at);REL={kind:"release",status:"requested",at,ids};FIRE="";draw();
DB.collection("loan_requests").doc(docId).set({kind:"release",group_by:"Release",group:"Release",ids,at,by:UID,status:"requested",via:"approve"})
.then(()=>{msg(`Release started for ${ids.length} approved lead${ids.length===1?"":"s"}: web presence check, loan check, contact, HubSpot, Allocation.`);return fireRun(docId)})
.catch(er=>{REL=null;draw();msg("The release was not saved ("+((er&&er.code)||"error")+"). Press Retry release.")})}
/* Ryan, 2026-12-18 ("A"): the Radar always opens on Ready for your approval, even when it is empty (was: Verify first) */
draw();
(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db){msg("Choices are saved in this browser only. Loan check requests need the saved store.");return}
try{const u=await c.use("user");UID=u?((await u.id())||""):""}catch(_){}
const t=setTimeout(()=>msg("Saved choices have not loaded yet."),10000);DB=db;
db.collection("triage").onSnapshot(sn=>{clearTimeout(t);D={};OV={};sn.docs.forEach(d=>{const x=d.data()||{};if(typeof x.id==="string"&&x.decision in V)D[x.id]=x.decision;if(typeof x.id==="string"&&x.override==="web")OV[x.id]=1});
draw();msg("")},
er=>{clearTimeout(t);msg("Saved choices are unavailable ("+((er&&er.code)||"error")+"); choices stay in this browser.")});
db.collection("company_picks").onSnapshot(sn=>{CP={};sn.docs.forEach(d=>{const x=d.data()||{};if(typeof x.builder==="string"&&typeof x.choice==="string")CP[x.builder]=x.choice});draw()},()=>{});
db.collection("loan_requests").onSnapshot(sn=>{Q={};REL=null;LIVE=[];sn.docs.forEach(d=>{const x=d.data()||{};if(x.kind==="release"&&(x.status==="requested"||x.status==="running")&&Array.isArray(x.ids)&&Date.now()-Date.parse(x.started_at||x.at||0)<36e5)LIVE.push(x);if(x.status==="requested"&&Array.isArray(x.ids))x.ids.forEach(i=>{if(typeof i==="string")Q[i]=x.at||"1"});
if(x.kind==="release"&&x.results&&typeof x.results==="object")Object.keys(x.results).forEach(k=>{if(typeof x.results[k]==="string")RES[k]=x.results[k].slice(0,120)});
if(x.kind==="release"&&typeof x.at==="string"&&(!REL||x.at>REL.at))REL={status:String(x.status||""),at:x.at,started_at:typeof x.started_at==="string"?x.started_at:"",done_at:typeof x.done_at==="string"?x.done_at:"",result:typeof x.result==="string"?x.result.slice(0,200):""}});draw()},()=>{})}catch(_){msg("Choices are saved in this browser only.")}})();
})();
"""


def company_picks(date):
    """The HubSpot company matches waiting on the sales manager (D-108; Ryan, 2026-12-23: "the cutoff for bringing in the
    manager is 85%"; "build the match picker today, don't wait"): runs/<d>/company-picks.json (scripts/company_match.py)."""
    p = os.path.join(ROOT, "runs", date, "company-picks.json")
    if not os.path.exists(p):
        return []
    return [{"b": x["builder"], "why": x.get("why", ""), "n": len(x.get("lead_ids") or []),
             "c": [[c["company_id"], c["name"], c["score"], c.get("owner", ""), c.get("state", ""), "; ".join(c.get("facts") or []), c.get("url", "")]
                   for c in x.get("candidates") or []]} for x in json.load(open(p, encoding="utf-8")).get("picks", [])]


def timeline(r, date, timing=None):
    """Ryan, 2026-12-14: "a column representing 'days to financing' need. use '+X' for days so, and '-X' for days past. then
    we state Construction or Development", named "Timeline", with a hover that says it is an estimate. Days from today to the
    estimated financing need. One timing per lead (Ryan, 2026-12-23: "go ahead and fix the timeline"; audit F34): the gate's
    own timing (gates.json row "timing", facts.financing_need) when given; the Radar row's date only when the gate has none.
    -> [days or None, "Construction" | "Development", basis text]."""
    import datetime as _dt
    import facts as F
    lab = (r.get("date_label") or r.get("stage") or "")
    t = timing or F.financing_need(lab, (r.get("date") or "")[:10])
    if not t:
        loan = "Construction" if lab.lower().startswith("plat") else "Development"
        return [None, loan, f"No filing date on record ({lab or 'filing not on record'})"]
    if not t.get("need_on"):   # no financing estimate by rule; the cell shows the dated fact the gate has (Garman Ponder,
        # 2026-12-23: "Lots bought 11-24", not a blank), never an invented date
        short = f'{t["label"]} {t["date"][5:10]}' if t.get("label") and (t.get("date") or "")[:10].count("-") == 2 else ""
        return [None, t["kind"], t["basis"], short]
    days = (_dt.date.fromisoformat(t["need_on"]) - _dt.date.fromisoformat(date)).days
    return [days, t["kind"], t["basis"]]


def _ago(d, today):
    """'40 days' under 3 months, else '61 mo'."""
    n = (today - d).days
    return f"{n} days" if n < 90 else f"{n // 30} mo"


def timeline_line(r, timely_why, sheet, plat_on, date):
    """Ryan, 2026-12-17 ("the timeline is unclear on the 19 that are currently shown in the ready for approval"): one plain
    line per Radar row: the stage and its date (est. when extrapolated), then why the Timely gate decided as it did.
    Presentation only: Keenan's sheet row the gates read (gates.sheet_rows) and the gate's own reason."""
    import datetime as _dt
    today = _dt.date.fromisoformat(date)
    D = lambda v: _dt.date.fromisoformat(v[:10]) if re.match(r"\d{4}-\d{2}-\d{2}", v or "") else None
    if sheet:
        key = ((sheet.get("site_code") or "").strip(), (sheet.get("builder") or "").strip())
        pr = D((plat_on or {}).get(key, "")) or D(sheet.get("plat_recorded_on"))
        est = " est." if "estimat" in (sheet.get("plat_source") or "").lower() else ""
        rv, es = D(sheet.get("plat_review_on")), D(sheet.get("entered_stage_on"))
        stg = (sheet.get("stage") or "").split(",")[0].strip() or "Stage"
        if pr:
            head = f"Plat recorded {pr.isoformat()}{est} ({_ago(pr, today)})"
        elif rv:
            head = f"Plat in review {rv.isoformat()} ({_ago(rv, today)})"
        elif es:
            head = f"{stg} since {es.isoformat()} ({_ago(es, today)}); plat date not on record"
        else:
            head = f"{stg}; no stage date on record"
    else:
        d = D(r.get("date"))
        lab = r.get("date_label") or r.get("stage") or "Filed"
        est = " est." if r.get("date_estimated") or "est" in str(r.get("date") or "") else ""
        head = f"{lab} {d.isoformat()}{est} ({_ago(d, today)})" if d else f"{lab}: no date on record"
    w = str(timely_why or "")
    m = re.match(r"active on the county record: (.+?) (\d{4}-\d{2}-\d{2})", w)
    if m:
        return f"{head} · latest activity: {m.group(1)} {m.group(2)} ({(today - D(m.group(2))).days} days ago) → Timely by activity (D-065)"
    if w.startswith("in window"):
        return f"{head} · {w}"
    return f"{head} · Timely: {w}" if w else head


def explorer_radar_rows(t, date):
    """One door (Ryan, 2026-12-16, "combines all together into 1"): every never-allocated call-list project the engine has
    not held joins the Radar's rows, shaped as a lead, so "Ready for your approval" carries its Approve button (the click is
    keyed on cl:<site_code>|<builder>, or pl:... for a Projects & land row the call list does not carry; the engine's id). Returns {lead id or cl id: Signal Explorer row} for the caller."""
    import signal_explorer as SE
    rows = SE.load(date)
    by = {}
    for x in rows:
        for i in (x.get("lead_ids") or "").split() + [x.get("approve_id") or ""]:
            if i:
                by[i] = x
    have = {r["id"] for r in t["rows"]}
    for x in rows:
        i, st = x.get("approve_id") or "", x.get("step") or ""
        if (not i.startswith(("cl:", "pl:")) or i in have or x.get("lead_ids") or x.get("allocated") != "none"
                or not st or st.startswith("held")):
            continue
        plat = "plat" in (x.get("stage") or "").lower()
        hs = x.get("company_id") or ""
        t["rows"].append({"id": i, "tab": "call list", "builder": x["builder"], "project": x.get("project", ""), "county": x.get("county", ""),
                          "metro": x.get("metro", ""), "kind": "Finished lots" if plat else "Land development", "order": x.get("rank", ""),
                          "window": f"{x.get('stage', '')}, in the window", "stage": x.get("stage", ""), "date": x.get("filed", ""),
                          "date_label": "Plat recorded" if plat else "Plan filed", "lots": x.get("lots", ""), "builder_id": x.get("builder_id", ""),
                          "hubspot_id": hs, "hubspot_url": f"https://app.hubspot.com/contacts/20687613/record/0-2/{hs}" if hs else "",
                          "source": ("Call List (Projects & land), ranked " + (x.get("rank") or "-")) if i.startswith("cl:")
                          else "Projects & land (not on the Call List: " + (x.get("prioritizer") or "not scored") + ")", "checks": [], "suggest": "Verify",
                          "loan": "CLEAR" if "not_financed+" in (x.get("gate_sig") or "") else "", "placed": "", "hs_missing": [],
                          "new_to_list": "", "site_known": True, "contact": {}})
    return by


def coverage_state(date, root=ROOT):
    """scripts/coverage.py's count for the Radar (D-091). Not counted, or behind the gate run: said, never shown as all clear.
    Older files without ladder, alert or runs: those parts are empty."""
    import coverage as CV
    run = os.path.join(root, "runs", date)
    if CV.stale(date, root):
        return {"counted": False, "rows": [], "alert": [], "rechecks": [], "amber": False}
    c = json.load(open(os.path.join(run, "coverage.json"), encoding="utf-8"))
    L = c.get("ladder") or {}
    late = {u.get("id") for k in ("push", "amber") for u in L.get(k) or []}
    rows = []
    for u in c.get("unrun") or []:
        runs, h = u.get("runs"), CV.hours(u.get("since"), c.get("counted_at")) if u.get("since") else None
        age = [] if h is None else ["under 1 h" if h < 1 else f"{round(h)} h"]
        how = " · ".join([f"{runs} run{'s' if runs != 1 else ''}"] * bool(runs) + age) or "—"
        rows.append({**u, "how": how, "late": u.get("id") in late})
    rows.sort(key=lambda u: not u["late"])
    return {"counted": True, "rows": rows, "alert": c.get("alert") or [], "rechecks": c.get("rechecks_due") or [],
            "amber": bool(late)}


def coverage_chip(c):
    """One chip beside the Radar title: every lead checked, N checks not run (with which), or not counted yet."""
    x = lambda v: html.escape(str(v or ""), quote=True)
    sign = ('<svg viewBox="0 0 20 18" width="15" height="13" aria-hidden="true"><path d="M1.5 1.5h17L10 16.5z" fill="var(--tg-warn)" '
            'stroke="var(--tg-warn-ink)" stroke-width="1.5" stroke-linejoin="round"/></svg>')
    if not c["counted"]:
        return (f'<span class="tg-cov"><span class="tg-covc" title="The count has not run since the latest lead checks. '
                f'Owner: Strategist.">{sign}Lead checks not counted yet</span></span>')
    n = sum(len(u.get("checks") or []) for u in c["rows"])
    if not n and not c["alert"]:
        return '<span class="tg-cov"><span class="tg-covc ok"><b aria-hidden="true">✓</b>Every lead checked</span></span>'
    cap = lambda v: v[:1].upper() + v[1:]
    count = f"{n} check{'s' if n != 1 else ''} not run"
    label = " · ".join([cap(a) for a in c["alert"][:1]] + ([count] if n else []))
    items = [(u.get("builder") or "(no builder)", u.get("project"), cap(", ".join(u.get("checks") or [])), u.get("owner"), u["how"])
             for u in c["rows"]]
    items += [(r.get("builder") or "(no builder)", r.get("project"), "Loan re-check overdue", "Builder Prioritization (Elementix)", "—")
              for r in c["rechecks"]]
    tip = "&#10;".join(x(" · ".join(str(v or "") for v in i)) for i in items)
    body = "".join("<tr>" + "".join(f"<td>{x(v)}</td>" for v in i) + "</tr>" for i in items)
    more = "".join(f"<p>{x(cap(a))}</p>" for a in c["alert"])
    return (f'<details class="tg-cov"><summary class="tg-covc{" warn" if c["amber"] or c["alert"] else ""}" title="{tip}">{sign}'
            f'<span class="tg-covt">{x(label)}</span><small>Show</small></summary><div class="tg-covp">{more}<table><thead><tr>'
            '<th>Builder</th><th>Project</th><th>Check</th><th>Owner</th><th>Not run for</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div></details>')


def plain_rows(rows):
    """Ryan, 2026-12-25 ("B."): the Radar names no person as a source or a fixer. A run file or research note written before
    the change still holds the old words; they are reworded here, on the page's copy only (nothing stored is rewritten).
    The contact source code "Keenan" (facts.contact_state) is shown as "the lead upload"."""
    import facts as F

    def walk(v):
        if isinstance(v, str):
            return F.plain_words(v)
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        return v
    for r in rows:
        r.update(walk(dict(r)))
        c = r.get("contact")
        if c and c.get("src"):
            r["contact"] = {**c, "src": ["the lead upload" if s == "Keenan" else s for s in c["src"]]}


def triage_section(date):
    """Ryan, 2026-12-06: Keenan's new leads are triaged on the Radar before any reaches Allocation."""
    import glob
    found = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "lead-triage.json")) if x.split(os.sep)[-2] <= date)
    if not found:
        return "", ""
    t = json.load(open(found[-1], encoding="utf-8"))
    c = t["counts"]
    SEX = explorer_radar_rows(t, date)
    import facts as F   # Ryan, 2026-12-10: no website (freemail only) sorts last inside each group, flagged NO WEBSITE; never a gate
    _wl = F.web_lookups()
    _bf = F.builder_flags(date)
    _gp = os.path.join(ROOT, "runs", date, "gates.json")   # F34: the gate's timing, one per lead
    _GT = {g["id"]: g.get("timing") for g in json.load(open(_gp, encoding="utf-8")).get("rows", [])} if os.path.exists(_gp) else {}
    for r in t["rows"]:
        if F.bkey(r.get("builder", "")) in _bf:
            r["bf"] = _bf[F.bkey(r.get("builder", ""))]
        r["web"] = F.web_presence(r.get("builder", ""), r.get("hubspot_id") or None, date)[0]
        # Ryan, 2026-12-14: "we need to show that check in a column on the signal radar" (web presence, before the loan check)
        r["wg"] = list(F.web_gate(r.get("builder", ""), r.get("hubspot_id") or None, date, _wl))
        r["tl"] = timeline(r, date, _GT.get(r["id"]))
    t["rows"].sort(key=lambda r: F.web_last(r["web"]))   # stable: the triage order is kept inside each group
    # Ryan, 2026-12-15 ("align": "I want to use the Lead Gates as my 'working' optimization report while I improve the Signal
    # Radar as the actual workflow"; "a"): the Radar's tabs come from the gate engine (runs/<d>/gates.json) when rules
    # intake.gate_engine.radar is "engine": Ready for your approval / Waiting on data / Held at a gate. The old triage call
    # is kept as suggest_triage; a lead the engine has not scored keeps it.
    ge = F.RULES["intake"].get("gate_engine") or {}
    gp = os.path.join(ROOT, "runs", date, "gates.json")
    if ge.get("radar") == "engine" and os.path.exists(gp):
        import ledger_view as LV   # D-067: the step is the Project Ledger's, never computed here
        G = {g["id"]: g for g in LV.rows(date, json.load(open(gp, encoding="utf-8")).get("rows", []))}
        import gates as GT
        SR = {GT.pl_id(x): x for x in GT.sheet_rows(date)}
        _po = F.plat_dates()
        for r in t["rows"]:
            g = G.get(r["id"])
            if not g:
                continue
            r["tl_line"] = timeline_line(r, ((g.get("gates") or {}).get("timely") or {}).get("why", ""), SR.get(r["id"]), _po, date)
            st = g.get("step", "")
            r["suggest_triage"], r["gate_step"] = r.get("suggest"), st
            gg = g.get("gates") or {}
            # Ryan, 2026-12-17 ("I don't see all checks complete"): the Loan and Contact columns read the engine's own checks
            cg = gg.get("contact_on_file") or {}
            # whether the paid lookup actually ran, so the row never says "found none" for a lead never looked up
            r["looked"] = str((gg.get("paid_lookup") or {}).get("why", "")).startswith("lookup done")
            if cg.get("result"):
                r["gate_contact"] = [cg.get("result", ""), cg.get("why", "")]
            nf = gg.get("not_financed") or {}
            nw = str(nf.get("why", ""))
            if r.get("tab") == "call list" and nf.get("result"):   # a Projects & land / Call List row: its loan is the engine's
                r["loan"] = ("LOAN INTEL" if "LOAN INTEL" in nw else "NO ADDRESS" if "NO ADDRESS" in nw else
                             "NO DATA" if "no mortgage records" in nw or "NO DATA" in nw else "CLEAR" if nf["result"] == "pass" else
                             "LOAN IN PLACE" if nf["result"] == "held" and "not run" not in nw else
                             "UNCLEAR" if re.search(r"unclear|unsure", nw, re.I) else "")
                if r["loan"] == "CLEAR" and "UNCLEAR" in nw:
                    r["loan"] = "UNCLEAR"
                r["loan_detail"] = nw
            if st == "your approval":
                r["suggest"] = "Approve"
            elif st == "Needs contact" and r.get("placed") not in ("Allocation", "Needs email", "Needs HubSpot"):
                # CLAUDE.md: "Still no contact -> the Signal Radar 'Needs contact' group, not Allocation"
                r["placed"] = "Needs contact"
            elif st == "Needs HubSpot" and r.get("placed") not in ("Allocation", "Needs contact", "Needs email"):
                # Ryan, 2026-12-16: an approved lead no longer sits in Ready with an Approve button; it waits for HubSpot
                r["placed"] = "Needs HubSpot"
                if not r.get("hs_missing"):
                    w_ = str(((g.get("gates") or {}).get("hubspot") or {}).get("why", ""))
                    m_ = [x.strip() for x in w_.split(":", 1)[-1].split(",") if x.strip()] if ":" in w_ else []
                    r["hs_missing"] = [x for x in m_ if x != "not read back yet"] or ["company, contact and Lead (made at the next Release)"]
            elif st.startswith("held"):
                r["suggest"] = "Hold"
                k = st.split(": ", 1)[-1]
                r["gate_why"] = ((g.get("gates") or {}).get(k) or {}).get("why", "")
            elif st.startswith("waiting"):
                r["suggest"] = "Verify"
                r["gate_why"] = st
    for r in t["rows"]:
        # Ryan, 2026-12-16: "Do not treat those separtely unless they've already been allocated to a rep either currently or
        # in the past": a project allocated to a rep is never queued for approval again; it shows where it is
        x = SEX.get(r["id"])
        if x and x.get("allocated") not in (None, "", "none"):
            r["suggest"], r["gate_why"], r["allocated"] = "Hold", f"{x['status']}: already allocated (rep history kept, not re-queued)", x["allocated"]
    if ge.get("radar") == "engine" and os.path.exists(gp):   # what the Radar shows, for check_run views_agree (D-067)
        # per project, not per row: a Ready row stands for every engine id the Signal Explorer folded into it
        rdy = set()
        for r in t["rows"]:
            if r.get("suggest") == "Approve":
                rdy |= {r["id"]} | {i for i in ((SEX.get(r["id"]) or {}).get("engine_ids") or "").split(";") if i}
        shown = [r for r in t["rows"] if r["id"] in G]
        LV.record(date, "Signal Radar", {"ready": len({i for i in rdy if (G.get(i) or {}).get("step") == "your approval"}),
                                         "step_mismatch": sum(1 for r in shown if r.get("gate_step") and r["gate_step"] != G[r["id"]]["step"]),
                                         "rules_hash": LV.stamp(date)[1], "as_of": LV.stamp(date)[0]})
    cov = coverage_state(date)
    nr = {u.get("id"): u for u in cov["rows"]}
    for r in t["rows"]:   # a Radar row stands for every engine id folded into it
        ids = [r["id"]] + str((SEX.get(r["id"]) or {}).get("engine_ids") or "").split(";")
        miss = {k: (nr[i].get("owner") or "not on record") for i in ids if i in nr for k in nr[i].get("checks") or []}
        if miss:
            import coverage as CV
            r["unrun"] = [[k, CV.OWNER.get(k) or o] for k, o in miss.items()]
    # Ryan, 2026-12-18: the top area said "Leads to triage · 308 from Keenan"; "remove "how it works"". The 308 is in the
    # background line (held, waiting); the title names the tab
    head = (f'<section id="triage" aria-label="Leads to triage"><div class="k-card"><div class="k-ch"><h2>Signal Radar <a class="k-link tg-flow" href="#flow">Flow: pipeline detail →</a></h2>'
            f'{coverage_chip(cov)}</div>'
            '<div class="tg-picks"></div><div class="tg-body"></div><p class="tg-msg"></p></div></section>')
    rt = os.path.join(ROOT, "reference", "release-task.json")   # the on-demand task the Release button starts (D-029)
    task = (json.load(open(rt, encoding="utf-8")).get("trigger_id") or "") if os.path.exists(rt) else ""
    plain_rows(t["rows"])
    js = TRIAGE_JS.replace("__TLW__", str(int(F.RULES["call_window"]["lead_days"]))).replace("__TRIAGE__", json.dumps({"rows": t["rows"], "counts": c, "task": task, "picks": company_picks(date), "auto_pool": AUTO_POOL}, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd"))   # Keenan's sheet has lost characters (U+FFFD); kept, escaped
    return head, js


LIVE_NUM = {"months_in_stage", "acres", "lots", "homes_permitted", "homes_sold", "lat", "lon", "outline_acres",
            "builder_projects_in_list", "builder_projects_10_75", "days_since_signal", "signals_last_6mo",
            "lots_bought_last_6mo", "site_home_permits_last_6mo", "site_home_sales_last_6mo", "loans_last_2y",
            "loan_amount", "loan_term_months", "builder_loans_in_county_since_2024_06"}
LIVE_FLOAT = {"acres", "lat", "lon", "months_in_stage", "outline_acres"}


def live_projects(date=None):
    """Signal Explorer's Projects view (Keenan, 2026-12-14): the sheet's "consolidated projects list" tab, and only
    its rows (Keenan, "A"), copied by scripts/import_consolidated.py to data/sheet-<d>/consolidated.csv. The newest
    copy on or before the run date is used. row_id = row order in that copy (the tab itself is sorted by project)."""
    import csv, glob
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??"))
                   if os.path.exists(os.path.join(d, "consolidated.csv")) and (not date or os.path.basename(d) <= f"sheet-{date}"))
    if not snaps:
        return [], [{"snapshot": "", "rows": 0}]
    rows = []
    with open(os.path.join(snaps[-1], "consolidated.csv"), newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            row = {"row_id": i + 1}
            for k, v in r.items():
                v = (v or "").strip()
                if not v:
                    continue   # blank cells are left out; the page reads a missing key as blank
                if k in LIVE_NUM:
                    try:
                        v = float(v.replace(",", "").replace("$", ""))
                        v = int(v) if v.is_integer() and k not in LIVE_FLOAT else v
                    except ValueError:
                        pass
                row[k] = v
            rows.append(row)
    # the sheet's HubSpot links can name a record HubSpot has since merged away (The Reserve At Smith Circle, 2026-12-14):
    # point them at the surviving record (registry.merged_ids, HubSpot's own list), as check_run card_link requires
    gone = REG.merged_ids()
    for row in rows:
        for k in ("in_hubspot", "hubspot_company_id", "hubspot_record_id", "company_id"):
            v = row.get(k)
            if isinstance(v, str) and gone:
                row[k] = re.sub(r"\d{6,}", lambda m: gone.get(m.group(0), m.group(0)), v)
    import project_status as PS   # Keenan, 2026-12-14: which projects are already allocated, assigned or ruled out
    review, review_src = PS.apply(rows, date)
    try:
        merged = json.load(open(os.path.join(snaps[-1], "consolidated-meta.json"), encoding="utf-8")).get("duplicates_merged", 0)
    except (OSError, ValueError):
        merged = 0
    return rows, [{"snapshot": os.path.basename(snaps[-1])[6:], "rows": len(rows), "merged": merged,
                   "review": review, "review_src": review_src,
                   "loan_checked": sum(1 for r in rows if r.get("loan_check"))}]


def pack_columns(rows):
    """Column by column, about a third of the bytes of one object per row: a column filled on most rows is a
    list with null for blanks; a sparse one is [row gaps, values]. A column with few distinct values sends each
    once and the rows carry its index. LIVE_UNPACK turns it back into one object per row in the page."""
    out, n = [], len(rows)
    for k in sorted({k for r in rows for k in r}):
        vals = [r.get(k) for r in rows]
        filled = [(i, v) for i, v in enumerate(vals) if v is not None]
        uniq = sorted({json.dumps(v) for _, v in filled})
        U = None
        if len(uniq) < len(filled) / 3:
            d = {u: j for j, u in enumerate(uniq)}
            U = [json.loads(u) for u in uniq]
            enc = lambda v: d[json.dumps(v)]
        else:
            enc = lambda v: v
        if len(filled) > n / 2:
            out.append([k, "d", U, [None if v is None else enc(v) for v in vals]])
        else:
            idx = [i for i, _ in filled]
            gaps = idx[:1] + [b - a for a, b in zip(idx, idx[1:])]
            out.append([k, "s", U, [gaps, [enc(v) for _, v in filled]]])
    return json.dumps(out, separators=(",", ":"))


LIVE_UNPACK = ("((n,E)=>{const R=Array.from({length:n},()=>({}));for(const[k,t,U,b]of E){const f=U?(j)=>U[j]:(v)=>v;"
               "if(t==='d')b.forEach((v,i)=>{if(v!==null)R[i][k]=f(v)});else{let i=0;b[0].forEach((g,j)=>{i+=g;R[i][k]=f(b[1][j])})}}return R})")


# Ryan, 2026-12-17 ("you destroyed the formatting on the Signal Explorer when you merged the underlying data"; then "the most
# recent tab was showing a projects tab as well as a builder tab", "A"): Keenan's Radar leads the tab again with its
# Builders | Projects switch, and the Projects view is the one combined list (D-053), in the Radar's own look (bx.css)
SX_CSS = ("#sx-one .gbox{max-height:max(560px,calc(100vh - 300px))}#sx-one table.bxg{width:100%;min-width:1080px}"
          "#sx-one .bxg tbody tr{cursor:default}#sx-one .bxg td.src{color:var(--muted);font-size:12px}"
          "#sx-one .bxg td .pill{display:inline-block;max-width:100%;overflow:hidden;text-overflow:ellipsis;vertical-align:middle}"
          "#sx-one .bxg th[data-k]:after{content:attr(data-o);color:var(--accent);margin-left:4px}"
          "#radar.v-p #f-age,#radar.v-p #f-stage,#radar.v-p .tog:has(#f-sold),#radar.v-p .chip[data-metro=Dallas],#radar.v-p #metros .chip .n{display:none!important}"
          "@media(max-width:700px){#sx-one table.bxg{min-width:900px}}"
          "#sx-bld .gbox{max-height:max(560px,calc(100vh - 300px))}#sx-bld table.bxg{width:100%;min-width:760px}"
          "#sx-bld .bxg tbody tr[data-b]:hover td{background:color-mix(in srgb,var(--accent) 8%,transparent)}"
          "#sx-bld .bxg th[data-k]{cursor:pointer}#sx-bld .bxg th[data-k]:after{content:attr(data-o);color:var(--accent);margin-left:4px}"
          "#radar.v-lb #f-hs,#radar.v-lb #f-owner,#radar.v-lb #f-conf,#radar.v-lb .tog:has(#f-inv),#radar.v-lb .tog:has(#f-excl){display:none!important}"
          "#sx-one .bxg tbody tr[data-i]{cursor:pointer}#sx-one .sx-r{font-weight:600;margin-right:4px}"
          "#sx-one .sx-pass{color:var(--accent)}#sx-one .sx-held{color:var(--debt)}#sx-one .sx-flag,#sx-one .sx-unknown{color:var(--warn)}")

# The one list's expanded row (Keenan, 2026-12-17): the old Projects grid's full record (app.js liveDetail, via window.BXLive)
# under the one file's own facts and the gate path; D-053's status replaces the record's older Status section
SX_DETAIL_JS = ("const RES={pass:'Pass',held:'Held',flag:'Check this',unknown:'Not on record'};"
                "function sxDetail(td,i){const [rid,path,facts,src,more]=X[i]||[0,[],[],[],[]],L=window.BXLive;let p=null;"
                "if(rid&&L){const m=L.model();if(m.status==='ok')p=m.projects.find(r=>r.row_id===rid)||null}"
                "if(p){L.detail(p,td);td.querySelectorAll('.pd-sec h4').forEach(h=>{if(h.textContent==='Status')h.parentNode.remove()})}"
                "else td.innerHTML='<div class=\"pd\"><div class=\"pd-grid\"></div></div>';"
                "const sec=(t,it)=>it.length?`<div class=\"pd-sec\"><h4>${E(t)}</h4><dl>${it.map(([a,v])=>`<dt>${E(a)}</dt><dd>${v}</dd>`).join('')}</dl></div>`:'';"
                "let h=sec('Where it stands',facts.map(([a,v])=>[a,E(v)]))+sec('Path to the Pool',path.map(([l,r,w])=>[l,`<span class=\"sx-r sx-${E(r)}\">${E(RES[r]||r)}</span>${E(w)}`]));"
                "if(src.length)h+=sec('From '+src[0],src[1].map(([a,v])=>[a,E(v)]));(more||[]).forEach(([t,it])=>{h+=sec(t,it.map(([a,v])=>[a,E(v)]))});"
                "const lc=path.some(r=>r[0]==='4 Not financed'&&!/not run|not checked|NO ADDRESS/.test(r[2]));"   # 53 of these carry the gates' own loan check
                "if(!p)h=`<p class=\"muted pd-nol\">${lc?'No full date history':'No loan check or full date history'}: this project is not on the consolidated projects list${src.length?'. Its record from '+E(src[0])+' is below':''}${lc?'. Its loan check is under Path to the Pool':''}.</p>`+h;"
                "td.querySelector('.pd-grid').insertAdjacentHTML('afterbegin',h)}")


# ledger_view.lead_status groups, as the All Leads filter and All Builders columns name them (Ryan, 2026-12-18)
# Ryan, 2026-12-23 (Job 1; fixes.auto_pool): a lead that passes every gate goes to the Allocation Pool by rule, no Approve click
AUTO_POOL = bool((json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8")).get("fixes", {}).get("auto_pool") or {}).get("on"))
LEAD_GROUP = {"held": "Held at a gate", "waiting": "Waiting on data", "ready": "Ready for your approval", "needs": "Needs contact or HubSpot",
              "pool": "In the Pool", "with a rep now": "With a rep now", "with a rep before": "With a rep before"}


def status_group(x):
    """The Explorer's status filter: where a project is on the one path (or with which rep)."""
    st, a = x.get("step") or "", x.get("allocated") or "none"
    return ("With a rep now" if a == "current" else "With a rep before" if a == "past" else ("Passed: moving to Pool" if AUTO_POOL else "Ready for your approval") if st == "your approval"
            else "In the Pool" if st == "Pool" else "Approved: HubSpot next" if st == "Needs HubSpot" else "Needs contact" if st == "Needs contact"
            else "Held at a gate" if st.startswith("held") else "Not scored" if not st else "Waiting on data")


GATE_NAMES = [("entity_named", "Company named"), ("timely", "1 Timely"), ("homebuilder", "2 Homebuilder"), ("project", "3 Project"),
              ("not_financed", "4 Not financed"), ("theirs", "5 Owns the land"), ("contact_on_file", "Contact on file"),
              ("paid_lookup", "Paid contact lookup"), ("approval", "Sales manager approves"), ("hubspot", "HubSpot records"),
              ("owner_set", "Owner set (allocation)"), ("enrolled", "Enrolled in the Loop")]   # gates_page.NAME, plus gate 0
LEAD_FIELDS = [("window", "Call window"), ("date", "Filed"), ("lots", "Lots"), ("pattern", "Pattern"), ("next", "Next step"),
               ("county", "County"), ("metro", "Market")]   # a Radar lead's own facts; never its contact block


def explorer_details(date, rows, live):
    """Keenan, 2026-12-17: keep D-053's one list and still "expand a project row and see a lot of the additional
    information about that project, the dates and all of the other stuff". One entry per one-list row:
    [rid, path, facts, src]. rid = the consolidated record's row_id (the old Projects grid's full record: every date,
    the loan check, signals), 0 if Keenan's consolidated tab has no row for it; path = the gate engine's verdict per gate
    (runs/<d>/gates.json); facts = the one file's own columns; src = the row it came from when rid is 0
    (Projects & land on Keenan's sheet, or the Radar lead). Joined by site code + builder, a lead id, project + builder,
    then site code alone, each only when it names one record."""
    import csv, glob, pool as PL
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
    # ids are space- or ";"-separated, but a Call List id (cl:<site>|<builder>) carries the builder's spaces
    split = lambda s: [i for part in (s or "").split(";") for i in ([part.strip()] if "|" in part else part.split()) if i]
    K = collections.defaultdict(set)
    for p in live:
        b, s = PL.bid(p.get("builder", "")), p.get("site_code", "")
        if s:
            K[("sb", s, b)].add(p["row_id"])
            K[("s", s)].add(p["row_id"])
        for i in split(p.get("lead_id")):
            K[("l", i)].add(p["row_id"])
        K[("pb", norm(p.get("project")), b)].add(p["row_id"])
    rd = os.path.join(ROOT, "runs", date)
    gp = os.path.join(rd, "gates.json")
    import ledger_view as LV   # D-067: each gate's result is the Project Ledger's
    G = {g["id"]: g for g in LV.rows(date, json.load(open(gp, encoding="utf-8")).get("rows", []))} if os.path.exists(gp) else {}
    stamp = LV.stamp(date)
    TABLE_COLS = list(rows[0].keys()) if rows else []
    lp = os.path.join(rd, "leads.json")
    L = {l["id"]: l for l in json.load(open(lp, encoding="utf-8")).get("leads", [])} if os.path.exists(lp) else {}
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if os.path.basename(d)[6:] <= date)
    pl = next((os.path.join(d, "projects.csv") for d in reversed(snaps) if os.path.exists(os.path.join(d, "projects.csv"))), "")
    P = collections.defaultdict(list)
    for r in (csv.DictReader(open(pl, encoding="utf-8")) if pl else []):
        P[(r.get("site_code", ""), PL.bid(r.get("builder", "")))].append(r)
        P[(r.get("site_code", ""), "")].append(r)
    ALLOC = {"current": "Now", "past": "Before", "none": "Not with a rep"}
    import research_view as RV   # Ryan, 2026-12-17 ("C"): what the Elementix and web research found
    rv = RV.load(date)
    out = []
    for x in rows:
        b, s, ids = x.get("builder_id") or PL.bid(x["builder"]), x.get("site_code", ""), list(dict.fromkeys(split(x.get("lead_ids")) + split(x.get("approve_id"))))
        rid = 0
        for k in [("sb", s, b)] + [("l", i) for i in ids] + [("pb", norm(x.get("project")), b), ("s", s)]:
            v = K.get(k) if all(k[1:]) else None
            if v and len(v) == 1:
                rid = next(iter(v))
                break
        g = next((G[i] for i in ids if i in G), None)
        path = [[lab, g["gates"][k].get("result", ""), g["gates"][k].get("why", "")] for k, lab in GATE_NAMES
                if g and k in g.get("gates", {}) and g["gates"][k].get("result") != "n/a"]
        rep = (x.get("rep_status") or "") + (f" · {x['rep_status_basis']}" if x.get("rep_status_basis") else "")
        facts = [[a, v] for a, v in [("Status", x.get("lstatus") or x.get("status")), ("Why held", "" if x.get("hold") == x.get("status") or (x.get("lstatus") or "").startswith("Held:") else x.get("hold")),
                 ("Approved", x.get("approved_at")), ("With a rep", ALLOC.get(x.get("allocated") or "none", x.get("allocated"))),
                 ("Rep", (x.get("rep") or "").title()), ("Allocated on", x.get("allocated_on")), ("Rep status", rep.strip(" ·")),
                 ("Sources", x.get("sources")), ("Call List rank", x.get("rank")), ("Prioritizer", x.get("prioritizer")),
                 ("Market", x.get("metro")), ("County", x.get("county")), ("Site code", s), ("Lead ids", " ".join(ids)),
                 ("HubSpot company", x.get("company_id")), ("Research found", RV.line(rv, ids, b))] if v and v != "—"]
        src = []
        if not rid:
            pr = P.get((s, b)) or (P.get((s, "")) if len(P.get((s, ""), [])) == 1 else None)
            if s and pr:
                src = ["Projects & land", [[k.replace("_", " ").capitalize(), v] for k, v in pr[0].items() if v not in ("", None)]]
            else:
                ld = next((L[i] for i in ids if i in L), None)
                if ld:
                    src = ["the Radar lead " + ld["id"], [[lab, str(ld[k])] for k, lab in LEAD_FIELDS if ld.get(k) not in ("", None)]
                           + ([["Loan check", ld["was"]["loan"]]] if (ld.get("was") or {}).get("loan") else [])]
        # Ryan, 2026-12-18 ("show every single column and field for each lead ... Make sure it aligns with the Ledger"): the
        # Project Ledger's own record of this project, then every column of the one project table, blanks shown as "—"
        led = [["Step (ledger)", g.get("step", "")], ["Origin", g.get("origin", "")], ["Gate signature", (g.get("sig") or "") + ("  (+ pass · x held · ? check · . waiting · - not reached)" if g.get("sig") else "")],
               ["Engine id", g.get("id", "")], ["Ledger as of", stamp[0]], ["Rules hash", stamp[1]]] if g else [["Ledger", "no qualified event for this project"]]
        led += [[f"Evidence: {k.replace('_', ' ')}", v] for k, v in (g or {}).get("evidence", {}).items() if v]
        cols = [[k, str(x.get(k)) if x.get(k) not in (None, "") else "—"] for k in TABLE_COLS]
        out.append([rid, path, facts, src, [["Project Ledger", [[a, str(v)] for a, v in led if v != ""]], ["Every field (one project table)", cols]]])
    return out


def ledger_leads(date, table):
    """Ryan, 2026-12-18 ("Does this artifact align with the Lead Ledger? (it should)"; D-067, D-074; then "show all leads,
    including those sent to the reps. and show that status in the ALL LEADS tab"): All Leads is every lead on the Project
    Ledger for the run date (ledger_view.leads: the gate run's projects plus the leads with a rep), one row each, in the
    Signal Explorer table's order, each with its one plain-words status (lstatus) and group (lgroup). A table row folding
    several ledger leads (two builders on one site, phases with no name) is split into one row per lead, each with the
    ledger's builder and step. A ledger project no table row carries gets a row of its own. Returns (rows, info)."""
    import ledger_view as LV, pool as PL
    ls = LV.leads(date, table)
    out = []
    for L in ls:
        i = L["id"]
        x = table[L["row"]] if L["row"] is not None else {"sources": "Project Ledger", "allocated": "none"}
        y = dict(x)
        if L["split"] or L["row"] is None:
            y.update(builder=L["builder"] or x.get("builder", ""), project=L["project"] or x.get("project", ""), approve_id=i,
                     lead_ids=i if i in (x.get("lead_ids") or "").split() else "", engine_ids=i if L["in_gate_run"] else "",
                     builder_id=PL.bid(L["builder"]) if L["builder"] else "")
        if L["alloc"] == "none" and (y.get("allocated") or "none") != "none":
            y.update(allocated="none", rep="")   # the other builder on a shared site: not that rep's
        y["step"], y["ledger_id"], y["ledger_builder_id"] = L["step"], i, L["builder_id"]
        y["lstatus"], y["lgroup"] = L["status"], L["group"]
        if L["in_gate_run"] and (y.get("allocated") or "none") == "none":
            y["status"], y["hold"] = L["step"], "" if L["step"] == "Pool" else L["step"]
        out.append(y)
    T = LV.totals(LV.current(date))
    lt = LV.lead_totals(ls)
    return out, dict(lt, as_of=T["as_of"], projects=T["projects"], held=T["held"], table_rows=len(table),
                     with_rep=lt["lead_status"]["with a rep now"] + lt["lead_status"]["with a rep before"])


def asof_label(ts):
    """'2026-12-18T14:59:05Z' -> '18 Dec 2026, 9:59 AM ET' (the ledger's newest gate result, Eastern)."""
    import datetime as dt
    try:
        t = dt.datetime.fromisoformat((ts or "").replace("Z", "+00:00"))
    except ValueError:
        return ts or "not on record"
    if t.tzinfo:   # US Eastern without zoneinfo: EDT from the second Sunday of March to the first Sunday of November
        y = t.year
        start = dt.datetime(y, 3, 8 + (6 - dt.date(y, 3, 8).weekday()) % 7, 7, tzinfo=dt.timezone.utc)
        end = dt.datetime(y, 11, 1 + (6 - dt.date(y, 11, 1).weekday()) % 7, 6, tzinfo=dt.timezone.utc)
        t = t + dt.timedelta(hours=-4 if start <= t < end else -5)
    return f"{t.day} {t:%b %Y}, {t:%I:%M %p}".replace(", 0", ", ") + " ET"


# The All Leads viewer on the Master Leads table (Ryan, 2026-12-18: "separate the creation of the data table from the data
# table viewer. first establish the table, then we'll builder the viewer (In the All Leads Tab)"; "similar functionality that
# a google sheet does In terms of formatting, sorting and filtering"; "give me sort functionality across all columns -
# default to the most recent filing date"; "one column should be the furthest gate that was reached").
ML_LABEL = {"lead_id": "Lead ID", "source": "Source", "source_id": "Source ID", "market_id": "Market record ID", "builder": "Builder", "builder_id": "Builder ID",
            "project": "Project", "site_code": "Site code", "market": "Market", "county": "County", "address": "Address",
            "address_note": "Address note", "lat": "Lat", "lon": "Lon", "lots": "Lots", "stage": "Stage",
            "stage_on_source": "Stage (source wording)", "market_stage": "Stage on the upload", "filed": "Filed", "furthest_gate": "Furthest gate", "status": "Status",
            "held_reason": "Why held", "held_detail": "Why held (gate's words)", "rep": "Rep", "loan_check": "Loan check",
            "loan_source": "Loan check source", "loan_checked_on": "Loan checked on", "loan_note": "Loan note",
            "elementix": "Elementix research", "web": "Web research", "hubspot_company_id": "HubSpot company ID",
            "web_ck": "Web", "loan_ck": "Loan", "contact_ck": "Contact"}
ML_SHOWN = ["builder", "project", "market", "lots", "stage", "filed", "furthest_gate", "status", "web_ck", "loan_ck", "contact_ck"]   # 8 by default (UX gate, 2026-12-18); the rest are in Columns
ML_CSS = ("#sx-one table.sxm{table-layout:auto;width:max-content;min-width:100%}#sx-one .sxm th,#sx-one .sxm td{max-width:170px;min-width:0;width:auto!important;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding-right:10px}#sx-one .sxm th.num,#sx-one .sxm td.num{max-width:70px}"
          "#sx-one .sxm thead th{position:sticky;top:0;z-index:2;background:var(--panel,#fff);cursor:pointer}#sx-one .sxm thead tr.flt th{top:var(--sxh,30px);cursor:default;padding:2px 4px;font-weight:400}"
          "#sx-one .sxm tr.flt input,#sx-one .sxm tr.flt select{width:100%;min-width:44px;box-sizing:border-box;font:12px Inter,system-ui,sans-serif;padding:3px 4px;border:1px solid var(--line);border-radius:5px;background:var(--panel,#fff);color:inherit}"
          "#sx-one .sxm td.nr{color:var(--muted)}#sx-one .sxm tr.sub td{white-space:normal;max-width:none;overflow:visible}"
          "#sx-one .sxm-rec{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:10px 18px;max-width:var(--gw,100%);padding:8px 4px}"
          "#sx-one .sxm-rec h4{margin:0 0 4px;font:600 12px Inter,system-ui,sans-serif;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}"
          "#sx-one .sxm-rec dl{display:grid;grid-template-columns:150px minmax(0,1fr);gap:2px 10px;margin:0;font-size:13px}#sx-one .sxm-rec dt{color:var(--muted)}#sx-one .sxm-rec dd{margin:0;overflow-wrap:anywhere}"
          "#sx-one .sxm-rec table{border-collapse:collapse;font-size:12px;width:100%}#sx-one .sxm-rec table td.hl{white-space:nowrap}#sx-one .sxm-rec table td{white-space:normal;max-width:none;padding:2px 8px 2px 0;border:0;vertical-align:top;overflow-wrap:anywhere}"
          "#sx-one .sxm-old{max-width:var(--gw,100%)}#sx-one .sx-led{font-size:13px;color:var(--muted)}#sx-one .sx-led.bad{color:var(--debt);font-weight:600}"
          "#sx-one details.sx-cols{position:relative;font-size:13px}#sx-one details.sx-cols summary{cursor:pointer;list-style:none;border:1px solid var(--line);border-radius:6px;padding:4px 10px}"
          "#sx-one details.sx-cols>div{position:absolute;right:0;z-index:5;background:var(--panel,#fff);border:1px solid var(--line);border-radius:8px;padding:8px 12px;display:grid;grid-template-columns:repeat(2,max-content);gap:2px 16px;max-height:60vh;overflow:auto;box-shadow:0 8px 24px rgba(17,19,23,.16)}"
          "#sx-one details.sx-cols label{white-space:nowrap}"
          "#sx-one .k-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}"
          "#sx-one .sxm th,#sx-one .sxm td{max-width:140px}#sx-one .sxm th[data-ck],#sx-one .sxm td.ckc,#sx-one .sxm tr.flt th.ckf{max-width:76px;width:76px!important;padding-right:4px}"
          "#sx-one .sxm tr.flt th.ckf select{min-width:0;padding:3px 0}"
          "#sx-one .sxm td.ckc{text-align:center;white-space:nowrap}#sx-one .sxm th[data-ck]{text-align:center}#sx-one .sx-ck{font-size:15px;line-height:18px;font-weight:700;display:inline-block;min-width:14px}"
          "#sx-one .sx-ck.ok{color:#1F7A4D}#sx-one .sx-ck.bad{color:var(--debt,#B42318)}#sx-one .sx-ck svg{vertical-align:-2px}#sx-one .sx-ci{display:inline-flex;margin-left:4px;color:#1F7A4D;vertical-align:-2px}")
MASTER_INFO = {}


def master_view(date, rows, X):
    """The All Leads section and its script, drawn from the Master Leads table (master_leads.build: one row per lead, one
    lead per site + builder). Every column sorts and filters; default order is the newest filing first. A row opens to
    everything on the lead, its change history (data/master-leads/changes.csv) and the project's full record (X)."""
    import master_leads as ML
    M, meta = ML.build(date)
    # Ryan, 2026-12-18: "no need to show the actual telelphone numbers, emails or contact names in the Signal Explorer View -
    # show the same was the Signal Radar, with a check, yield, email icons": the contact values stay in the table; the view
    # shows three check columns (Web, Loan, Contact) the way the Radar draws them.
    live = lambda v: (v or "").strip().lower() not in ("", "unknown", "none", "n/a", "not found", "none found")
    for r in M:
        w = (r.get("web") or "").lower()
        r["web_ck"] = "" if not w else "Fail" if "not a homebuilder" in w else "Pass" if "builds homes" in w and "site http" in w or ("builds homes" in w and "site found" in w) else "Check"
        r["loan_ck"] = {"Clear": "Pass", "Loan intel": "Pass", "Unclear": "Check", "Loan in place": "Fail"}.get(r.get("loan_check"), "")
        ph, em = live(r.get("contact_1_phones")) or live(r.get("contact_2_phones")), live(r.get("contact_1_emails")) or live(r.get("contact_2_emails"))
        r["contact_ck"] = "Phone + email" if ph and em else "Phone only" if ph else "Email only" if em else ""
    cols = [c for c in ML.COLS if c not in ML.CONTACT_COLS] + ["web_ck", "loan_ck", "contact_ck"]
    at = {r.get("ledger_id"): i for i, r in enumerate(rows)}
    ids = meta.get("_ids") or {}
    hist = collections.defaultdict(list)
    cp = os.path.join(ML.HOME, "changes.csv")
    for c in (csv.DictReader(open(cp, encoding="utf-8")) if os.path.exists(cp) else []):
        k = c["lead_id"] if c["lead_id"].startswith("L-") else ids.get(c["lead_id"].split("; ")[0], "")
        if k and c["field"] not in ML.CONTACT_COLS:   # contact names, phones and emails are not shown in the view
            hist[k].append([c["recorded_at"][:10], c["field"], c["old"][:160], c["new"][:160]])
    data = []
    for r in M:
        ri = next((at[s] for s in r["source_id"].split("; ") if s in at), -1)
        data.append([r.get(c, "") for c in cols] + [ri])
    gate_order = [n for _, n in ML.GATES] + ["Pool", "Rep before", "Rep"]
    ck = {"Pass": 0, "Phone + email": 0, "Check": 1, "Phone only": 1, "Email only": 2, "Fail": 3, "": 9}
    rank = {"web_ck": ck, "loan_ck": ck, "contact_ck": ck,
            "stage": {s: i for i, s in enumerate(ML.STAGES)}, "loan_check": {s: i for i, s in enumerate(ML.LOAN_VALUES)},
            "furthest_gate": {v: next((i for i, g in enumerate(gate_order) if v.startswith(g)), 99) for v in {r["furthest_gate"] for r in M}}}
    spec = []
    for i, c in enumerate(cols):
        vals = collections.Counter(r.get(c, "") for r in M)
        kind = "n" if c in ("lots", "lat", "lon") else "i" if c.endswith("_ck") else "o" if c in rank else "t"
        sel = len(vals) <= 20 and c not in ("lots",)
        opts = sorted(vals, key=lambda v: (rank.get(c, {}).get(v, 99), -vals[v], v)) if sel else []
        spec.append([c, ML_LABEL.get(c, c), kind, [[v, vals[v]] for v in opts], 1 if c in ML_SHOWN else 0])
    n, folded, led = len(M), meta.get("merged_same_site", 0), len(rows)
    ok = n + folded == led == meta.get("ledger_leads")
    MASTER_INFO.update(leads=n, folded=folded, ledger=led, ok=ok)
    line = (f"{n:,} leads = Project Ledger {led:,}" + (f" less {folded} same-site rows folded into one lead" if folded else "")
            + f" · ledger as of {asof_label(meta.get('ledger_as_of'))} · rules {meta.get('rules_hash', '')}") if ok else \
        f"Does not match the Project Ledger: {n:,} leads here + {folded} folded, the ledger has {led:,}"
    e = html.escape
    J = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd")
    return ('<section class="gsec" id="sx-one" aria-label="Every lead, one list" hidden><div class="gtool"><h2>All Leads</h2>'
            '<span class="cnt" id="sx-n"></span>'
            f'<span class="sx-led{"" if ok else " bad"}" id="sx-led">{e(line)}</span>'
            '<button type="button" class="reset" id="sx-clr">Clear column filters</button>'
            '<details class="sx-cols"><summary>Columns</summary><div id="sx-cols"></div></details>'
            '<span class="hint">One row per lead · click a header to sort · filter under any header · click a row for its record and history</span></div>'
            '<div class="gbox"><table class="bxg sxm"><thead><tr id="sx-h"></tr><tr class="flt" id="sx-f"></tr></thead><tbody id="sx-b"></tbody></table></div></section>'
            '<script>(()=>{const C=' + J(spec) + ',D=' + J(data) + ',H=' + J(hist) + ',RK=' + J(rank) + ';'
            'const X=' + J(X) + ';window.SXX=X;const O=new Set();'
            + SX_DETAIL_JS + r"""
const $=i=>document.getElementById(i),b=$("sx-b"),hd=$("sx-h"),fl=$("sx-f"),n=$("sx-n"),q=$("f-q"),RI=C.length;
const E=v=>String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const LB=Object.fromEntries(C.map(c=>[c[0],c[1]]));const ix=k=>C.findIndex(c=>c[0]===k),FI=ix("filed"),BI=ix("builder"),PI=ix("project"),MI=ix("market"),ID=ix("lead_id");
let mk="",sk=FI,sd=-1;const F={},V=new Set(C.map((c,i)=>c[4]?i:-1).filter(i=>i>=0));const LS="sx-master-v1";try{const s=JSON.parse(localStorage.getItem(LS)||"null");if(s){const v=(s.v||[]).map(ix).filter(i=>i>=0);if(v.length){V.clear();v.forEach(i=>V.add(i))}const k=ix(s.k);if(k>=0){sk=k;sd=s.d<0?-1:1}}}catch(_){}const save=()=>{try{localStorage.setItem(LS,JSON.stringify({v:[...V].map(i=>C[i][0]),k:C[sk][0],d:sd}))}catch(_){}};
const stc=t=>{t=t.toLowerCase();return t.includes("stall")?"st-stalled":t.includes("build")?"st-building":t.includes("plat")?"st-lots-ready":t?"st-land":""};
const sgc=s=>/^Ready/.test(s)?"age-3":/now$/.test(s)?"hs-hot":/Pool|HubSpot|contact/.test(s)?"hs-new":/before/.test(s)?"hs-open":/^Held/.test(s)?"":"hs-unc";
const WI=ix("web"),LI=ix("loan_check"),LN=ix("loan_note");
const YLD='<svg viewBox="0 0 20 18" width="15" height="13" aria-hidden="true"><path d="M1.5 1.5h17L10 16.5z" fill="#F5A524" stroke="#B45309" stroke-width="1.5" stroke-linejoin="round"/></svg>',
PH='<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',
EM='<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm0 4.2V18h16V8.2l-8 5-8-5zM4.6 6 12 10.6 19.4 6z"/></svg>';
const mark=(s,tip)=>s==="Pass"?`<span class="sx-ck ok" role="img" aria-label="Passed: ${E(tip)}" title="${E(tip)}">✓</span>`:s==="Fail"?`<span class="sx-ck bad" role="img" aria-label="Failed: ${E(tip)}" title="${E(tip)}">✗</span>`
 :s==="Check"?`<span class="sx-ck warn" role="img" aria-label="Check: ${E(tip)}" title="${E(tip)}">${YLD}</span>`:`<span class="sx-ck no" title="${E(tip)}"><span class="k-sr">Not run: ${E(tip)}</span></span>`;
function icon(k,v,d){if(k==="web_ck")return mark(v,d[WI]||"Web lookup not run");
 if(k==="loan_ck")return mark(v,d[LI]+(d[LN]?" · "+d[LN]:""));
 const p=/Phone/.test(v),m=/email|Email/.test(v)&&v!=="Phone only",tip=v?v+" on record (lead upload)":"No phone or email on the lead upload";
 return mark(v==="Phone + email"?"Pass":v?"Check":"",tip)+(p?`<span class="sx-ci" title="Phone on record">${PH}</span>`:"")+(m?`<span class="sx-ci" title="Email on record">${EM}</span>`:"")}
const cell=(c,v,d)=>{const k=C[c][0];if(C[c][2]==="i")return `<td class="ckc">${icon(k,v,d)}</td>`;if(v==="")return '<td class="nr">not on record</td>';
 if(k==="stage")return `<td title="${E(v)}"><span class="pill ${stc(v)}">${E(v)}</span></td>`;
 if(k==="status")return `<td title="${E(v)}"><span class="pill ${sgc(v)}">${E(v)}</span></td>`;
 return `<td${C[c][2]==="n"?' class="num"':""} title="${E(v)}">${E(v)}</td>`};
const cmp=(x,y)=>{const a=x[sk],c=y[sk];if(a===""||c==="")return a===c?0:a===""?1:-1;const t=C[sk][2];
 if(t==="n")return((+a)-(+c))*sd;if(t==="o"||t==="i"){const r=RK[C[sk][0]]||{};return(((r[a]??99)-(r[c]??99))||String(a).localeCompare(String(c)))*sd}
 return String(a).localeCompare(String(c),undefined,{numeric:true})*sd};
function head(){const vs=[...V].sort((a,c)=>a-c);
 hd.innerHTML='<th class="ctl" style="width:30px" aria-label="Full record"></th>'+vs.map(i=>`<th data-k="${i}" data-o="${sk===i?(sd>0?"▲":"▼"):""}"${C[i][2]==="i"?" data-ck":""}${C[i][2]==="n"?' class="num"':""} aria-sort="${sk===i?(sd>0?"ascending":"descending"):"none"}">${E(C[i][1])}</th>`).join("");
 fl.innerHTML="<th></th>"+vs.map(i=>C[i][3].length?`<th${C[i][2]==="i"?' class="ckf"':""}><select data-f="${i}" aria-label="Filter ${E(C[i][1])}"><option value="\u0000">All</option>${C[i][3].map(([v,k])=>`<option value="${E(v)}"${F[i]===v?" selected":""}>${E(v||(C[i][2]==="i"?"Not run":"(not on record)"))} (${k})</option>`).join("")}</select></th>`
  :`<th><input data-f="${i}" type="search" placeholder="contains" value="${E(F[i]||"")}" aria-label="Filter ${E(C[i][1])}"></th>`).join("");
 const gb=b.closest(".gbox");if(gb)gb.style.setProperty("--sxh",hd.offsetHeight+"px")}
function draw(){const t=(q&&q.value||"").trim().toLowerCase(),fs=Object.entries(F).filter(([,v])=>v!==undefined&&v!==null);
 let R=D.filter(d=>(!mk||d[MI]===mk)&&(!t||(d[BI]+" "+d[PI]+" "+d[ID]).toLowerCase().includes(t))&&fs.every(([i,v])=>C[i][3].length?d[i]===v:String(d[i]).toLowerCase().includes(String(v).toLowerCase())));
 R=R.slice().sort(cmp);n.textContent=R.length+" / "+D.length;const vs=[...V].sort((a,c)=>a-c),span=vs.length+1;
 const gb=b.closest(".gbox");if(gb)gb.style.setProperty("--gw",(gb.clientWidth-24)+"px");
 b.innerHTML=R.length?R.map(d=>{const o=O.has(d[ID]);return `<tr data-i="${E(d[ID])}"${o?' class="open"':""}><td class="ctl"><button type="button" class="cx" aria-expanded="${o}" aria-label="${o?"Hide":"Show"} everything on ${E(d[PI]||d[BI]||d[ID])}">▸</button></td>${vs.map(i=>cell(i,d[i],d)).join("")}</tr>`+(o?`<tr class="sub"><td colspan="${span}" data-x="${E(d[ID])}"></td></tr>`:"")}).join(""):`<tr class="none"><td colspan="${span}">No lead matches these filters.</td></tr>`;
 b.querySelectorAll("td[data-x]").forEach(td=>{const d=D.find(r=>r[ID]===td.dataset.x),h=H[d[ID]]||[];
  td.innerHTML=`<div class="sxm-rec"><div><h4>Everything on this lead</h4><dl>${C.map((c,i)=>i).sort((a,c)=>(/^(lead_id|source_id|market_id)$/.test(C[a][0])-/^(lead_id|source_id|market_id)$/.test(C[c][0]))||a-c).map(i=>[C[i],i]).map(([c,i])=>`<dt>${E(c[1])}</dt><dd>${d[i]===""?`<span class="nr" style="color:var(--muted)">${c[2]==="i"?(c[0]==="contact_ck"?"none on the lead upload":"not run"):"not on record"}</span>`:E(d[i])}</dd>`).join("")}</dl></div>`
   +`<div><h4>History in the Master Leads table (${h.length})</h4>${h.length?`<table>${h.map(([a,f,o,w])=>`<tr><td>${E(a)}</td><td class="hl">${E(LB[f]||f.replace(/^\((.*)\)$/,(m,x)=>x[0].toUpperCase()+x.slice(1)))}</td><td>${f[0]==="("?E(w||o):E(o||"blank")+" → "+E(w||"blank")}</td></tr>`).join("")}</table>`:'<p class="muted">No change recorded yet.</p>'}</div></div><div class="sxm-old"></div>`;
  if(d[RI]>=0)sxDetail(td.querySelector(".sxm-old"),d[RI])})}
function cols(){$("sx-cols").innerHTML=C.map((c,i)=>`<label><input type="checkbox" data-c="${i}"${V.has(i)?" checked":""}> ${E(c[1])}</label>`).join("")}
hd.addEventListener("click",ev=>{const h=ev.target.closest("th[data-k]");if(!h)return;const k=+h.dataset.k;sd=sk===k?-sd:1;sk=k;save();head();draw()});
fl.addEventListener("input",ev=>{const x=ev.target.closest("[data-f]");if(!x)return;const i=x.dataset.f;if(x.tagName==="SELECT"){if(x.value==="\u0000")delete F[i];else F[i]=x.value}else{if(x.value)F[i]=x.value;else delete F[i]}draw()});
$("sx-cols").addEventListener("change",ev=>{const x=ev.target.closest("[data-c]");if(!x)return;const i=+x.dataset.c;x.checked?V.add(i):(V.delete(i),delete F[i]);if(!V.has(sk)){sk=FI;sd=-1}save();head();draw()});
$("sx-clr").addEventListener("click",()=>{Object.keys(F).forEach(k=>delete F[k]);head();draw()});
b.addEventListener("click",ev=>{if(ev.target.closest("a,tr.sub")||String(getSelection()).trim())return;const tr=ev.target.closest("tr[data-i]");if(!tr)return;
 const i=tr.dataset.i;O.has(i)?O.delete(i):O.add(i);draw();const c=[...b.querySelectorAll("tr[data-i]")].find(r=>r.dataset.i===i);if(c&&ev.target.closest(".cx"))c.querySelector(".cx").focus()});
const M=$("metros");if(M)M.addEventListener("click",ev=>{const x=ev.target.closest(".chip");if(x){mk=x.dataset.metro||"";draw()}});
if(q)q.addEventListener("input",draw);const r=$("f-reset");if(r)r.addEventListener("click",()=>{mk="";Object.keys(F).forEach(k=>delete F[k]);setTimeout(()=>{head();draw()})});
cols();head();draw();new MutationObserver(()=>{if(!$("sx-one").hidden)head()}).observe($("sx-one"),{attributes:true,attributeFilter:["hidden"]})})();</script>""")


def explorer_table(date, live=None, rows=None):
    """Ryan, 2026-12-16: "then create a single file that combines all together into 1 - and that lives in the Signal
    Explorer". The one table: data/signal-explorer/projects.csv (scripts/signal_explorer.py), filtered by market and status.
    Each row expands in place to the project's full record (explorer_details; Keenan, 2026-12-17)."""
    import signal_explorer as SE
    rows = SE.load(date) if rows is None else rows
    if not rows:
        return '<p class="note">No Signal Explorer project file for this run yet (scripts/signal_explorer.py).</p>'
    X = explorer_details(date, rows, live or [])
    MASTER_INFO.clear()
    if any(r.get("ledger_id") for r in rows):   # the ledger's lead list: draw All Leads from the Master Leads table
        try:
            return master_view(date, rows, X)
        except Exception as ex:   # never lose the tab: the earlier list, and say why
            MASTER_INFO.clear()
            print(f"make_gtm_app: Master Leads viewer not drawn ({type(ex).__name__}: {ex}); All Leads falls back to the ledger list", file=sys.stderr)
    e = html.escape
    # Ryan, 2026-12-18 ("show that status in the ALL LEADS tab"): Status = the ledger's one plain-words status per lead
    # (ledger_view.lead_status, carried as lstatus / lgroup by ledger_leads); the filter offers its groups and each status
    data = [[x["builder"], x.get("project", ""), (x.get("metro") or "").split(" / ")[0], x.get("lots", ""), x.get("stage", ""),
             x.get("filed", ""), x.get("sources", ""), LEAD_GROUP.get(x.get("lgroup"), status_group(x)),
             x.get("lstatus") or (x.get("status", "") + (f" · {x['hold']}" if x.get("hold") and x.get("allocated") == "none" and x.get("hold") != x.get("status") else "")),
             x.get("rep", "").title(), i] for i, x in enumerate(rows)]
    mk = sorted({d[2] for d in data if d[2]})
    sg = list(LEAD_GROUP.values()) + ["Ready for your approval", "Waiting on data", "Needs contact", "Held at a gate", "Approved: HubSpot next", "In the Pool", "With a rep now", "With a rep before", "Not scored"]
    sg = list(dict.fromkeys(sg))
    cnt, sc = collections.Counter(d[7] for d in data), collections.Counter(d[8] for d in data)
    th = lambda k, lab, w, num=False: f'<th data-k="{k}" style="width:{w}"{" class=num" if num else ""}>{lab}</th>'
    head = ('<th class="ctl" style="width:30px" aria-label="Full record"></th>' + th(0, "Builder", "18%") + th(1, "Project", "15%") + th(2, "Market", "8%") + th(3, "Lots", "5%", True)
            + th(4, "Stage", "21%") + th(5, "Filed", "8%") + th(6, "Source", "9%") + th(8, "Status", "16%"))
    opt = ('<optgroup label="Where it stands">' + "".join(f'<option value="g|{e(k)}">{e(k)} ({cnt[k]})</option>' for k in sg if cnt[k]) + "</optgroup>"
           + '<optgroup label="Status">' + "".join(f'<option value="s|{e(k)}">{e(k)} ({sc[k]})</option>' for k in sorted(sc, key=lambda k: (-sc[k], k))) + "</optgroup>")
    return ('<section class="gsec" id="sx-one" aria-label="Every lead, one list" hidden><div class="gtool"><h2>All Leads</h2>'
            '<span class="cnt" id="sx-n"></span>'
            f'<select class="bx-sel" id="sx-s" aria-label="Status"><option value="">Status: any</option>{opt}</select>'
            '<span class="hint">Every lead on the Project Ledger, one row each, including those with a rep: the lead upload (the Radar), the Call List and Projects &amp; land. '
            'Never with a rep: the gates, then your approval on the Signal Radar, then the Pool · Status says where each stands · Click a row for its full record · click a header to sort</span></div>'
            f'<div class="gbox"><table class="bxg"><thead><tr>{head}</tr></thead><tbody id="sx-b"></tbody></table></div></section>'
            '<script>(()=>{const D=' + json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd") + ';'   # Keenan's lost characters, escaped as on the Radar
            'const X=' + json.dumps(X, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd") + ';window.SXX=X;const O=new Set();'
            + SX_DETAIL_JS +
            'const s=document.getElementById("sx-s"),b=document.getElementById("sx-b"),n=document.getElementById("sx-n"),q=document.getElementById("f-q");'
            'let mk="",sk=-1,sd=1;const E=v=>String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));'
            'const stc=t=>{t=t.toLowerCase();return t.includes("stall")?"st-stalled":t.includes("build")?"st-building":t.includes("plat")||t.includes("lots")||t.includes("subdivided")?"st-lots-ready":t?"st-land":""};'
            'const sgc=g=>g==="Ready for your approval"?"age-3":g==="With a rep now"?"hs-hot":g==="In the Pool"||g==="Approved: HubSpot next"||g==="Needs contact or HubSpot"?"hs-new":g==="With a rep before"?"hs-open":g==="Held at a gate"?"":"hs-unc";'
            'function draw(){const t=(q&&q.value||"").trim().toLowerCase();let R=D.filter(d=>(!mk||d[2]===mk)&&(!s.value||(s.value[0]==="g"?d[7]:d[8])===s.value.slice(2))&&(!t||(d[0]+" "+d[1]).toLowerCase().includes(t)));'
            'if(sk>=0)R=R.slice().sort((x,y)=>{const a=x[sk],c=y[sk];if(sk===3)return((+a||-1)-(+c||-1))*sd;return String(a).localeCompare(String(c))*sd});'
            'n.textContent=R.length+" / "+D.length;'
            'const gb=b.closest(".gbox");if(gb)gb.style.setProperty("--gw",gb.clientWidth+"px");'
            'b.innerHTML=R.length?R.map(d=>{const o=O.has(d[10]);return `<tr data-i="${d[10]}"${o?\' class="open"\':""}><td class="ctl"><button type="button" class="cx" aria-expanded="${o}" aria-label="${o?"Hide":"Show"} the full record for ${E(d[1]||d[0])}">▸</button></td><td class="nm" title="${E(d[0])}">${E(d[0])}</td><td title="${E(d[1])}">${E(d[1])}</td><td>${E(d[2])}</td><td class="num">${E(d[3])}</td>'
            '<td title="${E(d[4])}">${d[4]?`<span class="pill ${stc(d[4])}">${E(d[4])}</span>`:""}</td><td class="num" style="text-align:left">${E(d[5])}</td><td class="src">${E(d[6])}</td>'
            '<td title="${E(d[8])}"><span class="pill ${sgc(d[7])}">${E(d[8])}</span></td></tr>`+(o?`<tr class="sub"><td colspan="9" data-x="${d[10]}"></td></tr>`:"")}).join(""):`<tr class="none"><td colspan="9">No project matches these filters.</td></tr>`;'
            'b.querySelectorAll("td[data-x]").forEach(td=>sxDetail(td,+td.dataset.x))}'
            # a click on a row (or its arrow, or Enter on the arrow) opens its full record in place; a link inside the record still opens
            'b.addEventListener("click",ev=>{if(ev.target.closest("a,tr.sub")||String(getSelection()).trim())return;const tr=ev.target.closest("tr[data-i]");if(!tr)return;'
            'const i=+tr.dataset.i;O.has(i)?O.delete(i):O.add(i);draw();const c=b.querySelector(`tr[data-i="${i}"] .cx`);if(c&&ev.target.closest(".cx"))c.focus()});'
            # the Radar's own market chips, search and Reset drive this list too
            'const M=document.getElementById("metros");if(M)M.addEventListener("click",ev=>{const x=ev.target.closest(".chip");if(x){mk=x.dataset.metro||"";draw()}});'
            'if(q)q.addEventListener("input",draw);const r=document.getElementById("f-reset");if(r)r.addEventListener("click",()=>{mk="";s.value="";setTimeout(draw)});'
            'document.querySelectorAll("#sx-one th[data-k]").forEach(h=>h.onclick=()=>{const k=+h.dataset.k;sd=sk===k?-sd:1;sk=k;'
            'document.querySelectorAll("#sx-one th[data-k]").forEach(o=>o.dataset.o=o===h?(sd>0?"▲":"▼"):"");draw()});'
            's.onchange=draw;draw()})();</script>')


def builders_table(rows):
    """All Builders (Ryan, 2026-12-18: align with the Lead Ledger): one row per distinct named builder among All Leads'
    rows (the ledger's builder_id), with its leads by where they stand. Keenan's own Builders grid (every builder on his
    sheet, most with no ledger project) stays in the page, never shown, as his projects grid does. A lead whose filing names
    no builder is in All Leads only. Click a builder to list its leads in All Leads. Returns (html, builder count)."""
    B = collections.OrderedDict()
    for x in rows:
        k = x.get("ledger_builder_id")
        if not k or str(k).startswith("nb:"):
            continue
        b = B.setdefault(k, {"n": collections.Counter(), "m": set(), "f": "", "leads": 0, "held": 0, "rep": 0, "on": 0})
        b["n"][x["builder"]] += 1
        b["m"].add((x.get("metro") or "").split(" / ")[0])
        b["f"] = max(b["f"], x.get("filed") or "")
        g = LEAD_GROUP.get(x.get("lgroup"), status_group(x))
        b["leads"] += 1
        b["held"] += g == "Held at a gate"
        b["rep"] += g in ("With a rep now", "With a rep before")
    data = sorted([[b["n"].most_common(1)[0][0], " · ".join(sorted(m for m in b["m"] if m)), b["leads"], b["held"], b["leads"] - b["held"] - b["rep"],
                    b["rep"], b["f"], sorted(m for m in b["m"] if m)] for b in B.values()], key=lambda d: d[0].lower())
    nob = sum(1 for x in rows if not x.get("ledger_builder_id") or str(x["ledger_builder_id"]).startswith("nb:"))
    th = lambda k, lab, w, num=False, t="": f'<th data-k="{k}" style="width:{w}"{" class=num" if num else ""}{f" title={chr(34)}{html.escape(t)}{chr(34)}" if t else ""}>{lab}</th>'
    head = (th(0, "Builder", "30%") + th(1, "Market", "16%") + th(2, "Leads", "9%", True, "Its projects on the Project Ledger")
            + th(3, "Held at a gate", "12%", True, "Held at gates 1-5, never with a rep") + th(4, "Waiting or further", "13%", True, "Waiting on data, ready for your approval, needs contact or HubSpot, or in the Pool")
            + th(5, "With a rep", "10%", True, "Allocated to a rep, now or before") + th(6, "Newest filing", "10%"))
    return ('<section class="gsec" id="sx-bld" aria-label="Every builder with a lead on the Project Ledger" hidden><div class="gtool"><h2>All Builders</h2>'
            '<span class="cnt" id="lb-n"></span>'
            f'<span class="hint">Every builder with a lead on the Project Ledger (with a rep included), once ({nob} leads name no builder: in All Leads only) · click a builder to list its leads · click a header to sort</span></div>'
            f'<div class="gbox"><table class="bxg"><thead><tr>{head}</tr></thead><tbody id="lb-b"></tbody></table></div></section>'
            '<script>(()=>{const D=' + json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd") + ';'
            'const b=document.getElementById("lb-b"),n=document.getElementById("lb-n"),q=document.getElementById("f-q");let mk="",sk=-1,sd=1;'
            'const E=v=>String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));'
            'function draw(){const t=(q&&q.value||"").trim().toLowerCase();let R=D.filter(d=>(!mk||d[7].includes(mk))&&(!t||d[0].toLowerCase().includes(t)));'
            'if(sk>=0)R=R.slice().sort((x,y)=>{const a=x[sk],c=y[sk];return(typeof a==="number"?a-c:String(a).localeCompare(String(c)))*sd});'
            'n.textContent=R.length+" / "+D.length;'
            'b.innerHTML=R.length?R.map(d=>`<tr data-b="${E(d[0])}" tabindex="0" style="cursor:pointer"><td class="nm" title="${E(d[0])}">${E(d[0])}</td><td>${E(d[1])}</td><td class="num">${d[2]}</td><td class="num">${d[3]}</td><td class="num">${d[4]}</td><td class="num">${d[5]}</td><td class="num" style="text-align:left">${E(d[6])}</td></tr>`).join(""):`<tr class="none"><td colspan="7">No builder matches these filters.</td></tr>`}'
            # a builder's row lists its leads in All Leads (the search box carries its name)
            'b.addEventListener("click",ev=>{const tr=ev.target.closest("tr[data-b]");if(!tr||!q)return;q.value=tr.dataset.b;q.dispatchEvent(new Event("input",{bubbles:true}));const p=document.querySelector(\'#vsw .tab[data-view=p]\');if(p)p.click()});'
            'b.addEventListener("keydown",ev=>{if(ev.key==="Enter"&&ev.target.matches("tr[data-b]"))ev.target.click()});'
            'const M=document.getElementById("metros");if(M)M.addEventListener("click",ev=>{const x=ev.target.closest(".chip");if(x){mk=x.dataset.metro||"";draw()}});'
            'if(q)q.addEventListener("input",draw);const r=document.getElementById("f-reset");if(r)r.addEventListener("click",()=>{mk="";setTimeout(draw)});'
            'document.querySelectorAll("#sx-bld th[data-k]").forEach(h=>h.onclick=()=>{const k=+h.dataset.k;sd=sk===k?-sd:(k>=2&&k<=5?-1:1);sk=k;'
            'document.querySelectorAll("#sx-bld th[data-k]").forEach(o=>o.dataset.o=o===h?(sd>0?"▲":"▼"):"");draw()});draw()})();</script>'), len(data)


# Ryan, 2026-12-17: "create a tab in Signal Explorer that triages the leads that did not make it through to the Allocation
# pool, by grouping similar issues". Third view next to Builders | Projects; data: runs/<d>/held-groups.json (scripts/held_groups.py)
HX_CSS = (# Ryan, 2026-12-18: "show me which gate, and then group the specific issues that the gate is blocking leads":
          # one block per gate (run order), its issues under it
          "#sx-held .hx-gates{display:flex;flex-direction:column;gap:12px;margin:4px 0 16px}"
          "#sx-held .hx-gb{border:1px solid var(--line);border-radius:10px;background:var(--surface);overflow:hidden;min-width:0}"
          "#sx-held .hx-gh{all:unset;box-sizing:border-box;width:100%;cursor:pointer;display:grid;grid-template-columns:18px minmax(0,1fr) auto;"
          "gap:2px 10px;align-items:baseline;padding:12px 14px 10px;background:var(--raised)}"
          "#sx-held .hx-gh:focus-visible,#sx-held .hx-it:focus-visible,#sx-held .hx-ft:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}"
          "#sx-held .hx-gt b{font-size:15.5px;color:var(--fg)}#sx-held .hx-q{display:block;font-size:13px;color:var(--muted);margin-top:2px;font-weight:400}"
          "#sx-held .hx-gn{font-size:13px;color:var(--muted);white-space:nowrap;text-align:right}#sx-held .hx-gn b{font:600 15px var(--mono);color:var(--fg)}"
          "#sx-held .hx-bar{grid-column:2/-1;height:4px;border-radius:2px;background:var(--line);overflow:hidden;margin-top:8px}"
          "#sx-held .hx-bar i{display:block;height:100%;min-width:2px;background:var(--accent);border-radius:2px}"
          "#sx-held .hx-c{display:inline-block;width:14px;color:var(--muted);transition:transform .15s}"
          "#sx-held [aria-expanded=true]>.hx-c{transform:rotate(90deg)}"
          "#sx-held .hx-row{display:grid;grid-template-columns:minmax(0,1.3fr) 56px minmax(0,1.6fr) minmax(0,1.1fr);gap:4px 14px;align-items:start;"
          "padding:9px 14px;border-top:1px solid var(--line)}"
          "#sx-held .hx-hd{font-size:12px;color:var(--muted);padding:6px 14px}#sx-held .hx-hd span:nth-child(2),#sx-held .hx-n{text-align:right}"
          "#sx-held .hx-it{all:unset;cursor:pointer;display:flex;gap:4px;font-size:14px;font-weight:600;color:var(--fg);min-width:0}"
          "#sx-held .hx-it:hover{color:var(--accent)}#sx-held .hx-n{font:600 14px var(--mono);color:var(--fg)}"
          "#sx-held .clr{color:var(--muted);font-size:13.5px}#sx-held .hx-w .pill{max-width:none;margin:0 4px 4px 0}"
          "#sx-held .hx-k{display:none}#sx-held .hx-lw{overflow-x:auto;padding:0 14px 10px 32px}#sx-held .hx-lw table.hx-p{min-width:820px;table-layout:fixed}#sx-held table.hx-p th:nth-child(1){width:24px}#sx-held table.hx-p th:nth-child(2){width:13%}#sx-held table.hx-p th:nth-child(3){width:13%}#sx-held table.hx-p th:nth-child(4){width:7%}#sx-held table.hx-p th:nth-child(5){width:5%}#sx-held table.hx-p th:nth-child(6){width:10%}#sx-held table.hx-p th:nth-child(7){width:7%}#sx-held table.hx-p th:nth-child(8){width:10%}#sx-held table.hx-p td.hx-rf{max-width:none}"
          "#sx-held .hx-fin{border-top:1px dashed var(--line)}#sx-held .hx-ft{all:unset;cursor:pointer;display:block;padding:9px 14px;color:var(--muted);font-size:13.5px}"
          "#sx-held .hx-ft:hover{color:var(--fg)}#sx-held .hx-fin .hx-it{color:var(--muted)}"
          "#sx-held .hx-none{color:var(--muted);padding:16px 0}"
          "@media (max-width:700px){#sx-held .hx-hd{display:none}#sx-held .hx-row{grid-template-columns:minmax(0,1fr) auto}"
          "#sx-held .hx-row>.clr,#sx-held .hx-row>.hx-w{grid-column:1/-1}#sx-held .hx-k{display:block;font-size:11.5px;color:var(--muted);margin:4px 0 1px}"
          "#sx-held .hx-gh{grid-template-columns:18px minmax(0,1fr)}#sx-held .hx-gn{grid-column:2;text-align:left;white-space:normal}#sx-held .hx-lw{padding-left:14px}}"
          "#sx-held table.hx-p{width:100%;border-collapse:collapse;font-size:13px}"
          "#sx-held table.hx-p th{text-align:left;color:var(--muted);font-weight:500;padding:4px 8px;border-bottom:1px solid var(--line);position:static}"
          "#sx-held table.hx-p td{padding:4px 8px;border-bottom:1px solid var(--line);max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"
          "#sx-held .hx-pw{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center}#sx-held .hx-pie{flex:none;width:96px;height:96px;border-radius:50%;border:1px solid var(--line)}#sx-held .hx-sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}#sx-held .hx-who{display:flex;flex-wrap:wrap;gap:6px;align-items:center;flex:1 1 320px;min-width:0}#sx-held .hx-lbl{font-size:13px;color:var(--muted);margin-right:2px}#sx-held table.hx-p td.hx-rf{white-space:normal;max-width:420px;font-size:12.5px}#sx-held table.hx-p .clr{color:var(--muted)}#sx-held tr.hx-r{cursor:pointer}#sx-held tr.hx-r:hover td{background:color-mix(in srgb,var(--accent) 6%,transparent)}#sx-held tr.hx-r .cx{all:unset;cursor:pointer;color:var(--muted);display:inline-block;width:14px;transition:transform .15s}#sx-held tr.hx-r.open .cx{transform:rotate(90deg)}#sx-held tr.hx-sub>td{white-space:normal!important;max-width:none!important;overflow:visible!important;padding:6px 0 12px}#sx-held .hx-led{margin:6px 0 8px;font-size:13px;color:var(--muted)}#sx-held .sx-r{font-weight:600;margin-right:4px}#sx-held .sx-pass{color:var(--accent)}#sx-held .sx-held{color:var(--debt)}#sx-held .sx-flag,#sx-held .sx-unknown{color:var(--warn)}#sx-held .hx-led b{color:var(--fg)}#sx-held .pill.hx-nr{color:var(--warn);border-color:var(--warn)}")


def held_table(date, live=None, leads=None):
    """The Signal Explorer's Held view: every project pushed back at a gate, grouped by the gate and the shared reason, with
    the missing fact that could qualify it and where to find it (scripts/held_groups.py; Ryan, 2026-12-17: "a").
    Ryan, 2026-12-18: one block per gate, in the gates' run order (names and questions as on the Lead gates page), its
    issues under it by lead count; issues no data would qualify fold inside their own gate (D-047: fix groups, never one builder)."""
    import held_groups as HG
    res = HG.load(date)
    if not res:
        return ""
    e = html.escape
    # each held row opens to the same full record as All Leads (explorer_details: the ledger's gate path, the Project Ledger
    # section, every column of the one project table, Keenan's record, the research); Ryan, 2026-12-18
    import signal_explorer as SE
    # a row also in the one table reuses All Leads' record (window.SXX, same index); only the rest are built here, after it
    # the index must be the All Leads list's own (window.SXX is built from those rows, ledger_leads order); keyed by the
    # ledger id first, so a split row (two builders on one site) opens its own record (2026-12-18: a held row opened another lead)
    tab = leads if leads is not None else SE.load(date)
    T = {}
    for i, r in enumerate(tab):
        for k in [r.get("ledger_id")] + [r.get("approve_id")] + (r.get("engine_ids") or "").split(";"):
            if k and k not in T:
                T[k] = i
    flat = [y for s in res["sections"] for x in s["groups"] for y in x["rows"]]
    extra = [y for y in flat if y["id"] not in T]
    X = explorer_details(date, [{"builder": y["builder"], "project": y["project"], "approve_id": y["id"], "lead_ids": y["id"], "metro": y["market"],
                                 "lots": y["lots"], "filed": y["filed"]} for y in extra], live or []) if extra else []
    ex = {id(y): len(tab) + k for k, y in enumerate(extra)}
    xi = {id(y): T[y["id"]] if y["id"] in T else ex[id(y)] for y in flat}
    # Ryan, 2026-12-23: "run every Elementix and web search first": the pie and the pills show only who can fill what our
    # searches did not find (fill); a search still owed is a check not run (g[5]), never a resolve; g[6] = searches that ran.
    RAN = {"elementix": "Elementix", "web": "web"}
    G = [[s["label"], x["label"], x.get("missing", ""), x.get("fill", x.get("sources", [])),
          [[y["builder"], y["project"], y["market"], y["lots"], y["filed"], y["rep"], y["why"], y.get("research", ""), xi[id(y)], y.get("stage", ""),
            1 if y.get("owed") else 0] for y in x["rows"]],
          x.get("not_run", 0), [RAN[k] for k in x.get("sources", []) if k in RAN]]
         for s in res["sections"] for x in s["groups"]]
    L = res.get("ledger") or {}
    nh = sum((L.get("not_held") or {}).values()) + L.get("passed", 0) + L.get("not_held_with_rep", 0)
    ok = L and L.get("held", -1) - L.get("held_with_rep", 0) == L.get("shown") and L.get("projects", -1) - L.get("held", 0) == nh
    import ledger_view as LV
    led = (f'<p class="hx-led" id="hx-led">Project Ledger, as of {e(LV.stamp(date)[0])}: <b>{L.get("projects", 0)}</b> projects = '
           f'<b>{L.get("held", 0)}</b> held + <b>{nh}</b> not held. Held = <b>{L.get("shown", 0)}</b> here + <b>{L.get("held_with_rep", 0)}</b> with a rep '
           f'(now or before; left out). {"Matches the ledger." if ok else "<b>Does not match the ledger: tell the trunk.</b>"}</p>') if L else ""
    SL = res.get("fill_labels") or HG.FILL
    # Ryan, 2026-12-23: "The Held at Gate tab should replace this section with a pie chart, showing the count of leads with
    # those issues" and "Instead of 'who can find it' swap to 'Specific Data Missing that can allow the Lead to pass the gate'".
    # The pie's legend keeps the filter: each label is a button (All, then one per kind of missing data).
    PIE = ["#0073E6", "#7A5AF8", "#F0B429", "#2E8B5E", "#D92D20", "#667085"]
    chips = ('<button type="button" class="chip" data-src="" aria-pressed="true">All<span class="n" data-sn=""></span></button>'
             + "".join(f'<button type="button" class="chip" data-src="{k}" aria-pressed="false"><i class="hx-sw" style="background:{PIE[i % len(PIE)]}"></i>{e(v)}<span class="n" data-sn="{k}"></span></button>' for i, (k, v) in enumerate(SL.items())))
    # presentation only, by the section label already in G: [gate name as on the Lead gates page, its plain question, run order]
    import master_leads as ML, gates_page as GP
    GQ = {d["id"]: d["q"] for d in GP.gate_docs()}
    DOC = {"entity_named": "entity", "address": "address", "timely": "timely", "homebuilder": "builder", "project": "lots",
           "not_financed": "loan", "theirs": "parcel", "contact_on_file": "contact"}
    RUN = [g for g, _ in ML.GATES]
    GM = {s["label"]: [ML.GATE_NAME.get(s["gate"], s["label"]), GQ.get(DOC.get(s["gate"]), ""), RUN.index(s["gate"]) if s["gate"] in RUN else 99]
          for s in res["sections"]}
    return ('<section class="gsec" id="sx-held" aria-label="Held at a gate, by gate" hidden><div class="gtool"><h2 title="Every project pushed back at a gate: one block per gate, in the order the gates run, with the specific issues it holds leads on, what would clear each and the specific data missing that can allow the lead to pass the gate. Projects that passed every gate, and projects allocated to a rep (now or before, on the ledger), are left out. Fix a whole issue, never one builder.">Held at a gate</h2>'
            '<span class="cnt" id="hx-n"></span><div class="hx-pw"><div class="hx-pie" id="hx-pie" role="img"></div><div class="hx-who" role="group" aria-label="Specific data missing that can allow the lead to pass the gate"><span class="hx-lbl">Specific data missing that can allow the lead to pass the gate:</span>' + chips + '</div></div>'
            '<span class="hint">We run every Elementix and web search first. The pie counts only what those searches did not find, by who can fill it; a lead whose search has not run yet is on the Processing to-do, not in the pie. Click a label to show only those issues; click an issue to see its leads.</span></div>'
            + led + '<div class="hx-gates" id="hx-b"></div></section>'
            '<script>(()=>{const G=' + json.dumps(G, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd")
            + ';const X=(window.SXX||[]).concat(' + json.dumps(X, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/").replace("\ufffd", "\\ufffd")
            + ')'
            + ';const SL=' + json.dumps(SL) + ';const PC=' + json.dumps(PIE) + ';const GM=' + json.dumps(GM, ensure_ascii=False).replace("</", "<\\/") + ';'
            'const b=document.getElementById("hx-b"),n=document.getElementById("hx-n"),q=document.getElementById("f-q");'
            'let mk="",src="";const open=new Set(),PO=new Set(),SHUT=new Set(),FIN=new Set();const E=v=>String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));'
            + SX_DETAIL_JS +
            'function rows(g){const t=(q&&q.value||"").trim().toLowerCase();return g[4].filter(r=>(!mk||r[2]===mk)&&(!t||(r[0]+" "+r[1]).toLowerCase().includes(t)))}'
            'const sum=a=>a.reduce((s,x)=>s+x.r.length,0),pl=k=>k===1?"lead":"leads";'
            'function leads(x){return `<div class="hx-lw"><table class="hx-p"><thead><tr><th class="ctl" aria-label="Every field"></th><th>Builder</th><th>Project</th><th>Market</th><th>Lots</th><th>Stage</th><th>Filed</th><th>Rep status</th>${x.u?"":"<th>Why held</th>"}<th>Research found</th></tr></thead><tbody>${'
            'x.r.map(r=>{const po=PO.has(r[8]);return `<tr class="hx-r${po?" open":""}" data-x="${r[8]}"><td class="ctl"><button type="button" class="cx" aria-expanded="${po}" aria-label="${po?"Hide":"Show"} every field for ${E(r[1]||r[0])}">▸</button></td><td title="${E(r[0])}">${E(r[0])}</td><td title="${E(r[1])}">${E(r[1])}</td><td>${E(r[2])}</td><td>${E(r[3])}</td><td title="${E(r[9])}">${E(r[9]||"—")}</td><td>${E(r[4]||"—")}</td><td>${E(r[5]||"Never with a rep")}</td>${x.u?"":`<td title="${E(r[6])}">${E(r[6])}</td>`}<td class="hx-rf" title="${E(r[7]||"Not searched yet")}">${r[7]?E(r[7]):\'<span class="clr">Not searched yet</span>\'}</td></tr>`'
            '+(po?`<tr class="sub hx-sub"><td colspan="${x.u?9:10}" data-xd="${r[8]}"></td></tr>`:"")}).join("")}</tbody></table></div>`}'
            'function issue(x){const g=x.g,o=open.has(x.i);return `<div class="hx-is"><div class="hx-row"><button type="button" class="hx-it" data-i="${x.i}" aria-expanded="${o}"><span class="hx-c" aria-hidden="true">▸</span><span>${E(g[1])}</span></button>'
            '<span class="hx-n" title="${x.r.length} ${pl(x.r.length)}">${x.r.length}</span><div class="clr"><span class="hx-k">What would clear it</span>${E(g[2]||"Nothing: outside the buy box")}</div>'
            '<div class="hx-w"><span class="hx-k">Specific data missing that can allow the lead to pass the gate</span>${g[6].length?`<span class="clr">${E(g[6].join(" and "))} searched: did not clear it</span> `:""}${g[3].length?g[3].map(k=>`<span class="pill hs-new">${E(SL[k]||k)}</span>`).join(""):(g[5]?"":\'<span class="clr">No one: it stays held</span>\')}${x.r.some(r=>r[10])?` <span class="pill hx-nr">${x.r.filter(r=>r[10]).length} not searched yet: on the Processing to-do</span>`:""}</div></div>${o?leads(x):""}</div>`}'
            'function gate(k,xs,tot){xs.sort((a,c)=>c.r.length-a.r.length||a.g[1].localeCompare(c.g[1]));const d=xs.filter(x=>x.g[3].length||x.g[5]),f=xs.filter(x=>!x.g[3].length&&!x.g[5]);'
            'const gn=sum(xs),fn=sum(f),pc=tot?gn*100/tot:0,ps=pc>0&&pc<1?"under 1%":Math.round(pc)+"%",m=GM[k]||[k,"",99],sh=SHUT.has(k),fo=FIN.has(k);'
            'return `<section class="hx-gb" aria-label="${E(m[0])}"><button type="button" class="hx-gh" data-g="${E(k)}" aria-expanded="${!sh}"><span class="hx-c" aria-hidden="true">▸</span>'
            '<span class="hx-gt"><b>${E(m[0])}</b><span class="hx-q">${E(m[1])}</span></span><span class="hx-gn"><b>${gn}</b> ${pl(gn)} held here · ${ps} of ${src?"these":"held"}</span>'
            '<span class="hx-bar" aria-hidden="true"><i style="width:${pc.toFixed(1)}%"></i></span></button>'
            '${sh?"":`<div class="hx-body"><div class="hx-row hx-hd" aria-hidden="true"><span>Issue</span><span>Leads</span><span>What would clear it</span><span>Specific data missing that can allow the lead to pass the gate</span></div>${d.map(issue).join("")}'
            '${fn?`<div class="hx-fin"><button type="button" class="hx-ft" data-f="${E(k)}" aria-expanded="${fo}"><span class="hx-c" aria-hidden="true">▸</span> No data can qualify these (outside the buy box) · ${fn} ${pl(fn)}</button>${fo?f.map(issue).join(""):""}</div>`:""}</div>`}</section>`}'
            'function draw(){const V=G.map((g,i)=>({g,i,r:rows(g),u:new Set(g[4].map(y=>y[6])).size===1})).filter(x=>x.r.length);'
            'const sn={"":0};V.filter(x=>x.g[3].length).forEach(x=>{const m=x.r.filter(r=>!r[10]).length;sn[""]+=m;x.g[3].forEach(k=>sn[k]=(sn[k]||0)+m)});'
            'document.querySelectorAll("#sx-held [data-sn]").forEach(s=>s.textContent=sn[s.dataset.sn]||0);'
            'const PK=Object.keys(SL),PT=PK.reduce((a,k)=>a+(sn[k]||0),0),pe=document.getElementById("hx-pie");if(pe){let a=0;const st=PK.map((k,i)=>{const v=sn[k]||0,f=PT?v*360/PT:0,c=PC[i%PC.length],r=`${c} ${a.toFixed(1)}deg ${(a+f).toFixed(1)}deg`;a+=f;return r});'
            'pe.style.background=PT?`conic-gradient(${st.join(",")})`:"var(--line)";pe.setAttribute("aria-label",PK.map(k=>`${SL[k]}: ${sn[k]||0}`).join("; "))}'
            'const S=V.filter(x=>!src||x.g[3].includes(src)),by=new Map();S.forEach(x=>{by.has(x.g[0])||by.set(x.g[0],[]);by.get(x.g[0]).push(x)});'
            'const ks=[...by.keys()].sort((a,c)=>(GM[a]||[0,0,99])[2]-(GM[c]||[0,0,99])[2]),tot=sum(S),fn=sum(S.filter(x=>!x.g[3].length));'
            'n.textContent=tot+" "+pl(tot)+" held"+(src?" that this search could qualify":"")+" · "+ks.length+" gates · "+S.length+" issues"+(fn?" · "+fn+" no data can qualify":"");'
            'b.innerHTML=ks.length?ks.map(k=>gate(k,by.get(k),tot)).join(""):`<p class="hx-none">No held lead matches these filters.</p>`;'
            'b.querySelectorAll("td[data-xd]").forEach(td=>sxDetail(td,+td.dataset.xd))}'
            'const refocus=s=>{const c=b.querySelector(s);if(c)c.focus()};'
            'b.addEventListener("click",ev=>{if(ev.target.closest("a,tr.hx-sub")||String(getSelection()).trim())return;const pr=ev.target.closest("tr.hx-r");if(pr){const k=+pr.dataset.x;PO.has(k)?PO.delete(k):PO.add(k);draw();if(ev.target.closest(".cx"))refocus(`tr.hx-r[data-x="${k}"] .cx`);return}'
            'const gh=ev.target.closest(".hx-gh");if(gh){const k=gh.dataset.g;SHUT.has(k)?SHUT.delete(k):SHUT.add(k);draw();refocus(`.hx-gh[data-g="${CSS.escape(k)}"]`);return}'
            'const ft=ev.target.closest(".hx-ft");if(ft){const k=ft.dataset.f;FIN.has(k)?FIN.delete(k):FIN.add(k);draw();refocus(`.hx-ft[data-f="${CSS.escape(k)}"]`);return}'
            'const it=ev.target.closest(".hx-it");if(it){const i=+it.dataset.i;open.has(i)?open.delete(i):open.add(i);draw();refocus(`.hx-it[data-i="${i}"]`)}});'
            'document.querySelectorAll("#sx-held [data-src]").forEach(c=>c.onclick=()=>{src=c.dataset.src;document.querySelectorAll("#sx-held [data-src]").forEach(o=>o.setAttribute("aria-pressed",String(o===c)));draw()});'
            'const M=document.getElementById("metros");if(M)M.addEventListener("click",ev=>{const x=ev.target.closest(".chip");if(x){mk=x.dataset.metro||"";draw()}});'
            'if(q)q.addEventListener("input",draw);const r=document.getElementById("f-reset");if(r)r.addEventListener("click",()=>{mk="";setTimeout(draw)});'
            'draw()})();</script>')


# setView in Keenan's app.js knows two views (b, p); the Held view (h) hides what Projects hides. Each patch must apply once.
# Ryan, 2026-12-18 (align with the Lead Ledger): the b view shows All Builders (#sx-bld, the ledger's builders); Keenan's
# Builders grid and its project pane stay in the page, never shown, as his projects grid does
HX_PATCH = [("r.classList.toggle('v-p', v === 'p')", "(r.classList.toggle('v-p', true), r.classList.toggle('v-lb', v === 'b'))"),
            ("setHidden('#builders, #projects', v === 'p')", "setHidden('#builders, #projects', true);setHidden('#sx-bld', v !== 'b')"),
            ("setHidden('#sx-one', v !== 'p')", "setHidden('#sx-one', v !== 'p');setHidden('#sx-held', v !== 'h')"),
            ("if (v === 'p') setHidden('#split', true); else paneChrome();", "setHidden('#split', true);"),
            ("if (BX.view !== 'p') paneChrome();", "")]


RADAR_INT = {"sheet_row", "lots", "homes_permitted", "homes_sold", "builder_projects_in_list", "first_year", "last_year"}
RADAR_FLOAT = {"acres", "lat", "lon", "months_in_stage"}


def radar_sheet(date, keys):
    """Ryan, 2026-12-17 ("C"): the Explorer's header and All Builders read the newest copy of Keenan's sheet on or before
    the run date (data/sheet-<d>/projects.csv, builders.csv), not the 24 Nov export in radar/data. Same columns as that
    export; sheet_row = the row in the sheet (CSV row + 1). Subdivided projects: the buy box only (rules lot_band). Returns (projects, builders, as_of label) or None when no copy has both files."""
    import csv, glob
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??"))
                   if os.path.basename(d)[6:] <= (date or "9999") and all(os.path.exists(os.path.join(d, f)) for f in ("projects.csv", "builders.csv")))
    if not snaps:
        return None

    def typed(r, cols, i):
        out = {"sheet_row": i + 2}
        for k in cols:
            if k == "sheet_row":
                continue
            v = (r.get(k) or "").strip()
            if not v:
                out[k] = None
            elif k in RADAR_FLOAT:
                try:
                    out[k] = float(v.replace(",", ""))
                except ValueError:
                    out[k] = v
            elif k in RADAR_INT or (k.startswith(("projects_", "homes_", "pct_", "active_", "lots_"))):
                try:
                    f = float(v.replace(",", ""))
                    out[k] = int(f) if f.is_integer() else f
                except ValueError:
                    out[k] = v
            else:
                out[k] = v
        return out

    s = snaps[-1]
    P = [typed(r, keys["projects"], i) for i, r in enumerate(csv.DictReader(open(os.path.join(s, "projects.csv"), encoding="utf-8")))]
    # land and plan rows stay; a subdivided project must sit in the buy box (rules lot_band: min lots, blank in or out)
    lb = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["lot_band"]
    inbox = lambda n: (not lb.get("blank_is_outside")) if not isinstance(n, (int, float)) else (n >= lb["min"] and (lb.get("max") is None or n <= lb["max"]))
    P = [p for p in P if p.get("type") != "Project (subdivided)" or inbox(p.get("lots"))]
    B = [typed(r, keys["builders"], i) for i, r in enumerate(csv.DictReader(open(os.path.join(s, "builders.csv"), encoding="utf-8")))]
    try:   # the sheet's own last edit (Drive modifiedTime), else the copy's date
        mt = json.load(open(os.path.join(s, "raw", "meta.json"), encoding="utf-8")).get("modifiedTime", "")[:10]
    except (OSError, ValueError):
        mt = ""
    import datetime as dt
    d = dt.date.fromisoformat(mt or os.path.basename(s)[6:])
    return P, B, f"{d.day} {d:%b %Y}"


def radar_page(date=None):
    idx = open(os.path.join(RADAR, "index.html"), encoding="utf-8").read()
    idx = re.sub(r'<meta[^>]*>|<link[^>]*href="bx\.css"[^>]*>|<script src="[^"]*"></script>', "", idx)
    css = open(os.path.join(RADAR, "bx.css"), encoding="utf-8").read()
    data = {}
    for k in ("projects", "builders", "hubspot_matches"):
        d = json.load(open(os.path.join(RADAR, "data", k + ".json"), encoding="utf-8"))
        data[k] = d["rows"] if isinstance(d, dict) else d
    fresh = radar_sheet(date, {k: list(data[k][0].keys()) for k in ("projects", "builders")}) if date else None
    if fresh:
        data["projects"], data["builders"], asof = fresh
        lbmin = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["lot_band"]["min"]
        old = ("<span>Data as of 24 Nov 2026</span>", "“builders and projects for Elington”, as of 24 Nov 2026.")
        assert all(idx.count(o) == 1 for o in old), "Signal Explorer: the 'Data as of' labels moved; the sheet date cannot be set"
        idx = idx.replace(old[0], f"<span>Lead data as of {asof}</span>").replace(
            old[1], f"“builders and projects for Elington”, as of {asof} (projects in the buy box: {lbmin}+ lots).")
    data["hubspot_matches"] = REG.drop_wrong_matches(data["hubspot_matches"])   # a person's "different" verdict is final
    live, data["projects_live_meta"] = live_projects(date)
    data["projects_live"] = "__LIVE__"   # sent column by column, unpacked on load (pack_columns)
    unpack = LIVE_UNPACK + "(" + str(len(live)) + "," + pack_columns(live) + ")"
    shim = SHIM.replace("__RADAR_DATA__", json.dumps(data, separators=(",", ":")).replace('"__LIVE__"', unpack, 1).replace("</", "<\\/"))
    code = "\n".join(open(os.path.join(RADAR, f), encoding="utf-8").read() for f in ("calc.js", "grid.js", "app.js"))
    # Ryan, 2026-12-07: "move the Builder Stage Radar section to a new tab called Signal Explorer, Next to the Signal Radar"
    # Ryan, 2026-12-16 ("combines all together into 1"): the one project table leads the tab; Keenan's source views
    # (his consolidated tab, builders, HubSpot matches) stay below, folded, for reference only
    import signal_explorer as SE
    leads, li = ledger_leads(date, SE.load(date)) if date else ([], {})
    one = explorer_table(date, live, leads) if date and leads else ""
    if one:   # the Projects view shows the one list; Keenan's own projects grid stays in the page, never shown (its draws still run)
        sec, scr = one.split("<script>", 1)
        idx = idx.replace('<section class="gsec" id="plive" aria-label="Projects" hidden>', sec + '<section class="gsec" id="plive-keenan" aria-label="Projects" hidden>', 1)
        idx = idx.replace("setHidden('#plive'", "setHidden('#sx-one'")
        code = code.replace("setHidden('#plive', v !== 'p')", "setHidden('#sx-one', v !== 'p')")
        tail = "\n<script>" + scr
        held = held_table(date, live, leads)
        if held:   # the Held view: a third tab after Builders | Projects (Ryan, 2026-12-17)
            hsec, hscr = held.split("<script>", 1)
            idx = idx.replace('<section class="gsec" id="plive-keenan"', hsec + '<section class="gsec" id="plive-keenan"', 1)
            import held_groups as HG, ledger_view as LV
            hg = HG.load(date)
            tot, ha, ho = hg["held"], hg.get("held_allocated", 0), hg.get("held_other", 0)
            # All Builders: the ledger's builders (builders_table); Keenan's Builders grid stays in the page, never shown
            bt, nb = builders_table(leads)
            bhtml, bjs = bt.split("<script>", 1)
            idx = idx.replace('<section class="gsec" id="builders" aria-label="Builders">', bhtml + '<section class="gsec" id="builders" aria-label="Builders">', 1)
            # Ryan, 2026-12-17: "Move the Held at Gate tab to the first, far left, then show 'all Leads' then 'all Builders'",
            # Held opens first, and the "How stages, stalled" explainer is removed.
            # Ryan, 2026-12-18: "Show a count next to the Held at Gate, All Leads an All Builders in parenthesis. Does this
            # artifact align with the Lead Ledger? (it should)": each count is what its view lists, and equals the Project Ledger
            asof = asof_label(li["as_of"])
            nl = len(leads)
            # Ryan, 2026-12-18: "then show all leads, including those sent to the reps. and show that status in the ALL LEADS tab"
            ls = collections.Counter(x.get("lgroup") for x in leads)
            shown = {k: ls[k] for k in LV.LEAD_GROUPS}
            rn = shown["with a rep now"] + shown["with a rep before"]
            nob = sum(1 for x in leads if not x.get("ledger_builder_id") or str(x["ledger_builder_id"]).startswith("nb:"))
            tip = {"h": f"Projects held at gates 1-5 on the Project Ledger as of {asof}: ledger held ({tot + ha + ho}), less {ha} already with a rep"
                        + (f" and {ho} held at approval" if ho else "") + ". Every lead, with its status, is in All Leads.",
                   "p": f"Every lead on the Project Ledger as of {asof}, including {rn} with a rep. One row each: "
                        + "; ".join(f"{LEAD_GROUP[k]} {shown[k]}" for k in LV.LEAD_GROUPS) + "."
                        + (f" The list shows {MASTER_INFO['leads']} leads: {MASTER_INFO['folded']} same-site rows are folded into one lead each (D-080)." if MASTER_INFO.get("folded") else ""),
                   "b": f"Every builder named on a Project Ledger lead as of {asof}, with a rep included ({nb} = the ledger's {li['lead_builders']} builders). "
                        f"{nob} leads name no builder and are counted in All Leads only."}
            bb = '<button class="tab" role="tab" type="button" data-view="b" aria-selected="true">Builders</button>'
            btn = '<button class="tab" role="tab" type="button" data-view="p" aria-selected="false">Projects</button>'
            assert idx.count(btn) == 1 and idx.count(bb) == 1, "Signal Explorer: the view buttons moved; the Held tab cannot be added"
            tt = lambda k: f' title="{html.escape(tip[k])}"'
            # Ryan, 2026-12-23: "Move the All Leads tab to the first, on the far left. The Signal Explorer tab should default to
            # opening up on this tab. then show Held at Gate second."
            idx = idx.replace(bb + "\n" + btn, btn.replace('"false"', '"true"').replace(">Projects<", f"{tt('p')}>All Leads ({MASTER_INFO.get('leads', nl)})<") + "\n"
                              + f'<button class="tab" role="tab" type="button" data-view="h" aria-selected="false"{tt("h")}>Held at a gate ({tot})</button>\n'
                              + bb.replace('"true"', '"false"').replace(">Builders<", f"{tt('b')}>All Builders ({nb})<"), 1)
            LV.record(date, "Signal Explorer tabs", {"leads": nl, "lead_builders": nb, "lead_status": shown, "held": tot + ha + ho, "held_tab": tot,
                                                     "held_allocated": ha, "held_other": ho, "with_rep": rn, "as_of": li["as_of"]})
            assert 'data-view="h"' in idx, "Signal Explorer: Builders and Projects buttons are no longer adjacent"
            idx, nd = re.subn(r'<details class="legend" id="definitions">.*?</details>', "", idx, count=1, flags=re.S)
            assert nd == 1, "Signal Explorer: the How stages explainer moved"
            tail += "\n<script>try{const h=document.querySelector('#vsw .tab[data-view=p]');if(h)h.click()}catch(_){}</script>"
            for a, b in HX_PATCH:
                assert code.count(a) == 1, "Signal Explorer: setView changed; Held patch missing: " + a
                code = code.replace(a, b)
            tail += "\n<script>" + hscr + "\n<script>" + bjs
    else:
        tail = ""
    return (f"<style>{css}</style>\n<style>{SX_CSS}{ML_CSS}{HX_CSS}</style>\n{idx}\n<script>\n{shim}\n{code}\ndash._all();\n</script>{tail}")


def signal_radar_page(date):
    """The Signal Radar tab: Keenan's leads to triage (the Builder Stage Radar moved to Signal Explorer)."""
    th, tj = triage_section(date) if date else ("", "")
    return f"<style>{TRIAGE_CSS}</style>\n{th or '<p>No lead triage file for this run.</p>'}\n<script>\n{tj}\n</script>"


GTM_CSS = """
.fb h3{font:600 15px var(--f-head);margin:0 0 8px}.fb h3 small{font:400 13px var(--f-body);color:var(--muted)}
.fb-note{display:flex;gap:12px;align-items:flex-start;border-radius:12px;padding:14px 16px;margin:0 0 14px;font-size:15px;border:2px solid}
.fb-note .ic{font-size:26px;line-height:1}.fb-note.sug{background:color-mix(in srgb,var(--warn) 16%,var(--panel));border-color:var(--warn)}.fb-note.sug .ic{color:var(--warn)}
.fb-note.wat{background:color-mix(in srgb,var(--accent) 10%,var(--panel));border-color:var(--accent)}.fb-note.wat .ic{color:var(--accent)}
.fb-note.ok{background:color-mix(in srgb,var(--ok) 12%,var(--panel));border-color:var(--ok)}.fb-note.ok .ic{color:var(--ok)}
.fb-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,300px);gap:16px}@media(max-width:900px){.fb-grid{grid-template-columns:minmax(0,1fr)}.fb-r{order:-1}}
.fb-set{display:flex;flex-direction:column;gap:8px}.fb-set button{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;gap:2px;padding:10px 12px;border:1.5px solid var(--line);border-radius:10px;min-height:44px}
.fb-set button[aria-checked=true]{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent) inset}.fb-set button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.fb-set small{color:var(--muted);font-size:12.5px}.fb-set .m{font-size:12.5px;color:var(--muted)}.fb-set .m b{color:var(--fg)}
.fb .fl{display:inline-block;border-radius:6px;padding:0 6px;font-weight:600;font-size:12.5px}.fb .fl.y{background:color-mix(in srgb,var(--ok) 18%,transparent)}.fb .fl.n{background:color-mix(in srgb,var(--bad) 16%,transparent)}.fb .fl.u{background:var(--line)}
.fb .ag{font-weight:600;font-size:12.5px}.fb .ag.y{color:var(--ok)}.fb .ag.n{color:var(--bad)}
body{--bg:var(--k-bg);--panel:var(--k-surface);--fg:var(--k-text);--muted:var(--k-text-2);--line:var(--k-border);--accent:var(--k-action);--ok:var(--k-ok);--warn:var(--k-warn);--bad:var(--k-bad);
--f-body:Inter,system-ui,-apple-system,Segoe UI,sans-serif;--f-head:"Space Grotesk",Inter,system-ui,sans-serif;
background:var(--bg);color:var(--fg);font:14px/1.5 var(--f-body);padding:16px max(16px,env(safe-area-inset-right,0px)) 40px max(16px,env(safe-area-inset-left,0px))}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 14px}
.card h2{font:600 17px/1.25 var(--f-head);margin:0 0 2px}
.card .note{color:var(--muted);font-size:13px;margin:0 0 10px}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font:600 12px var(--f-body);color:var(--muted);padding:6px 10px 6px 0;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:8px 10px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}
td.k{font-weight:600}td.d{white-space:nowrap;color:var(--muted);font-size:12.5px}
.st{display:inline-block;border-radius:4px;padding:1px 8px;font-size:12px;font-weight:600;border:1px solid var(--line);white-space:nowrap}
.st.todo{color:var(--warn);border-color:var(--warn)}.st.done{color:var(--ok);border-color:var(--ok)}.st.blocked{color:var(--bad);border-color:var(--bad)}
@media(max-width:700px){thead{display:none}table,tbody,tr,td{display:block;width:100%}tr{border-bottom:1px solid var(--line);padding:6px 0}td{border:0;padding:2px 0}td.d{white-space:normal}}
"""


def refill_section(date):
    """Ryan, 2026-12-06: "remove the refills paused on both, that Is something that can go to the GTM Strategist tab"."""
    try:
        rp = json.load(open(os.path.join(ROOT, "rules", "rough-approved.json"), encoding="utf-8")).get("refill_paused") or {}
    except (OSError, ValueError):
        return ""
    if not rp.get("value"):
        return ""
    e = lambda v: html.escape(str(v if v is not None else ""))
    opens = []
    try:
        st = A.F.rough_state(date) if hasattr(A, "F") else __import__("facts").rough_state(date)
        if st is None:
            raise OSError("no Rough view")
        for tag, r in (st.get("reps") or {}).items():
            n = sum(1 for x in (r.get("slots") or []) if x.get("status") == "filled")
            opens.append(f"{tag.title()} {__import__('facts').rough_size() - n} open")
    except (OSError, ValueError):
        pass
    return (f'<section class="card" id="refill"><h2>Rough refill: paused <span class="k-chip" data-tone="warn">since {e(rp.get("since"))}</span></h2>'
            f'<p class="note">{e(rp.get("by", "Ryan"))} paused the automatic refill; open slots stay open until you allocate or lift the pause. '
            f'{e(" · ".join(opens))}.</p><p class="note">Lift it by telling Claude "lift the refill pause".</p></section>')


def bad_leads_section(date):
    """Ryan, 2026-12-18 ("a"): every builder a rep sent back with the Call Sheets "Bad lead" button, for Ryan's review.
    Pending ones are already out of the rep's Rough and held from the refill (scripts/bad_leads.py). Agree keeps it held
    with the rep's reason; Disagree sends it back to the Allocation Pool. Each click queues a loan_requests doc (kind
    "bad_lead_review") that the morning run reads; nothing changes in HubSpot."""
    import bad_leads as BL
    e = lambda v: html.escape(str(v if v is not None else ""))
    rows = BL.statuses(BL.reports_path(date), BL.reviews_dir(date), date)
    pend = [r for r in rows if r["status"] == "pending"]
    body = "".join(
        f'<tr data-k="{e(r["key"])}" data-at="{e(r.get("at"))}"><td>{e(str(r.get("at"))[:10])}</td><td>{e(r.get("rep"))}</td>'
        f'<td>{e(r.get("builder"))}</td><td>{e(r.get("project") or "not on record")}</td><td><b>{e(r.get("reason"))}</b>'
        f'{("<br><small>" + e(r.get("note")) + "</small>") if r.get("note") else ""}</td>'
        f'<td class="bl-st">{e({"pending": "Waiting on you", "agreed": "Agreed: held", "disagreed": "Back in the Pool", "data_arrived": "Data arrived: back in the Pool"}[r["status"]])}</td>'
        f'<td><button type="button" class="k-btn k-sm" data-bl="agree">Agree</button> '
        f'<button type="button" class="k-btn k-sm" data-bl="disagree">Disagree</button></td></tr>'
        for r in sorted(rows, key=lambda r: (r["status"] != "pending", str(r.get("at"))), reverse=False))
    table = (f'<div class="tw"><table><thead><tr><th>Sent</th><th>Rep</th><th>Builder</th><th>Project</th><th>Reason</th>'
             f'<th>Status</th><th>Your call</th></tr></thead><tbody>{body}</tbody></table></div>') if rows else '<p class="note">No bad leads sent back.</p>'
    return (f'<section class="card" id="bad-leads"><h2>Bad leads <span class="note">{len(pend)} waiting on you</span></h2>'
            '<p class="note">Builders a rep sent back with the Bad lead button. They are already out of the rep\'s Rough, and the slot '
            'refills next morning. <b>Agree</b>: stays held with the rep\'s reason (No date, No address and No contact come back when the '
            'data arrives). <b>Disagree</b>: back to the Allocation Pool. Applied at the next update.</p>'
            f'{table}<p id="bl-msg" class="note" role="status"></p>'
            '<script>(()=>{let DB=null,UID="";const m=document.getElementById("bl-msg"),say=t=>{m.textContent=t};'
            'const did=k=>String(k).replace(/[^A-Za-z0-9_.~:@+-]/g,"_").slice(0,200);'
            'const sec=document.getElementById("bad-leads");'
            'sec.addEventListener("click",ev=>{const b=ev.target.closest("button[data-bl]");if(!b)return;const tr=b.closest("tr"),v=b.dataset.bl;'
            'if(!DB){say("Your call needs the saved store, which is not available here; tell Claude in chat instead.");return}'
            'const at=new Date().toISOString();b.disabled=true;'
            'DB.collection("loan_requests").doc(did("bad-lead-"+tr.dataset.k+"-"+at)).set({kind:"bad_lead_review",key:tr.dataset.k,report_at:tr.dataset.at,decision:v,at,by:UID,status:"requested"})'
            '.then(()=>{tr.querySelector(".bl-st").textContent=v==="agree"?"Agreed: held (next update)":"Back to the Pool (next update)";say("Saved. Applied at the next update.")})'
            '.catch(er=>say("Not saved ("+((er&&er.code)||"error")+"). Try again, or tell Claude in chat."))'
            '.finally(()=>{b.disabled=false})});'
            '(async()=>{try{const c=window.claude;DB=c&&c.use?await c.use("db"):null;try{const u=await c.use("user");UID=u?((await u.id())||""):""}catch(_){}'
            'if(DB)DB.collection("loan_requests").onSnapshot(sn=>{const w={};sn.docs.forEach(d=>{const x=d.data()||{};if(x.kind==="bad_lead_review"&&(!w[x.key]||x.at>w[x.key].at))w[x.key]=x});'
            'sec.querySelectorAll("tr[data-k]").forEach(tr=>{const x=w[tr.dataset.k];if(x&&x.report_at===tr.dataset.at&&x.status==="requested")'
            'tr.querySelector(".bl-st").textContent=x.decision==="agree"?"Agreed: held (next update)":"Back to the Pool (next update)"})},()=>{})}catch(_){}})()})();</script></section>')


def rough_size_section(date):
    """Ryan, 2026-12-10: "Add the functionality to the GTM Strategist to be able to change the size of the rough". The size
    lives in rules daily_cap.hand_per_rep_per_loop; this card queues a change (db loan_requests, kind "rough_size") that the
    morning run applies with scripts/rough_size.py and rough.py, logged with Ryan's words. Every page reads the new size."""
    import facts as _F
    n = _F.rough_size()
    hi = int(_F.RULES["daily_cap"].get("hand_ceiling") or 115)
    return (f'<section class="card" id="rough-size"><h2>Rough size</h2>'
            f'<p class="note">Slots per rep in the Rough. Today: <b>{n}</b>. A larger size opens slots that fill through the Allocation Pool; '
            f'a smaller size closes open slots only (no builder loses a slot). Applied at the next morning run (6:02 am ET, weekdays), and logged on the Rules timeline.</p>'
            f'<div class="k-bh-chips" style="align-items:center;gap:8px"><label>New size <input id="rsz-n" type="number" min="5" max="{hi}" value="{n}" style="width:5em"></label>'
            f'<button type="button" class="k-btn k-primary k-sm" id="rsz-go">Change size</button><span id="rsz-msg" class="note" role="status"></span></div>'
            f'<script>(()=>{{const CUR={n},HI={hi};let DB=null,UID="";const m=document.getElementById("rsz-msg"),say=t=>{{m.textContent=t}};'
            'const did=k=>String(k).replace(/[^A-Za-z0-9_.~:@+-]/g,"_").slice(0,200);'
            'document.getElementById("rsz-go").addEventListener("click",()=>{const v=parseInt(document.getElementById("rsz-n").value,10);'
            'if(!(v>=5&&v<=HI)){say("Pick a size from 5 to "+HI+".");return}if(v===CUR){say("The Rough is already "+CUR+".");return}'
            'if(!DB){say("Changing the size needs the saved store, which is not available here; tell Claude in chat instead.");return}'
            'const at=new Date().toISOString();DB.collection("loan_requests").doc(did("rough-size-"+at)).set({kind:"rough_size",size:v,at,by:UID,status:"requested"})'
            '.then(()=>say("Queued: the Rough goes from "+CUR+" to "+v+" per rep at the next morning run (6:02 am ET)."))'
            '.catch(er=>say("Not saved ("+((er&&er.code)||"error")+"). Try again, or tell Claude in chat."))});'
            '(async()=>{try{const c=window.claude;DB=c&&c.use?await c.use("db"):null;try{const u=await c.use("user");UID=u?((await u.id())||""):""}catch(_){}'
            'if(DB)DB.collection("loan_requests").onSnapshot(sn=>{let w=null;sn.docs.forEach(d=>{const x=d.data()||{};if(x.kind==="rough_size"&&x.status==="requested"&&(!w||x.at>w.at))w=x});'
            'if(w)say("Waiting for the next update: "+CUR+" to "+w.size+" per rep (asked "+String(w.at).slice(0,16).replace("T"," ")+" UTC).")},()=>{})}catch(_){}})()})();</script></section>')


def decisions_section(date):
    """Ryan, 2026-12-11 ("C"): the rules in force, one line each, generated from data/decisions.csv (scripts/decisions.py);
    no history here (that lives in ryan-principles.md). Ron reads the HubSpot ones on this page."""
    p = os.path.join(ROOT, "runs", date, "decisions-in-force.json")
    if not os.path.exists(p):
        return ""
    m = json.load(open(p, encoding="utf-8"))
    e = lambda v: html.escape(str(v if v is not None else ""))
    ron = {x["id"] for x in m.get("ron", [])}
    chip = ' <span class="k-chip">Ron</span>'
    li = "".join("<li>" + e(x["line"]) + (chip if x["id"] in ron else "") + "</li>" for x in m.get("all", []))
    return ('<section class="card" id="rules-in-force"><h2>Rules in force</h2><p class="note">One line per settled or trial decision, '
            'from the decisions register (reference/decisions.md). Items marked Ron are his HubSpot rules.</p><ul>' + li + '</ul></section>\n')


def funnel_section(date):
    """Ryan, 2026-12-10 ("A with conditions"; "a" shadow first): one funnel for every live project, the 6 gates in the rules' order.
    Shown here only; nothing is dealt from it until Ryan turns it live (rules intake.verify.one_funnel.mode)."""
    p = os.path.join(ROOT, "runs", date, "qualified.json")
    if not os.path.exists(p):
        return ""
    m = json.load(open(p, encoding="utf-8"))
    e = lambda v: html.escape(str(v if v is not None else ""))
    top = lambda x: "; ".join("%s (%s)" % (s_["why"], s_["n"]) for s_ in x["stops"][:3])
    rows = "".join(f'<tr><td>{e(x["gate"])}</td><td class="n">{x["in"]}</td><td class="n">{x["kept"]}</td>'
                   f'<td>{e(top(x))}</td></tr>' for x in m["cascade"])
    q = "".join(f'<li><b>{e(x["builder"])}</b>, {e(x["project"])} · {e(x["lots"])} lots · {e(x["metro"])} · {e(x["source"])}</li>' for x in m["qualified"])
    i = m["inputs"]
    return (f'<section class="card" id="one-funnel"><h2>One funnel <span class="k-chip" data-tone="warn">{e(m["mode"])}</span></h2>'
            f'<p class="note">{i["projects_live"]} live projects from Projects &amp; land + {i["lead_tabs"]} leads from the lead upload '
            f'({i["deduped"]} duplicates removed), every builder gated in this order. Unknown is waiting, never a pass. In shadow mode the Pool keeps '
            f'today\'s rules; this shows what the gates would deal.</p>'
            f'<table class="k-table"><thead><tr><th>Gate</th><th class="n">In</th><th class="n">Kept</th><th>Top stops</th></tr></thead><tbody>{rows}</tbody></table>'
            f'<h3>Qualified ({len(m["qualified"])} projects)</h3><ul>{q or "<li>none</li>"}</ul></section>')


def passed_section(date):
    """Builders passed on Allocation, for Ryan's Friday clean-up (Ryan, 2026-12-06). This page cannot read the shared
    app's picks live (they live in that page's database), so it reads the newest picks snapshot on or before the run
    date: runs/<date>/launch/picks-snapshot.json, refreshed from the shared picks before the private app is built."""
    import glob
    e = lambda v: html.escape(str(v if v is not None else ""))
    snaps = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "launch", "picks-snapshot.json")) if x.split(os.sep)[-3] <= date)
    if not snaps:
        return '<section class="card" id="friday-cleanup"><h2>Friday clean-up: passed builders</h2><p class="note">No picks snapshot on record.</p></section>'
    picks = json.load(open(snaps[-1], encoding="utf-8"))
    passed = sorted(b for b, w in picks.items() if w == "Pass")
    al = os.path.join(ROOT, "runs", date, "launch", "allocation.html")
    cards = {}
    if os.path.exists(al):
        s = open(al, encoding="utf-8").read()
        i = s.find("const D=")
        cards = {c.get("sheet_builder"): c for c in json.JSONDecoder().raw_decode(s[i + 8:])[0]} if i >= 0 else {}
    as_of = snaps[-1].split(os.sep)[-3]
    # Ryan, 2026-12-07: "remove the two projects that are Priority Projects - that just means the Builder has already engaged
    # with them": a pass on a Priority Projects builder is not a clean-up item
    passed = [b for b in passed if cards.get(b, {}).get("band") != 1]
    rows = "".join(f'<tr><td>{e(b)}</td><td>{e(cards.get(b, {}).get("project", "not on record"))}</td><td>{e(cards.get(b, {}).get("market", ""))}</td>'
                   f'<td>{e(cards.get(b, {}).get("stage_short", ""))}</td><td>{e(cards.get(b, {}).get("loan_check", "") or "not run")}</td>'
                   f'<td>{e(cards.get(b, {}).get("group_label", ""))}</td></tr>' for b in passed)
    body = (f'<div class="tw"><table><thead><tr><th>Builder</th><th>Project</th><th>Market</th><th>Stage</th><th>Loan check</th><th>Group</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>') if passed else '<p class="note">No builder is passed.</p>'
    return (f'<section class="card" id="friday-cleanup"><h2>Friday clean-up: passed builders · {len(passed)}</h2>'
            f'<p class="note">Passed on Allocation, so they are off the Priority groups. Each Friday: keep the pass, or tell Claude to clear it and the '
            f'builder returns to Allocation. Shared picks as of {e(as_of)}.</p>{body}</section>')


def rough_log_section(date, S=None, today=None):
    """Ryan, 2026-12-08: "A, build the Rough log on the GTM tab" (scripts/rough_log.py). Rebuilt on every build from the
    newest rough-state.json and HubSpot pull; a live patch passes the app's card histories (S) for a fresher read."""
    import importlib.util as iu
    sp = iu.spec_from_file_location("rough_log", os.path.join(ROOT, "scripts", "rough_log.py"))
    RL = iu.module_from_spec(sp); sp.loader.exec_module(RL)
    st, hp = RL.newest(RL.F.ROUGH_VIEW, date), RL.newest("builder-history.csv", date)
    if not st:
        return ""
    import funnel as FN   # Ryan, 2026-12-09 ("go"): the Rough log reads the funnel log (data/events/funnel.csv)
    EV = FN.load()
    H = RL.hist_from_funnel(EV) if EV else RL.Hist().add_csv(hp).add_csv(RL.newest("rough-activity-hubspot.csv", today or date))
    locks, eng, as_of = set(), {}, os.path.basename(os.path.dirname(hp)) if hp else "not pulled"
    if S:
        H.add_cards(S)
        for rep, R_ in S.get("reps", {}).items():
            for c in R_.get("cards", []):
                if c.get("lock"):
                    locks.add((rep, RL.F.bkey(c.get("builder"))))
            for m in R_.get("mine", []):
                if m.get("engaged_date"):
                    eng[(rep, RL.F.bkey(m.get("builder")))] = m["engaged_date"]
            for x in (R_.get("rough") or {}).get("engaged", []):
                eng[(rep, RL.F.bkey(x.get("builder")))] = x.get("date")
        as_of = S.get("_pulled_at") or as_of
    td = RL.R.parse_day(today or date)
    state = RL.state_from_funnel(EV, today or date) if EV else json.load(open(st, encoding="utf-8"))
    rows = RL.build(state, H, td, RL.load_checks(date), locks, eng)
    return RL.render(rows, as_of, "from the funnel log, data/events/funnel.csv" if EV else f"slots from {os.path.relpath(st, ROOT)}")


def rules_timeline_section():
    """Ryan, 2026-12-08: "there must be a log kept with the changes, as well as a timeline" (scripts/rules_log.py)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import rules_log as RLG
    return RLG.timeline_html()


def journey_section(date):
    """Ryan, 2026-12-07: "Keep a log or record of the projects that have made it through these checks and progressed to
    Allocation tab and eventually Call Sheets" (data/progress-log.csv, scripts/progress_log.py)."""
    import importlib.util as iu
    sp = iu.spec_from_file_location("progress_log", os.path.join(ROOT, "scripts", "progress_log.py"))
    PL = iu.module_from_spec(sp); sp.loader.exec_module(PL)
    J = PL.journey()
    if not J:
        return ""
    e = lambda v: html.escape(str(v if v is not None else ""))
    stages = [("approved", "Approved"), ("loan checked", "Loan check"), ("on Allocation", "Allocation"), ("released", "Released"), ("in Rough", "Call Sheet")]
    n = {k: sum(1 for j in J.values() if k in j["stages"]) for k, _ in stages}
    funnel = " → ".join(f"<b>{n[k]}</b> {lab}" for k, lab in stages)
    def cell(j, k):
        v = j["stages"].get(k)
        if k == "in Rough" and not v and "not added" in j["stages"]:
            return f'<td class="note">not added: {e(j["stages"]["not added"][1])}</td>'
        return f'<td>{e(v[0][5:]) + (" · " + e(v[1]) if k in ("loan checked",) else "")}</td>' if v else '<td class="note">·</td>'
    rows = "".join(f'<tr><td>{e(j["builder"])}<br><span class="note">{e(j["project"])}</span></td>' + "".join(cell(j, k) for k, _ in stages) + "</tr>"
                   for _id, j in sorted(J.items(), key=lambda kv: (-len(kv[1]["stages"]), kv[1]["builder"])))
    return (f'<section class="card" id="journey"><h2>Lead journey · {len(J)} leads</h2><p class="note">Every Signal Radar lead you approved and how far it got: {funnel}. '
            f'One record per step, kept in data/progress-log.csv.</p><div class="tw"><table><thead><tr><th>Builder · project</th>'
            + "".join(f"<th>{lab}</th>" for _, lab in stages) + f'</tr></thead><tbody>{rows}</tbody></table></div></section>')


def engage_docs(date):
    """Saved engagement checks (runs/<date>/launch/engage-checks.json, db engage_checks), newest first."""
    pj = os.path.join(ROOT, "runs", date, "launch", "engage-checks.json")
    docs = [d.get("data", d) for d in (json.load(open(pj, encoding="utf-8")).get("docs", []) if os.path.exists(pj) else [])]
    return sorted([x for x in docs if x.get("financing") or x.get("q1") or x.get("q2")], key=lambda x: x.get("at", ""), reverse=True)


def rep_fixes(date):
    """Facts a rep corrected in the check (Ryan, 2026-12-08: "adjust any of the data that is incorrect"): rows for Keenan's
    sheet, each labeled rep + date. They never overwrite the county record on our pages (ground rule 4)."""
    out = []
    for x in engage_docs(date):
        who = f"{str(x.get('rep', '')).title()}, {str(x.get('at', ''))[:10]}"
        if x.get("project_ok") == "Not theirs":
            out.append((x, "Project", x.get("project", ""), "not theirs", who))
        if x.get("lots_ok") == "Fix":
            out.append((x, "Lots", x.get("lots_ours", ""), x.get("lots_fix", ""), who))
        if x.get("stage_ok") == "Fix":
            out.append((x, "Stage", x.get("stage_ours", ""), x.get("stage_fix", ""), who))
    return out


def intel_section(date):
    """Ryan, 2026-12-07/08: the engagement check ("the rep can validate data from our intelligence"). Each saved check set
    against what we said: our facts (project, lots, stage) and the loan check, graded from "have they lined up financing?"."""
    docs = engage_docs(date)
    e = lambda v: html.escape(str(v if v is not None else ""))
    if not docs:
        return ('<section class="card" id="intel"><h2>Intel check · 0 answers</h2><p class="note">When HubSpot moves a Rough builder to '
                'Engaged, the rep checks our facts (project, lots, stage) and asks about financing before the slot unlocks. '
                'Answers show here, set against our data and loan check. None yet.</p></section>')
    from collections import Counter
    fixes = rep_fixes(date)
    miss = sum(1 for x in docs if x.get("loan_check_result") in ("we missed a loan", "loan may not be in place"))
    dna = Counter(x.get("rep", "") for x in docs if x.get("financing") == "Not asked")
    by_rep = Counter(x.get("rep", "") for x in docs)
    def fact(ok, ours, fix):
        if ok == "Fix":
            return f'<span class="ich miss">{e(ours)} → {e(fix)}</span>'
        if ok == "Not theirs":
            return '<span class="ich miss">not theirs</span>'
        return f'{e(ours)} <span class="note">{"✓" if ok == "Right" else e(ok or "")}</span>'
    rows = ""
    for x in docs:
        res = x.get("loan_check_result", "")
        tone = "miss" if res in ("we missed a loan", "loan may not be in place") else ("ok" if res else "open")
        rows += (f'<tr><td>{e(x.get("builder"))}<br><span class="note">{e(str(x.get("rep", "")).title())} · {e(str(x.get("at", ""))[:10])}</span></td>'
                 f'<td>{fact(x.get("project_ok"), x.get("project", ""), "")}</td><td>{fact(x.get("lots_ok"), x.get("lots_ours", ""), x.get("lots_fix", ""))}</td>'
                 f'<td>{fact(x.get("stage_ok"), x.get("stage_ours", ""), x.get("stage_fix", ""))}</td>'
                 f'<td>{e(x.get("financing") or x.get("q2", ""))}{(" · " + e(x.get("loan_kind") or x.get("q2b"))) if (x.get("loan_kind") or x.get("q2b")) else ""}</td>'
                 f'<td>{e(x.get("loan_check_ours", ""))}<br><span class="ich {tone}">{e(res or "not graded")}</span></td></tr>')
    rates = " · ".join(f"{e(str(t).title())}: financing not asked {dna[t]} of {n}" for t, n in sorted(by_rep.items()))
    return (f'<section class="card" id="intel"><h2>Intel check · {len(docs)} answers</h2><p class="note"><b>{len(fixes)}</b> facts the reps fixed · '
            f'<b>{miss}</b> loan checks we got wrong. {rates}. Stored in the app until the outcome capture ships.</p>'
            '<style>.ich{font:600 11.5px var(--k-f-body);padding:2px 7px;border-radius:10px;background:#F2F4F7}.ich.ok{background:#E7F6EC;color:#05603A}'
            '.ich.miss{background:#FEE4E2;color:#B42318}.ich.open{background:#FEF0C7;color:#93370D}</style>'
            '<div class="tw"><table><thead><tr><th>Builder</th><th>Project</th><th>Lots</th><th>Stage</th><th>Financing</th><th>Loan check</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div></section>')


def keenan_section(date):
    """Ryan, 2026-12-07 ("A: 3 groups"): NO ADDRESS and ENTITY MATCH pass to Priority Projects with a flag; the facts
    Keenan can supply are listed here so they are not forgotten."""
    al = os.path.join(ROOT, "runs", date, "launch", "allocation.html")
    if not os.path.exists(al):
        return ""
    s = open(al, encoding="utf-8").read()
    i = s.find("const D=")
    cards = json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else []
    need = {"NO ADDRESS": "lat/long or parcel number (PIN)", "ENTITY MATCH": "legal borrowing entity (LLC name)"}
    rows = [c for c in cards if c.get("loan_check") in need and 1 <= (c.get("band") or 0) < 2]
    fx = rep_fixes(date)
    if not rows and not fx:
        return ""
    e = lambda v: html.escape(str(v if v is not None else ""))
    body = "".join(f'<tr><td>{e(c["sheet_builder"])}</td><td>{e(c.get("project", ""))}</td><td>{e(c.get("market", ""))}</td><td>{e(c["loan_check"])}</td><td>{e(need[c["loan_check"]])}</td></tr>' for c in rows)
    # Facts a rep corrected in the engagement check (Ryan, 2026-12-08): Keenan corrects his sheet; labeled rep + date
    body += "".join(f'<tr><td>{e(x.get("builder", ""))}</td><td>{e(x.get("project", ""))}</td><td>{e(who)}</td><td>Rep fix: {e(what)}</td><td>{e(ours)} → {e(fix)}</td></tr>' for x, what, ours, fix, who in fx)
    return (f'<section class="card" id="keenan"><h2>Waiting on lead data · {len(rows) + len(fx)}</h2><p class="note">These pass to Priority Projects with a flag (no loan found on the builder), '
            f'but the loan check cannot test the site until a lead upload carries the missing fact.</p>'
            f'<div class="tw"><table><thead><tr><th>Builder</th><th>Project</th><th>Market</th><th>Flag</th><th>Missing fact</th></tr></thead><tbody>{body}</tbody></table></div></section>')


def filings_section(date):
    """Ryan, 2026-12-06: the County filings health "can also be sent to the GTM Strategist tabs as this Is behind the
    scenes": it left the top-right meter and is a card here (data-health.json, sources.filings)."""
    p = os.path.join(ROOT, "runs", date, "data-health.json")
    if not os.path.exists(p):
        return ""
    v = (json.load(open(p, encoding="utf-8")).get("sources") or {}).get("filings")
    if not v:
        return ""
    e = lambda x: html.escape(str(x if x is not None else ""))
    tone = {"ok": "ok", "warn": "warn", "fail": "bad"}.get(v.get("status"), "neutral")
    li = "".join(f"<li>{e(d)}</li>" for d in v.get("detail") or [])
    return (f'<section class="card" id="county-filings"><h2>County filings <span class="k-chip" data-tone="{tone}">{e(v.get("headline"))}</span></h2>'
            f'<p class="note">Affects {e(v.get("affects_text"))} · data from the lead upload · owner: {e(v.get("owner"))}. Behind the scenes, so it is here, not in the reps\' data health meter.</p>'
            f'<ul>{li}</ul>' + (f'<p class="note"><b>Fix:</b> {e(v.get("fix"))}</p>' if v.get("fix") else "") + '</section>')


def feedback_section(date):
    """Ryan, 2026-12-17: "Keep a running quick check feedback table at the top of the GTM Strategist Tab, next to a dynamic
    timely gate settings, along with a notification panel that shows a very visual notification when theres been feedback
    that suggest a settings change". Data: scripts/gate_feedback.py (rules intake.gate_engine.feedback)."""
    import gate_feedback as GF, gates_page as GP, ledger_view as LV
    m = GF.load(date)
    G = m.get("gate_rows") or []   # the Project Ledger's verdicts (D-067), the rows the feedback was graded against
    codes = [GP._code("timely", (g.get("gates") or {}).get("timely") or {}) for g in G]
    if G:   # what this panel shows, for check_run views_agree; its settings stay a sandbox (a change goes live only on Ryan's yes, rules_log.py)
        tc = collections.Counter(((g.get("gates") or {}).get("timely") or {}).get("result", "") for g in G)
        as_of, rh = LV.stamp(date)   # recorded as "GTM gate feedback" (was "Gate Tuning": that name is the research snapshot page)
        LV.record(date, "GTM gate feedback", {"projects": len(G), "by_gate": {"timely": {k: tc[k] for k in ("held", "flag", "pass") if tc[k]}},
                                        "rules_hash": rh, "as_of": as_of})
    for s_ in m["settings"]:
        s_["pass_n"] = sum(1 for c in codes if c not in s_["holds"])
    D = {k: m[k] for k in ("rows", "labeled", "agree", "today", "suggest", "settings", "min_labels", "min_net", "full_graded", "full_agree", "by_gate")}
    D["total"], D["watch"] = len(G), [{"builder": r["builder"], "project": r["project"], "label": r["label"], "basis": r["basis"], "gate_why": r["gate_why"]} for r in m["watch"]]
    js = json.dumps(D, ensure_ascii=False).replace("</", "<\\/")
    return (f'<section class="card fb" id="gate-feedback" aria-label="Rep feedback on the gates"><h2>Rep feedback → gates</h2>'
            f'<div class="fb-note" id="fbn" role="status"></div><div class="fb-grid"><div class="fb-l"><h3>Quick check feedback <small id="fbc"></small></h3>'
            f'<div class="tw"><table><thead><tr><th>Date · rep</th><th>Builder · project</th><th>Rep says</th><th>Timely says</th><th>Setting <span id="fbs"></span></th><th>All gates now</th></tr></thead>'
            f'<tbody id="fbt"></tbody></table></div><p class="note">Rep says = from the rep\'s own project and stage answers: timely = right project, stage before building; '
            f'not timely = not theirs, no project, or building. Timely says = today\'s Timely verdict on that project (the verdict on the day it was allocated is not kept yet). No verdict = the rep checked a project that is no longer in today\'s gate run; it is not a failure. All gates now = the first gate that holds the project today, not only Timely; ✓ = matches the rep, ✕ = the rep and the gate disagree. "already with a rep" means it passed every gate and a rep already has it, so it is not a disagreement.</p></div>'
            f'<div class="fb-r"><h3>Timely gate setting</h3><div class="fb-set" role="radiogroup" aria-label="Timely setting" id="fbset"></div>'
            f'<p class="note">Pick a setting to see how it grades each rep answer. Choosing here changes nothing live; a change goes through the rules log with your yes.</p></div></div>'
            f'<script>{{const D={js};let sel=D.today;const e=s=>String(s??"").replace(/[&<>"\']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;","\'":"&#39;"}})[c]);'
            'const nm=s=>s.setting===D.today?"Current · live now":e(s.label);const lab=D.rows.filter(r=>r.label!=="unclear"&&r.code);'
            'const gd=Object.entries(D.by_gate||{}).filter(([g])=>g!=="Timely"),gl=gd.length?`<b>Rep feedback disagrees with ${gd.map(([g,b])=>e(g)+" ("+b.map(e).join(", ")+")").join("; ")}</b>: the rep confirmed a live project the gate holds.<br>`:"";'
            'function note(){const n=document.getElementById("fbn"),S=D.suggest;'
            'if(S){n.className="fb-note sug";n.innerHTML=`<span class="ic" aria-hidden="true">⚑</span><div>${gl}<b>Suggested change: Timely → ${e(S.label)}</b><br>Rep feedback agrees with ${S.gain} more answers under ${e(S.label)} than today (${D.agree[S.to]} vs ${D.agree[D.today]} of ${D.labeled}). <a href="https://claude.ai/artifact/SQU3wpgx4QrYLjUwbE1yBu">Open Gate Tuning</a></div>`;}'
            'else if(D.watch.length||gd.length){n.className="fb-note wat";n.innerHTML=`<span class="ic" aria-hidden="true">●</span><div>${gl}${D.watch.length?`<b>${D.watch.length} rep answer${D.watch.length>1?"s":""} disagree${D.watch.length>1?"":"s"} with today\'s Timely setting</b>: ${D.watch.map(w=>e(w.builder)+": rep "+e(String(w.basis).replace(/^rep: /,""))+" · gate: "+e(String(w.gate_why).split(" (")[0])).join("; ")}.<br>Not enough to suggest a change yet: ${D.labeled} of ${D.min_labels} answers needed, and a setting must agree with ${D.min_net} more.`:`Timely: ${D.agree[D.today]} of ${D.labeled} graded answers agree.`}</div>`;}'
            'else{n.className="fb-note ok";n.innerHTML=`<span class="ic" aria-hidden="true">✓</span><div><b>Rep feedback agrees with today\'s gates</b> (${D.full_agree} of ${D.full_graded} graded answers).</div>`;}}'
            'function draw(){const st=D.settings.find(s=>s.setting===sel);document.getElementById("fbc").textContent=`${D.rows.length} answers · ${D.labeled} graded`;document.getElementById("fbs").textContent=nm(st);'
            'document.getElementById("fbt").innerHTML=D.rows.map(r=>{const p=r.passes[sel],ok=r.label==="unclear"||p==null?null:(p===(r.label==="timely"));'
            'return `<tr><td class="d">${e(r.at)} · ${e(r.rep)}</td><td>${e(r.builder)}<br><small>${e(r.project)}</small></td><td><span class="fl ${r.label==="timely"?"y":r.label==="not timely"?"n":"u"}">${e(r.label)}</span><br><small>${e(r.basis)}</small></td>`'
            '+`<td><small>${e(r.gate_why)}</small></td><td>${p==null?"<small>no verdict</small>":(p?"passes":"holds")+(ok===null?"":ok?\' <span class="ag y">✓ agrees</span>\':\' <span class="ag n">✕ disagrees</span>\')}</td><td>${r.full_agree==null?"<small>no verdict</small>":(r.held_at==="Already with a rep"?"already with a rep":r.held_at?"held: "+e(r.held_at):"passes")+(r.full_agree?\' <span class="ag y">✓</span>\':\' <span class="ag n">✕</span>\')}</td></tr>`}).join("");'
            'document.getElementById("fbset").innerHTML=D.settings.map(s=>`<button type="button" role="radio" aria-checked="${s.setting===sel}" data-fbs="${s.setting}"><b>${s.setting}. ${nm(s)}</b><small>${e(s.rule)}</small>'
            '<span class="m"><b>${D.agree[s.setting]}</b> of ${D.labeled} rep answers agree · <b>${s.pass_n}</b> of ${D.total} pass Timely</span></button>`).join("");}'
            'document.addEventListener("click",ev=>{const b=ev.target.closest("[data-fbs]");if(b){sel=+b.dataset.fbs;draw();}});note();draw();}</script></section>\n')


def gtm_page(date):
    import glob
    found = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "gtm-decisions.json")) if x.split(os.sep)[-2] <= date)
    src = found[-1] if found else DECISIONS_DEFAULT
    as_of = src.split(os.sep)[-2] if found else "2026-12-04"
    rows = json.load(open(src, encoding="utf-8"))
    e = lambda v: html.escape(str(v if v is not None else ""))

    def table(lst, cols):
        out = []
        for r in (x for x in rows if x.get("list") == lst):
            tds = []
            for c, _ in cols:
                if c == "call" and lst == "hubspot":
                    tds.append(f'<td><span class="st {re.sub("[^a-z]", "", str(r.get(c, "")).lower())}">{e(r.get(c))}</span></td>')
                else:
                    cls = ' class="k"' if c == "n" else ' class="d"' if c in ("since", "as_of", "source") else ""
                    tds.append(f"<td{cls}>{e(r.get(c))}</td>")
            out.append("<tr>" + "".join(tds) + "</tr>")
        head = "".join(f"<th>{e(h)}</th>" for _, h in cols)
        body = "".join(out) or f'<tr><td colspan="{len(cols)}">Nothing open.</td></tr>'
        return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    ryan = table("ryan", [("n", "#"), ("item", "Decision"), ("call", "Strategist recommends"), ("as_of", "Data as of"), ("source", "Source")])
    hub = table("hubspot", [("n", "#"), ("item", "Change"), ("call", "Status"), ("since", "Since"), ("as_of", "Checked in HubSpot"), ("source", "Source")])
    rel = os.path.relpath(src, ROOT)
    return (f"<style>{GTM_CSS}</style>\n"
            f'<header class="mhead"><div class="mh-l"><h1>GTM Strategist</h1><p>Ryan’s page, shared with Ron for the HubSpot Implementation list. Lists as of {e(as_of)}{"" if as_of == date else " (not refreshed today)"} ({e(rel)}).</p></div></header>\n'
            + bad_leads_section(date) + feedback_section(date) + rough_size_section(date) +
            f'<section class="card" id="decisions-ryan"><h2>Your decisions</h2><p class="note">Only items the GTM Strategist has a recommendation on.</p>{ryan}</section>\n'
            f'<section class="card" id="decisions-hubspot"><h2>HubSpot Implementation</h2><p class="note">For Ron or others. Ron works the latest list every Friday at 3 pm ET. '
            f'Status: To do, Done, or Blocked (with who it waits on). Done items drop off the following Friday.</p>{hub}</section>'
            + decisions_section(date) + funnel_section(date) + intel_section(date) + rough_log_section(date) + rules_timeline_section() + journey_section(date) + keenan_section(date) + refill_section(date) + passed_section(date) + filings_section(date))


# Ryan, 2026-12-23: "why don't you add a tab that guides him how to best add leads?", "In fact, make it \"Step 0\"";
# "any time Keenan uploads new leads, thats the beginning of the entire process". Wording: User Experience Lead review
# 2026-12-23 (research/bpp-agent/plan-step0-load-trigger.md). The counts come from runs/<d>/load-watch.json, written by
# scripts/load_watch.py --write (the one writer); this page only reads it.
STEP0_CSS = """
#s0 .s0-rule{font:600 17px var(--k-f-body);margin:0 0 4px}#s0 .s0-sub{color:var(--k-text-2);margin:0 0 4px}
#s0 td.n,#s0 th.n{text-align:right;font-variant-numeric:tabular-nums}#s0 ol{margin:6px 0 0 18px;padding:0}#s0 ol li{margin:0 0 4px}
#s0 .s0-alarm{margin:0 0 12px}#s0 code{font:500 13px var(--k-f-mono,monospace)}
"""
S0_COLS = [("Uploaded", ""), ("Added", "n"), ("Held at a gate", "n"), ("Waiting on data", "n"), ("Needs contact or HubSpot", "n"),
           ("Ready for your approval", "n"), ("In the Pool", "n"), ("Not through the gates", "n"), ("Status", "")]
S0_LINES = {"Held at a gate": ["Held at a gate", "Outside the buy box", "Already worked or not a fit"],
            "Waiting on data": ["Waiting on data", "Waiting on a check"],
            "Needs contact or HubSpot": ["Waiting on a contact", "Approved, waiting on HubSpot"],
            "Ready for your approval": ["Ready for your approval"], "In the Pool": ["In the Allocation Pool", "Allocated to a rep"],
            "Not through the gates": ["Not through the gates yet"]}
S0_TEMPLATE = [("builder", "required", "The company on the filing. No builder named: held until a deed names one"),
               ("project", "required", "The lead's name everywhere"),
               ("county, metro", "required", "Market and loan check"),
               ("stage, type", "required", "Plan filed, plan approved, plat in review or plat recorded"),
               ("plan_filed_on / plan_approved_on / plat_recorded_on (or signal_date)", "required", "No date: the lead can't be timed"),
               ("source", "required", "Permit or record number: every fact names its source"),
               ("lots", "strongly wanted", "5+ lots is the buy box; blank is held"),
               ("address, or lat and lon", "strongly wanted", "No location: held, and no loan check"),
               ("site_code or parcel_apn", "when you have it", "Matches the lead to the county record"),
               ("builder_entity", "when you have it", "The LLC on the filing; helps the loan check"),
               ("contact_1_name, contact_1_phones, contact_1_emails", "when you have it", "Skips a paid contact lookup")]
S0_AVOID = [("A row with no builder", "it is held until a deed names the buyer"),
            ("A filing with no date", "it can't be timed, so it never reaches a call window"),
            ("Rows already building homes", "projects already building are not prioritized"),
            ("Editing an old row for a new phase", "add a new row, so the history stays clean")]


def step0_page(date):
    e = lambda v: html.escape(str(v if v is not None else ""))
    p = os.path.join(ROOT, "runs", date, "load-watch.json")
    W = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"loads": [], "built_at": ""}
    rows, fix, alarms = [], [], []
    for L in sorted(W.get("loads") or [], key=lambda x: x["load"], reverse=True):
        ln = L.get("lines") or {}
        cnt = {k: sum(ln.get(x, 0) for x in v) for k, v in S0_LINES.items()}
        bulk = L["records"] > 1000   # the 2026-12-18 first build of the table, not an upload of new leads
        st = ('<span class="k-chip" data-tone="ok">Through the gates</span>' if not L.get("pending") else
              '<span class="k-chip" data-tone="bad">Not through the gates after 2 hours</span>' if L.get("overdue") and not bulk else
              '<span class="k-chip" data-tone="warn">In progress</span>' if not bulk else
              '<span class="k-chip">First build of the table: gated as fixes land</span>')
        rows.append(f'<tr><td>{e(L["load"])}{" (first build)" if bulk else ""}</td><td class="n">{L["records"]:,}</td>'
                    + "".join(f'<td class="n">{cnt[k]:,}</td>' for k, _ in S0_COLS[2:-1]) + f"<td>{st}</td></tr>")
        if L.get("pending") and L.get("overdue") and not bulk:
            alarms.append(f'{L["pending"]} leads from {e(L["load"])} not through the gates after 2 hours')
        if not bulk:
            fix += [(L["load"], r["reason"], r["records"]) for r in (L.get("reasons") or []) if r["reason"].startswith("no builder")]
    alarm = "".join(f'<p class="s0-alarm"><span class="k-chip" data-tone="bad">{a}</span></p>' for a in alarms)
    asof = W.get("built_at", "")
    table = ('<div class="k-tw"><table class="k-table"><thead><tr>' + "".join(f'<th class="{c}">{e(h)}</th>' for h, c in S0_COLS) + "</tr></thead><tbody>"
             + ("".join(rows) or f'<tr><td colspan="{len(S0_COLS)}">No uploads in the last 14 days.</td></tr>') + "</tbody></table></div>")
    fixes = ("".join(f"<li>{e(d)}: {n} {'lead' if n == 1 else 'leads'} with {e(r)}. Add the builder in your workbook and upload again.</li>" for d, r, n in fix))
    tmpl = "".join(f"<tr><td><code>{e(c)}</code></td><td>{e(n)}</td><td>{e(w)}</td></tr>" for c, n, w in S0_TEMPLATE)
    avoid = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in S0_AVOID)
    return (f"<style>{STEP0_CSS}</style>\n<div id=\"s0\">"
            '<header class="mhead"><div class="mh-l"><h1>Step 0 · Add leads</h1><p>Where every lead starts: a lead upload, then the gates run.</p></div></header>\n'
            f'<section class="card"><p class="s0-rule">Every upload goes through the gates. Approval is Ryan\u2019s.</p>'
            f'<p class="s0-sub">From Mon 12-28 an upload starts the run by itself at the next Data refresh (within 2 hours on weekdays). Until then it goes through the gates at the next morning run.</p></section>\n'
            f'<section class="card" id="s0-uploads"><h2>Your uploads</h2>{alarm}<p class="note">As of {e(asof or "not built")}. Each row is one upload; the counts add up to Added.</p>{table}'
            + (f'<h3>Fix in your workbook</h3><ul>{fixes}</ul>' if fixes else "") + "</section>\n"
            '<section class="card"><h2>What you do</h2><ol><li>Add one row per project in your workbook.</li>'
            '<li>Tell Claude \u201cupload these leads\u201d.</li><li>Check <b>Your uploads</b> above.</li></ol></section>\n'
            f'<section class="card"><h2>Columns</h2><p class="note">Your workbook\u2019s own headers.</p><div class="k-tw"><table class="k-table"><thead><tr><th>Column</th><th>Needed</th><th>Why</th></tr></thead><tbody>{tmpl}</tbody></table></div></section>\n'
            f'<section class="card"><h2>Avoid</h2><div class="k-tw"><table class="k-table"><thead><tr><th>Avoid</th><th>Because</th></tr></thead><tbody>{avoid}</tbody></table></div></section></div>')


GTM_BTN_CSS = """
.appbar .gtmbtn{display:inline-flex;align-items:center;align-self:stretch;min-height:56px;padding:0 14px;border-radius:0;background:#E4E7EC;color:#111317;font:600 14px Inter,system-ui,sans-serif;text-decoration:none;white-space:nowrap;border:0;border-top:3px solid transparent;border-bottom:3px solid transparent}
.appbar .gtmbtn:hover{background:#D5D9E0}.appbar .gtmbtn[aria-current=page]{border-bottom-color:#111317}
.appbar .gtmbtn:focus-visible{outline:2px solid #111317;outline-offset:-4px}
.appbar .dh{margin-left:auto}.appbar .dh+.gtmbtn{margin-left:0}
.appbar .gtmbtn .sl{display:flex;flex-direction:column;line-height:1.1}.appbar .gtmbtn small{font:500 11px Inter,system-ui,sans-serif;opacity:.7}
.appbar nav a[data-m=explorer]+a[data-m=radar]{box-shadow:inset 1px 0 0 #C9CED8}
@media(min-width:701px) and (max-width:1380px){.appbar{column-gap:12px}.appbar .prod{display:none}.appbar nav a.stg,.appbar nav a[data-m=radar],.appbar nav a[data-m=explorer],.appbar .gtmbtn{padding:0 10px}}
.appbar nav{gap:0}
@media(min-width:701px) and (max-width:1240px){.appbar{flex-wrap:nowrap}.appbar nav{flex:1 1 auto;overflow-x:auto;scrollbar-width:none}.appbar nav::-webkit-scrollbar{display:none}.appbar nav a{flex:0 0 auto}}
.appbar nav a[data-m=radar] .sn,.appbar nav a[data-m=explorer] .sn{background:#FFFFFF}
/* Ryan, 2026-12-07: the GTM-only tabs share one fill, so every such tab is GTM-only. Light grey since 2026-12-15 (Ryan: "for the my private app, change those yellows to light grey"; yellow now means a win) */
.appbar nav a[data-m=step0],.appbar nav a[data-m=radar],.appbar nav a[data-m=explorer]{background:#E4E7EC;color:#111317;border-radius:0;margin:0;align-self:stretch;display:inline-flex;align-items:center;padding:0 14px;border:0;border-top:3px solid transparent;border-bottom:3px solid transparent}
.appbar nav a[data-m=step0]:hover,.appbar nav a[data-m=radar]:hover,.appbar nav a[data-m=explorer]:hover{background:#D5D9E0}
.appbar nav a[data-m=step0][aria-current=page],.appbar nav a[data-m=radar][aria-current=page],.appbar nav a[data-m=explorer][aria-current=page]{border-bottom-color:#111317;color:#111317!important;background:#E4E7EC!important}
.appbar nav a[data-m=step0],.appbar nav a[data-m=radar],.appbar nav a[data-m=explorer]{color:#111317!important}
.appbar nav a[data-m=step0] .sn{background:#FFFFFF}.appbar nav a[data-m=step0]+a[data-m=explorer]{box-shadow:inset 1px 0 0 #C9CED8}
@media(max-width:700px){.appbar .gtmbtn{order:2}.appbar nav{overflow-x:auto;flex-wrap:nowrap}.appbar nav a{flex:0 0 auto}}
"""


def build(date, out_dir=None):
    run = os.path.join(ROOT, "runs", date)
    mods_def = [(m, l, A.read_module(run, r)) for m, l, r in A.MODULES]
    # Ryan, 2026-12-14 (Lead Ledger plan chunk 4): the GTM app is where picks are made and released, in its own db "picks"
    # (it was db=null here since 2026-12-04, so picks stayed in the browser). Engagement-check answers stay in the Sourcing
    # app's db, so only that reader is switched off here.
    _ECK = 'let ECKA={};(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;'
    _prt = os.path.join(ROOT, "reference", "pick-release-task.json")   # Lead Ledger chunk 4b: Release starts "Pick release"
    _prt = (json.load(open(_prt, encoding="utf-8")).get("trigger_id") or "") if os.path.exists(_prt) else ""
    mods_def = [(m, l, s.replace(_ECK, 'let ECKA={};(async()=>{try{const c=window.claude;const db=null;').replace('PRT=/*PRT*/""', "PRT=" + json.dumps(_prt)) if m == "allocation" else s)
                for m, l, s in mods_def]
    mods_def += [("step0", "Add Leads", step0_page(date)), ("radar", "Signal Radar", signal_radar_page(date)), ("explorer", "Signal Explorer", radar_page(date)), ("gtm", "GTM Strategist", gtm_page(date))]
    links, css, mods, js = [A.UI.FONTS], [A.kit_css(), A.SHELL_CSS, A.NAV_CSS, GTM_BTN_CSS], [], []
    logo = None
    for mid, label, s in mods_def:
        c, sec, j, lg = A.module(mid, label, s, links)
        logo = logo or lg
        css.append(c); mods.append(sec); js.append(j)
    ids = [m[0] for m in mods_def]
    order = ["explorer", "radar", "allocation", "call-sheets", "scoreboard"]  # funnel order, left to right (Ryan, 2026-12-11)
    # Ryan, 2026-12-14: "Hide the Flow tab, put a link to it in the header of the signal radar tab": Flow keeps its page
    # (#flow), reached from the Signal Radar header, not the tab bar
    hidden = {"gtm", "flow", "step0"}   # step0 is linked first, by hand (above)
    labels = {m: l for m, l, _ in mods_def}
    s0 = '<a href="#step0" data-m="step0" class="stg"><span class="sn">0</span><span class="sl">Add Leads<small>New Uploads</small></span></a>'   # Ryan: "make it \"Step 0\""
    nav = s0 + "".join(A.nav_link(m, labels[m]) for m in order if m in labels) + "".join(A.nav_link(m, l) for m, l, _ in mods_def if m not in order and m not in hidden)
    boot = ('{show(location.hash.slice(1)||"explorer");scrollTo(0,0)}\n'   # Ryan, 2026-12-17: open on the Signal Explorer
            'addEventListener("hashchange",()=>requestAnimationFrame(()=>scrollTo(0,0)));')  # a tab id can match an element id (the Radar's #radar)
    page = ("<meta charset=\"utf-8\">\n<title>GTM Strategist</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n" + "\n".join(links) +
            "\n<style>" + "\n".join(css).replace("</", "<\\/") + "</style>\n"
            '<header class="appbar">' + (f'<img class="logo" src="{logo}" alt="Avenue One">' if logo else '<span class="brand">Avenue One</span>') +
            f'<span class="prod">Builder Coverage</span><nav aria-label="Modules">{nav}</nav>'
            '<div class="dh"><button type="button" class="dhchip" id="dhchip" aria-expanded="false" aria-controls="dhpanel"><span class="dhi" aria-hidden="true"></span><span class="dht">Data health</span></button>'
            '<div class="dhpanel" id="dhpanel" role="dialog" aria-label="Data health" hidden></div></div>'
            '<a class="gtmbtn stg" href="#gtm" data-m="gtm"><span class="sl">GTM Strategist<small>RevOps</small></span></a></header>\n' + "\n".join(mods) +
            "\n<script>\n" + A.UI.KIT_JS + "\n" + A.HEALTH_JS.replace("__HEALTH__", A._health(run)) + "\n" +
            A.SHELL_JS.replace("__IDS__", json.dumps(ids)).replace("try{localStorage.setItem(\"app-module\",id)}catch(_){}", "") +
            "\n" + A.BAND_JS.replace("const B={", 'const B={"step0":"New Uploads",', 1) + "\n" + "\n".join(js) + "\n" + boot + "\n</script>\n")
    out = os.path.join(out_dir or os.path.join(run, "launch"), "gtm-app.html")
    import facts as F   # Ryan, 2026-12-25 ("A"): no page names a person as the data source; stored text is reworded on the page's copy
    open(out, "w", encoding="utf-8").write(F.plain_words(page))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    print(build(a.date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
