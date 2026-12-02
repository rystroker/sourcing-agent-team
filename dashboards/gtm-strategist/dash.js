['meta', 'decisions', 'summary', 'flow', 'builders', 'plays', 'projects', 'fixes', 'rules'].forEach((part) => {
dash.loader('board_' + part, {
description: 'Takes the "' + part + '" part of the morning run’s board file (scripts/strategist_board.py).',
fn: ({answer}) => {
const v = answer && answer[part];
if (v === undefined) throw new Error('The board file has no "' + part + '" part.');
const rows = Array.isArray(v) ? v : [v];
return rows.map((r, i) => Object.assign({row_id: i + 1}, r));
},
});
});
dash.loader('hs_deals', {
description: 'One row per Builder Deal Pipeline record, with the Eastern date it entered New Submission, Capital Review and LOI Issued.',
fn: ({answer}) => {
if (answer && answer.error) throw new Error(typeof answer.error === 'string' ? answer.error : answer.error.message || 'HubSpot error');
const day = (iso) => (iso ? new Date(iso).toLocaleDateString('en-CA', {timeZone: 'America/New_York'}) : null);
const res = (answer && answer.results) || [];
return res.map((x) => {
let o = x && x.content;
if (typeof o === 'string') { try { o = JSON.parse(o); } catch (e) { o = null; } }
const p = (o && o.properties) || {};
return {
deal_id: String(p.hs_object_id || ''),
deal: (p.dealname || '').replace(/&amp;/g, '&'),
owner: p.hubspot_owner_id_formatted || p.hubspot_owner_id || 'No owner',
stage: p.dealstage_formatted || p.dealstage || '',
entered_submission: day(p.hs_v2_date_entered_1158225588_iso),
entered_capital_review: day(p.hs_v2_date_entered_1322133851_iso),
entered_loi: day(p.hs_v2_date_entered_1158225589_iso),
};
}).filter((r) => r.deal_id);
},
});
dash.calc('deals_mtd', {
title: 'Project submissions, Capital Review and Deals this month',
description: 'Builder Deal Pipeline records entering New Submission, Capital Review and LOI Issued in the current month (US Eastern), all owners and by rep.',
inputs: ['hs_deals'],
fn: (hs_deals) => {
const month = new Date().toLocaleDateString('en-CA', {timeZone: 'America/New_York'}).slice(0, 7);
const inMonth = (d) => !!d && d.slice(0, 7) === month;
const row = (rep, list) => ({
rep, month,
submissions: list.filter((r) => inMonth(r.entered_submission)).length,
capital_review: list.filter((r) => inMonth(r.entered_capital_review)).length,
deals: list.filter((r) => inMonth(r.entered_loi)).length,
});
return [row('All', hs_deals), row('Ben Conte', hs_deals.filter((r) => r.owner === 'Ben Conte')), row('Michael Lipman', hs_deals.filter((r) => r.owner === 'Michael Lipman'))];
},
});
(() => {
const G = window.GTM = {d: 0, rep: '', flow: '', late: false, none: false, flag: false, q: '', sel: null, prj: null};
const fmt = d3.format(',');
const blank = (v) => v === null || v === undefined || v === '';
const setHidden = (sel, h) => document.querySelectorAll(sel).forEach((x) => { x.hidden = h; });
const refresh = (...n) => n.forEach((x) => dash.draw(x));
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function ok(id) { const d = dash.data(id); return d.status === 'ok' && Array.isArray(d.data) ? d.data : null; }
function mk(node, src, field, where) { node.setAttribute('data-source', src); node.setAttribute('data-field', field); if (where) node.setAttribute('data-where', where); return node; }

dash.draw('asof', (b) => {
const m = ok('board_meta');
b.textContent = m && m[0] ? m[0].date : '—';
if (dash.data('board_meta').status !== 'loading') b.classList.remove('dash-skeleton');
});
dash.draw('dnum', (s) => {
const d = ok('board_decisions');
s.textContent = d ? (d.length ? 'Today’s decision ' + (G.d + 1) + ' of ' + d.length : 'No decision waiting today') : '';
document.querySelectorAll('#d-prev').forEach((x) => { x.disabled = !d || G.d <= 0; });
document.querySelectorAll('#d-next').forEach((x) => { x.disabled = !d || G.d >= d.length - 1; });
});
dash.draw('decision', (host) => {
const st = dash.data('board_decisions').status;
const d = ok('board_decisions');
if (st !== 'loading') host.classList.remove('dash-skeleton');
if (!d) { host.textContent = st === 'error' ? 'The decisions didn’t load. Check Sources.' : '—'; return; }
if (!d.length) { host.replaceChildren(el('p', 'muted', 'Nothing to decide today.')); return; }
G.d = Math.min(G.d, d.length - 1);
const x = d[G.d];
const w = 'row_id=' + x.row_id;
const f = document.createDocumentFragment();
f.append(mk(el('h2', null, x.title), 'board_decisions', 'title', w));
if (x.recommend) f.append(mk(el('p', 'rcm', x.recommend), 'board_decisions', 'recommend', w));
const dl = el('dl');
[['Evidence', 'evidence'], ['Changes my mind', 'changes_my_mind']].forEach(([l, k]) => {
if (!x[k]) return;
dl.append(el('dt', null, l), mk(el('dd', null, x[k]), 'board_decisions', k, w));
});
if (!x.evidence) dl.prepend(el('dt', null, 'Evidence'), el('dd', 'muted', 'Not recorded in today\u2019s note.'));
f.append(dl);
host.replaceChildren(f);
});
dash.draw('mtd', (b) => {
const d = dash.data('deals_mtd');
if (d.status === 'loading') return;
b.classList.remove('dash-skeleton');
const r = d.status === 'ok' && d.data ? d.data.find((x) => x.rep === (b.dataset.where || '').split('=')[1]) : null;
b.textContent = r ? fmt(r[b.dataset.field]) : (d.status === 'error' ? 'didn’t load' : '—');
});
dash.draw('cnt', (b) => {
const d = dash.data('board_summary');
if (d.status === 'loading') return;
b.classList.remove('dash-skeleton');
const r = ok('board_summary');
b.textContent = r && r[0] && !blank(r[0][b.dataset.field]) ? fmt(r[0][b.dataset.field]) : '—';
});
dash.draw('flow', (host) => {
const fl = ok('board_flow');
if (!fl) { host.textContent = dash.data('board_flow').status === 'error' ? 'The flow didn’t load.' : '—'; return; }
const live = ok('deals_mtd');
const all = live ? live.find((x) => x.rep === 'All') : null;
const steps = fl.map((s) => ({n: s.n, label: s.step, v: s.count, src: 'board_flow', field: 'count', where: 'row_id=' + s.row_id, filter: s.filter, source: s.source}));
[['Project submissions this month', 'submissions'], ['Capital Review this month', 'capital_review'], ['Deals (LOI Issued) this month', 'deals']].forEach(([l, k], i) => {
steps.push({n: fl.length + i + 1, label: l, v: all ? all[k] : null, src: 'deals_mtd', field: k, where: 'rep=All', live: true});
});
let narrow = null, low = Infinity;
steps.forEach((s, i) => {
if (i === 0 || s.live || steps[i - 1].live || s.filter === 'rough') return;
const p = steps[i - 1].v;
if (p > 0 && s.v != null) { s.rate = s.v / p; if (s.rate < low) { low = s.rate; narrow = s.n; } }
});
const f = document.createDocumentFragment();
steps.forEach((s) => {
const b = el('button', 'fs' + (s.live ? ' live' : '') + (s.n === narrow ? ' narrow' : ''));
b.type = 'button';
if (!s.filter) b.disabled = true;
b.setAttribute('aria-pressed', String(!!s.filter && G.flow === s.filter));
b.title = s.source ? 'Source: ' + s.source : 'Source: HubSpot, live';
const v = mk(el('span', 'v', s.v == null ? '—' : fmt(s.v)), s.src, s.field, s.where);
b.append(v, el('span', 'l', s.n + '. ' + s.label));
if (s.rate != null) b.append(el('span', 'r', d3.format('.0%')(s.rate) + ' of step ' + (s.n - 1) + (s.n === narrow ? ' · lowest' : '')));
if (s.filter) b.addEventListener('click', () => { G.flow = G.flow === s.filter ? '' : s.filter; refresh('flow', 'bgrid', 'bcount'); });
f.append(b);
});
host.replaceChildren(f);
});
function rows() {
const d = ok('board_builders');
if (!d) return null;
const q = G.q.trim().toLowerCase();
return d.filter((r) => (G.rep === '' || (G.rep === '-' ? !r.rep : r.rep === G.rep))
&& (!G.flow || (G.flow === 'window' ? r.in_window : G.flow === 'rough' ? !!r.rep : G.flow === 'touched' ? r.touches > 0 : G.flow === 'replied' ? r.replied : true))
&& (!G.late || r.overdue_steps > 0)
&& (!G.none || r.no_touch_yet)
&& (!G.flag || !blank(r.flags))
&& (!q || [r.builder, r.lead_project, r.metro].some((v) => v && String(v).toLowerCase().includes(q))));
}
dash.draw('bcount', (s) => {
const r = rows(); const d = ok('board_builders');
s.textContent = r ? fmt(r.length) + ' / ' + fmt(d.length) : '';
});
dash.draw('bgrid', (host) => {
const st = dash.data('board_builders').status;
setHidden('#grid-error', st !== 'error');
const r = rows();
if (!r) { if (st !== 'loading') host.classList.remove('dash-skeleton'); host.textContent = '—'; return; }
host.classList.remove('dash-skeleton');
window.BXGrid.render(host, {
id: 'g', group: 'g', inline: false, rows: r, source: 'board_builders', rowKey: 'builder', ctl: true, filterRow: true,
defaultSort: [{k: 'days_late', dir: 'desc'}, {k: 'touches', dir: 'asc'}, {k: 'rank', dir: 'asc'}],
selKey: G.sel,
onRow: (row) => {
G.sel = row.builder; G.prj = null; refresh('bgrid', 'rec', 'prj');
if (window.innerWidth < 860) document.querySelectorAll('#detail').forEach((x) => x.scrollIntoView({block: 'start', behavior: 'smooth'}));
},
redraw: () => refresh('bgrid', 'bcount'),
});
});
dash.draw('colpick', (host) => {
const box = host.closest('.colpick');
if (box && box.hidden) return;
window.BXGrid.picker(host, 'g', 'g', false, () => refresh('bgrid'));
});
dash.draw('rec', (host) => {
const d = ok('board_builders');
const b = d && G.sel != null ? d.find((x) => x.builder === G.sel) : null;
setHidden('#rec-empty', !!b);
if (!b) { host.replaceChildren(); return; }
const w = 'builder=' + encodeURIComponent(b.builder).replace(/%20/g, ' ');
const f = document.createDocumentFragment();
const eb = el('div', 'eyebrow');
eb.append(el('span', 'pill', b.flow_stage), el('span', 'muted', [b.rep || 'Not in a Rough', b.arm, b.metro].filter(Boolean).join(' · ')));
const back = el('button', 'btn sm', '\u2191 Back to the list'); back.type = 'button';
back.addEventListener('click', () => document.querySelectorAll('#builders').forEach((x) => x.scrollIntoView({block: 'start', behavior: 'smooth'})));
f.append(back, eb, mk(el('h3', null, b.builder), 'board_builders', 'builder', w));
if (b.why) f.append(mk(el('p', 'callout', b.why), 'board_builders', 'why', w));
if (b.flags) f.append(mk(el('p', 'callout', 'Flags: ' + b.flags), 'board_builders', 'flags', w));
const dl = el('dl', 'kv');
[['Loop status', 'loop_status'], ['Lead project', 'lead_project'], ['Filing', 'filing'], ['Filed', 'filed'], ['Call window', 'call_window'], ['Loan screen', 'loan_screen'],
['Lifecycle', 'lifecycle'], ['HubSpot owner', 'owner'], ['Last touch', 'last_touch'], ['Touches', 'touches'], ['Calls', 'calls'], ['Emails', 'emails']].forEach(([l, k]) => {
if (blank(b[k])) return;
dl.append(el('dt', null, l), mk(el('dd', null, String(b[k])), 'board_builders', k, w));
});
if (/^https?:\/\//.test(String(b.hubspot_url || ''))) {
const a = el('a', 'ext', 'Open in HubSpot ↗'); a.href = b.hubspot_url; a.target = '_blank'; a.rel = 'noopener';
const dd = el('dd'); dd.append(a); dl.append(el('dt', null, 'HubSpot'), dd);
}
f.append(dl);
const pl = (ok('board_plays') || []).filter((p) => p.builder === b.builder);
if (pl.length) {
f.append(el('h4', null, 'The Loop'));
const t = el('table', 'mini'); t.setAttribute('data-source', 'board_plays');
const hr = el('tr'); ['Step', 'Due', 'Done', 'Status'].forEach((x) => hr.append(el('th', null, x)));
const th = el('thead'); th.append(hr); t.append(th);
const tb = el('tbody');
pl.sort((a, c) => a.step - c.step).forEach((p) => {
const tr = el('tr');
const sc = el('td'); const pi = el('span', 'pill ' + (p.status === 'overdue' ? 'p-overdue' : /done/.test(p.status) ? 'p-done' : p.status === 'control' ? 'p-control' : ''), p.status + (p.days_late ? ' · ' + p.days_late + 'd late' : '')); sc.append(pi);
tr.append(el('td', null, p.label.replace(/^Step \d of 6: /, p.step + '. ')), el('td', null, p.due), el('td', null, p.done || '—'), sc);
tb.append(tr);
});
t.append(tb); f.append(t);
if (b.arm === 'Control') f.append(el('p', 'note', 'Control arm: the rep works this builder as usual; Loop steps are shown for timing only.'));
}
host.replaceChildren(f);
});
dash.draw('prj', (host) => {
const b = G.sel;
const all = ok('board_projects');
const mine = b && all ? all.filter((p) => p.builder === b) : [];
setHidden('#prj-empty', !!(b && mine.length));
if (!b || !mine.length) { host.replaceChildren(); if (b && all) host.append(el('p', 'muted', 'No projects for this builder on today’s Call List.')); return; }
const f = document.createDocumentFragment();
f.append(el('h4', null, 'Its projects on the Call List'));
const t = el('table', 'mini'); t.setAttribute('data-source', 'board_projects');
const hr = el('tr'); [['Project', ''], ['Filing', ''], ['Stage', ''], ['Days', 'num'], ['Lots', 'num']].forEach(([x, c]) => hr.append(el('th', c, x)));
const th = el('thead'); th.append(hr); t.append(th);
const tb = el('tbody');
mine.forEach((p) => {
const tr = el('tr', G.prj === p.row_id ? 'cur' : '');
tr.style.cursor = 'pointer'; tr.tabIndex = 0;
tr.append(el('td', null, p.project + (p.lead ? ' (lead)' : '')), el('td', null, p.filing), el('td', null, p.stage),
el('td', 'num', blank(p.days_since_filed) ? '' : fmt(p.days_since_filed)), el('td', 'num', blank(p.lots) ? '' : fmt(p.lots)));
const pick = () => { G.prj = G.prj === p.row_id ? null : p.row_id; refresh('prj'); };
tr.addEventListener('click', pick);
tr.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); pick(); } });
tb.append(tr);
});
t.append(tb); f.append(t);
const cur = mine.find((p) => p.row_id === G.prj);
f.append(cur ? mk(el('p', 'callout', cur.detail), 'board_projects', 'detail', 'row_id=' + cur.row_id) : el('p', 'note', 'Click a project for its full line from the Call List.'));
host.replaceChildren(f);
});
dash.draw('fixes', (host) => {
const fx = ok('board_fixes');
if (!fx) { host.textContent = dash.data('board_fixes').status === 'error' ? 'The fix list didn’t load.' : '—'; return; }
const ORDER = ['Ryan Stroker', 'Ron Kolias', 'Keenan Meyer', "Gavin O'Hara"];
const rank = (o) => { const i = ORDER.indexOf(o); return i < 0 ? 9 : i; };
const list = fx.slice().sort((a, b) => rank(a.owner) - rank(b.owner) || String(a.owner).localeCompare(String(b.owner)) || (b.urgent ? 1 : 0) - (a.urgent ? 1 : 0));
const t = el('table', 'mini'); t.setAttribute('data-source', 'board_fixes'); t.setAttribute('data-row-key', 'row_id');
const hr = el('tr');
[['Owner', 'owner'], ['Item', 'item'], ['What to do', 'what'], ['Why', 'why']].forEach(([x, k]) => { const h = el('th', null, x); h.setAttribute('data-field', k); hr.append(h); });
const th = el('thead'); th.append(hr); t.append(th);
const tb = el('tbody');
list.forEach((r) => {
const tr = el('tr'); tr.setAttribute('data-key', String(r.row_id));
const o = el('td', null, r.owner);
if (r.urgent) { o.append(document.createTextNode(' ')); o.append(el('span', 'pill urgent', 'urgent')); }
tr.append(o, el('td', null, r.item), el('td', null, r.what), el('td', null, r.why));
tb.append(tr);
});
t.append(tb);
host.replaceChildren(t);
});
dash.draw('rules', (dl) => {
const r = ok('board_rules');
if (!r) { dl.replaceChildren(); return; }
const f = document.createDocumentFragment();
r.forEach((x) => { f.append(el('dt', null, x.rule), mk(el('dd', null, x.value + (x.since ? ' (since ' + x.since + ')' : '')), 'board_rules', 'value', 'row_id=' + x.row_id)); });
dl.replaceChildren(f);
});

