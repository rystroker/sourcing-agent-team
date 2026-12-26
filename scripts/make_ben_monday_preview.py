#!/usr/bin/env python3 -I
"""Ben Conte's Monday 2026-11-30 preview (static, no database, no HubSpot). Stdlib only.
Reads research/warm/warm-ranked.csv and the no-relationship-weight dry-run call-list.csv (current weights); head/CSS from the rep dashboard template.
Writes runs/2026-11-28/rep-dashboard/ben-monday-preview.html and ben-monday-plan.csv."""
import csv, html, os, re, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, "runs/2026-11-28/rep-dashboard")
e = html.escape
W = list(csv.DictReader(open(os.path.join(R, "research/warm/warm-ranked.csv"), encoding="utf-8")))
# Current weights (relationship 0, Ryan 2026-11-28): the no-relationship-weight dry run's call list
CA = list(csv.DictReader(open(os.path.join(R, "runs/2026-11-28/dryruns/no-relationship-weight/call-list.csv"), encoding="utf-8")))
C = sorted([r for r in CA if r["section"] in ("ranked", "next up")], key=lambda r: -float(r["priority_score"]))  # stable: ties keep file order
lead = {}
for r in CA: lead.setdefault(r["builder"], r)  # builder's lead row
wn = {r["builder"].lower() for r in W}; wid = {r["hubspot_company_id"] for r in W if r["hubspot_company_id"]}
iswarm = lambda r: r["builder"].lower() in wn or (r["hubspot_company_id"] and r["hubspot_company_id"] in wid)

# 1. Warm for Ben
warm = [r for r in W if r["previous_owner"] == "Ben Conte" and int(r["strict_projects_n"] or 0) > 0]
def cur(r): return lead[r["builder"]]["priority_score"]
warm.sort(key=lambda r: -float(cur(r)))
def split(s): return [x.strip() for x in s.split(" || ") if x.strip()] if s else []
def fmt_proj(p):
    f = [x.strip() for x in p.split("|")]
    return f"{f[0]}: {f[1]}, {re.sub(r'^filed ','filed ',f[3])}, {f[4]}" if len(f) >= 5 else p
def last_warm(r):
    d = r["last_reply_or_meeting"]
    return f"{d} (reply or meeting; HubSpot does not say which)" if d else "not on record"

# 2. Rough for Ben
elig = []
for r in C:
    if iswarm(r): continue
    if r["HubSpot stage"] in ("Disqualified", "Recycle") or r["HubSpot stage"][:1] in "456": continue
    elig.append(r)
ben_owned = [r for r in elig if r["owner"] == "Ben Conte"]
unowned = [r for r in elig if r["owner"] == ""]
alt = [r for i, r in enumerate(unowned) if (i + 1) % 2 == 1]  # Ben takes odd positions
rough = (ben_owned + alt)[:15]
order = {id(r): i for i, r in enumerate(C)}
rough.sort(key=lambda r: order[id(r)])
route = {id(r): ("owned by Ben in HubSpot" if r["owner"] == "Ben Conte" else f"unowned, position {unowned.index(r)+1} (Ben takes odd)") for r in rough}
def lastt(r):
    m = re.match(r"last touch (\d{4}-\d{2}-\d{2})", r["next-touch date"])
    return f"{m.group(1)} (kind not on record)" if m else "not on record"
def diamond(r):
    p = [f"{r['type']} {r['entered_stage_on']} ({r['days since filed']}d), {r['lots']} lots, {r['stage'].lower()}"]
    if r["qualifying_plats_n"] and int(r["qualifying_plats_n"]) > 1: p.append(f"{r['qualifying_plats_n']} qualifying projects")
    p.append("not in HubSpot yet" if r["HubSpot stage"] == "not in HubSpot" else f"HubSpot: {r['HubSpot stage']}" + (", owned by Ben" if r["owner"] == "Ben Conte" else ", no owner"))
    if r["flag"]: p.append(r["flag"].split(": ask")[0].split(";")[0][:110])
    return "; ".join(p) + f" (sources: lead data 2026-11-27, {r['HubSpot stage'] != 'not in HubSpot' and 'HubSpot 2026-11-28' or 'no HubSpot record'})"

