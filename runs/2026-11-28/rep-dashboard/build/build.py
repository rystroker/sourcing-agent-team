# Round 5. RULE: every pre-filled fact on a card comes from ONE record of THAT builder
# (ben-callsheet.json row, warm_last_reply.json entry, loan-status-*.csv rows with the same key),
# carries that record's source, else the field says "Ask on the call". No matching across builders.
import json,re,collections,os,csv
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
RD=HERE+'../'
CALLSHEET='ben-callsheet.json'   # one constant: switch to ben-callsheet-v2.json when the refill lands
WARM_REPLIES='callsheet-pulls/warm_last_reply.json'
s=open(HERE+'frameworks.round1.html').read()
B=json.loads(re.search(r'const B=(\[.*?\]);\nconst HS',s,re.S).group(1))   # layout base: market, why, also, last, hist, contacts
C=json.load(open(RD+CALLSHEET))
WL={v['plan_order']:v for k,v in json.load(open(RD+WARM_REPLIES)).items() if k!='_meta'}
LS=collections.defaultdict(list)
for f in 'abcd':
    for row in list(csv.reader(open(RD+'../loan-status-%s.csv'%f)))[1:]: LS[row[0]].append(row)
DEC={}
for row in csv.reader(open(RD+'../decisions-loan.csv')):
    if row and row[0] not in DEC: DEC[row[0]]=row[11] if len(row)>11 else ''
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
exec(open(HERE+'fin6.py').read())
TODAY='2026-11-30'
import datetime
def daysago(d): return (datetime.date.fromisoformat(TODAY)-datetime.date.fromisoformat(d)).days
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
ADDR={}
def loan_rows(c):
    rows=[r for r in LS.get(c['key'],[]) if r[15].lower().startswith('yes')]
    g=collections.OrderedDict()
    for r in rows:
        lender=r[5].split(' (')[0]; done=r[9].lower().startswith('satisf')
        am=re.search(r'LLC address [^,]*,\s*([A-Za-z ]+?)\s+([A-Z]{2})\)',r[5])
        if am: ADDR[lender]=am.group(1)+', '+am.group(2)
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
        extra=''
        om=re.search(r'other project ([^:(]+?):',fl); lr=[r for k_,v_ in LS.items() if k_.split('|')[1]==c['builder'] and k_!=c['key'] for r in v_]
        if om and lr:
            ls=[(r[5].split(' (')[0],money(r[4]),r[3]) for r in lr[:3]]
            extra=' Talking point: on their other project, %s, loans are recorded: '%om.group(1).strip()+'; '.join('%s %s (%s)'%x for x in ls)+'.'
        return 'Financing: not checked. '+why[0].upper()+why[1:]+'. Ask who finances it.'+extra, 'Source: not checked yet'
    txt=re.sub(r'screen says \w+ \(\d\.\d+\): ','',fl)
    txt=re.sub(r'; the project already has a lender( and homes are closing)?','',txt)
    txt=re.sub(r';?\s*other projects?[^;]*?(?:keep|drop|unsure) \(\d\.\d+\)','',txt)
    assert not re.search(r'\(\d\.\d+\)',txt),txt
    i=txt.rfind('(Elementix'); src='Elementix'
    if i>0: src=txt[i+1:].rstrip(')').strip(); txt=txt[:i].strip()
    if rows:
        parts=[]
        for (lender,done,lt),rs in rows.items():
            amts=[float(r[4]) for r in rs if r[4].replace('.','').isdigit()]
            amt=(money(amts[0])+' each') if len(set(amts))==1 and len(amts)>1 else money(sum(amts))
            dates=sorted(r[3] for r in rs)
            lots=(' (lots: '+rs[0][17]+')') if len(rs)==1 and rs[0][17] else ''
            parts.append('%d loan%s from %s, %s, recorded %s, type %s, %s%s'%(len(rs),'' if len(rs)==1 else 's',lender+(' (name as in Elementix)' if lender.isupper() else ''),amt,dates[0] if len(dates)==1 else dates[0]+' to '+dates[-1],lt or 'not on record','satisfied' if done else 'open or unknown (no satisfaction on record)',lots))
        bl=''
        i=txt.find('bank line: ')
        if i>=0:
            seg=txt[i+11:]
            j=seg.find('(Elementix'); seg=seg[:j] if j>=0 else seg
            seg=seg.strip()
            while seg.count('(')>seg.count(')'): seg=seg[:seg.rfind('(')].rstrip()
            if seg and not any(l[0] in seg for l in rows): bl=seg
        out='Recorded on this project (Elementix loan-status): '+'; '.join(parts)+'.'+((' Talking point, a bank line elsewhere (not on this project): '+bl+'.') if bl else '')
        return out,'Source: Elementix loan-status, checked 2026-11-28'
    return txt,'Source: '+src
