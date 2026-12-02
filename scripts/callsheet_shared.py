#!/usr/bin/env python3 -I
"""The shared call sheet: one page for every rep, with a switch (Ryan, 2026-12-02: "Make the Mike Lipman call Sheet one
shared artifact between Ben and Mike, but make it able to be toggleable so that a user can swap from one owner to another";
"add a Avenue One blue bar at the top of the App with the Avenue One icon"; "integrate the latest HubSpot Data - showing a
call or email having gone out, which will give the status of the 'mark called'"; freshness: "1" = live, with the morning
pull as the fallback).

It is the per-rep sheet's own template (scripts/callsheet_body.html) with a few named pieces swapped, so the two cannot
drift: every swap asserts its anchor is still there and the build stops if one is not. Called by
make_callsheets_from_picks.py. Stdlib only.

What the page does that the per-rep sheet does not:
- holds every rep's cards; the switch swaps the list; a new rep is data, not a new page
- reads the last logged call and outgoing email per company from HubSpot, as the viewer (the `mcp` capability, tool
  `search_crm_objects`), and falls back to the morning pull embedded in the page
- "Mark called" is the rep's own note until HubSpot shows the attempt; it is kept per rep, in that browser only
- opens on the viewer's own list when the viewer is a rep (the `user` capability)
Publish with capabilities {"mcp": {"servers": [{"server": "HubSpot", "tools": ["search_crm_objects"]}]},
"user": {"scopes": ["profile"]}}; a republish that omits `capabilities` keeps them."""
import base64, datetime, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "reference", "brand", "avenue-one-logo-white.png")

CSS = """
/* shared sheet: Avenue One bar, rep switch, HubSpot status */
:root{--bar:#0073E6;--on-bar:#ffffff}
.a1bar{background:var(--bar);color:var(--on-bar);display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;
margin:-16px calc(-1*max(16px,env(safe-area-inset-right,0px))) 14px calc(-1*max(16px,env(safe-area-inset-left,0px)));
padding:10px max(16px,env(safe-area-inset-right,0px)) 10px max(16px,env(safe-area-inset-left,0px))}
.a1bar img{height:22px;width:auto;display:block}
.a1bar .ttl{font:600 15px var(--f-head);letter-spacing:.01em;padding-left:14px;border-left:1px solid rgba(255,255,255,.45)}
.sw{display:inline-flex;border:1.5px solid var(--on-bar);border-radius:8px;overflow:hidden}
.swb{font:600 13px var(--f-body);background:transparent;color:var(--on-bar);border:0;padding:6px 14px;cursor:pointer}
.swb+.swb{border-left:1.5px solid var(--on-bar)}
.swb span{font-weight:500;opacity:.9;font-variant-numeric:tabular-nums;margin-left:4px}
.swb[aria-pressed="true"]{background:var(--on-bar);color:var(--bar)}
.swb:focus-visible,.rfb:focus-visible{outline:2px solid var(--on-bar);outline-offset:2px}
.a1bar .fresh{margin-left:auto;font-size:12.5px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;min-width:0}
.rfb{font:600 12px var(--f-body);background:transparent;color:var(--on-bar);border:1.5px solid var(--on-bar);border-radius:6px;padding:3px 10px;cursor:pointer}
@media (max-width:520px){.a1bar .fresh{margin-left:0;width:100%}}
#viewing{font-weight:600;color:var(--fg);background:var(--hl-bg);border-radius:6px;padding:3px 10px;margin:0}
.st{font-weight:600}.st.ok{color:var(--ink,var(--accent))}.st.none{font-weight:400}
.cs-item span.s.st{font-size:12.5px}
/* Ryan 2026-12-02: in the builder list, no attempt logged is light red; an attempt more than 3 days ago is light yellow */
:root{--att-none:#FDE2E2}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--att-none:#4A2020}}:root[data-theme="dark"]{--att-none:#4A2020}
.cs-item span.s.st.none,.cs-item span.s.st.old{display:inline-block;color:var(--fg);border-radius:4px;padding:1px 8px;margin-top:2px}
.cs-item span.s.st.none{background:var(--att-none);font-weight:600}.cs-item span.s.st.old{background:var(--hl-bg)}
"""

