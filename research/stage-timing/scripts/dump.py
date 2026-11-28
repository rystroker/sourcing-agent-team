import sys
sys.path.insert(0,'/Users/stroker/Desktop/ClaudeGTM/research/stage-timing/scripts')
import xl
z,ss,sh=xl.sheets(sys.argv[1])
want=sys.argv[2]; lim=int(sys.argv[3]) if len(sys.argv)>3 else 60
for n,t in sh:
    if n==want:
        for i,r in enumerate(xl.rows(z,ss,t)):
            if i>=lim: break
            print(' | '.join(str(x)[:int(sys.argv[4]) if len(sys.argv)>4 else 200] for x in r if x is not None))
