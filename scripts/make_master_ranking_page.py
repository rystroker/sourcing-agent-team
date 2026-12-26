#!/usr/bin/env python3 -I
"""Master ranking as a "triage" page (Ryan, 2026-11-29): one dense grid, one field per cell, every column
sortable (click), resizable (drag its right edge) and movable (drag its header).

    python3 -I scripts/make_master_ranking_page.py --date 2026-11-29 [--homes-sold runs/<date>/homes-sold-by-year.csv]

Reads runs/<date>/master-ranking.csv, candidates.csv and call-list.csv; writes
runs/<date>/master-ranking-projects.html (one row per qualifying project of every ranked builder).
Stdlib only. The page is published with the Artifact tool by the agent; this script only writes the file.
"""
import argparse, csv, datetime as dt, json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEFT = {"488628763": "Hubler", "85613306": "Colbertaldo"}
GROUP = {"in window": "Current", "older filing": "Older filing", "no filing date": "No filing date",
         "land, recent deed": "Land, recent deed", "land, older or undated": "Land, older or undated"}
PLAN_STEP = {"plans in review": "Plan: in review", "site work permitted": "Plan: site work permitted",
             "bonding / platting lots": "Plan: bonding / platting"}


def rd(p):
    if not p or not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def stage_of(c):
    """One stage field. A filed plan carries its step, so no second column is needed."""
    t, s = c["type"].strip(), c["stage"].strip()
    if s == "Building homes":
        return "Building homes"
    if t == "Project (subdivided)":
        return "Platted lots"
    if t == "Project (plan filed)":
        return PLAN_STEP.get((c.get("substage") or "").strip().lower(), "Plan filed")
    if t.startswith("Builder land"):
        return "Land: tract of a site" if (c.get("tract_of_site") or "").strip() else "Land"
    return t


