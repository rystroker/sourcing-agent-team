import json,re,collections,datetime
import os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
RD=HERE+'../'
SP=HERE
s=open(HERE+'frameworks.round1.html').read()
B=json.loads(re.search(r'const B=(\[.*?\]);\nconst HS',s,re.S).group(1))
C=json.load(open(RD+'ben-callsheet.json'))
def fmt(t):
    if re.search(r'ext|x\d',t,re.I): return t
    d=re.sub(r'\D','',t)
    if len(d)==11 and d[0]=='1': d=d[1:]
    return '(%s) %s-%s'%(d[:3],d[3:6],d[6:]) if len(d)==10 else t
LC={'2 - Sales Ready':'Sales Ready (in conversation)','3 - Working':'Working (we have reached out; not marked Engaged)','4 - Engaged':'Engaged (they replied, called or met)','6 - Customer':'Customer (has funded with us)'}
FIELD={'Project & location':('Project name, street, city, state','dealname, street, city, state'),
 'Lots':('Number of units','number_of_units'),'Site stage':('Collateral type','collateral_type'),
 'Decision maker':('Associated contact','associated contact'),'Loan type':('Product name','product_name'),
 'Recourse':('Recourse','recourse'),'Loan amount':('Requested loan amount','requested_loan_amount'),
 'Timing':('Requested close date','requested_close_date'),'Current lender':('Deal note (no field)','notes only')}
ORDER=['Project & location','Lots','Site stage','Loan type','Recourse','Loan amount','Timing','Current lender','Decision maker']
for r in B:
    c=C[r['o']-1]; assert int(c['order'])==r['o']
    r['k']=r['n']
    for ct in r['contacts']:
        for p in ct['ph']:
            m=re.search(r'ext\.?\s*(\d+)',p['t'],re.I)
            if m: p['h']=p['h']+';ext='+m.group(1)
            p['t']=fmt(p['t'])
        ct['phraw']=fmt(ct['phraw'])
    call=[ct for ct in r['contacts'] if ct['ph'] and not any('Disqualified' in f for f in ct['fl'])]
    r['dial']=bool(call)
    r['nodial']='' if call else ('no contact on record' if not r['contacts'] else 'no phone on record')
    r['dayn']=1
    # callbacks
    r['cb']=None
    for f in list(r['flags']):
        if 'Dec 1' in f:
            r['cb']=f; r['flags'].remove(f); r['b']='Callback'
    # warm why
    if r['b']!='Rough':
        lc=c['last_contact'].split(' (')[0]
        pp=c['past_projects']; n=pp.get('count',0)
        if n:
            st=collections.Counter(x['stage'] for x in pp['recent'])
            deals='Past deals with us: %d (%s)'%(n,', '.join('%d %s'%(v,k) for k,v in st.items()))
        else: deals='Past deals with us: none on record'
        ln=c['last_note'] if isinstance(c['last_note'],dict) else None
        said='what was said: not on record'
        if ln and ln['date'][:10]==lc and ln['type']=='meeting' and 'no notes' in ln['gist'].lower() and 'Nov 5' not in ln['gist']: said='what was said: not on record (meeting logged, no notes)'
        elif ln and ln['date'][:10]==lc and ln['type']=='meeting': said='what was said: '+ln['gist']
        if r['hn']=='Riverway Homes': said='what was said: the CEO asked for our terms (HubSpot email 121991314522)'
        r['warm']={'said':said,'last':'Last reply or meeting: '+lc+' (HubSpot does not say which)','lc':'Lifecycle: '+LC.get(c['hubspot_lifecycle'],c['hubspot_lifecycle']),'deals':deals,'src':'HubSpot company, contacts and deals'}
    d={x['k']:x for x in r['chips']}
    # decision maker
    dm=d['Decision maker']
    disq=[ct['n'] for ct in r['contacts'] if any('Disqualified' in f for f in ct['fl'])]
    if dm['s']=='have' or (dm['s']!='have' and False):
        if call and call[0].get('t'):
            ct=call[0]; v='%s, %s'%(ct['n'],ct['t'])
            if disq: v+='; %s marked Disqualified: do not call'%(', '.join(disq))
            dm['v']=v; dm['full']=v+', '+ct['ph'][0]['t']; dm['src']='HubSpot contact'
        else: dm['s']='get'; dm['v']='Get on this call: who decides on financing'
    if disq and dm['s']=='have' and any(dm['v'].startswith(n) for n in disq): raise SystemExit('dm still disq '+r['hn'])
    # recourse chip
    txt=(r['fin']+' '+r['last'].get('gist','')).lower()
    if 'non-recourse' in txt:
        r['chips'].append({'k':'Recourse','s':'part','v':'Non-recourse required (their words, Nov 5 meeting); confirm for this project','full':'Non-recourse required per HubSpot meeting notes 2026-11-05; confirm for this project','src':'HubSpot meeting notes 2026-11-05'})
    else:
        r['chips'].append({'k':'Recourse','s':'get','v':'Get on this call','full':'the call must get this (recourse or non-recourse)','src':''})
    # lender chip
    cl=d['Current lender']
    if cl['s']=='have':
        cl['s']='part'; cl['v']=cl['v']+' (builder said; no loan on this project on record, confirm)'
    r['chips'].sort(key=lambda x:ORDER.index(x['k']))
    for x in r['chips']: x['fl'],x['fi']=FIELD[x['k']]
