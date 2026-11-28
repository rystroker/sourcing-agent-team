import sys,collections,statistics as st
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
S=sys.argv[1]
def pct(v,p):
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1); return v[f]+(v[c]-v[f])*(k-f)
def summ(label,v):
    if not v: print(f'| {label} | 0 | - | - | - |'); return
    print(f'| {label} | {len(v)} | {st.median(v):.0f} | {pct(v,.25):.0f} | {pct(v,.75):.0f} |')
def load(path,sheet,hdr_row=0):
    z,ss,sh=xl.sheets(path); t=dict(sh)[sheet]; it=xl.rows(z,ss,t)
    for _ in range(hdr_row): next(it)
    h=next(it); return h,list(it)
def g(r,j): return r[j] if j<len(r) else None
# ---------- Journey Lots (header on row 3 => skip 2)
h,rows=load(S+'/journey/wb.xlsx','Lots',3)
ix={n:i for i,n in enumerate(h)}
P=ix['Plat (map book / page)'];PL=ix['5 Final plat recorded'];PE=ix['10 Building permit issued'];SC=ix['In scope? (1/0)']
OR=ix['Owner role (Developer / Builder / Buyer / ...)'] if 'Owner role (Developer / Builder / Buyer / ...)' in ix else None
print('Lots rows',len(rows)); print([n for n in h if n.startswith('Owner role')],[n for n in h if n.startswith('Path')],[n for n in h if n.startswith('Plat party')])
hb,rb=load(S+'/journey/wb.xlsx','By Plat',2); bx={n:i for i,n in enumerate(hb)}
lots={r[0]:g(r,bx['Lots on plat (team read)']) for r in rb if r and r[0]}
gis={r[0]:g(r,bx['Lots in GIS (rows on Lots)']) for r in rb if r and r[0]}
print('By Plat rows',len(rb),'with team lot count',sum(1 for v in lots.values() if v),'with GIS count>0',sum(1 for v in gis.values() if v))
def isnum(x): return isinstance(x,float)
def E(filt,label):
    d=[];nplat=0;nperm=0;both=0;neg=0
    for r in rows:
        if g(r,SC)!=1.0 and g(r,SC)!='1': continue
        if not filt(r): continue
        pl,pe=g(r,PL),g(r,PE)
        if isnum(pl): nplat+=1
        if isnum(pe): nperm+=1
        if isnum(pl) and isnum(pe):
            both+=1
            if pe<pl: neg+=1
            else: d.append(pe-pl)
    print(f'{label}: in-scope lots filtered with plat date={nplat}, permit date={nperm}, both={both}, permit before plat (excluded)={neg}')
    return d
print('\n## E1 Journey Lots: lot-level plat -> first permit (permit >= plat)')
print('| cut | n lots | median d | p25 | p75 |\n|---|---|---|---|---|')
d=E(lambda r:True,'all'); summ('all in-scope lots with both dates',d)
def band(r):
    n=lots.get(g(r,P)); return isinstance(n,float) and 10<=n<=70
d2=E(band,'10-70'); summ('plats 10-70 lots (By Plat team-read lot count)',d2)
d3=E(lambda r:lots.get(g(r,P)) is not None and isinstance(lots.get(g(r,P)),float) and lots.get(g(r,P))<10,'<10'); summ('plats <10 lots',d3)
d4=E(lambda r:isinstance(lots.get(g(r,P)),float) and lots.get(g(r,P))>70,'>70'); summ('plats >70 lots',d4)
# plat-level: first permit per plat
plat_first={};plat_plat={}
for r in rows:
    if g(r,SC) not in (1.0,'1'): continue
    p=g(r,P);pl,pe=g(r,PL),g(r,PE)
    if isnum(pl): plat_plat[p]=pl
    if isnum(pl) and isnum(pe) and pe>=pl: plat_first[p]=min(plat_first.get(p,1e9),pe)
