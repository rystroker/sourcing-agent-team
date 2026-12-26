#!/usr/bin/env python3 -I
"""The sourcing app: the allocation board and the call sheets in one artifact, switched by a top bar (Ryan, 2026-12-03:
"Combine the Call Sheet and the Rough Allocation under one artifact as if this was a SAAS application and I can toggle
between different modules").

    python3 -I scripts/make_app.py --date 2026-12-03

Reads runs/<date>/launch/allocation.html and runs/<date>/call-sheets/shared.html (each built as before; they stay the
one home for their own logic) and writes runs/<date>/launch/app.html. Each module keeps its markup, styles and script:
styles are scoped to the module's container; the script runs with a `document` that looks only inside its module and
hears keys only while its module is open, so the two pages' ids (#file, #list) and names (draw, bar) cannot collide.
#allocation and #call-sheets open a module directly. Stdlib only.
"""
import argparse, datetime as _dt, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_kit as UI  # noqa: E402  the one component set (Ryan, 2026-12-04); emitted once, unscoped, by this shell

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = [("allocation", "Allocation Pool", os.path.join("launch", "allocation.html")),
           ("call-sheets", "Call Sheets", os.path.join("call-sheets", "shared.html")),
           ("scoreboard", "Scoreboard", os.path.join("launch", "scoreboard.html")),   # scripts/scoreboard_page.py (Ryan, 2026-12-04)
           ("flow", "Flow", os.path.join("launch", "flow.html"))]                      # scripts/flow_page.py (Ryan, 2026-12-04)



# The tab bar reads as one lead funnel, left to right (Ryan, 2026-12-11: "all i care about Is changing the App Tab Bar -
# the Decription words can be smaller"). Each tab keeps its name; the RevOps stage sits under it in small type.
STAGES = {"explorer": (1, "Signals"), "radar": (2, "Validation"), "allocation": (3, "Qualified Leads"),
          "call-sheets": (4, "Outreach"), "scoreboard": (5, "Pipeline"), "flow": (None, "Pipeline detail"),
          "gtm": (None, "RevOps")}
NAV_CSS = """
.appbar nav a.stg{flex-direction:row;gap:7px;line-height:1.1;align-self:stretch;padding:0 12px;font-size:14px}
.appbar nav a.stg .sn{font:700 12px var(--k-f-num,Inter);min-width:18px;height:18px;border-radius:99px;display:inline-grid;place-items:center;background:rgba(255,255,255,.22);color:inherit}
.appbar nav a.stg .sl{display:flex;flex-direction:column;align-items:flex-start}
.appbar nav a.stg small{font:400 12px Inter,system-ui,sans-serif;opacity:.78;letter-spacing:0}
"""


# Ryan, 2026-12-18: "put a yellow section right below the header section ... 1/3 the height of the header. The yellow
# section simplifies the function name of each tab": one plain name under each tab (tabs with none stay blank)
TAB_BAND = {"explorer": "Raw Leads", "radar": "Filters", "allocation": "Qualified Leads", "call-sheets": "Working Lists",
            "scoreboard": "KPIs"}
NAV_CSS += """
.ybar{position:relative;display:block;width:100%;background:#FFD84D;height:20px;overflow:hidden}
.ybar i{position:absolute;top:0;bottom:0;width:1px;background:rgba(17,19,23,.28)}
.appbar nav a.stg+a.stg{box-shadow:inset 1px 0 0 rgba(255,255,255,.32)}
.appbar nav a[data-m=explorer]+a[data-m=radar]{box-shadow:inset 1px 0 0 #C9CED8}
.ybar span{position:absolute;top:0;bottom:0;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden;
 font:700 12px/1 Inter,system-ui,sans-serif;color:#1A1A1A;letter-spacing:.02em}
"""
BAND_JS = """
(()=>{const h=document.querySelector(".appbar");if(!h)return;const B=__BAND__;
// its own block right under the header (never a flex item of the header, so a resize cannot pull it into the tab row);
// each label sits under its tab and is clipped to the visible part of the tab strip
const y=document.createElement("div");y.className="ybar";h.insertAdjacentElement("afterend",y);
const nav=h.querySelector("nav");const sp={};
for(const k in B){const a=h.querySelector('nav a[data-m="'+k+'"]');if(!a)continue;const s=document.createElement("span");s.textContent=B[k];y.appendChild(s);sp[k]=[a,s]}
const tabs=[...h.querySelectorAll("nav a")];const ln=[];for(let i=0;i<=tabs.length;i++){const l=document.createElement("i");y.appendChild(l);ln.push(l)}
const fit=()=>{const H=h.getBoundingClientRect().height;y.style.height=Math.max(14,Math.min(24,Math.round(H/3)))+"px";
const o=y.getBoundingClientRect().left,nr=nav?nav.getBoundingClientRect():{left:-1e9,right:1e9};
const put=(el,l,r)=>{const L=Math.max(l,nr.left),R=Math.min(r,nr.right);if(R-L<8){el.style.display="none";return}el.style.display="";el.style.left=(L-o)+"px";if(el.tagName==="SPAN")el.style.width=(R-L)+"px"};
for(const k in sp){const r=sp[k][0].getBoundingClientRect();put(sp[k][1],r.left,r.right)}
tabs.forEach((a,i)=>{const r=a.getBoundingClientRect();const x=r.left;ln[i].style.display=(i&&x>=nr.left&&x<=nr.right)?"":"none";ln[i].style.left=(x-o)+"px";
if(i===tabs.length-1){const z=r.right-1;ln[i+1].style.display=(z>=nr.left&&z<=nr.right)?"":"none";ln[i+1].style.left=(z-o)+"px"}})};
fit();addEventListener("resize",fit);if(nav)nav.addEventListener("scroll",fit,{passive:true});
if(window.ResizeObserver)new ResizeObserver(fit).observe(h);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit)})();
""".replace("__BAND__", __import__("json").dumps(TAB_BAND))


