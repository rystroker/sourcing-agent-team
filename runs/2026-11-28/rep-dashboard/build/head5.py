# Round 5. RULE: every pre-filled fact on a card comes from ONE record of THAT builder
# (ben-callsheet.json row, warm_last_reply.json entry, loan-status-*.csv rows with the same key),
# carries that record's source, else the field says "Ask on the call". No matching across builders.
import json,re,collections,os,csv
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
RD=HERE+'../'
s=open(HERE+'frameworks.round1.html').read()
B=json.loads(re.search(r'const B=(\[.*?\]);\nconst HS',s,re.S).group(1))   # layout base: market, why, also, last, hist, contacts
C=json.load(open(RD+'ben-callsheet.json'))
WL={v['plan_order']:v for k,v in json.load(open(RD+'callsheet-pulls/warm_last_reply.json')).items() if k!='_meta'}
LS=collections.defaultdict(list)
for f in 'abc':
    for row in list(csv.reader(open(RD+'../loan-status-%s.csv'%f)))[1:]: LS[row[0]].append(row)
def fmt(t):
    if re.search(r'ext|x\d',t,re.I): return t
    d=re.sub(r'\D','',t)
    if len(d)==11 and d[0]=='1': d=d[1:]
    return '(%s) %s-%s'%(d[:3],d[3:6],d[6:]) if len(d)==10 else t
LC={'2 - Sales Ready':'Sales Ready (in conversation)','3 - Working':'Working (we have reached out; not marked Engaged)','4 - Engaged':'Engaged (they replied, called or met)','6 - Customer':'Customer (has funded with us)'}
FIELD={'Project & location':('Project name, street, city, state','dealname, street, city, state'),
 'Lots':('Number of units','number_of_units'),'Site stage':('Collateral type (Finished Lots, Entitled Land or Finished Homes)','collateral_type'),
 'Decision maker':('Associated contact','associated contact'),'Loan type':('Product name','product_name'),
 'Recourse':('Recourse','recourse'),'Loan amount':('Requested loan amount','requested_loan_amount'),
 'Timing':('Requested close date','requested_close_date'),'Current lender':('Deal note (no field)','notes only')}
ORDER=['Project & location','Lots','Site stage','Loan type','Recourse','Loan amount','Timing','Current lender','Decision maker']
ASK='Ask on the call'
REASON={'Wake':'Wake County has no mortgage records','no stage date':'the sheet has no filing date for this project','tier 4':'it has not been screened yet'}
PROD=re.compile(r'(AD&C|A&D|construction loans?|vertical(?: townhomes?)?|bridge|lot loans?|land[- ]bank\w*(?: facility)?)',re.I)
def sfchip(k,sfv):
    st={'have':'have','partial':'part'}.get(sfv['status'],'get')
    return {'k':k,'s':st,'v':sfv['value'] if st!='get' else ASK,'full':sfv['value'],'src':sfv.get('source') or ''}
def records(c,w):
    """builder-side records of THIS builder: (text, source)"""
    out=[]
    sf=c['submission_facts']['loan_type_and_structure']
    if sf['status']!='the call must get this' and sf.get('source'): out.append((sf['value'],sf['source']))
    if w:
        lr=w['last_reply']
        if not lr['auto_reply']: out.append((lr['gist'],lr['source']))
        for e in lr.get('earlier',[]): 
            if not e['auto_reply']: out.append((e['gist'],e['source']))
    return out
def loan_rows(c):
    rows=[r for r in LS.get(c['key'],[]) if r[15].lower().startswith('yes')]
    g=collections.OrderedDict()
    for r in rows:
        lender=r[5].split(' (')[0]; done=r[9].lower().startswith('satisf')
        g.setdefault((lender,done,r[13]),[]).append(r)
    return g
def money(x):
    try: return '${:,.0f}'.format(float(x))
    except: return x
