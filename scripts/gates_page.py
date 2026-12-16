#!/usr/bin/env python3 -I
"""The Lead gates page, generated (Ryan, 2026-12-15: "my goal is establish the workflow and gates engine so that I can see
what's working and what's being held up"; "I need this to refresh as I adjust the gates").

One page, rebuilt in about a minute from the rules and today's lead data, never by hand:
  the workflow   every step of rules intake.gate_engine in order: when it runs, what it costs, its rule, in plain words,
                 and today's held / flag / pass counts
  what moved     each gate's counts against the last build (runs/<d>/gates-page-state.json)
  held up        per gate, every lead not passing and why
  working        leads ready for the sales manager's approval, and approved leads at HubSpot or in the Pool

    python3 -I scripts/gates_page.py --date D            page from today's gates.json -> runs/D/lead-gates.html
    python3 -I scripts/gates_page.py --date D --rebuild  first re-run the chain after a gate change:
                                                         verify_queue --verdicts, leads.py, gates.py (no HubSpot pull)
    python3 -I scripts/gates_page.py --test
Then publish runs/D/lead-gates.html to https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc (the same link every time).
Shadow: the page shows what the engine decides; nothing reps see changes until a gate is switched on. Stdlib only."""
import argparse, glob, html, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
URL = "https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc"

# Presentation only (names and plain words); every rule value is read from rules/prioritization.json
NAME = {"timely": "1 Timely", "homebuilder": "2 Homebuilder", "project": "3 Project", "not_financed": "4 Not financed",
        "theirs": "5 Owns the land", "contact_on_file": "Contact on file", "paid_lookup": "Paid contact lookup",
        "approval": "Sales manager approves", "hubspot": "HubSpot records", "owner_set": "Owner set (allocation)",
        "enrolled": "Enrolled in the Loop"}
PLAIN = {"timely": "We check the builder will need money soon, not a year ago.",
         "homebuilder": "We confirm they build houses to sell, with our own evidence; Keenan's call is one input.",
         "project": "The project needs at least 5 home lots on a plan or plat.",
         "not_financed": "We check whether a bank already lent them money to build.",
         "theirs": "We check the builder owns or is buying that land.",
         "contact_on_file": "We look for a phone and email we already have, HubSpot first.",
         "paid_lookup": "Only if every gate passed and we have nothing, we pay to find the owner's phone and email.",
         "approval": "The sales manager gives the final OK.",
         "hubspot": "We set up the company, contact and Lead in HubSpot so a rep can work it.",
         "owner_set": "When it is allocated, the rep becomes the owner of all three records.",
         "enrolled": "The rep's Loop sequence starts (HubSpot API)."}
WHEN = {"before_approval": "Before approval", "approval": "Approval", "after_approval": "After approval",
        "on_allocation": "On allocation", "after_owner_set": "After owner set"}
OTHER_RULE = {"contact_on_file": "A phone or a deliverable email: HubSpot, then Keenan's tab",
              "paid_lookup": "Gates 1-5 all pass and nothing on file · Elementix, up to 25 a day · never bought twice",
              "approval": "Every gate above has run",
              "hubspot": "Company + contact + Lead read back (D-035)",
              "owner_set": "Owner field only, on records we created with a blank owner (D-028)",
              "enrolled": "The rep's own Loop sequence, once sequences are switched on (D-039)"}


def rules():
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return P["intake"]["gate_engine"], {g["id"]: g for g in P["intake"]["gates"]}


def state_of(G):
    """The counts and held ids per gate: what the next build compares with."""
    by = {}
    for r in G["rows"]:
        for k, v in r["gates"].items():
            s = by.setdefault(k, {"held": 0, "flag": 0, "pass": 0, "held_ids": []})
            if v["result"] in ("held", "flag", "pass"):
                s[v["result"]] += 1
            if v["result"] == "held":
                s["held_ids"].append(r["id"])
    return {"date": G["date"], "rules_hash": G.get("rules_hash", ""), "gates": by}


def moved(prev, cur):
    """One line per gate whose counts changed since the last build."""
    if not prev:
        return []
    out = []
    for k, c in cur["gates"].items():
        p = prev["gates"].get(k) or {"held": 0, "flag": 0, "pass": 0, "held_ids": []}
        bits = [f"{w} {p[w]} → {c[w]}" for w in ("held", "flag", "pass") if p[w] != c[w]]
        if bits:
            freed = len(set(p["held_ids"]) - set(c["held_ids"]))
            out.append({"gate": k, "text": " · ".join(bits) + (f" ({freed} no longer held)" if freed else "")})
    return out