def nav_link(m, label):
    n, stage = STAGES.get(m, (None, ""))
    num = f'<span class="sn">{n}</span>' if n else ""
    sub = f"<small>{stage}</small>" if stage else ""
    return f'<a href="#{m}" data-m="{m}" class="stg">{num}<span class="sl">{label}{sub}</span></a>'

def split_page(s):
    styles = re.findall(r"<style[^>]*>(.*?)</style>", s, re.S)
    scripts = re.findall(r"<script>(.*?)</script>", s, re.S)
    links = re.findall(r"<link[^>]*>", s)
    body = re.sub(r"<style[^>]*>.*?</style>|<script>.*?</script>|<title>.*?</title>|<meta[^>]*>|<link[^>]*>", "", s, flags=re.S)
    return styles, scripts, links, body.strip()


def scope_sel(sel, scope):
    sel = sel.strip()
    if not sel:
        return sel
    m = re.match(r"(:root(?:\[[^\]]*\]|:not\([^)]*\))*)(.*)", sel)
    if m:
        rest = m.group(2).strip()
        head = m.group(1)
        return f"{head} {scope}" + (f" {rest}" if rest else "") if head != ":root" else (f"{scope} {rest}" if rest else scope)
    m = re.match(r"(html|body)\b(.*)", sel)
    if m:
        return scope + m.group(2)
    return f"{scope} {sel}"


def scope_css(css, scope):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            out.append(css[i:]); break
        head = css[i:j].strip()
        depth, k = 1, j + 1
        while k < n and depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0); k += 1
        inner = css[j + 1:k - 1]
        if head.startswith(("@media", "@supports", "@container")):
            out.append(head + "{" + scope_css(inner, scope) + "}")
        elif head.startswith("@"):
            out.append(head + "{" + inner + "}")
        else:
            out.append(",".join(scope_sel(x, scope) for x in head.split(",")) + "{" + inner + "}")
        i = k
    return "".join(out)


SHELL_CSS = """
body{background:var(--k-bg);margin:0}
.appbar{display:flex;align-items:center;gap:10px 22px;flex-wrap:wrap;min-height:56px;background:var(--k-brand);color:#fff;
 padding:0 max(24px,env(safe-area-inset-right,0px)) 0 max(24px,env(safe-area-inset-left,0px));font:400 14px/1.2 var(--k-f-body)}
.appbar .logo{height:22px;width:auto;display:block}
.appbar .brand{font:700 16px var(--k-f-body)}
.appbar .prod{font:600 16px var(--k-f-body);letter-spacing:.01em;padding-left:16px;border-left:1px solid rgba(255,255,255,.4)}
.appbar nav{display:flex;align-self:stretch;gap:4px;margin-left:12px}
.appbar nav a{display:flex;align-items:center;padding:0 14px;color:rgba(255,255,255,.8);text-decoration:none;font-weight:600;border-bottom:3px solid transparent;border-top:3px solid transparent;outline:none;-webkit-tap-highlight-color:transparent;background:none}
.appbar nav a:hover{color:#fff;background:var(--k-brand-2)}
.appbar nav a[aria-current=page],.appbar nav a[aria-current=page]:hover,.appbar nav a[aria-current=page]:focus,.appbar nav a[aria-current=page]:active{color:#fff;border-bottom-color:#fff;background:none;box-shadow:none;outline:none}
.appbar nav a:focus{outline:none}
.appbar nav a:focus-visible{outline:2px solid #fff;outline-offset:-6px;border-radius:6px}
.appbar .run{margin-left:auto;font-size:13px;color:rgba(255,255,255,.85);white-space:nowrap}
.dh{margin-left:auto;position:relative}
.dhchip{display:flex;align-items:center;gap:8px;min-height:34px;padding:0 12px 0 8px;border-radius:999px;border:1px solid rgba(255,255,255,.45);background:rgba(255,255,255,.12);color:#fff;font:600 13px var(--k-f-body);cursor:pointer;white-space:nowrap}
.dhchip:hover{background:rgba(255,255,255,.2)}.dhchip:focus-visible{outline:2px solid #fff;outline-offset:2px}
.dhi{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;font:700 13px/1 var(--k-f-body);background:#fff;color:var(--k-ok)}
.dhchip[data-s=warn] .dhi{color:var(--k-warn)}.dhchip[data-s=fail] .dhi{background:var(--k-bad);color:#fff}
.dhpanel{position:absolute;right:0;top:calc(100% + 8px);z-index:50;width:min(440px,calc(100vw - 32px));max-height:min(78vh,720px);overflow:auto;background:var(--k-surface);color:var(--k-text);border:1px solid var(--k-border);border-radius:12px;box-shadow:0 12px 32px rgba(17,19,23,.18);padding:14px 16px;font:400 14px/1.45 var(--k-f-body)}
.dhtop{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}.dhtop b{font:600 16px var(--k-f-body)}
.dhx{border:0;background:none;font-size:20px;line-height:1;cursor:pointer;color:var(--k-text-2);width:32px;height:32px;border-radius:6px}.dhx:focus-visible{outline:2px solid var(--k-action)}
.dhr{border-top:1px solid var(--k-border);padding:10px 0}.dhr.dim{opacity:.6}
.dhh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.dhh .dhi{background:var(--k-ok-soft);color:var(--k-ok)}
.dhr[data-s=warn] .dhh .dhi{background:var(--k-warn-soft);color:var(--k-warn)}.dhr[data-s=fail] .dhh .dhi{background:var(--k-bad);color:#fff}
.dhs{color:var(--k-text-2)}.dhm{color:var(--k-text-2);font-size:13px;margin:2px 0 0 28px}
.dhr ul{margin:4px 0 0 28px;padding-left:14px}.dhr li{margin:1px 0}
.dhfix{margin:6px 0 0 28px;background:var(--k-highlight);border-radius:6px;padding:6px 8px}
.dhstrip{border-top:1px solid var(--k-border);padding-top:10px;margin-top:2px}.dhsh{font-weight:600;color:var(--k-text-2);font-size:13px;margin-bottom:4px}
.dhstrip table{border-collapse:collapse;font-size:13px}.dhstrip td{padding:2px 6px 2px 0}.dhstrip td.dd{color:var(--k-text-2);font-size:12px}
.dot{display:inline-block;width:12px;height:12px;border-radius:50%;background:var(--k-border)}.dot[data-s=ok]{background:var(--k-ok)}.dot[data-s=warn]{background:var(--k-warn-line)}.dot[data-s=fail]{background:var(--k-bad)}
.dhnote{color:var(--k-text-2);font-size:12px;margin:10px 0 0}
@media(max-width:700px){.dh{position:static;margin-left:auto;order:2}.appbar nav{order:3}.dhpanel{position:fixed;top:calc(env(safe-area-inset-top,0px) + 64px);left:16px;right:16px;width:auto;max-height:calc(100vh - 96px)}.dhchip .dht{max-width:9em;overflow:hidden;text-overflow:ellipsis}}
@media(max-width:700px){.appbar{gap:0 14px;padding-top:10px}.appbar .run{display:none}.appbar .prod{padding-left:12px}.appbar nav{margin-left:0;width:100%;min-height:44px;overflow-x:auto;scrollbar-width:none}.appbar nav a{flex:1 0 auto;justify-content:center;white-space:nowrap;padding:0 10px}}
"""