const step = (by) => { G.d = Math.max(0, G.d + by); refresh('decision', 'dnum'); };
document.querySelectorAll('#d-prev').forEach((b) => b.addEventListener('click', () => step(-1)));
document.querySelectorAll('#d-next').forEach((b) => b.addEventListener('click', () => step(1)));
document.querySelectorAll('#reps .chip').forEach((chip) => chip.addEventListener('click', () => {
G.rep = chip.dataset.rep || '';
document.querySelectorAll('#reps .chip').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
refresh('bgrid', 'bcount');
}));
document.querySelectorAll('#f-late').forEach((x) => x.addEventListener('change', () => { G.late = x.checked; refresh('bgrid', 'bcount'); }));
document.querySelectorAll('#f-none').forEach((x) => x.addEventListener('change', () => { G.none = x.checked; refresh('bgrid', 'bcount'); }));
document.querySelectorAll('#f-flag').forEach((x) => x.addEventListener('change', () => { G.flag = x.checked; refresh('bgrid', 'bcount'); }));
let qt = null;
document.querySelectorAll('#f-q').forEach((x) => x.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { G.q = x.value; refresh('bgrid', 'bcount'); }, 200); }));
document.querySelectorAll('#f-reset').forEach((b) => b.addEventListener('click', () => {
Object.assign(G, {rep: '', flow: '', late: false, none: false, flag: false, q: ''});
document.querySelectorAll('#reps .chip').forEach((c) => c.setAttribute('aria-pressed', String(!c.dataset.rep)));
document.querySelectorAll('#f-late, #f-none, #f-flag').forEach((x) => { x.checked = false; });
document.querySelectorAll('#f-q').forEach((x) => { x.value = ''; });
refresh('bgrid', 'bcount', 'flow');
}));
document.querySelectorAll('[data-colbtn]').forEach((btn) => btn.addEventListener('click', (e) => {
e.stopPropagation();
document.querySelectorAll('.colpick[data-grid="g"]').forEach((box) => { box.hidden = !box.hidden; btn.setAttribute('aria-expanded', String(!box.hidden)); });
refresh('colpick');
}));
document.querySelectorAll('.colpick').forEach((box) => {
box.addEventListener('click', (e) => e.stopPropagation());
box.querySelectorAll('[data-cp]').forEach((b) => b.addEventListener('click', () => {
const a = b.dataset.cp;
if (a === 'all') window.BXGrid.showAll('g');
else if (a === 'def') window.BXGrid.defaults('g');
else if (a === 'close') { box.hidden = true; document.querySelectorAll('[data-colbtn]').forEach((x) => x.setAttribute('aria-expanded', 'false')); }
refresh('colpick', 'bgrid');
}));
box.querySelectorAll('.cp-q').forEach((inp) => inp.addEventListener('input', () => { window.BXGrid.state('g', 'g', false).find = inp.value; refresh('colpick'); }));
});
document.querySelectorAll('.bx').forEach((root) => root.addEventListener('click', () => {
document.querySelectorAll('.colpick').forEach((box) => { box.hidden = true; });
document.querySelectorAll('[data-colbtn]').forEach((x) => x.setAttribute('aria-expanded', 'false'));
}));
document.querySelectorAll('[data-resetgrid]').forEach((btn) => btn.addEventListener('click', () => { window.BXGrid.reset('g'); refresh('bgrid', 'colpick'); }));
})();
