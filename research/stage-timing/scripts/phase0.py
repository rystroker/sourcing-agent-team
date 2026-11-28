"""Phase 0 of the v2 audit: stakes table, Houston/Charlotte split, builder capacity, loan-kind
classification of loans already found. python3 -I, stdlib. Prints markdown; writes loan-kinds.csv."""
import csv, sys, re, collections, datetime as dt, statistics as st
sheet, builders_csv, loans_csv, sample_csv, out_csv = sys.argv[1:6]
TODAY = dt.date(2026, 11, 24)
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
HC = [r for r in rows if r['metro'] in ('Houston', 'Charlotte')]
band = lambda r: bool(r['lots']) and 10 <= float(r['lots']) <= 70
print('## Stakes: rows each rule touches (Houston + Charlotte, sheet 2026-11-24, 10-70 lot band)\n')
print('| Rule or gap | Rows touched | Share of filing-stage rows |')
print('|---|---|---|')
fil = [r for r in HC if key(r) in ('plan_review','plan_sitework','plan_bonding','plat') and band(r)]
nplan = sum(1 for r in fil if key(r).startswith('plan'))
nplat = sum(1 for r in fil if key(r) == 'plat'); nplat_undated = sum(1 for r in fil if key(r) == 'plat' and not d(r['entered_stage_on']))
nps = sum(1 for r in HC if key(r) == 'plat_started' and band(r)); nb = sum(1 for r in HC if key(r) == 'building' and band(r))
tot = len(fil)
print(f'| Plan sub-stage scores (the question Ryan asked) | {nplan} | {nplan/tot:.0%} |')
print(f'| Undated plats (no plat date on the sheet: ranked at the bottom as unverified) | {nplat_undated} of {nplat} plats | {nplat_undated/tot:.0%} |')
print(f'| plat_started score (a quarter or fewer started) | {nps} | n/a (Building-homes tier) |')
print(f'| building score | {nb} | n/a |')
print(f'| Per-project loan column / loan screen | every ranked row ({tot} filing rows + {nps+nb} building rows) | 100% |')
print('\n## Population by stage key, Houston vs Charlotte (dated rows, 10-70 band)\n')
print('| stage key | Houston rows (dated) | Charlotte rows (dated) | Houston filed <= 365 d | Charlotte filed <= 365 d |')
print('|---|---|---|---|---|')
for k in ORDER:
    c = {}
    for m in ('Houston', 'Charlotte'):
        L = [r for r in HC if key(r) == k and r['metro'] == m and band(r)]
        dd = [r for r in L if d(r['entered_stage_on'])]
        c[m] = (len(L), len(dd), sum(1 for r in dd if (TODAY - d(r['entered_stage_on'])).days <= 365))
    print(f"| {k} | {c['Houston'][0]} ({c['Houston'][1]}) | {c['Charlotte'][0]} ({c['Charlotte'][1]}) | {c['Houston'][2]} | {c['Charlotte'][2]} |")
# capacity
print('\n## Builder capacity, from the Builders tab (sheet 2026-11-24): builders with a dated filing-stage or plat_started row in Houston/Charlotte\n')
print('Closings per year is total homes_sold on the builder\'s projects divided by years active (first_year..last_year): a crude cumulative average, labelled as such. Years of inventory = inventory still to build or sell / closings per year.\n')
B = {b['builder']: b for b in csv.DictReader(open(builders_csv))}
sold = collections.Counter()
for r in rows:
    try: sold[r['builder']] += float(r['homes_sold'] or 0)
    except ValueError: pass
