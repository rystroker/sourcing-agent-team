import sys,re
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
z,ss,sh=xl.sheets(sys.argv[1])
pat=re.compile(r'mortg|loan|lender|financ|prelim|ldirl|plat|permit',re.I)
for n,t in sh:
    c=0;h=None
    for r in xl.rows(z,ss,t):
        c+=1
        if c==3 and False: pass
        if c in (1,2,3,4) and sum(x is not None for x in r)>=6 and h is None: h=r
    hh=[str(x) for x in (h or []) if x is not None]
    print('  sheet',n,'rows',c,'ncols',len(hh),'| matching cols:',[x for x in hh if pat.search(x)][:12])