def num(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def land_type_fn():
    """County land-use code to a plain type. Only codes whose own text says what they are are translated
    (reference/land-use-types.csv); every other code is "Unknown" until Keenan confirms it."""
    # codes that spell out their meaning, then codes defined by the county's own published list (each with its source)
    rules = rd(os.path.join(ROOT, "reference", "land-use-types.csv")) + rd(os.path.join(ROOT, "reference", "land-use-types-additions.csv"))
    def f(county, code):
        code = (code or "").strip()
        if not code:
            return "Not on record"
        for kind in ("exact", "prefix", "suffix"):
            for x in rules:
                if x["county"] == county and x["match"] == kind and (
                        (kind == "exact" and code == x["code"]) or (kind == "prefix" and code.startswith(x["code"]))
                        or (kind == "suffix" and code.endswith(x["code"]))):
                    return x["land_type"]
        return "Unknown"
    return f


def progress(sold, units):
    """Share of the project's units sold, 0-100, or None when either number is not on record."""
    if sold is None or not units:
        return None
    return max(0, min(100, round(100 * sold / units)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--homes-sold", default="")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    today = dt.date.fromisoformat(a.date)
    master = rd(os.path.join(run, "master-ranking.csv"))
    call = {r["builder"]: r for r in rd(os.path.join(run, "call-list.csv"))}
    cand, land = defaultdict(list), defaultdict(list)
    for c in rd(os.path.join(run, "candidates.csv")):
        if c["type"].startswith("Builder land"):
            c["key"] = f'L|{(c.get("parcel_apn") or "").strip()}|{c["builder"].strip()}'  # same key master_ranking.py uses
            land[c["builder"]].append(c)
        elif c["status"] == "candidate":
            cand[c["builder"]].append(c)
    sold = {}
    for r in rd(a.homes_sold or os.path.join(run, "homes-sold-by-year.csv")):
        if r.get("match_quality") == "exact":
            sold[r["builder"]] = (num(r["homes_sold_2025"]), num(r["homes_sold_2026"]), num(r.get("homes_sold_2024")))

    ltype = land_type_fn()
    rows = []
    for m in master:
        b = m["builder"]
        life = (call.get(b, {}).get("HubSpot stage") or m.get("lifecycle") or "").strip()
        life = {"not in HubSpot": "Not in HubSpot", "not checked": "Not checked"}.get(life, life.split(" - ", 1)[1] if " - " in life else life)
        owner = (m.get("owner") or "").strip()
        owner = LEFT.get(owner, owner.split()[-1] if owner else "")  # last name only (Ryan, 2026-11-29)
        metro = (m.get("market") or "").split(" / ")[0]
        # a land-group builder may have a project that was removed after the sheet step (e.g. financed); it is not shown as qualifying
        ps = [] if m["group"].startswith("land") else cand.get(b, [])
        ordered = [c for c in ps if c["key"] == m["key"]] + sorted(
            [c for c in ps if c["key"] != m["key"]], key=lambda c: c.get("entered_date_iso") or "", reverse=True)
        lp = land.get(b, [])  # land the builder owns with no plan yet: beneath its projects, latest deed first
        ordered += [c for c in lp if c["key"] == m["key"]] + sorted(
            [c for c in lp if c["key"] != m["key"]], key=lambda c: c.get("entered_date_iso") or "", reverse=True)
        s25, s26, s24 = sold.get(b, (None, None, None))
        for c in ordered:
            is_land = c["type"].startswith("Builder land")
            d = (c.get("entered_date_iso") or "").strip()
            try:
                months = round((today - dt.date.fromisoformat(d)).days / 30.4375)
            except ValueError:
                months = None
            rows.append([
                int(m["master_rank"]), b, (c.get("metro") or "").strip() or metro, c["county"].strip(), c["project"].strip(), num(c["lots"]), stage_of(c), months,
                num(c["homes_permitted"]), num(c["homes_sold"]), s25, s26, life, owner,
                {"yes": "Yes", "no": "No", "no HubSpot company": "No company", "not checked": "Not checked"}.get(m["phone_on_record"], m["phone_on_record"]),
                len(ps) or None, round(float(m["score"]) * 100) if m["score"] and not is_land else None, 1 if c["key"] == m["key"] else 0, GROUP.get(m["group"], m["group"]),
                " ".join((c.get("address") or "").split()).title().replace(" Tx ", " TX ").replace(" Nc ", " NC ").replace(" Sc ", " SC ").replace(" Ga ", " GA "),
                progress(num(c["homes_sold"]), num(c["lots"])), s24,
                round(float(c["acres"]), 1) if (c.get("acres") or "").strip() else None, (c.get("land_use") or "").strip() if is_land else "",
                ltype(c["county"].strip(), c.get("land_use")) if is_land else "",
            ])
    data = json.dumps(rows, separators=(",", ":")).replace("</", "<\\/")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import facts as F
    html = F.plain_words(PAGE.replace("__DATA__", data).replace("__DATE__", a.date))
    out = os.path.join(run, "master-ranking-projects.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    nb = len({r[1] for r in rows})
    print(f"wrote {os.path.relpath(out, ROOT)}: {len(rows)} project rows, {nb} builders, {len(sold)} builders with sales by year")


PAGE = r'''<title>Master Ranking Projects</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Layout ("triage"): one title line, one filter bar, one dense grid. One field per cell, single-line rows; columns sort on click, resize by their right edge, move by dragging the header. Dark-first, after the Six-Metro page. */
:root {
  --bg: #161a18; --surface: #1e2320; --raised: #252b28; --line: #333b37; --fg: #e6ece8; --muted: #9aa6a0; --faint: #6f7a75;
  --accent: #82d0aa; --accent-ink: #0f2a1d; --plat: #82d0aa; --plan: #e8c15a; --build: #9aa6a0; --bad: #e2703a; --land: #6ea8ff;
  --display: "Space Grotesk", "Helvetica Neue", Arial, sans-serif; --body: "Inter", system-ui, -apple-system, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, monospace;
  color-scheme: dark;
}
@media (prefers-color-scheme: light) { :root:not([data-theme="dark"]) {
  --bg: #f4f6f4; --surface: #ffffff; --raised: #eef2ef; --line: #d6ddd8; --fg: #18201c; --muted: #56625c; --faint: #7f8a84;
  --accent: #237a52; --accent-ink: #ffffff; --plat: #237a52; --plan: #8a6200; --build: #56625c; --bad: #c4541f; --land: #2f63c8; color-scheme: light } }
:root[data-theme="light"] {
  --bg: #f4f6f4; --surface: #ffffff; --raised: #eef2ef; --line: #d6ddd8; --fg: #18201c; --muted: #56625c; --faint: #7f8a84;
  --accent: #237a52; --accent-ink: #ffffff; --plat: #237a52; --plan: #8a6200; --build: #56625c; --bad: #c4541f; --land: #2f63c8; color-scheme: light }
* { box-sizing: border-box }
body { background: var(--bg); color: var(--fg); font: 13px/1.4 var(--body) }
.wrap { padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 12px 20px; max-width: 1760px; margin: 0 auto; display: grid; gap: 8px }
.top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 6px 16px }
h1 { font: 700 18px/1.2 var(--display); margin: 0 }
h1 span { font: 400 12px var(--mono); color: var(--faint); margin-left: 8px }
.stats { font: 12px var(--mono); color: var(--muted) }
.stats b { color: var(--fg); font-weight: 500 }
.filters { display: flex; flex-wrap: wrap; gap: 6px; align-items: center }
.chip { font: 500 12px var(--body); padding: 3px 9px; border-radius: 999px; border: 1px solid var(--line); background: transparent; color: var(--muted); cursor: pointer }
.chip[aria-pressed="true"] { background: var(--accent); color: var(--accent-ink); border-color: var(--accent) }
.chip .n { font-family: var(--mono); opacity: .75; margin-left: 3px }
select, input[type=search] { font: 12px var(--body); background: var(--raised); color: var(--fg); border: 1px solid var(--line); border-radius: 6px; padding: 4px 6px }
input[type=search] { min-width: 0; flex: 1 1 150px; max-width: 260px }
.sep { width: 1px; align-self: stretch; background: var(--line) }
.lbl { font: 500 10.5px var(--mono); letter-spacing: .06em; text-transform: uppercase; color: var(--faint); white-space: nowrap }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 999px; overflow: hidden }
.seg button { font: 500 12px var(--body); padding: 3px 10px; border: 0; background: transparent; color: var(--muted); cursor: pointer }
.seg button[aria-pressed="true"] { background: var(--accent); color: var(--accent-ink) }
.seg button:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px }
label.tog { display: inline-flex; gap: 5px; align-items: center; font-size: 12px; color: var(--muted); cursor: pointer; white-space: nowrap }
label.tog input { accent-color: var(--accent); margin: 0 }
.chip:focus-visible, select:focus-visible, input:focus-visible, th .lab:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px }
.grid { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; overflow: auto; max-height: calc(100vh - 150px); min-height: 320px }
table { border-collapse: separate; border-spacing: 0; table-layout: fixed; font-size: 12.5px; font-variant-numeric: tabular-nums }
th { position: sticky; top: 0; z-index: 2; background: var(--raised); border-bottom: 1px solid var(--line); padding: 0; text-align: left; white-space: nowrap; overflow: hidden; user-select: none }
th .lab { all: unset; display: block; width: 100%; box-sizing: border-box; padding: 5px 10px 5px 6px; cursor: grab; overflow: hidden; text-overflow: ellipsis; font: 500 10.5px var(--mono); letter-spacing: .05em; text-transform: uppercase; color: var(--faint); touch-action: none }
th.num .lab, th.ctr .lab { text-align: center; padding-left: 8px; padding-right: 8px }
th[aria-sort] .lab { color: var(--fg) }
th[aria-sort="ascending"] .lab::after { content: " \25B2" }
th[aria-sort="descending"] .lab::after { content: " \25BC" }
th .rs { position: absolute; top: 0; right: 0; width: 7px; height: 100%; cursor: col-resize; touch-action: none; border-right: 1px solid var(--line) }
th .rs:hover, th .rs.on { border-right: 2px solid var(--accent) }
th.drag { opacity: .45 }
th.over-l { box-shadow: inset 2px 0 0 var(--accent) }
th.over-r { box-shadow: inset -2px 0 0 var(--accent) }
td { padding: 3px 6px; border-bottom: 1px solid var(--line); white-space: nowrap; overflow: hidden; text-overflow: ellipsis }
td.num { text-align: center; font-family: var(--mono); font-size: 12px }
td.ctr { text-align: center }
td.z { color: var(--faint) }
tbody tr:hover td { background: var(--raised) }
td.b { font-weight: 600 }
tr.sub td.b, tr.sub td.rk { color: var(--faint); font-weight: 400 }
.s-plat { color: var(--plat); font-weight: 600 } .s-plan { color: var(--plan); font-weight: 600 } .s-build { color: var(--build) } .s-land { color: var(--land); font-weight: 600 }
.bad { color: var(--bad); font-weight: 600 }
td.bar { padding: 3px 6px }
.bat { position: relative; display: block; height: 15px; border: 1px solid var(--muted); border-radius: 3px; background: var(--bg); overflow: hidden; margin-right: 3px }
.bat i { position: absolute; inset: 0 auto 0 0; background: var(--accent); opacity: .55 }
.bat b { position: absolute; inset: 0; display: grid; place-items: center; font: 500 10.5px/1 var(--mono); color: var(--fg) }
.batw { display: flex; align-items: center }
.batw .bat { flex: 1 1 auto }
.batw::after { content: ""; width: 3px; height: 7px; background: var(--muted); border-radius: 0 2px 2px 0; margin-left: -3px }
.foot { font-size: 11.5px; color: var(--faint); margin: 0 }
</style>

<div class="wrap">
  <div class="top">
    <h1>Master ranking<span>__DATE__</span></h1>
    <div class="stats" id="stats"></div>
  </div>
  <div class="filters">
    <span class="lbl">Builders shown</span>
    <span id="groups" style="display:contents"></span>
    <span class="sep"></span>
    <span class="lbl">Rows per builder</span>
    <span class="seg" role="group" aria-label="Rows per builder">
      <button type="button" id="v-all" aria-pressed="true">Every project</button><button type="button" id="v-lead" aria-pressed="false">Top project only</button>
    </span>
    <label class="tog"><input type="checkbox" id="f-nobuild"> Hide projects building homes</label>
    <label class="tog"><input type="checkbox" id="f-noland"> Hide land</label>
    <label class="tog"><input type="checkbox" id="f-nocom" checked> Hide commercial</label>
  </div>
  <div class="filters" role="search">
    <span class="lbl">Metro</span>
    <span id="metros" style="display:contents"></span>
    <span class="sep"></span>
    <select id="f-stage" aria-label="Stage"></select>
    <select id="f-ltype" aria-label="Land type"></select>
    <select id="f-life" aria-label="Lifecycle stage"></select>
    <select id="f-owner" aria-label="Owner"></select>
    <select id="f-phone" aria-label="Phone on record"></select>
    <input type="search" id="q" placeholder="Search builder or project" aria-label="Search">
    <button type="button" class="chip" id="reset">Reset columns</button>
  </div>
  <div class="grid" id="grid"><table id="tbl">
    <colgroup id="cols"></colgroup>
    <thead><tr id="head"></tr></thead>
    <tbody id="rows"></tbody>
  </table></div>
  <p class="foot">Click a header to sort, drag it to move the column, drag its right edge to resize. Rank is the builder's place on the master ranking. Sold progress is homes sold as a share of the project's units. Score is the ranking score out of 100%. Land is a parcel a builder owns with no plan or plat yet; it has no score, its date is the latest deed on the parcel (not always a purchase) and its land type is read from the county's tax code only where the code's own words say what it is (hover for the code); "Unknown" codes await Master Leads. Commercial parcels are hidden unless "Hide commercial" is cleared; we fund single-family projects only. Projects, addresses, units, acres, stage, months, permits and homes sold: lead data (copied 2026-11-27). Sold '24, '25 and '26: Deeba's Mecklenburg County file, exact name matches only, closings through about Oct 2026. Lifecycle and owner: HubSpot export 2026-11-28. Phone: HubSpot __DATE__. A dash means not on record.</p>
</div>

<script>
const R = __DATA__;
// row fields: 0 rank,1 builder,2 metro,3 county,4 project,5 units,6 stage,7 months,8 permitted,9 sold,10 s25,11 s26,12 life,13 owner,14 phone,15 projects,16 score %,17 lead,18 group,19 address,20 progress %,21 s24,22 acres,23 land use code,24 land type
// column: [field, label, numeric, default width px, sort ascending first]
const COLS = [[0,'Rank',1,58,1],[1,'Builder',0,170,1],[4,'Project',0,180,1],[19,'Address',0,200,1],[2,'Metro',0,74,1],[3,'County',0,96,1],[5,'Units',1,54,0],[22,'Acres',1,60,0],[6,'Stage',0,160,1],
  [24,'Land type',0,150,1],[7,'Months since filing or deed',1,150,1],[8,'Permitted',1,82,0],[9,'Sold',1,54,0],[20,'Sold progress',1,112,0],[12,'Lifecycle',0,108,1],[13,'Owner',0,80,1],[14,'Phone',0,92,1],[15,'Projects',1,76,0],
  [21,"Sold '24",1,80,0],[10,"Sold '25",1,80,0],[11,"Sold '26",1,80,0],[16,'Score',1,60,0]];
const KEY = 'triage-master-ranking-v9';
const $ = id => document.getElementById(id);
// builder groups, with the words shown on their chips
const GROUPS = [['Current', 'Filed in last 24 months'], ['Older filing', 'Older filing'], ['No filing date', 'No filing date'], ['Land, recent deed', 'Land only, deed in last 24 months'], ['Land, older or undated', 'Land only, older or undated']];
const st = { metro: '', sort: 0, dir: 1, lead: false, groups: new Set(['Current', 'Land, recent deed', 'Land, older or undated']), order: COLS.map((_, k) => k), w: COLS.map(c => c[3]) };
function load() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && Array.isArray(s.order) && s.order.length === COLS.length && new Set(s.order).size === COLS.length && s.order.every(k => k >= 0 && k < COLS.length)) st.order = s.order;
  if (s && Array.isArray(s.w) && s.w.length === COLS.length) st.w = s.w.map((x, k) => Math.max(36, Math.min(600, +x || COLS[k][3]))); } catch (e) {} }
function save() { try { localStorage.setItem(KEY, JSON.stringify({ order: st.order, w: st.w })); } catch (e) {} }
load();
function uniq(i, rows) { const m = new Map(); for (const r of rows) { const v = r[i] == null || r[i] === '' ? '—' : r[i]; m.set(v, (m.get(v) || 0) + 1); } return [...m.entries()].sort((a, b) => b[1] - a[1]); }
function fill(sel, label, i, skipBlank) { sel.textContent = ''; sel.appendChild(new Option(label + ': all', '')); for (const [v, n] of uniq(i, R)) if (!(skipBlank && v === '—')) sel.appendChild(new Option(v + ' (' + n + ')', v)); }
fill($('f-ltype'), 'Land type', 24, true);
fill($('f-stage'), 'Stage', 6); fill($('f-life'), 'Lifecycle', 12); fill($('f-owner'), 'Owner', 13); fill($('f-phone'), 'Phone', 14);
function groups() { const box = $('groups'); box.textContent = ''; const n = new Map(); for (const r of R) { if (!n.has(r[18])) n.set(r[18], new Set()); n.get(r[18]).add(r[1]); }
  for (const [k, label] of GROUPS) { const c = document.createElement('button'); c.type = 'button'; c.className = 'chip'; c.setAttribute('aria-pressed', String(st.groups.has(k))); c.textContent = label;
    const s = document.createElement('span'); s.className = 'n'; s.textContent = (n.get(k) || new Set()).size; c.appendChild(s);
    c.addEventListener('click', () => { st.groups.has(k) ? st.groups.delete(k) : st.groups.add(k); render(); }); box.appendChild(c); } }
const head = $('head'), cols = $('cols'), tbl = $('tbl');
function widths() { cols.textContent = ''; let t = 0; for (const k of st.order) { const c = document.createElement('col'); c.style.width = st.w[k] + 'px'; cols.appendChild(c); t += st.w[k]; } tbl.style.width = t + 'px'; }
function buildHead() {
  head.textContent = '';
  st.order.forEach((k, pos) => { const [, label, isNum] = COLS[k]; const th = document.createElement('th'); if (isNum) th.className = 'num'; else if (COLS[k][0] === 14) th.className = 'ctr'; th.dataset.k = k;
    if (k === st.sort) th.setAttribute('aria-sort', st.dir > 0 ? 'ascending' : 'descending');
    const b = document.createElement('button'); b.type = 'button'; b.className = 'lab'; b.textContent = label; b.title = label + ': click to sort, drag to move';
    b.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); sortBy(k); }
      else if (e.altKey && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); move(k, pos + (e.key === 'ArrowLeft' ? -1 : 1)); } });
    b.addEventListener('pointerdown', e => startDrag(e, k, th, b));
    const rs = document.createElement('span'); rs.className = 'rs'; rs.title = 'Drag to resize'; rs.addEventListener('pointerdown', e => startResize(e, k, rs));
    th.appendChild(b); th.appendChild(rs); head.appendChild(th); });
  widths();
}
function sortBy(k) { if (st.sort === k) st.dir = -st.dir; else { st.sort = k; st.dir = COLS[k][4] ? 1 : -1; } buildHead(); render(); }
function move(k, to) { const from = st.order.indexOf(k); to = Math.max(0, Math.min(st.order.length - 1, to)); if (from === to) return; st.order.splice(from, 1); st.order.splice(to, 0, k); save(); buildHead(); render();
  const el = head.querySelector('th[data-k="' + k + '"] .lab'); if (el) el.focus(); }
function startResize(e, k, rs) { e.preventDefault(); e.stopPropagation(); const x0 = e.clientX, w0 = st.w[k]; rs.classList.add('on'); rs.setPointerCapture(e.pointerId);
  const mv = ev => { st.w[k] = Math.max(36, Math.min(600, Math.round(w0 + ev.clientX - x0))); widths(); };
  const up = () => { rs.classList.remove('on'); rs.removeEventListener('pointermove', mv); rs.removeEventListener('pointerup', up); rs.removeEventListener('pointercancel', up); save(); };
  rs.addEventListener('pointermove', mv); rs.addEventListener('pointerup', up); rs.addEventListener('pointercancel', up); }
function startDrag(e, k, th, b) { if (e.button) return; const x0 = e.clientX; let dragging = false, target = null, after = false; b.setPointerCapture(e.pointerId);
  const clear = () => head.querySelectorAll('.over-l,.over-r').forEach(x => x.classList.remove('over-l', 'over-r'));
  const mv = ev => { if (!dragging && Math.abs(ev.clientX - x0) > 6) { dragging = true; th.classList.add('drag'); b.style.cursor = 'grabbing'; }
    if (!dragging) return; clear(); target = null;
    for (const t of head.children) { const r = t.getBoundingClientRect(); if (ev.clientX >= r.left && ev.clientX <= r.right) { target = t; after = ev.clientX > r.left + r.width / 2; break; } }
    if (target && target !== th) target.classList.add(after ? 'over-r' : 'over-l'); };
  const up = ev => { b.removeEventListener('pointermove', mv); b.removeEventListener('pointerup', up); b.removeEventListener('pointercancel', up); th.classList.remove('drag'); b.style.cursor = ''; clear();
    if (ev.type === 'pointercancel') return;
    if (!dragging) { sortBy(k); return; }
    if (target && target !== th) { const tk = +target.dataset.k; const from = st.order.indexOf(k); st.order.splice(from, 1); let to = st.order.indexOf(tk) + (after ? 1 : 0); st.order.splice(to, 0, k); save(); buildHead(); render(); } };
  b.addEventListener('pointermove', mv); b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); }
// commercial parcels are hidden unless the box is cleared (Ryan, 2026-11-29: single-family projects only, not commercial)
function base() { const noland = $('f-noland').checked, nocom = $('f-nocom').checked;
  return R.filter(r => st.groups.has(r[18]) && (!noland || !String(r[6]).startsWith('Land')) && (!nocom || r[24] !== 'Commercial or industrial')); }
function metros() { const box = $('metros'); box.textContent = ''; const rows = base(); const all = [['', new Set(rows.map(r => r[1])).size]];
  const m = new Map(); for (const r of rows) { if (!m.has(r[2])) m.set(r[2], new Set()); m.get(r[2]).add(r[1]); }
  for (const [k, v] of [...m.entries()].sort((a, b) => b[1].size - a[1].size)) all.push([k, v.size]);
  for (const [k, n] of all) { const c = document.createElement('button'); c.type = 'button'; c.className = 'chip'; c.setAttribute('aria-pressed', String(st.metro === k)); c.textContent = k || 'All metros';
    const s = document.createElement('span'); s.className = 'n'; s.textContent = n; c.appendChild(s); c.addEventListener('click', () => { st.metro = k; render(); }); box.appendChild(c); } }
function render() {
  groups(); metros();
  $('v-all').setAttribute('aria-pressed', String(!st.lead)); $('v-lead').setAttribute('aria-pressed', String(st.lead));
  const q = $('q').value.trim().toLowerCase(), fs = $('f-stage').value, fl = $('f-life').value, fo = $('f-owner').value, fp = $('f-phone').value, flt = $('f-ltype').value, lead = st.lead;
  const eq = (v, f) => !f || (v == null || v === '' ? '—' : v) === f;
  const nobuild = $('f-nobuild').checked;
  let rows = base().filter(r => (!st.metro || r[2] === st.metro) && (!nobuild || r[6] !== 'Building homes') && eq(r[6], fs) && eq(r[24], flt) && eq(r[12], fl) && eq(r[13], fo) && eq(r[14], fp) && (!q || (r[1] + ' ' + r[4]).toLowerCase().includes(q)));
  // each builder's first remaining project heads its group (its top project, or the next one when that is hidden)
  const heads = new Set(), seen = new Set(); for (const r of rows) if (!seen.has(r[1])) { seen.add(r[1]); heads.add(r); }
  if (lead) rows = rows.filter(r => heads.has(r));
  const [ci, , isNum] = COLS[st.sort];
  rows.sort((a, b) => { const x = a[ci], y = b[ci]; const ex = x == null || x === '', ey = y == null || y === ''; if (ex && ey) return a[0] - b[0] || b[17] - a[17]; if (ex) return 1; if (ey) return -1;
    const c = isNum ? x - y : String(x).localeCompare(String(y)); return c * st.dir || a[0] - b[0] || b[17] - a[17]; });
  const tb = $('rows'); tb.textContent = ''; const frag = document.createDocumentFragment();
  for (const r of rows) { const tr = document.createElement('tr'); if (!heads.has(r)) tr.className = 'sub';
    for (const k of st.order) { const [i, , n] = COLS[k]; const td = document.createElement('td'); const v = r[i];
      if (v == null || v === '') { td.textContent = '—'; td.className = (n ? 'num ' : '') + 'z'; }
      else if (i === 20) { td.className = 'bar'; td.title = r[9] + ' of ' + r[5] + ' units sold'; const w = document.createElement('span'); w.className = 'batw'; const bt = document.createElement('span'); bt.className = 'bat';
        const f = document.createElement('i'); f.style.width = v + '%'; const t = document.createElement('b'); t.textContent = v + '%'; bt.appendChild(f); bt.appendChild(t); w.appendChild(bt); td.appendChild(w); }
      else { td.textContent = i === 16 ? v + '%' : v; if (n) td.className = 'num'; else td.title = i === 24 ? v + (r[23] ? ' (county code: ' + r[23] + ')' : '') : v; }
      if (i === 24 && (v === 'Unknown' || v === 'Not on record')) td.classList.add('z');
      if (i === 1) td.classList.add('b'); if (i === 0) td.classList.add('rk');
      if (i === 6 && v) td.classList.add(v === 'Platted lots' ? 's-plat' : v.startsWith('Plan') ? 's-plan' : v.startsWith('Land') ? 's-land' : 's-build');
      if (i === 12 && v === 'Disqualified') td.classList.add('bad'); if (i === 14) { td.classList.add('ctr'); if (v !== 'Yes') td.classList.add('z'); }
      tr.appendChild(td); }
    frag.appendChild(tr); }
  tb.appendChild(frag);
  const nb = new Set(rows.map(r => r[1])).size, units = rows.reduce((s, r) => s + (r[5] || 0), 0);
  const multi = (() => { const m = new Map(); for (const r of rows) m.set(r[1], (m.get(r[1]) || 0) + 1); return [...m.values()].filter(x => x > 1).length; })();
  const s = $('stats'); s.textContent = '';
  for (const [n, l] of [[nb, 'builders'], [rows.length, 'rows'], [units.toLocaleString('en-US'), 'units'], [multi, 'builders with 2+ shown']]) { const b = document.createElement('b'); b.textContent = n; s.appendChild(b); s.appendChild(document.createTextNode(' ' + l + '   ')); }
}
$('v-all').addEventListener('click', () => { st.lead = false; render(); }); $('v-lead').addEventListener('click', () => { st.lead = true; render(); });
for (const id of ['f-stage', 'f-ltype', 'f-life', 'f-owner', 'f-phone', 'f-nobuild', 'f-noland', 'f-nocom']) $(id).addEventListener('change', render);
$('q').addEventListener('input', render);
$('reset').addEventListener('click', () => { st.order = COLS.map((_, k) => k); st.w = COLS.map(c => c[3]); st.sort = 0; st.dir = 1; save(); buildHead(); render(); });
buildHead(); render();
</script>
'''

if __name__ == "__main__":
    main()
