#!/usr/bin/env python3 -I
"""Piece 3: size and rank the builders the cleanup returns to a blank owner (runs/2026-11-28/cleanup-ron-list.csv).
Joins: cleanup-pulls (HubSpot snapshot 2026-11-28 12:10 ET), Keenan's sheet snapshot 2026-11-27, candidates.csv (Call List rules).
Read-only. Writes returned-pool-ranked.csv and returned-pool-summary.json beside this file."""
import csv, os, re, json, collections, datetime as dt, difflib
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P=lambda *a:os.path.join(ROOT,*a)
rd=lambda p,**k:list(csv.DictReader(open(p,encoding='utf-8'),**k))
TODAY=dt.date(2026,11,28)
SUF=r"\b(llc|inc|incorporated|co|corp|corporation|company|ltd|lp|llp|lc|pllc|the|of|and)\b"
def norm(s):
    s=s.lower().replace('&',' and ')
    s=re.sub(r"[^a-z0-9 ]"," ",s); s=re.sub(SUF," ",s); return re.sub(r"\s+"," ",s).strip()
ret=[x for x in rd(P('runs/2026-11-28/cleanup-ron-list.csv')) if x['action']=='RETURN_TO_POOL']
comp={}
for who in('ben','mike','chris'):
    for x in rd(P('runs/2026-11-28/cleanup-pulls',f'companies_{who}.tsv'),delimiter='\t'): comp[x['hs_object_id']]=x
deals=collections.defaultdict(list)
for who in('ben','mike','chris'):
    for x in rd(P('runs/2026-11-28/cleanup-pulls',f'deals_{who}.tsv'),delimiter='\t'):
        deals[x['Company [hs_object_id]']].append((x['Deal Stage [dealstage]'].split(' (')[0],x['Create Date [createdate]']))
builders=rd(P('data/sheet-2026-11-27/builders.csv'))
projects=rd(P('data/sheet-2026-11-27/projects.csv'))
cands=rd(P('runs/2026-11-28/candidates.csv'))
bn={}
for b in builders: bn.setdefault(norm(b['builder']),[]).append(b['builder'])
keys=list(bn)
pj=collections.defaultdict(list)
for p in projects: pj[p['builder']].append(p)
cb=collections.defaultdict(list)
for c in cands: cb[c['builder']].append(c)
def iso(d):
    m=re.match(r"(\d{4}-\d{2}-\d{2})",d or ''); return m.group(1) if m else ''
def ms(v):
    try: return dt.datetime.fromtimestamp(int(v)/1000,dt.timezone.utc).date().isoformat()
    except: return ''
out=[]
for r in ret:
    cid=r['company_id']; c=comp.get(cid,{})
    n=norm(r['name']); how='';sb=''
    if n in bn and len(bn[n])==1: sb=bn[n][0]; how='exact (normalized name)'
    elif n in bn: sb=bn[n][0]; how='exact, '+str(len(bn[n]))+' sheet builders share the name'
    else:
        m=difflib.get_close_matches(n,keys,n=1,cutoff=0.93)
        if m and len(n)>=6: sb=bn[m[0]][0]; how='fuzzy (>=0.93): verify'
    rows=pj.get(sb,[]) if sb else []
    dated=[p for p in rows if iso(p['entered_stage_on'])]
    newest=max(dated,key=lambda p:iso(p['entered_stage_on'])) if dated else (rows[0] if rows else None)
    cs=cb.get(sb,[]) if sb else []
    sec=[x['section'] for x in cs if x['status']=='candidate']
    bestsec=''
    for s in('ranked','unverified stage','stale filing','other project'):
        if s in sec: bestsec=s;break
    fit=[x for x in cs if x['status']=='candidate']
    dq=(c.get('lead_quality','').strip().lower()=='bad') or r['pool_status']=='Disqualified'
    lq=c.get('lead_quality','')
    ds=deals.get(cid,[])
    lastc=ms(c.get('notes_last_contacted','')) or ''
    quiet=(TODAY-dt.date.fromisoformat(lastc)).days if lastc else ''
    flags=r['flags']
    notb='NAME_REVIEW_NOT_A_BUILDER' in flags
    out.append(dict(company_id=cid,name=r['name'],prev_owner=r['previous_owner'] or r['current_owner'],category=r['category'],pool_status=r['pool_status'],
      lifecycle=r['lifecycle_stage'],state=c.get('state',''),sub_type=c.get('company_sub_type',''),lead_quality=lq,
      last_touch=lastc,quiet_days=quiet,logged_contacts=r['logged_contacts'],last_reply_or_meeting=r['last_reply_or_meeting'],
      deals='; '.join(f"{s} {d}" for s,d in ds),n_deals=len(ds),flags=flags,
      sheet_builder=sb,match=how,sheet_projects=len(rows),
      newest_filing=(iso(newest['entered_stage_on']) if newest else ''),newest_stage=(newest['stage'] if newest else ''),newest_type=(newest['type'] if newest else ''),
      newest_lots=(newest['lots'] if newest else ''),newest_project=(newest['project'] if newest else ''),metro=(newest['metro'] if newest else ''),
      buybox_projects=len(fit),call_list_section=bestsec,dq=('yes' if dq else ''),not_a_builder=('yes' if notb else '')))