names = sorted({r['builder'] for r in HC if key(r) in ('plan_review','plan_sitework','plan_bonding','plat','plat_started') and band(r) and d(r['entered_stage_on'])})
print('| builder | type | inventory (homes) | of which lots not started | building unsold | land (acres x 4) | homes sold (all projects) | years active | closings / yr | years of inventory | projects 10-75 active |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
caprows = []
for n in names:
    b = B.get(n)
    if not b: print(f'| {n} | not on Builders tab | | | | | | | | | |'); continue
    f = lambda k: float(b[k]) if b.get(k) not in (None, '') else 0.0
    yrs = max(1, int(float(b['last_year'] or 0)) - int(float(b['first_year'] or 0)) + 1) if b['first_year'] and b['last_year'] else None
    cpy = sold[n] / yrs if yrs else None
    inv = f('homes_inventory_total'); yoi = (inv / cpy) if cpy else None
    print(f"| {n} | {b['builder_type']} | {inv:.0f} | {f('homes_lots_planned_platted'):.0f} | {f('homes_building'):.0f} | {f('homes_land'):.0f} | {sold[n]:.0f} | {yrs or 'n/a'} | {cpy:.1f} | {yoi:.1f} | {b['active_10_75']} |" if cpy else f"| {n} | {b['builder_type']} | {inv:.0f} | {f('homes_lots_planned_platted'):.0f} | {f('homes_building'):.0f} | {f('homes_land'):.0f} | {sold[n]:.0f} | {yrs or 'n/a'} | n/a | n/a | {b['active_10_75']} |")
# loan kinds
PRIVATE = ['upright', 'ftf', 'lima one', 'builders capital', 'hml', 'renovo', 'genesis capital', 'avila', 'blossom', 'kiavi', 'roc capital', 'toorak', 'temple view', 'constructive', 'hines', 'lenox', 'fund', 'capital', 'lending', 'investments', 'financial', 'mortgage group', 'paramount residential', 'george mason mortgage', 'southside', 'private']
BANK = ['bank', 'trust', 'credit union', 'savings', 'bancorp', 'banc', 'first national', 'regions', 'flagstar', 'ameris', 'hometrust', 'ozk', 'truist', 'wells', 'chase', 'citizens', 'frost', 'prosperity', 'amegy']
def lender_kind(l):
    s = l.lower()
    if 'individual' in s or re.search(r'\(individual\)', s): return 'individual'
    if any(w in s for w in BANK) and 'mortgage' not in s: return 'bank'
    if any(w in s for w in PRIVATE): return 'private / non-bank'
    return 'unknown'
def amt(s):
    m = re.search(r'\$([\d,]+)', s); return float(m.group(1).replace(',', '')) if m else None
def multi(s):
    return bool(re.search(r'\d+\s*/\s*\d+|\+ \d|\d+ lots|\d+ addresses|blanket|lots\)', s)) or s.count(',') > 3
idx = {(r['site_code'], r['builder']): r for r in rows}
out = []
for x in csv.DictReader(open(loans_csv)):
    if not x['mortgage_detail'].strip(): continue
    sc, b = x['key'].split('|', 1); r = idx.get((sc, b)); k = key(r) if r else '?'
    for part in x['mortgage_detail'].split('||'):
        p = part.strip(); f = [t.strip() for t in p.split(';')]
        if len(f) < 3: continue
        a = amt(p); lk = lender_kind(f[1]); mu = multi(p)
        kind = ('project facility' if (a or 0) >= 2_000_000 or (mu and (a or 0) >= 1_000_000) else 'per-lot ' + ('private' if lk in ('private / non-bank', 'individual') else 'bank' if lk == 'bank' else 'unknown lender'))
        out.append({'source': 'decisions-loan.csv', 'stage_key': k, 'builder': b, 'decision': x['decision'], 'date': f[0], 'lender': f[1], 'lender_kind': lk, 'amount': a, 'multi_lot': mu, 'kind': kind, 'detail': p[:160]})
for x in csv.DictReader(open(sample_csv)):
    for pre in ('first_after', 'any_before_365'):
        if x[pre + '_lender'].strip():
            a = None
            try: a = float(re.sub(r'[^\d.]', '', x[pre + '_amount'])) if x[pre + '_amount'].strip() else None
            except ValueError: a = None
            lk = lender_kind(x[pre + '_lender']); mu = multi(x['notes'])
            kind = ('project facility' if (a or 0) >= 2_000_000 or (mu and (a or 0) >= 1_000_000) else 'per-lot ' + ('private' if lk in ('private / non-bank', 'individual') else 'bank' if lk == 'bank' else 'unknown lender'))
            out.append({'source': 'elementix-sample.csv:' + pre, 'stage_key': x['stage_key'], 'builder': x['builder'], 'decision': '', 'date': x[pre + '_date'], 'lender': x[pre + '_lender'], 'lender_kind': lk, 'amount': a, 'multi_lot': mu, 'kind': kind, 'detail': x['notes'][:160]})
with open(out_csv, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(f'\n## Loan kinds among loans already found ({len(out)} loan records from today\'s screen and the sample; rule: facility = $2M+ or multi-lot $1M+; lender kind by name list)\n')
print('| stage key | records | project facility | per-lot bank | per-lot private / individual | unknown lender | median amount |')
print('|---|---|---|---|---|---|---|')
for k in ORDER + ['?']:
    L = [o for o in out if o['stage_key'] == k]
    if not L: continue
    c = collections.Counter(o['kind'] for o in L); am = [o['amount'] for o in L if o['amount']]
    print(f"| {k} | {len(L)} | {c['project facility']} | {c['per-lot bank']} | {c['per-lot private']} | {c['per-lot unknown lender']} | {'$'+format(int(st.median(am)),',') if am else 'n/a'} |")
print('\nSite-tied drops on today\'s screen by loan kind (the rows the drop rule removed):\n')
dr = [o for o in out if o['decision'] == 'drop']
c = collections.Counter((o['stage_key'], o['kind']) for o in dr)
for (k, kind), v in sorted(c.items()): print(f'- {k}: {kind}: {v} loan records')