def lender_chip(c,rows,fin,fsrc='Elementix'):
    parts=[];srcs=[]
    lm=c['lender_mentions_hubspot']
    if isinstance(lm,list):
        ln=c['last_note'] if isinstance(c['last_note'],dict) else {}
        for x in lm:
            sid=re.search(r'\d{6,}',x['source']); texted=bool(sid and sid.group(0) in str(ln.get('source','')) and re.search('text',ln.get('gist',''),re.I))
            said=bool(re.search(r'email|meeting|call',x['source'],re.I)) and not texted and not re.search(r'note',x['source'],re.I)
            parts.append(('Told us: ' if said else 'Our note (not stated by the builder on record): ')+x['text'].replace(' (research note, not builder-stated)','')); srcs.append(x['source'])
    op=[(l,t) for (l,d,t) in rows if not d]; pa=[l for (l,d,t) in rows if d]
    nm=lambda l:((l.title()+' LLC, a private lender ('+ADDR[l]+')') if l in ADDR else (l.title() if l.isupper() else l))
    if op:
        parts.append('Recorded on this project: '+', '.join(dict.fromkeys(nm(l) for l,t in op))+(lambda ts:(' ('+', '.join(ts)+')') if ts else '')(list(dict.fromkeys(t.split(' (')[0] for l,t in op if t and not t.startswith('unsure'))))); srcs.append('Elementix, checked 2026-11-28')
    if any((t or '').startswith('unsure') for l,t in op): parts[-1]+=': amount and type not confirmed'
    if pa: parts.append('Past lender '+', '.join(dict.fromkeys(nm(l) for l in pa))+' (loans satisfied)'); srcs.append('Elementix, checked 2026-11-28')
    if not parts and c['submission_facts']['current_lender']['status']=='partial' and not fin.startswith('Financing: not checked'):
        first=fin.split(';')[0].split('. ')[0]
        if len(first)>150: first=first[:150].rsplit(' ',1)[0]+' ...'
        parts.append('See Financing on record: '+first); srcs.append(r['finsrc'] if False else fsrc)
    if not parts: return {'k':'Current lender','s':'get','v':ASK,'full':'','src':''}
    v=' · '.join(parts)+'; confirm'
    srcs=list(dict.fromkeys(srcs))
    return {'k':'Current lender','s':'part','v':v,'full':v,'src':'; '.join(srcs)}