# in gate order (gates.py): 2 homebuilder (builder research, web inside) · 3 project (lot count) · 4 not financed (loan)
# · 5 theirs (parcel owner) · contact on file (HubSpot). Ryan, 2026-12-16: "re-order" left to right in gate order.
CHECKS = [("timely", "Timely", "Filing date"), ("builder", "Builder research", "Elementix"), ("web", "Web lookup", "Web"), ("lots", "Lot count", "Plat / agenda"),
          ("loan", "Loan check", "Elementix"), ("parcel", "Parcel owner", "Elementix"), ("contact", "HubSpot contact", "HubSpot")]
GATE_OF = ["timely", "homebuilder", "homebuilder", "project", "not_financed", "theirs", "contact_on_file"]   # the gate each column feeds


def checks(G, L, facts=None, web=None):
    """Which checks have been run for each lead (Ryan, 2026-12-15: "a status box ... showing which checks have been run for
    each lead"). Read only from what the run already wrote: Verify facts (builder role, parcel), the web lookup ledger, the
    engine's own evidence (loan, contact) and the lead's lot count. Cell = [state run / not / na, short text]."""
    import facts as F
    if facts is None:
        p = os.path.join(ROOT, "data", "verify", "facts.csv")
        facts = {r["id"]: r for r in F.rd(p)} if os.path.exists(p) else {}
    web = F.web_lookups() if web is None else web
    rows = []
    for r in G["rows"]:
        f, g, x = facts.get(r["id"]) or {}, r["gates"], L.get(r["id"], {})
        role = (f.get("builder_role") or "").strip()
        b = ["run", f"{role} · {f.get('gathered_on', '')}".strip(" ·")] if role else ["not", "not run"]
        w = web.get(F.bkey(r["builder"])) if (r.get("builder") or "").strip() else None
        sf = (w or {}).get("site_found") or ""
        if w and sf in ("yes", "no"):
            wc = ["run", f"site {sf} · {w.get('checked_on', '')}".strip(" ·")]
        elif w:
            wc = ["run", f"no site confirmed · {w.get('checked_on', '')}".strip(" ·")]
        else:   # no ledger row: the builder's own domain in HubSpot counts as the web evidence (facts.web_status)
            v, why = (F.web_status(r["builder"], x.get("hubspot_id") or None, G.get("date"), web)[:2]
                      if (r.get("builder") or "").strip() else ("", ""))
            wc = ["run", why] if v == "yes" else ["not", "not run"]
        pm = (f.get("parcel_match") or "").strip()
        pc = ["run", f"{pm} · {f.get('checked_on', '')}".strip(" ·")] if f.get("checked_on") else ["not", "not run"]
        lw = (g.get("not_financed") or {}).get("why", "")
        lc = ["not", lw.replace("loan check ", "")] if lw.endswith(("not run", "not checked")) else \
             ["na", lw.replace("loan check ", "")] if "no address" in lw or "no mortgage records" in lw else \
             ["run", lw.replace("loan check ", "")] if lw else ["not", "not run"]
        cw = (g.get("contact_on_file") or {}).get("why", "")
        cc = ["run", "HubSpot checked" + (": none" if cw.startswith("none") else ": on file")] if cw else ["not", "not run"]
        lots = next((str(v) for v in (x.get("lots"), f.get("lots_found")) if str(v or "").strip() not in ("", "0", "None")), "")
        lo = ["run", lots + " lots"] if lots else ["not", "not on record"]
        tw = (g.get("timely") or {})
        tc = ["run", tw.get("why", "in the window")] if tw.get("result") == "pass" else ["not", tw.get("why", "not checked")]
        cells = [tc, b, wc, lo, lc, pc, cc]
        if not (r.get("builder") or "").strip() and cells[2][0] == "not":
            cells[2] = ["na", "no builder named"]
        if r["step"].startswith("held"):
            # Ryan, 2026-12-16 ("why would you skip gate and the run the next gate?", then "a"): a row reads left to right:
            # the gate that held the lead shows a red x, and every check after it is "not needed", even where an older
            # batch result exists (hover shows it)
            hg = r["step"].split(": ", 1)[-1]
            hwhy = (g.get(hg) or {}).get("why", "")
            cols = [i for i, k in enumerate(GATE_OF) if k == hg]
            if cols:
                at = cols[-1] if hg == "homebuilder" and str(hwhy).startswith("web") else cols[0]
                cells[at] = ["held", "held here: " + hwhy]
                for i in range(at + 1, len(cells)):
                    old_ = cells[i]
                    cells[i] = ["after", "not needed: held at " + CHECKS[at][1].lower() + ("" if old_[0] != "run" else " (an earlier result: " + old_[1] + ")")]
        rows.append([r["builder"], r["project"], x.get("metro", ""), r["step"], cells])
    rows.sort(key=lambda z: (z[3] != "your approval", z[3].startswith("held"), z[0].lower()))
    summary = [{"name": n, "run": sum(z[4][i][0] == "run" for z in rows), "not": sum(z[4][i][0] == "not" for z in rows),
                "na": sum(z[4][i][0] == "na" for z in rows),
                "held": sum(z[4][i][0] == "held" for z in rows), "after": sum(z[4][i][0] == "after" for z in rows),
                "src": CHECKS[i][2]} for i, (_k, n, _s) in enumerate(CHECKS)]
    return {"rows": rows, "summary": summary}