# Garman: one lender per loan, accurate
g=B[0]; assert g['hn']=='Garman Homes'
gd={x['k']:x for x in g['chips']}['Current lender']
gd['s']='part'
gd['v']='First National Bank in Pinckneyville: one $20M loan on 3 of the 30 lots, recorded 2026-07-21, type unsure. A different bank, First National Bank (PA), has a $20M line elsewhere (talking point).'
gd['full']=gd['v']; gd['src']='Elementix, checked 2026-11-28 (loan-status-c.csv; decisions-loan-v2c.csv)'
g['fin']=('One recorded loan on the site street: First National Bank in Pinckneyville, $20,000,000 on 3 of the 30 lots (1102, 1105, 1106 Pinhook Ln), recorded 2026-07-21 with the land purchase. Type unsure (land, lot or A&D loan, a facility, or a data error). '
 'The screen alone said drop (0.95), but under "construction loans only" the project stays: open construction loans cover 3 of 30 lots, well under three quarters. '
 'Separate bank line, talking point only: First National Bank (PA), $20M recorded in Wake 2026-08-18 and Forsyth 2026-09-15 to 2026-10-27; what it measures is not confirmed.')
g['finsrc']='Elementix, checked 2026-11-28 (loan-status-c.csv, decisions-loan-v2c.csv)'
# Four Corners
fc=[r for r in B if r['hn'].startswith('FOUR CORNERS')][0]
fcd={x['k']:x for x in fc['chips']}['Current lender']
assert fcd['s']=='part' and 'no loan' in fcd['v']
# ---- round 3 card fixes ----
def chipof(r,k): return {x['k']:x for x in r['chips']}[k]
for r in B:
    st=chipof(r,'Site stage'); m=re.search(r'\((\d+) days\)',st['full']); tail=st['full'].split(';',1)[1].strip() if ';' in st['full'] else ''
    st['full']=st['v']+(' (%s days ago)'%m.group(1) if m else '')+('; '+tail if tail else '')
    if st['v'].startswith('Plat recorded'): st['v']+='; pick Finished Lots'
    elif st['v'].startswith('Plan filed'): st['v']+='; pick Entitled Land'
    else: st['v']+='; pick the option that fits'
    st['fl']='Collateral type (Finished Lots, Entitled Land or Finished Homes)'