def rank_chip(c,r,w):
    recs=records(c,w); loan={'k':'Loan type','s':'get','v':ASK,'full':'the call must get this','src':''}; rec={'k':'Recourse','s':'get','v':ASK,'full':'the call must get this','src':''}
    for t,src in recs:
        m=PROD.findall(t)
        if m and loan['s']=='get':
            v='Mentioned in a record: '+', '.join(dict.fromkeys(m))+'; confirm'; loan.update(s='part',v=v,full=t,src=src)
        if re.search(r'non-?recourse',t,re.I) and rec['s']=='get' and src!=(c['submission_facts']['loan_type_and_structure'].get('source') and None):
            rec.update(s='part',v='Non-recourse mentioned in a record; confirm for this project',full=t,src=src)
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
    for ct in r['contacts']: ct['fl']=[(f+': do not call') if 'Disqualified' in f else f for f in ct['fl']]
    r['contacts']=sorted(r['contacts'],key=lambda ct:(disq(ct),not ct['ph']))
    note=None
    if w:
        note=w['last_reply'].get('note_for_call','').replace('; the call sheet still lists that email','')
        if 'asked for terms' in note: note=re.sub(r'\b\w+ days ago','%d days ago'%daysago(w['last_reply']['date']),note)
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
    r['why']=re.sub(r'\((\d+) days ago\)',lambda m:'(%d days ago)'%daysago(r['filed']),r['why'])
    r['fin'],fs=fin_for(c,rows); r['finsrc']=fs.replace('Source: ','')
    if r['o'] in FIN: r['fin'],r['finsrc']=FIN[r['o']]
    else: r['finsrc']='Elementix'
    d={x['k']:x for x in r['chips']}   # layout base for project, lots, site stage (derived from the same callsheet submission_facts)
    chips=[d['Project & location'],d['Lots'],d['Site stage']]
    for x in chips:
        if x['s']=='get': x['v']=ASK
    st=d['Site stage']; mdays=re.search(r'\((\d+) days\)',st['full']); tail=st['full'].split(';',1)[1].strip() if ';' in st['full'] else ''
    st['full']=st['v']+(' (%d days ago)'%daysago(r['filed']) if mdays else '')+('; '+tail if tail else '')
    st['v']+='; pick '+('Finished Lots' if st['v'].startswith('Plat') else 'Entitled Land' if st['v'].startswith('Plan') else 'the option that fits')
    loan,rec=rank_chip(c,r,w)
    chips+= [loan,rec,{'k':'Loan amount','s':'get','v':ASK,'full':'the call must get this (and total project cost / budget)','src':''},{'k':'Timing','s':'get','v':ASK,'full':'the call must get this (when the money is needed; target close)','src':''},lender_chip(c,rows,r['fin'],r['finsrc'])]
    ROLE=re.compile(r'owner|president|ceo|chief executive|founder|principal|cfo|chief financial|\bvp\b|vice president|managing member|partner|\bcoo\b|chief operating',re.I)
    dmc=[x for x in call if ROLE.search(x.get('t') or '')]
    if dmc:
        ct=dmc[0]; v='%s, %s'%(ct['n'],ct['t'])
        dq=[x['n'] for x in r['contacts'] if disq(x)]
        if dq: v+='; %s marked Disqualified: do not call'%', '.join(dq)
        if r['dual']: v='Confirm on the call which company builds this; see Who to reach'
        chips.append({'k':'Decision maker','s':'part' if r['dual'] else 'have','v':v,'full':v,'src':'HubSpot contact'})
    else: chips.append({'k':'Decision maker','s':'get','v':('Ask for the owner (no decision maker on record)' if r['contacts'] else ASK),'full':'no owner or officer with a phone on record','src':''})
    for x in chips: x['fl'],x['fi']=FIELD[x['k']]
    r['chips']=chips
    # Grand Living style note: a deed of lots to another builder, from this builder's own financing_line
    dm_=DEC.get(c['key'],'')
    sm=re.search(r'sold (\d+) lots \(([^)]*)\) to ([A-Z][A-Z ]+?) (?:LP|CO)[A-Z ]* on (\d{4}-\d\d-\d\d) for \$([\d,]+)',dm_)
    if sm: r['flags']=['The builder sold %s of the project\'s 16 lots (%s) to %s on %s for $%s (Elementix, checked 2026-11-27). Confirm what is still yours to build before you pitch.'%(sm.group(1),sm.group(2),sm.group(3).title(),sm.group(4),sm.group(5))]+r['flags']
    m=None if sm else re.search(r"(\d{4}-\d\d-\d\d) deed to ([A-Z][\w ]+?) lists ([^;(]+?) lots",c['financing_line'])
    if m: r['flags']=["The builder's %s deed to %s lists %s lots (Elementix, checked 2026-11-27). Some of these lots may already be sold to another builder: confirm what is still yours to build before you pitch."%(m.group(1),m.group(2),m.group(3))]+r['flags']
BAN=re.compile(r'Entity found|site box|\bdeg\b|PRE-FILING|rule: 75|\bscreen\b|screen says|loan-status|\.csv|decisions-loan|unsure|callsheet|name as in Elementix|\(0\.\d+\)',re.I)
for r in B:
    texts=[r['fin'],r['finsrc'],r['why']]+r['flags']+[c['v']+' '+c['src']+' '+c['full'] for c in r['chips']]+list(r.get('warm',{}).values())
    for t in texts:
        mm=BAN.search(t)
        if mm and not (mm.group(0).lower()=='screen' and False): print('LINT',r['hn'],mm.group(0),'|',t[:100])
# order: Warm dialable, Warm not, Rough dialable, Rough not, Callbacks
def rank(r):
    base={'Warm':0,'Unconfirmed':3,'Rough':5,'Callback':8}[r['b']]
    if r['b']=='Callback': return base
    return base+(0 if r['dial'] and not r.get('check') else 1 if r['dial'] else 2)