def whatif(G, L):
    """Per lead, each free gate's result reduced to a reason code, so the page can re-run the gates with Ryan's own settings
    (Ryan, 2026-12-16: "improve the lead gates artifact so I can tweak the filter to see what gets pass through").
    Codes only, read from the engine's own evidence; the page decides nothing anyone else sees."""
    import re as _re
    def code(k, v):
        res, why = v.get("result", ""), (v.get("why") or "").lower()
        if res == "pass":
            return "pass"
        if res == "flag":
            return "flag"
        if k == "timely":
            return "building" if "already building" in why else "past"
        if k == "homebuilder":
            if why.startswith("not:") or "land developer" in why or "name matches" in why:
                return "not"
            if "no website" in why:
                return "nosite"
            if "not on record" in why:
                return "norecord"
            return "unconf"
        if k == "project":
            if "lot count not on record" in why:
                return "nolots"
            if "lots" in why and _re.search(r"\b\d+ lots", why):
                return "few"
            return "nothome"
        return "held"
    out = []
    for r in G["rows"]:
        g, x = r["gates"], L.get(r["id"], {})
        m = _re.search(r"(\d+) lots", (g.get("project") or {}).get("why", "") or "")
        lots = int(m.group(1)) if m else None
        out.append([r["builder"], r["project"], x.get("metro", ""), r["step"],
                    [code(k, g.get(k) or {}) for k in ("timely", "homebuilder", "project", "not_financed", "theirs")], lots])
    return out


def model(G, L, prev):
    ge, gates = rules()
    cur = state_of(G)
    steps = []
    for s in ge["steps"]:
        k = s["id"]
        held, flag = [], []
        for r in G["rows"]:
            v = r["gates"].get(k) or {}
            if v.get("result") in ("held", "flag"):
                x = L.get(r["id"], {})
                (held if v["result"] == "held" else flag).append([r["builder"], r["project"], x.get("metro", ""), v.get("why", "")[:180]])
        c = cur["gates"].get(k, {"held": 0, "flag": 0, "pass": 0})
        steps.append({"id": k, "name": NAME.get(k, k), "when": WHEN.get(s["when"], s["when"]), "cost": s["cost"],
                      "path": s.get("path", ""), "rule": (gates.get(k) or {}).get("question") or OTHER_RULE.get(k, ""),
                      "plain": PLAIN.get(k, ""), "held": sorted(held), "flag": sorted(flag), "pass": c["pass"]})
    ready = sorted([r["builder"], r["project"], L.get(r["id"], {}).get("metro", "")] for r in G["rows"] if r["step"] == "your approval")
    after = sorted([r["builder"], r["project"], r["step"]] for r in G["rows"] if r["step"] in ("Pool", "Needs HubSpot"))
    pre = [s["id"] for s in ge["steps"] if s["when"] == "before_approval" and s["cost"] == "free" and s["id"] != "contact_on_file"]
    clean = sum(all(r["gates"][k]["result"] == "pass" for k in pre) for r in G["rows"])
    return {"date": G["date"], "rules_hash": G.get("rules_hash", ""), "mode": ge["mode"], "leads": len(G["rows"]), "clean": clean,
            "ready": ready, "after": after, "steps": steps, "moved": moved(prev, cur),
            "prev": (prev or {}).get("built_at", ""), "checks": checks(G, L), "whatif": whatif(G, L)}, cur


