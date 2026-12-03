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
import argparse, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = [("allocation", "Allocation", os.path.join("launch", "allocation.html")),
           ("call-sheets", "Call Sheets", os.path.join("call-sheets", "shared.html"))]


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
:root{color-scheme:light dark;--app-bg:light-dark(#ffffff,#0f1115);--app-ink:light-dark(#14161b,#eef0f4);--app-mut:light-dark(#5b6170,#a5abb8);--app-line:light-dark(#e3e6ec,#2a2e37);--app-acc:light-dark(#1f5eff,#7ea2ff);--app-tab:light-dark(#f3f5f8,#191c22)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
body{background:var(--app-bg);color:var(--app-ink);margin:0}
.appbar{display:flex;align-items:center;gap:18px;flex-wrap:wrap;padding:10px max(2vw,16px,env(safe-area-inset-right,0px)) 10px max(2vw,16px,env(safe-area-inset-left,0px));border-bottom:1px solid var(--app-line);background:var(--app-bg);font:600 15px/1.2 Inter,system-ui,sans-serif}
.appbar .brand{font:700 16px "Space Grotesk",Inter,sans-serif;letter-spacing:-.01em;color:var(--app-ink);white-space:nowrap}
.appbar nav{display:flex;gap:4px;background:var(--app-tab);border:1px solid var(--app-line);border-radius:10px;padding:3px}
.appbar nav a{color:var(--app-mut);text-decoration:none;padding:7px 14px;border-radius:7px;min-height:36px;display:flex;align-items:center}
.appbar nav a[aria-current=page]{background:var(--app-bg);color:var(--app-ink);box-shadow:0 0 0 1px var(--app-line)}
.appbar nav a:hover{color:var(--app-ink)}.appbar nav a:focus-visible{outline:2px solid var(--app-acc);outline-offset:1px}
.appbar .run{margin-left:auto;font-weight:500;font-size:13px;color:var(--app-mut);white-space:nowrap}
@media(max-width:600px){.appbar .run{display:none}}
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


def build(date):
    run = os.path.join(ROOT, "runs", date)
    links, css, mods, js = [], [SHELL_CSS], [], []
    for mid, label, rel in MODULES:
        s = open(os.path.join(run, rel), encoding="utf-8").read()
        st, sc, ln, body = split_page(s)
        for l in ln:
            if l not in links:
                links.append(l)
        scope = f"#m-{mid}"
        css.append(f"{scope}{{min-height:60vh}}" + "".join(scope_css(x, scope) for x in st))
        mods.append(f'<section id="m-{mid}" class="module" aria-label="{label}" hidden>{body}</section>')
        js.append("(function(document){\n" + "\n".join(sc) + f'\n}})(mkDoc("{mid}"));')
    ids = [m[0] for m in MODULES]
    nav = "".join(f'<a href="#{m}" data-m="{m}">{l}</a>' for m, l, _ in MODULES)
    boot = ('{let h=location.hash.slice(1),s="";try{s=localStorage.getItem("app-module")||""}catch(_){}'
            'show(h||s||"allocation")}')
    page = ("<title>Avenue One Sourcing</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n" + "\n".join(links) +
            "\n<style>" + "\n".join(css).replace("</", "<\\/") + "</style>\n"
            f'<header class="appbar"><span class="brand">Avenue One · Sourcing</span><nav aria-label="Modules">{nav}</nav>'
            f'<span class="run">Run {date}</span></header>\n' + "\n".join(mods) +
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
