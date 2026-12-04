#!/usr/bin/env python3 -I
"""The Scoreboard tab of the Sourcing app (Ryan, 2026-12-04: "two separate tabs"; plan
/root/.claude/plans/iterative-whistling-wilkinson.md). Daily, per rep: how is each rep doing against target.

    python3 -I scripts/scoreboard_page.py --date 2026-12-04

Reads only what the morning run already wrote in runs/<date>/: scoreboard-data.json (HubSpot, with query ids),
scoreboard-engagement.json, time-split.json, rough-state.json, rough-loop-touches.csv, builder-history.csv.
Writes runs/<date>/launch/scoreboard.html. Every number is from HubSpot (ground rule 7); a missing value reads
"not on record", an unapproved target "not approved". Stdlib only, no connector call.
"""
import argparse, csv, datetime as dt, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough_kpi as RK   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONNECTED = {"Connected", "Verified Contact", "Left live message"}
REPS = [("ben", "Ben Conte", "Ben"), ("mike", "Michael Lipman", "Mike")]   # HubSpot name; shown as "Mike" (see SHOW)
SHOW = {"Michael Lipman": "Mike Lipman"}


def jl(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def build(date):
    run = os.path.join(ROOT, "runs", date)
    sb = jl(os.path.join(run, "scoreboard-data.json")) or {}
    eng = jl(os.path.join(run, "scoreboard-engagement.json")) or {}
    ts = jl(os.path.join(run, "time-split.json")) or {}
    st = jl(os.path.join(run, "rough-state.json")) or {}
    loop = rd(os.path.join(run, "rough-loop-touches.csv"))
    hist = rd(os.path.join(run, "builder-history.csv"))
    today = dt.date.fromisoformat(date)
    wk = (today - dt.timedelta(days=today.weekday())).isoformat()
    hd = sb.get("headline", {})

    def plain(t):
        """UX Lead, 2026-12-04: no query codes or file names in front of a manager."""
        t = re.sub(r"Callbacks cannot be measured:[^.;]*[.;]?", "Callbacks are not tracked yet: HubSpot has no callback date field.", t or "")
        t = re.sub(r"[^.;]*callbacks not on record \(CB1[^)]*\)[^.;]*", "Callbacks are not tracked yet: HubSpot has no callback date field", t)
        t = re.sub(r"\s*\((?:[^()]*\.(?:csv|json|md)[^()]*|[A-Z]{1,3}\d[\w, -]*)\)", "", t)
        t = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%b %-d"), t)
        t = re.sub(r"\bMichael Lipman\b", "Mike Lipman", t)
        t = re.sub(r"\bMichael\b", "Mike", t)   # one name across the app (UX Lead, 2026-12-04)
        return re.sub(r"\s{2,}", " ", t).strip()
    out = {"date": date, "generated_at": sb.get("generated_at", ""), "periods": sb.get("periods", {}),
           "targets": sb.get("targets", {}), "blocked": plain((sb.get("notes") or {}).get("blocked", "")),
           "flags": list(dict.fromkeys(plain(f) for f in (sb.get("notes") or {}).get("flags", []))), "gaps": list(dict.fromkeys(plain(g) for g in sb.get("gaps", []))),
           "check": (sb.get("notes") or {}).get("check", ""), "query_refs": sb.get("query_refs", {}),
           "headline": {k: hd.get(k) for k in ("capital_review_this_month", "capital_review_last_month", "capital_review_by_month",
                                               "deals_loi_this_month", "deals_loi_last_month", "deals_loi_by_rep_this_month",
                                               "deals_this_month", "deals_loi_this_month_rows", "submissions_this_month",
                                               "submissions_last_month", "submissions_by_month")},
           "split": sb.get("split_test", {}), "reps": {}}
    # Capital Review pull-through, company-wide: Capital Review entries / New Submission entries, last 6 full months
    cr, sub = hd.get("capital_review_by_month") or {}, hd.get("submissions_by_month") or {}
    full = sorted(m for m in cr if m < date[:7])[-6:]
    n_cr, n_sub = sum(cr.get(m) or 0 for m in full), sum(sub.get(m) or 0 for m in full)
    out["pull_through"] = {"months": full, "capital_review": n_cr, "submissions": n_sub,
                           "pct": round(100 * n_cr / n_sub) if n_sub else None}
    months = eng.get("months") or []
    members = {}
    for tag, rep in (st.get("reps") or {}).items():
        for s in rep.get("slots", []):
            if s.get("status") == "filled":
                members[s["builder"]] = tag
    for tag, name, short in REPS:
        r = (sb.get("reps") or {}).get(tag, {})
        ne, em = (eng.get("newly_engaged") or {}).get(name) or [], (eng.get("unique_builders_emailed") or {}).get(name) or []
        rate = []
        for i, m in enumerate(months):
            if m >= date[:7]:
                continue
            a, b = (ne[i] if i < len(ne) else None), (em[i] if i < len(em) else None)
            rate.append({"month": m, "engaged": a, "emailed": b, "pct": round(100 * a / b) if a is not None and b else None})
        rows = [x for x in loop if x["rep"].split()[-1] == name.split()[-1]]   # "Mike Lipman" / "Michael Lipman"
        rough_names = [b for b, t in members.items() if t == tag]
        # one home with the Call Sheets (scripts/rough_kpi.py; Ryan, 2026-12-04): Rough builders engaged this Mon-Sun week
        engaged = [x["builder"] for x in RK.engaged_this_week(st, tag, today)]
        slots = (st.get("reps") or {}).get(tag, {}).get("slots", [])
        entered = {sl["builder"]: (sl.get("entered") or wk) for sl in slots if sl.get("status") == "filled"}
        # touches and Day-1 calls from the HubSpot history pull (builder-history.csv); the loop file missed some
        # (2026-12-04: JR Homes' 12-02 email and connected call were in the history but not in rough-loop-touches.csv)
        hs = {b: [h for h in hist if h["builder"] == b and h["date"] >= min(d, wk) and h["direction"] == "out" and h["kind"] in ("call", "email")]
              for b, d in entered.items()}
        # union with the loop file (HubSpot ARM pulls): a touch either source shows counts
        tkey = next((k for k in (rows[0].keys() if rows else []) if k.startswith("touches_logged_since")), "")
        skey = next((k for k in (rows[0].keys() if rows else []) if k.startswith("steps_due_by")), "")
        loop_touched = {x["builder"] for x in rows if (x.get(tkey) or "none logged") != "none logged"}
        loop_called = {x["builder"] for x in rows if re.search(r"Day 1 call due [^|]*: logged", x.get(skey) or "")}
        called = {b for b, hh in hs.items() if any(h["kind"] == "call" for h in hh)} | (loop_called & set(entered))
        # late from the Rough's own loop status, the same numbers the Call Sheets show (UX Lead, 2026-12-04)
        late = sorted(({"builder": sl["builder"], "project": sl.get("project", ""), "days": ls["days_late"], "arm": sl.get("arm", ""),
                        "next": ls["next_label"]}
                       for sl in slots if sl.get("status") == "filled" for ls in [RK.loop_status(sl, today)] if ls["days_late"] >= 2),
                      key=lambda y: (-y["days"], y["builder"]))
        cad = r.get("cadence_rows") or []
        order = {"touches short": 0, "calls short": 1}
        tsr = ((ts.get("reps") or {}).get(tag) or {})
        out["reps"][tag] = {
            "name": SHOW.get(name, name), "short": short, "periods": r.get("periods", {}), "last_working_day": r.get("last_working_day", {}),
            "last_call_logged": r.get("last_call_logged") or "not on record", "cadence": r.get("cadence_summary", {}),
            "cadence_rows": sorted(cad, key=lambda c: (order.get(c.get("status"), 2), c.get("calls", 0), c.get("touches", 0),
                                                       c.get("last_touch", "")))[:8],
            "engagement": rate[-6:], "time_split": tsr,
            "rough": {"slots": len(entered), "cap": 15,
                      "touched": sum(1 for b in entered if hs.get(b) or b in loop_touched), "day1": len(called & set(entered)),
                      "late": late, "engaged": engaged}}
    # goal-comparable engagement rate (scripts/engagement_rate.py; Ryan, 2026-12-04)
    import glob as _g
    ers = sorted(p_ for p_ in _g.glob(os.path.join(ROOT, "runs", "*", "engagement-rate.json")) if p_.split(os.sep)[-2] <= date)
    er = jl(ers[-1]) if ers else None
    out["eng_rate"] = None if not er else {"date": er["date"], "since": er["since"], "goals": er["goals_pct"], "baseline": er["baseline"],
                                           "team": er["team"], "reps": {t: {k: v for k, v in r.items()} for t, r in er["reps"].items()}}
    out["time_split_window"] = ts.get("window")
    out["time_split_target"] = ts.get("target")
    # The late count in "Needs attention" comes from the same Rough state as the Call Sheets, not the 6 am notes
    lates = {t: out["reps"][t]["rough"]["late"] for t, _n, _s in REPS}
    keep = lambda t_: not re.search(r"business days late|Day-1 call", t_ or "")
    out["blocked"] = " ".join(x for x in re.split(r"(?<=\.)\s+", out["blocked"] or "") if keep(x)).strip()
    n_late = sum(len(v) for v in lates.values())
    if n_late:
        out["blocked"] = (f"{n_late} Rough builder{'s are' if n_late != 1 else ' is'} 2 or more business days late on a loop step "
                          f"(Ben {len(lates['ben'])}, Mike {len(lates['mike'])}). " + out["blocked"]).strip()
    out["flags"] = [f for f in out["flags"] if not f.startswith("Loop late")] + [
        f"Loop late (2+ business days): {('Ben Conte' if t == 'ben' else 'Mike Lipman')}: {x['builder']}, {x['next']}, {x['days']} business days late"
        for t in ("ben", "mike") for x in lates[t]]
    # The KPI (Ryan, 2026-12-04): "If a builder starts in the rough, and then is engaged in a given week, that weekly
    # count is what we're going to highlight". This week and last week, per rep, from scripts/rough_kpi.py.
    prev_run = sorted(p_ for p_ in __import__("glob").glob(os.path.join(ROOT, "runs", "*", "rough-state.json"))
                      if p_.split(os.sep)[-2] <= date)
    out["kpi"] = {"week": [d_.isoformat() for d_ in RK.week_of(today)],
                  "last_week": [d_.isoformat() for d_ in RK.week_of(today - dt.timedelta(days=7))],
                  "reps": {tag: {"this": RK.engaged_this_week(st, tag, today),
                                 "last": RK.engaged_this_week(st, tag, today - dt.timedelta(days=7))} for tag, _n, _s in REPS}}
    return out


PAGE = r"""<title>Scoreboard</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600&display=swap">
<style>
:root{--bg:#F3F4F6;--panel:#ffffff;--fg:#111317;--muted:#4A5163;--line:#D0D3DC;--accent:#0073E6;--accent-soft:#E5F2FF;--warm:#FA803D;--warm-soft:#FFF1E8;--bad:#C2410C;--ok:#0F7B4F;--hl-bg:#FFF6CC;
--f-body:Inter,system-ui,-apple-system,Segoe UI,sans-serif;--f-head:"Space Grotesk",Inter,system-ui,sans-serif}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--fg);font:14px/1.5 var(--f-body);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 40px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:2px;gap:2px}
.seg button{font:600 13px var(--f-body);color:var(--muted);background:none;border:0;border-radius:6px;padding:6px 12px;cursor:pointer;min-height:32px}
.seg button[aria-pressed=true]{background:var(--panel);color:var(--fg);box-shadow:0 0 0 1px var(--line),0 1px 2px rgba(17,19,23,.08)}
.seg button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.flag{display:flex;gap:10px;align-items:flex-start;background:var(--warm-soft);border:1px solid #F5C9A8;border-radius:8px;padding:10px 14px;margin:0 0 14px}
.flag b{color:var(--bad)}.flag details{margin-top:4px;color:var(--muted)}.flag summary{cursor:pointer;color:var(--fg);font-weight:600}
.flag ul{margin:6px 0 0;padding-left:18px}
.sec{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 14px}
.sec>h2{font:600 17px/1.25 var(--f-head);margin:0 0 2px}.sec>.note{color:var(--muted);font-size:13px;margin:0 0 12px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.kpi{border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.kpi .l{font-size:13px;color:var(--muted);font-weight:600}
.kpi .v{font:600 32px/1.1 var(--f-head);margin:4px 0 2px;font-variant-numeric:tabular-nums}
.kpi .s{font-size:12.5px;color:var(--muted)}
.meter{height:8px;background:var(--bg);border-radius:4px;overflow:hidden;margin-top:8px;position:relative}.meter div{height:100%;background:var(--accent)}
.up{color:var(--ok)}.dn{color:var(--bad)}
.cols{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:18px;margin-top:14px}
@media(max-width:860px){.cols{grid-template-columns:minmax(0,1fr)}}
.bars{display:flex;align-items:flex-end;gap:6px;height:130px;padding-top:16px;border-bottom:1px solid var(--line)}
.bars .b{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:3px}
.bars .b i{display:block;width:100%;max-width:34px;background:#B3D3F5;border-radius:3px 3px 0 0}.bars .b.cur i{background:var(--accent)}
.bars .b span{font-size:11px;font-variant-numeric:tabular-nums;color:var(--muted)}
.blab{display:flex;gap:6px}.blab span{flex:1;text-align:center;font-size:11px;color:var(--muted)}
.deal{display:flex;flex-wrap:wrap;gap:4px 10px;padding:8px 0;border-top:1px solid var(--line);font-size:13.5px}
.chip{font:600 11.5px var(--f-body);border-radius:4px;padding:1px 7px;background:var(--bg);border:1px solid var(--line)}
.chip.hold{background:var(--warm-soft);border-color:#F5C9A8;color:var(--bad)}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{font:600 12px var(--f-body);color:var(--muted);text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.rate{display:grid;grid-template-columns:70px minmax(0,1fr) 120px;gap:10px;align-items:center;padding:4px 0;font-size:13px}
.rate .t{position:relative;height:14px;background:var(--bg);border-radius:3px}
.rate .t i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:3px}
.rate .t .g1,.rate .t .g2{position:absolute;top:-3px;bottom:-3px;width:2px}
.rate .t .g1{background:var(--warm)}.rate .t .g2{background:var(--ok)}
.rate .x{text-align:right;font-variant-numeric:tabular-nums;color:var(--muted)}
.erow{display:grid;grid-template-columns:minmax(0,16em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;padding:6px 0}
.erow .en small{display:block;color:var(--muted);font-size:12px}
.erow .et{position:relative;height:22px;background:var(--bg);border-radius:4px}
.erow .et i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:4px}
.erow .et .g1,.erow .et .g2{position:absolute;top:-4px;bottom:-4px;width:3px;border-radius:1px}
.erow .et .g1{background:var(--warm)}.erow .et .g2{background:var(--ok)}
.erow .ev{font:600 20px var(--f-head);text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:600px){.erow{grid-template-columns:minmax(0,1fr) 4em}.erow .et{grid-column:1/-1}}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--muted);margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.repgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.repcard h3{font:600 15px var(--f-head);margin:0 0 8px}
.stat{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-bottom:10px}
.stat div{background:var(--bg);border-radius:6px;padding:6px 8px}.stat b{display:block;font:600 20px var(--f-head);font-variant-numeric:tabular-nums}.stat span{font-size:11.5px;color:var(--muted)}
@media(max-width:600px){.stat{grid-template-columns:repeat(3,minmax(0,1fr))}}
.late{font-size:13px}.late li{margin:2px 0}.late{margin:0;padding-left:18px}
.banner{background:var(--hl-bg);border-radius:6px;padding:8px 12px;font-size:13px;margin-top:10px}
details.src summary{cursor:pointer;font-weight:600}details.src{font-size:13px;color:var(--muted)}details.src li{margin:3px 0}
.empty{color:var(--muted);font-style:italic}
</style>
<header class="mhead"><div class="mh-l"><h1>Scoreboard</h1><p class="mh-sub" id="sub"></p></div>
<div class="mh-r"><div class="seg" id="repsw" role="group" aria-label="Rep"></div><div class="seg" id="persw" role="group" aria-label="Period"></div></div></header>
<div id="flag"></div>
<section class="sec" id="s-kpi"></section>
<section class="sec" id="s-out"></section>
<section class="sec" id="s-eng"></section>
<section class="sec" id="s-rough"></section>
<section class="sec" id="s-cad"></section>
<section class="sec" id="s-act"></section>
<section class="sec" id="s-split"></section>
<section class="sec" id="s-src"></section>
<script>
{
const D=__DATA__;
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const NR="not on record";const v=x=>x==null?`<span class="empty">${NR}</span>`:e(x);
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mon=m=>MO[+m.slice(5,7)-1]+(m.slice(5,7)==="01"?" '"+m.slice(2,4):"");
const dshort=d=>/^\d{4}-\d{2}-\d{2}/.test(d||"")?MO[+d.slice(5,7)-1]+" "+(+d.slice(8,10)):(d||"");
const nx=t=>String(t||"").replace(/\((\d+) more touch\(es\), (\d+) call\(s\)\)/,(m,a,b)=>`: ${a} more touch${a==="1"?"":"es"}, ${b} more call${b==="1"?"":"s"}`).replace(/\((\d+) more call\(s\)\)/,(m,a)=>`: ${a} more call${a==="1"?"":"s"}`).replace(/^now/,"Now").replace(/^call now/,"Call now");
const iso=t=>String(t||"").replace(/\b(\d{4})-(\d{2})-(\d{2})\b/g,m=>dshort(m));
const PER={yesterday:"Yesterday",week_to_date:"Week to date",month_to_date:"Month to date"};
const REPS=["ben","mike"];let rep="team",per="month_to_date";
try{rep=localStorage.getItem("sb-rep")||rep;per=localStorage.getItem("sb-per")||per}catch(_){}
const shown=()=>rep==="team"?REPS:[rep];
const sum=(k)=>shown().reduce((a,r)=>{const x=(D.reps[r].periods[per]||{})[k];return x==null||a==null?null:a+x},0);
const perLabel=()=>{const p=D.periods[per]||[];return PER[per]+(p.length?` (${dshort(p[0])}${p[1]&&p[1]!==p[0]?" to "+dshort(p[1]):""})`:"")};
function seg(id,opts,cur,fn){const el=document.getElementById(id);el.innerHTML=opts.map(([k,l])=>`<button type="button" data-k="${k}" aria-pressed="${k===cur}">${e(l)}</button>`).join("");
el.onclick=ev=>{const b=ev.target.closest("button");if(b)fn(b.dataset.k)}}
function head(){const g=D.generated_at?new Date(D.generated_at):null;
document.getElementById("sub").textContent=(g&&!isNaN(g)?"HubSpot as of "+g.toLocaleString("en-US",{month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZone:"America/New_York"})+" ET":"HubSpot pull time "+NR)+" · every number from HubSpot";
seg("repsw",[["team","Team"],["ben","Ben"],["mike","Mike"]],rep,k=>{rep=k;save();draw()});
seg("persw",Object.entries(PER),per,k=>{per=k;save();draw()})}
function save(){try{localStorage.setItem("sb-rep",rep);localStorage.setItem("sb-per",per)}catch(_){}}
function flag(){const el=document.getElementById("flag");if(!D.blocked&&!D.flags.length){el.innerHTML="";return}
el.innerHTML=`<div class="flag" role="note"><div><b>Needs attention.</b> ${e(D.blocked)}${D.flags.length?`<details><summary>${D.flags.length} item${D.flags.length===1?"":"s"}</summary><ul>${D.flags.map(f=>`<li>${e(f)}</li>`).join("")}</ul></details>`:""}</div></div>`}
function outcomes(){const H=D.headline,T=D.targets||{},tgt=T.project_submissions_month_per_rep;
const subs=sum("submissions"),crRep=sum("capital_review");const tgtN=tgt?tgt*shown().length:null;
const cm=H.capital_review_this_month,lm=H.capital_review_last_month,dm=H.deals_loi_this_month,dl=H.deals_loi_last_month;
const diff=(a,b)=>`so far this month${b==null?"":` · ${MO[(new Date(D.date+"T12:00:00").getMonth()+11)%12]} total: ${b}`}`;
const pt=D.pull_through;const ptxt=pt.pct==null?NR:pt.pct+"%";
const who=rep==="team"?"Ben + Mike":D.reps[rep].short;
const months=Object.keys(H.capital_review_by_month||{}).sort().slice(-12);const mx=Math.max(1,...months.map(m=>H.capital_review_by_month[m]||0));
const deals=(H.deals_this_month||[]);
document.getElementById("s-out").innerHTML=`<h2>The score: projects to capital</h2><p class="note">What counts: Project submissions, Capital Review and Deals. Calls and emails are hygiene, below.</p>
<div class="kpis">
<div class="kpi"><div class="l">Project submissions · ${e(who)}</div><div class="v">${v(subs)}</div><div class="s">${e(perLabel())}${per==="month_to_date"&&tgtN?` · target ${tgtN} a month`:""}</div>${per==="month_to_date"&&tgtN&&subs!=null?`<div class="meter" title="${subs} of ${tgtN}"><div style="width:${Math.min(100,100*subs/tgtN)}%"></div></div>`:""}</div>
<div class="kpi"><div class="l">Capital Review · ${e(who)}</div><div class="v">${v(crRep)}</div><div class="s">${e(perLabel())}</div></div>
<div class="kpi"><div class="l">Capital Review · company, this month</div><div class="v">${v(cm)}</div><div class="s">${diff(cm,lm)}</div></div>
<div class="kpi"><div class="l">Deals (LOI Issued) · company, this month</div><div class="v">${v(dm)}</div><div class="s">${diff(dm,dl)}</div></div>
<div class="kpi"><div class="l">Pull-through to Capital Review</div><div class="v">${e(ptxt)}</div><div class="s">Capital Review entries ÷ submissions entered, ${pt.months.length?mon(pt.months[0])+" to "+mon(pt.months[pt.months.length-1]):""} (${pt.capital_review} ÷ ${pt.submissions}), company; not the same deals. Goal above 80%.</div></div>
</div>
<div class="cols"><div><div class="l" style="font-weight:600;font-size:13px;color:var(--muted)">Capital Review by month, company</div>
<div class="bars" role="img" aria-label="Capital Review by month">${months.map((m,i)=>`<div class="b${i===months.length-1?" cur":""}"><span>${H.capital_review_by_month[m]??""}</span><i style="height:${100*(H.capital_review_by_month[m]||0)/mx}%"></i></div>`).join("")}</div>
<div class="blab">${months.map(m=>`<span>${mon(m)}</span>`).join("")}</div></div>
<div><div style="font-weight:600;font-size:13px;color:var(--muted)">This month's deals</div>${deals.length?deals.map(d=>`<div class="deal"><b>${e(d.deal)}</b><span>${e(d.owner)}</span><span>entered ${e(dshort(d.entered))}</span><span class="chip${/HOLD/i.test(d.stage)?" hold":""}">now ${e(d.stage)}</span></div>`).join(""):`<p class="empty">None this month.</p>`}</div></div>`}
function engagement(){const R=D.eng_rate,el=document.getElementById("s-eng");
if(!R){el.innerHTML=`<h2>Engagement rate</h2><p class="empty">${NR}: the daily engagement pull did not run.</p>`;return}
const G=R.goals,B=R.baseline;const bar=(pct,lab,sub)=>`<div class="erow"><div class="en"><b>${e(lab)}</b><small>${e(sub)}</small></div><div class="et" role="img" aria-label="${e(lab)} ${pct}% against ${G.expectation}% and ${G.gold}%"><i style="width:${Math.min(100,(pct||0)/50*100)}%"></i><span class="g1" style="left:${G.expectation/50*100}%"></span><span class="g2" style="left:${G.gold/50*100}%"></span></div><div class="ev">${pct==null?NR:pct+"%"}</div></div>`;
const reps=shown().map(r=>{const x=R.reps[r];return bar(x.pct,x.name,`${x.engaged} of ${x.attempted} builders · was ${B[r]}% on ${dshort(B.date)}`)}).join("")+(rep==="team"?bar(R.team.pct,"Ben + Mike",`${R.team.engaged} of ${R.team.attempted}`):"");
const qs=[...new Set(shown().flatMap(r=>R.reps[r].by_quarter_of_first_touch.map(q=>q.quarter)))].sort();
const cell=(r,q)=>{const y=R.reps[r].by_quarter_of_first_touch.find(z=>z.quarter===q);return y?`${y.pct==null?"":y.pct+"%"} <small>(${y.engaged}/${y.attempted})</small>`:"—"};
el.innerHTML=`<h2>Engagement rate vs goal</h2><p class="note">Builders who replied or met ÷ builders the rep has attempted since ${dshort(R.since)} ${R.since.slice(0,4)}. Expectation ${G.expectation}%, gold standard ${G.gold}%. Measured the same way as the goals were set; builders someone else engaged first are left out.</p>
<div class="ebars">${reps}</div><div class="legend"><span><i style="background:var(--accent)"></i>engagement rate</span><span><i style="background:var(--warm)"></i>${G.expectation}% expectation</span><span><i style="background:var(--ok)"></i>${G.gold}% gold standard</span></div>
<h3 style="font:600 14px var(--f-head);margin:16px 0 4px">By when the builder was first attempted</h3><p class="note">Recent quarters are still young: builders often reply months after the first touch.</p>
<div class="tw"><table><thead><tr><th>First attempted</th>${shown().map(r=>`<th class="n">${e(R.reps[r].name)}</th>`).join("")}</tr></thead><tbody>${qs.map(q=>`<tr><td>${e(q)}</td>${shown().map(r=>`<td class="n">${cell(r,q)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`}
function rough(){const cards=shown().map(r=>{const R=D.reps[r],X=R.rough;return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="stat"><div><b>${X.slots}</b><span>of ${X.cap} slots</span></div><div><b>${X.touched}</b><span>touched</span></div><div><b>${X.day1}</b><span>Day-1 call logged</span></div><div><b>${X.late.length}</b><span>2+ days late</span></div><div><b>${X.engaged.length}</b><span>engaged this week</span></div></div>
${X.late.length?`<ul class="late">${X.late.map(l=>`<li><b>${e(l.builder)}</b> · ${l.days} business days late · next: ${e(iso(l.next))}</li>`).join("")}</ul>`:`<p class="empty">No builder 2 or more business days late.</p>`}
${X.engaged.length?`<p style="margin:8px 0 0"><b>Engaged this week:</b> ${X.engaged.map(e).join(", ")}</p>`:""}</div>`}).join("");
document.getElementById("s-rough").innerHTML=`<h2>The Rough this week</h2><p class="note">The 15 builders each rep is working as new prospects. Late = a loop step logged, or still not logged, 2 or more business days after its due date.</p><div class="repgrid">${cards}</div>`}
function cadence(){const T=D.targets||{};const cards=shown().map(r=>{const R=D.reps[r],C=R.cadence||{};return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="stat"><div><b>${v(C.builders_touched)}</b><span>touched</span></div><div><b>${v(C.meets)}</b><span>on pace</span></div><div><b>${v(C.calls_short)}</b><span>short on calls</span></div><div><b>${v(C.touches_short)}</b><span>short on touches</span></div><div><b>${v(C.with_zero_calls)}</b><span>no call logged</span></div></div>
<div class="tw"><table><thead><tr><th>Builder</th><th class="n">Touches</th><th class="n">Calls</th><th>Last touch</th><th>Still needed</th></tr></thead><tbody>${R.cadence_rows.map(c=>`<tr><td>${e(c.builder)}</td><td class="n">${c.touches}</td><td class="n">${c.calls}</td><td>${e(dshort(c.last_touch))}</td><td>${e(nx(c.next_touch_due))}</td></tr>`).join("")}</tbody></table></div>
<p class="note" style="margin-top:6px">Last call logged: ${e(dshort(R.last_call_logged))}</p></div>`}).join("");
const w=(D.reps.ben.cadence||{}).window||[];
document.getElementById("s-cad").innerHTML=`<h2>Cadence: ${e(T.cadence_touches||6)} touches in ${e(T.cadence_business_days||15)} business days, at least ${e(T.cadence_calls||3)} calls</h2><p class="note">Companies touched ${w.length?dshort(w[0])+" to "+dshort(w[1]):""}; the 8 furthest behind shown per rep. HubSpot has no builder flag on activity, so a lender can appear here until it is tagged.</p><div class="repgrid">${cards}</div>`}
function activity(){const K=[["calls_outbound","Calls"],["emails_sent","Emails"],["meetings","Meetings"],["touches","Touches"],["email_replies","Email replies"],["new_builders","New builders"]];
const rows=shown().map(r=>{const P=D.reps[r].periods[per]||{};return `<tr><td>${e(D.reps[r].name)}</td>${K.map(([k])=>`<td class="n">${v(P[k])}</td>`).join("")}</tr>`}).join("");
const lw=shown().map(r=>{const L=D.reps[r].last_working_day||{};return L.date&&!L.calls_outbound?`<li>${e(D.reps[r].name)}: 0 calls logged on ${e(dshort(L.date))}, a working day</li>`:""}).join("");
const tsr=shown().map(r=>{const t=D.reps[r].time_split||{},c=t.counts||{};const f=x=>x?`${x.calls} / ${x.emails}`:NR;
return `<tr><td>${e(D.reps[r].name)}</td><td class="n">${f(c.rough)}</td><td class="n">${f(c.corral)}</td><td class="n">${f(c.other)}</td><td class="n"><b>${t.rough_share_pct==null?NR:t.rough_share_pct+"%"}</b></td><td class="n ${t.gap_points<0?"dn":"up"}">${t.gap_points==null?"":(t.gap_points>0?"+":"")+t.gap_points+" pts"}</td></tr>`}).join("");
const tw=D.time_split_window||[];
document.getElementById("s-act").innerHTML=`<h2>Activity logged</h2><p class="note">Hygiene, not the score. ${e(perLabel())}.</p>
<div class="tw"><table><thead><tr><th>Rep</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>
${lw?`<ul class="late" style="margin-top:8px;color:var(--bad)">${lw}</ul>`:""}
<h3 style="font:600 14px var(--f-head);margin:16px 0 4px">Time on new prospects (the Rough) vs relationships (the Corral)</h3><p class="note">Calls / emails, ${tw.length?dshort(tw[0])+" to "+dshort(tw[1]):""}. Target: ${e(D.time_split_target||NR)} of activity on the Rough.</p>
<div class="tw"><table><thead><tr><th>Rep</th><th class="n">Rough</th><th class="n">Corral</th><th class="n">Other</th><th class="n">Rough share</th><th class="n">vs target</th></tr></thead><tbody>${tsr}</tbody></table></div>`}
function split(){const S=D.split||{},A=S.arms||{};const K=[["builders","Builders"],["touches","Touches"],["calls_logged","Calls"],["replied","Replied"],["met","Met"],["submitted","Submissions"],["loop_complete","Loop done"]];
document.getElementById("s-split").innerHTML=`<h2>Split test: Loop vs Control</h2><p class="note">Loop: ${e(S.loop_terms||NR)}. Control: what the rep would have done. Arms set at entry since ${e(dshort(S.first_assigned))}.</p>
<div class="tw"><table><thead><tr><th>Arm</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${["loop","control"].map(a=>`<tr><td>${a==="loop"?"Loop":"Control"}</td>${K.map(([k])=>`<td class="n">${v((A[a]||{})[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
${S.comparison==null?`<div class="banner">${e(S.comparison_note||"Too early to compare.")} Counts only; nothing is concluded yet.</div>`:""}`}
function sources(){const Q=D.query_refs||{};
document.getElementById("s-src").innerHTML=`<details class="src"><summary>Data gaps and sources</summary><ul>${(D.gaps||[]).map(g=>`<li>${e(g)}</li>`).join("")}</ul><p>${e(D.check)}</p><ul>${Object.entries(Q).map(([k,q])=>`<li>${e(k.replace(/_/g," "))}: HubSpot queries ${e([].concat(q).join(", "))}</li>`).join("")}</ul><p>Full detail: runs/${e(D.date)}/scoreboard.md</p></details>`}
function kpi(){const K=D.kpi;const el=document.getElementById("s-kpi");if(!K){el.innerHTML="";return}
const n=r=>K.reps[r]?K.reps[r].this.length:0,l=r=>K.reps[r]?K.reps[r].last.length:0;
const tot=shown().reduce((a,r)=>a+n(r),0),ltot=shown().reduce((a,r)=>a+l(r),0);
const names=shown().flatMap(r=>(K.reps[r]?K.reps[r].this:[]).map(x=>`${e(x.builder)} <small>(${e(D.reps[r].short)}, ${e(dshort(x.date))})</small>`));
el.innerHTML=`<h2>Rough builders engaged this week</h2><p class="note">Builders who started in the Rough and engaged (a reply, a connected call, a meeting, or HubSpot Engaged) between ${e(dshort(K.week[0]))} and ${e(dshort(K.week[1]))}. They move to My Projects.</p>
<div class="kpis">${(rep==="team"?["team",...REPS]:[rep]).map(r=>{const t=r==="team"?REPS.reduce((a,x)=>a+n(x),0):n(r),lt=r==="team"?REPS.reduce((a,x)=>a+l(x),0):l(r);
return `<div class="kpi"><div class="l">${r==="team"?"Ben + Mike":e(D.reps[r].short)}</div><div class="v">${t}</div><div class="s">last week: ${lt}</div></div>`}).join("")}</div>
${names.length?`<p style="margin:10px 0 0">${names.join(" · ")}</p>`:""}`}
function draw(){head();flag();kpi();outcomes();engagement();rough();cadence();activity();split();sources()}
draw();
}
</script>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    data = build(a.date)
    out = os.path.join(ROOT, "runs", a.date, "launch", "scoreboard.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # one name across the app (UX Lead, 2026-12-04): HubSpot says "Michael Lipman", the reps' switch says "Mike"
    js = json.dumps(data).replace('"name": "Michael Lipman"', '"name": "Mike Lipman"').replace("Ben and Michael", "Ben and Mike")
    open(out, "w", encoding="utf-8").write(PAGE.replace("__DATA__", js.replace("<", "\\u003c")))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
