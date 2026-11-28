"""Build the stratified Elementix sample from the sheet snapshot. python3 -I, stdlib only."""
import csv, random, sys
src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src)))
SC = {'York', 'Lancaster', 'Chester'}
def state(r): return 'SC' if r['county'] in SC else ('TX' if r['metro'] == 'Houston' else 'NC')
def share(r):
    try:
        lots = float(r['lots'] or 0); p = float(r['homes_permitted'] or 0); s = float(r['homes_sold'] or 0)
        return max(p, s) / lots if lots else None
    except ValueError: return None
def key(r):
    t, s, n = r['type'], r['stage'], r['note'] or ''
    if t == 'Project (plan filed)':
        sub = n.split('lead stage:')[1].split(';')[0].strip()
        return {'Plans in review': 'plan_review', 'Site work permitted': 'plan_sitework', 'Bonding / platting lots': 'plan_bonding'}[sub]
    if t == 'Project (subdivided)':
        if s == 'Lots planned or platted, no homes started': return 'plat'
        if s == 'Building homes':
            sh = share(r); return 'plat_started' if sh is not None and sh <= 0.25 else 'building'
    return None
by = {}
for r in rows:
    if r['metro'] not in ('Houston', 'Charlotte') or not r['entered_stage_on']: continue
    k = key(r)
    if k: by.setdefault(k, []).append(r)
random.seed(20261127)
pick = []
for k in ['plan_review', 'plan_sitework', 'plan_bonding', 'plat', 'plat_started']:
    pick += [(k, r) for r in by[k]]            # all dated rows: 5+3+5+29+29
bld = [r for r in by['building'] if r['entered_stage_on'] >= '2023-01-01']
pick += [('building', r) for r in random.sample(bld, 15)]
cols = ['stage_key', 'metro', 'county', 'state', 'project', 'builder', 'builder_entity', 'entered_stage_on', 'lots', 'homes_permitted', 'homes_sold', 'site_code', 'lat', 'lon']
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for k, r in pick:
        w.writerow([k, r['metro'], r['county'], state(r), r['project'].replace('\n', ' '), r['builder'], r['builder_entity'], r['entered_stage_on'], r['lots'], r['homes_permitted'], r['homes_sold'], r['site_code'], r['lat'], r['lon']])
print(len(pick), 'rows written')