pv=[plat_first[p]-plat_plat[p] for p in plat_first]
pvb=[plat_first[p]-plat_plat[p] for p in plat_first if isinstance(lots.get(p),float) and 10<=lots[p]<=70]
print('\n## E2 Journey: plat-level, first permit among lots on plat')
print('| cut | n plats | median d | p25 | p75 |\n|---|---|---|---|---|')
summ('all plats with a dated plat and >=1 permit on/after plat',pv); summ('same, 10-70 lots',pvb)
print('plats with dated plat (in-scope lots):',len(plat_plat),'; of which 10-70:',sum(1 for p in plat_plat if isinstance(lots.get(p),float) and 10<=lots[p]<=70))
# by recency of plat: plat recorded 2023+
# ---------- Owner role / path split
if 'Owner role (Developer / Builder / Buyer / ...)' not in ix:
    orc=[n for n in h if n.startswith('Owner role') and 'basis' not in n]
    OR=ix[orc[0]] if orc else None
pth=[n for n in h if n.startswith('Path') and 'basis' not in n]; PH=ix[pth[0]] if pth else None
if PH is not None:
    print('\n## E3 by Path (provisional)')
    print('| path | n | median d | p25 | p75 |\n|---|---|---|---|---|')
    for pv_ in ['Builder-developed','Developer-delivered']:
        dd=[g(r,PE)-g(r,PL) for r in rows if g(r,SC) in (1.0,'1') and g(r,PH)==pv_ and isnum(g(r,PL)) and isnum(g(r,PE)) and g(r,PE)>=g(r,PL)]
        summ(pv_,dd)
    print(collections.Counter(g(r,PH) for r in rows).most_common(6))
# ---------- Timeline: Full string
h2,r2=load(S+'/timeline/wb.xlsx','Full string',0); i2={n:i for i,n in enumerate(h2)}
print('\n## Timeline Full string (buyer mortgage view)')
print('rows',len(r2))
mr=i2['8. Mortgage Recording Date'];sm=i2['Days: Sale to Mortgage'];ch=i2['Chain']
print('closings with mortgage date:',sum(1 for r in r2 if isnum(g(r,mr))))
v=[g(r,sm) for r in r2 if isnum(g(r,sm))]
print('| measure | n | median | p25 | p75 |\n|---|---|---|---|---|'); summ('Days: Sale to Mortgage (buyer loan, after closing)',v)
v=[g(r,sm) for r in r2 if isnum(g(r,sm)) and g(r,sm)<0]; print('negative sale->mortgage n=',len(v))
h3,r3=load(S+'/timeline/wb.xlsx','Timeline mapping',0); i3={n:i for i,n in enumerate(h3)}
pp=i3['Days: Plat to Permit']; lp=i3['Lots in Plat']; cs=i3['Chain Status']
print('\n## E4 Timeline mapping: plat -> first permit per closed home (permit<=closing, per Method)')
print('| cut | n | median | p25 | p75 |\n|---|---|---|---|---|')
vals=[(g(r,pp),g(r,lp),g(r,cs)) for r in r3 if isnum(g(r,pp))]
summ('all homes with Days Plat to Permit (>=0)',[a for a,b,c in vals if a>=0])
print('negative n=',sum(1 for a,b,c in vals if a<0))
summ('Chain Status FULL CHAIN - in order',[a for a,b,c in vals if a>=0 and c=='FULL CHAIN - in order'])
summ('Lots in Plat 10-70',[a for a,b,c in vals if a>=0 and isnum(b) and 10<=b<=70])
summ('Lots in Plat <10',[a for a,b,c in vals if a>=0 and isnum(b) and b<10])
summ('Lots in Plat >70',[a for a,b,c in vals if a>=0 and isnum(b) and b>70])
dp=i3['Days: First Deed to Plat']
summ('Land deed -> plat (all, >=0)',[g(r,dp) for r in r3 if isnum(g(r,dp)) and g(r,dp)>=0])
mres=i3['Mortgage Result (Elementix)']; print(collections.Counter(g(r,mres) for r in r3).most_common())
mp=i3['Mortgage Purpose']; print(collections.Counter(g(r,mp) for r in r3).most_common())
