dash.calc('stalled', {
title: 'Stalled projects',
description: 'Each stalled project with where it stopped (by % of lots sold), what is left, and its HubSpot match (High and Medium only).',
inputs: ['projects', 'hubspot_matches'],
fn: (projects, hubspot_matches) => {
const num = (v) => (v === null || v === undefined || v === '' ? null : +v);
const addMonths = (d, n) => {
if (!d) return null;
let y = +d.slice(0, 4), m = +d.slice(5, 7) - 1 + n;
y += Math.floor(m / 12); m = ((m % 12) + 12) % 12;
return y + '-' + String(m + 1).padStart(2, '0') + d.slice(7);
};
const hs = new Map(hubspot_matches.map((h) => [h.builder, h]));
const ST = {'13': 'GA', '37': 'NC', '45': 'SC', '48': 'TX'};
const stalledBy = new Map();
projects.forEach((p) => { if (p.stage === 'Stalled') stalledBy.set(p.builder, (stalledBy.get(p.builder) || 0) + 1); });
return projects.filter((p) => p.stage === 'Stalled').map((p) => {
const lots = num(p.lots), sold = num(p.homes_sold) ?? 0, perm = num(p.homes_permitted) ?? 0;
const m = num(p.months_in_stage);
const salesOnly = /stage from sales/.test(p.note || '');
const pct = lots ? sold / lots : null;
const base = pct == null ? null : pct < 0.25 ? 'Stopped early' : pct < 0.75 ? 'Stopped midway' : 'Last few lots';
const started = Math.max(perm, sold);
const h = hs.get(p.builder) || {};
const ok = h.match_confidence === 'High' || h.match_confidence === 'Medium';
const state = ST[String(p.site_code || '').slice(2, 4)] || null;
const addr = p.address ? String(p.address).trim() : '';
const full = addr ? (/\b(TX|NC|SC|GA)\b/.test(addr) ? addr : addr + ', ' + (p.county ? p.county + ' County, ' : '') + (state || '')) : '';
return {
sheet_row: p.sheet_row,
project: p.project,
builder: p.builder,
acres: num(p.acres),
county: p.county,
state,
address: addr || 'not on record',
site_address: addr || 'not on record',
map_url: full ? 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(full) : null,
metro: p.metro,
stopped_at: base == null ? null : base + (salesOnly ? ' *' : ''),
stop_group: base,
sales_only: salesOnly,
months_quiet: m == null ? null : Math.round((m + 12) * 10) / 10,
last_activity: addMonths(p.entered_stage_on, -12),
entered_stage_on: p.entered_stage_on,
built_out_by: addMonths(p.entered_stage_on, 24),
lots,
homes_started: started,
homes_sold: sold,
homes_permitted: salesOnly ? 'not on record' : perm,
pct_sold: pct == null ? null : Math.round(pct * 1000) / 1000,
lots_not_started: salesOnly ? 'not on record' : (lots == null ? null : Math.max(lots - started, 0)),
unsold_homes: salesOnly ? 'not on record' : Math.max(perm - sold, 0),
hubspot_company: ok ? h.hubspot_company : null,
hubspot_url: ok ? h.hubspot_url : null,
hubspot_status: ok ? h.hubspot_status : (h.match_confidence === 'Low' ? 'Unconfirmed match' : 'Not in HubSpot'),
hubspot_owner: ok ? (h.hubspot_owner || 'No owner') : null,
hubspot_last_contacted: ok ? (h.hubspot_last_contacted || 'not logged') : null,
match_confidence: h.match_confidence || 'No match',
builder_stalled: stalledBy.get(p.builder) || 0,
builder_projects_in_list: num(p.builder_projects_in_list),
builder_entity: p.builder_entity,
style: p.style,
site_code: p.site_code,
note: p.note,
};
});
},
});
dash.calc('stalled_summary', {
title: 'Stalled project counts',
description: 'Counts for the header: projects, builders, projects by where they stopped, lots never started and unsold homes (permit-data rows only), and sales-only rows.',
inputs: ['stalled'],
fn: (stalled) => {
const perm = stalled.filter((r) => !r.sales_only);
return [{
projects: stalled.length,
builders: new Set(stalled.map((r) => r.builder)).size,
early: stalled.filter((r) => r.stop_group === 'Stopped early').length,
midway: stalled.filter((r) => r.stop_group === 'Stopped midway').length,
last_few: stalled.filter((r) => r.stop_group === 'Last few lots').length,
lots_not_started: perm.reduce((a, r) => a + (+r.lots_not_started || 0), 0),
unsold_homes: perm.reduce((a, r) => a + (+r.unsold_homes || 0), 0),
sales_only: stalled.length - perm.length,
}];
},
});
(() => {
const SP = window.SP = {metro: '', stop: '', hs: '', perm: false, q: '', sel: null, builder: null};
const W = (k) => window.BXGrid.words(k);
const fmt = d3.format(',');
const f1 = d3.format(',.1f');
const pctf = d3.format('.0%');
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const mon = (d) => (d ? MON[+d.slice(5, 7) - 1] + ' ' + d.slice(0, 4) : 'not on record');
const blank = (v) => v === null || v === undefined || v === '';
const isNum = (v) => typeof v === 'number';
const setHidden = (sel, h) => document.querySelectorAll(sel).forEach((el) => { el.hidden = h; });
const refresh = (...n) => n.forEach((x) => dash.draw(x));
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function mark(node, src, field, row) {
node.setAttribute('data-source', src); node.setAttribute('data-field', field); node.setAttribute('data-where', 'sheet_row=' + row);
return node;
}
function rows() {
const d = dash.data('stalled');
if (d.status !== 'ok' || !Array.isArray(d.data)) return null;
const q = SP.q.trim().toLowerCase();
return d.data.filter((r) => (!SP.metro || r.metro === SP.metro)
&& (!SP.stop || r.stop_group === SP.stop)
&& (!SP.hs || (SP.hs === 'matched' ? !!r.hubspot_company : r.hubspot_status === SP.hs))
&& (!SP.perm || !r.sales_only)
&& (!SP.builder || r.builder === SP.builder)
&& (!q || [r.project, r.builder, r.county, r.hubspot_company, r.builder_entity].some((v) => v && String(v).toLowerCase().includes(q))));
}
dash.draw('sum', (b) => {
const d = dash.data('stalled_summary');
if (d.status !== 'ok' || !d.data || !d.data[0]) { b.textContent = '—'; return; }
const v = d.data[0][b.dataset.field];
b.textContent = isNum(v) ? fmt(v) : '—';
b.classList.remove('dash-skeleton');
});
dash.draw('scount', (s) => {
const r = rows();
const d = dash.data('stalled');
if (!r) { s.textContent = ''; return; }
s.textContent = fmt(r.length) + ' / ' + fmt(d.data.length) + (SP.builder ? ' · ' + SP.builder + ' only (Reset filters to clear)' : '');
});
dash.draw('sgrid', (host) => {
const d = dash.data('stalled');
setHidden('#sgrid-error', d.status !== 'error');
const r = rows();
if (!r) { host.replaceChildren(); host.textContent = '—'; return; }
host.classList.remove('dash-skeleton');
window.BXGrid.render(host, {
id: 's', group: 's', inline: false, rows: r, source: 'stalled', rowKey: 'sheet_row', ctl: true, filterRow: true,
defaultSort: [{k: 'stopped_at', dir: 'asc'}, {k: 'months_quiet', dir: 'asc'}],
selKey: SP.sel,
onRow: (row) => { SP.sel = row.sheet_row; refresh('sgrid', 'rec', 'bld'); },
redraw: () => refresh('sgrid', 'scount'),
});
});
dash.draw('colpick', (host) => {
const box = host.closest('.colpick');
if (box && box.hidden) return;
window.BXGrid.picker(host, 's', 's', false, () => refresh('sgrid'));
});
function current() {
const d = dash.data('stalled');
if (d.status !== 'ok' || SP.sel == null) return null;
return d.data.find((x) => x.sheet_row === SP.sel) || null;
}
dash.draw('rec', (host) => {
const p = current();
setHidden('#rec-empty', !!p);
if (!p) { host.replaceChildren(); return; }
const row = p.sheet_row;
const f = document.createDocumentFragment();
const eb = el('div', 'eyebrow');
const so = el('span', 'pill so-' + String(p.stop_group || '').toLowerCase().replace(/[^a-z]+/g, '-'), p.stopped_at || '');
mark(so, 'stalled', 'stopped_at', row);
const cty = el('span', 'muted', [p.county, p.metro].filter(Boolean).join(' · '));
eb.append(so, cty);
const h = el('h3', null, p.project || ''); mark(h, 'stalled', 'project', row);
f.append(eb, h);
const lots = p.lots || 0;
const bar = el('div', 'bar'); bar.setAttribute('role', 'img');
const key = el('div', 'bar-key');
const seg = (cls, n, label, field) => {
if (!n || !lots) return;
const s = el('span', cls); s.style.width = (100 * n / lots) + '%'; bar.append(s);
const k = el('span'); const i = el('i', cls); const t = el('b', null, fmt(n)); if (field) mark(t, 'stalled', field, row);
k.append(i, t, document.createTextNode(' ' + label)); key.append(k);
};
seg('b-sold', p.homes_sold, 'sold', 'homes_sold');
if (p.sales_only) {
seg('b-unk', lots - p.homes_sold, 'not sold (permits not on record)', null);
bar.setAttribute('aria-label', fmt(p.homes_sold) + ' of ' + fmt(lots) + ' lots sold; permits not on record');
} else {
seg('b-unsold', p.unsold_homes, 'started, not sold', 'unsold_homes');
seg('b-open', p.lots_not_started, 'never started', 'lots_not_started');
bar.setAttribute('aria-label', fmt(p.homes_sold) + ' sold, ' + fmt(p.unsold_homes) + ' started not sold, ' + fmt(p.lots_not_started) + ' never started, of ' + fmt(lots) + ' lots');
}
f.append(bar, key);
let read = fmt(p.homes_started) + ' of ' + fmt(lots) + ' lots started, ' + fmt(p.homes_sold) + ' sold (' + pctf(p.pct_sold || 0) + ')';
read += p.sales_only ? '. This county publishes few permits, so started is read from sales.' : '; ' + fmt(p.unsold_homes) + ' started homes unsold and ' + fmt(p.lots_not_started) + ' lots never started.';
read += ' Last permit or sale about ' + mon(p.last_activity) + ', ' + f1(p.months_quiet) + ' months quiet. The lead data calls it Built out if nothing happens by ' + mon(p.built_out_by) + '.';
const c = el('p', 'callout', read);
f.append(c);
const dl = el('dl', 'kv');
[['Acres', 'acres', (v) => d3.format(',.2f')(v)], ['Lots', 'lots', fmt], ['Permitted', 'homes_permitted', (v) => (isNum(v) ? fmt(v) : v)],
['Sold', 'homes_sold', fmt], ['Last permit/sale', 'last_activity', mon], ['Stalled since', 'entered_stage_on', mon],
['State', 'state', String], ['Address', 'address', String], ['Style', 'style', String], ['Site code', 'site_code', String], ['Builder entity', 'builder_entity', String],
['Note', 'note', String], ['Sheet row', 'sheet_row', String]].forEach(([lab, k, fn]) => {
const v = p[k];
if (blank(v)) return;
const dt = el('dt', null, lab); const dd = el('dd', null, fn(v)); mark(dd, 'stalled', k, row);
dl.append(dt, dd);
});
if (/^https:\/\//.test(String(p.map_url || ''))) {
const a = el('a', 'ext', 'Open in Google Maps ↗'); a.href = p.map_url; a.target = '_blank'; a.rel = 'noopener';
const dd = el('dd'); dd.append(a); mark(dd, 'stalled', 'map_url', row); dl.append(el('dt', null, 'Map'), dd);
}
f.append(dl);
f.append(el('p', 'note', 'Source: Lead data (Master Leads), Projects & land row ' + row + ', as of 24 Nov 2026.'));
host.replaceChildren(f);
});
dash.draw('bld', (host) => {
const p = current();
setHidden('#bld-empty', !!p);
if (!p) { host.replaceChildren(); return; }
const pd = dash.data('projects');
const row = p.sheet_row;
const f = document.createDocumentFragment();
f.append(el('h4', null, 'Builder behind it'));
const h = el('h3', null, p.builder); mark(h, 'stalled', 'builder', row);
f.append(h);
const dl = el('dl', 'kv');
const add = (lab, k, node) => { const dt = el('dt', null, lab); const dd = node || el('dd', null, String(p[k])); if (!node) mark(dd, 'stalled', k, row); dl.append(dt, dd); };
if (p.builder_entity) add('Entity', 'builder_entity');
if (p.hubspot_company) {
const dd = el('dd');
if (/^https?:\/\//.test(String(p.hubspot_url || ''))) {
const a = el('a', 'ext', p.hubspot_company + ' ↗'); a.href = p.hubspot_url; a.target = '_blank'; a.rel = 'noopener';
dd.append(a);
} else dd.textContent = p.hubspot_company;
mark(dd, 'stalled', 'hubspot_company', row);
add('HubSpot company', null, dd);
add('Lifecycle', 'hubspot_status'); add('Owner', 'hubspot_owner'); add('Last contacted', 'hubspot_last_contacted'); add('Match', 'match_confidence');
} else {
add('HubSpot', 'hubspot_status');
}
f.append(dl);
const btn = el('button', 'btn sm', SP.builder ? 'Show all builders' : 'Show only this builder’s stalled projects');
btn.type = 'button';
btn.addEventListener('click', (e) => { e.stopPropagation(); SP.builder = SP.builder ? null : p.builder; refresh('sgrid', 'scount', 'bld'); });
const wrap = el('p'); wrap.style.margin = '10px 0 0'; wrap.append(btn); f.append(wrap);
f.append(el('h4', null, 'Its projects on the sheet'));
if (pd.status !== 'ok') { f.append(el('p', 'muted', '—')); host.replaceChildren(f); return; }
const SHORT = {'Land, not yet subdivided': 'Land', 'Lots planned or platted, no homes started': 'Lots ready', 'Building homes': 'Building', 'Stalled': 'Stalled', 'Sold out': 'Sold out', 'Built out (inactive 3+ yrs)': 'Built out'};
const ORDER = ['Stalled', 'Building', 'Lots ready', 'Land', 'Sold out', 'Built out'];
const mine = pd.data.filter((x) => x.builder === p.builder)
.sort((a, b) => ORDER.indexOf(SHORT[a.stage] || a.stage) - ORDER.indexOf(SHORT[b.stage] || b.stage) || String(a.project).localeCompare(String(b.project)));
const t = el('table', 'mini');
t.setAttribute('data-source', 'projects');
const hr = el('tr');
[['Project', ''], ['Stage', ''], ['Lots', 'num'], ['Sold', 'num'], ['Stage started', '']].forEach(([x, c]) => hr.append(el('th', c, x)));
const th = el('thead'); th.append(hr); t.append(th);
const tb = el('tbody');
mine.forEach((x) => {
const tr = el('tr', x.sheet_row === row ? 'cur' : '');
const st = SHORT[x.stage] || x.stage;
const c1 = el('td', null, x.project || ''); mark(c1, 'projects', 'project', x.sheet_row);
const c2 = el('td'); const pl = el('span', 'pill st-' + String(st).toLowerCase().replace(/[^a-z]+/g, '-'), st); c2.append(pl); mark(c2, 'projects', 'stage', x.sheet_row);
const c3 = el('td', 'num', blank(x.lots) ? '' : fmt(x.lots));
const c4 = el('td', 'num', blank(x.homes_sold) ? '' : fmt(x.homes_sold));
const c5 = el('td', null, x.entered_stage_on || 'not on record');
tr.append(c1, c2, c3, c4, c5); tb.append(tr);
});
t.append(tb); f.append(t);
f.append(el('p', 'draft', 'Draft for Ryan: how to work a stalled project, and whether it is a reason to call, is not yet decided.'));
host.replaceChildren(f);
});
document.querySelectorAll('#metros .chip').forEach((chip) => chip.addEventListener('click', () => {
SP.metro = chip.dataset.metro || '';
document.querySelectorAll('#metros .chip').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
refresh('sgrid', 'scount');
}));
const bind = (sel, ev, fn) => document.querySelectorAll(sel).forEach((x) => x.addEventListener(ev, () => { fn(x); refresh('sgrid', 'scount'); }));
bind('#f-stop', 'change', (x) => { SP.stop = x.value; });
bind('#f-hs', 'change', (x) => { SP.hs = x.value; });
bind('#f-perm', 'change', (x) => { SP.perm = x.checked; });
let qt = null;
document.querySelectorAll('#f-q').forEach((x) => x.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { SP.q = x.value; refresh('sgrid', 'scount'); }, 200); }));
document.querySelectorAll('#f-reset').forEach((b) => b.addEventListener('click', () => {
Object.assign(SP, {metro: '', stop: '', hs: '', perm: false, q: '', builder: null});
document.querySelectorAll('#metros .chip').forEach((c) => c.setAttribute('aria-pressed', String(!c.dataset.metro)));
document.querySelectorAll('#f-stop, #f-hs, #f-q').forEach((x) => { x.value = ''; });
document.querySelectorAll('#f-perm').forEach((x) => { x.checked = false; });
refresh('sgrid', 'scount', 'bld');
}));
document.querySelectorAll('[data-colbtn]').forEach((btn) => btn.addEventListener('click', (e) => {
e.stopPropagation();
document.querySelectorAll('.colpick[data-grid="s"]').forEach((box) => { box.hidden = !box.hidden; btn.setAttribute('aria-expanded', String(!box.hidden)); });
refresh('colpick');
}));
document.querySelectorAll('.colpick').forEach((box) => {
box.addEventListener('click', (e) => e.stopPropagation());
box.querySelectorAll('[data-cp]').forEach((b) => b.addEventListener('click', () => {
const a = b.dataset.cp;
if (a === 'all') window.BXGrid.showAll('s');
else if (a === 'def') window.BXGrid.defaults('s');
else if (a === 'close') { box.hidden = true; document.querySelectorAll('[data-colbtn]').forEach((x) => x.setAttribute('aria-expanded', 'false')); }
refresh('colpick', 'sgrid');
}));
box.querySelectorAll('.cp-q').forEach((inp) => inp.addEventListener('input', () => { window.BXGrid.state('s', 's', false).find = inp.value; refresh('colpick'); }));
});
document.querySelectorAll('.bx').forEach((root) => root.addEventListener('click', () => {
document.querySelectorAll('.colpick').forEach((box) => { box.hidden = true; });
document.querySelectorAll('[data-colbtn]').forEach((x) => x.setAttribute('aria-expanded', 'false'));
}));
document.querySelectorAll('[data-resetgrid]').forEach((btn) => btn.addEventListener('click', () => { window.BXGrid.reset('s'); refresh('sgrid', 'colpick'); }));
})();