CSS = """:root{color-scheme:light dark;--bg:light-dark(#F4F5F7,#111317);--card:light-dark(#FFFFFF,#1B1E25);--ink:light-dark(#111317,#F3F4F6);--ink2:light-dark(#4A5163,#B3B8C6);--line:light-dark(#DADDE3,#343946);--brand:#0073E6;--held:light-dark(#C62828,#FF8A80);--pass:light-dark(#1E7B4F,#5FD39A);--gate:light-dark(#EEF0F3,#23262F)}
:root:not([data-theme=light]){}@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark}}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box}body{background:var(--bg);color:var(--ink);font:15px/1.45 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
.wrap{max-width:1100px;margin:0 auto;padding:0 16px}.band{padding:22px 0}h1,h2{font-family:Montserrat,Inter,sans-serif;margin:0 0 6px}h1{font-size:28px}h2{font-size:20px}
.hero{background:var(--brand);color:#fff;padding:2rem 0 1.4rem}.hero p{margin:0;max-width:80ch;opacity:.95}
.sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:14px}.sum div{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.35);border-radius:10px;padding:10px 12px;font-size:14px}.sum b{display:block;font:700 22px Montserrat,Inter,sans-serif}
.note{color:var(--ink2);font-size:13px;margin:4px 0 10px}.moved{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:0}.moved li{margin:3px 0}
.cols{display:grid;grid-template-columns:minmax(0,1fr) repeat(3,56px);gap:10px;align-items:center}
.hd{padding:0 14px 4px;font:600 12.5px Inter;color:var(--ink2)}.ct{font:600 14px Inter;text-align:right}.ct.h{color:var(--held)}.ct.f{color:var(--ink2)}.ct.p{color:var(--pass)}
details.st{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:8px 0}details.st>summary{cursor:pointer;list-style:none;padding:10px 14px}details.st>summary::-webkit-details-marker{display:none}
.nm{font:600 15px Inter}.nm::before{content:"▸ ";color:var(--ink2)}details[open] .nm::before{content:"▾ "}.meta{display:block;font-size:12.5px;color:var(--ink2);font-weight:400;margin-top:2px}
.body{padding:0 14px 12px}.rule{margin:2px 0}.plain{font-style:italic;color:var(--ink2);margin:2px 0 8px}
.body h3{font:700 12.5px Inter;margin:10px 0 4px;color:var(--ink2);text-transform:uppercase;letter-spacing:.03em}.body ul{margin:0;padding:0;list-style:none}
.body li{padding:6px 0;border-top:1px solid var(--line);font-size:14px}.body li b{font-weight:600}.body li.h b{color:var(--held)}.w{display:block;color:var(--ink2);font-size:13px}
.ck-sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:8px 0 12px}.ck-sum div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:13px;color:var(--ink2)}.ck-sum b{display:block;color:var(--ink);font:600 14px Inter}
.ck-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:0 0 8px}.ck-bar input[type=search]{flex:1 1 220px;min-width:0;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:14px Inter}.ck-bar label{font-size:13px;color:var(--ink2)}
.ck-wrap{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow-x:auto}.ck{border-collapse:collapse;width:100%;font-size:13px}.ck th,.ck td{padding:6px 8px;border-top:1px solid var(--line);text-align:left;vertical-align:top}.ck th{font:600 12px Inter;color:var(--ink2);border-top:0}
.ck{table-layout:fixed}.ck th,.ck td{padding:5px 8px;vertical-align:middle}.ck th.c{width:10.5%;text-align:center}.ck td.lead{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ck td.lead b{font-weight:600}.ck td.lead .s{color:var(--ink2)}.ck td.c{text-align:center;font-weight:700;font-size:15px}.c.run{color:var(--pass)}.c.not{color:var(--held)}.c.held{color:var(--held)}.c.na,.c.after{color:var(--ink2)}.c.after small{display:inline;font-size:10.5px}.ck td.c small{display:block;font:400 10.5px/1.2 Inter}.c.na small{display:inline;font-size:10.5px}.ck th .src{display:block;font-weight:400;font-size:10.5px}
@media (max-width:640px){.ck{min-width:600px}}
.wi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.wi-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px 16px}.wi-g fieldset{border:0;margin:0;padding:0}.wi-g legend{font:600 13px Inter;margin-bottom:4px}.wi-g label{display:block;font-size:13px;margin:3px 0;color:var(--ink)}.wi-g label.lock{color:var(--ink2)}.wi-g input[type=range]{width:120px;vertical-align:middle}
.wi-out{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;margin:12px 0 6px}.wi-out b{font:700 26px Montserrat,Inter,sans-serif}.wi-out .d{font-size:13px;color:var(--ink2)}.wi-out button{margin-left:auto;font:600 13px Inter;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);cursor:pointer}
.wi-list li .tag{font:600 11px Inter;padding:1px 6px;border-radius:6px;margin-left:6px}.tag.new{background:var(--pass);color:#fff}.tag.gone{background:var(--held);color:#fff}
.list{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:4px 14px}.list li{list-style:none;padding:6px 0;border-top:1px solid var(--line)}.list li:first-child{border-top:0}.list ul{margin:0;padding:0}"""