SHELL_JS = """
const APP={active:""};
function mkDoc(id){const root=document.getElementById("m-"+id);
return new Proxy(document,{get(t,p){
if(p==="getElementById")return x=>root.querySelector("#"+CSS.escape(String(x)));
if(p==="querySelector")return s=>root.querySelector(s);
if(p==="querySelectorAll")return s=>root.querySelectorAll(s);
if(p==="addEventListener")return (ty,fn,o)=>document.addEventListener(ty,ev=>{if(APP.active===id)fn(ev)},o);
const v=Reflect.get(t,p);return typeof v==="function"?v.bind(t):v}})}
function show(id){const ids=__IDS__;if(!ids.includes(id))id=ids[0];APP.active=id;
ids.forEach(k=>{document.getElementById("m-"+k).hidden=k!==id;const a=document.querySelector('.appbar a[data-m="'+k+'"]');if(a){if(k===id)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")}});
try{localStorage.setItem("app-module",id)}catch(_){}
dispatchEvent(new Event("resize"));if(typeof HEALTH!=="undefined")HEALTH.render(id)}
addEventListener("hashchange",()=>show(location.hash.slice(1)));
/* Map taps (Ryan, 2026-12-06): one record per tap in the db collection "map_opens" (builder, kind, tab, whose list, viewer id,
   time). Works only where the page has the db (the shared app); the private app records nothing. */
(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db)return;let uid="";
try{const u=await c.use("user");uid=u?((await u.id())||""):""}catch(_){}
document.addEventListener("click",ev=>{const a=ev.target.closest&&ev.target.closest("a[data-maptap]");if(!a)return;
db.collection("map_opens").add({builder:String(a.dataset.b||"").slice(0,140),kind:a.dataset.maptap,tab:APP.active,list:a.dataset.rep||"",by:uid,at:new Date().toISOString()}).catch(()=>{})},true)}catch(_){}})();
document.addEventListener("click",ev=>{const a=ev.target.closest(".appbar nav a");if(a&&ev.detail)requestAnimationFrame(()=>a.blur())});
/* Ryan, 2026-12-06: "I want the top section to be the same size for both tabs so that when I toggle, the grey section below
   starts at the same place, no matter the size of the window". Allocation and Call Sheets headers take the taller natural
   height of the two, re-measured on resize, on a tab switch and whenever a header's content changes. */
const HEADS=(()=>{const ids=["allocation","call-sheets"];let busy=false,t=0;
function measure(){if(busy)return;busy=true;const H=ids.map(k=>document.querySelector("#m-"+k+" .mhead")).filter(Boolean);if(H.length<2){busy=false;return}
const vis=document.querySelector(".module:not([hidden])"),w=vis?vis.getBoundingClientRect().width:innerWidth;
const hs=H.map(h=>{const m=h.closest(".module"),was=m.hidden;if(was){m.hidden=false;m.style.cssText+=";position:absolute;visibility:hidden;left:0;top:0;box-sizing:border-box;width:"+w+"px"}
h.style.minHeight="";const v=h.getBoundingClientRect().height;if(was){m.hidden=true;m.style.position=m.style.visibility=m.style.left=m.style.top=m.style.width=m.style.boxSizing=""}return v});
const mx=Math.ceil(Math.max(...hs));H.forEach(h=>{h.style.minHeight=mx+"px";h.style.boxSizing="border-box"});busy=false}
function soon(){clearTimeout(t);t=setTimeout(measure,60)}
addEventListener("resize",soon);addEventListener("load",soon);
const mo=new MutationObserver(()=>{if(!busy)soon()});
setTimeout(()=>{ids.forEach(k=>{const h=document.querySelector("#m-"+k+" .mhead");if(h)mo.observe(h,{childList:true,subtree:true,characterData:true})});measure()},0);
return {measure}})();
"""


LOGO = re.compile(r'<img src="(data:image/[^"]+)" alt="Avenue One">')