def fin_for(c,rows):
    fl=c['financing_line']
    m=re.match(r'not on record \(loan screen not run: (.*)\)$',fl)
    key=m.group(1) if m else None
    if not key and fl.split(';')[0].find('not screened')>=0: key='no stage date'
    if key:
        why=[v for k,v in REASON.items() if k in key][0]
        return 'Financing: not checked. '+why[0].upper()+why[1:]+'. Ask who finances it.', 'Source: callsheet financing_line (loan screen not run)'
    txt=re.sub(r'screen says \w+ \(\d\.\d+\): ','',fl)
    txt=re.sub(r'; the project already has a lender( and homes are closing)?','',txt)
    i=txt.rfind('(Elementix'); src='Elementix'
    if i>0: src=txt[i+1:].rstrip(')').strip(); txt=txt[:i].strip()
    if rows:
        parts=[]
        for (lender,done,lt),rs in rows.items():
            tot=sum(float(r[4]) for r in rs if r[4].replace('.','').isdigit())
            dates=sorted(r[3] for r in rs)
            parts.append('%d loan%s from %s, %s, recorded %s, type %s, %s'%(len(rs),'' if len(rs)==1 else 's',lender+(' (name as in Elementix)' if lender.isupper() else ''),money(tot),dates[0] if len(dates)==1 else dates[0]+' to '+dates[-1],lt or 'not on record','satisfied' if done else 'open or unknown (no satisfaction on record)'))
        bl=re.search(r'bank line: ([^;]*?)(?:\(|$)',txt)
        out='Recorded on this project (Elementix loan-status): '+'; '.join(parts)+'.'+((' Talking point, a bank line (not on this project): '+bl.group(1).strip()+'.') if bl else '')
        return out,'Source: Elementix loan-status, checked 2026-11-28'
    return txt,'Source: '+src
def lender_chip(c,rows,fin):
    parts=[];srcs=[]
    lm=c['lender_mentions_hubspot']
    if isinstance(lm,list):
        for x in lm: parts.append('Told us: '+x['text']); srcs.append(x['source'])
    for (lender,done,lt),rs in rows.items():
        nm=lender+(' (name as in Elementix)' if lender.isupper() else '')
        parts.append(('Past lender '+nm+' (loans satisfied)') if done else ('Recorded on this project: '+nm+', type '+(lt or 'not on record'))); srcs.append('Elementix loan-status')
    if not parts and c['submission_facts']['current_lender']['status']=='partial' and not fin.startswith('Financing: not checked'):
        first=fin.split(';')[0].split('. ')[0]
        parts.append('See Financing on record: '+first); srcs.append('Elementix, callsheet financing_line')
    if not parts: return {'k':'Current lender','s':'get','v':ASK,'full':'','src':''}
    if not any(p.startswith(('Recorded','Past')) for p in parts): parts.append('no loan on this project on record')
    v=' · '.join(parts)+'; confirm'
    return {'k':'Current lender','s':'part','v':v,'full':v,'src':'; '.join(srcs)}
def rank_chip(c,r,w):
    recs=records(c,w); loan={'k':'Loan type','s':'get','v':ASK,'full':'the call must get this','src':''}; rec={'k':'Recourse','s':'get','v':ASK,'full':'the call must get this','src':''}
    for t,src in recs:
        m=PROD.findall(t)
        if m and loan['s']=='get':
            v='Asked about: '+', '.join(dict.fromkeys(x.lower() for x in m))+' (their words); confirm'; loan.update(s='part',v=v,full=t,src=src)
        if re.search(r'non-?recourse',t,re.I) and rec['s']=='get' and src!=(c['submission_facts']['loan_type_and_structure'].get('source') and None):
            rec.update(s='part',v='Non-recourse (their words); confirm for this project',full=t,src=src)
    return loan,rec