ST={'texas':'TX','north carolina':'NC','georgia':'GA','florida':'FL','california':'CA'}
for x in out:
    st=x['state'].strip(); x['state']=ST.get(st.lower(),st)
    cat=x['category']; fz='fuzzy' in x['match']
    x['dq']='yes' if (x['lead_quality'].lower().startswith('bad') or x['pool_status']=='Disqualified') else ''
    x['open_deal']='yes' if 'OPEN_OR_HOLD_DEAL' in x['flags'] else ''
    x['warm_90d']='yes' if ('REPLIED_TO_SOMEONE_ELSE_IN_90D' in x['flags'] or 'CHRIS_REPLY_OR_MEETING_IN_90D' in x['flags']) else ''
    x['lost_deal_before']='yes' if 'Lost/Dead' in x['deals'] else ''
    blocked = x['dq'] or x['not_a_builder'] or x['open_deal']
    if blocked: lane='X blocked (DQ / Bad lead / not a builder / open deal)'
    elif x['sheet_builder'] and not fz and x['buybox_projects'] and x['call_list_section'] in('ranked','stale filing'): lane='L1 buy-box project, dated (already on the Call List window or stale list)'
    elif x['sheet_builder'] and not fz and x['buybox_projects']: lane='L2 buy-box project, plat undated'
    elif x['sheet_builder'] and not fz and x['sheet_projects']: lane='L3 on Keenan sheet, project not a fit today'
    elif fz: lane='L3b fuzzy sheet match: a person verifies'
    elif x['state'] in('TX','NC','GA'): lane='L4 no sheet match, market state (no filing signal)'
    else: lane='L5 outside the five sheet metros or state not on record (no filing signal)'
    x['lane']=lane
    # within-lane order: warm replies, engaged-before, never contacted, started, finished, over-worked
    order={'Engaged before, now cold':1,'Never contacted':2,'Started, unfinished (1-3)':3,'Finished, no reply (4-9)':4,'Over-worked, no reply (10+)':5}
    qd=int(x['quiet_days']) if str(x['quiet_days']).isdigit() else None
    qb=0 if (qd is None or 90<=qd<365) else (1 if qd>=365 else 2)   # fresh-start test: 3-11 months about cold rate, 12+ about half, under 90 days is not a fresh start
    x['quiet_bucket']={0:'never touched or 90-364 days',1:'365+ days',2:'under 90 days: not a fresh start'}[qb]
    x['_o']=(0 if x['warm_90d'] else 1, order.get(cat,9), qb, -(qd or 0) if qb==0 else (qd or 0))
out.sort(key=lambda x:(x['lane'],x['_o']))
for i,x in enumerate(out,1): x['pool_rank']=i
fnames=['pool_rank','lane','quiet_bucket']+[k for k in out[0] if k not in('pool_rank','lane','_o','quiet_bucket')]

w=csv.DictWriter(open(P('research/supply/returned-pool-ranked.csv'),'w',newline='',encoding='utf-8'),fieldnames=fnames,extrasaction='ignore');w.writeheader();w.writerows(out)
C=collections.Counter
print('returned',len(out))
print(C(x['lane'] for x in out))
for lane in sorted(set(x['lane'] for x in out)):
    L=[x for x in out if x['lane']==lane]
    print('\n',lane,len(L)); print('  category',dict(C(x['category'] for x in L))); print('  warm90',sum(1 for x in L if x['warm_90d']),'lost deal',sum(1 for x in L if x['lost_deal_before']),'with a deal',sum(1 for x in L if x['n_deals']))
    print('  state',dict(C(x['state'] for x in L).most_common(6)))
    print('  quiet>=90d',sum(1 for x in L if str(x['quiet_days']).isdigit() and int(x['quiet_days'])>=90),'never touched',sum(1 for x in L if not x['last_touch']))
