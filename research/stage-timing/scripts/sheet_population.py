"""Stage population and today's loan-screen outcome per stage key, from the sheet snapshot
and runs/2026-11-27/decisions-loan.csv. python3 -I, stdlib only. Prints markdown."""
import csv, sys, collections, datetime as dt, statistics as st
sheet, loans = sys.argv[1], sys.argv[2]
TODAY = dt.date(2026, 11, 24)   # snapshot date on the sheet
rows = list(csv.DictReader(open(sheet)))
def share(r):
    try:
        lots = float(r['lots'] or 0); p = float(r['homes_permitted'] or 0); s = float(r['homes_sold'] or 0)
        return max(p, s) / lots if lots else None
    except ValueError: return None
def key(r):
    t, s, n = r['type'], r['stage'], r['note'] or ''
    if t == 'Project (plan filed)':
        sub = n.split('lead stage:')[1].split(';')[0].strip() if 'lead stage:' in n else 'none'
        return {'Plans in review': 'plan_review', 'Site work permitted': 'plan_sitework', 'Bonding / platting lots': 'plan_bonding'}.get(sub, 'plan_other')
    if t == 'Project (subdivided)':
        if s == 'Lots planned or platted, no homes started': return 'plat'
        if s == 'Building homes':
            sh = share(r); return 'plat_started' if sh is not None and sh <= 0.25 else 'building'
    return None
def d(s):
    try: return dt.date.fromisoformat(s)
    except ValueError: return None
ORDER = ['plan_review', 'plan_sitework', 'plan_bonding', 'plat', 'plat_started', 'building']
print('## Population per stage key, Houston + Charlotte (sheet snapshot 2026-11-24)\n')
print('| stage key | rows | dated | in 10-70 lot band | dated and filed <= 365 d | <= 730 d | median days since entered (dated) | lat/lon |')
print('|---|---|---|---|---|---|---|---|')
pop = collections.defaultdict(list)
for r in rows:
    if r['metro'] not in ('Houston', 'Charlotte'): continue
    k = key(r)
    if k: pop[k].append(r)
for k in ORDER:
    L = pop[k]; ages = [(TODAY - d(r['entered_stage_on'])).days for r in L if d(r['entered_stage_on'])]
    band = sum(1 for r in L if r['lots'] and 10 <= float(r['lots']) <= 70)
    print(f"| {k} | {len(L)} | {len(ages)} | {band} | {sum(a <= 365 for a in ages)} | {sum(a <= 730 for a in ages)} | {int(st.median(ages)) if ages else 'n/a'} | {sum(1 for r in L if r['lat'])} |")
print('\nNotes: `entered_stage_on` is the first filing for plan rows, the plat recording date for `plat`, and the FIRST PERMIT OR SALE date for `plat_started` and `building` (reference/keenan-sheet.md). 89 of 118 `plat` rows have no date (note blank): their plat date is not on the sheet.\n')
print('## Today\'s three-part Elementix loan screen by stage key (runs/2026-11-27/decisions-loan.csv, checked 2026-11-27)\n')
idx = {(r['site_code'], r['builder']): r for r in rows}
dec = list(csv.DictReader(open(loans)))
c = collections.defaultdict(collections.Counter); recent = collections.defaultdict(collections.Counter)
for x in dec:
    sc, b = x['key'].split('|', 1); r = idx.get((sc, b)); k = key(r) if r else 'unmatched'
    c[k][x['decision']] += 1
    e = d(x['entered_date_iso'])
    if e and (TODAY - e).days <= 730: recent[k][x['decision']] += 1
print('| stage key | screened | drop (site-tied loan) | keep (clean) | unsure | of which filed <= 730 d: screened / drop / unsure |')
print('|---|---|---|---|---|---|')
for k in ORDER + ['unmatched']:
    if k not in c: 
        if k in ORDER: print(f'| {k} | 0 | | | | not screened today |')
        continue
    t = sum(c[k].values()); rt = sum(recent[k].values())
    print(f"| {k} | {t} | {c[k]['drop']} | {c[k]['keep']} | {c[k]['unsure']} | {rt} / {recent[k]['drop']} / {recent[k]['unsure']} |")
