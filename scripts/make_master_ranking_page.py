#!/usr/bin/env python3 -I
"""Master ranking as a "triage" page (Ryan, 2026-11-29): one dense, sortable, filterable grid, one field per cell.

    python3 -I scripts/make_master_ranking_page.py --date 2026-11-29 [--homes-sold runs/<date>/homes-sold-by-year.csv]

Reads runs/<date>/master-ranking.csv, candidates.csv and call-list.csv; writes
runs/<date>/master-ranking-projects.html (one row per qualifying project of every ranked builder).
Stdlib only. The page is published with the Artifact tool by the agent; this script only writes the file.
"""
import argparse, csv, datetime as dt, json, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NO_HOMES = "Lots planned or platted, no homes started"
LEFT = {"488628763": "C. Hubler (left)", "85613306": "D. Colbertaldo (left)"}
GROUP = {"in window": "Current", "older filing": "Older filing", "no filing date": "No filing date"}


def rd(p):
    if not p or not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def stage_of(c):
    t, s = c["type"].strip(), c["stage"].strip()
    if s == "Building homes":
        return "Building homes", ""
    if t == "Project (subdivided)":
        return "Platted lots", ""
    if t == "Project (plan filed)":
        return "Plan filed", (c.get("substage") or "").strip().capitalize()
    if t.startswith("Builder land"):
        return "Land", ""
    return t, ""