by={r['hn']:r for r in B}
g=by['Garman Homes']
g['fin']=('One recorded loan on the site street: First National Bank in Pinckneyville, $20,000,000 on 3 of the 30 lots (1102, 1105, 1106 Pinhook Ln), recorded 2026-07-21 with the land purchase. '
 'Its type is not on record (it could be a land, lot or A&D loan, a facility, or a data error), so it is not counted as a construction loan. No open construction loan is confirmed on any of the 30 lots, so the project stays on the list. '
 'Separate bank line, talking point only: First National Bank (PA), $20M recorded in Wake 2026-08-18 and Forsyth 2026-09-15 to 2026-10-27; what it measures is not confirmed.')
chipof(g,'Current lender')['v']='First National Bank in Pinckneyville: one $20M loan on 3 of the 30 lots, recorded 2026-07-21, type not on record. First National Bank (PA) is a different bank with a $20M line elsewhere (talking point).'
mk=by['MCKEE HOMES LLC']
mk['fin']="Bank loans on the project's own lots since filing: Regions Bank $20M master facility (recorded 2026-04-22 and 2026-07-30, each against a single lot) and First National Bank $4M recorded 2026-06-30 against one confirmed address (52 Watauga Way; an earlier screen read 5 lots, not confirmed). Homes are closing. Talking point: the Regions line."
sw=[r for r in B if r['project'].startswith('Suwanee')][0]
sw['fin']='A $2.1M 36-month loan recorded 2026-02-28 sits on 17 Sky Ln lots; Elementix names its lender only "SUWANEE LENDER". Per-lot HomeTrust Bank loans of about $1.1M each on sold homes are satisfied (past lender).'
c=chipof(sw,'Current lender'); c['s']='part'; c['v']='Past lender HomeTrust Bank (loans satisfied). The open $2.1M loan on 17 lots has no named lender in Elementix.'; c['full']=c['v']; c['src']='Elementix loan-status-b.csv, checked 2026-11-28'
gp=by['Gracepoint Homes']
c=chipof(gp,'Current lender'); c['s']='part'; c['v']='A builder loan on the site street, recorded 2026-10-07; lender not named. (Frost Bank $6M in Montgomery, 2026-07-29, is a talking point.)'; c['full']=c['v']; c['src']='Elementix, checked 2026-11-27 (decisions-loan.csv)'
cl=by['Classica Homes']
cl['warm']['last']="Not confirmed warm: the only reply on record (2026-09-14) is an automatic reply to Ben's mass email"
cl['warm']['said']='what was said: nothing'
cl['warm']['lc']='Listed because it has a project worth calling about on record'
cl['warm']['deals']='Past deals with us: none on record'
car=by['Caruso Homes']
car['flags']=['Check first: has Mike Lipman heard back from CFO Mitchell Gordon on the BTR project (his email 2026-10-19, in HubSpot)? The company owner is Ben. If Mike has a live thread, leave this call to him; if not, call.']
cla=[r for r in B if r['n']=='Clarity Homes'][0]
cla['flags']=['Check first: which company builds Audubon Creekside North? HubSpot has Value Builders (Midlothian TX, the company on this card) and a separate Clarity Homes (Fort Worth, company 30644139795); the county record names Anglia Homes. Open both in HubSpot and call only once you know whom to ask for.']
for r in (car,cla): r['check']=True

for r_ in (g,mk):
    chipof(r_,'Current lender')['full']=r_['fin']

