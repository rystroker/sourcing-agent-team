import sys,csv,collections,datetime as dt
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
p='/private/tmp/claude-501/-Users-stroker-Desktop-ClaudeGTM/51b33429-1702-4271-b794-3f507e53c62a/scratchpad/drive/journey/wb.xlsx'
CUT=dt.date(2026,10,30); B=dt.date(1899,12,30)
def D(x): return B+dt.timedelta(days=int(x)) if isinstance(x,float) else None
def addm(d,m):
    y=d.year+(d.month-1+m)//12; mo=(d.month-1+m)%12+1
    import calendar; return dt.date(y,mo,min(d.day,calendar.monthrange(y,mo)[1]))
z,ss,sh=xl.sheets(p); T=dict(sh)
def load(n,skip):
    it=xl.rows(z,ss,T[n])
    for _ in range(skip): next(it)
    h=next(it); return {k:i for i,k in enumerate(h)},list(it)
g=lambda r,j: r[j] if j<len(r) else None
lx,lr=load('Lots',3); bx,br=load('By Plat',2)
teamlots={r[0]:g(r,bx['Lots on plat (team read)']) for r in br if r and r[0]}
bplatdate={r[0]:g(r,bx['Plat date']) for r in br if r and r[0]}
P=lx['Plat (map book / page)'];PL=lx['5 Final plat recorded'];PE=lx['10 Building permit issued'];SC=lx['In scope? (1/0)'];PH=lx['Path (provisional)']
plats={}; lotrows=[]; prepermit=0; lots_in_scope=0
for r in lr:
    if not r or g(r,SC) not in (1.0,'1'): continue
    lots_in_scope+=1
    p_=g(r,P); pl=D(g(r,PL)); pe=D(g(r,PE))
    if pl is None: continue
    d=plats.setdefault(p_,{'plat':pl,'perm':[],'path':collections.Counter(),'n':0}); d['n']+=1
    if g(r,PH): d['path'][g(r,PH)]+=1
    if pe is not None and pe<pl: prepermit+=1; pe=None
    if pe is not None: d['perm'].append(pe)
    lotrows.append((p_,pl,pe,g(r,PH)))
out=[]
for p_,d in plats.items():
    tl=teamlots.get(p_); tl=int(tl) if isinstance(tl,float) else None
    fp=min(d['perm']) if d['perm'] else None
    path=d['path'].most_common(1)[0][0] if d['path'] else ''
    obs=(CUT-d['plat']).days/30.4375
    mp=(fp-d['plat']).days/30.4375 if fp else None
    out.append(dict(id=p_,plat=d['plat'],lots=tl,inscope=d['n'],path=path,fp=fp,mp=mp,obs=obs))
with open('/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/plat-hazard.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['plat_id','plat_date','lots_on_plat_team_read','in_scope_lots_with_plat_date','path','first_permit_date','months_to_first_permit','observed_months'])
    for o in sorted(out,key=lambda o:o['plat']): w.writerow([o['id'],o['plat'],o['lots'] if o['lots'] is not None else '',o['inscope'],o['path'],o['fp'] or '',f"{o['mp']:.1f}" if o['mp'] is not None else '',f"{o['obs']:.1f}"])
def inb(o): return o['lots'] is not None and 10<=o['lots']<=70
def hazard(items,ms=(0,3,6,9,12,18,24),key=lambda o:o):
    print('| m (months since plat) | at risk (no permit by m, observed >= m) | next 6m: evaluable | permit in 6m | share | censored | next 12m: evaluable | permit in 12m | share | censored |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for m in ms:
        ar=[o for o in items if o['plat']<=addm(CUT,-m) and not (o['fp'] and o['fp']<=addm(o['plat'],m))]
        row=[m,len(ar)]
        for w in (6,12):
            ev=[o for o in ar if addm(o['plat'],m+w)<=CUT]
            hit=sum(1 for o in ev if o['fp'] and o['fp']<=addm(o['plat'],m+w))
            row+= [len(ev),hit,f"{hit/len(ev):.1%}" if ev else 'n/a',len(ar)-len(ev)]
        print('| '+' | '.join(map(str,row))+' |')
def km(items,ts=(3,6,12,18,24,36),wt=lambda o:o['lots']):
    ev=[(o['mp'] if o['fp'] else o['obs'],1 if o['fp'] else 0,o) for o in items]
    ev.sort(key=lambda x:x[0])
    print('| t months | S(t) no permit yet | plats at risk | lots at risk (team read) | events by t (plats) | censored by t |')
    print('|---|---|---|---|---|---|')
    for t in ts:
        S=1.0
        for tm,e,o in ev:
            if tm>t: break
            if e:
                nr=sum(1 for x in ev if x[0]>=tm); S*=1-1/nr
        ar=[x[2] for x in ev if x[0]>=t]
        lots=sum(o['lots'] or 0 for o in ar)
        print(f"| {t} | {S:.1%} | {len(ar)} | {lots} | {sum(1 for x in ev if x[1] and x[0]<=t)} | {sum(1 for x in ev if not x[1] and x[0]<t)} |")
def sec(t): print('\n'+t)
print('N dated plats',len(out),'band',sum(inb(o) for o in out),'with team lots',sum(o['lots'] is not None for o in out),'permitted',sum(1 for o in out if o['fp']),'band permitted',sum(1 for o in out if o['fp'] and inb(o)))
print('in-scope lots',lots_in_scope,'lots with plat date',len(lotrows),'pre-plat permits dropped',prepermit)
print('plat date range',min(o['plat'] for o in out),max(o['plat'] for o in out))
sec('T1 ALL'); hazard(out)
sec('T1 BAND'); hazard([o for o in out if inb(o)])
sec('T1 recent 2020+ BAND'); hazard([o for o in out if inb(o) and o['plat'].year>=2020])
sec('T2 ALL'); km(out)
sec('T2 BAND'); km([o for o in out if inb(o)])
sec('T3')
print('| plat year | all: plats | with permit | share | 10-70: plats | with permit | share |\n|---|---|---|---|---|---|---|')
for y in range(2020,2027):
    a=[o for o in out if o['plat'].year==y]; b=[o for o in a if inb(o)]
    f=lambda x:(len(x),sum(1 for o in x if o['fp']),f"{sum(1 for o in x if o['fp'])/len(x):.0%}" if x else 'n/a')
    print('|',y,'|',*f(a),'|',*f(b),'|')
sec('T3 pre-2020')
a=[o for o in out if o['plat'].year<2020]; print(len(a),sum(1 for o in a if o['fp']))
sec('T4 lot level band')
lotitems=[]
for p_,pl,pe,ph in lotrows:
    tl=teamlots.get(p_)
    if isinstance(tl,float) and 10<=tl<=70: lotitems.append(dict(plat=pl,fp=pe,obs=(CUT-pl).days/30.4375,mp=(pe-pl).days/30.4375 if pe else None,lots=1,path=ph))
print('band lots',len(lotitems),'permitted',sum(1 for o in lotitems if o['fp']))
hazard(lotitems)
sec('T5 path')
print('path counts plats',collections.Counter(o['path'] or 'blank' for o in out))
for pa in ('Builder-developed','Developer-delivered'):
    for lab,fl in (('all',lambda o:True),('10-70',inb)):
        it=[o for o in out if o['path']==pa and fl(o)]
        print('\n',pa,lab,'n',len(it),'permitted',sum(1 for o in it if o['fp'])); km(it,ts=(6,12,24))