def restyle(mid, body):
    """The module's own top becomes one header: title and status left, controls right (Ryan, 2026-12-03: "appears to
    be a formal application ... Focus on workflow and seamless visual formatting"). Ids and classes the module's script
    uses are kept, so its logic is untouched."""
    if mid == "call-sheets":
        m = re.search(r'<div class="a1bar">(.*?<div class="fresh">.*?</div>)</div>\s*<div class="top">(.*?)</div>\s*(?=<div class="ws">)', body, re.S)
        if m:
            ctl = re.sub(r'<img [^>]*>|<span class="ttl">[^<]*</span>', "", m.group(1))
            # Ryan, 2026-12-06: like Allocation, the title stays on one line and the goal sits under "How it works"
            # Ryan, 2026-12-07: "Remove the How it works button"
            left = re.sub(r'<p><b>Goal:</b>(.*?)</p>', '', m.group(2), count=1, flags=re.S)
            head = (f'<header class="mhead"><div class="mh-l">{left}</div><div class="mh-r">{ctl}</div></header>')
            body = body[:m.start()] + head + body[m.end():]
    if mid == "allocation":
        m = re.search(r'<div class="top"><h1>(.*?)</h1><p>(.*?)</p></div>\s*<div class="bar" id="bar"></div>', body, re.S)
        if m:
            day = re.search(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{4}-\d{2}-\d{2})", m.group(1))
            hs = re.search(r"<b>(HubSpot as of [^<]*?)\.?</b>\s*", m.group(2))
            help_ = re.sub(r"<b>HubSpot as of [^<]*</b>\s*", "", m.group(2))
            nice = (_dt.date.fromisoformat(day.group(2)).strftime("%A, ") + UI.date(day.group(2)) if day else "")
            sub = " · ".join(x for x in (nice, (hs.group(1) if hs else "")) if x)
            # Ryan, 2026-12-06: one row (title, date, How it works) beside the Rough slot strips; Clear all moves into the help
            # Ryan, 2026-12-10: no "Allocation Pool" title in the header (the tab names it)
            head = (f'<header class="mhead mh-al"><div class="mh-l"><div class="mh-subrow"><p class="mh-sub">{sub}</p>'
                    f'</div></div>'
                    f'<div class="mh-r"><div class="bar" id="bar"></div></div></header>')
            body = body[:m.start()] + head + body[m.end():]
    return body


MODULE_CSS = """
#m-{m}{padding-top:0!important}
#m-{m} .mhead{display:flex;flex-wrap:wrap;align-items:center;gap:12px 28px;background:var(--panel);border-bottom:1px solid var(--line);
 margin:0 calc(-1*max(16px,env(safe-area-inset-right,0px))) 16px calc(-1*max(16px,env(safe-area-inset-left,0px)));
 padding:16px max(24px,env(safe-area-inset-right,0px)) 14px max(24px,env(safe-area-inset-left,0px))}
#m-{m} .mh-l{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1 1 320px}
#m-{m} .mh-l h1{font:600 20px/1.2 var(--k-f-body);letter-spacing:-.01em;color:var(--k-text);margin:0}
#m-{m} .mh-l p{margin:0;color:var(--muted);font-size:14px}
#m-{m} .mh-r{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin-left:auto}
#m-{m} .mh-help{flex:1 0 100%;font-size:14px;color:var(--muted)}
#m-{m} .mh-help summary{cursor:pointer;font-weight:600;color:var(--k-action);width:max-content;list-style:none}
#m-{m} .mh-help summary::-webkit-details-marker{display:none}
#m-{m} .mh-help summary::before{content:"ⓘ ";font-weight:400}
#m-{m} .mh-help p{margin:6px 0 0;max-width:110ch}
#m-{m} .mh-al{align-items:flex-start;padding-top:12px;padding-bottom:12px}#m-{m} .mh-al .mh-l{flex:1 1 280px}
#m-{m} .mh-subrow{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}#m-{m} .mh-subrow .mh-help{flex:0 1 auto}
#m-{m} .mh-subrow .mh-help[open]{flex:1 0 100%}
#m-{m} .rs{display:grid;gap:6px}
/* Ryan, 2026-12-06: "line up the status meters on both pages": one grid for Allocation and Call Sheets; the dots column fits the Rough size (rules; 40 from 2026-12-23) */
#m-{m} .rs-row{display:grid;grid-template-columns:76px max-content 330px;align-items:center;column-gap:10px;font-size:13px;color:var(--k-text-2);white-space:nowrap}
#m-{m} .rs-row .k-rep{justify-self:start}#m-{m} .rs-row .rs-span{grid-column:2 / 4;overflow:hidden;text-overflow:ellipsis}
#m-{m} .rs-dots{display:inline-flex;gap:3px}
#m-{m} .bar .rs{display:flex;gap:28px;align-items:flex-start}#m-{m} .rs-big{display:flex;flex-direction:column;align-items:center;gap:8px}
#m-{m} .rs-big .rs-dots{display:grid;grid-template-columns:repeat(5,22px);gap:5px}#m-{m} .rs-big .rs-d{width:22px;height:22px;border-width:2px}
#m-{m} .rs-d{display:inline-block;flex:none;width:11px;height:11px;border-radius:50%;border:1.5px solid var(--k-border-2);box-sizing:border-box}#m-{m} .rs-d.in{background:#004080;border-color:#004080}#m-{m} .rs-d.add{background:#0073E6;border-color:#0073E6}#m-{m} .rs-d.late{background:#F0B429;border-color:#C98A00}#m-{m} .rs-d.lock{background:repeating-linear-gradient(45deg,#98A2B3 0 2px,#FFFFFF 2px 4px);border-color:#667085}#m-{m} .rs-d.sug{background:#FFFFFF;border:2px dashed #0073E6}#m-{m} .rs-t b.lt-y{color:#8A5300}
#m-{m} .meter,#m-{m} .mh-al .mh-r .bar{display:grid;grid-template-columns:auto;align-items:center;gap:14px}
#m-{m} .rs-chip{justify-self:start}
#m-{m} .rs-t b{font:600 14px var(--k-f-num);color:var(--k-text)}
@media(max-width:1100px){#m-{m} .rs-row{grid-template-columns:76px max-content auto;white-space:normal}#m-{m} .meter,#m-{m} .mh-al .mh-r .bar{grid-template-columns:auto}}
@media(max-width:700px){#m-{m} .rs-row{display:flex;flex-wrap:wrap;gap:6px 10px}}
#m-{m} .mh-titlerow{display:flex;align-items:center;gap:14px;flex-wrap:wrap;min-height:36px}
/* Ryan, 2026-12-07: "The header 'Call Sheets' and 'Allocation' ... should be perfectly aligned with the HOW IT WORKS In the
   same position": same title row height on both tabs, and "How it works" leads the second row (the date follows it) */
#m-{m} .mh-subrow .mh-help{order:-1}#m-{m} .mh-subrow{min-height:20px}#m-{m} .mh-subrow .fresh{margin:0!important}#m-{m} .mh-l .fresh{font-size:14px;color:var(--muted);display:flex;gap:8px;align-items:center;margin:2px 0 0}
"""

