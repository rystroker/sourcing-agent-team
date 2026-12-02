window.BXGrid = (() => {
const KEY = 'bx-stalled-grid-v1:';
const states = {};
const NUM = new Set(['int', 'dec1', 'dec2', 'pct', 'pct100', 'num']);
const ORDER = {
stage: ['Land', 'Lots ready', 'Building', 'Stalled', 'Sold out', 'Built out'],
age: ['0–3 mo', '3–6 mo', '6–12 mo', '1–2 yrs', '2+ yrs', 'Date unknown'],
hs: ['Not in HubSpot', 'Unconfirmed match', '1 - Known', '2 - Sales Ready', '3 - Working', '4 - Engaged', '5 - Pipeline', '6 - Customer', 'Recycle', 'Disqualified'],
conf: ['High', 'Medium', 'Low', 'No match'],
stop: ['Stopped early', 'Stopped early *', 'Stopped midway', 'Stopped midway *', 'Last few lots', 'Last few lots *'],
};
const F = {int: d3.format(','), dec1: d3.format(',.1f'), dec2: d3.format(',.2f'), pct: d3.format('.0%')};
function catalog(group) {
const cols = [];
document.querySelectorAll('.bx-cols i[data-g="' + group + '"]').forEach((i) => {
cols.push({
k: i.dataset.k, label: i.textContent.trim(), t: i.dataset.t || 'text', src: i.dataset.src || '',
w: +(i.dataset.w || 110), on: i.hasAttribute('data-on'), inl: i.hasAttribute('data-in'),
desc: i.getAttribute('title') || '',
});
});
return cols;
}
function groupLabels(group) {
const out = {};
document.querySelectorAll('.bx-cols b[data-g="' + group + '"]').forEach((b) => { out[b.dataset.src] = b.textContent.trim(); });
return out;
}
const wcache = new Map();
function words(name) {
if (wcache.has(name)) return wcache.get(name);
const el = document.querySelector('.bx-cols [data-word="' + name + '"]');
const w = el ? el.textContent.trim() : '';
if (w) wcache.set(name, w);
return w;
}
function state(id, group, inline) {
if (states[id]) return states[id];
const cols = catalog(group);
const def = {order: cols.map((c) => c.k), hidden: cols.filter((c) => !(inline ? c.inl : c.on)).map((c) => c.k)};
const st = {id, group, inline, def, order: def.order.slice(), hidden: new Set(def.hidden), widths: {}, sort: null, sortSet: false, filters: {}, limit: 300, find: ''};
let saved = null;
try { saved = JSON.parse(localStorage.getItem(KEY + id) || 'null'); } catch (e) { saved = null; }
if (saved && Array.isArray(saved.order)) {
const known = new Set(def.order);
const ord = saved.order.filter((k) => known.has(k));
def.order.forEach((k, i) => { if (!ord.includes(k)) ord.splice(Math.min(i, ord.length), 0, k); });
st.order = ord;
st.hidden = new Set((saved.hidden || def.hidden).filter((k) => known.has(k)));
st.widths = saved.widths || {};
if (saved.sortSet) { st.sort = saved.sort || null; st.sortSet = true; }
}
states[id] = st;
return st;
}
function persist(st) {
try {
localStorage.setItem(KEY + st.id, JSON.stringify({order: st.order, hidden: [...st.hidden], widths: st.widths, sort: st.sort, sortSet: st.sortSet}));
} catch (e) { /* storage unavailable */ }
}
function reset(id) {
const st = states[id];
if (!st) return;
st.order = st.def.order.slice(); st.hidden = new Set(st.def.hidden); st.widths = {}; st.sort = null; st.sortSet = false; st.filters = {}; st.limit = 300;
persist(st);
}
function setVisible(id, key, on) {
const st = states[id]; if (!st) return;
if (on) st.hidden.delete(key); else st.hidden.add(key);
persist(st);
}
function showAll(id) { const st = states[id]; if (!st) return; st.hidden = new Set(); persist(st); }
function defaults(id) { const st = states[id]; if (!st) return; st.hidden = new Set(st.def.hidden); persist(st); }
const blank = (v) => v === null || v === undefined || v === '';
function test(v, f, t) {
f = String(f || '').trim();
if (!f) return true;
const q = f.toLowerCase();
if (q === 'blank') return blank(v);
if (q === '!blank') return !blank(v);
if (NUM.has(t)) {
let x = blank(v) ? null : +v;
if (t === 'pct' && x != null) x *= 100;
let m = q.match(/^(-?[\d.]+)\s*(?:-|to|–)\s*(-?[\d.]+)%?$/);
if (m) return x != null && x >= +m[1] && x <= +m[2];
m = q.match(/^(>=|<=|>|<|=|!=)\s*(-?[\d.]+)%?$/);
if (m) {
if (x == null) return false;
const y = +m[2];
return m[1] === '>' ? x > y : m[1] === '<' ? x < y : m[1] === '>=' ? x >= y : m[1] === '<=' ? x <= y : m[1] === '!=' ? x !== y : x === y;
}
m = q.match(/^(-?[\d.]+)%?$/);
if (m) return x != null && Math.abs(x - +m[1]) < 1e-9;
}
const s = blank(v) ? '' : String(v).toLowerCase();
if (t === 'date') {
const m = q.match(/^(>=|<=|>|<)\s*(\S+)$/);
if (m) { if (!s) return false; return m[1] === '>' ? s > m[2] : m[1] === '<' ? s < m[2] : m[1] === '>=' ? s >= m[2] : s <= m[2]; }
}
if (q.startsWith('!')) return !s.includes(q.slice(1));
if (q.startsWith('=')) return s === q.slice(1);
return s.includes(q);
}
function cmp(a, b, t) {
if (ORDER[t]) {
const ia = ORDER[t].indexOf(a), ib = ORDER[t].indexOf(b);
return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
}
if (typeof a === 'number' && typeof b === 'number') return a - b;
if (typeof a === 'boolean' || typeof b === 'boolean') return (a ? 1 : 0) - (b ? 1 : 0);
return String(a).localeCompare(String(b), undefined, {numeric: true, sensitivity: 'base'});
}
function sortRows(rows, sort, cmap) {
if (!sort || !sort.length) return rows;
return rows.slice().sort((x, y) => {
for (const s of sort) {
const c = cmap.get(s.k); if (!c) continue;
const a = x[s.k], b = y[s.k];
const na = blank(a), nb = blank(b);
if (na || nb) { if (na && nb) continue; return na ? 1 : -1; }
const r = cmp(a, b, c.t) * (s.dir === 'asc' ? 1 : -1);
if (r) return r;
}
return 0;
});
}
function slug(v) { return String(v).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
function pill(td, v, cls) {
const s = document.createElement('span');
s.className = 'pill ' + cls; s.textContent = v; td.append(s);
}
function hsClass(v) {
if (v === 'Not in HubSpot') return 'hs-new';
if (v === 'Unconfirmed match') return 'hs-unc';
if (v === '6 - Customer') return 'hs-cust';
if (v === '4 - Engaged' || v === '5 - Pipeline') return 'hs-hot';
if (v === 'Disqualified' || v === 'Recycle') return 'hs-dq';
return 'hs-open';
}
function ageClass(v) {
return {'0–3 mo': 'age-3', '3–6 mo': 'age-6', '6–12 mo': 'age-12', '1–2 yrs': 'age-24', '2+ yrs': 'age-old'}[v] || 'age-unk';
}
function cell(td, v, c) {
if (blank(v)) return;
switch (c.t) {
case 'int': case 'dec1': case 'dec2': case 'num':
td.className = 'num'; td.textContent = typeof v === 'number' ? (F[c.t] || F.int)(v) : v; break;
case 'pct': td.className = 'num'; td.textContent = typeof v === 'number' ? F.pct(v) : v; break;
case 'pct100': td.className = 'num'; td.textContent = v + '%'; break;
case 'stage': pill(td, v, 'st-' + slug(v)); break;
case 'age': pill(td, v, ageClass(v)); break;
case 'hs': pill(td, v, hsClass(v)); break;
case 'conf': pill(td, v, 'cf-' + slug(v)); break;
case 'stop': pill(td, v, 'so-' + slug(v)); break;
case 'bool': td.textContent = v ? words('yes') : ''; break;
case 'link':
if (/^https?:\/\//.test(String(v))) {
const a = document.createElement('a');
a.href = v; a.target = '_blank'; a.rel = 'noopener'; a.textContent = words('open');
a.addEventListener('click', (e) => e.stopPropagation());
td.append(a);
} else td.textContent = v;
break;
case 'map':
if (/^https:\/\//.test(String(v))) {
const a = document.createElement('a');
a.href = v; a.target = '_blank'; a.rel = 'noopener'; a.textContent = words('map');
a.addEventListener('click', (e) => e.stopPropagation());
td.append(a);
}
break;
case 'name': td.className = 'nm'; td.textContent = v; break;
case 'why': td.className = 'why'; td.textContent = v; break;
default: td.textContent = String(v);
}
}
function toggleSort(st, c, add) {
const first = NUM.has(c.t) || c.t === 'date' ? 'desc' : 'asc';
let sort = st.sort ? st.sort.slice() : [];
const i = sort.findIndex((s) => s.k === c.k);
if (add) {
if (i < 0) sort.push({k: c.k, dir: first});
else if (sort[i].dir === first) sort[i] = {k: c.k, dir: first === 'asc' ? 'desc' : 'asc'};
else sort.splice(i, 1);
} else if (i === 0 && sort.length === 1) {
sort = [{k: c.k, dir: sort[0].dir === 'asc' ? 'desc' : 'asc'}];
} else {
sort = [{k: c.k, dir: first}];
}
st.sort = sort.length ? sort : null; st.sortSet = true;
}
function startResize(e, st, c, th, table, colEl) {
e.preventDefault(); e.stopPropagation();
st.resizing = true; th.draggable = false;
const startX = e.clientX;
const startW = colEl.getBoundingClientRect().width || st.widths[c.k] || c.w;
const startT = table.getBoundingClientRect().width;
const move = (ev) => {
const w = Math.max(44, Math.round(startW + ev.clientX - startX));
colEl.style.width = w + 'px';
table.style.width = Math.round(startT + w - startW) + 'px';
st.widths[c.k] = w;
};
const up = () => {
window.removeEventListener('pointermove', move);
window.removeEventListener('pointerup', up);
st.resizing = false; th.dataset.justResized = '1';
setTimeout(() => { delete th.dataset.justResized; }, 50);
persist(st);
};
window.addEventListener('pointermove', move);
window.addEventListener('pointerup', up);
}
function startMove(e, st, c, th, table, o) {
if (e.button !== 0 || st.resizing) return;
const x0 = e.clientX;
const box = table.closest('.gbox, .pgbox, .subg');
const ths = [...table.tHead.rows[0].cells].filter((x) => x.dataset.field);
let moving = false, target = null, left = true;
const clear = () => ths.forEach((x) => x.classList.remove('dropL', 'dropR'));
const move = (ev) => {
if (!moving) {
if (Math.abs(ev.clientX - x0) < 6) return;
moving = true; st.moving = true;
th.classList.add('moving'); table.classList.add('reordering');
}
ev.preventDefault();
clear(); target = null;
for (const t of ths) {
const r = t.getBoundingClientRect();
if (ev.clientX >= r.left && ev.clientX < r.right) { target = t; left = ev.clientX < r.left + r.width / 2; break; }
}
if (target && target !== th) target.classList.add(left ? 'dropL' : 'dropR');
if (box) {
const b = box.getBoundingClientRect();
if (ev.clientX > b.right - 40) box.scrollLeft += 24;
else if (ev.clientX < b.left + 40) box.scrollLeft -= 24;
}
};
const up = () => {
window.removeEventListener('pointermove', move);
window.removeEventListener('pointerup', up);
if (!moving) return;
st.moving = false; clear();
th.classList.remove('moving'); table.classList.remove('reordering');
th.dataset.justMoved = '1';
setTimeout(() => { delete th.dataset.justMoved; }, 50);
const to = target && target.dataset.field;
if (!to || to === c.k) return;
const ord = st.order.filter((k) => k !== c.k);
let idx = ord.indexOf(to); if (!left) idx += 1;
ord.splice(idx, 0, c.k); st.order = ord; persist(st); o.redraw();
};
window.addEventListener('pointermove', move);
window.addEventListener('pointerup', up);
}
function groupRows(rows, o) {
const by = new Map();
rows.forEach((r) => { const k = blank(r[o.groupBy]) ? '' : String(r[o.groupBy]); if (!by.has(k)) by.set(k, []); by.get(k).push(r); });
const order = o.groupOrder || [];
const rank = (k) => { const i = order.indexOf(k); return i < 0 ? 99 : i; };
return [...by.keys()].sort((a, b) => rank(a) - rank(b)).map((k) => ({key: k, rows: by.get(k)}));
}
function groupHeader(g, st, nCols, o) {
const tr = document.createElement('tr'); tr.className = 'grp'; tr.dataset.group = g.key;
const td = document.createElement('td'); td.colSpan = nCols;
const closed = st.collapsed.has(g.key);
const b = document.createElement('button');
b.type = 'button'; b.className = 'cx'; b.textContent = '▸';
b.setAttribute('aria-expanded', String(!closed)); b.setAttribute('aria-label', g.key);
const p = document.createElement('span'); p.className = 'pill st-' + slug(g.key); p.textContent = g.key;
const m = document.createElement('span'); m.className = 'gm'; m.textContent = o.groupLabel ? o.groupLabel(g) : '';
td.append(b, p, m); tr.append(td);
tr.addEventListener('click', (e) => {
e.stopPropagation();
if (st.collapsed.has(g.key)) st.collapsed.delete(g.key); else st.collapsed.add(g.key);
o.redraw();
});
return tr;
}
function refocusIn(tbody, refocus) {
if (!refocus) return;
const ae = document.activeElement;
if (ae && ae !== document.body && tbody.contains(ae)) return;
const n = [...tbody.querySelectorAll(refocus[0] === 'fk' ? '[data-fk]' : 'tr[data-key]')].find((x) => (refocus[0] === 'fk' ? x.dataset.fk : x.dataset.key) === refocus[1]);
if (n && n.focus) n.focus({preventScroll: true});
}
function render(host, o) {
const st = state(o.id, o.group, o.inline);
const ae = document.activeElement;
const refocus = ae && ae !== host && host.contains(ae) && ae.closest('tbody') ? (ae.dataset.fk ? ['fk', ae.dataset.fk] : ae.matches('tr[data-key]') ? ['key', ae.dataset.key] : null) : null;
if (!st.sortSet && o.defaultSort) st.sort = o.defaultSort.slice();
if (!st.collapsedInit && o.defaultCollapsed) { st.collapsed = new Set(o.defaultCollapsed); st.collapsedInit = true; }
const cols = catalog(o.group);
const cmap = new Map(cols.map((c) => [c.k, c]));
const vis = st.order.filter((k) => cmap.has(k) && !st.hidden.has(k)).map((k) => cmap.get(k));
let rows = o.rows;
const fk = Object.keys(st.filters).filter((k) => st.filters[k] && cmap.has(k) && !st.hidden.has(k));
if (fk.length) rows = rows.filter((r) => fk.every((k) => test(r[k], st.filters[k], cmap.get(k).t)));
rows = sortRows(rows, st.sort, cmap);
const ctlW = o.ctl ? (o.expandable ? 58 : 40) : 0;
const sig = [o.source, ctlW, o.filterRow ? 'f' : '', JSON.stringify(st.sort)].concat(vis.map((c) => c.k + ':' + (st.widths[c.k] || c.w))).join('|');
let table = host.querySelector(':scope > table.bxg');
let tbody;
if (!table || table.dataset.sig !== sig) {
host.replaceChildren();
table = document.createElement('table');
table.className = 'bxg';
table.dataset.sig = sig;
table.setAttribute('data-source', o.source);
table.setAttribute('data-row-key', o.rowKey);
const cg = document.createElement('colgroup');
let total = ctlW;
if (o.ctl) { const ce = document.createElement('col'); ce.style.width = ctlW + 'px'; cg.append(ce); }
vis.forEach((c) => {
const w = st.widths[c.k] || c.w; total += w;
const ce = document.createElement('col'); ce.style.width = w + 'px'; cg.append(ce);
});
table.style.width = total + 'px';
table.append(cg);
const thead = document.createElement('thead');
const hr = document.createElement('tr');
if (o.ctl) { const th = document.createElement('th'); th.className = 'ctl'; th.textContent = '#'; hr.append(th); }
vis.forEach((c, i) => {
const th = document.createElement('th');
th.dataset.field = c.k;
if (c.src && c.src !== o.source) th.dataset.source = c.src;
th.draggable = false;
th.title = c.desc ? c.label + ': ' + c.desc : c.label;
if (NUM.has(c.t)) th.className = 'num';
const lbl = document.createElement('span'); lbl.className = 'lbl'; lbl.textContent = c.label; th.append(lbl);
const si = st.sort ? st.sort.findIndex((s) => s.k === c.k) : -1;
if (si >= 0) {
const s = document.createElement('span'); s.className = 'srt';
s.textContent = (st.sort[si].dir === 'asc' ? '▲' : '▼') + (st.sort.length > 1 ? si + 1 : '');
th.append(s);
th.setAttribute('aria-sort', st.sort[si].dir === 'asc' ? 'ascending' : 'descending');
}
const rz = document.createElement('span'); rz.className = 'rz'; rz.setAttribute('aria-hidden', 'true'); th.append(rz);
const colEl = cg.children[i + (o.ctl ? 1 : 0)];
rz.addEventListener('pointerdown', (e) => startResize(e, st, c, th, table, colEl));
rz.addEventListener('click', (e) => e.stopPropagation());
th.addEventListener('click', (e) => {
if (th.dataset.justResized || th.dataset.justMoved || st.resizing) return;
toggleSort(st, c, e.shiftKey); persist(st); o.redraw();
});
th.addEventListener('pointerdown', (e) => startMove(e, st, c, th, table, o));
th.addEventListener('dragstart', (e) => e.preventDefault());
hr.append(th);
});
thead.append(hr);
if (o.filterRow) {
const fr = document.createElement('tr'); fr.className = 'frow';
if (o.ctl) fr.append(document.createElement('td'));
vis.forEach((c) => {
const td = document.createElement('td');
const inp = document.createElement('input');
inp.className = 'cf'; inp.type = 'text'; inp.value = st.filters[c.k] || '';
inp.placeholder = NUM.has(c.t) ? words('numhint') : c.t === 'date' ? words('datehint') : words('texthint');
inp.setAttribute('aria-label', words('filter') + ' ' + c.label);
inp.addEventListener('input', () => {
st.filters[c.k] = inp.value; st.limit = 300;
clearTimeout(st.timer); st.timer = setTimeout(() => o.redraw(), 220);
});
td.append(inp); fr.append(td);
});
thead.append(fr);
}
table.append(thead);
tbody = document.createElement('tbody');
table.append(tbody);
host.append(table);
} else {
tbody = table.tBodies[0];
}
const nCols = vis.length + (o.ctl ? 1 : 0);
const frag = document.createDocumentFragment();
const groups = o.groupBy ? groupRows(rows, o) : null;
const flat = groups ? groups.flatMap((g) => (st.collapsed.has(g.key) ? [] : g.rows)) : rows;
const lim = Math.min(flat.length, st.limit);
const rowCls = (r) => [o.selKey != null && String(o.selKey) === String(r[o.rowKey]) ? 'sel' : '', o.rowClass ? o.rowClass(r) : ''].filter(Boolean).join(' ');
const prev = tbody.bxFlat;
if (!groups && prev && tbody.bxLim === lim && prev.length === flat.length && flat.every((r, i) => r === prev[i])) {
const byKey = new Map();
for (let x = tbody.firstElementChild; x; x = x.nextElementSibling) { if (x.dataset.key !== undefined) byKey.set(x.dataset.key, x); }
for (let i = 0; i < lim; i += 1) {
const r = flat[i];
const key = r[o.rowKey];
const tr = byKey.get(String(key));
if (!tr) continue;
const rc = rowCls(r);
if (tr.className !== rc) tr.className = rc;
if (!o.expandable) continue;
const open = o.expanded.has(key);
const b = tr.querySelector('td.ctl .cx');
if (b && b.getAttribute('aria-expanded') !== String(open)) { b.setAttribute('aria-expanded', String(open)); b.setAttribute('aria-label', words(open ? 'hideprojects' : 'showprojects')); }
let sr = tr.nextElementSibling && tr.nextElementSibling.classList.contains('sub') ? tr.nextElementSibling : null;
if (open) {
const td = document.createElement('td'); td.colSpan = nCols;
o.renderSub(r, td);
if (sr) sr.replaceChildren(td);
else { sr = document.createElement('tr'); sr.className = 'sub'; sr.append(td); tr.after(sr); }
} else if (sr) sr.remove();
}
refocusIn(tbody, refocus);
return {shown: rows.length, total: o.rows.length};
}
const heads = new Map();
if (groups) { let n = 0; groups.forEach((g) => { if (!heads.has(n)) heads.set(n, []); heads.get(n).push(g); if (!st.collapsed.has(g.key)) n += g.rows.length; }); }
for (let i = 0; i <= lim; i += 1) {
(heads.get(i) || []).forEach((g) => frag.append(groupHeader(g, st, nCols, o)));
if (i === lim) break;
const r = flat[i];
const key = r[o.rowKey];
const tr = document.createElement('tr');
tr.dataset.key = String(key);
tr.tabIndex = 0;
const rc = rowCls(r);
if (rc) tr.className = rc;
if (o.ctl) {
const td = document.createElement('td'); td.className = 'ctl';
if (o.expandable) {
const open = o.expanded.has(key);
const b = document.createElement('button');
b.type = 'button'; b.className = 'cx'; b.textContent = '▸';
b.setAttribute('aria-expanded', String(open));
b.setAttribute('aria-label', words(open ? 'hideprojects' : 'showprojects'));
b.addEventListener('click', (e) => { e.stopPropagation(); o.onToggle(r); });
td.append(b);
}
const rk = document.createElement('span'); rk.className = 'rk'; rk.textContent = String(i + 1);
td.append(rk); tr.append(td);
}
vis.forEach((c) => { const td = document.createElement('td'); cell(td, r[c.k], c); tr.append(td); });
if (o.onRow) tr.addEventListener('click', () => o.onRow(r));
tr.addEventListener('keydown', (e) => {
if (e.target !== tr) return;
if (o.onKey && o.onKey(r, e, tr)) { e.preventDefault(); return; }
if (e.key === 'Enter' && o.onRow) { e.preventDefault(); o.onRow(r); return; }
if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
e.preventDefault();
let n = tr;
do { n = e.key === 'ArrowDown' ? n.nextElementSibling : n.previousElementSibling; } while (n && !n.matches('tr[data-key]'));
if (n) n.focus();
}
});
frag.append(tr);
if (o.expandable && o.expanded.has(key)) {
const sr = document.createElement('tr'); sr.className = 'sub';
const td = document.createElement('td'); td.colSpan = nCols;
o.renderSub(r, td);
sr.append(td); frag.append(sr);
}
}
if (!rows.length) {
const tr = document.createElement('tr'); tr.className = 'none';
const td = document.createElement('td'); td.colSpan = nCols; td.textContent = words('norows');
tr.append(td); frag.append(tr);
} else if (flat.length > lim) {
const tr = document.createElement('tr'); tr.className = 'more';
const td = document.createElement('td'); td.colSpan = nCols;
const b = document.createElement('button'); b.type = 'button'; b.className = 'btn sm';
b.textContent = words('showmore') + ' (' + d3.format(',')(flat.length - lim) + ')';
b.addEventListener('click', (e) => { e.stopPropagation(); st.limit += 300; o.redraw(); });
td.append(b); tr.append(td); frag.append(tr);
}
tbody.replaceChildren(frag);
tbody.bxFlat = groups ? null : flat;
tbody.bxLim = lim;
refocusIn(tbody, refocus);
return {shown: rows.length, total: o.rows.length};
}
function picker(host, id, group, inline, onChange) {
const st = state(id, group, inline);
const cols = catalog(group);
const glabel = groupLabels(group);
const q = (st.find || '').toLowerCase();
const bySrc = d3.group(cols, (c) => c.src);
const frag = document.createDocumentFragment();
for (const [src, list] of bySrc) {
const shown = list.filter((c) => !q || c.label.toLowerCase().includes(q) || c.k.includes(q));
if (!shown.length) continue;
const h = document.createElement('div'); h.className = 'cp-g'; h.textContent = glabel[src] || src; frag.append(h);
shown.forEach((c) => {
const lab = document.createElement('label'); lab.className = 'cp-i';
const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = !st.hidden.has(c.k);
cb.addEventListener('change', () => { setVisible(id, c.k, cb.checked); onChange(); });
const t = document.createElement('span'); t.textContent = c.label;
lab.append(cb, t);
if (c.desc) lab.title = c.desc;
frag.append(lab);
});
}
host.replaceChildren(frag);
}
return {render, picker, reset, showAll, defaults, state, catalog, words, test};
})();