BAR = """<div class="a1bar"><img src="__LOGO__" alt="Avenue One"><span class="ttl">Call Sheets</span>
<div class="sw" id="sw" role="group" aria-label="Whose call sheet"></div>
<div class="fresh"><span id="fresh" aria-live="polite"></span><button class="rfb" id="rf" hidden>Refresh</button></div></div>
<div class="top"><h1 id="who"></h1><p id="viewing" hidden></p>"""

STATE = r"""const S=__SHARED__;const BUILT=__BUILT__;
const ORDER=S.order;
let viewer=null,picked=false;
let rep=ORDER[0];try{const s=localStorage.getItem("cs-rep");if(s&&S.reps[s])rep=s}catch(_){}
let D=S.reps[rep].cards;
// "Mark called" is the rep's own note until HubSpot shows the attempt. Kept per rep, in this browser only.
let P={};try{P=JSON.parse(localStorage.getItem("cs-called")||"{}")||{}}catch(_){}
// LIVE: company id -> {call, email} in ms, read from HubSpot as the viewer. Empty means the morning pull is showing.
const LIVE={};let live={state:"morning",at:0,msg:""},mcpNS=null;
const dayKey=t=>{const d=new Date(t);return d.getFullYear()+"-"+(d.getMonth()+1)+"-"+d.getDate()};
const ms=v=>!v?0:(/^\d{4}-\d{2}-\d{2}$/.test(v)?new Date(v+"T12:00:00").getTime():(Date.parse(v)||0));
const today=t=>dayKey(t)===dayKey(Date.now());
// the latest attempt on record: a logged call or an outgoing email, from HubSpot now or from the morning pull
function att(r){const s=r.snap||{},L=LIVE[r.hsid]||{};const c=Math.max(ms(s.call),L.call||0),m=Math.max(ms(s.email),L.email||0);
if(!c&&!m)return null;return c>=m?{t:c,kind:"call"}:{t:m,kind:"email"}}
const logged=r=>{const a=att(r);return !!(a&&today(a.t))};
const pend=r=>{const t=(P[rep]||{})[r.sheet_builder];return t&&today(t)&&!logged(r)?t:0};
const isDone=r=>logged(r)||!!pend(r);
const daysAgo=t=>{const a=new Date(t),n=new Date();return Math.round((new Date(n.getFullYear(),n.getMonth(),n.getDate())-new Date(a.getFullYear(),a.getMonth(),a.getDate()))/864e5)};
const dshort=t=>{const d=new Date(t);return MO[d.getMonth()]+" "+d.getDate()+(Date.now()-t>300*864e5?", "+d.getFullYear():"")};
function status(r){const a=att(r);
if(a&&today(a.t))return {cls:"ok",text:(a.kind==="call"?"Called":"Emailed")+" today · in HubSpot"};
if(pend(r))return {cls:"wait",text:"Marked called · not in HubSpot yet"};
if(a)return {cls:daysAgo(a.t)>3?"old":"",text:"Last attempt: "+a.kind+" "+dshort(a.t)};
return {cls:"none",text:r.hsid?"No attempt logged":"Not in HubSpot yet"}}
const sig=()=>ORDER.map(k=>S.reps[k].cards.map(r=>{const a=att(r);return a?a.t+a.kind:"-"}).join(",")).join("|");
function fresh(){const el=document.getElementById("fresh"),rf=document.getElementById("rf");
const hm=x=>new Date(x).toLocaleTimeString([],{hour:"numeric",minute:"2-digit"});
el.textContent=live.state==="live"?"HubSpot live · checked "+hm(live.at):live.state==="loading"?"Checking HubSpot…":"HubSpot as of "+BUILT.label+" (not live)"+(live.msg?" · "+live.msg:"");
rf.hidden=!mcpNS}
function bar(){document.getElementById("sw").innerHTML=ORDER.map(k=>`<button class="swb" data-k="${e(k)}" aria-pressed="${k===rep}">${e(S.reps[k].first)}<span>${S.reps[k].cards.length}</span></button>`).join("");
const R=S.reps[rep];document.getElementById("who").textContent=R.name+" · call sheet";
const v=document.getElementById("viewing"),other=!!(viewer&&viewer!==rep);v.hidden=!other;v.textContent=other?"You are viewing "+R.first+"'s list, not yours.":"";fresh()}
function setRep(k,click){if(!S.reps[k])return;rep=k;D=S.reps[k].cards;cur=0;showAll=false;showAllL=false;
if(click){picked=true;try{localStorage.setItem("cs-rep",k)}catch(_){}}bar();draw()}
"""

