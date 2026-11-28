import sys,collections
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
z,ss,sh=xl.sheets(sys.argv[1])
t=dict(sh)['Timeline mapping']
it=xl.rows(z,ss,t); h=next(it); rows=list(it)
print(len(rows)); 
for j in range(88,len(h)): print(j,h[j])
for name in ['Mortgage Result (Elementix)','Mortgage Purpose','Mortgage Check','Chain Status','Cohort Flag','Tier']:
    j=h.index(name); c=collections.Counter(r[j] if j<len(r) else None for r in rows); print(name,c.most_common(12))
for j in (h.index('Mortgage Recording Date'),h.index('Mortgage Lender')):
    print(h[j],[r[j] for r in rows[:400] if j<len(r) and r[j]][:6])
