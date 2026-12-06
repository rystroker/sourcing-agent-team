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
import argparse, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_app as A  # noqa: E402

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


def radar_page():
    idx = open(os.path.join(RADAR, "index.html"), encoding="utf-8").read()
    idx = re.sub(r'<meta[^>]*>|<link[^>]*href="bx\.css"[^>]*>|<script src="[^"]*"></script>', "", idx)
    css = open(os.path.join(RADAR, "bx.css"), encoding="utf-8").read()
    data = {}
    for k in ("projects", "builders", "hubspot_matches"):
        d = json.load(open(os.path.join(RADAR, "data", k + ".json"), encoding="utf-8"))
        data[k] = d["rows"] if isinstance(d, dict) else d
    shim = SHIM.replace("__RADAR_DATA__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    code = "\n".join(open(os.path.join(RADAR, f), encoding="utf-8").read() for f in ("calc.js", "grid.js", "app.js"))
    return f"<style>{css}</style>\n{idx}\n<script>\n{shim}\n{code}\ndash._all();\n</script>"


GTM_CSS = """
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
    rows = "".join(f'<tr><td>{e(b)}</td><td>{e(cards.get(b, {}).get("project", "not on record"))}</td><td>{e(cards.get(b, {}).get("market", ""))}</td>'
                   f'<td>{e(cards.get(b, {}).get("stage_short", ""))}</td><td>{e(cards.get(b, {}).get("loan_check", "") or "not run")}</td>'
                   f'<td>{e(cards.get(b, {}).get("group_label", ""))}</td></tr>' for b in passed)
    body = (f'<div class="tw"><table><thead><tr><th>Builder</th><th>Project</th><th>Market</th><th>Stage</th><th>Loan check</th><th>Group</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>') if passed else '<p class="note">No builder is passed.</p>'
    return (f'<section class="card" id="friday-cleanup"><h2>Friday clean-up: passed builders · {len(passed)}</h2>'
            f'<p class="note">Passed on Allocation, so they are off the Priority groups. Each Friday: keep the pass, or tell Claude to clear it and the '
            f'builder returns to Allocation. Shared picks as of {e(as_of)}.</p>{body}</section>')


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
            f'<header class="mhead"><div class="mh-l"><h1>GTM Strategist</h1><p>Only Ryan has this link. Lists as of {e(as_of)}{"" if as_of == date else " (not refreshed today)"} ({e(rel)}).</p></div></header>\n'
            f'<section class="card" id="decisions-ryan"><h2>Your decisions</h2><p class="note">Only items the GTM Strategist has a recommendation on.</p>{ryan}</section>\n'
            f'<section class="card" id="decisions-hubspot"><h2>HubSpot Implementation</h2><p class="note">For Ron or others. Ron works the latest list every Friday at 3 pm ET. '
            f'Status: To do, Done, or Blocked (with who it waits on). Done items drop off the following Friday.</p>{hub}</section>'
            + passed_section(date))


GTM_BTN_CSS = """
.appbar .gtmbtn{display:inline-flex;align-items:center;min-height:34px;padding:0 14px;border-radius:8px;background:#FFF6CC;color:#111317;font:600 13px Inter,system-ui,sans-serif;text-decoration:none;white-space:nowrap;border:2px solid transparent}
.appbar .gtmbtn:hover{background:#FFEFA3}.appbar .gtmbtn[aria-current=page]{border-color:#111317}
.appbar .gtmbtn:focus-visible{outline:2px solid #fff;outline-offset:2px}
.appbar .dh{margin-left:auto}.appbar .dh+.gtmbtn{margin-left:0}
@media(max-width:700px){.appbar .gtmbtn{order:2}.appbar nav{overflow-x:auto;flex-wrap:nowrap}.appbar nav a{flex:0 0 auto}}
"""


def build(date):
    run = os.path.join(ROOT, "runs", date)
    mods_def = [(m, l, open(os.path.join(run, r), encoding="utf-8").read()) for m, l, r in A.MODULES]
    mods_def += [("radar", "Radar", radar_page()), ("gtm", "GTM Strategist", gtm_page(date))]
    links, css, mods, js = [A.UI.FONTS], [A.kit_css(), A.SHELL_CSS, GTM_BTN_CSS], [], []
    logo = None
    for mid, label, s in mods_def:
        c, sec, j, lg = A.module(mid, label, s, links)
        logo = logo or lg
        css.append(c); mods.append(sec); js.append(j)
    ids = [m[0] for m in mods_def]
    nav = "".join(f'<a href="#{m}" data-m="{m}">{l}</a>' for m, l, _ in mods_def if m != "gtm")
    boot = ('{show(location.hash.slice(1)||"gtm");scrollTo(0,0)}\n'
            'addEventListener("hashchange",()=>requestAnimationFrame(()=>scrollTo(0,0)));')  # a tab id can match an element id (the Radar's #radar)
    page = ("<meta charset=\"utf-8\">\n<title>GTM Strategist</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n" + "\n".join(links) +
            "\n<style>" + "\n".join(css).replace("</", "<\\/") + "</style>\n"
            '<header class="appbar">' + (f'<img class="logo" src="{logo}" alt="Avenue One">' if logo else '<span class="brand">Avenue One</span>') +
            f'<span class="prod">Sourcing</span><nav aria-label="Modules">{nav}</nav>'
            '<div class="dh"><button type="button" class="dhchip" id="dhchip" aria-expanded="false" aria-controls="dhpanel"><span class="dhi" aria-hidden="true"></span><span class="dht">Data health</span></button>'
            '<div class="dhpanel" id="dhpanel" role="dialog" aria-label="Data health" hidden></div></div>'
            '<a class="gtmbtn" href="#gtm" data-m="gtm">GTM Strategist</a></header>\n' + "\n".join(mods) +
            "\n<script>\n" + A.UI.KIT_JS + "\n" + A.HEALTH_JS.replace("__HEALTH__", A._health(run)) + "\n" +
            A.SHELL_JS.replace("__IDS__", json.dumps(ids)).replace("try{localStorage.setItem(\"app-module\",id)}catch(_){}", "") +
            "\n" + "\n".join(js) + "\n" + boot + "\n</script>\n")
    out = os.path.join(run, "launch", "gtm-app.html")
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