BOOT = r"""document.getElementById("sw").addEventListener("click",ev=>{const b=ev.target.closest(".swb");if(b)setRep(b.dataset.k,true)});
// HubSpot, live: one read for every company on the page. The page works without it (the morning pull shows instead).
const DENY={needs_reauth:"reconnect HubSpot in Claude: Settings, Connectors",server_not_connected:"add HubSpot in Claude: Settings, Connectors",
selection_required:"choose your HubSpot connection in Claude",not_in_manifest:"HubSpot is not allowed for this page",
blocked_by_policy:"HubSpot is blocked for your account",approval_required:"allow HubSpot when Claude asks"};
function onLive(ev){const before=sig();
if(ev.type==="data"){const p=ev.result&&ev.result.payload,rows=p&&Array.isArray(p.results)?p.results:null;
if(!rows){if(live.state!=="live")live={state:"morning",at:0,msg:"HubSpot's answer could not be read"};fresh();return}
for(const k in LIVE)delete LIVE[k];
rows.forEach(x=>{const q=(x&&x.properties)||{};LIVE[String(x.id)]={call:Date.parse(q.hs_last_logged_call_date||"")||0,email:Date.parse(q.hs_last_logged_outgoing_email_date||"")||0}});
live={state:"live",at:(ev.result.cache&&ev.result.cache.storedAt)||Date.now(),msg:""}}
else{const c=ev.error&&ev.error.code;
if(DENY[c]){for(const k in LIVE)delete LIVE[k];live={state:"morning",at:0,msg:DENY[c]}}
else if(live.state!=="live")live={state:"morning",at:0,msg:"HubSpot did not answer"}}
fresh();if(sig()!==before)draw()}
(async()=>{try{mcpNS=await(window.claude&&window.claude.use?window.claude.use("mcp"):null)}catch(_){mcpNS=null}
if(!mcpNS){fresh();return}
const ids=[...new Set(ORDER.flatMap(k=>S.reps[k].cards.map(r=>r.hsid)).filter(Boolean))];if(!ids.length){fresh();return}
const input={objectType:"COMPANY",filterGroups:[{filters:[{propertyName:"hs_object_id",operator:"IN",values:ids}]}],
properties:["name","hs_last_logged_call_date","hs_last_logged_outgoing_email_date"],limit:100,
chatInsights:{userIntent:"Show the latest logged call and outgoing email date for the companies on a call sheet",satisfaction:"NEUTRAL"}};
live={state:"loading",at:0,msg:""};fresh();
mcpNS.watchTool("HubSpot","search_crm_objects",input,onLive,{refetchInterval:120000});
document.getElementById("rf").onclick=()=>{live.state==="live"||(live={state:"loading",at:0,msg:""});fresh();mcpNS.invalidate("HubSpot","search_crm_objects").catch(()=>{})}})();
// open on the viewer's own list when the viewer is one of the reps
(async()=>{let u=null;try{u=await(window.claude&&window.claude.use?window.claude.use("user"):null)}catch(_){}
if(!u)return;let nm="";try{nm=String((await u.me()).name||"").toLowerCase()}catch(_){}
const k=nm&&ORDER.find(k=>S.reps[k].match.some(m=>nm.includes(m)));if(!k)return;viewer=k;if(!picked&&rep!==k)setRep(k,false);else bar()})();
bar();
"""

