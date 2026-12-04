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
import argparse, datetime as _dt, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = [("allocation", "Allocation", os.path.join("launch", "allocation.html")),
           ("call-sheets", "Call Sheets", os.path.join("call-sheets", "shared.html")),
           ("scoreboard", "Scoreboard", os.path.join("launch", "scoreboard.html")),   # scripts/scoreboard_page.py (Ryan, 2026-12-04)
           ("flow", "Flow", os.path.join("launch", "flow.html"))]                      # scripts/flow_page.py (Ryan, 2026-12-04)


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
        if head.startswith("@media") or head.startswith("@supports"):
            out.append(head + "{" + scope_css(inner, scope) + "}")
        elif head.startswith("@"):
            out.append(head + "{" + inner + "}")
        else:
            out.append(",".join(scope_sel(x, scope) for x in head.split(",")) + "{" + inner + "}")
        i = k
    return "".join(out)


SHELL_CSS = """
:root{color-scheme:light;--app-bar:#0073E6;--app-bar-2:#0062C4;--app-on:#ffffff;--app-bg:#F3F4F6}
body{background:var(--app-bg);margin:0}
.appbar{display:flex;align-items:center;gap:10px 22px;flex-wrap:wrap;min-height:56px;background:var(--app-bar);color:var(--app-on);
 padding:0 max(24px,env(safe-area-inset-right,0px)) 0 max(24px,env(safe-area-inset-left,0px));font:500 14px/1.2 Inter,system-ui,sans-serif}
.appbar .logo{height:22px;width:auto;display:block}
.appbar .brand{font:700 16px "Space Grotesk",Inter,sans-serif}
.appbar .prod{font:600 15px "Space Grotesk",Inter,sans-serif;letter-spacing:.01em;padding-left:16px;border-left:1px solid rgba(255,255,255,.4)}
.appbar nav{display:flex;align-self:stretch;gap:4px;margin-left:12px}
.appbar nav a{display:flex;align-items:center;padding:0 14px;color:rgba(255,255,255,.78);text-decoration:none;font-weight:600;border-bottom:3px solid transparent;border-top:3px solid transparent}
.appbar nav a:hover{color:#fff;background:var(--app-bar-2)}
.appbar nav a[aria-current=page]{color:#fff;border-bottom-color:#fff}
.appbar nav a:focus-visible{outline:2px solid #fff;outline-offset:-4px}
.appbar .run{margin-left:auto;font-size:13px;color:rgba(255,255,255,.85);white-space:nowrap}
@media(max-width:700px){.appbar{gap:0 14px;padding-top:10px}.appbar .run{display:none}.appbar .prod{padding-left:12px}.appbar nav{margin-left:0;width:100%;min-height:44px}.appbar nav a{flex:1;justify-content:center}}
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
dispatchEvent(new Event("resize"))}
addEventListener("hashchange",()=>show(location.hash.slice(1)));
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
            head = (f'<header class="mhead"><div class="mh-l">{m.group(2)}</div><div class="mh-r">{ctl}</div></header>')
            body = body[:m.start()] + head + body[m.end():]
    if mid == "allocation":
        m = re.search(r'<div class="top"><h1>(.*?)</h1><p>(.*?)</p></div>\s*<div class="bar" id="bar"></div>', body, re.S)
        if m:
            day = re.search(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{4}-\d{2}-\d{2})", m.group(1))
            hs = re.search(r"<b>(HubSpot as of [^<]*?)\.?</b>\s*", m.group(2))
            help_ = re.sub(r"<b>HubSpot as of [^<]*</b>\s*", "", m.group(2))
            nice = (_dt.date.fromisoformat(day.group(2)).strftime("%A, %b %-d") if day else "")
            sub = " · ".join(x for x in (nice, (hs.group(1) if hs else "")) if x)
            head = (f'<header class="mhead"><div class="mh-l"><h1>Rough allocation</h1><p class="mh-sub">{sub}</p></div>'
                    f'<div class="mh-r"><div class="bar" id="bar"></div></div>'
                    f'<details class="mh-help"><summary>How it works</summary><p>{help_}</p></details></header>')
            body = body[:m.start()] + head + body[m.end():]
    return body


MODULE_CSS = """
#m-{m}{padding-top:0!important}
#m-{m} .mhead{display:flex;flex-wrap:wrap;align-items:center;gap:12px 28px;background:var(--panel);border-bottom:1px solid var(--line);
 margin:0 calc(-1*max(16px,env(safe-area-inset-right,0px))) 16px calc(-1*max(16px,env(safe-area-inset-left,0px)));
 padding:16px max(24px,env(safe-area-inset-right,0px)) 14px max(24px,env(safe-area-inset-left,0px))}
