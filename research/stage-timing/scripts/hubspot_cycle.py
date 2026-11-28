import csv, statistics as st, collections, datetime as dt
B='/Users/stroker/Desktop/ClaudeGTM/'
STG={'1158225588':'New Submission','1322133851':'Capital Review','1158225589':'LOI Issued','1158225591':'Document Gathering','1158225592':'Underwriting','1319909426':'Clear to Close','1319909427':'Funded - Active','1158225593':'Funded - Closed','1158225664':'Lost/Dead','1387982883':'HOLD'}
def d(s):
    if not s: return None
    return dt.datetime.fromisoformat(s.replace('Z','+00:00')).date()
def stats(v):
    if not v: return 'n=0'
    v=sorted(v); q=st.quantiles(v,n=4) if len(v)>=2 else [v[0]]*3
    return f"n={len(v)} med={st.median(v):.0f} p25={q[0]:.0f} p75={q[2]:.0f} min={v[0]} max={v[-1]}"
rows=list(csv.DictReader(open(B+'data/hubspot/builder-deals-2026-11-27.csv')))
comp={r['hs_object_id']:r for r in csv.DictReader(open(B+'data/hubspot/company-status-2026-11-27.csv'))}
byd=collections.OrderedDict()
for r in rows: byd.setdefault(r['deal_id'],[]).append(r)
print('rows',len(rows),'deals',len(byd))
# builder company: pick company in comp (status file) else non-lender
deals=[]
for did,rs in byd.items():
    r=rs[0]; c=None
    for x in rs:
        if x['company_id'] in comp: c=x;break
    c=c or r
    deals.append(dict(deal_id=did,company_name=c['company_name'],company_id=c['company_id'],ncomp=len(rs),stage=STG.get(r['dealstage'],r['dealstage']),cd=d(r['createdate']),cl=d(r['closedate']),inc=c['company_id'] in comp,names=[x['company_name'] for x in rs]))
print('deals with company in status file',sum(x['inc'] for x in deals))
print(collections.Counter(len(v) for v in byd.values()))
print('stage mix',collections.Counter(x['stage'] for x in deals))
print('by year',sorted(collections.Counter(x['cd'].year for x in deals).items()))
today=dt.date(2026,11,27)
for s in ['Funded - Closed','Lost/Dead']:
    sub=[x for x in deals if x['stage']==s and x['cl']]
    print(s,'all',stats([(x['cl']-x['cd']).days for x in sub]), 'no closedate',sum(1 for x in deals if x['stage']==s and not x['cl']))
    for y in sorted({x['cd'].year for x in sub}):
        print('  ',y,stats([(x['cl']-x['cd']).days for x in sub if x['cd'].year==y]))
op=[x for x in deals if x['stage'] not in('Funded - Closed','Lost/Dead')]
print('open',len(op),collections.Counter(x['stage'] for x in op))
ag=[(today-x['cd']).days for x in op]; print('open age',stats(ag))
for lo,hi in [(0,30),(31,90),(91,180),(181,365),(366,9999)]: print('  age',lo,hi,sum(lo<=a<=hi for a in ag))
for s in sorted({x['stage'] for x in op}): print('  ',s,stats([(today-x['cd']).days for x in op if x['stage']==s]))
# legs
for x in deals:
    c=comp.get(x['company_id'])
    x['out']=d(c['sourcing_pipeline_outreach_attempted_date']) if c else None
    x['eng']=d(c['engaged_date']) if c else None
    x['c']=c
L1=[(x['eng']-x['out']).days for x in deals if x['out'] and x['eng']]
L2=[(x['cd']-x['eng']).days for x in deals if x['eng']]
L3=[(x['cl']-x['out']).days for x in deals if x['out'] and x['cl'] and x['stage']=='Funded - Closed']
L4=[(x['cd']-x['out']).days for x in deals if x['out']]
print('leg outreach->engaged',stats(L1)); print('leg engaged->deal create',stats(L2), 'negative',sum(v<0 for v in L2))
print('leg outreach->deal create',stats(L4),'negative',sum(v<0 for v in L4))
print('leg outreach->funded close',stats(L3))
print('with out',sum(1 for x in deals if x['out']),'with eng',sum(1 for x in deals if x['eng']),'in file',sum(x['inc'] for x in deals))
fc=[x for x in deals if x['stage']=='Funded - Closed']
print('funded',len(fc),'with out',sum(1 for x in fc if x['out']),'with eng',sum(1 for x in fc if x['eng']),'in file',sum(x['inc'] for x in fc))
L5=[(x['cl']-x['eng']).days for x in fc if x['eng'] and x['cl']]; print('engaged->funded',stats(L5))
# dispositions
ld=[x for x in deals if x['stage']=='Lost/Dead']
print('lost',len(ld),'in file',sum(x['inc'] for x in ld))
print(collections.Counter((x['c']['lead_disposition'] if x['c'] else 'NOT IN FILE') for x in ld))
print(collections.Counter((x['c']['lead_disposition_detail'] if x['c'] else 'NOT IN FILE') for x in ld))
print(collections.Counter((x['c']['lifecyclestage'] if x['c'] else 'NOT IN FILE') for x in deals))
print('unique companies',len({x['company_id'] for x in deals}))
# csv
with open(B+'research/stage-timing/hubspot-cycle.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['deal_id','company_name','stage_label','createdate','closedate','days_to_close','outreach_date','engaged_date'])
    for x in deals:
        closed=x['stage'] in('Funded - Closed','Lost/Dead') and x['cl']
        w.writerow([x['deal_id'],x['company_name'],x['stage'],x['cd'],x['cl'] or '',(x['cl']-x['cd']).days if closed else '',x['out'] or '',x['eng'] or ''])
