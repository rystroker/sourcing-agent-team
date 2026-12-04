#!/usr/bin/env python3 -I
"""A static export of the Sourcing app (Ryan, 2026-12-04: "this needs to run as a static dashboard, not connected to
outside links. all values need to be "pasted" and not dynamic for this export").

    python3 -I scripts/make_static.py --date 2026-12-04 [--picks runs/<date>/launch/picks-snapshot.json]

Reads runs/<date>/launch/app.html (the live app, built by make_app.py; never changed here) and writes
runs/<date>/launch/sourcing-static-<date>.html:
  - no outside connection: the Google Fonts link is removed (system fonts), every link to a web page, phone or email is
    turned into plain text, and HubSpot buttons are hidden; no connector, no shared database
  - every value pasted: the shared picks are written into the board from a snapshot of the board's database
    (picks-snapshot.json); the page clock is frozen at the export time, so every age and "days ago" is fixed
  - read-only: pick, clear, "Mark called" and refresh buttons are hidden; nothing is saved in the browser
Stdlib only.
"""
import argparse, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GUARD = r"""/* Static export: frozen clock, no browser storage, no connector, no outside links */
(()=>{const T=__T__;const D0=Date;
class FD extends D0{constructor(...a){if(a.length)super(...a);else super(T)}static now(){return T}}
window.Date=FD;
const mem={getItem(){return null},setItem(){},removeItem(){},clear(){},key(){return null},length:0};
try{Object.defineProperty(window,"localStorage",{value:mem,configurable:true})}catch(_){}
try{Object.defineProperty(window,"sessionStorage",{value:mem,configurable:true})}catch(_){}
try{Object.defineProperty(window,"claude",{value:undefined,configurable:true})}catch(_){}
const strip=root=>root.querySelectorAll&&root.querySelectorAll("a[href]").forEach(a=>{
  const h=a.getAttribute("href")||"";if(h.startsWith("#"))return;
  if(/hubspot\.com/i.test(h)||/^\s*Open in /i.test(a.textContent)){const pv=a.previousSibling;if(pv&&pv.nodeType===3)pv.textContent=pv.textContent.replace(/\s*·\s*$/,"");a.remove();return}
  const s=document.createElement("span");s.className=a.className+" static-text";s.innerHTML=a.innerHTML;a.replaceWith(s)});
new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{if(n.nodeType===1){if(n.matches&&n.matches("a[href]"))strip(n.parentNode||document);else strip(n)}}))).observe(document.documentElement,{childList:true,subtree:true});
document.addEventListener("DOMContentLoaded",()=>strip(document));strip(document);
document.addEventListener("click",ev=>{const a=ev.target.closest&&ev.target.closest("a[href]");if(a&&!(a.getAttribute("href")||"").startsWith("#"))ev.preventDefault()},true);
})();
"""

STATIC_CSS = """
/* static export: read-only */
#m-allocation .pick,#m-allocation #clear2,#m-allocation #reset,#m-allocation #share,#m-allocation #msg,#m-allocation .acts small,
#m-call-sheets #mark,#m-call-sheets #rf,#m-call-sheets .rfb{display:none!important}
.static-text{text-decoration:none!important;cursor:default;color:inherit!important}
.static-banner{background:#FFF6CC;color:#111317;font:500 13px/1.4 system-ui,sans-serif;padding:8px max(24px,env(safe-area-inset-left,0px));border-bottom:1px solid #E8D98A}
.static-banner b{font-weight:700}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--picks", default="")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date, "launch")
    s = open(os.path.join(run, "app.html"), encoding="utf-8").read()
    now = dt.datetime.now(dt.timezone.utc)
    et = now.astimezone(dt.timezone(dt.timedelta(hours=-5)))
    # 1) no outside connection: fonts
    s = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", s)
    s = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^"]*">\s*', "", s)
    # 2) picks pasted into the board's data (allocation module's `const D=`)
    pp = a.picks or os.path.join(run, "picks-snapshot.json")
    picks = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else {}
    k = s.find("(function(document){")
    i = s.find("const D=", k)
    rows, end = json.JSONDecoder().raw_decode(s[i + 8:])
    for r in rows:
        r["kept"] = picks.get(r.get("sheet_builder"), "")
    s = s[:i + 8] + json.dumps(rows).replace("</", "<\\/") + s[i + 8 + end:]
    # 3) read-only board: a pick does nothing
    if s.count("function pick(w){") != 1:
        sys.exit("expected one pick() in the board script")
    s = s.replace("function pick(w){", "function pick(w){return;", 1)
    # 4) frozen clock, no storage, no connector, links to text: first thing in the page script
    j = s.find("<script>")
    s = s[:j + 8] + "\n" + GUARD.replace("__T__", str(int(now.timestamp() * 1000))) + s[j + 8:]
    # 5) read-only styles and a banner under the top bar
    s = s.replace("</style>", STATIC_CSS + "</style>", 1)
    n_p = sum(1 for v in picks.values() if v in ("Ben", "Mike"))
    banner = (f'<div class="static-banner"><b>Static export</b> · values as of {et.strftime("%a, %b %-d, %Y, %-I:%M %p")} ET · '
              f'picks as saved on the board ({n_p} picked, {sum(1 for v in picks.values() if v == "Pass")} passed) · '
              f'read-only, no live data or links</div>')
    s = s.replace("</header>\n", "</header>\n" + banner + "\n", 1)
    s = s.replace("<title>Avenue One Sourcing</title>", f"<title>Avenue One Sourcing · static {a.date}</title>", 1)
    out = os.path.join(run, f"sourcing-static-{a.date}.html")
    open(out, "w", encoding="utf-8").write(s)
    left = sorted(set(re.findall(r'(?:href|src)="(https?://[^"]+)"', s)))
    print(out, f"{len(s):,} bytes; picks pasted: {len(picks)}; static http(s) href/src left in markup: {len(left)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
