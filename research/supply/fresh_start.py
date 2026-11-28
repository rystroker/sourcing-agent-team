#!/usr/bin/env python3 -I
"""Piece 2: fresh-start test on HubSpot history (pulls in research/supply/raw/, 2026-11-28).
Episode = a day-or-month cluster of team outbound touches (email or call, any owner, Homebuilder-tagged company) that starts
(a) with the builder's first-ever touch (COLD), or (b) at least G calendar months after the previous touch (RE-TOUCH).
Reply = inbound email or logged meeting in the episode month or the next two (approx 0-90 days; month resolution).
Quiet = no inbound email or meeting in the 3 months before the episode. Episodes in the last 3 data months are censored out.
Prints tables; writes fresh-start-episodes.csv."""
import csv, os, glob, math, collections, datetime as dt, re, json
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW=os.path.join(ROOT,'research/supply/raw')
def mi(d):  # 'YYYY-MM...' -> month index
    return int(d[:4])*12+int(d[5:7])-1
def rows(pattern):
    out=[]
    for f in sorted(glob.glob(os.path.join(RAW,pattern))):
        L=[l.rstrip('\n') for l in open(f,encoding='utf-8') if l.strip() and not l.startswith('#')]
        if not L: continue
        hdr=L[0].split('\t')
        for l in L[1:]:
            v=l.split('\t')
            if len(v)==len(hdr): out.append(dict(zip(hdr,v)))
    return out
def col(r,key):
    for k in r:
        if key in k: return r[k]
def monthly(name):
    ev=collections.defaultdict(lambda:collections.defaultdict(int))
    for r in rows(name+'__*.tsv'):
        ev[col(r,'Company')][mi(col(r,'Activity date'))]+=int(col(r,'Count'))
    return ev
def pre(name):
    mn={};mx={}
    for r in rows(name+'__*.tsv'):
        c=col(r,'Company'); a=col(r,'MIN|'); b=col(r,'MAX|')
        mn[c]=min(mn.get(c,a),a); mx[c]=max(mx.get(c,b),b)
    return mn,mx
if __name__=='__main__':
    we=monthly('W_E'); wc=monthly('W_C'); wi=monthly('W_I'); wm=monthly('W_M')
    emn,emx=pre('E_OUT_PRE'); cmn,cmx=pre('C_OUT_PRE'); imn,imx=pre('I_PRE'); mmn,mmx=pre('M_PRE')
    END=mi('2026-11-28'); LAST_OK=END-3   # episode month must be <= Aug 2026 so that m+2 <= Oct 2026 (Nov is partial)
    comps=set(we)|set(wc)
    # per company: touch months in window, inbound months in window
    eps=[]
    for c in comps:
        tm=sorted(set(we[c])|set(wc[c]))
        inb=sorted(set(wi.get(c,{}))|set(wm.get(c,{})))
        prior_out=[x for x in (emx.get(c),cmx.get(c)) if x]
        prior_out_max=max(prior_out)[:7] if prior_out else None
        prior_first=[x for x in (emn.get(c),cmn.get(c)) if x]
        prior_in=[x for x in (imx.get(c),mmx.get(c)) if x]
        prior_in_max=max(prior_in)[:7] if prior_in else None
        last=mi(prior_out_max) if prior_out_max else None
        for m in tm:
            if last is None: kind='COLD'; gap=None
            else:
                gap=m-last
                if gap<3: last=m; continue
                kind='RETOUCH'
            # inbound before m (any time): window or pre-window
            prior_reply = (prior_in_max is not None) or any(x<m for x in inb)
            quiet = not any(m-3<=x<m for x in inb) and not (prior_in_max and mi(prior_in_max)>=m-3)
            rep3 = any(m<=x<=m+2 for x in inb); rep2=any(m<=x<=m+1 for x in inb); rep1=any(x==m for x in inb)
            eps.append(dict(company=c,month=m,kind=kind,gap=gap,prior_reply=prior_reply,quiet=quiet,rep3=rep3,rep2=rep2,rep1=rep1,censored=m>LAST_OK,
                            first_in_window=(m==tm[0]),ntouch_in_month=we[c].get(m,0)+wc[c].get(m,0)))
            last=m
    def wilson(k,n,z=1.96):
        if n==0: return (0,0)
        p=k/n; d=1+z*z/n; ce=(p+z*z/(2*n))/d; hw=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (ce-hw,ce+hw)
    def fisher_p(a,b,c,d):
        # two-sided Fisher exact via hypergeometric (small n ok)
        n=a+b+c+d; r1=a+b; c1=a+c
        def pr(x): return math.comb(r1,x)*math.comb(n-r1,c1-x)/math.comb(n,c1)
        p0=pr(a); lo=max(0,c1-(n-r1)); hi=min(r1,c1)
        return sum(pr(x) for x in range(lo,hi+1) if pr(x)<=p0*(1+1e-9))
    def cls(e):
        if e['kind']=='COLD': return 'COLD first touch'
        g=e['gap']; return 'RE-TOUCH 3-5 mo' if g<6 else 'RE-TOUCH 6-11 mo' if g<12 else 'RE-TOUCH 12+ mo'
    use=[e for e in eps if not e['censored']]
    for e in eps: e['class']=cls(e)
    w=csv.DictWriter(open(os.path.join(ROOT,'research/supply/fresh-start-episodes.csv'),'w',newline=''),fieldnames=list(eps[0]));w.writeheader();w.writerows(eps)
    print('companies with in-window touches',len(comps),'episodes',len(eps),'uncensored',len(use))
    def table(title,filt,key='rep3'):
        print('\n##',title)
        print('| cohort | episodes | companies | replied | rate | 95% CI | p vs cold |'); print('|---|---|---|---|---|---|---|')
        base=[e for e in use if filt(e) and e['class']=='COLD first touch']
        kb=sum(e[key] for e in base); nb=len(base)
        for k in ['COLD first touch','RE-TOUCH 3-5 mo','RE-TOUCH 6-11 mo','RE-TOUCH 12+ mo','RE-TOUCH ALL (3+ mo)']:
            S=[e for e in use if filt(e) and (e['class']==k or (k.startswith('RE-TOUCH ALL') and e['kind']=='RETOUCH'))]
            n=len(S); kk=sum(e[key] for e in S)
            lo,hi=wilson(kk,n); p='' if k.startswith('COLD') or n==0 or nb==0 else f"{fisher_p(kk,n-kk,kb,nb-kb):.3f}"
            print(f"| {k} | {n} | {len(set(e['company'] for e in S))} | {kk} | {100*kk/n if n else 0:.1f}% | {100*lo:.1f}-{100*hi:.1f}% | {p} |")
    table('A. Never replied before, quiet 3 months, reply in episode month +2',lambda e:(not e['prior_reply']))
    table('B. Same, reply in episode month +1',lambda e:(not e['prior_reply']),'rep2')
    table('C. Replied before (any time), quiet 3 months',lambda e:e['prior_reply'] and e['quiet'])
    table('D. Never replied before, first in-window episode only',lambda e:(not e['prior_reply']) and e['first_in_window'])
    table('E. All episodes (no reply-history filter)',lambda e:True)