rows = []
for r in warm:
    rows.append(dict(bucket="Warm", builder=r["builder"], project=r["lead_project"], type=r["lead_type"], filed=r["lead_filing_date"], days=r["lead_days_since_filed"], lots=r["lead_lots"],
        market=r["lead_metro_county"], why=r["why_worth_a_call"].replace(" (sources: Keenan's sheet 2026-11-27, HubSpot 2026-11-28)", "").replace(" (sources: lead data 2026-11-27, HubSpot 2026-11-28)", "") + (" ; open deal in HubSpot" if r["open_deal_flag"] else ""),
        last=last_warm(r), step="Day 1: call", company_id=r["hubspot_company_id"], owner="Ben Conte", score=cur(r), route="previous owner Ben Conte, strict project",
        deal="open deal" if r["open_deal_flag"] else "", others=[fmt_proj(p) for p in split(r["other_projects"]) if "not a Call List fit" not in p],
        nfit=sum("not a Call List fit" in p for p in split(r["other_projects"])), lc=r["lifecycle"], lastd=r["last_reply_or_meeting"], strict=r["strict_projects_n"]))
for r in rough:
    rows.append(dict(bucket="Rough", builder=r["builder"], project=r["project"], type=r["type"], filed=r["entered_stage_on"], days=r["days since filed"], lots=r["lots"],
        market=r["market"], why=diamond(r), last=lastt(r), step="Day 1: call", company_id=r["hubspot_company_id"], owner=r["owner"] or "no owner", score=r["priority_score"],
        route=route[id(r)], deal="", others=[], nfit=0, lc=r["HubSpot stage"], lastd="", strict=r["qualifying_plats_n"]))