# ---- round 4: what was said (callsheet-pulls/warm_last_reply.json) ----
WL=json.load(open(RD+'callsheet-pulls/warm_last_reply.json'))
byo={v['plan_order']:v for k,v in WL.items() if k!='_meta'}
TOP={2:None,6:None}
FLAG4={
 15:"Asked for structure and terms on 2026-11-23. Have the structure ready for the Dec 1 or Dec 2 call.",
 2:"He asked for pricing on three structures (vertical townhome loan, A&D on own lots, A&D delivering lots to D.R. Horton) and it never closed. Answer it on this call.",
 6:"The CEO asked how Avenue One structures spec and vertical deals; no answer on record (later calls are voicemails). Answer it on this call: lead with spec and vertical structure.",
 8:"The CFO's offer of a call on a BTR project was addressed to Mike Lipman, not Ben. Settle who calls.",
 3:"Active borrower: the Werner loan closed 2026-10-14 through Center Street. Non-recourse is a must. On 2026-11-05 they asked for equity or pre-sale partners, not a construction loan; Ben owed an intro to Ryan.",
 10:"Needs a second lender for two luxury condo projects (2129 Queens Rd W, about $29M; Laurel at Eastover; meeting 2026-06-23, HubSpot email 111589186066). Quiet since 2026-07-01, when he promised project info.",
 9:"Brookline owed us a project to price (their action item, Sep 2025); nothing later from them is on record.",
 5:"Ask Ben what was said on the 2026-09-17 call; it is not logged. The last stated need on record is from 2025 (takedowns, bank covenants).",
}
SALES={1:"Past talks were about home sales, not lending (they said not interested in that).",4:"Past talks were about home sales, not lending.",11:"Past talks were about home sales, not lending.",12:"Past talks were about home sales (a BTR sale to a third party), not lending.",7:"Past talks were about home sales or a \"will review\", not lending; no financing need has been stated.",16:"Past talks were about equity in MTY, not lending."}
for r in B:
    if r['b']=='Rough': continue
    w=WL[[k for k,v in WL.items() if k!='_meta' and v['plan_order']==r['o']][0]]; lr=w['last_reply']; who=lr['from']['name']+(' ('+lr['from']['title']+')' if lr['from'].get('title') else '')
    if lr['auto_reply']:
        r['warm']['last']='Not confirmed warm: only an automatic reply (%s)'%lr['date']
        r['warm']['said']=lr['gist']
    else:
        r['warm']['last']='Last real reply %s from %s'%(lr['date'],who)
        r['warm']['said']=lr['gist']
        if w['last_contact_on_sheet']!=lr['date']: r['warm']['said']+=' (The record on %s has no notes.)'%w['last_contact_on_sheet']
    r['warm']['src']=lr['source']+'; HubSpot company, contacts and deals'
    top=[]
    o=r['o']
    if o in FLAG4: top.append(FLAG4[o])
    elif o in SALES: top.append(SALES[o])
    if o in (13,14): top.append("Auto-reply only: treat as not yet engaged. Not confirmed warm: only an automatic reply.")
    r['flags']=top+r['flags']
pt=[r for r in B if r['o']==14][0]
pt['contacts'][1]['em']=''
pt['warm']['src']+='. Removed shinton@peachtreeres.com (Sammy Hinton): the 2025-07-14 reply said that address no longer exists.'

# order: Warm dialable, Warm not, Rough dialable, Rough not, Callbacks
def rank(r):
    base={'Warm':0,'Rough':3,'Callback':6}[r['b']]
    if r['b']=='Callback': return base
    return base+(0 if r['dial'] and not r.get('check') else 1 if r['dial'] else 2)