JS = r"""const D=__DATA__;
const e=v=>String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const li=(x,c)=>`<li class="${c}"><b>${e(x[0])}</b> · ${e(x[1]||"no project name")}${x[2]?" · "+e(x[2]):""}<span class="w">${e(x[3])}</span></li>`;
document.getElementById("steps").innerHTML=`<div class="cols hd"><span>Step</span><span class="ct">Held</span><span class="ct">Flag</span><span class="ct">Pass</span></div>`+
D.steps.map(s=>`<details class="st"><summary class="cols"><span class="nm">${e(s.name)}<span class="meta">${e(s.when)} · ${e(s.cost)}${s.path?" · "+e(s.path):""}</span></span><span class="ct ${s.held.length?"h":"f"}">${s.held.length}</span><span class="ct f">${s.flag.length}</span><span class="ct p">${s.pass}</span></summary>
<div class="body"><p class="rule"><b>Rule:</b> ${e(s.rule)}</p><p class="plain">${e(s.plain)}</p>${
s.held.length?`<h3>Held (${s.held.length})</h3><ul>${s.held.map(x=>li(x,"h")).join("")}</ul>`:""}${
s.flag.length?`<h3>Flag (${s.flag.length})</h3><ul>${s.flag.map(x=>li(x,"f")).join("")}</ul>`:""}${
!s.held.length&&!s.flag.length?`<p class="note">Nothing held up here.</p>`:""}</div></details>`).join("");
const L=(a,f)=>a.length?`<ul>${a.map(f).join("")}</ul>`:`<p class="note">None today.</p>`;
document.getElementById("ready").innerHTML=L(D.ready,x=>`<li><b>${e(x[0])}</b> · ${e(x[1]||"no project name")}${x[2]?" · "+e(x[2]):""}</li>`);
document.getElementById("after").innerHTML=L(D.after,x=>`<li><b>${e(x[0])}</b> · ${e(x[1]||"no project name")} · ${e(x[2])}</li>`);
document.getElementById("moved").innerHTML=D.moved.length?`<ul style="margin:0;padding-left:18px">${D.moved.map(m=>`<li><b>${e((D.steps.find(s=>s.id===m.gate)||{}).name||m.gate)}:</b> ${e(m.text)}</li>`).join("")}</ul>`:
`<span class="note">${D.prev?"No change since the last build.":"First build: changes show here after the next one."}</span>`;
const C=D.checks||{rows:[],summary:[]};
document.getElementById("cksum").innerHTML=C.summary.map(s=>`<div><b>${e(s.name)}</b>${s.run} run · ${s.not} to run${s.held?` · ${s.held} held here`:""}${s.after?` · ${s.after} not needed`:""}${s.na?` · ${s.na} n/a`:""}<span class="note" style="display:block;margin:2px 0 0">source: ${e(s.src)}</span></div>`).join("");
const ckDraw=()=>{const q=document.getElementById("ckq").value.toLowerCase(),o=document.getElementById("ckopen").checked;
const rs=C.rows.filter(r=>(!q||(r[0]+" "+r[1]+" "+r[2]+" "+r[3]).toLowerCase().includes(q))&&(!o||r[4].some(c=>c[0]==="not")));
document.getElementById("ckn").textContent=`${rs.length} of ${C.rows.length} leads`;
document.getElementById("ckrows").innerHTML=rs.map(r=>`<tr><td class="lead" title="${e(r[0]+" · "+(r[1]||"")+" · "+r[2]+" · "+r[3])}"><b>${e(r[0])}</b> · ${e(r[1]||"no project name")} <span class="s">· ${e(r[3])}</span></td>${r[4].map((c,i)=>`<td class="c ${c[0]}" title="${e(c[1])}">${c[0]==="run"?"✓":c[0]==="not"?`○<small>${e(C.summary[i].src)}</small>`:c[0]==="held"?"✕":c[0]==="after"?"<small>not needed</small>":"<small>n/a</small>"}</td>`).join("")}</tr>`).join("");};
document.getElementById("ckq").addEventListener("input",ckDraw);document.getElementById("ckopen").addEventListener("change",ckDraw);ckDraw();const W=D.whatif||[];const DEF={past:1,building:1,nosite:1,unconf:1,norecord:1,nolots:1,nothome:1,minlots:5,loanflag:0,parcelflag:0,hbflag:0,projflag:0};
const passes=(r,S)=>{const [t,h,p,l,o]=r[4];
if(t==="past"&&S.past)return false;if(t==="building"&&S.building)return false;
if(h==="not")return false;if(h==="nosite"&&S.nosite)return false;if(h==="unconf"&&S.unconf)return false;if(h==="norecord"&&S.norecord)return false;if(h==="flag"&&S.hbflag)return false;
if(p==="nothome"&&S.nothome)return false;if(p==="nolots"&&S.nolots)return false;if(p==="flag"&&S.projflag)return false;
if(r[5]!=null&&r[5]<S.minlots)return false;if(p==="few"&&r[5]==null)return false;
if(l==="held")return false;if(l==="flag"&&S.loanflag)return false;if(o==="held")return false;if(o==="flag"&&S.parcelflag)return false;return true;};
const wiRead=()=>{const S={};document.querySelectorAll("#wi [data-k]").forEach(i=>{S[i.dataset.k]=i.type==="checkbox"?(i.checked?1:0):+i.value});return S;};
const wiDraw=()=>{const S=wiRead();document.getElementById("wilots").textContent=S.minlots;
const base=new Set(W.filter(r=>passes(r,DEF)).map(r=>r[0]+"|"+r[1])),now=W.filter(r=>passes(r,S)),nowK=new Set(now.map(r=>r[0]+"|"+r[1]));
const add=now.filter(r=>!base.has(r[0]+"|"+r[1])).length,gone=[...base].filter(k=>!nowK.has(k));
document.getElementById("wicount").textContent=now.length;
document.getElementById("widelta").textContent=`vs today's rules (${base.size}): +${add} pass, −${gone.length} drop`;
const rows=now.map(r=>`<li><b>${e(r[0])}</b> · ${e(r[1]||"no project name")}${r[2]?" · "+e(r[2]):""}${r[5]!=null?" · "+r[5]+" lots":""}${base.has(r[0]+"|"+r[1])?"":'<span class="tag new">new</span>'}<span class="w">${e(r[3])}</span></li>`)
.concat(W.filter(r=>gone.includes(r[0]+"|"+r[1])).map(r=>`<li><b>${e(r[0])}</b> · ${e(r[1]||"no project name")}<span class="tag gone">drops</span></li>`));
document.getElementById("wilist").innerHTML=rows.length?`<ul>${rows.join("")}</ul>`:'<p class="note">No lead passes with these settings.</p>';};
const wiReset=()=>{document.querySelectorAll("#wi [data-k]").forEach(i=>{const v=DEF[i.dataset.k];if(i.type==="checkbox")i.checked=!!v;else i.value=v;});wiDraw();};
if(document.getElementById("wi")){document.querySelectorAll("#wi [data-k]").forEach(i=>i.addEventListener("input",wiDraw));document.getElementById("wireset").addEventListener("click",wiReset);wiReset();}"""