CS_CSS = """
#m-call-sheets .sw{border:1px solid var(--k-border);border-radius:var(--k-r-md);background:var(--k-surface-2);padding:2px;gap:2px}
#m-call-sheets .swb{color:var(--k-text-2);border:0!important;border-radius:6px;padding:0 12px;min-height:30px;font:600 13px var(--k-f-body)}
#m-call-sheets .swb span{color:var(--k-text-3)}
#m-call-sheets .swb[aria-pressed="true"]{background:var(--k-surface);color:var(--k-text);box-shadow:0 0 0 1px var(--k-border),0 1px 2px rgba(17,19,23,.06)}
#m-call-sheets .swb:focus-visible,#m-call-sheets .mh-r .rfb:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#m-call-sheets .mh-r .fresh{margin:0;width:auto;font-size:13px;color:var(--muted);display:flex;gap:8px;align-items:center}   /* Ryan, 2026-12-11: orange "HubSpot Refresh", 20% larger, black text */
#m-call-sheets .mh-r .rfb{color:#FFFFFF;border:1px solid #0062C4;background:#0062C4;border-radius:var(--k-r-md);min-height:36px;padding:0 12px;font:700 16px var(--k-f-body)}#m-call-sheets .mh-r .rfb:hover{background:#004F9E;border-color:#004F9E}
#m-call-sheets .mh-r .fresh{display:flex;flex-direction:column;align-items:flex-start;gap:3px}#m-call-sheets .mh-r .fresh .rf-msg{font-size:13px;color:var(--muted);display:block}#m-call-sheets .mh-r .fresh .rf-msg.old{color:#B54708;font-weight:600}
#m-call-sheets #viewing{order:3}
#m-call-sheets .mh-subrow{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}#m-call-sheets .mh-subrow .mh-help{flex:0 1 auto}#m-call-sheets .mh-subrow .mh-help[open]{flex:1 0 100%}
#m-call-sheets .mhead{align-items:flex-start;padding-top:12px;padding-bottom:12px}
/* Ryan, 2026-12-18: the band under the tabs is one row, about a quarter of its old height: [rep switch] [HubSpot Refresh + status] ... [Key] [The Rough n of <size> · n late] */
#m-call-sheets .mhead{flex-wrap:nowrap;align-items:center;gap:8px 14px;padding-top:5px;padding-bottom:5px;margin-bottom:12px}
#m-call-sheets .mhead .mh-r{display:contents}#m-call-sheets .mhead:has(.ltl-key) .mh-l{order:2;flex:0 0 auto;margin-left:auto;container-type:normal}
#m-call-sheets .mhead .mh-rc{order:1;display:flex;align-items:center;gap:6px 14px;min-width:0}#m-call-sheets .mhead .mh-r .meter{order:3;display:flex;min-width:0}
#m-call-sheets .mhead .mh-rc .fresh{flex-direction:row;align-items:center;gap:10px;min-width:0}
#m-call-sheets .mhead .mh-r .rfb{min-height:30px;font-size:14px;padding:0 12px;white-space:nowrap}
#m-call-sheets .mhead .mh-r .fresh .rf-msg{margin:0;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
#m-call-sheets .mhead .swb{min-height:26px}
#m-call-sheets .mhead .rs-num{flex-direction:row!important;align-items:baseline;gap:8px}#m-call-sheets .mhead .rs-num .rs-n b{font-size:20px}#m-call-sheets .mhead .rs-num .rs-l,#m-call-sheets .mhead .rs-num .rs-lt{font-size:13px}
@media (max-width:900px){#m-call-sheets .mhead{flex-wrap:wrap}#m-call-sheets .mhead:has(.ltl-key) .mh-l{margin-left:0}#m-call-sheets .mhead .mh-rc{flex-wrap:wrap}#m-call-sheets .mhead .mh-r .meter{order:2}#m-call-sheets .mhead:has(.ltl-key) .mh-l{order:3}
#m-call-sheets .mhead .swb,#m-call-sheets .mhead .mh-r .rfb{min-height:44px}#m-call-sheets .mhead .mh-r .fresh .rf-msg{white-space:normal}}#m-call-sheets .swb{background:none;cursor:pointer}#m-call-sheets .sw{display:inline-flex}
/* Ryan, 2026-12-18 ("a"): Allocation's band is one row too, the same height as Call Sheets, so the grey area starts at the same y on both tabs: [date · HubSpot as of] ... [Key] [Ben n of <size> · late] [Mike ...] */
#m-allocation .mhead.mh-al{flex-wrap:nowrap;align-items:center;gap:8px 14px;padding-top:5px;padding-bottom:5px;margin-bottom:12px}
#m-allocation .mh-al .mh-l{flex:1 1 auto;min-width:0}#m-allocation .mh-al .mh-sub{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#m-allocation .mh-al .mh-r{margin-left:auto;flex:0 0 auto;flex-wrap:nowrap}#m-allocation .mhead.mh-al .mh-r .bar{display:flex;flex-direction:row;flex-wrap:wrap;justify-content:flex-start;align-items:center;gap:8px 14px}
#m-allocation .mh-al .bar .rs{gap:18px;align-items:center}#m-allocation .mh-al .rs-big{flex-direction:row;align-items:baseline;gap:8px}
#m-allocation .mh-al .rs-num .rs-n b{font-size:20px}#m-allocation .mh-al .rs-num .rs-n{font-size:14px}#m-allocation .mh-al .rs-num .rs-sub{min-height:0;font-size:13px}#m-allocation .mh-al .rs-sub:empty{display:none}
@media (max-width:900px){#m-allocation .mhead.mh-al{flex-wrap:wrap}#m-allocation .mh-al .mh-l{flex:1 0 100%}#m-allocation .mh-al .mh-sub{white-space:normal}#m-allocation .mh-al .mh-r{margin-left:0;flex-wrap:wrap;justify-content:flex-start}#m-allocation .mhead.mh-al .mh-r,#m-allocation .mhead.mh-al .mh-r .bar{max-width:100%;min-width:0}#m-allocation .mhead.mh-al .bar .rs{gap:8px 16px;flex:1 0 100%;flex-wrap:wrap;min-width:0}}
"""