B=sorted(B,key=lambda r:(rank(r),r['o']))
for i,r in enumerate(B): r['o0']=r['o']; r['o']=i+1
print([(r['o'],r['hn'][:12],r['b'],r['dial']) for r in B])
js=open(HERE+'script.js').read().replace('/*B_JSON*/',json.dumps(B,ensure_ascii=False))
a=s.index('<script>'); z=s.index('</script>')
s=s[:a]+'<script>\n'+js+s[z:]
css='''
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
.tiles{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:4px}
.tile{padding:3px 6px;font-size:11px;gap:0;border-width:1.5px;min-width:0}
.tile b{font-size:11.5px}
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
('Warm builders and your Rough\'s 15 slots as tiles, with the six Loop steps as pips. Select a tile, its project file opens beside it.','Your Rough\'s 15 slots as tiles with the Loop pips, then Warm tiles (no pips, not in a Loop). Select a tile, its project file opens beside it.'),
('Put this page beside HubSpot; records open in a new tab. Keys <kbd>1</kbd> to <kbd>4</kbd> switch tabs.','Put this page beside HubSpot; every record opens in the same one HubSpot tab. Progress is remembered in this browser. Keys <kbd>1</kbd> to <kbd>4</kbd> switch tabs.'),
('Data is Ben\'s real Monday plan (32 builders: 17 Warm, then 15 Rough), embedded, preview, not allocated.','Data is Ben\'s real Monday plan (32 builders: 15 Warm, 15 Rough, 2 callbacks), embedded, preview, not allocated. Builders you can dial come first in each group.'),
('<li>Open in HubSpot (<kbd>O</kbd>) opens the company in a new tab. "Logged it" (<kbd>L</kbd>) brings up the next card. The next five are listed beside it.</li>','<li>Open in HubSpot (<kbd>O</kbd>) opens the company in the one HubSpot tab. After the call, pick how you logged it (Connected, Verified Contact, Left voicemail, No answer, Texted) and the next card comes up. Skip (<kbd>S</kbd>) asks why; Back (<kbd>K</kbd>) returns. Click any of the next five to jump.</li>'),
('<li>After the call, the five fields to set and the two call goals sit at the bottom of the card.</li>','<li>If they need capital, the card says what to do: create the deal at New Submission and fill the fields shown. The five call fields sit at the bottom.</li>'),
('<p class="tapline">2 clicks (Open in HubSpot, Logged it) or 2 keys (<kbd>O</kbd>, <kbd>L</kbd>)</p>','<p class="tapline">2 clicks (Open in HubSpot, then the way you logged it) or <kbd>O</kbd> then a click</p>'),
('<li>No overview of the whole day: a seasoned rep cannot pick a different builder first.</li>','<li>No overview of the whole day; a seasoned rep jumps with the next-five list, not a full list.</li>'),
('<li>Click a line, or <kbd>J</kbd> / <kbd>K</kbd> then <kbd>Enter</kbd>: it opens the company in HubSpot in a new tab and marks the line with a tick (the rep\'s own mark).</li>','<li>Click a line (or <kbd>J</kbd> / <kbd>K</kbd>) to select it; <kbd>Enter</kbd> or Open in HubSpot opens the one HubSpot tab. The tick means called and logged, with the disposition you chose; "opened" is a separate grey mark. Marks stay after a reload.</li>'),
('<p class="tapline">1 click on the line, or <kbd>J</kbd> then <kbd>Enter</kbd></p>','<p class="tapline">1 click to select, 1 to open HubSpot (<kbd>Enter</kbd>)</p>'),
('<li>Left: Warm tiles, then the 15 Rough slots. The blue pip is the step due today; the six pips are the Loop (call, email, call, email, call, email).</li>','<li>Left: the 15 Rough slots, then Warm tiles, then callbacks. The blue pip is the Loop day due today; the six pips are Day 1 call, 3 email, 6 call, 8 email, 11 call, 14 email. Warm builders are not in a Loop and have no pips.</li>'),
('<kbd>N</kbd> jumps to the next builder not yet opened.','<kbd>N</kbd> (Next not opened) jumps to the next dialable builder you have not opened.'),
('<p class="tapline">2 clicks (tile, Open in HubSpot), or <kbd>N</kbd> then <kbd>Enter</kbd></p>','<p class="tapline">2 clicks (tile, Open in HubSpot), or <kbd>N</kbd> then <kbd>Enter</kbd>; then pick the disposition</p>'),
('<li>Replies and callbacks band: no feed in this preview, so it is not shown.</li>','<li>Callbacks (Riverway, MTY) sit last, marked for Dec 1 or Dec 2, not in Monday\'s order. Builders with no phone sort after the dialable ones and say "Can\'t dial yet" (Ron\'s skip trace); Ryan is being asked whether they should be in the Rough at all.</li>'),
('<li>The page cannot see HubSpot live. "Opened" and "Logged it" are the rep\'s own marks; the morning run checks the log in HubSpot.</li>','<li>The page cannot see HubSpot live. "Opened" and the logged mark are the rep\'s own, kept in this browser only; the morning run checks the log in HubSpot.</li>'),
]
for a,b in rep:
    if a not in s: print('MISSING',a[:60])
    s=s.replace(a,b)
open(RD+'frameworks.html','w').write(s)
