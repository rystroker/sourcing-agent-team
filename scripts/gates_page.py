#!/usr/bin/env python3 -I
"""The Lead gates page, generated (Ryan, 2026-12-15: "my goal is establish the workflow and gates engine so that I can see
what's working and what's being held up"; "I need this to refresh as I adjust the gates").

One page, rebuilt in about a minute from the rules and the Project Ledger (D-067: every step and count is the ledger's
newest "qualified" event per project, scripts/ledger_view.py; gates.json fills only the text), never by hand:
  the workflow   every step of rules intake.gate_engine in order: when it runs, what it costs, its rule, in plain words,
                 and today's held / flag / pass counts
  what moved     each gate's counts against the last build (runs/<d>/gates-page-state.json)
  held up        per gate, every lead not passing and why
  working        leads ready for the sales manager's approval, and approved leads at HubSpot or in the Pool

    python3 -I scripts/gates_page.py --date D            page from today's gates.json -> runs/D/lead-gates.html
    python3 -I scripts/gates_page.py --date D --rebuild  first re-run the chain after a gate change:
                                                         verify_queue --verdicts, leads.py, gates.py (no HubSpot pull)
    python3 -I scripts/gates_page.py --test
The page is published to https://claude.ai/artifact/A8cL7eyaEXS3fhAoLSEfgc only by a run that publishes the apps, from the
same ledger state (scripts/lead_pages.py, reference/lead-status-pages.json; D-074: never by hand). That run
uses --date D without --rebuild: --rebuild re-runs gates.py and moves the ledger past the apps it just published.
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
         "homebuilder": "We confirm they build houses to sell, with our own evidence; the lead upload's call is one input.",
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
OTHER_RULE = {"contact_on_file": "A phone or a deliverable email: HubSpot, then the lead upload",
              "paid_lookup": "Gates 1-5 all pass and nothing on file · Elementix, no daily cap · never bought twice",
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
CHECKS = [("entity", "Entity named", "Signal Explorer"), ("address", "Address", "Signal Explorer"), ("timely", "Timely", "Filing date"), ("builder", "Builder research", "Elementix"), ("web", "Web lookup", "Web"), ("lots", "Lot count", "Plat / agenda"),
          ("loan", "Loan check", "Elementix"), ("parcel", "Parcel owner", "Elementix"), ("contact", "HubSpot contact", "HubSpot")]
GATE_OF = ["timely", "homebuilder", "homebuilder", "project", "not_financed", "theirs", "contact_on_file"]   # the gate each column feeds


def _code(k, v):
    """A gate result reduced to its reason code, from the engine's own evidence (for the page's live filters)."""
    import re as _re
    res, why = v.get("result", ""), (v.get("why") or "").lower()
    if res in ("pass", "flag"):
        return res
    if k == "timely":
        return "building" if "already building" in why else "past"
    if k == "homebuilder":
        if why.startswith("not:") or "land developer" in why or "name matches" in why:
            return "not"
        return "nosite" if "no website" in why else "norecord" if "not on record" in why else "unconf"
    if k == "project":
        return "nolots" if "lot count not on record" in why else "few" if _re.search(r"\b\d+ lots", why) else "nothome"
    return "held"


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
        ew = g.get("entity_named") or {"result": "pass", "why": "named: " + (r.get("builder") or "")}
        ec = ["run", ew.get("why", "")] if ew.get("result") == "pass" else ["not", ew.get("why", "")]
        aw = g.get("address") or {"result": "pass", "why": "location not checked"}
        ac = ["run", aw.get("why", "")] if aw.get("result") == "pass" else ["not", aw.get("why", "")]
        cells = [ec, ac, tc, b, wc, lo, lc, pc, cc]
        if not (r.get("builder") or "").strip() and cells[4][0] == "not":
            cells[4] = ["na", "no builder named"]
        hc = _code("homebuilder", g.get("homebuilder") or {})
        pcode = _code("project", g.get("project") or {})
        m = __import__("re").search(r"(\d+) lots", (g.get("project") or {}).get("why", "") or "")
        nlots = int(m.group(1)) if m else (int(lots) if lots.isdigit() else None)
        codes = ["pass" if ew.get("result") == "pass" else "held", "pass" if aw.get("result") == "pass" else "held", _code("timely", g.get("timely") or {}),
                 hc if hc in ("not", "unconf", "norecord") else "pass",
                 hc if hc in ("nosite", "flag") else "pass",
                 pcode, _code("not_financed", g.get("not_financed") or {}), _code("theirs", g.get("theirs") or {}),
                 (g.get("contact_on_file") or {}).get("result", "flag")]
        hw = ((x.get("gates") or {}).get("homebuilder") or g.get("homebuilder") or {})   # gate 2 before the web check
        etype = "Developer" if str(hw.get("why", "")).startswith("Developer") else "Builder" if hw.get("result") == "pass" else "Unknown"
        rows.append([r["builder"], r["project"], x.get("metro", ""), r["step"], cells, codes, nlots, etype])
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
    clean = sum(all((r["gates"].get(k) or {"result": "pass"})["result"] == "pass" for k in pre) for r in G["rows"])
    # Bad leads (D-085, Ryan, 2026-12-18): builders a rep sent back, held from every list while Ryan reviews them or after
    # he agreed (scripts/bad_leads.py); shown here so the page names every held lead
    try:
        import bad_leads as BL
        lab = {"pending": "waiting on Ryan's review", "agreed": "Ryan agreed: held"}
        bad = sorted([r.get("builder", ""), r.get("project") or "not on record", r.get("rep", ""), r.get("reason", ""), lab[r["status"]]]
                     for r in BL.statuses(BL.reports_path(G["date"]), BL.reviews_dir(G["date"]), G["date"]) if r["status"] in lab)
    except Exception:
        bad = []
    return {"date": G["date"], "rules_hash": G.get("rules_hash", ""), "as_of": G.get("as_of", ""), "mode": ge["mode"], "leads": len(G["rows"]), "clean": clean, "npre": len(pre), "bad": bad,
            "ready": ready, "after": after, "steps": steps, "moved": moved(prev, cur),
            "prev": (prev or {}).get("built_at", ""), "checks": checks(G, L)}, cur


CSS = """.tabs{background:var(--card);border-bottom:1px solid var(--line)}.tabs .wrap{display:flex;gap:4px;flex-wrap:wrap}.tabs button{border:0;background:none;padding:10px 12px;font:600 14px Inter;color:var(--ink2);cursor:pointer;border-bottom:2px solid transparent}.tabs button[aria-selected=true]{color:var(--ink);border-bottom-color:var(--brand)}details.gd{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:10px 0;padding:4px 14px}details.gd>summary{cursor:pointer;font:600 15px Inter;padding:8px 0}details.gd dl{margin:0 0 8px}details.gd dt{font:700 12.5px Inter;color:var(--ink);margin-top:8px}.gq{display:block;font:400 13px Inter;color:var(--ink2);margin-top:2px}details.gd dd{margin:2px 0 0;font-size:14px;line-height:1.45}
:root{color-scheme:light dark;--bg:light-dark(#F4F5F7,#111317);--card:light-dark(#FFFFFF,#1B1E25);--ink:light-dark(#111317,#F3F4F6);--ink2:light-dark(#4A5163,#B3B8C6);--line:light-dark(#DADDE3,#343946);--brand:#0073E6;--held:light-dark(#C62828,#FF8A80);--pass:light-dark(#1E7B4F,#5FD39A);--gate:light-dark(#EEF0F3,#23262F)}
:root:not([data-theme=light]){}@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark}}:root[data-theme=dark]{color-scheme:dark}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}.tw table{border-collapse:collapse;width:100%}.tw th,.tw td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);font-size:14px}.tw th{color:var(--ink2);font-weight:600}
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
.ck{table-layout:fixed}.ck th,.ck td{padding:5px 8px;vertical-align:middle}.ck{min-width:980px}.ck th.c{width:8.5%;text-align:center}.ck th.lead{width:11.5%}.ck td.lead{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ck td.lead b{font-weight:600}.ck td.lead .s{color:var(--ink2)}.ck td.c{text-align:center;font-weight:700;font-size:15px}.c.run{color:var(--pass)}.c.not{color:var(--held)}.c.held{color:var(--held)}.c.na,.c.after{color:var(--ink2)}.c.after small{display:inline;font-size:10.5px}.ck td.c small{display:block;font:400 10.5px/1.2 Inter}.c.na small{display:inline;font-size:10.5px}.ck th .src{display:block;font-weight:400;font-size:10.5px}
@media (max-width:640px){.ck{min-width:600px}}
.wi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.wi-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px 16px}.wi-g fieldset{border:0;margin:0;padding:0}.wi-g legend{font:600 13px Inter;margin-bottom:4px}.wi-g label{display:block;font-size:13px;margin:3px 0;color:var(--ink)}.wi-g label.lock{color:var(--ink2)}.wi-g input[type=range]{width:120px;vertical-align:middle}
.wi-out{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;margin:12px 0 6px}.wi-out b{font:700 26px Montserrat,Inter,sans-serif}.wi-out .d{font-size:13px;color:var(--ink2)}.wi-out button{margin-left:auto;font:600 13px Inter;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);cursor:pointer}
.wi-list li .tag{font:600 11px Inter;padding:1px 6px;border-radius:6px;margin-left:6px}.tag.new{background:var(--pass);color:#fff}.tag.gone{background:var(--held);color:#fff}
.ck-out{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;margin:6px 0 10px}.ck-out b{font:700 26px Montserrat,Inter,sans-serif}.ck-out .d{font-size:13px;color:var(--ink2)}.ck-out button{margin-left:auto;font:600 13px Inter;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);cursor:pointer}
.ck tr.ctl th{border-top:0;padding:2px 4px;font-weight:400;vertical-align:top}.ck tr.ctl select,.ck tr.ctl input{width:100%;font:12px Inter;padding:3px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);margin:1px 0}.ck tr.ctl label{font-size:11px;color:var(--ink2)}.ck tr.ctl input[type=number]{width:56px}.ck th.heldn{font:600 11px Inter;color:var(--held);text-align:center}
.ck tr.ok td{background:color-mix(in srgb,var(--pass) 8%,transparent)}.ck td.res{font-weight:600;font-size:12px}.ck td.res.held{color:var(--held)}.tag{font:600 10px Inter;padding:1px 5px;border-radius:6px;margin-left:4px}.tag.new{background:var(--pass);color:#fff}.tag.gone{background:var(--held);color:#fff}
.ck-bar select{padding:7px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:13px Inter}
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
const C=D.checks||{rows:[],summary:[]};const NC=9;
const DEF={entity:"on",address:"on",timely:"both",builder:"confirmed",web:"site",minlots:5,lotsreq:"yes",loan:"inplace",parcel:"off",contact:"off"};
const ckS=()=>{const S={};document.querySelectorAll("#ck [data-k]").forEach(i=>S[i.dataset.k]=i.type==="number"?(+i.value||0):i.value);return S;};
const fails=(r,i,S)=>{const c=r[5][i],n=r[6];if(i===0)return c==="held"&&S.entity!=="off";if(i===1)return c==="held"&&S.address!=="off";switch(i-2){
case 0:return (c==="past"&&(S.timely==="both"||S.timely==="past"))||(c==="building"&&(S.timely==="both"||S.timely==="building"));
case 1:return c==="not"||(c==="norecord"&&S.builder!=="off")||(c==="unconf"&&S.builder==="confirmed");
case 2:return (c==="nosite"&&S.web!=="off")||(c==="flag"&&S.web==="checked");
case 3:return c==="nothome"||(n==null&&S.lotsreq==="yes")||(n!=null&&n<S.minlots);
case 4:return c==="held"||(c==="flag"&&S.loan==="intel");
case 5:return c==="held"||(c==="flag"&&S.parcel==="confirmed");
case 6:return c!=="pass"&&S.contact==="required";}return false;};
const firstFail=(r,S)=>{for(let i=0;i<NC;i++)if(fails(r,i,S))return i;return -1;};
const ckDraw=()=>{const S=ckS(),q=document.getElementById("ckq").value.toLowerCase(),o=document.getElementById("ckopen").value;
const res=C.rows.map(r=>({r,f:firstFail(r,S),f0:firstFail(r,DEF)}));
const pass=res.filter(x=>x.f<0),base=res.filter(x=>x.f0<0);
const add=res.filter(x=>x.f<0&&x.f0>=0).length,drop=res.filter(x=>x.f>=0&&x.f0<0).length;
document.getElementById("ckpass").textContent=pass.length;
document.getElementById("ckdelta").textContent=`vs today's rules (${base.length}): +${add} pass, −${drop} drop`;
const per=Array(NC).fill(0);res.forEach(x=>{if(x.f>=0)per[x.f]++;});
document.querySelectorAll("#ck .heldn").forEach((el,i)=>el.textContent=per[i]?`${per[i]} held here`:"none held here");
const rs=res.filter(x=>(!q||(x.r[0]+" "+x.r[1]+" "+x.r[2]+" "+x.r[3]).toLowerCase().includes(q))&&(o==="all"||(o==="pass"?x.f<0:x.f>=0)));
document.getElementById("ckn").textContent=`${rs.length} of ${C.rows.length} leads`;
document.getElementById("ckrows").innerHTML=rs.map(({r,f,f0})=>`<tr class="${f<0?"ok":""}"><td class="lead" title="${e(r[0])}"><b>${e(r[0])}</b></td><td class="lead" title="${e((r[1]||"")+" · "+r[2])}">${e(r[1]||"no project name")}</td><td class="lead">${e(r[7]||"")}</td>${r[4].map((c,i)=>
f>=0&&i===f?`<td class="c held" title="${e("held here: "+c[1])}">✕</td>`:f>=0&&i>f?`<td class="c after" title="${e("not needed: held at "+CHECKS_N[f]+(c[0]==="run"?" (an earlier result: "+c[1]+")":""))}"><small>not needed</small></td>`:
`<td class="c ${c[0]==="run"?"run":c[0]==="na"?"na":"not"}" title="${e(c[1])}">${c[0]==="run"?"✓":c[0]==="na"?"<small>n/a</small>":"○<small>"+e(SRC[i])+"</small>"}</td>`).join("")}<td class="c res ${f<0?"run":"held"}">${f<0?"passes":"held"}${(f<0)!==(f0<0)?`<span class="tag ${f<0?"new":"gone"}">${f<0?"new":"drops"}</span>`:""}</td></tr>`).join("");};
const CHECKS_N=__CHECKS_N__,SRC=__SRC__;
const ckReset=()=>{document.querySelectorAll("#ck [data-k]").forEach(i=>i.value=DEF[i.dataset.k]);ckDraw();};
document.querySelectorAll("#ck [data-k]").forEach(i=>i.addEventListener("input",ckDraw));
document.getElementById("ckq").addEventListener("input",ckDraw);document.getElementById("ckopen").addEventListener("change",ckDraw);document.getElementById("ckreset").addEventListener("click",ckReset);ckReset();"""


DOC_FIELDS = [("q", "The question"), ("pass", "Passes when"), ("held", "Held when"), ("wait", "Waits when"),
              ("checks", "Checks run"), ("sources", "Sources and references"), ("who", "Who runs it"),
              ("settings", "Page settings (the filter tab)"), ("gaps", "Known gaps")]


def gate_docs():
    """Ryan, 2026-12-16: "For each gate, answer all of these questions to be specific about what's happening on each gate.
    add a tab to articulate those details". One card per gate, every field filled, numbers read live from the rules."""
    R = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    I, BE, WEB = R["intake"], R["intake"]["builder_evidence"], R["intake"]["web_presence"]
    GE, CW, LS = I["gate_engine"], R["call_window"], R["loan_screen"]
    cap = I["verify"]["one_funnel"]["timing_cap_months"]
    minlots = R["lot_band"]["min"]
    cov = int(LS["per_lot_loans"]["drop_at_coverage"] * 100)
    try:
        lk = json.load(open(os.path.join(ROOT, ".claude", "guardrails.json"), encoding="utf-8"))["capped"]["Elementix"]["per_day"]
        lk = "no daily cap" if lk is None else f"up to {lk} a day"
    except Exception:
        lk = "within the daily cap"
    ex = "; ".join(f"{src}: {', '.join(t)}" for src, t in (I["triage"].get("excluded_case_types") or {}).items())
    dirs = ", ".join(WEB["not_a_website"][:6])
    return [
        {"id": "entity", "name": "Entity named",
         "q": "Is a company or person named on the filing?",
         "pass": "The builder, the builder entity, the lot-deed buyer or the plat owner is a named company or person.",
         "held": "Nobody is named (blank, \"unknown\", \"likely ...\", \"owner name\"). It returns when a lot deed records the buyer.",
         "wait": "Never: the names are on the Signal Explorer row or they are not.",
         "checks": "Code only: the four name fields, read for a real name.",
         "sources": "Signal Explorer: builder, builder_entity, land_deed_buyer, plat_pdf_owner.",
         "who": "Automatic: every lead, every run.",
         "settings": "Name required (today) or Off.",
         "gaps": "A named entity can still be a developer or the wrong party; gates 3 and 7 check that."},
        {"id": "address", "name": "Address",
         "q": "Is the project's location on record?",
         "pass": "A street address. A street with no house number passes flagged \"no house number: confirm the site with the builder\". Lat/long only passes, labeled \"coordinates only\".",
         "held": "No street at all and no lat/long (\"no address on record\" counts as none). "
                 "It returns when a lead upload carries an address or coordinates (Ryan, 2026-12-17, D-058). Validation flags (address not at site, wrong county) follow with D-059.",
         "wait": "Never: the location is on the row or it is not.",
         "checks": "Code only: the address read the way the parcel lookup reads it, then the lat/long.",
         "sources": "Signal Explorer: address, lat, lon; the call list's candidates for ranked projects.",
         "who": "Automatic: every lead, every run.",
         "settings": "Location required (today) or Off.",
         "gaps": "Coordinates-only rows still pass the Loan and Parcel gates flagged \"NO ADDRESS\" until the lat/long map-area checks land; an address is not yet checked against the map."},
        {"id": "timely", "name": "Timely",
         "q": "Is the filing in or near its call window, and not already building?",
         "pass": f"The stage and date put it in call-window group 1, 2 or 4: a plat recorded inside {CW['plat_lead_days']} days, "
                 f"a plan approved inside 12 months (AD&C loan closes at approval), or a hearing / council vote inside "
                 f"{CW['scheduled_decision']['before_days']} days. An extrapolated date passes, labeled \"est.\". "
                 + (f" Also passes, as \"active on the county record\", a stalled, old or undated project with a lot purchase, home permit "
                    f"or loan on the record in the last {(GE.get('timely_activity') or {}).get('days', 365)} days (D-065)."
                    if (GE.get('timely_activity') or {}).get('fields') else
                    " Only filing dates count (plat, plan or deed); recent loans, permits or lot purchases do not (Ryan, 2026-12-17, D-065 undone)."),
         "held": f"Filed over {cap} months ago; already building (over half the lots permitted or sold); past its window; "
                 "a plan approved over 12 months ago with no plat.",
         "wait": "No stage date on record and none can be extrapolated.",
         "checks": "Code only: the stage and date on the lead data row, its permit and sale counts, the county medians for each step, "
                   "and the latest lot purchase, home permit and loan dates (the lead data row, plus site-level Elementix findings).",
         "sources": "Signal Explorer: stage, filing date, permits, sales. County medians for each step.",
         "who": "Automatic: every lead, every run. No person, no model.",
         "settings": "Hold past window + building (today's rule) · Hold past window only · Hold already building only · Off.",
         "gaps": "Undated plats get an estimated date; the rep confirms the stage on the call."},
        {"id": "builder", "name": "Builder research",
         "q": "Is the entity on the filing a real homebuilder (builds homes for sale), not a land holder, developer or nonprofit?",
         "pass": f"\"Builder confirmed\" = our builder research says homebuilder, OR at least {BE['min_signals']} independent "
                 f"signals agree: (1) our builder research = homebuilder; (2) the web check says yes (see Web lookup); (3) the "
                 f"Builders list has it as {', '.join(BE['builders_tab_types'])} with {BE['builders_tab_min_homes']}+ homes "
                 f"on record; (4) the upload's own status \"{', '.join(BE['keenan_signal'])}\", which counts only next to another signal.",
         "held": "A hard \"not\": the name matches a not-a-builder pattern (nonprofit, land bank, land partners, master-plan "
                 "developer), research says developer, or the web lookup says not a homebuilder. Also held (D-049) when the "
                 "research ran on this filing and still could not confirm it (unknown or land holder); it returns when the filing changes.",
         "wait": "No role research yet on this filing and fewer signals than needed.",
         "checks": "Builder research in Elementix: does the entity (or a sister LLC sharing its principals) sell new homes to "
                   "individuals, take construction loans, hold lots on this site? Plus the web check and the lead upload.",
         "sources": "Elementix entity deeds, mortgages and principals (links in each lead's facts); the Builders list; "
                    "the web check. Each lead keeps the result, its source and the date.",
         "who": "The daily research run (new or changed filings only); the rule then decides automatically.",
         "settings": "Builder confirmed (today's rule) · Builder named (only a missing builder name or a hard \"not\" holds) · Off (only a hard \"not\" holds).",
         "gaps": "The research method (how many home sales count, what makes a land holder) is not written in an agent file yet; "
                 "proposed fix: write it down as a checklist so every run applies the same test."},
        {"id": "web", "name": "Web lookup",
         "q": "Does the builder have its own website that shows a real, operating homebuilder?",
         "pass": "Either (a) domain evidence: HubSpot holds the company's own web domain, or a contact's email domain names the "
                 f"builder (freemail and {len(WEB['isp_domains'])} ISP domains don't count) — no one opened the site; or (b) a "
                 "recorded lookup where all three answers are yes: site_found (its own site, not a directory such as "
                 f"{dirs}), is_builder (builds homes for sale) and legit (a real, operating company), with the URL read.",
         "held": "A finished lookup answered \"no\" (no site of its own, not a homebuilder, or not legitimate) and there is no "
                 "company email. A site that is only a directory listing counts as no website.",
         "wait": f"No lookup yet and no domain evidence. Lookups re-run after {WEB['relook_days']} days.",
         "checks": "A web search \"<builder> <metro> home builder\", open the result, answer the three questions, record the URL.",
         "sources": "HubSpot company domain; contact emails on the lead upload; the web search and its log (URL, date).",
         "who": f"The daily research run and the release run (up to {WEB['daily_cap']} lookups a day); the rule then decides automatically.",
         "settings": "Own website (today's rule: a lookup that found no site holds) · Lookup run (also holds a lead whose lookup "
                     "has not run yet) · Off.",
         "gaps": "Most passes today are domain evidence, not a visited site; proposed fix: require a recorded lookup (site, "
                 "builder, legit all yes) before Ready, using domain evidence only to queue it."},
        {"id": "lots", "name": "Lot count",
         "q": f"Is it a real home project: {minlots}+ single-family lots, named, on a plan or plat?",
         "pass": f"{minlots}+ lots on record (the county record, or a count our research recorded with its source) and the filing is a home project.",
         "held": f"Under {minlots} lots; not a home filing (pool, sewer, apartments, one lot, or county case types {ex}); "
                 "no lot count in the Signal Explorer (D-050): held until the filing changes.",
         "wait": "Never: a missing count holds (D-043, D-050).",
         "checks": "Code only: the lots column, the project name patterns, the county case type.",
         "sources": "Signal Explorer; a count our research recorded, with its source.",
         "who": "Automatic: every lead, every run.",
         "settings": f"Minimum lots (today {minlots}) · Count required (today) or optional.",
         "gaps": "County portals block automated reads, so a count not in the Signal Explorer is not searched for."},
        {"id": "loan", "name": "Loan check",
         "q": "Is the project not already financed?",
         "pass": f"CLEAR: no open construction loans covering {cov}%+ of its lots. NO DATA (the check found no records to read) "
                 "passes, flagged. NO ADDRESS passes, flagged; the rep confirms the site (D-051). LOAN INTEL (lot, land, A&D, tract "
                 "or bank-line loan, no construction loan on the site) passes, flagged. UNCLEAR (a loan on or near the site, type "
                 "unreadable) passes, flagged; the rep asks about financing on the call (D-072). Neither buys a paid contact lookup.",
         "held": f"LOAN IN PLACE: open construction loans on its own lots cover {cov}%+ of them (the lender is shown).",
         "wait": "The check has not run.",
         "checks": "Four checks per loan: " + " · ".join(f"{k[2:].replace('_', ' ')}: {v}" for k, v in LS["four_checks"].items()) + ".",
         "sources": "Elementix recorded mortgages for the entity and the site (link per loan).",
         "who": "The morning screen for every project in its window, and the lead thread on demand; Projects & land rows read the "
                "same screen (fixed 2026-12-17: before, they were always \"not run\").",
         "settings": "Loan in place holds (today) · Also hold loan intel (lot, land or bank-line loans).",
         "gaps": "Elementix has no open/closed field: \"still open\" means no satisfaction on record."},
        {"id": "parcel", "name": "Parcel owner",
         "q": "Is the project truly the builder's? (the upload's filing plus the recorded parcel owner: two sources)",
         "pass": "The Elementix parcel owner is the builder by registry, by name, or shares a principal with it; or the plat on record says the owner matches.",
         "held": "The owner is another builder, or bought the land after the filing with no tie to the builder.",
         "wait": "The parcel has not been read, or the owner is not tied either way. No address: n/a (D-051).",
         "checks": "Match the site to one parcel (exact, or street + county), read the owner and its principals, compare to the builder.",
         "sources": "Elementix address match, deed and owner (deed link kept per lead); the plat owner note on record.",
         "who": "The daily research run reads the parcel; the rule then decides automatically.",
         "settings": "Owner optional (today: a flag, not a hold) · Owner confirmed (hold unless tied).",
         "gaps": "Most leads are not parcel-checked yet, so this gate is a flag today."},
        {"id": "contact", "name": "HubSpot contact",
         "q": "Can a rep reach a decision maker?",
         "pass": "A phone, a deliverable email, or a HubSpot contact on the builder's company. HubSpot is checked first.",
         "held": "Never held here. With no contact, the paid lookup runs once every other gate passes, before your approval (D-070).",
         "wait": "No contact on file: shown, and the lead can still reach Ready.",
         "checks": f"HubSpot company and contacts, the lead upload; then, once every gate passes, an Elementix officer contact lookup ({lk}).",
         "sources": "HubSpot (the record); the lead upload; Elementix contact lookup (each lookup logged, never bought twice).",
         "who": "Automatic check every run; the lookup runs before approval, once every gate passes (D-070).",
         "settings": "Contact optional (today) · Contact required.",
         "gaps": "Phones and emails live in HubSpot, never in git; a lead with only a phone goes to Needs email."}]


def render(M, built_at):
    held = sum(len(s["held"]) for s in M["steps"][:M.get("npre", 5)])
    data = json.dumps(M, ensure_ascii=False).replace("</", "<\\/").replace("�", "\\ufffd")
    e = html.escape
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lead gates</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Montserrat:wght@700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<section class="hero"><div class="wrap"><h1>Lead gates</h1>
<p>Every step a raw lead goes through on its way to a rep, and what is passing or held up at each one. Gates filter only; the GTM Strategist prioritizes once a lead is qualified.</p>
<div class="sum"><div><b>{M['leads']}</b>leads checked</div><div><b>{M['clean']}</b>pass all {M.get('npre', 5)} free gates</div><div><b>{len(M['ready'])}</b>ready for your approval</div><div><b>{len(M['after'])}</b>approved: HubSpot or Pool</div></div>
<p class="note" style="color:#fff;opacity:.85;margin-top:10px">Built {e(built_at)} from the Project Ledger as of {e(M.get('as_of') or M['date'])} · rules {e(M['rules_hash'])} · {e(M['mode'])}: {'the gate engine is the one path; what it decides is what reps get (D-048)' if M['mode'] == 'live' else 'what the engine decides; reps see no change until a gate is switched on'}.</p></div></section>
<nav class="tabs" role="tablist"><div class="wrap"><button role="tab" aria-selected="true" data-tab="gates">Gates &amp; filter</button><button role="tab" aria-selected="false" data-tab="docs">How each gate works</button></div></nav>
<div id="tab-gates">
<section class="band"><div class="wrap"><h2>What moved since the last build</h2><div class="moved" id="moved"></div></div></section>
<section class="band"><div class="wrap"><h2>The workflow</h2><p class="note"><b style="color:var(--held)">Held</b> = the data is there and the lead misses the rule. <b>Flag</b> = not measured yet (missing data); the lead still moves. Tap a step for its rule and its leads.</p><div id="steps"></div></div></section>
<section class="band"><div class="wrap"><h2>Working: ready for your approval ({len(M['ready'])})</h2><div class="list" id="ready"></div>
<h2 style="margin-top:18px">Approved: at HubSpot or in the Pool ({len(M['after'])})</h2><div class="list" id="after"></div>
<p class="note">Held at gates 1–5 today: {held} gate results.</p>
<h2 style="margin-top:18px">Held by a rep's Bad lead ({len(M.get('bad', []))})</h2>
<p class="note">A rep pressed Bad lead on the Call Sheets tab: out of the rep's list and held from every list while Ryan reviews it (GTM tab, Bad leads), or after he agreed. No date, No address and No contact come back when the data arrives.</p>
{('<div class="tw"><table><thead><tr><th>Builder</th><th>Project</th><th>Rep</th><th>Reason</th><th>Status</th></tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{e(str(c))}</td>' for c in row) + '</tr>' for row in M.get('bad', [])) + '</tbody></table></div>') if M.get('bad') else '<p class="note">None today.</p>'}</div></section>
<section class="band"><div class="wrap"><h2>Gates, left to right: what gets through</h2><p class="note">Each column is a gate, in order. A lead must pass every gate left to right to get through; the first gate it fails shows <b style="color:var(--held)">✕</b> and every column after it is <small>not needed</small>. Change the setting under a column heading to see what passes: a sandbox, nothing here changes the live rules. <b style="color:var(--pass)">✓</b> checked and passes (hover for the result) · <b style="color:var(--held)">○</b> not checked yet (source shown) · <small>n/a</small> can't be checked (no address, no builder named, or a county with no mortgage records).</p>
<div class="ck-out"><b id="ckpass">0</b><span>leads get through</span><span class="d" id="ckdelta"></span><button id="ckreset" type="button">Reset to today's rules</button></div>
<div class="ck-bar"><input type="search" id="ckq" placeholder="Filter by entity, project or metro" aria-label="Filter leads"><select id="ckopen" aria-label="Show"><option value="all">All leads</option><option value="pass">Get through</option><option value="held">Held</option></select><span class="note" id="ckn" style="margin:0"></span></div>
<div class="ck-wrap" id="ck"><table class="ck"><thead><tr><th class="lead">Entity name</th><th class="lead">Project name</th><th class="lead">Entity type</th>{''.join(f'<th class="c">{e(n)}<span class="src">{e(src)}</span></th>' for _k, n, src in CHECKS)}<th class="c">Result</th></tr>
<tr class="ctl"><th></th><th></th><th></th>
<th><select data-k="entity" aria-label="Entity named"><option value="on">Name required</option><option value="off">Off</option></select></th>
<th><select data-k="address" aria-label="Address"><option value="on">Location required</option><option value="off">Off</option></select></th>
<th><select data-k="timely" aria-label="Timely"><option value="both">Hold past window + building</option><option value="past">Hold past window</option><option value="building">Hold already building</option><option value="off">Off</option></select></th>
<th><select data-k="builder" aria-label="Builder research"><option value="confirmed">Builder confirmed</option><option value="named">Builder named</option><option value="off">Off</option></select></th>
<th><select data-k="web" aria-label="Web lookup"><option value="site" title="Holds a lead whose lookup found no site of its own">Own website</option><option value="checked">Lookup run</option><option value="off">Off</option></select></th>
<th><label>Min <input type="number" min="1" max="500" step="1" data-k="minlots" aria-label="Minimum lots"></label><select data-k="lotsreq" aria-label="Lot count required"><option value="yes">Count required</option><option value="no">Count optional</option></select></th>
<th><select data-k="loan" aria-label="Loan check"><option value="inplace">Loan in place holds</option><option value="intel">+ loan intel holds</option></select></th>
<th><select data-k="parcel" aria-label="Parcel owner"><option value="off">Owner optional</option><option value="confirmed">Owner confirmed</option></select></th>
<th><select data-k="contact" aria-label="HubSpot contact"><option value="off">Contact optional</option><option value="required">Contact required</option></select></th><th></th></tr>
<tr class="ctl"><th></th><th></th><th></th>{''.join('<th class="heldn"></th>' for _ in CHECKS)}<th></th></tr></thead><tbody id="ckrows"></tbody></table></div></div></section>
</div>
<div id="tab-docs" hidden><section class="band"><div class="wrap"><h2>How each gate works</h2><p class="note">Gates run left to right; a lead must pass each one. Numbers below are read from the live rules each build.</p>
{''.join(f'<details class="gd"{" open" if n == 0 else ""}><summary>{n+1}. {e(g["name"])} <span class="gq">{e(g["q"])}</span></summary><dl>' + ''.join(f'<dt>{e(lab)}</dt><dd>{e(g[k])}</dd>' for k, lab in DOC_FIELDS) + '</dl></details>' for n, g in enumerate(gate_docs()))}
</div></section></div>
<script>document.querySelectorAll('.tabs [data-tab]').forEach(b=>b.addEventListener('click',()=>{{document.querySelectorAll('.tabs [data-tab]').forEach(x=>x.setAttribute('aria-selected',x===b));document.getElementById('tab-gates').hidden=b.dataset.tab!=='gates';document.getElementById('tab-docs').hidden=b.dataset.tab!=='docs';}}));</script>
<script>{JS.replace('__DATA__', data).replace('__CHECKS_N__', json.dumps([n.lower() for _k, n, _s in CHECKS])).replace('__SRC__', json.dumps([src for _k, _n, src in CHECKS]))}</script></body></html>"""


def build(date, rebuild=False, fmt=False):
    """fmt (Format publish, D-077; Ryan, 2026-12-18): rebuild the page with the new code on the same data,
    as the last full build made it: its own built_at and the state it compared against (gates-page-state.json
    "compared_to"), and the state file is not rewritten. A state with no "compared_to" (built before 2026-12-18) cannot be
    reproduced: SystemExit, so the Format publish says "needs a full refresh"."""
    if rebuild and fmt:
        raise SystemExit("gates_page: --format never re-runs the gates (--rebuild moves the ledger)")
    if rebuild:
        for args in (["verify_queue.py", "--date", date, "--verdicts"], ["leads.py", "--date", date], ["gates.py", "--date", date],
                     ["funnel.py", "--sync", "--date", date]):   # D-067: the page reads the gate results back from the ledger
            subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", args[0])] + args[1:], check=True, stdout=subprocess.DEVNULL)
    d = os.path.join(ROOT, "runs", date)
    G = json.load(open(os.path.join(d, "gates.json"), encoding="utf-8"))
    import ledger_view as LV   # D-067: every count and step on the page is the Project Ledger's (the newest qualified event)
    G["rows"] = LV.rows(date, G.get("rows", []))
    G["as_of"], G["rules_hash"] = LV.stamp(date)
    L = {x["id"]: x for x in json.load(open(os.path.join(d, "leads.json"), encoding="utf-8"))["leads"]}
    sp = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", "gates-page-state.json")) if p.split(os.sep)[-2] <= date)
    if fmt:
        st_p = os.path.join(d, "gates-page-state.json")
        st = json.load(open(st_p, encoding="utf-8")) if os.path.exists(st_p) else {}
        if "compared_to" not in st or not st.get("built_at"):
            raise SystemExit(f"gates_page --format: {os.path.relpath(st_p, ROOT)} has no compared_to/built_at "
                             "(built before the Format publish existed): needs a full refresh")
        prev, now = st["compared_to"], st["built_at"]
    else:
        prev = json.load(open(sp[-1], encoding="utf-8")) if sp else None
        import datetime as dt
        try:
            from zoneinfo import ZoneInfo
            now = dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M ET")
        except Exception:
            now = dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    M, cur = model(G, L, prev)
    out = os.path.join(d, "lead-gates.html")
    import facts as F   # Ryan, 2026-12-25 ("A"): no page names a person as the data source; stored text is reworded on the page's copy
    open(out, "w", encoding="utf-8").write(F.plain_words(render(F.plain_tree(M), now)))
    if not fmt:   # the state keeps what it compared against, so a Format publish can rebuild this exact page
        was = {k: prev[k] for k in ("gates", "built_at") if k in prev} if prev else None
        json.dump({**cur, "built_at": now, "compared_to": was}, open(os.path.join(d, "gates-page-state.json"), "w", encoding="utf-8"), indent=0)
    LV.record(date, "Lead gates page", shown(M, cur))
    return out, M


def shown(M, cur):
    """The page's own counts, from what it displays (check_run views_agree compares them with the ledger's)."""
    by = {k: {r: v[r] for r in ("held", "flag", "pass") if v[r]} for k, v in cur["gates"].items()}
    return {"projects": M["leads"], "passed": M["clean"], "ready": len(M["ready"]), "after": len(M["after"]), "by_gate": by,
            "rules_hash": M["rules_hash"], "as_of": M.get("as_of", "")}


def self_test():
    ORDER_FIRST = rules()[0]["steps"][0]["id"]
    G = {"date": "2026-12-15", "rules_hash": "x", "rows": [
        {"id": "a", "builder": "A Homes", "project": "P", "step": "your approval",
         "gates": {k: {"result": "pass", "why": ""} for k in NAME}},
        {"id": "b", "builder": "B LLC", "project": "Q", "step": "held: homebuilder",
         "gates": {**{k: {"result": "pass", "why": ""} for k in NAME}, "homebuilder": {"result": "held", "why": "web: no site"}}}]}
    M, cur = model(G, {}, None)
    assert M["clean"] == 1 and [s["id"] for s in M["steps"]][0] == ORDER_FIRST and len(M["ready"]) == 1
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
    assert [c[0] for c in a] == ["run", "run", "run", "run", "not", "run", "not", "run", "run"], a
    # the page re-runs the gates left to right from per-column reason codes (Ryan, 2026-12-16: "every gate must be passed")
    assert len(next(z for z in C["rows"] if z[0] == "B LLC")[5]) == len(CHECKS)
    assert _code("homebuilder", {"result": "held", "why": "builder not confirmed (research done)"}) == "unconf"
    assert _code("homebuilder", {"result": "held", "why": "web: web lookup: no website found"}) == "nosite"
    assert _code("project", {"result": "held", "why": "lot count not on record (Signal Explorer)"}) == "nolots"
    assert next(z for z in C["rows"] if z[0] == "A Homes")[6] == 12
    assert 'id="ckrows"' in h and "Entity name" in h and 'data-k="minlots"' in h
    D = gate_docs()
    assert [d["id"] for d in D] == ["entity", "address", "timely", "builder", "web", "lots", "loan", "parcel", "contact"]
    assert all(d.get(k) for d in D for k, _ in DOC_FIELDS), "every gate answers every question"
    assert str(json.load(open(os.path.join(ROOT, "rules", "prioritization.json")))["intake"]["builder_evidence"]["min_signals"]) in D[3]["pass"]
    assert "How each gate works" in render(M2, "now")
    print("gates_page self-test: 9 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--format", action="store_true", help="Format publish: same data and stamps as the last full build")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    out, M = build(a.date, a.rebuild, a.format)
    print(f"{os.path.relpath(out, ROOT)}: {M['leads']} leads, {M['clean']} pass all {M.get('npre', 5)} free gates, {len(M['ready'])} ready for approval; "
          f"{len(M['moved'])} gate(s) moved. Published to {URL} by the run that publishes the apps (scripts/lead_pages.py)")


if __name__ == "__main__":
    main()