base_flags_cb=[]
for r in B:
    c=C[r['o']-1]; assert int(c['order'])==r['o']; r['k']=r['n']
    w=WL.get(r['o']); sf=c['submission_facts']
    # contacts: this builder's own list, best first (Disqualified last, no phone after phone)
    for ct in r['contacts']:
        for p in ct['ph']:
            m=re.search(r'ext\.?\s*(\d+)',p['t'],re.I)
            if m: p['h']=p['h']+';ext='+m.group(1)
            p['t']=fmt(p['t'])
        ct['phraw']=fmt(ct['phraw'])
    disq=lambda ct:any('Disqualified' in f for f in ct['fl'])
    r['contacts']=sorted(r['contacts'],key=lambda ct:(disq(ct),not ct['ph']))
    note=None
    if w:
        note=w['last_reply'].get('note_for_call','')
        mm=re.search(r'(\S+@\S+) is dead',note or '')
        if mm:
            for ct in r['contacts']:
                if ct['em']==mm.group(1): ct['em']=''
    call=[ct for ct in r['contacts'] if ct['ph'] and not disq(ct)]
    r['dial']=bool(call); r['nodial']='' if call else ('no contact on record' if not r['contacts'] else 'no phone on record'); r['dayn']=1
    r['dual']=any('identity unresolved' in f for f in c['flags'])
    # flags: callsheet flags as they are; callbacks to their own banner
    r['cb']=None
    for f in list(r['flags']):
        if 'Dec 1' in f: r['cb']=f; r['flags'].remove(f); r['b']='Callback'
    r['flags']=[f.replace('Confirm before you call.','Confirm which company on the call.') for f in r['flags']]
    r['check']=any(('agree who calls' in f.lower()) or ('identity unresolved' in f.lower()) or ('unconfirmed' in f.lower()) for f in r['flags']+c['flags'])
    # warm why: THIS builder's warm_last_reply entry only
    if r['b']!='Rough':
        pp=c['past_projects']; n=pp.get('count',0)
        deals='Past deals with us: none on record'
        if n:
            st=collections.Counter(x['stage'] for x in pp['recent']); deals='Past deals with us: %d (%s)'%(n,', '.join('%d %s'%(v,k) for k,v in st.items()))
        lr=w['last_reply']; who=lr['from']['name']+(' ('+lr['from']['title']+')' if lr['from'].get('title') else '')
        if lr['auto_reply']:
            last='Not confirmed warm: only an automatic reply (%s)'%lr['date']; r['b']='Unconfirmed'
        else: last='Last real reply %s from %s'%(lr['date'],who)
        said=lr['gist']
        if not lr['auto_reply'] and w['last_contact_on_sheet']!=lr['date']: said+=' (The record on %s has no notes.)'%w['last_contact_on_sheet']
        for e in lr.get('earlier',[]): said+=' Earlier, %s from %s: %s (%s)'%(e['date'],e['from']['name']+(', '+e['from']['title'] if e['from'].get('title') else ''),e['gist'],e['source'])
        r['warm']={'last':last,'said':said,'lc':'Lifecycle: '+LC.get(c['hubspot_lifecycle'],c['hubspot_lifecycle']),'deals':deals,'src':lr['source']+'; HubSpot company, contacts and deals'}
        if r['b']=='Unconfirmed': r['warm']['lc']='Listed because it has a project worth calling about on record'
        if note and not (r['o'] in (13,)):
            note=note.replace('Ask Ben what was said on 2026-09-17; it is not logged.','Meeting 2026-09-17: no notes logged.')
            r['flags']=[note]+r['flags']
        if mm: r['warm']['src']+='. Removed %s: the reply said that address no longer exists.'%mm.group(1)
    if r['b']=='Unconfirmed' and w['last_reply'].get('note_for_call') and r['o']==13: r['flags']=[w['last_reply']['note_for_call']]+r['flags']
    # facts: financing, then the submission chips
    rows=loan_rows(c)
    r['fin'],fs=fin_for(c,rows); r['finsrc']=fs.replace('Source: ','')
    d={x['k']:x for x in r['chips']}   # layout base for project, lots, site stage (derived from the same callsheet submission_facts)
    chips=[d['Project & location'],d['Lots'],d['Site stage']]
    for x in chips:
        if x['s']=='get': x['v']=ASK
    st=d['Site stage']; mdays=re.search(r'\((\d+) days\)',st['full']); tail=st['full'].split(';',1)[1].strip() if ';' in st['full'] else ''
    st['full']=st['v']+(' (%s days ago)'%mdays.group(1) if mdays else '')+('; '+tail if tail else '')
    st['v']+='; pick '+('Finished Lots' if st['v'].startswith('Plat') else 'Entitled Land' if st['v'].startswith('Plan') else 'the option that fits')
    loan,rec=rank_chip(c,r,w)
    chips+= [loan,rec,{'k':'Loan amount','s':'get','v':ASK,'full':'the call must get this (and total project cost / budget)','src':''},{'k':'Timing','s':'get','v':ASK,'full':'the call must get this (when the money is needed; target close)','src':''},lender_chip(c,rows,r['fin'])]
    if call and call[0].get('t'):
        ct=call[0]; v='%s, %s'%(ct['n'],ct['t'])
        dq=[x['n'] for x in r['contacts'] if disq(x)]
        if dq: v+='; %s marked Disqualified: do not call'%', '.join(dq)
        if r['dual']: v='Confirm on the call which company builds this; see Who to reach'
        chips.append({'k':'Decision maker','s':'part' if r['dual'] else 'have','v':v,'full':v,'src':'HubSpot contact'})
    else: chips.append({'k':'Decision maker','s':'get','v':ASK,'full':'no senior contact with a phone on record','src':''})
    for x in chips: x['fl'],x['fi']=FIELD[x['k']]
    r['chips']=chips
    # Grand Living style note: a deed of lots to another builder, from this builder's own financing_line
    m=re.search(r"(\d{4}-\d\d-\d\d) deed to ([A-Z][\w ]+?) lists ([^;(]+?) lots",c['financing_line'])
    if m: r['flags']=["The builder's %s deed to %s lists %s lots (Elementix, decisions-loan.csv, checked 2026-11-27). Some of these lots may already be sold to another builder: confirm what is still yours to build before you pitch."%(m.group(1),m.group(2),m.group(3))]+r['flags']
