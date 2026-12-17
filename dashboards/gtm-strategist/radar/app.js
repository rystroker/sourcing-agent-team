(() => {
const BX = window.BX = {
metro: '', hs: '', owner: '', conf: '', stage: '', age: '', inv: true, excl: false, q: '', hideSold: true, group: true,
view: 'b', liveOpen: null, sel: null, open: null, selStage: null, selProject: null, tab: 'sel', paneOpen: false, anim: null, anchor: null, closeT: null,
};
const STAGES = ['Land', 'Lots ready', 'Building', 'Stalled', 'Built out', 'Sold out'];
const COLLAPSED = ['Built out', 'Sold out'];
const ACTIVE = new Set(['Land', 'Lots ready', 'Building', 'Stalled']);
const AGES = [['0–3 mo', 'a3'], ['3–6 mo', 'a6'], ['6–12 mo', 'a12'], ['1–2 yrs', 'a24'], ['2+ yrs', 'aold'], ['Date unknown', 'aunk']];
const OPEN = ['1 - Known', '2 - Sales Ready', '3 - Working', '4 - Engaged', '5 - Pipeline'];
const W = (k) => window.BXGrid.words(k);
const fmt = d3.format(',');
const f1 = d3.format(',.1f');
const blank = (v) => v === null || v === undefined || v === '';
const slug = (v) => String(v).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const calm = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
const gbox = () => document.querySelector('[data-draw="bgrid"]');
function span(cls, text) { const s = document.createElement('span'); s.className = cls; if (text != null) s.textContent = text; return s; }
function div(cls) { const d = document.createElement('div'); d.className = cls; return d; }
const cache = {};
function model() {
const ids = ['projects', 'builders', 'hubspot_matches', 'project_view', 'builder_view'];
const ds = ids.map((id) => dash.data(id));
const bad = ds.find((d) => d.status !== 'ok');
if (bad) return {status: ds.some((d) => d.status === 'error') ? 'error' : bad.status};
if (ids.every((id, i) => cache[id] === ds[i].data) && cache.m) return cache.m;
const [P, B, H, PV, BV] = ds.map((d) => d.data);
const pv = new Map(PV.map((r) => [r.sheet_row, r]));
const projects = P.map((p) => Object.assign({}, p, pv.get(p.sheet_row) || {}));
const byBuilder = d3.group(projects, (p) => p.builder);
const bt = new Map(B.map((b) => [b.builder, b]));
const ht = new Map(H.map((h) => [h.builder, h]));
const builders = BV.map((v) => {
const row = Object.assign({}, bt.get(v.builder) || {}, ht.get(v.builder) || {}, v);
if (!row.hubspot_status) row.hubspot_status = 'Not in HubSpot';
if (!row.match_confidence) row.match_confidence = 'No match';
const ps = byBuilder.get(v.builder) || [];
row._q = [v.builder, row.hubspot_company || '', ...ps.map((p) => p.project + ' ' + p.builder_entity)].join(' ').toLowerCase();
row._metros = new Set([...String(row.metros || '').split(', ').filter(Boolean), ...ps.map((p) => p.metro)]);
return row;
});
const owners = [...new Set(builders.map((b) => b.hubspot_owner).filter(Boolean))].sort();
ids.forEach((id, i) => { cache[id] = ds[i].data; });
cache.m = {status: 'ok', projects, byBuilder, builders, owners, byName: new Map(builders.map((b) => [b.builder, b]))};
return cache.m;
}
/* Review status (Keenan, 2026-12-14): built from the app's records; Radar choices made after the build are read live */
const REVIEW_GROUPS = ['New', 'In progress', 'Assigned', 'Held', 'Not a fit'];
let LIVE_TRIAGE = {};
(async () => {
try {
const c = window.claude; const db = c && c.use ? await c.use('db') : null; if (!db) return;
db.collection('triage').onSnapshot((sn) => {
const t = {}; sn.docs.forEach((d) => { const x = d.data() || {}; if (typeof x.id === 'string' && x.decision) t[x.id] = x; });
LIVE_TRIAGE = t; cache.live = null; refresh('pagrid', 'pacount', 'pareview');
}, () => {});
} catch (_) { /* no saved store here: the built status stands */ }
})();
/* ---------- Projects view: Keenan's consolidated projects list, every project with its dates and loan check (Keenan, 2026-12-14) ---------- */
function liveModel() {
const ds = ['projects_live', 'project_live_view'].map((id) => dash.data(id));
if (ds.some((d) => d.status !== 'ok')) return {status: 'missing'};
if (cache.live && cache.live.src === ds[0].data) return cache.live;
const pv = new Map(ds[1].data.map((r) => [r.row_id, r]));
const projects = ds[0].data.map((p) => {
const r = Object.assign({}, p, pv.get(p.row_id) || {});
const t = LIVE_TRIAGE[r.lead_id];   // a Radar choice made since the build
if (t && (t.decision === 'Out' || t.decision === 'Hold')) Object.assign(r, {review_status: t.decision === 'Out' ? 'Not a fit' : 'Held', review_group: t.decision === 'Out' ? 'Not a fit' : 'Held', review_detail: 'Ryan on the Signal Radar, ' + String(t.at || '').slice(0, 10)});
else if (t && t.decision === 'Approve' && r.review_group === 'New') Object.assign(r, {review_status: 'Approved', review_group: 'In progress', review_detail: 'Ryan approved on the Signal Radar, ' + String(t.at || '').slice(0, 10) + '; not released yet'});
r._q = [r.project, r.builder, r.builder_entity, r.address, r.site_code, r.county, r.jurisdiction, r.loan_lender, r.loan_lender_ex, r.lead_id].filter(Boolean).join(' ').toLowerCase();
return r;
});
cache.live = {status: 'ok', src: ds[0].data, projects};
return cache.live;
}
function liveRows(lm, anyReview) {
return lm.projects.filter((p) => (anyReview || !BX.review || p.review_group === BX.review) && (!BX.metro || p.metro === BX.metro) && projStageAge(p) && notSold(p) && (!BX.q || p._q.includes(BX.q)));
}
const GRIDS = {b: 'bgrid', p: 'pgrid', pa: 'pagrid'};
function setView(v) {
BX.view = v;
if (v === 'b' && BX.metro === 'Dallas') document.querySelector('#metros .chip[data-metro=""]').click();   // Dallas has projects but no builders view yet
document.querySelectorAll('#vsw .tab').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.view === v)));
document.querySelectorAll('#radar').forEach((r) => r.classList.toggle('v-p', v === 'p'));
setHidden('#builders, #projects', v === 'p');
setHidden('#plive', v !== 'p');
if (v === 'p') setHidden('#split', true); else paneChrome();
refresh(v === 'p' ? 'pagrid' : 'bgrid', 'pacount', 'pareview');
}
const AGE = {'3': 3, '6': 6, '12': 12};
function projStageAge(p) {
if (BX.stage && p.stage_short !== BX.stage) return false;
if (BX.age) {
if (!ACTIVE.has(p.stage_short)) return false;
const m = p.months_in_stage;
if (blank(m) || +m > AGE[BX.age]) return false;
}
return true;
}
function builderMatch(b, m) {
if (!BX.excl && b.balance_sheet_excluded) return false;
if (BX.inv && !(b.homes_active > 0)) return false;
if (BX.metro && !b._metros.has(BX.metro)) return false;
if (BX.hs) {
const s = b.hubspot_status;
if (BX.hs === '__open' ? !OPEN.includes(s) : s !== BX.hs) return false;
}
if (BX.owner && (BX.owner === '__none' ? !!b.hubspot_owner : b.hubspot_owner !== BX.owner)) return false;
if (BX.conf && b.match_confidence !== BX.conf) return false;
if (BX.stage || BX.age) {
const ps = m.byBuilder.get(b.builder) || [];
if (!ps.some((p) => (!BX.metro || p.metro === BX.metro) && projStageAge(p))) return false;
}
if (BX.q && !b._q.includes(BX.q)) return false;
return true;
}
function filteredBuilders(m) { return m.builders.filter((b) => builderMatch(b, m)); }
function notSold(p) { return !(BX.hideSold && BX.stage !== 'Sold out' && p.stage_short === 'Sold out'); }
function builderProjects(name, m) { return (m.byBuilder.get(name) || []).filter(notSold); }
function hasStage(name, key, m) {
const ps = builderProjects(name, m);
return key === 'all' ? ps.length > 0 : ps.some((p) => p.stage_short === key);
}
function groupLabel(g) {
const n = g.rows.length;
const homes = g.rows.reduce((s, r) => s + (+r.units_in_stage || 0), 0);
const ms = g.rows.map((r) => r.months_in_stage).filter((v) => !blank(v)).map(Number);
let t = fmt(n) + ' ' + W(n === 1 ? 'g-project' : 'g-projects') + ' · ' + fmt(homes) + ' ' + W('g-homes');
if (ms.length) t += ' · ' + W('g-newest') + ' ' + f1(d3.min(ms)) + ' ' + W('g-mo') + ' · ' + W('g-oldest') + ' ' + f1(d3.max(ms)) + ' ' + W('g-mo');
if (ms.length < n) t += ' · ' + fmt(n - ms.length) + ' ' + W('g-undated');
return t;
}
function setHidden(sel, h) { document.querySelectorAll(sel).forEach((el) => { el.hidden = h; }); }
function refresh(...names) { names.forEach((n) => dash.draw(n)); }
function validStage() {
const m = model();
if (m.status !== 'ok' || !BX.selStage || !BX.sel) return;
if (!hasStage(BX.sel, BX.selStage, m)) { BX.selStage = null; BX.selProject = null; }
}
function refreshAll() { validStage(); if (BX.view !== 'p') paneChrome(); refresh('bgrid', 'bcount', 'pgrid', 'pcount', 'prec', 'pagrid', 'pacount', 'pareview', 'colpick'); }
function setTab(t) {
BX.tab = t;
document.querySelectorAll('#projects .tab').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.tab === t)));
}
/* ---------- builder roll-up: one card per stage, never project rows ---------- */
function stat(key, rows) {
const live = key === 'all' ? rows.filter((r) => ACTIVE.has(r.stage_short)) : rows;
const ages = new Map(), agesN = new Map();
let homes = 0, new3 = 0;
live.forEach((r) => {
const u = +r.units_in_stage || 0;
homes += u;
ages.set(r.stage_age, (ages.get(r.stage_age) || 0) + u);
agesN.set(r.stage_age, (agesN.get(r.stage_age) || 0) + 1);
if (ACTIVE.has(r.stage_short) && !blank(r.months_in_stage) && +r.months_in_stage <= 3) new3 += u;
});
const ms = rows.map((r) => r.months_in_stage).filter((v) => !blank(v)).map(Number);
return {key, n: rows.length, homes, new3, ages, agesN, min: ms.length ? d3.min(ms) : null, max: ms.length ? d3.max(ms) : null, undated: rows.length - ms.length};
}
function rollup(name, m) {
const ps = builderProjects(name, m);
const by = d3.group(ps, (p) => p.stage_short);
const keys = STAGES.filter((s) => s !== 'Sold out' || !BX.hideSold || by.has(s));
return keys.map((k) => stat(k, by.get(k) || [])).concat([stat('all', ps)]);
}
function ageBar(c) {
const bar = span('ab');
let src = c.ages, tot = 0;
src.forEach((v) => { tot += v; });
if (!tot) { src = c.agesN; src.forEach((v) => { tot += v; }); }
if (!tot) { bar.classList.add('ab-empty'); return bar; }
AGES.forEach(([lab, cls]) => {
const v = src.get(lab) || 0;
if (!v) return;
const i = document.createElement('i');
i.className = cls;
i.style.flex = v + ' 1 0%';
bar.append(i);
});
return bar;
}
function cardTitle(c) {
const parts = [];
AGES.forEach(([lab, cls]) => { const v = c.ages.get(lab) || 0; if (v) parts.push(W('lg-' + cls) + ' ' + fmt(v)); });
let t = fmt(c.homes) + ' ' + W(c.key === 'all' ? 'ru-inprog' : 'ru-homes') + ' · ' + fmt(c.n) + ' ' + W(c.n === 1 ? 'g-project' : 'g-projects');
if (c.key !== 'all' && c.min != null) t += ' · ' + W('g-newest') + ' ' + f1(c.min) + ' ' + W('g-mo') + ', ' + W('g-oldest') + ' ' + f1(c.max) + ' ' + W('g-mo');
if (c.undated && c.key !== 'all') t += ' · ' + fmt(c.undated) + ' ' + W('g-undated');
if (parts.length) t += '\n' + W('ru-bar') + ': ' + parts.join(' · ');
return t;
}
function card(name, c, i) {
const isAll = c.key === 'all';
const b = document.createElement('button');
b.type = 'button';
b.className = 'sc' + (isAll ? ' sc-all' : '') + (!isAll && !ACTIVE.has(c.key) ? ' sc-past' : '');
b.dataset.stage = c.key;
b.dataset.fk = name + '|' + c.key;
b.style.setProperty('--i', String(i));
b.disabled = !c.n;
b.setAttribute('aria-pressed', String(BX.sel === name && BX.selStage === c.key));
const top = span('sc-top');
top.append(isAll ? span('sc-lbl', W('ru-all')) : span('pill st-' + slug(c.key), W('stage-' + slug(c.key))));
if (c.new3 > 0) top.append(span('sc-new', fmt(c.new3) + ' ' + W('ru-new3')));
const big = span('sc-big');
big.append(span('v', fmt(c.homes)), span('u', W(isAll ? 'ru-inprog' : 'ru-homes')));
const meta = span('sc-meta');
meta.append(span('pj', c.n ? fmt(c.n) + ' ' + W(c.n === 1 ? 'g-project' : 'g-projects') : W('ru-none')));
if (c.n && !isAll && c.min != null) meta.append(span('mo', f1(c.min) + (c.max > c.min ? '–' + f1(c.max) : '') + ' ' + W('g-mo')));
b.append(top, big, meta, ageBar(c));
if (c.n) b.title = cardTitle(c);
b.addEventListener('click', (e) => { e.stopPropagation(); pickStage(name, c.key); });
b.addEventListener('keydown', (e) => cardKey(e, b, name));
return b;
}
function rowOf(name) {
const el = gbox();
const tb = el && el.querySelector('table.bxg > tbody');
if (!tb) return null;
for (let x = tb.firstElementChild; x; x = x.nextElementSibling) if (x.dataset.key === name) return x;
return null;
}
function cardKey(e, b, name) {
const all = [...b.parentElement.querySelectorAll('.sc:not(:disabled)')];
const i = all.indexOf(b);
if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
e.preventDefault();
const n = all[(i + (e.key === 'ArrowRight' ? 1 : all.length - 1)) % all.length];
if (n) n.focus();
} else if (e.key === 'ArrowUp' || e.key === 'Escape') {
e.preventDefault();
const tr = rowOf(name);
if (tr) tr.focus();
if (e.key === 'Escape') closeRollup();
}
}
function renderSub(r, td, m) {
const name = r.builder;
const ru = div('ru' + (BX.anim === name && !calm() ? ' opening' : ''));
const inn = div('ru-in');
const body = div('ru-body');
const head = div('ru-head');
const cap = span('ru-cap', W('ru-pick'));
cap.hidden = BX.sel === name && !!BX.selStage;
const lg = span('ru-lg');
lg.append(span('ru-lgt', W('ru-bar')));
AGES.forEach(([, cls]) => { const k = span('k'); k.append(span('sw ' + cls), document.createTextNode(W('lg-' + cls))); lg.append(k); });
head.append(cap, lg);
const cards = div('ru-cards');
cards.setAttribute('role', 'group');
cards.setAttribute('aria-label', W('ru-label') + ' ' + name);
rollup(name, m).forEach((c, i) => cards.append(card(name, c, i)));
body.append(head, cards);
inn.append(body);
ru.append(inn);
td.append(ru);
}
function anchorOf(name) {
const el = gbox(), tr = rowOf(name);
return el && tr ? {key: name, top: tr.getBoundingClientRect().top - el.getBoundingClientRect().top} : null;
}
function scrollByY(el, d) {
if (!d) return;
if (el.scrollBy && !calm()) el.scrollBy({top: d, behavior: 'smooth'});
else el.scrollTop += d;
}
function reveal(el, name) {
const tr = rowOf(name);
if (!tr) return;
const sub = tr.nextElementSibling;
const body = sub && sub.classList.contains('sub') ? sub.querySelector('.ru-body') : null;
if (!body) return;
const box = el.getBoundingClientRect(), r = tr.getBoundingClientRect();
const th = el.querySelector('thead');
const head = th ? th.getBoundingClientRect().height : 0;
let d = r.bottom + body.offsetHeight + 8 - box.bottom;
if (d <= 0) return;
d = Math.min(d, r.top - box.top - head - 4);
if (d > 0) scrollByY(el, d);
}
function keepInView(name) {
const pane = document.querySelector('#projects');
let done = false;
const go = () => { if (done) return; done = true; const el = gbox(); if (el && BX.open === name) reveal(el, name); };
if (pane) {
const te = (e) => { if (e.target === pane) { pane.removeEventListener('transitionend', te); go(); } };
pane.addEventListener('transitionend', te);
}
setTimeout(go, 360);
}
function syncCards() {
const el = gbox();
if (!el) return;
el.querySelectorAll('.ru .sc').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.fk === BX.sel + '|' + BX.selStage)));
el.querySelectorAll('.ru .ru-cap').forEach((x) => { x.hidden = !!BX.selStage; });
}
function paneChrome() {
document.querySelectorAll('#projects').forEach((p) => p.classList.toggle('closed', !BX.paneOpen));
setHidden('#split', !BX.paneOpen);
document.querySelectorAll('#pane-toggle').forEach((b) => b.setAttribute('aria-expanded', String(BX.paneOpen)));
setHidden('#grp-toggle', !(BX.tab === 'sel' && BX.selStage === 'all'));
setHidden('#hint-closed', BX.paneOpen || !!BX.sel);
setHidden('#hint-pick', BX.paneOpen || !BX.sel);
setHidden('#hint-open', !BX.paneOpen);
}
function closeRollup() {
clearTimeout(BX.closeT);
const name = BX.open;
if (!name) return;
const done = () => { BX.closeT = null; if (BX.open === name) { BX.open = null; refresh('bgrid'); } };
const el = gbox();
const ru = el && el.querySelector('tr.sub .ru');
if (!ru || calm()) { done(); return; }
ru.classList.remove('opening');
ru.classList.add('closing');
const tr = rowOf(name);
if (tr) tr.querySelectorAll('.cx').forEach((b) => b.setAttribute('aria-expanded', 'false'));
BX.closeT = setTimeout(done, 190);
}
function selectBuilder(name) {
const m = model();
if (m.status !== 'ok') return;
if (BX.open === name && !BX.closeT) { closeRollup(); return; }
clearTimeout(BX.closeT); BX.closeT = null;
BX.anchor = anchorOf(name);
const changed = BX.sel !== name;
BX.sel = name; BX.open = name; BX.anim = name;
if (changed) {
BX.selProject = null;
if (BX.selStage && !hasStage(name, BX.selStage, m)) BX.selStage = null;
if (!BX.selStage && BX.stage && hasStage(name, BX.stage, m)) { BX.selStage = BX.stage; BX.paneOpen = true; setTab('sel'); }
}
paneChrome();
refresh('bgrid');
if (changed) refresh('pgrid', 'pcount', 'prec');
}
function pickStage(name, key) {
const wasOpen = BX.paneOpen;
BX.sel = name; BX.selStage = key; BX.selProject = null; BX.paneOpen = true;
setTab('sel');
syncCards();
paneChrome();
refresh('pgrid', 'pcount', 'prec');
if (!wasOpen) keepInView(name);
}
function rowKey(r, e) {
const name = r.builder;
if (e.key === 'ArrowRight') {
if (BX.open !== name) { selectBuilder(name); return true; }
const tr = rowOf(name), sub = tr && tr.nextElementSibling;
const c = sub && (sub.querySelector('.sc[aria-pressed="true"]') || sub.querySelector('.sc:not(:disabled)'));
if (c) c.focus();
return true;
}
if ((e.key === 'ArrowLeft' || e.key === 'Escape') && BX.open === name) { closeRollup(); return true; }
return false;
}
function selectProject(p) {
BX.selProject = p.sheet_row;
refresh('pgrid', 'prec');
}
dash.draw('sum', (el) => {
const s = dash.data('summary');
if (s.status !== 'ok' || !s.data || !s.data[0]) {
el.textContent = '—';
if (s.status !== 'loading') el.classList.remove('dash-skeleton');
return;
}
el.classList.remove('dash-skeleton');
const v = s.data[0][el.dataset.field];
el.textContent = v === null || v === undefined ? '—' : fmt(v);
});
dash.draw('metro-n', (el) => {
const s = dash.data('metro_counts');
if (s.status !== 'ok' || !s.data) { el.textContent = ''; return; }
const r = s.data.find((x) => x.metro === el.dataset.metro);
el.textContent = r ? fmt(r.builders) : '';
});
dash.draw('owners', (sel) => {
const m = model();
const keep = BX.owner;
const opts = [new Option(W('allowners'), ''), new Option(W('noowner'), '__none')];
if (m.status === 'ok') m.owners.forEach((o) => opts.push(new Option(o, o)));
sel.replaceChildren(...opts);
sel.value = keep;
});
dash.draw('bcount', (el) => {
const m = model();
if (m.status !== 'ok') { el.textContent = ''; return; }
const n = filteredBuilders(m).length;
el.textContent = fmt(n) + ' / ' + fmt(m.builders.length);
});
dash.draw('bgrid', (el) => {
const m = model();
if (m.status !== 'ok') {
if (m.status === 'error') { el.classList.remove('dash-skeleton'); setHidden('#bgrid-error', false); }
return;
}
el.classList.remove('dash-skeleton');
setHidden('#bgrid-error', true);
el.style.setProperty('--gw', el.clientWidth + 'px');
if (!el.bxRO && window.ResizeObserver) {
el.bxRO = new ResizeObserver(() => el.style.setProperty('--gw', el.clientWidth + 'px'));
el.bxRO.observe(el);
}
window.BXGrid.render(el, {
id: 'b', group: 'b', rows: filteredBuilders(m), rowKey: 'builder', source: 'builder_view',
ctl: true, expandable: true, expanded: new Set(BX.open ? [BX.open] : []), filterRow: true, selKey: BX.sel,
rowClass: (r) => (r.builder === BX.open ? (BX.anim === r.builder && !calm() ? 'open opening' : 'open') : ''),
defaultSort: [{k: 'homes_new_3mo', dir: 'desc'}, {k: 'homes_new_12mo', dir: 'desc'}, {k: 'homes_inventory_total', dir: 'desc'}],
redraw: () => { dash.draw('bgrid'); dash.draw('bcount'); },
onRow: (r) => selectBuilder(r.builder),
onToggle: (r) => selectBuilder(r.builder),
onKey: (r, e) => rowKey(r, e),
renderSub: (r, td) => renderSub(r, td, m),
});
const anim = BX.anim;
BX.anim = null;
if (BX.anchor) {
const a = BX.anchor;
BX.anchor = null;
const tr = rowOf(a.key);
if (tr) {
const d = tr.getBoundingClientRect().top - el.getBoundingClientRect().top - a.top;
if (Math.abs(d) > 1) el.scrollTop += d;
}
}
if (anim) reveal(el, anim);
});
function paneRows(m) {
if (BX.tab === 'sel') {
if (!BX.sel || !BX.selStage) return null;
const ps = builderProjects(BX.sel, m);
return BX.selStage === 'all' ? ps : ps.filter((p) => p.stage_short === BX.selStage);
}
const ok = new Set(filteredBuilders(m).map((b) => b.builder));
return m.projects.filter((p) => ok.has(p.builder) && (!BX.metro || p.metro === BX.metro) && projStageAge(p) && notSold(p));
}
dash.draw('pgrid', (el) => {
const m = model();
if (m.status !== 'ok') return;
const rows = paneRows(m);
setHidden('#pane-empty-b', !(rows === null && !BX.sel));
setHidden('#pane-empty-s', !(rows === null && !!BX.sel));
if (rows === null) { el.replaceChildren(); return; }
window.BXGrid.render(el, {
id: 'p', group: 'p', rows, rowKey: 'sheet_row', source: 'projects',
ctl: true, filterRow: true, selKey: BX.selProject,
groupBy: BX.group && BX.tab === 'sel' && BX.selStage === 'all' ? 'stage_short' : null, groupOrder: STAGES, defaultCollapsed: COLLAPSED, groupLabel,
defaultSort: [{k: 'stage_short', dir: 'asc'}, {k: 'months_in_stage', dir: 'asc'}],
redraw: () => { dash.draw('pgrid'); dash.draw('pcount'); },
onRow: (p) => selectProject(p),
});
});
dash.draw('pcount', (el) => {
const m = model();
if (m.status !== 'ok') { el.replaceChildren(); return; }
const rows = paneRows(m);
const frag = document.createDocumentFragment();
if (BX.tab === 'sel' && BX.sel) {
frag.append(span('cb-b', BX.sel));
if (BX.selStage) {
frag.append(span('cb-sep', W('sep')));
frag.append(BX.selStage === 'all' ? span('cb-all', W('ru-all')) : span('pill st-' + slug(BX.selStage), W('stage-' + slug(BX.selStage))));
}
}
if (rows) frag.append(span('cb-n', fmt(rows.length) + ' ' + W(rows.length === 1 ? 'g-project' : 'g-projects')));
el.replaceChildren(frag);
});
function mark(node, src, field, row) {
node.setAttribute('data-source', src);
node.setAttribute('data-field', field);
node.setAttribute('data-where', 'sheet_row=' + row);
return node;
}
dash.draw('prec', (el) => {
const m = model();
if (m.status !== 'ok') return;
const p = BX.selProject == null ? null : m.projects.find((x) => x.sheet_row === BX.selProject);
setHidden('#rec-empty', !!p);
record(el, p, 'p', 'projects', 'project_view');
});
function record(el, p, group, SP, SV) {
if (!p) { el.replaceChildren(); return; }
const cols = window.BXGrid.catalog(group);
const lab = new Map(cols.map((c) => [c.k, c]));
const row = p.sheet_row;
const frag = document.createDocumentFragment();
const eb = document.createElement('div'); eb.className = 'eyebrow';
const st = document.createElement('span'); st.className = 'pill st-' + String(p.stage_short).toLowerCase().replace(/[^a-z]+/g, '-');
st.textContent = p.stage_short; mark(st, SV, 'stage_short', row);
const ag = document.createElement('span'); ag.className = 'pill'; ag.textContent = p.stage_age; mark(ag, SV, 'stage_age', row);
const bn = document.createElement('span'); bn.className = 'muted'; bn.textContent = p.builder; mark(bn, SP, 'builder', row);
eb.append(st, ag, bn);
const h = document.createElement('h3'); h.textContent = p.project || ''; mark(h, SP, 'project', row);
const why = document.createElement('p'); why.className = 'callout'; why.textContent = p.why; mark(why, SV, 'why', row);
frag.append(eb, h, why);
const tiles = document.createElement('div'); tiles.className = 'tiles';
[['units_in_stage', SV, (v) => fmt(v)], ['months_in_stage', SP, f1],
['pct_sold', SV, d3.format('.0%')], ['months_since_activity', SV, f1]].forEach(([k, src, f]) => {
const v = p[k];
if (blank(v)) return;
const t = document.createElement('div'); t.className = 'tile';
const vv = document.createElement('div'); vv.className = 'v'; vv.textContent = f(+v); mark(vv, src, k, row);
const ll = document.createElement('div'); ll.className = 'l'; ll.textContent = lab.has(k) ? lab.get(k).label : k;
t.append(vv, ll); tiles.append(t);
});
frag.append(tiles);
const dl = document.createElement('dl'); dl.className = 'kv';
cols.forEach((c) => {
if (c.k === 'why' || c.k === 'project') return;
const v = p[c.k];
if (blank(v)) return;
const dt = document.createElement('dt'); dt.textContent = c.label;
const dd = document.createElement('dd');
if (c.t === 'pct') dd.textContent = d3.format('.0%')(+v);
else if (c.t === 'dec1' || c.t === 'dec2' || c.t === 'int') dd.textContent = typeof v === 'number' ? d3.format(c.t === 'int' ? ',' : c.t === 'dec1' ? ',.1f' : ',.2f')(v) : v;
else if (c.t === 'bool') dd.textContent = v ? W('yes') : W('no');
else dd.textContent = String(v);
mark(dd, c.src, c.k, row);
dl.append(dt, dd);
});
frag.append(dl);
el.replaceChildren(frag);
}
const LIVE_SECTIONS = [
['Status', ['review_status', 'review_group', 'review_detail']],
['Loan check', ['loan_check', 'loan_check_reason', 'research_next', 'loan_type', 'land_dev_loans_found', 'loan_on', 'loan_amount', 'loan_lender_ex', 'loan_borrower_ex', 'loan_term_months', 'loan_maturity', 'loan_url', 'latest_loan_on', 'loan_lender', 'loan_borrower', 'loans_last_2y', 'builder_loans_in_county_since_2024_06']],
['Signals', ['lead_tier', 'latest_signal', 'days_since_signal', 'signals_last_6mo', 'what_comes_next', 'call_window', 'new_phase', 'already_building', 'phase_check', 'latest_filing', 'latest_filing_url', 'filing_url', 'expected_but_missing', 'signal_date_basis', 'plan_filed_source', 'plan_approved_source', 'plan_approved_basis', 'plat_source', 'land_deed_buyer', 'lots_bought_last_6mo', 'site_home_permits_last_6mo', 'site_home_sales_last_6mo']],
['Project', ['stage', 'type', 'lots', 'acres', 'size_band', 'in_10_75_band', 'homes_permitted', 'homes_sold', 'pct_sold', 'sales_pace', 'months_to_sell_out', 'permitted_not_sold', 'lots_not_permitted', 'months_since_activity', 'style', 'target_fit', 'lead_grade', 'lead_grade_reason']],
['Builder', ['builder', 'builder_entity', 'builder_confidence', 'builder_basis', 'builder_projects_in_list', 'builder_projects_10_75', 'in_hubspot', 'call_sheet', 'new_to_our_list', 'contact_1_name', 'contact_1_title', 'contact_2_name', 'contact_2_title', 'elementix_url']],
['Site and source', ['address', 'county', 'jurisdiction', 'metro', 'site_code', 'parcel_apn', 'lat', 'lon', 'location_basis', 'outline_acres', 'land_use', 'tract_of_site', 'source_tab', 'also_on', 'source', 'note', 'plat_pdf_owner', 'lead_id', 'merged_rows', 'row_id']],
];
const LIVE_SKIP = new Set(['project', 'why', 'stage_short', 'stage_age', 'units_in_stage', 'months_in_stage', 'loan_checked', 'stage_from_sales_only']);
function liveVal(c, v) {
if (c.t === 'link' && /^https?:\/\//.test(String(v))) {
const a = document.createElement('a'); a.href = v; a.target = '_blank'; a.rel = 'noopener'; a.textContent = W('open');
a.addEventListener('click', (e) => e.stopPropagation());
return a;
}
if (c.t === 'pct') return document.createTextNode(d3.format('.0%')(+v));
if (typeof v === 'number') return document.createTextNode(d3.format(c.t === 'dec1' ? ',.1f' : c.t === 'dec2' ? ',.2f' : ',')(v));
if (c.t === 'bool') return document.createTextNode(v ? W('yes') : W('no'));
return document.createTextNode(String(v));
}
function liveDetail(p, td) {
const lab = new Map(window.BXGrid.catalog('pa').map((c) => [c.k, c]));
const col = (k) => lab.get(k) || {k, label: k.replace(/_/g, ' '), t: 'text', src: 'projects_live'};
const row = p.row_id;
const box = div('pd');
const eb = div('eyebrow');
const st = span('pill st-' + String(p.stage_short).toLowerCase().replace(/[^a-z]+/g, '-'), p.stage_short);
eb.append(st);
if (p.stage_age) eb.append(span('pill', p.stage_age));
if (p.loan_check) eb.append(span('pill lc-' + String(p.loan_check).toLowerCase().replace(/[^a-z]+/g, '-'), 'Loan: ' + p.loan_check));
eb.append(span('muted', [p.builder, p.county, p.source_tab].filter(Boolean).join(' · ')));
box.append(eb);
if (p.why) { const why = document.createElement('p'); why.className = 'callout'; why.textContent = p.why; box.append(why); }
const grid = div('pd-grid');
const used = new Set(LIVE_SKIP);
// Every date on the row, oldest first; dates written as words (n/a in county, none found) follow
const dates = [];
for (const [k, v] of Object.entries(p)) {
const c = col(k);
if (c.t !== 'date' && k !== 'builder_land_date') continue;
used.add(k);
if (!blank(v)) dates.push({c, v: String(v), real: /^\d{4}-\d{2}/.test(String(v))});
}
dates.sort((a, b) => (a.real === b.real ? (a.real ? a.v.localeCompare(b.v) : 0) : a.real ? -1 : 1));
const sec = (title, items, cls) => {
if (!items.length) return;
const s = div('pd-sec' + (cls ? ' ' + cls : ''));
const h = document.createElement('h4'); h.textContent = title; s.append(h);
const dl = document.createElement('dl');
items.forEach(([c, v, dim]) => {
const dt = document.createElement('dt'); dt.textContent = c.label; if (c.title) dt.title = c.title;
const dd = document.createElement('dd'); if (dim) dd.className = 'dim';
dd.append(liveVal(c, v));
mark(dd, c.src, c.k, row);
dl.append(dt, dd);
});
s.append(dl); grid.append(s);
};
sec('Every date', dates.map((d) => [d.c, d.v, !d.real]), 'pd-dates');
LIVE_SECTIONS.forEach(([title, keys]) => {
const items = [];
keys.forEach((k) => { used.add(k); if (!blank(p[k])) items.push([col(k), p[k]]); });
sec(title, items, title === 'Loan check' ? 'pd-loan' : '');
});
const rest = Object.keys(p).filter((k) => !used.has(k) && !k.startsWith('_') && !blank(p[k]) && typeof p[k] !== 'boolean');
sec('Other fields', rest.map((k) => [col(k), p[k]]));
if (!p.loan_check) { const n = document.createElement('p'); n.className = 'muted pd-nol'; n.textContent = 'No loan check on record for this project.'; grid.prepend(n); }
box.append(grid);
td.append(box);
}
window.BXLive = {model: liveModel, detail: liveDetail};   // the one list's expanded rows reuse this record (make_gtm_app.explorer_table)
function toggleLive(p) { BX.liveOpen = BX.liveOpen === p.row_id ? null : p.row_id; refresh('pagrid'); }
dash.draw('pagrid', (el) => {
if (BX.view !== 'p') return;
const lm = liveModel();
if (lm.status !== 'ok') { el.textContent = W('norows'); return; }
el.style.setProperty('--gw', el.clientWidth + 'px');
if (!el.bxRO && window.ResizeObserver) { el.bxRO = new ResizeObserver(() => el.style.setProperty('--gw', el.clientWidth + 'px')); el.bxRO.observe(el); }
window.BXGrid.render(el, {
id: 'pa', group: 'pa', rows: liveRows(lm), rowKey: 'row_id', source: 'projects_live',
ctl: true, filterRow: true, expandable: true, expanded: new Set(BX.liveOpen == null ? [] : [BX.liveOpen]),
showWord: 'showrecord', hideWord: 'hiderecord',
rowClass: (r) => (r.row_id === BX.liveOpen ? 'open' : ''),
defaultSort: [{k: 'latest_signal_on', dir: 'desc'}],
redraw: () => { dash.draw('pagrid'); dash.draw('pacount'); },
onRow: toggleLive,
onToggle: toggleLive,
renderSub: liveDetail,
});
});
dash.draw('pacount', (el) => {
const lm = liveModel();
if (lm.status !== 'ok') { el.textContent = ''; return; }
el.textContent = fmt(liveRows(lm).length) + ' / ' + fmt(lm.projects.length);
});
dash.draw('pareview', (el) => {
if (BX.view !== 'p') return;
const lm = liveModel();
if (lm.status !== 'ok') { el.textContent = ''; return; }
const rows = liveRows(lm, true);
const n = (g) => rows.filter((p) => !g || p.review_group === g).length;
el.replaceChildren(...['', ...REVIEW_GROUPS].map((g) => {
const b = document.createElement('button');
b.type = 'button'; b.className = 'chip'; b.setAttribute('aria-pressed', String((BX.review || '') === g));
b.textContent = (g || 'All') + ' ' + fmt(n(g));
b.addEventListener('click', () => { BX.review = g; refresh('pagrid', 'pacount', 'pareview'); });
return b;
}));
});
dash.draw('pasrc', (el) => {
const d = dash.data('projects_live_meta');
const m = d.status === 'ok' && d.data[0];
el.textContent = m && m.snapshot ? 'Consolidated projects list tab, copied ' + m.snapshot + ' · ' + fmt(m.rows || 0) + ' projects (one row per project + builder' + (m.merged ? '; ' + fmt(m.merged) + ' duplicate rows merged' : '') + '), ' + fmt(m.loan_checked || 0) + ' with a loan check. Click a project to open its dates and loan check.' : 'No copy of the consolidated projects list for this run.';
});
dash.draw('colpick', (el) => {
const g = el.dataset.grid;
const box = el.closest('.colpick');
if (box && box.hidden) return;
window.BXGrid.picker(el, g, g, false, () => { refresh(GRIDS[g]); });
});
document.querySelectorAll('#metros .chip').forEach((chip) => {
chip.addEventListener('click', () => {
BX.metro = chip.dataset.metro || '';
document.querySelectorAll('#metros .chip').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
refreshAll();
});
});
const bind = (sel, key, ev, read) => document.querySelectorAll(sel).forEach((el) => {
el.addEventListener(ev || 'change', () => { BX[key] = read ? read(el) : el.value; refreshAll(); });
});
bind('#f-hs', 'hs'); bind('#f-owner', 'owner'); bind('#f-conf', 'conf'); bind('#f-stage', 'stage'); bind('#f-age', 'age');
bind('#f-inv', 'inv', 'change', (el) => el.checked);
bind('#f-excl', 'excl', 'change', (el) => el.checked);
bind('#f-sold', 'hideSold', 'change', (el) => el.checked);
document.querySelectorAll('#grp-toggle').forEach((btn) => btn.addEventListener('click', () => {
BX.group = !BX.group;
btn.setAttribute('aria-pressed', String(BX.group));
refresh('pgrid');
}));
document.querySelectorAll('#f-q').forEach((el) => {
let t = null;
el.addEventListener('input', () => {
clearTimeout(t);
t = setTimeout(() => { BX.q = el.value.trim().toLowerCase(); refreshAll(); }, 220);
});
});
document.querySelectorAll('#f-reset').forEach((btn) => btn.addEventListener('click', () => {
Object.assign(BX, {metro: '', hs: '', owner: '', conf: '', stage: '', age: '', inv: true, excl: false, q: '', hideSold: true});
document.querySelectorAll('#f-sold').forEach((el) => { el.checked = true; });
document.querySelectorAll('#f-hs, #f-owner, #f-conf, #f-stage, #f-age, #f-q').forEach((el) => { el.value = ''; });
document.querySelectorAll('#f-inv').forEach((el) => { el.checked = true; });
document.querySelectorAll('#f-excl').forEach((el) => { el.checked = false; });
document.querySelectorAll('#metros .chip').forEach((c) => c.setAttribute('aria-pressed', String(!c.dataset.metro)));
refreshAll();
}));
document.querySelectorAll('#projects .tab').forEach((b) => b.addEventListener('click', () => {
setTab(b.dataset.tab);
if (BX.tab === 'all') { BX.selStage = null; syncCards(); }
BX.selProject = null;
BX.paneOpen = true;
paneChrome();
refresh('pgrid', 'pcount', 'prec');
}));
document.querySelectorAll('#pane-toggle').forEach((b) => b.addEventListener('click', () => {
BX.paneOpen = !BX.paneOpen;
if (!BX.paneOpen) { BX.selStage = null; BX.selProject = null; syncCards(); }
paneChrome();
refresh('pgrid', 'pcount', 'prec');
}));
document.querySelectorAll('[data-colbtn]').forEach((btn) => btn.addEventListener('click', (e) => {
e.stopPropagation();
const g = btn.dataset.colbtn;
document.querySelectorAll('.colpick[data-grid="' + g + '"]').forEach((box) => {
box.hidden = !box.hidden;
btn.setAttribute('aria-expanded', String(!box.hidden));
});
refresh('colpick');
}));
document.querySelectorAll('.colpick').forEach((box) => {
const g = box.dataset.grid;
box.addEventListener('click', (e) => e.stopPropagation());
box.querySelectorAll('[data-cp]').forEach((b) => b.addEventListener('click', () => {
const a = b.dataset.cp;
if (a === 'all') window.BXGrid.showAll(g);
else if (a === 'def') window.BXGrid.defaults(g);
else if (a === 'close') { box.hidden = true; document.querySelectorAll('[data-colbtn="' + g + '"]').forEach((x) => x.setAttribute('aria-expanded', 'false')); }
refresh('colpick', GRIDS[g]);
}));
box.querySelectorAll('.cp-q').forEach((inp) => inp.addEventListener('input', () => {
window.BXGrid.state(g, g, false).find = inp.value; refresh('colpick');
}));
});
document.querySelectorAll('.bx').forEach((root) => root.addEventListener('click', () => {
document.querySelectorAll('.colpick').forEach((box) => { box.hidden = true; });
}));
document.querySelectorAll('[data-resetgrid]').forEach((btn) => btn.addEventListener('click', () => {
const g = btn.dataset.resetgrid;
window.BXGrid.reset(g);
refresh(GRIDS[g], 'colpick');
}));
document.querySelectorAll('#projects').forEach((pane) => {
const bar = pane.querySelector(':scope > .gtool');
const set = () => { if (bar) pane.style.setProperty('--pane-min', Math.ceil(bar.getBoundingClientRect().height) + 'px'); };
set();
if (bar && window.ResizeObserver) new ResizeObserver(set).observe(bar);
});
document.querySelectorAll('#split').forEach((sp) => {
const pane = document.querySelector('#projects');
const ws = document.querySelector('#workspace');
if (!pane || !ws) return;
try { const h = localStorage.getItem('bx-radar-pane'); if (h) pane.style.flexBasis = h; } catch (e) { /* none */ }
const setH = (h) => {
const max = ws.getBoundingClientRect().height - 150;
pane.style.flexBasis = Math.round(Math.min(max, Math.max(140, h))) + 'px';
try { localStorage.setItem('bx-radar-pane', pane.style.flexBasis); } catch (e) { /* none */ }
};
sp.addEventListener('pointerdown', (e) => {
e.preventDefault();
const y0 = e.clientY, h0 = pane.getBoundingClientRect().height;
sp.classList.add('drag');
ws.classList.add('resizing');
const mv = (ev) => setH(h0 - (ev.clientY - y0));
const up = () => {
sp.classList.remove('drag');
ws.classList.remove('resizing');
window.removeEventListener('pointermove', mv);
window.removeEventListener('pointerup', up);
};
window.addEventListener('pointermove', mv);
window.addEventListener('pointerup', up);
});
sp.addEventListener('keydown', (e) => {
const h = pane.getBoundingClientRect().height;
if (e.key === 'ArrowUp') { e.preventDefault(); setH(h + 32); }
if (e.key === 'ArrowDown') { e.preventDefault(); setH(h - 32); }
});
});
document.querySelectorAll('#vsw .tab').forEach((b) => b.addEventListener('click', () => setView(b.dataset.view)));
paneChrome();
})();