for i, x in enumerate(rows, 1): x["n"] = i
with open(os.path.join(D, "ben-monday-plan.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["order", "bucket", "builder", "project", "type", "filed", "days_since_filed", "lots", "market", "why_call_today", "last_contact", "loop_step", "hubspot_company_id", "current_owner", "priority_score", "routing"])
    for x in rows: w.writerow([x["n"], x["bucket"], x["builder"], x["project"], x["type"], x["filed"], x["days"], x["lots"], x["market"], x["why"], x["last"], x["step"], x["company_id"], x["owner"], x["score"], x["route"]])

tpl = open(os.path.join(D, "template.html"), encoding="utf-8").read()
head = tpl[:tpl.index("</style>") + 8]
head = re.sub(r"<title>.*?</title>", "<title>Ben: Monday preview</title>", head, flags=re.S)
extra = """<style>
.line{display:grid;gap:3px;border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-width:0}
.line .top{display:flex;gap:8px;align-items:baseline;justify-content:space-between}
.line .top b{overflow-wrap:anywhere}.num{font-weight:700;color:var(--brandtext);margin-right:6px}
.line dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:4px 0 0;font-size:14px}
.line dt{color:var(--muted)}.line dd{margin:0;min-width:0;overflow-wrap:anywhere}
.grid2{display:grid;gap:8px}@media (min-width:700px){.grid2{grid-template-columns:1fr 1fr}}
.foot{font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:10px}
.later{font-size:14px;color:var(--muted)}
h3.sec{margin:10px 0 0;font-size:18px}
details.o summary{cursor:pointer;font-size:14px;color:var(--brandtext);font-weight:600}
details.o ul{margin:4px 0 0;padding-left:18px;font-size:14px;color:var(--muted)}
</style>"""
def line(x, show_n=True, mode="plan"):
    pill = '<span class="pill warm">Warm</span>' if x["bucket"] == "Warm" else '<span class="pill">Rough</span>'
    dl = [("Project", f"{e(x['project'])} ({e(x['type'])}, filed {e(x['filed'])}, {e(x['days'])}d ago, {e(x['lots'])} lots, {e(x['market'])})"),
          ("Why call today", e(x["why"])), ("Last contact", e(x["last"])), ("Loop step", e(x["step"]))]
    if mode == "warm":
        dl = [("Last reply or meeting", e(x["last"])), ("Open deal", "yes, in HubSpot" if x["deal"] else "none on record"), ("Lead project", dl[0][1]), ("Why call", e(x["why"]))]
        o = x["others"]
        if o or x["nfit"]:
            li = "".join(f"<li>{e(p)}</li>" for p in o)
            if x["nfit"]: li += f"<li>+{x['nfit']} more not a Call List fit</li>"
            dl.append(("Other projects", f'<details class="o"><summary>{len(o)} fit, {x["nfit"]} not a fit</summary><ul>{li}</ul></details>'))
        else: dl.append(("Other projects", "none on record"))
    elif mode == "rough":
        dl = [("Project", dl[0][1]), ("Why it's a diamond", e(x["why"])), ("Last contact", e(x["last"])), ("Routing", e(x["route"]))]
    n = f'<span class="num">{x["n"]}</span>' if show_n else ""
    return f'<li class="line"><div class="top"><b>{n}{e(x["builder"])}</b>{pill}</div><dl>' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in dl) + "</dl></li>"
wr = [x for x in rows if x["bucket"] == "Warm"]; rr = [x for x in rows if x["bucket"] == "Rough"]
plan = "".join(line(x) for x in rows)
body = f"""
<div class="wrap">
  <div class="draft" id="banner">Preview for Ryan: not allocated yet. Ben does not see this. Real data from 2026-11-28; nothing is saved or sent.</div>
  <header><div class="eyebrow">Sourcing · Ben Conte · Monday 2026-11-30</div><h1>Ben's Monday</h1><p>Call the Warm relationships with a project first, then your Rough.</p></header>
  <div class="tabs" role="tablist" aria-label="Sections">
    <button class="tab" role="tab" id="t1" aria-controls="p1" aria-selected="true">Monday plan</button>
    <button class="tab" role="tab" id="t2" aria-controls="p2" aria-selected="false" tabindex="-1">Warm</button>
    <button class="tab" role="tab" id="t3" aria-controls="p3" aria-selected="false" tabindex="-1">The Rough</button>
  </div>
  <section class="panel" id="p1" role="tabpanel" aria-labelledby="t1" tabindex="0">
    <h2>Monday plan</h2>
    <div class="big"><p><b>{len(rows)} calls planned</b>: {len(wr)} Warm, then {len(rr)} in the Rough.</p><p class="muted">Done = every call logged with a disposition.</p></div>
    <ol class="list" style="list-style:none;padding:0;margin:0">{plan}</ol>
  </section>
  <section class="panel" id="p2" role="tabpanel" aria-labelledby="t2" tabindex="0" hidden>
    <h2>Warm: relationships with a project now</h2>
    <p class="muted">{len(wr)} builders Ben owned before, each with a qualifying project on record. Ranked by urgency: filing recency, stage, financing, lots.</p>
    <ul class="list grid2" style="list-style:none;padding:0;margin:0">{"".join(line(x, mode="warm") for x in wr)}</ul>
  </section>
  <section class="panel" id="p3" role="tabpanel" aria-labelledby="t3" tabindex="0" hidden>
    <h2>The Rough: {len(rr)} new builders</h2>
    <p class="muted">Find your diamonds. Highest-ranked builders that are not warm.</p>
    <ul class="list grid2" style="list-style:none;padding:0;margin:0">{"".join(line(x, mode="rough") for x in rr)}</ul>
  </section>
  <p class="later">Deals, your Corral relationships and your numbers come later.</p>
  <p class="foot">Proposed routing; Ryan approves the allocation.</p>
</div>
<script>
const tabs=[...document.querySelectorAll('.tab')];
function show(i){{tabs.forEach((t,j)=>{{t.setAttribute('aria-selected',i===j);t.tabIndex=i===j?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=i!==j}})}}
tabs.forEach((t,i)=>{{t.addEventListener('click',()=>show(i));t.addEventListener('keydown',ev=>{{let k=ev.key==='ArrowRight'?1:ev.key==='ArrowLeft'?-1:0;if(k){{const n=(i+k+tabs.length)%tabs.length;show(n);tabs[n].focus()}}}})}});
</script>
"""
open(os.path.join(D, "ben-monday-preview.html"), "w", encoding="utf-8").write(head + extra + body)
print(len(wr), len(rr), len(rows)); print([x["builder"] for x in rr]); print([x["route"] for x in rr])