AL_CSS = """
#m-allocation .mh-r .bar{border:0;background:none;padding:0;margin:0;gap:8px}
#m-allocation .mh-r .tally{white-space:nowrap;display:flex;align-items:center;gap:6px}
#m-allocation .mh-r .tally+.tally{padding-left:14px;border-left:1px solid var(--k-border)}
#m-allocation #reset{display:none}
#m-allocation .mh-r .tally{flex-wrap:nowrap}
@media(max-width:700px){#m-allocation .mh-r{flex-direction:column;align-items:flex-start;margin-left:0;gap:6px}#m-allocation .mh-r .bar{flex-direction:column;align-items:flex-start}#m-allocation .mh-r .tally+.tally{padding-left:0;border-left:0}}
"""


def _health(run):
    """runs/<date>/data-health.json (scripts/data_health.py), as JSON safe inside a script; null when not built."""
    p = os.path.join(run, "data-health.json")
    import json as _j
    return _j.dumps(_j.load(open(p, encoding="utf-8")) if os.path.exists(p) else None).replace("<", "\\u003c")


HEALTH_JS = r"""
/* Data health meter (Ryan, 2026-12-04; plan v2): one status for the open tab, a panel with each source, what it
   affects and who fixes it. refresh = our pipeline (fail blocks publishing); source = upstream behind (warn, an owner). */
const HEALTH=(()=>{const H=__HEALTH__;const chip=document.getElementById("dhchip"),panel=document.getElementById("dhpanel");
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const ICON={ok:"✓",warn:"!",fail:"×"},RANK={ok:0,warn:1,fail:2},ORDER=["hubspot","elementix","sheet"];   /* County filings left the meter for the GTM tab (Ryan, 2026-12-06: "behind the scenes") */
let tab="allocation";
/* Ryan, 2026-12-16 ("yes, execute all five changes"; cc as the systems engineer): the badge itself says when a Data refresh
   stopped and why, and how many of today's refreshes published. It reads this app's own data_refreshes copy live (the
   Data refresh runbook writes each lock doc to both apps), so a stop shows even though nothing new was published. */
let RF=[];(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db)return;
db.collection("data_refreshes").onSnapshot(sn=>{RF=(sn.docs||[]).map(d=>(d.data&&d.data())||{}).filter(x=>x&&x.started_at);render()},()=>{})}catch(_){}})();
const etDay=t=>{try{return new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York"}).format(new Date(t))}catch(_){return""}};
function rfToday(){const t=RF.filter(x=>x.status!=="queued"&&etDay(x.started_at)===TODAY_ET).sort((a,b)=>String(a.started_at).localeCompare(String(b.started_at)));
return {n:t.filter(x=>x.status==="done").length,m:t.length,last:t[t.length-1]}}
function rfStopped(){const l=rfToday().last;return l&&l.status==="blocked"&&H&&new Date(l.started_at)>new Date(H.built_at||0)?l:null}
/* Ryan, 2026-12-15 ("within 2 hours Is fine ... The last HubSpot refresh time should always be as of the last HubSpot
   refresh"; replaces D-031): HubSpot reads its last refresh time; live, a build from an earlier ET day fails and a
   refresh older than max_age_hours (2) warns, against the viewer's clock */
const TODAY_ET=new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York"}).format(new Date());
function old_(v){return !!(v.at&&v.max_age_hours&&(Date.now()-new Date(v.at).getTime())/36e5>v.max_age_hours)}
function live(k,v){if(k!=="hubspot"||v.status==="fail")return v.status;if((H.built_on_et||H.date)<TODAY_ET)return"fail";return old_(v)&&v.status==="ok"?"warn":v.status}
function hhead(v,s){if(!v.at||s===v.status)return v.headline;const h=Math.floor((Date.now()-new Date(v.at).getTime())/36e5);return s==="fail"?"Not today's build · last refresh "+age(v.at):"Last refresh "+age(v.at)+" ("+h+" h old)"}
function age(at){if(!at)return"";return new Date(at).toLocaleString("en-US",{timeZone:"America/New_York",month:"short",day:"numeric",hour:"numeric",minute:"2-digit"})+" ET"}
function render(t){if(t)tab=t;if(!chip)return;
if(!H){chip.dataset.s="warn";chip.querySelector(".dhi").textContent="!";chip.querySelector(".dht").textContent="Data health not on record";panel.innerHTML="<p>The data health check did not run for this build.</p>";return}
const S=H.sources,inTab=ORDER.filter(k=>(S[k].affects||[]).includes(tab));
const st=k=>live(k,S[k]);const bad=inTab.filter(k=>st(k)!=="ok");const worst=inTab.reduce((a,k)=>RANK[st(k)]>RANK[a]?st(k):a,"ok");
const stop=rfStopped(),shown=stop&&RANK[worst]<1?"warn":worst;
chip.dataset.s=shown;chip.querySelector(".dhi").textContent=ICON[shown];
chip.querySelector(".dht").textContent=stop?"Refresh stopped "+age(stop.blocked_at||stop.started_at).replace(/^[A-Za-z]{3} \d+, /,""):worst==="ok"?"Data OK":worst==="fail"?"Refresh failed":`${bad.length} need${bad.length===1?"s":""} attention`;
chip.title=inTab.map(k=>`${S[k].label}: ${k==="hubspot"?hhead(S[k],st(k)):S[k].headline}`).join("\n");   /* the headline is written at build time; the age is live (Ryan, 2026-12-09) */
const row=k=>{const v=S[k],s=st(k),here=inTab.includes(k);return `<div class="dhr${here?"":" dim"}" data-s="${s}"><div class="dhh"><span class="dhi" aria-hidden="true">${ICON[s]}</span><b>${e(v.label)}</b><span class="dhs">${e(k==="hubspot"?hhead(v,s):v.headline)}</span></div>
<div class="dhm">Affects ${e(v.affects_text)}${here?"":" (not this tab)"} · ${v.kind==="refresh"?"updated by the morning run":"data from the lead upload"} · owner: ${e(v.owner)}</div>
<ul>${(v.detail||[]).map(d=>`<li>${e(d)}</li>`).join("")}</ul>${v.fix?`<p class="dhfix"><b>Fix:</b> ${e(v.fix)}</p>`:""}</div>`};
const strip=`<div class="dhstrip"><div class="dhsh">Last ${H.history.length} day${H.history.length===1?"":"s"}</div><table><tbody>${ORDER.map(k=>`<tr><td>${e(S[k].label)}</td>${H.history.map(h=>`<td><span class="dot" data-s="${h.status[k]||"none"}" title="${e(h.date)}: ${e(h.status[k]||"not on record")}"></span></td>`).join("")}</tr>`).join("")}<tr><td></td>${H.history.map(h=>`<td class="dd">${e(h.date.slice(5).replace("-","/"))}</td>`).join("")}</tr></tbody></table></div>`;
const rf=rfToday(),stopRow=stop?`<div class="dhr" data-s="warn"><div class="dhh"><span class="dhi" aria-hidden="true">!</span><b>Latest refresh</b><span class="dhs">stopped ${e(age(stop.blocked_at||stop.started_at))}</span></div><div class="dhm">${e(String(stop.error||"no reason recorded").slice(0,240))}</div><div class="dhm">You are seeing the last good refresh. The next scheduled refresh tries again.</div></div>`:"";
panel.innerHTML=`<div class="dhtop"><b>Data health</b><button type="button" class="dhx" aria-label="Close">×</button></div>${stopRow}${[...inTab,...ORDER.filter(k=>!inTab.includes(k))].map(row).join("")}${strip}<p class="dhnote">${rf.m?`Refreshes today: <b>${rf.n} of ${rf.m}</b> published. `:""}Checked ${e(new Date(H.built_at).toLocaleString("en-US",{month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZone:"America/New_York"}))} ET. × means a morning refresh failed and nothing new is published. ! means data from the lead upload is behind; the row names who fixes it.</p>`;
panel.querySelector(".dhx").onclick=close}
function open_(){panel.hidden=false;chip.setAttribute("aria-expanded","true");render();(panel.querySelector(".dhx")||panel).focus()}
function close(){panel.hidden=true;chip.setAttribute("aria-expanded","false");chip.focus()}
if(chip){chip.onclick=()=>panel.hidden?open_():close();
document.addEventListener("keydown",ev=>{if(ev.key==="Escape"&&!panel.hidden){ev.stopPropagation();close()}},true);
document.addEventListener("click",ev=>{if(!panel.hidden&&!ev.target.closest(".dh"))close()});
setInterval(()=>render(),60000)}
return {render}})();
"""


