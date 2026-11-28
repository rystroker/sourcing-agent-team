#!/usr/bin/env python3 -I
"""Piece 1 dry run: add the undated buy-box builders to the dealable list, after every dated row.
Reads runs/2026-11-28/call-list.csv (official) and the cap-25 dry run; writes CSV beside this file. No rules touched."""
import csv, collections, os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rd=lambda p:list(csv.DictReader(open(os.path.join(ROOT,p),encoding='utf-8')))
off=rd('runs/2026-11-28/call-list.csv')
U=[x for x in off if x['section']=='unverified stage']
dated=[x for x in off if x['section'] in('ranked','next up')]
dated_b={x['builder'] for x in dated}
stale_b={x['builder'] for x in off if x['section']=='stale filing'}
def own(x): return x['owner'] or 'blank'
rows=[]
for x in sorted(U,key=lambda x:-float(x['priority_score'])):
    hs=x['HubSpot stage']
    flags=x['flag']
    dq='Disqualified' in hs or 'DQ in HubSpot' in flags
    known=any(k in hs for k in('Engaged','Pipeline','Customer'))
    rows.append(dict(builder=x['builder'],market=x['market'],project=x['project'],lots=x['lots'],
      n_undated_projects=x['qualifying_plats_n'],score=x['priority_score'],p_financed=x['p_financed'],
      hubspot_stage=hs,hubspot_status=x['HubSpot status'],owner=own(x),
      also_on_dated_list='yes' if x['builder'] in dated_b else 'no',
      dq=('yes' if dq else ''),known_builder=('yes' if known else ''),
      flag="plat date not on record: ask on the call; "+flags,site_code=x['site_code'],builder_entity=x['builder_entity'],projects=x['projects']))
out=os.path.join(ROOT,'research/supply/undated-dealable.csv')
w=csv.DictWriter(open(out,'w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
c=collections.Counter
print('undated rows',len(rows));print('metro',c(r['market'].split(' /')[0] for r in rows))
print('hubspot',c(r['hubspot_stage'] for r in rows));print('owner',c(r['owner'] for r in rows))
print('dq',sum(1 for r in rows if r['dq']),'known',sum(1 for r in rows if r['known_builder']),'also on dated list',sum(1 for r in rows if r['also_on_dated_list']=='yes'))
print('on stale list too',sum(1 for r in rows if r['builder'] in stale_b))
print('lots',c(('10-24' if int(r['lots'])<25 else '25-49' if int(r['lots'])<50 else '50-70') for r in rows))
print('multi-undated',sum(1 for r in rows if int(r['n_undated_projects'])>1))
print('dated window (ranked+next up) builders',len(dated_b),'; dealable after = ',len(dated_b)+sum(1 for r in rows if r['also_on_dated_list']=='no'))
print('last-touch lt 2025-11:',)