#m-{m} .mh-l{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1 1 320px}
#m-{m} .mh-l h1{font:600 22px/1.2 var(--f-head);letter-spacing:-.01em;color:var(--fg);margin:0}
#m-{m} .mh-l p{margin:0;color:var(--muted);font-size:13.5px}
#m-{m} .mh-r{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin-left:auto}
#m-{m} .mh-help{flex:1 0 100%;font-size:13.5px;color:var(--muted)}
#m-{m} .mh-help summary{cursor:pointer;font-weight:600;color:var(--accent);width:max-content;list-style:none}
#m-{m} .mh-help summary::-webkit-details-marker{display:none}
#m-{m} .mh-help summary::before{content:"ⓘ ";font-weight:400}
#m-{m} .mh-help p{margin:6px 0 0;max-width:110ch}
"""

CS_CSS = """
#m-call-sheets .mh-r .sw{border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:2px;gap:2px}
#m-call-sheets .mh-r .swb{color:var(--muted);border:0!important;border-radius:6px;padding:6px 14px;font:600 13px var(--f-body)}
#m-call-sheets .mh-r .swb[aria-pressed="true"]{background:var(--panel);color:var(--fg);box-shadow:0 0 0 1px var(--line),0 1px 2px rgba(17,19,23,.08)}
#m-call-sheets .mh-r .swb:focus-visible,#m-call-sheets .mh-r .rfb:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#m-call-sheets .mh-r .fresh{margin:0;width:auto;font-size:12.5px;color:var(--muted);display:flex;gap:8px;align-items:center}
#m-call-sheets .mh-r .rfb{color:var(--accent);border:1px solid var(--line);background:var(--panel);border-radius:6px;padding:5px 12px}
#m-call-sheets #viewing{order:3}
"""

AL_CSS = """
#m-allocation .mh-r .bar{border:0;background:none;padding:0;margin:0;gap:8px}
#m-allocation .mh-r .tally{font:600 13px var(--f-body);background:var(--bg);border:1px solid var(--line);border-radius:999px;padding:5px 12px;white-space:nowrap}
#m-allocation .mh-r .tally small{color:var(--muted)}
#m-allocation .mh-r .btn{font-size:13px;padding:6px 12px}
#m-allocation #reset{display:none}
"""


def build(date):
    run = os.path.join(ROOT, "runs", date)
    links, css, mods, js = [], [SHELL_CSS], [], []
    for mid, label, rel in MODULES:
        s = open(os.path.join(run, rel), encoding="utf-8").read()
        st, sc, ln, body = split_page(s)
        lg = LOGO.search(body)
        if lg and not globals().get("_LOGO"):
            globals()["_LOGO"] = lg.group(1)
        body = restyle(mid, body)
        for l in ln:
            if l not in links:
                links.append(l)
        scope = f"#m-{mid}"
        css.append(f"{scope}{{min-height:60vh}}" + "".join(scope_css(x, scope) for x in st))
        css.append(MODULE_CSS.replace("{m}", mid) + {"call-sheets": CS_CSS, "allocation": AL_CSS}.get(mid, ""))
        mods.append(f'<section id="m-{mid}" class="module" aria-label="{label}" hidden>{body}</section>')
        js.append("(function(document){\n" + "\n".join(sc) + f'\n}})(mkDoc("{mid}"));')
    ids = [m[0] for m in MODULES]
    nav = "".join(f'<a href="#{m}" data-m="{m}">{l}</a>' for m, l, _ in MODULES)
    boot = ('{let h=location.hash.slice(1),s="";try{s=localStorage.getItem("app-module")||""}catch(_){}'
            'show(h||s||"allocation")}')
    page = ("<title>Avenue One Sourcing</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n" + "\n".join(links) +
            "\n<style>" + "\n".join(css).replace("</", "<\\/") + "</style>\n"
            f'<header class="appbar">' + (f'<img class="logo" src="{globals()["_LOGO"]}" alt="Avenue One">' if globals().get("_LOGO") else '<span class="brand">Avenue One</span>') +
            f'<span class="prod">Sourcing</span><nav aria-label="Modules">{nav}</nav>'
            f'<span class="run">Data as of {_dt.date.fromisoformat(date).strftime("%a, %b %-d, %Y")}</span></header>\n' + "\n".join(mods) +
            "\n<script>\n" + SHELL_JS.replace("__IDS__", repr(ids).replace("'", '"')) + "\n" + "\n".join(js) + "\n" + boot + "\n</script>\n")
    out = os.path.join(run, "launch", "app.html")
    open(out, "w", encoding="utf-8").write(page)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    print(build(a.date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