def module(mid, label, s, links):
    """One module page -> (scoped css, section, script, logo). The kit is taken out (the shell emits it once)."""
    s, _had = UI.lift(s)
    st, sc, ln, body = split_page(s)
    lg = LOGO.search(body)
    body = restyle(mid, body)
    for l in ln:
        if l not in links and "fonts.googleapis" not in l:
            links.append(l)
    scope = f"#m-{mid}"
    css = (f"{scope}{{min-height:60vh}}" + "".join(scope_css(x, scope) for x in st)
           + MODULE_CSS.replace("{m}", mid) + {"call-sheets": CS_CSS, "allocation": AL_CSS}.get(mid, ""))
    sec = f'<section id="m-{mid}" class="module" aria-label="{label}" hidden>{body}</section>'
    return css, sec, "(function(document){\n" + "\n".join(sc) + f'\n}})(mkDoc("{mid}"));', (lg.group(1) if lg else None)


def kit_css():
    return UI.TOKENS_CSS + UI.COMPONENT_CSS


def rules_footer(run):
    """Ryan, 2026-12-11 ("C"): the reps' rules in force, one line each, no history, from the decisions register
    (runs/<d>/decisions-in-force.json, written by scripts/decisions.py). Collapsed at the foot of Call Sheets."""
    p = os.path.join(run, "decisions-in-force.json")
    if not os.path.exists(p):
        return ""
    import html as _h
    xs = json.load(open(p, encoding="utf-8")).get("reps", [])
    if not xs:
        return ""
    li = "".join("<li>" + _h.escape(x["line"]) + "</li>" for x in xs)
    return ('<details class="rif" style="margin:24px 0 8px;font:400 13px var(--k-f-body);color:var(--k-text-2)">'
            '<summary style="cursor:pointer;font-weight:600">Rules in force (' + str(len(xs)) + ')</summary>'
            '<ul style="margin:8px 0 0 18px;padding:0">' + li + '</ul></details>')


