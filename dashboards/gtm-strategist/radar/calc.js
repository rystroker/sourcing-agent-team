const BX_PROJECT_VIEW = {
title: 'Project stage timing',
description: 'Each project with homes in its stage, stage age, last permit or sale, % sold, sales pace and why it is in its stage.',
inputs: ['projects'],
fn: (projects) => {
const SHORT = {
'Land, not yet subdivided': 'Land',
'Lots planned or platted, no homes started': 'Lots ready',
'Building homes': 'Building',
'Stalled': 'Stalled',
'Sold out': 'Sold out',
'Built out (inactive 3+ yrs)': 'Built out',
};
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const num = (v) => (v === null || v === undefined || v === '' ? null : +v);
const addMonths = (d, n) => {
if (!d) return null;
let y = +d.slice(0, 4), m = +d.slice(5, 7) - 1 + n;
y += Math.floor(m / 12); m = ((m % 12) + 12) % 12;
return y + '-' + String(m + 1).padStart(2, '0') + d.slice(7);
};
const mon = (d) => (d ? MON[+d.slice(5, 7) - 1] + ' ' + d.slice(0, 4) : '');
const n0 = (x) => Math.round(x).toLocaleString('en-US');
const n1 = (x) => (Math.round(x * 10) / 10).toLocaleString('en-US');
const pl = (x, one, many) => n0(x) + ' ' + (Math.round(x) === 1 ? one : many);
return projects.map((p) => {
const st = SHORT[p.stage] || p.stage;
const lots = num(p.lots), sold = num(p.homes_sold) ?? 0, perm = num(p.homes_permitted);
const m = num(p.months_in_stage), acres = num(p.acres), d = p.entered_stage_on || null;
const left = lots == null ? null : Math.max(lots - sold, 0);
const units = st === 'Land' ? (acres == null ? null : Math.round(acres * 4)) : st === 'Lots ready' ? lots : left;
const age = m == null ? 'Date unknown' : m <= 3 ? '0–3 mo' : m <= 6 ? '3–6 mo' : m <= 12 ? '6–12 mo' : m <= 24 ? '1–2 yrs' : '2+ yrs';
const last = st === 'Stalled' ? addMonths(d, -12) : st === 'Built out' ? d : null;
const since = st === 'Stalled' && m != null ? Math.round((m + 12) * 10) / 10 : st === 'Built out' ? m : null;
const pct = lots ? sold / lots : null;
const pctTxt = pct == null ? '' : Math.round(pct * 100) + '%';
const pace = st === 'Building' && m != null ? Math.round((sold / Math.max(m, 1)) * 100) / 100 : null;
const toSell = pace ? Math.round((left / pace) * 10) / 10 : null;
const fromSales = /stage from sales/.test(p.note || '');
const isPlan = /^lead stage/.test(p.note || '');
let why = '';
if (st === 'Land') {
why = 'The builder owns this ' + n1(acres || 0) + '-acre parcel and it has no lots yet (about ' + n0(units || 0) + ' homes at 4 per acre). ';
why += d ? 'Latest deed ' + mon(d) + ', ' + n1(m) + ' months ago.' : 'No deed is on record, so its time in stage is unknown.';
if (p.tract_of_site) why += ' It is the parent tract of site ' + p.tract_of_site + ', often a future phase.';
} else if (st === 'Lots ready') {
why = pl(lots || 0, 'lot', 'lots') + ' planned or platted, with no permit or sale yet. ';
why += d ? (isPlan ? 'Plan first filed ' : 'Plat recorded ') + mon(d) + ', ' + n1(m) + ' months ago.' : 'No plat or first-deed date is on record, so its time in stage is unknown.';
if (isPlan) why += ' ' + p.note.split(';')[0].replace('lead stage', 'Plan stage') + '.';
} else if (st === 'Building') {
why = 'First permit or sale ' + mon(d) + ', ' + n1(m) + ' months ago. ' + n0(sold) + ' of ' + pl(lots || 0, 'lot', 'lots') + ' sold (' + pctTxt + ')' + (perm != null && !fromSales ? ', ' + n0(perm) + ' permitted' : '') + '. A permit or sale in the last 12 months keeps it in Building. ';
why += pace ? 'Selling about ' + pace + ' homes a month, so roughly ' + n1(toSell) + ' months to sell the remaining ' + pl(left, 'home', 'homes') + '.' : 'No sales yet.';
if (fromSales) why += ' This county publishes few permits, so the stage is read from sales.';
} else if (st === 'Stalled') {
why = 'Last permit or sale about ' + mon(last) + ', ' + n1(since) + ' months ago: nothing in the last 12 months. ' + n0(sold) + ' of ' + pl(lots || 0, 'lot', 'lots') + ' sold (' + pctTxt + '), under the 95% sold-out line';
if (perm != null && !fromSales) why += '; ' + pl(Math.max(perm - sold, 0), 'permitted home', 'permitted homes') + ' not sold and ' + pl(Math.max((lots || 0) - perm, 0), 'lot', 'lots') + ' never permitted';
why += '. It becomes Built out if nothing happens by ' + mon(addMonths(last, 36)) + '.';
if (fromSales) why += ' This county publishes few permits, so the stage is read from sales only.';
} else if (st === 'Sold out') {
why = pctTxt + ' of lots sold; it passed 95% sold in ' + mon(d) + '.';
} else if (st === 'Built out') {
why = 'No permit or sale since ' + mon(d) + ' (' + n1(m) + ' months, over 3 years) with ' + pctTxt + ' recorded as sold. Usually finished, with the remaining sales missing from the records.';
}
return {
sheet_row: p.sheet_row,
row_id: p.row_id,
builder: p.builder,
stage_short: st,
units_in_stage: units,
stage_age: age,
last_activity: last,
months_since_activity: since,
pct_sold: pct == null ? null : Math.round(pct * 1000) / 1000,
sales_pace: pace,
months_to_sell_out: toSell,
permitted_not_sold: perm == null ? null : Math.max(perm - sold, 0),
lots_not_permitted: lots == null || perm == null ? null : Math.max(lots - perm, 0),
stage_from_sales_only: fromSales,
why,
};
});
},
};
dash.calc('project_view', BX_PROJECT_VIEW);
// Signal Explorer's Projects view (Keenan, 2026-12-14): the same stage logic over the live Projects & land tab
dash.calc('project_live_view', Object.assign({}, BX_PROJECT_VIEW, {title: 'Project stage timing (live tab)', inputs: ['projects_live']}));
dash.calc('builder_view', {
title: 'Builder time in stage',
description: 'Per builder: homes that entered land, lots ready, building or stalled in the last 3, 6 and 12 months, newest stage start, and average months in each stage weighted by homes.',
inputs: ['builders', 'project_view', 'projects'],
fn: (builders, view, projects) => {
const ACTIVE = ['Land', 'Lots ready', 'Building', 'Stalled'];
const byRow = new Map(projects.map((p) => [p.sheet_row, p]));
const agg = new Map();
for (const v of view) {
if (!ACTIVE.includes(v.stage_short)) continue;
const p = byRow.get(v.sheet_row);
const m = p.months_in_stage == null || p.months_in_stage === '' ? null : +p.months_in_stage;
const u = v.units_in_stage || 0;
let a = agg.get(v.builder);
if (!a) { a = {n: 0, homes: 0, n3: 0, h3: 0, h6: 0, h12: 0, by3: {}, newest: null, newestM: null, newestP: '', unk: 0, wsum: {}, wu: {}}; agg.set(v.builder, a); }
a.n += 1; a.homes += u;
if (m == null) { a.unk += u; continue; }
if (m <= 3) { a.n3 += 1; a.h3 += u; a.by3[v.stage_short] = (a.by3[v.stage_short] || 0) + u; }
if (m <= 6) a.h6 += u;
if (m <= 12) a.h12 += u;
if (a.newestM == null || m < a.newestM) { a.newestM = m; a.newest = p.entered_stage_on; a.newestP = v.stage_short + ' · ' + p.project; }
a.wsum[v.stage_short] = (a.wsum[v.stage_short] || 0) + m * u;
a.wu[v.stage_short] = (a.wu[v.stage_short] || 0) + u;
}
const avg = (a, s) => (a && a.wu[s] ? Math.round((a.wsum[s] / a.wu[s]) * 10) / 10 : null);
const onTab = new Map(builders.map((b) => [b.builder, b]));
const names = [...new Set([...onTab.keys(), ...agg.keys()])];
return names.map((name) => {
const a = agg.get(name), b = onTab.get(name);
return {
builder: name,
on_builders_tab: !!b,
balance_sheet_excluded: !!(b && b.excluded),
homes_active: a ? a.homes : 0,
active_projects_n: a ? a.n : 0,
homes_new_3mo: a ? a.h3 : 0,
homes_new_6mo: a ? a.h6 : 0,
homes_new_12mo: a ? a.h12 : 0,
n_new3_projects: a ? a.n3 : 0,
new3_land: a ? a.by3['Land'] || 0 : 0,
new3_lots: a ? a.by3['Lots ready'] || 0 : 0,
new3_building: a ? a.by3['Building'] || 0 : 0,
new3_stalled: a ? a.by3['Stalled'] || 0 : 0,
new3_detail: a ? ACTIVE.filter((s) => a.by3[s]).map((s) => s + ' ' + a.by3[s].toLocaleString('en-US')).join(' · ') : '',
newest_stage_start: a ? a.newest : null,
newest_stage_months: a ? a.newestM : null,
newest_stage_project: a ? a.newestP : '',
avg_mo_land: avg(a, 'Land'),
avg_mo_lots: avg(a, 'Lots ready'),
avg_mo_building: avg(a, 'Building'),
avg_mo_stalled: avg(a, 'Stalled'),
homes_date_unknown: a ? a.unk : 0,
};
});
},
});
dash.calc('summary', {
title: 'Headline counts',
description: 'Counts for the header: builders with homes in progress, homes and projects new to a stage in the last 3 months, active and stalled projects, and how many of those builders are not in HubSpot.',
inputs: ['builder_view', 'project_view', 'hubspot_matches'],
fn: (builderView, projectView, hubspot) => {
const ACTIVE = ['Land', 'Lots ready', 'Building', 'Stalled'];
const status = new Map(hubspot.map((h) => [h.builder, h.hubspot_status]));
const targets = builderView.filter((b) => !b.balance_sheet_excluded && b.homes_active > 0);
const active = projectView.filter((p) => ACTIVE.includes(p.stage_short));
const new3 = active.filter((p) => p.stage_age === '0–3 mo');
return [{
builders_target: targets.length,
builders_new3: targets.filter((b) => b.homes_new_3mo > 0).length,
projects_new3: new3.length,
projects_new3_stalled: new3.filter((p) => p.stage_short === 'Stalled').length,
homes_new3: new3.reduce((s, p) => s + (p.units_in_stage || 0), 0),
active_projects: active.length,
stalled_projects: active.filter((p) => p.stage_short === 'Stalled').length,
target_not_in_hubspot: targets.filter((b) => (status.get(b.builder) || 'Not in HubSpot') === 'Not in HubSpot').length,
}];
},
});
dash.calc('metro_counts', {
title: 'Builders by metro',
description: 'Builders with at least one project in land, lots ready, building or stalled in each metro.',
inputs: ['project_view', 'projects'],
fn: (projectView, projects) => {
const ACTIVE = ['Land', 'Lots ready', 'Building', 'Stalled'];
const metro = new Map(projects.map((p) => [p.sheet_row, p.metro]));
const sets = new Map();
for (const v of projectView) {
if (!ACTIVE.includes(v.stage_short)) continue;
const m = metro.get(v.sheet_row);
if (!sets.has(m)) sets.set(m, new Set());
sets.get(m).add(v.builder);
}
return [...sets].map(([m, s]) => ({metro: m, builders: s.size})).sort((a, b) => (a.metro < b.metro ? -1 : 1));
},
});
