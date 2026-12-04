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
import ui_kit as UI      # noqa: E402  the app's one component set (Ryan, 2026-12-04)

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
        t = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: UI.date(m.group(0)), t)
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


PAGE = UI.head("Scoreboard") + UI.style() + r"""<style>
/* layout only: color, type, cards, tiles, tables, chips and buttons are scripts/ui_kit.py */
*{box-sizing:border-box;min-width:0}
body{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:16px 40px}
.cols{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:18px;margin-top:16px}
@media(max-width:860px){.cols{grid-template-columns:minmax(0,1fr)}}
.bars{display:flex;align-items:flex-end;gap:6px;height:130px;padding-top:16px;border-bottom:1px solid var(--k-border)}
.bars .b{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:3px}
.bars .b i{display:block;width:100%;max-width:34px;background:var(--k-border-2);border-radius:3px 3px 0 0}.bars .b.cur i{background:var(--k-neutral)}
.bars .b span{font-size:11px;font-variant-numeric:tabular-nums;color:var(--k-text-2)}
.blab{display:flex;gap:6px}.blab span{flex:1;text-align:center;font-size:11px;color:var(--k-text-2)}
.deal{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:8px 0;border-top:1px solid var(--k-border);font-size:13.5px}
.erow{display:grid;grid-template-columns:minmax(0,16em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;padding:6px 0}
.erow .en small{display:block;color:var(--k-text-2);font-size:12px}
.erow .et{position:relative;height:22px;background:var(--k-surface-2);border-radius:4px}
.erow .et i{position:absolute;left:0;top:0;bottom:0;background:var(--k-neutral);border-radius:4px}
.erow .et .g1,.erow .et .g2{position:absolute;top:-4px;bottom:-4px;width:3px;border-radius:1px}
.erow .et .g1{background:var(--k-text-2)}.erow .et .g2{background:var(--k-ok)}
.erow .ev{font:600 20px var(--k-f-num);text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:600px){.erow{grid-template-columns:minmax(0,1fr) 4em}.erow .et{grid-column:1/-1}}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--k-text-2);margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.repgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.repcard h3{font:600 15px var(--k-f-body);margin:0 0 8px}
.repcard .k-tiles{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-bottom:10px}
@media(max-width:600px){.repcard .k-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}
.repcard .k-tile{padding:8px 10px}.repcard .k-tile .k-tl{font-size:11.5px;font-weight:500;order:2}
.late{font-size:13px;margin:0;padding-left:18px}.late li{margin:2px 0}
.banner{background:var(--k-surface-2);border-radius:var(--k-r-md);padding:8px 12px;font-size:13px;margin-top:10px}
details.src summary{cursor:pointer;font-weight:600}details.src{font-size:13px;color:var(--k-text-2)}details.src li{margin:3px 0}
.empty{color:var(--k-text-2);font-style:italic}
.up{color:var(--k-ok)}.dn{color:var(--k-bad)}
#s-att .k-list li{font-size:13.5px}
#s-att details{margin-top:6px;font-size:13px}#s-att summary{cursor:pointer;color:var(--k-action);font-weight:600}
</style>
<header class="mhead"><div class="mh-l"><h1>Scoreboard</h1><p class="mh-sub" id="sub"></p></div>
<div class="mh-r"><div class="k-seg" id="repsw" role="group" aria-label="Rep"></div><div class="k-seg" id="persw" role="group" aria-label="Period"></div></div></header>
<section class="k-card" id="s-att" hidden></section>
<section class="k-card" id="s-kpi"></section>
<section class="k-card" id="s-out"></section>
<section class="k-card" id="s-eng"></section>
<section class="k-card" id="s-rough"></section>
<section class="k-card" id="s-cad"></section>
<section class="k-card" id="s-act"></section>
<section class="k-card" id="s-split"></section>
<section class="k-card" id="s-src"></section>
<script>
"""+UI.script()+r"""
{
const D=__DATA__;
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const NR="not on record";const v=x=>x==null?`<span class="empty">${NR}</span>`:e(x);
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mon=m=>MO[+m.slice(5,7)-1]+(m.slice(5,7)==="01"?" "+m.slice(0,4):"");   /* chart axis: the month, the year on January */
const dshort=d=>Kit.date(d);
const TL=(l,v,s,o)=>Kit.tile(l,v,s,o);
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
document.getElementById("sub").textContent=(g&&!isNaN(g)?"HubSpot as of "+Kit.stamp(g):"HubSpot pull time "+NR)+" · every number from HubSpot";
seg("repsw",[["team","Team"],["ben","Ben"],["mike","Mike"]],rep,k=>{rep=k;save();draw()});
seg("persw",Object.entries(PER),per,k=>{per=k;save();draw()})}
function save(){try{localStorage.setItem("sb-rep",rep);localStorage.setItem("sb-per",per)}catch(_){}}
function flag(){const el=document.getElementById("s-att");if(!D.blocked&&!D.flags.length){el.hidden=true;return}el.hidden=false;
const sent=String(D.blocked||"").split(/(?<=\.)\s+(?=[A-Z0-9])/).map(x=>x.trim()).filter(Boolean).flatMap(t=>/^Gaps:\s*\(1\)/.test(t)?t.replace(/^Gaps:\s*/,"").split(/;?\s*\(\d\)\s*/).map(x=>x.trim().replace(/[;.]$/,"")).filter(Boolean).map(x=>"Data gap: "+x.charAt(0).toLowerCase()+x.slice(1)+"."):[t]);
const tone=t=>/not tracked/i.test(t)?"neutral":/gap/i.test(t)?"warn":/late|0 calls|not logged/i.test(t)?"bad":"warn";
const lab=t=>/late/i.test(t)?"Late":/not tracked/i.test(t)?"Not tracked":/gap/i.test(t)?"Data gap":"Check";
el.innerHTML=`<h2>Needs attention</h2><p class="k-cn">What to act on today, most urgent first.</p><ul class="k-list">${sent.map(t=>`<li>${Kit.chip(lab(t),tone(t))}<span>${e(t.replace(/^Data gap: (.)/,(m,c)=>c.toUpperCase()))}</span></li>`).join("")}</ul>${D.flags.length?`<details><summary>${D.flags.length} detail${D.flags.length===1?"":"s"}</summary><ul class="k-list" style="margin-top:6px">${D.flags.map(f=>`<li>${Kit.chip(/^Loop late/.test(f)?"Late":"Note",/^Loop late/.test(f)?"bad":"neutral")}<span>${e(f.replace(/^Loop late \(2\+ business days\): /,""))}</span></li>`).join("")}</ul></details>`:""}`}
function outcomes(){const H=D.headline,T=D.targets||{},tgt=T.project_submissions_month_per_rep;
const subs=sum("submissions"),crRep=sum("capital_review");const tgtN=tgt?tgt*shown().length:null;
const cm=H.capital_review_this_month,lm=H.capital_review_last_month,dm=H.deals_loi_this_month,dl=H.deals_loi_last_month;
const diff=(a,b)=>`so far this month${b==null?"":` · ${MO[(new Date(D.date+"T12:00:00").getMonth()+11)%12]} total: ${b}`}`;
const pt=D.pull_through;const ptxt=pt.pct==null?NR:pt.pct+"%";
const who=rep==="team"?"Ben + Mike":D.reps[rep].short;
const months=Object.keys(H.capital_review_by_month||{}).sort().slice(-12);const mx=Math.max(1,...months.map(m=>H.capital_review_by_month[m]||0));
const deals=(H.deals_this_month||[]);
document.getElementById("s-out").innerHTML=`<h2>The score: projects to capital</h2><p class="k-cn">What counts: Project submissions, Capital Review and Deals. Calls and emails are hygiene, below.</p>
<div class="k-tiles">
${TL(`Project submissions · ${e(who)}`,v(subs),`${e(perLabel())}${per==="month_to_date"&&tgtN?` · target ${tgtN} a month`:""}`,per==="month_to_date"&&tgtN&&subs!=null?{meter:100*subs/tgtN}:null)}
${TL(`Capital Review · ${e(who)}`,v(crRep),e(perLabel()))}
${TL("Capital Review · company, this month",v(cm),diff(cm,lm))}
${TL("Deals (LOI Issued) · company, this month",v(dm),diff(dm,dl))}
${TL("Pull-through to Capital Review",e(ptxt),`Capital Review entries ÷ submissions entered, ${pt.months.length?Kit.date(pt.months[0])+" to "+Kit.date(pt.months[pt.months.length-1]):""} (${pt.capital_review} ÷ ${pt.submissions}), company; not the same deals. Goal above 80%.`)}
</div>
<div class="cols"><div><div class="k-label">Capital Review by month, company</div>
<div class="bars" role="img" aria-label="Capital Review by month">${months.map((m,i)=>`<div class="b${i===months.length-1?" cur":""}"><span>${H.capital_review_by_month[m]??""}</span><i style="height:${100*(H.capital_review_by_month[m]||0)/mx}%"></i></div>`).join("")}</div>
<div class="blab">${months.map(m=>`<span>${mon(m)}</span>`).join("")}</div></div>
<div><div class="k-label">This month's deals</div>${deals.length?deals.map(d=>`<div class="deal"><b>${e(d.deal)}</b>${Kit.rep(d.owner)}<span>entered ${e(dshort(d.entered))}</span>${Kit.chip("now "+d.stage,/HOLD/i.test(d.stage)?"warn":/Lost|Dead/i.test(d.stage)?"bad":"neutral")}</div>`).join(""):`<p class="empty">None this month.</p>`}</div></div>`}
function engagement(){const R=D.eng_rate,el=document.getElementById("s-eng");
if(!R){el.innerHTML=`<h2>Engagement rate</h2><p class="empty">${NR}: the daily engagement pull did not run.</p>`;return}
const G=R.goals,B=R.baseline;const bar=(pct,lab,sub)=>`<div class="erow"><div class="en"><b>${e(lab)}</b><small>${e(sub)}</small></div><div class="et" role="img" aria-label="${e(lab)} ${pct}% against ${G.expectation}% and ${G.gold}%"><i style="width:${Math.min(100,(pct||0)/50*100)}%"></i><span class="g1" style="left:${G.expectation/50*100}%"></span><span class="g2" style="left:${G.gold/50*100}%"></span></div><div class="ev">${pct==null?NR:pct+"%"}</div></div>`;
const reps=shown().map(r=>{const x=R.reps[r];return bar(x.pct,x.name,`${x.engaged} of ${x.attempted} builders · was ${B[r]}% on ${dshort(B.date)}`)}).join("")+(rep==="team"?bar(R.team.pct,"Ben + Mike",`${R.team.engaged} of ${R.team.attempted}`):"");
const qs=[...new Set(shown().flatMap(r=>R.reps[r].by_quarter_of_first_touch.map(q=>q.quarter)))].sort();
const cell=(r,q)=>{const y=R.reps[r].by_quarter_of_first_touch.find(z=>z.quarter===q);return y?`${y.pct==null?"":y.pct+"%"} <small>(${y.engaged}/${y.attempted})</small>`:"—"};
el.innerHTML=`<h2>Engagement rate vs goal</h2><p class="k-cn">Builders who replied or met ÷ builders the rep has attempted since ${dshort(R.since)} ${R.since.slice(0,4)}. Expectation ${G.expectation}%, gold standard ${G.gold}%. Measured the same way as the goals were set; builders someone else engaged first are left out.</p>
<div class="ebars">${reps}</div><div class="legend"><span><i style="background:var(--k-neutral)"></i>engagement rate</span><span><i style="background:var(--k-text-2)"></i>${G.expectation}% expectation</span><span><i style="background:var(--k-ok)"></i>${G.gold}% gold standard</span></div>
<h3>By when the builder was first attempted</h3><p class="k-cn">Recent quarters are still young: builders often reply months after the first touch.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>First attempted</th>${shown().map(r=>`<th class="n">${e(R.reps[r].name)}</th>`).join("")}</tr></thead><tbody>${qs.map(q=>`<tr><td>${e(q)}</td>${shown().map(r=>`<td class="n">${cell(r,q)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`}
function rough(){const cards=shown().map(r=>{const R=D.reps[r],X=R.rough;return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="k-tiles">${TL(`of ${X.cap} slots`,X.slots,"",{sm:1})}${TL("touched",X.touched,"",{sm:1})}${TL("Day-1 call logged",X.day1,"",{sm:1})}${TL("2+ days late",X.late.length,"",{sm:1})}${TL("engaged this week",X.engaged.length,"",{sm:1})}</div>
${X.late.length?`<ul class="k-list">${X.late.map(l=>`<li>${Kit.chip(l.days+" days late","bad")}<span><b>${e(l.builder)}</b> · next: ${e(iso(l.next))}</span></li>`).join("")}</ul>`:`<p class="empty">No builder 2 or more business days late.</p>`}
${X.engaged.length?`<p style="margin:8px 0 0"><b>Engaged this week:</b> ${X.engaged.map(e).join(", ")}</p>`:""}</div>`}).join("");
document.getElementById("s-rough").innerHTML=`<h2>The Rough this week</h2><p class="k-cn">The 15 builders each rep is working as new prospects. Late = a loop step logged, or still not logged, 2 or more business days after its due date.</p><div class="repgrid">${cards}</div>`}
function cadence(){const T=D.targets||{};const cards=shown().map(r=>{const R=D.reps[r],C=R.cadence||{};return `<div class="repcard"><h3>${e(R.name)}</h3>
<div class="k-tiles">${TL("touched",v(C.builders_touched),"",{sm:1})}${TL("on pace",v(C.meets),"",{sm:1})}${TL("short on calls",v(C.calls_short),"",{sm:1})}${TL("short on touches",v(C.touches_short),"",{sm:1})}${TL("no call logged",v(C.with_zero_calls),"",{sm:1})}</div>
<div class="k-tw"><table class="k-table"><thead><tr><th>Builder</th><th class="n">Touches</th><th class="n">Calls</th><th>Last touch</th><th>Still needed</th></tr></thead><tbody>${R.cadence_rows.map(c=>`<tr><td>${e(c.builder)}</td><td class="n">${c.touches}</td><td class="n">${c.calls}</td><td>${e(dshort(c.last_touch))}</td><td>${e(nx(c.next_touch_due))}</td></tr>`).join("")}</tbody></table></div>
<p class="k-cn" style="margin-top:6px">Last call logged: ${e(dshort(R.last_call_logged))}</p></div>`}).join("");
const w=(D.reps.ben.cadence||{}).window||[];
document.getElementById("s-cad").innerHTML=`<h2>Cadence: ${e(T.cadence_touches||6)} touches in ${e(T.cadence_business_days||15)} business days, at least ${e(T.cadence_calls||3)} calls</h2><p class="k-cn">Companies touched ${w.length?dshort(w[0])+" to "+dshort(w[1]):""}; the 8 furthest behind shown per rep. HubSpot has no builder flag on activity, so a lender can appear here until it is tagged.</p><div class="repgrid">${cards}</div>`}
function activity(){const K=[["calls_outbound","Calls"],["emails_sent","Emails"],["meetings","Meetings"],["touches","Touches"],["email_replies","Email replies"],["new_builders","New builders"]];
const rows=shown().map(r=>{const P=D.reps[r].periods[per]||{};return `<tr><td>${e(D.reps[r].name)}</td>${K.map(([k])=>`<td class="n">${v(P[k])}</td>`).join("")}</tr>`}).join("");
const lw=shown().map(r=>{const L=D.reps[r].last_working_day||{};return L.date&&!L.calls_outbound?`<li>${e(D.reps[r].name)}: 0 calls logged on ${e(dshort(L.date))}, a working day</li>`:""}).join("");
const tsr=shown().map(r=>{const t=D.reps[r].time_split||{},c=t.counts||{};const f=x=>x?`${x.calls} / ${x.emails}`:NR;
return `<tr><td>${e(D.reps[r].name)}</td><td class="n">${f(c.rough)}</td><td class="n">${f(c.corral)}</td><td class="n">${f(c.other)}</td><td class="n"><b>${t.rough_share_pct==null?NR:t.rough_share_pct+"%"}</b></td><td class="n ${t.gap_points<0?"dn":"up"}">${t.gap_points==null?"":(t.gap_points>0?"+":"")+t.gap_points+" pts"}</td></tr>`}).join("");
const tw=D.time_split_window||[];
document.getElementById("s-act").innerHTML=`<h2>Activity logged</h2><p class="k-cn">Hygiene, not the score. ${e(perLabel())}.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Rep</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>
${lw?`<ul class="late" style="margin-top:8px;color:var(--k-bad)">${lw}</ul>`:""}
<h3>Time on new prospects (the Rough) vs relationships (the Corral)</h3><p class="k-cn">Calls / emails, ${tw.length?dshort(tw[0])+" to "+dshort(tw[1]):""}. Target: ${e(D.time_split_target||NR)} of activity on the Rough.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Rep</th><th class="n">Rough</th><th class="n">Corral</th><th class="n">Other</th><th class="n">Rough share</th><th class="n">vs target</th></tr></thead><tbody>${tsr}</tbody></table></div>`}
function split(){const S=D.split||{},A=S.arms||{};const K=[["builders","Builders"],["touches","Touches"],["calls_logged","Calls"],["replied","Replied"],["met","Met"],["submitted","Submissions"],["loop_complete","Loop done"]];
document.getElementById("s-split").innerHTML=`<h2>Split test: Loop vs Control</h2><p class="k-cn">Loop: ${e(S.loop_terms||NR)}. Control: what the rep would have done. Arms set at entry since ${e(dshort(S.first_assigned))}.</p>
<div class="k-tw"><table class="k-table"><thead><tr><th>Arm</th>${K.map(([,l])=>`<th class="n">${l}</th>`).join("")}</tr></thead><tbody>${["loop","control"].map(a=>`<tr><td>${a==="loop"?"Loop":"Control"}</td>${K.map(([k])=>`<td class="n">${v((A[a]||{})[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
${S.comparison==null?`<div class="banner">${e(S.comparison_note||"Too early to compare.")} Counts only; nothing is concluded yet.</div>`:""}`}
function sources(){const Q=D.query_refs||{};
document.getElementById("s-src").innerHTML=`<details class="src"><summary>Data gaps and sources</summary><ul>${(D.gaps||[]).map(g=>`<li>${e(g)}</li>`).join("")}</ul><p>${e(D.check)}</p><ul>${Object.entries(Q).map(([k,q])=>`<li>${e(k.replace(/_/g," "))}: HubSpot queries ${e([].concat(q).join(", "))}</li>`).join("")}</ul><p>Full detail: runs/${e(D.date)}/scoreboard.md</p></details>`}
function kpi(){const K=D.kpi;const el=document.getElementById("s-kpi");if(!K){el.innerHTML="";return}
const n=r=>K.reps[r]?K.reps[r].this.length:0,l=r=>K.reps[r]?K.reps[r].last.length:0;
const tot=shown().reduce((a,r)=>a+n(r),0),ltot=shown().reduce((a,r)=>a+l(r),0);
const names=shown().flatMap(r=>(K.reps[r]?K.reps[r].this:[]).map(x=>`${e(x.builder)} <small>(${e(D.reps[r].short)}, ${e(dshort(x.date))})</small>`));
el.innerHTML=`<h2>Rough builders engaged this week</h2><p class="k-cn">Builders who started in the Rough and engaged (a reply, a connected call, a meeting, or HubSpot Engaged) between ${e(dshort(K.week[0]))} and ${e(dshort(K.week[1]))}. They move to My Projects.</p>
<div class="k-tiles">${(rep==="team"?["team",...REPS]:[rep]).map(r=>{const t=r==="team"?REPS.reduce((a,x)=>a+n(x),0):n(r),lt=r==="team"?REPS.reduce((a,x)=>a+l(x),0):l(r);
return TL(r==="team"?'<span class="k-rep"><i aria-hidden="true">+</i>Ben + Mike</span>':Kit.rep(D.reps[r].short),t,`last week: ${lt}`)}).join("")}</div>
${names.length?`<p style="margin:12px 0 0;font-size:13.5px">${names.join(" · ")}</p>`:""}`}
function draw(){head();flag();kpi();outcomes();engagement();rough();cadence();activity();split();sources();document.querySelectorAll(".k-card").forEach(Kit.datesIn)}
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
