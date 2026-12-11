import sys,os,json,collections as C,datetime as dt
ROOT='/home/user/sourcing-agent-team';sys.path.insert(0,ROOT+'/scripts');os.chdir(ROOT)
import leads as LS, verify_rule as VR, unlock_queue as UQ
date='2026-12-10';day=dt.date.fromisoformat(date)
T=json.load(open('runs/2026-12-10/lead-triage.json'));A=json.load(open('runs/2026-12-10/lead-attached.json'))['rows']
FA=UQ.facts_loans();EX=LS.elementix_contacts(date)
rows=[(r,'new') for r in T['rows']]+[(a,'worked') for a in A]
G=[]
for r,src in rows:
    f=FA.get(r['id'],{})
    g=VR.gates(r,f,day,LS.contact_of(r,EX.get(r['id']),date),VR.tie_inputs(r,f,date))
    G.append((r,src,{k:list(g[k][:2]) for k in VR.GATES}))
def sig(st):
    s=st.lower()
    if 'plat in review' in s: return 'Plat submitted'
    if 'plat recorded' in s: return 'Plat approved'
    if 'plan filed' in s or 'psa in review' in s or 'upcoming' in s: return 'Plan submitted'
    return 'Plan approved'
def run(keenan):
    def hb(r,g):
        x=g['homebuilder']
        if keenan and x[0]=='unknown' and (r.get('builder_confidence') or '')=='confirmed': return ['pass','Keenan: confirmed']
        return x
    gates=[('Timing',lambda r,g:[g['timely']]),('Fit',lambda r,g:[hb(r,g),g['project']]),('Financing',lambda r,g:[g['not_financed']]),('Address',lambda r,g:[g['theirs']]),('Contact',lambda r,g:[g['reachable']])]
    cur=G;out={'signals':dict(C.Counter(sig(r.get('stage','')) for r,_,_ in G)),'total':len(G),'gates':[]}
    for n,fn in gates:
        res=C.Counter();keep=[]
        for r,src,g in cur:
            xs=fn(r,g)
            if all(x[0]=='pass' for x in xs): keep.append((r,src,g));continue
            x=next((x for x in xs if x[0]=='fail'),None) or next(x for x in xs if x[0]!='pass')
            res[(x[0],x[1][:50])]+=1
        out['gates'].append({'gate':n,'in':len(cur),'kept':len(keep),'detail':[[k[0],k[1],v] for k,v in res.most_common()]})
        cur=keep
    out['qualified']=[(r['builder'],r['project'],src) for r,src,_ in cur]
    return out
o={'engine':run(False),'keenan':run(True),'bc':{a+'|'+b:v for (a,b),v in C.Counter((r.get('builder_confidence') or '?', g['homebuilder'][0]) for r,_,g in G).items()}}
json.dump(o,open(sys.argv[1],'w'),indent=1)
for k in ('engine','keenan'):
    print(k,[(x['gate'],x['in'],x['kept']) for x in o[k]['gates']],len(o[k]['qualified']))
print(o['bc']);print(o['engine']['signals'])