# (anchor in callsheet_body.html, replacement). Each anchor must occur exactly once.
def _swaps(logo_uri):
    return [
        ("</style>", CSS + "</style>"),
        ('<div class="top"><h1>__REP__ · call sheet</h1>', BAR.replace("__LOGO__", logo_uri)),
        ("const D=__DATA__;\n", STATE),
        ('let done={};try{done=JSON.parse(localStorage.getItem("called")||"{}")}catch(_){}\n', ""),
        ('class="cs-item${done[r.sheet_builder]?" done":""}"', 'class="cs-item${isDone(r)?" done":""}"'),
        ('<span class="s">${e(r.market)}</span></span></button>',
         '<span class="s">${e(r.market)}</span><span class="s st ${status(r).cls}">${e(status(r).text)}</span></span></button>'),
        ('${since}\n', '${since} <div class="dsl st ${status(r).cls}">${e(status(r).text)}</div>\n'),
        ('<button class="btn ghost" id="mark">${done[r.sheet_builder]?"Undo called":"Mark called"}</button>',
         '<button class="btn ghost" id="mark" ${logged(r)?"disabled":""}>${logged(r)?"Logged in HubSpot":pend(r)?"Undo called":"Mark called"}</button>'),
        ('document.getElementById("mark").onclick=()=>{const k=r.sheet_builder;done[k]=!done[k];try{localStorage.setItem("called",JSON.stringify(done))}catch(_){}draw()};',
         'document.getElementById("mark").onclick=()=>{const k=r.sheet_builder;P[rep]=P[rep]||{};if(pend(r))delete P[rep][k];else P[rep][k]=Date.now();'
         'try{localStorage.setItem("cs-called",JSON.stringify(P))}catch(_){}draw()};'),
        ("function file(){const r=D[cur],c=r.contacts;",
         'function file(){if(!D.length){document.getElementById("file").innerHTML="<p>No builders in this Rough today.</p>";return}const r=D[cur],c=r.contacts;'),
        ("draw();\n</script>", BOOT + "draw();\n</script>"),
    ]


def built_label(now=None):
    """'Dec 2, 6:02 am ET': when the morning pull embedded in the page was made."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        loc, tz = now.astimezone(ZoneInfo("America/New_York")), "ET"
    except Exception:  # no tz database on this machine
        loc, tz = now, "UTC"
    h = loc.hour % 12 or 12
    return {"iso": now.isoformat(timespec="seconds"), "label": f"{loc.strftime('%b')} {loc.day}, {h}:{loc.minute:02d} {'am' if loc.hour < 12 else 'pm'} {tz}"}


def snapshot(history):
    """Latest logged outbound call and email dates from the morning pull (builder-history.csv rows for one builder)."""
    out = {"call": "", "email": ""}
    for h in history or []:
        if h.get("direction") == "out" and h.get("kind") in out and (h.get("date") or "") > out[h["kind"]]:
            out[h["kind"]] = h["date"][:10]
    return out


def build(head, body, reps, now=None):
    """head: the shared <head> block; body: callsheet_body.html; reps: [(key, full name, [cards])] in switch order."""
    logo = "data:image/png;base64," + base64.b64encode(open(LOGO, "rb").read()).decode("ascii")
    for anchor, new in _swaps(logo):
        if body.count(anchor) != 1:
            raise SystemExit(f"callsheet_shared: anchor found {body.count(anchor)} times in callsheet_body.html (need 1): {anchor[:70]!r}")
        body = body.replace(anchor, new)
    if "done[" in body or "__REP__" in body or "__DATA__" in body:
        raise SystemExit("callsheet_shared: the per-rep template has a piece this build does not handle (done[, __REP__ or __DATA__)")
    shared = {"order": [k for k, _n, _c in reps],
              "reps": {k: {"name": n, "first": n.split()[0], "match": [n.split()[-1].lower()], "cards": c} for k, n, c in reps}}
    js = lambda v: json.dumps(v).replace("</", "<\\/")
    page = head + body.replace("__SHARED__", js(shared)).replace("__BUILT__", js(built_label(now)))
    return page.replace("<title>The Rough Allocation Board</title>", "<title>Avenue One Call Sheets</title>")


def moved(head, rep, url):
    """The page a rep's old link shows once their sheet lives on the shared page."""
    first = rep.split()[0]
    return (head.replace("<title>The Rough Allocation Board</title>", f"<title>{rep}'s Call Sheet</title>")
            + f'<div class="top"><h1>{first}\'s call sheet has moved</h1></div>'
            + f'<div class="file"><p>It now lives on the shared call sheet, with a switch at the top for each rep.</p>'
            + f'<p><a class="btn" href="{url}" target="_blank" rel="noopener">Open the shared call sheet</a></p>'
            + f'<p class="sub">If the button does nothing, copy this link: {url}</p></div>')