def render(M, built_at):
    held = sum(len(s["held"]) for s in M["steps"][:5])
    data = json.dumps(M, ensure_ascii=False).replace("</", "<\\/").replace("�", "\\ufffd")
    e = html.escape
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lead gates</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Montserrat:wght@700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<section class="hero"><div class="wrap"><h1>Lead gates</h1>
<p>Every step a raw lead goes through on its way to a rep, and what is passing or held up at each one. Gates filter only; the GTM Strategist prioritizes once a lead is qualified.</p>
<div class="sum"><div><b>{M['leads']}</b>leads checked</div><div><b>{M['clean']}</b>pass all 5 free gates</div><div><b>{len(M['ready'])}</b>ready for your approval</div><div><b>{len(M['after'])}</b>approved: HubSpot or Pool</div></div>
<p class="note" style="color:#fff;opacity:.85;margin-top:10px">Built {e(built_at)} from the run of {e(M['date'])} · rules {e(M['rules_hash'])} · {e(M['mode'])}: what the engine decides; reps see no change until a gate is switched on.</p></div></section>
<section class="band"><div class="wrap"><h2>What moved since the last build</h2><div class="moved" id="moved"></div></div></section>
<section class="band"><div class="wrap"><h2>The workflow</h2><p class="note"><b style="color:var(--held)">Held</b> = the data is there and the lead misses the rule. <b>Flag</b> = not measured yet (missing data); the lead still moves. Tap a step for its rule and its leads.</p><div id="steps"></div></div></section>
<section class="band"><div class="wrap"><h2>Working: ready for your approval ({len(M['ready'])})</h2><div class="list" id="ready"></div>
<h2 style="margin-top:18px">Approved: at HubSpot or in the Pool ({len(M['after'])})</h2><div class="list" id="after"></div>
<p class="note">Held at gates 1–5 today: {held} gate results.</p></div></section>
<section class="band"><div class="wrap"><h2>Try the gates: what passes?</h2><p class="note">Change a setting to see which leads would pass gates 1–5. This is a sandbox: nothing here changes the live rules. Ticked = that reason holds a lead (today's rules are the defaults). Locked rules always hold.</p>
<div class="wi" id="wi"><div class="wi-g">
<fieldset><legend>1 Timely</legend><label><input type="checkbox" data-k="past"> Hold: past the call window</label><label><input type="checkbox" data-k="building"> Hold: already building</label></fieldset>
<fieldset><legend>2 Homebuilder</legend><label><input type="checkbox" data-k="nosite"> Hold: no website found</label><label><input type="checkbox" data-k="unconf"> Hold: builder not confirmed after research</label><label><input type="checkbox" data-k="norecord"> Hold: no builder named</label><label><input type="checkbox" data-k="hbflag"> Hold: web not checked yet</label><label class="lock">🔒 Not a builder / land developer always holds</label></fieldset>
<fieldset><legend>3 Project</legend><label><input type="checkbox" data-k="nolots"> Hold: no lot count</label><label>Minimum lots: <input type="range" min="1" max="50" step="1" data-k="minlots"> <b id="wilots">5</b></label><label><input type="checkbox" data-k="nothome"> Hold: not a home-building filing</label><label><input type="checkbox" data-k="projflag"> Hold: product or stage to confirm</label></fieldset>
<fieldset><legend>4 Not financed</legend><label><input type="checkbox" data-k="loanflag"> Hold: loan intel / unclear / not run</label><label class="lock">🔒 Construction loan in place always holds</label></fieldset>
<fieldset><legend>5 Theirs (parcel owner)</legend><label><input type="checkbox" data-k="parcelflag"> Hold: parcel owner not confirmed</label></fieldset>
</div><div class="wi-out"><b id="wicount">0</b><span>leads pass</span><span class="d" id="widelta"></span><button id="wireset" type="button">Reset to today's rules</button></div>
<div class="list wi-list" id="wilist"></div></div></div></section>
<section class="band"><div class="wrap"><h2>Checks run per lead</h2><p class="note"><b style="color:var(--pass)">✓</b> run (hover for the result) · <b style="color:var(--held)">○</b> to run: a live lead still owes this check (source shown) · <b style="color:var(--held)">✕</b> the gate that held the lead · <small>not needed</small> after that gate, nothing more is needed (hover shows any older result) · <small>n/a</small> can't run (no address, no builder named, or a county with no mortgage records). Columns follow the gate order, left to right. Lot count is what is on record, not a check.</p>
<div class="ck-sum" id="cksum"></div>
<div class="ck-bar"><input type="search" id="ckq" placeholder="Filter by builder, project, metro or step" aria-label="Filter leads"><label><input type="checkbox" id="ckopen"> Only leads with a check still to run</label><span class="note" id="ckn" style="margin:0"></span></div>
<div class="ck-wrap"><table class="ck"><thead><tr><th>Builder (as named on the filing) · project · status</th>{''.join(f'<th class="c">{e(n)}<span class="src">{e(src)}</span></th>' for _k, n, src in CHECKS)}</tr></thead><tbody id="ckrows"></tbody></table></div></div></section>
<script>{JS.replace('__DATA__', data)}</script></body></html>"""


def build(date, rebuild=False):
    if rebuild:
        for args in (["verify_queue.py", "--date", date, "--verdicts"], ["leads.py", "--date", date], ["gates.py", "--date", date]):
            subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", args[0])] + args[1:], check=True, stdout=subprocess.DEVNULL)
    d = os.path.join(ROOT, "runs", date)
    G = json.load(open(os.path.join(d, "gates.json"), encoding="utf-8"))
    L = {x["id"]: x for x in json.load(open(os.path.join(d, "leads.json"), encoding="utf-8"))["leads"]}
    sp = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "gates-page-state.json")) if p.split(os.sep)[-2] <= date)
    prev = json.load(open(sp[-1], encoding="utf-8")) if sp else None
    M, cur = model(G, L, prev)
    import datetime as dt
    try:
        from zoneinfo import ZoneInfo
        now = dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M ET")
    except Exception:
        now = dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    out = os.path.join(d, "lead-gates.html")
    open(out, "w", encoding="utf-8").write(render(M, now))
    json.dump({**cur, "built_at": now}, open(os.path.join(d, "gates-page-state.json"), "w", encoding="utf-8"), indent=0)
    return out, M


def self_test():
    G = {"date": "2026-12-15", "rules_hash": "x", "rows": [
        {"id": "a", "builder": "A Homes", "project": "P", "step": "your approval",
         "gates": {k: {"result": "pass", "why": ""} for k in NAME}},
        {"id": "b", "builder": "B LLC", "project": "Q", "step": "held: homebuilder",
         "gates": {**{k: {"result": "pass", "why": ""} for k in NAME}, "homebuilder": {"result": "held", "why": "web: no site"}}}]}
    M, cur = model(G, {}, None)
    assert M["clean"] == 1 and [s["id"] for s in M["steps"]][0] == "timely" and len(M["ready"]) == 1
    hb = next(s for s in M["steps"] if s["id"] == "homebuilder")
    assert hb["held"][0][0] == "B LLC" and hb["rule"], hb
    G["rows"][1]["gates"]["homebuilder"] = {"result": "pass", "why": ""}
    M2, _ = model(G, {}, {**cur, "built_at": "t"})
    assert M2["moved"] and M2["moved"][0]["gate"] == "homebuilder" and "1 no longer held" in M2["moved"][0]["text"], M2["moved"]
    h = render(M2, "now")
    assert "<title>Lead gates</title>" in h and "�" not in h
    G["rows"][0]["gates"]["not_financed"] = {"result": "flag", "why": "loan check not run"}
    G["rows"][0]["gates"]["contact_on_file"] = {"result": "flag", "why": "none on file (HubSpot checked first)"}
    C = checks(G, {"a": {"lots": 12}}, facts={"a": {"builder_role": "homebuilder", "gathered_on": "2026-12-15",
                                                     "checked_on": "2026-12-15", "parcel_match": "exact"}}, web={})
    a = next(z for z in C["rows"] if z[0] == "A Homes")[4]
    assert [c[0] for c in a] == ["run", "run", "not", "run", "not", "run", "run"], a
    assert C["summary"][1]["run"] == 1 and C["summary"][1]["held"] == 1 and C["summary"][1]["not"] == 0, C["summary"]
    # B is held at builder research: a red x there, "not needed" after it, never a later check run past a held gate
    assert [c[0] for c in next(z for z in C["rows"] if z[0] == "B LLC")[4]] == ["run", "held"] + ["after"] * 5
    assert 'id="ckrows"' in h and "Checks run per lead" in h
    print("gates_page self-test: 9 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    out, M = build(a.date, a.rebuild)
    print(f"{os.path.relpath(out, ROOT)}: {M['leads']} leads, {M['clean']} pass all 5 free gates, {len(M['ready'])} ready for approval; "
          f"{len(M['moved'])} gate(s) moved. Publish to {URL}")


if __name__ == "__main__":
    main()