def picks_snapshot(run):
    """The GTM app's picks as copied into runs/<d>/launch/picks.json ({"docs": [...]}) -> a JS array literal (no markup)."""
    p = os.path.join(run, "launch", "picks.json")
    try:
        docs = json.load(open(p, encoding="utf-8")).get("docs") or []
    except (OSError, ValueError, AttributeError):
        docs = []
    keep = ("builder", "pick", "released_at", "loaded_at", "by")
    rows = [{k: d.get(k) for k in keep if isinstance(d.get(k), str)} for d in docs if isinstance(d, dict)]
    return json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")


# Ryan, 2026-12-15: "you never moved the Flow tab off of the Sourcing App": the reps' app leaves Flow out; the GTM app
# (make_gtm_app.py, which reads MODULES) keeps it.
REPS_MODULES = [m for m in MODULES if m[0] != "flow"]


# check_run.py --test only: a module page git does not keep (call-sheets/*.html hold contacts and are git-ignored) is
# absent in a fresh checkout; the self-test builds with a placeholder instead of crashing. Never set by a real build.
STUB_MISSING = False


def read_module(run, rel):
    p = os.path.join(run, rel)
    if STUB_MISSING and not os.path.exists(p):
        return "<!doctype html><html><head><title>stub</title></head><body><main><p>module not in this checkout</p></main></body></html>"
    return open(p, encoding="utf-8").read()


def build(date, out_dir=None):
    run = os.path.join(ROOT, "runs", date)
    links, css, mods, js = [UI.FONTS], [kit_css(), SHELL_CSS, NAV_CSS], [], []
    for mid, label, rel in REPS_MODULES:
        src = read_module(run, rel)
        if mid == "allocation":   # Lead Ledger plan chunk 4 (Ryan, 2026-12-14): a read-only mirror of the GTM app's picks
            src = src.replace("/*RO*/false", "true").replace("/*SNAP*/null", picks_snapshot(run))
        c, sec, j, lg = module(mid, label, src, links)
        if lg and not globals().get("_LOGO"):
            globals()["_LOGO"] = lg
        if mid == "call-sheets":
            sec = sec[:sec.rfind("</section>")] + rules_footer(run) + "</section>"
        css.append(c); mods.append(sec); js.append(j)
    ids = [m[0] for m in REPS_MODULES]
    nav = "".join(nav_link(m, l) for m, l, _ in REPS_MODULES)
    # a first visit opens on Call Sheets, the rep's job (Ryan, 2026-12-05: "Keep" the four shared tabs, reps open on
    # Call Sheets); a link with #tab or the tab last opened in this browser still wins
    boot = ('{let h=location.hash.slice(1),s="";try{s=localStorage.getItem("app-module")||""}catch(_){}'
            'show(h||s||"call-sheets")}')
    page = ("<meta charset=\"utf-8\">\n<title>Avenue One Sourcing</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n" + "\n".join(links) +
            "\n<style>" + "\n".join(css).replace("</", "<\\/") + "</style>\n"
            f'<header class="appbar">' + (f'<img class="logo" src="{globals()["_LOGO"]}" alt="Avenue One">' if globals().get("_LOGO") else '<span class="brand">Avenue One</span>') +
            f'<span class="prod">Builder Coverage</span><nav aria-label="Modules">{nav}</nav>'
            f'<div class="dh"><button type="button" class="dhchip" id="dhchip" aria-expanded="false" aria-controls="dhpanel"><span class="dhi" aria-hidden="true"></span><span class="dht">Data health</span></button>'
            f'<div class="dhpanel" id="dhpanel" role="dialog" aria-label="Data health" hidden></div></div></header>\n' + "\n".join(mods) +
            "\n<script>\n" + UI.KIT_JS + "\n" + HEALTH_JS.replace("__HEALTH__", _health(run)) + "\n" + SHELL_JS.replace("__IDS__", repr(ids).replace("'", '"')) + "\n" + BAND_JS + "\n" + "\n".join(js) + "\n" + boot + "\n</script>\n")
    out = os.path.join(out_dir or os.path.join(run, "launch"), "app.html")
    import facts as F   # Ryan, 2026-12-25 ("A"): no page names a person as the data source; stored text is reworded on the page's copy
    open(out, "w", encoding="utf-8").write(F.plain_words(page))
    return out


OUTPUTS = ("app.html", "gtm-app.html")
MANIFEST = "build.json"


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def build_all(date, out_dir=None):
    """One build (systems plan step 5; Ryan, 2026-12-09): both apps from the run's dated sources only, then
    launch/build.json with each output's sha256. check_run.py "One build" rebuilds into a temp folder and compares, so a
    published copy is never edited in place: change a source or a builder and run scripts/refresh_today.py."""
    import json as _j, make_gtm_app
    d = out_dir or os.path.join(ROOT, "runs", date, "launch")
    outs = [build(date, d), make_gtm_app.build(date, d)]
    _j.dump({"date": date, "built_by": "scripts/make_app.py", "outputs": {os.path.basename(o): sha(o) for o in outs}},
            open(os.path.join(d, MANIFEST), "w", encoding="utf-8"), indent=1)
    return outs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    # Ryan's private copy is built from the same run every time, never one without the other (Ryan, 2026-12-04:
    # "this should be refreshed on the same schedule ... both dashboards should always be in lock step").
    for o in build_all(a.date):
        print(o)
    return 0


if __name__ == "__main__":
    sys.exit(main())