def num(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--homes-sold", default="")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    today = dt.date.fromisoformat(a.date)
    master = rd(os.path.join(run, "master-ranking.csv"))
    call = {r["builder"]: r for r in rd(os.path.join(run, "call-list.csv"))}
    cand = defaultdict(list)
    for c in rd(os.path.join(run, "candidates.csv")):
        if c["status"] == "candidate":
            cand[c["builder"]].append(c)
    sold = {}
    for r in rd(a.homes_sold or os.path.join(run, "homes-sold-by-year.csv")):
        if r.get("match_quality") == "exact":
            sold[r["builder"]] = (num(r["homes_sold_2025"]), num(r["homes_sold_2026"]))

    rows = []
    for m in master:
        b = m["builder"]
        life = (call.get(b, {}).get("HubSpot stage") or "").strip()
        life = {"not in HubSpot": "Not in HubSpot", "not checked": "Not checked"}.get(life, life.split(" - ", 1)[1] if " - " in life else life)
        owner = (m.get("owner") or "").strip()
        owner = LEFT.get(owner, owner)
        metro = (m.get("market") or "").split(" / ")[0]
        ps = cand.get(b, [])
        ps.sort(key=lambda c: (c["key"] != m["key"], c.get("entered_date_iso") or "0000"), reverse=False)
        lead_first = [c for c in ps if c["key"] == m["key"]] + sorted(
            [c for c in ps if c["key"] != m["key"]], key=lambda c: c.get("entered_date_iso") or "", reverse=True)
        s25, s26 = sold.get(b, (None, None))
        for c in lead_first:
            st, step = stage_of(c)
            d = (c.get("entered_date_iso") or "").strip()
            try:
                days = (today - dt.date.fromisoformat(d)).days
            except ValueError:
                days = None
            rows.append([
                int(m["master_rank"]), b, metro, c["county"].strip(), c["project"].strip(), num(c["lots"]), st, step, days,
                num(c["homes_permitted"]), num(c["homes_sold"]), s25, s26, life, owner,
                {"yes": "Yes", "no": "No", "no HubSpot company": "No company"}.get(m["phone_on_record"], m["phone_on_record"]),
                len(ps), float(m["score"]) if m["score"] else None, 1 if c["key"] == m["key"] else 0, GROUP.get(m["group"], m["group"]),
            ])
    data = json.dumps(rows, separators=(",", ":")).replace("</", "<\\/")
    html = PAGE.replace("__DATA__", data).replace("__DATE__", a.date)
    out = os.path.join(run, "master-ranking-projects.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    nb = len({r[1] for r in rows})
    print(f"wrote {os.path.relpath(out, ROOT)}: {len(rows)} project rows, {nb} builders, {len(sold)} builders with sales by year")


PAGE = r'''<title>Master Ranking Projects</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Layout ("triage"): one title line, one filter bar, one dense grid. One field per cell, single-line rows, every column sortable. Dark-first, after the Six-Metro page. */
:root {
  --bg: #161a18; --surface: #1e2320; --raised: #252b28; --line: #333b37; --fg: #e6ece8; --muted: #9aa6a0; --faint: #6f7a75;
  --accent: #82d0aa; --accent-ink: #0f2a1d; --plat: #82d0aa; --plan: #e8c15a; --build: #9aa6a0; --bad: #e2703a;
  --display: "Space Grotesk", "Helvetica Neue", Arial, sans-serif; --body: "Inter", system-ui, -apple-system, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, monospace;
  color-scheme: dark;
}
@media (prefers-color-scheme: light) { :root:not([data-theme="dark"]) {
  --bg: #f4f6f4; --surface: #ffffff; --raised: #eef2ef; --line: #d6ddd8; --fg: #18201c; --muted: #56625c; --faint: #7f8a84;
  --accent: #237a52; --accent-ink: #ffffff; --plat: #237a52; --plan: #8a6200; --build: #56625c; --bad: #c4541f; color-scheme: light } }
:root[data-theme="light"] {
  --bg: #f4f6f4; --surface: #ffffff; --raised: #eef2ef; --line: #d6ddd8; --fg: #18201c; --muted: #56625c; --faint: #7f8a84;
  --accent: #237a52; --accent-ink: #ffffff; --plat: #237a52; --plan: #8a6200; --build: #56625c; --bad: #c4541f; color-scheme: light }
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
.chip:focus-visible, select:focus-visible, input:focus-visible, th button:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px }
.grid { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; overflow: auto; max-height: calc(100vh - 118px); min-height: 320px }
table { border-collapse: separate; border-spacing: 0; width: 100%; font-size: 12.5px; font-variant-numeric: tabular-nums }
th { position: sticky; top: 0; z-index: 2; background: var(--raised); border-bottom: 1px solid var(--line); padding: 0; text-align: left; white-space: nowrap }
th button { all: unset; display: block; width: 100%; box-sizing: border-box; padding: 5px 6px; cursor: pointer; font: 500 10.5px var(--mono); letter-spacing: .05em; text-transform: uppercase; color: var(--faint) }
th.num button { text-align: right }
th[aria-sort] button { color: var(--fg) }
th[aria-sort="ascending"] button::after { content: " \25B2" }
th[aria-sort="descending"] button::after { content: " \25BC" }
td { padding: 3px 6px; border-bottom: 1px solid var(--line); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 200px }
td.num { text-align: right; font-family: var(--mono); font-size: 12px }
td.z { color: var(--faint) }
tbody tr:hover td { background: var(--raised) }
td.b { font-weight: 600 }
tr.sub td.b, tr.sub td.rk { color: var(--faint); font-weight: 400 }
.s-plat { color: var(--plat); font-weight: 600 } .s-plan { color: var(--plan); font-weight: 600 } .s-build { color: var(--build) }
.bad { color: var(--bad); font-weight: 600 }
.foot { font-size: 11.5px; color: var(--faint); margin: 0 }
</style>

<div class="wrap">
  <div class="top">
    <h1>Master ranking<span>__DATE__</span></h1>
    <div class="stats" id="stats"></div>
  </div>
  <div class="filters" role="search">
    <span id="metros" style="display:contents"></span>
    <span class="sep"></span>
    <select id="f-group" aria-label="Filing group"></select>
    <select id="f-rows" aria-label="Rows"><option value="all">All projects</option><option value="lead">Top project per builder</option></select>
    <select id="f-stage" aria-label="Stage"></select>
    <select id="f-life" aria-label="Lifecycle stage"></select>
    <select id="f-owner" aria-label="Owner"></select>
    <select id="f-phone" aria-label="Phone on record"></select>
    <input type="search" id="q" placeholder="Search builder or project" aria-label="Search">
  </div>
  <div class="grid"><table>
    <thead><tr id="head"></tr></thead>
    <tbody id="rows"></tbody>
  </table></div>
  <p class="foot">Projects, units, stage, days, permits and homes sold: Keenan's sheet (copied 2026-11-27). Sold '25 and '26: Deeba's Mecklenburg County file, exact name matches only, closings through about Oct 2026. Lifecycle and owner: HubSpot export 2026-11-28. Phone: HubSpot __DATE__. A dash means not on record.</p>
</div>

<script>
const R = __DATA__;
// column index: 0 rank,1 builder,2 metro,3 county,4 project,5 units,6 stage,7 step,8 days,9 permitted,10 sold,11 s25,12 s26,13 life,14 owner,15 phone,16 projects,17 score,18 lead,19 group
const COLS = [[0,'#',1],[1,'Builder',0],[2,'Metro',0],[3,'County',0],[4,'Project',0],[5,'Units',1],[6,'Stage',0],[7,'Plan step',0],[8,'Days since filing',1],
  [9,'Permitted',1],[10,'Sold',1],[11,"Sold '25",1],[12,"Sold '26",1],[13,'Lifecycle',0],[14,'Owner',0],[15,'Phone',0],[16,'Projects',1],[17,'Score',1]];
const $ = id => document.getElementById(id);
const st = { metro: '', sort: 0, dir: 1 };
function uniq(i, rows) { const m = new Map(); for (const r of rows) { const v = r[i] == null || r[i] === '' ? '—' : r[i]; m.set(v, (m.get(v) || 0) + 1); } return [...m.entries()].sort((a, b) => b[1] - a[1]); }
function fill(sel, label, i) { sel.textContent = ''; sel.appendChild(new Option(label + ': all', '')); for (const [v, n] of uniq(i, R)) sel.appendChild(new Option(v + ' (' + n + ')', v)); }
fill($('f-stage'), 'Stage', 6); fill($('f-life'), 'Lifecycle', 13); fill($('f-owner'), 'Owner', 14); fill($('f-phone'), 'Phone', 15);
{ const g = $('f-group'); for (const v of ['Current', 'Older filing', 'No filing date']) g.appendChild(new Option(v, v)); g.appendChild(new Option('All groups', '')); g.value = 'Current'; }
const head = $('head');
COLS.forEach(([i, label, isNum], k) => { const th = document.createElement('th'); if (isNum) th.className = 'num'; const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
  b.addEventListener('click', () => { if (st.sort === k) st.dir = -st.dir; else { st.sort = k; st.dir = isNum && i !== 0 && i !== 8 ? -1 : 1; } render(); }); th.appendChild(b); head.appendChild(th); });
function base() { const g = $('f-group').value; return R.filter(r => !g || r[19] === g); }
function metros() { const box = $('metros'); box.textContent = ''; const rows = base(); const all = [['', new Set(rows.map(r => r[1])).size]];
  const m = new Map(); for (const r of rows) { if (!m.has(r[2])) m.set(r[2], new Set()); m.get(r[2]).add(r[1]); }
  for (const [k, v] of [...m.entries()].sort((a, b) => b[1].size - a[1].size)) all.push([k, v.size]);
  for (const [k, n] of all) { const c = document.createElement('button'); c.type = 'button'; c.className = 'chip'; c.setAttribute('aria-pressed', String(st.metro === k)); c.textContent = k || 'All metros';
    const s = document.createElement('span'); s.className = 'n'; s.textContent = n; c.appendChild(s); c.addEventListener('click', () => { st.metro = k; render(); }); box.appendChild(c); } }
function render() {
  metros();
  const q = $('q').value.trim().toLowerCase(), fs = $('f-stage').value, fl = $('f-life').value, fo = $('f-owner').value, fp = $('f-phone').value, lead = $('f-rows').value === 'lead';
  const eq = (v, f) => !f || (v == null || v === '' ? '—' : v) === f;
  let rows = base().filter(r => (!st.metro || r[2] === st.metro) && (!lead || r[18]) && eq(r[6], fs) && eq(r[13], fl) && eq(r[14], fo) && eq(r[15], fp) && (!q || (r[1] + ' ' + r[4]).toLowerCase().includes(q)));
  const [ci, , isNum] = COLS[st.sort];
  rows.sort((a, b) => { const x = a[ci], y = b[ci]; if (x == null && y == null) return a[0] - b[0] || b[18] - a[18]; if (x == null || x === '') return 1; if (y == null || y === '') return -1;
    const c = isNum ? x - y : String(x).localeCompare(String(y)); return c * st.dir || a[0] - b[0] || b[18] - a[18]; });
  [...head.children].forEach((th, k) => { if (k === st.sort) th.setAttribute('aria-sort', st.dir > 0 ? 'ascending' : 'descending'); else th.removeAttribute('aria-sort'); });
  const tb = $('rows'); tb.textContent = ''; const frag = document.createDocumentFragment();
  for (const r of rows) { const tr = document.createElement('tr'); if (!r[18]) tr.className = 'sub';
    for (const [i, , n] of COLS) { const td = document.createElement('td'); let v = r[i];
      if (v == null || v === '') { td.textContent = '—'; td.className = (n ? 'num ' : '') + 'z'; }
      else { td.textContent = i === 17 ? v.toFixed(3) : v; if (n) td.className = 'num'; if (!n) td.title = v; }
      if (i === 1) td.classList.add('b'); if (i === 0) td.classList.add('rk');
      if (i === 6) td.classList.add(v === 'Platted lots' ? 's-plat' : v === 'Plan filed' ? 's-plan' : 's-build');
      if ((i === 13 && v === 'Disqualified') || (i === 15 && v !== 'Yes')) td.classList.add(i === 13 ? 'bad' : 'z');
      tr.appendChild(td); }
    frag.appendChild(tr); }
  tb.appendChild(frag);
  const nb = new Set(rows.map(r => r[1])).size, units = rows.reduce((s, r) => s + (r[5] || 0), 0);
  const multi = (() => { const m = new Map(); for (const r of rows) m.set(r[1], (m.get(r[1]) || 0) + 1); return [...m.values()].filter(x => x > 1).length; })();
  const s = $('stats'); s.textContent = '';
  for (const [n, l] of [[nb, 'builders'], [rows.length, 'projects'], [units.toLocaleString('en-US'), 'units'], [multi, 'builders with 2+ shown']]) { const b = document.createElement('b'); b.textContent = n; s.appendChild(b); s.appendChild(document.createTextNode(' ' + l + '   ')); }
}
for (const id of ['f-group', 'f-rows', 'f-stage', 'f-life', 'f-owner', 'f-phone']) $(id).addEventListener('change', render);
$('q').addEventListener('input', render);
render();
</script>
'''

if __name__ == "__main__":
    main()
