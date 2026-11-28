import sys,re
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
z,ss,sh=xl.sheets(sys.argv[1])
pat=re.compile(r'mortg|loan|lender|trust|dot\b|financ|bond|prelim|sketch|rezon|site plan|ldirl',re.I)
for n,t in sh:
    for i,r in enumerate(xl.rows(z,ss,t)):
        if i>5: break
        for j,x in enumerate(r):
            if isinstance(x,str) and len(x)<80 and pat.search(x): print(n,'row',i+1,'col',j,x)