B=sorted(B,key=lambda r:(rank(r),r['o']))
for i,r in enumerate(B): r['o0']=r['o']; r['o']=i+1
print([(r['o'],r['hn'][:12],r['b'],r['dial']) for r in B])
js=open(HERE+'script.js').read().replace('/*B_JSON*/',json.dumps(B,ensure_ascii=False))
a=s.index('<script>'); z=s.index('</script>')
s=s[:a]+'<script>\n'+js+s[z:]
css='''
.outd{border-bottom:1px solid var(--line)}
.outd>summary{cursor:pointer;font-size:12px;padding:4px 14px;list-style:none}
.outd>summary::-webkit-details-marker{display:none}
details.sec>summary.h5{margin:0;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:700;cursor:pointer}
details.sec[open]>summary.h5{margin-bottom:3px}
.conn{position:sticky;top:0;z-index:5;background:var(--okbg);border:2px solid var(--ok);border-radius:8px;padding:5px 10px;font-size:13px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.dual{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.pips i.done{background:var(--ok);border-color:var(--ok)}
.ws{grid-template-rows:auto auto minmax(0,1fr)}
/* round 2 */
.chip{cursor:help}
.chip span{display:block;-webkit-line-clamp:unset;overflow:visible}
.chip .fsrc{font-style:normal;font-size:10px;color:var(--muted);line-height:1.2}
.chip .fld{font-style:normal;font-size:10px;font-weight:700;color:var(--brandtext);line-height:1.2}
.chips>.chip:last-child:nth-child(odd){grid-column:1/-1}
.sub{background:var(--bg)}
.sec.sub{border:2px solid var(--accent);border-radius:10px;padding:8px 10px}
.sec.sub h5{color:var(--brandtext);font-size:13px}
.steps{margin:0 0 6px;padding-left:18px;font-size:12.5px;display:grid;gap:2px}
.logrow{display:flex;flex-wrap:wrap;gap:6px 6px;align-items:center}
.logrow .lbl{font-size:12px;font-weight:700;color:var(--muted)}
.logrow .sepv{flex:0 0 12px}
.btn.dsp{padding:4px 9px;font-size:12px}
.btn.dsp.on{background:var(--call-bg);color:var(--call-fg)}
.btn[disabled]{opacity:.4;cursor:default}
.cad{font-size:12.5px;display:flex;flex-wrap:wrap;gap:3px 6px;align-items:center;background:var(--soft);border-radius:8px;padding:4px 10px}
.cad .d{border:1.5px solid var(--line);border-radius:6px;padding:0 6px;font-size:12px;background:var(--bg)}
.cad .d.on{background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700}
:root[data-theme="dark"] .cad .d.on{color:#0f1722}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .cad .d.on{color:#0f1722}}
.whywarm{background:var(--warmbg);color:var(--fg);border-left:5px solid var(--warm);border-radius:8px;padding:5px 10px;font-size:13px}
.cbbar{background:var(--soft);border:2px solid var(--accent);border-radius:8px;padding:5px 10px;font-size:13px}
.nodial{background:var(--flag-bg);color:var(--flag-fg);border:1px solid var(--flag-line);border-radius:8px;padding:5px 10px;font-size:13px}
.row .mk{grid-column:2;display:flex;flex-wrap:wrap;gap:2px 6px;font-size:11px;font-weight:700}
.row .op{color:var(--muted)} .row .fg{color:var(--warm)} .row .nd{color:var(--flag-fg)} .row .cbm{color:var(--brandtext)}
.row.nodialrow{opacity:.75}
.row .tick{color:var(--ok)}
/* denser Slot Board */
.b-slot{grid-template-columns:minmax(300px,42%) minmax(0,1fr)}
.b-slot .lft{padding:4px 8px}
.b-slot .lft h5.band{margin:4px 0 3px}
.tiles{grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:4px}
.tile{padding:3px 6px;font-size:11px;gap:0;border-width:1.5px;min-width:0}
.tile b{font-size:11.5px;white-space:normal;overflow:visible;text-overflow:clip;line-height:1.15}
.tile span{font-size:10.5px}
.tile.wm{padding:2px 6px}
.tile.nd{border-style:dashed;opacity:.85}
.pips{margin-top:1px;gap:2px}
.pips i{height:5px}
.lg{font-size:10.5px;margin:3px 0 2px}
@media (max-width:900px){.chips>.chip:last-child:nth-child(odd){grid-column:auto}
.b-day,.b-slot{display:flex!important;flex-direction:column}
.b-day #pa,.b-slot #pa{order:-1}
.b-day .lft,.b-slot .lft{order:2;border-top:3px solid var(--line)}
.b-day .lft:before,.b-slot .lft:before{content:"Pick another builder";display:block;font-weight:700;font-size:12px;color:var(--muted);padding:4px 0}}
.e1{font-size:12px;font-weight:600;margin-left:6px}
'''
s=s.replace('</style></head>',css+'</style></head>',1)
rep=[
('<kbd>Enter</kbd> opens HubSpot.','<kbd>O</kbd> opens HubSpot; Enter works on whatever is focused.'),
('<tr><td>Seasoned rep</td><td>Flag: cannot pick a different builder first.</td></tr>','<tr><td>Seasoned rep</td><td>Flag: picks another builder only from the next five.</td></tr>'),
('Warm builders and your Rough\'s 15 slots as tiles, with the six Loop steps as pips. Select a tile, its project file opens beside it.','Warm builders first as tiles (no pips, not in a Loop), then your Rough\'s 15 slots with the Loop pips. Select a tile, its project file opens beside it.'),
('Put this page beside HubSpot; records open in a new tab. Keys <kbd>1</kbd> to <kbd>4</kbd> switch tabs.','Put this page beside HubSpot; every record opens in the same one HubSpot tab. Progress is remembered in this browser. Keys <kbd>1</kbd> to <kbd>4</kbd> switch tabs.'),
('Data is Ben\'s real Monday plan (32 builders: 17 Warm, then 15 Rough), embedded, preview, not allocated.','Data is Ben\'s real Monday plan (32 builders: 15 Warm, 15 Rough, 2 callbacks), embedded, preview, not allocated. Builders you can dial come first in each group.'),
('<li>Open in HubSpot (<kbd>O</kbd>) opens the company in a new tab. "Logged it" (<kbd>L</kbd>) brings up the next card. The next five are listed beside it.</li>','<li>Open in HubSpot (<kbd>O</kbd>) opens the company in the one HubSpot tab. After the call, pick how you logged it (Connected, Verified Contact, Left voicemail, No answer, Texted) and the next card comes up. Skip (<kbd>S</kbd>) asks why; Back (<kbd>K</kbd>) returns. Click any of the next five to jump.</li>'),
('<li>After the call, the five fields to set and the two call goals sit at the bottom of the card.</li>','<li>If they need capital, the card says what to do: create the deal at New Submission and fill the fields shown. The five call fields sit at the bottom.</li>'),
('<p class="tapline">2 clicks (Open in HubSpot, Logged it) or 2 keys (<kbd>O</kbd>, <kbd>L</kbd>)</p>','<p class="tapline">2 clicks (Open in HubSpot, then the way you logged it) or <kbd>O</kbd> then a click</p>'),
('<li>No overview of the whole day: a seasoned rep cannot pick a different builder first.</li>','<li>No overview of the whole day; a seasoned rep jumps with the next-five list, not a full list.</li>'),
('<li>Click a line, or <kbd>J</kbd> / <kbd>K</kbd> then <kbd>Enter</kbd>: it opens the company in HubSpot in a new tab and marks the line with a tick (the rep\'s own mark).</li>','<li>Click a line (or <kbd>J</kbd> / <kbd>K</kbd>) to select it; <kbd>Enter</kbd> or Open in HubSpot opens the one HubSpot tab. The tick means called and logged, with the disposition you chose; "opened" is a separate grey mark. Marks stay after a reload.</li>'),
('<p class="tapline">1 click on the line, or <kbd>J</kbd> then <kbd>Enter</kbd></p>','<p class="tapline">1 click to select, 1 to open HubSpot (<kbd>Enter</kbd>)</p>'),
('<li>Left: Warm tiles, then the 15 Rough slots. The blue pip is the step due today; the six pips are the Loop (call, email, call, email, call, email).</li>','<li>Left: Warm tiles, then not-confirmed, then the 15 Rough slots, then callbacks. The blue pip is the Loop day due today; the six pips are Day 1 call, 3 email, 6 call, 8 email, 11 call, 14 email. Warm builders are not in a Loop and have no pips.</li>'),
('<kbd>N</kbd> jumps to the next builder not yet opened.','<kbd>N</kbd> (Next not opened) jumps to the next dialable builder you have not opened.'),
('<p class="tapline">2 clicks (tile, Open in HubSpot), or <kbd>N</kbd> then <kbd>Enter</kbd></p>','<p class="tapline">2 clicks (tile, Open in HubSpot), or <kbd>N</kbd> then <kbd>Enter</kbd>; then pick the disposition</p>'),
('<li>Replies and callbacks band: no feed in this preview, so it is not shown.</li>','<li>Callbacks (Riverway, MTY) sit last, marked for Dec 1 or Dec 2, not in Monday\'s order. Builders with no phone sort after the dialable ones and say "Can\'t dial yet" (Ron\'s skip trace); Ryan is being asked whether they should be in the Rough at all.</li>'),
('<li>The page cannot see HubSpot live. "Opened" and "Logged it" are the rep\'s own marks; the morning run checks the log in HubSpot.</li>','<li>The page cannot see HubSpot live. "Opened" and the logged mark are the rep\'s own, kept in this browser only; the morning run checks the log in HubSpot.</li>'),
]
for a,b in rep:
    if a not in s: print('MISSING',a[:60])
    s=s.replace(a,b)
open(RD+'frameworks.html','w').write(s)
