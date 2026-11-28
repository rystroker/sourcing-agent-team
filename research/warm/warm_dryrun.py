#!/usr/bin/env python3 -I
"""Warm builders with a project worth calling about: dry run (Ryan 2026-11-28 'Warm Engagement is the primary focus').
Read-only. Joins HubSpot cleanup pulls (2026-11-28 12:10 ET) + fresh pulls for companies outside the three books
(research/warm/raw), Keenan's sheet snapshot 2026-11-27, candidates.csv and call-list.csv (Call List rules 2026-11-28.1).
Writes warm-ranked.csv, warm-population.csv, warm-unmatched.csv, warm-summary.json beside this file. Stdlib only."""
import csv, os, re, json, collections, difflib, datetime as dt, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
P = lambda *a: os.path.join(ROOT, *a)
sys.path.insert(0, P('scripts'))
from prioritize import parse_date, parse_num
TODAY = dt.date(2026, 11, 28)
rd = lambda p, **k: list(csv.DictReader(open(p, encoding='utf-8', newline=''), **k))
R = json.load(open(P('rules/prioritization.json')))
NM = R['hubspot']['name_match']; PS = R['priority_score']; W = PS['weights']
OWN = {'404745642': 'Ben Conte', '81820750': 'Michael Lipman', '488628763': 'Christopher Hubler',
       '522778524': 'Ryan Stroker', '522772083': 'Jeremy King', '80449183': "Gavin O'Hara", '552148675': 'Ron Kolias', '95560318': 'Keenan Meyer', '98062500': 'Justin Martina', '530798717': '530798717 (unmapped owner id)'}
STAGES = {'1158225588': 'New Submission', '1322133851': 'Capital Review', '1158225589': 'LOI Issued', '1158225591': 'Document Gathering',
          '1158225592': 'Underwriting', '1319909426': 'Clear to Close', '1319909427': 'Funded - Active', '1158225593': 'Funded - Closed',
          '1158225664': 'Lost/Dead', '1387982883': 'HOLD'}
CLOSED = {'Funded - Closed', 'Lost/Dead'}
LIFE = {'lead': '1 Known', 'marketingqualifiedlead': '2 Sales Ready', '1191618385': '3 Working', 'salesqualifiedlead': '4 Engaged',
        'opportunity': '5 Pipeline', 'customer': '6 Customer', '1395504544': 'Recycle', '164524984': 'Disqualified'}
ENG_LIFE = {'salesqualifiedlead', 'opportunity', 'customer'}
NAME_REVIEW = re.compile(r'\bbank\b|lending|lender|mortgage|financ|insurance|\blaw\b|google|roofstock|coldwell|keller williams|realty|\bcapital\b|investment|\bfund\b|advisor|brokerage|\bplc\b|rental|properties llc|metro brokers', re.I)

def norm(s):
    s = s.lower().replace('&', ' and '); s = re.sub(r'[^a-z0-9 ]+', ' ', s); t = s.split(); suf = set(NM['strip_suffixes'])
    while t and t[-1] in suf: t.pop()
    return ' '.join(t)
def core(s):
    g = set(NM['generic_words']); return ' '.join(t for t in norm(s).split() if t not in g)
def iso(x):
    m = re.match(r'(\d{4}-\d{2}-\d{2})', x or ''); return m.group(1) if m else ''
def ms(v):
    try: return dt.datetime.fromtimestamp(int(v) / 1000, dt.timezone.utc).date().isoformat()
    except Exception: return ''
def col(row, *needles):
    for k in row:
        if all(n in k for n in needles): return k
    raise KeyError(needles)

# ---------------- 1. warm population ----------------
ron = {x['company_id']: x for x in rd(P('runs/2026-11-28/cleanup-ron-list.csv'))}
comp, rep, meet, deals = {}, {}, {}, collections.defaultdict(list)
for who in ('ben', 'mike', 'chris'):
    for x in rd(P('runs/2026-11-28/cleanup-pulls', f'companies_{who}.tsv'), delimiter='\t'):
        if x['company_sub_type'] == 'Homebuilder': comp[x['hs_object_id']] = dict(x, src='three books')
    for fn, d in (('replies', rep), ('meetings', meet)):
        for x in rd(P('runs/2026-11-28/cleanup-pulls', f'{fn}_{who}.tsv'), delimiter='\t'):
            d[x[col(x, 'Company')]] = x[col(x, 'Maximum')][:10]
    for x in rd(P('runs/2026-11-28/cleanup-pulls', f'deals_{who}.tsv'), delimiter='\t'):
        deals[x['Company [hs_object_id]']].append((x['Deal Name [dealname]'], x['Deal Stage [dealstage]'].split(' (')[0], x['Create Date [createdate]'], x['Deal owner [hubspot_owner_id]'].split(' (')[0]))
n_three_hb = len(comp)
allco = {x['hs_object_id']: x for x in rd(P('data/hubspot/companies-2026-11-28.csv'))}
raw = P('research/warm/raw')
for x in rd(os.path.join(raw, 'companies_other.tsv'), delimiter='\t'):
    comp[x['hs_object_id']] = dict(x, src='other owner / blank owner', company_sub_type='Homebuilder', lead_quality='', notes_last_contacted='')
other_ids = set()
for x in rd(os.path.join(raw, 'replies_other.tsv'), delimiter='\t'): rep[x[col(x, 'Company')]] = x[col(x, 'Maximum')][:10]; other_ids.add(x[col(x, 'Company')])
for x in rd(os.path.join(raw, 'meetings_other.tsv'), delimiter='\t'): meet[x[col(x, 'Company')]] = x[col(x, 'Maximum')][:10]; other_ids.add(x[col(x, 'Company')])
for x in rd(os.path.join(raw, 'deals_other.tsv'), delimiter='\t'):
    deals[x['Company [hs_object_id]']].append((x['Deal Name [dealname]'], x['Deal Stage [dealstage]'].split(' (')[0], x['Create Date [createdate]'], x['Deal owner [hubspot_owner_id]'].split(' (')[0])); other_ids.add(x['Company [hs_object_id]'])
for cid in other_ids:
    if cid not in comp:
        a = allco.get(cid, {})
        comp[cid] = dict(hs_object_id=cid, name=a.get('name', '(name not in export)'), hubspot_owner_id=a.get('hubspot_owner_id', ''), lifecyclestage=a.get('lifecyclestage', ''),
                         notes_last_contacted='', state=a.get('state', ''), lead_quality='', company_sub_type='Homebuilder', src='other owner / blank owner')
lead_q_other = {'30625826603': 'Good Lead'}  # fresh pull: the only Homebuilder outside the three books with lead_quality set

warm, excluded = [], collections.Counter()
for cid, c in comp.items():
    why = []
    if cid in rep: why.append('reply')
    if cid in meet: why.append('meeting')
    if deals.get(cid): why.append('deal')
    if c['lifecyclestage'] in ENG_LIFE: why.append('lifecycle ' + LIFE[c['lifecyclestage']])
    if not why: continue
    lq = (c.get('lead_quality') or lead_q_other.get(cid, '')).strip()
    dq = c['lifecyclestage'] == '164524984' or lq.lower().startswith('bad') or lq.lower().startswith('disq')
    r = ron.get(cid, {})
    ds = deals.get(cid, [])
    opends = [d for d in ds if d[1] not in CLOSED]
    owner = OWN.get(c.get('hubspot_owner_id', ''), c.get('hubspot_owner_id', '') or '')
    prev = r.get('previous_owner') or r.get('current_owner') or owner or '(blank owner)'
    lr, lm = rep.get(cid, ''), meet.get(cid, '')
    last = max(lr, lm)
    warm.append(dict(company_id=cid, name=c['name'], source=c['src'], current_owner=owner or '(blank)', previous_owner=prev,
        cleanup_action=r.get('action', 'not in the three books'), pool_status=r.get('pool_status', ''), lifecycle=LIFE.get(c['lifecyclestage'], c['lifecyclestage']),
        state=c.get('state', ''), why_warm='+'.join(why), last_reply=lr, last_meeting=lm, last_reply_or_meeting=last or 'not logged',
        n_deals=len(ds), open_deal=('yes' if any(d[1] != 'HOLD' for d in opends) else ''), hold_deal=('yes' if any(d[1] == 'HOLD' for d in opends) else ''),
        open_deal_names='; '.join(f'{d[0]} ({d[1]})' for d in opends), lost_deal_before=('yes' if any(d[1] == 'Lost/Dead' for d in ds) else ''),
        deals_all='; '.join(f'{d[0]} ({d[1]}, {d[2]})' for d in ds), dq=('yes' if dq else ''), lead_quality=lq,
        name_review=('yes' if NAME_REVIEW.search(c['name']) else '')))
print('Homebuilder companies in the three books', n_three_hb, '| other-owner/blank warm candidates', len(other_ids | {k for k, v in comp.items() if v['src'].startswith('other')}))
print('warm total (before DQ)', len(warm), collections.Counter(w['source'] for w in warm))
dqw = [w for w in warm if w['dq']]
print('excluded DQ/Bad', len(dqw), collections.Counter(w['source'] for w in dqw))
# cross-check against the cleanup list
ron_warm = {k for k, v in ron.items() if v['pool_status'] == 'Warm: engaged before' or v['action'] == 'KEEP' or 'DQ_BUT_ENGAGED_BEFORE' in v['flags']}
mine3 = {w['company_id'] for w in warm if w['source'] == 'three books'}
print('cleanup list warm/keep/DQ-engaged', len(ron_warm), '| mine from raw pulls (3 books)', len(mine3), '| only mine', len(mine3 - ron_warm), '| only cleanup', len(ron_warm - mine3))
live = [w for w in warm if not w['dq']]

# ---------------- 2. match to Keenan's sheet ----------------
builders = rd(P('data/sheet-2026-11-27/builders.csv')); projects = rd(P('data/sheet-2026-11-27/projects.csv'))
bnames = [b['builder'] for b in builders]
by_norm = collections.defaultdict(set); by_core = collections.defaultdict(set); by_ent = collections.defaultdict(set)
for n in bnames: by_norm[norm(n)].add(n); by_core[core(n)].add(n)
for p in projects:
    if p['builder_entity'].strip(): by_ent[norm(p['builder_entity'])].add(p['builder'])
dec = rd(P('runs/2026-11-28/decisions-hubspot.csv'))
dec_match = {x['hubspot_company_id']: x['builder'] for x in dec if x['decision'] == 'match' and float(x['confidence'] or 0) >= 0.8 and x['hubspot_company_id']}
dec_nomatch = {x['builder'] for x in dec if x['decision'] == 'no match'}
nkeys = list(by_norm)
def match(w):
    cid, n = w['company_id'], w['name']
    if cid in dec_match: return dec_match[cid], 'decided (decisions-hubspot.csv)', 'confirmed'
    nn = norm(n)
    if nn in by_norm:
        s = sorted(by_norm[nn]); return s[0], 'exact normalized name' + (f' ({len(s)} sheet builders share it)' if len(s) > 1 else ''), 'confirmed' if len(s) == 1 else 'verify'
    if nn in by_ent and len(by_ent[nn]) == 1: return sorted(by_ent[nn])[0], 'name equals a project entity on the sheet', 'confirmed'
    cn = core(n)
    if len(cn) >= 4 and cn in by_core and len(by_core[cn]) == 1: return sorted(by_core[cn])[0], 'same core words (generic words stripped)', 'verify'
    if len(nn) >= 6:
        m = difflib.get_close_matches(nn, nkeys, n=1, cutoff=0.93)
        if m: return sorted(by_norm[m[0]])[0], 'fuzzy >= 0.93', 'verify'
    return '', '', ''
for w in live:
    b, how, q = match(w); w['sheet_builder'], w['match_how'], w['match_quality'] = b, how, q
    w['decided_no_match'] = 'yes' if b in dec_nomatch else ''
conf_m = [w for w in live if w['match_quality'] == 'confirmed']; ver_m = [w for w in live if w['match_quality'] == 'verify']
print('live warm', len(live), 'matched confirmed', len(conf_m), 'verify', len(ver_m), 'unmatched', len(live) - len(conf_m) - len(ver_m))
print('conflicts: matched builder had a decided no-match', sum(1 for w in live if w.get('decided_no_match')))

# ---------------- 3. projects: strict A and broad B ----------------
cands = rd(P('runs/2026-11-28/candidates.csv')); cl = {x['builder']: x for x in rd(P('runs/2026-11-28/call-list.csv'))}
cl_by_key = {x['key']: x for x in cl.values()}
A_rows = collections.defaultdict(list)  # strict projects per builder
for c in cands:
    if c['status'] == 'candidate' and 'stale filing' not in c['flags'].split('; '): A_rows[c['builder']].append(c)
A_builders = {b for b in A_rows if b in cl and cl[b]['section'] in ('ranked', 'next up', 'unverified stage')}
stale_only = {b for b in cl if cl[b]['section'] == 'stale filing'}
print('strict builders on the Call List window:', len(A_builders), '| stale-lead builders', len(stale_only), '| stale lead with an in-window row', len([b for b in stale_only if A_rows.get(b)]))
NOTFIT = {'Sold out', 'Built out (inactive 3+ yrs)', 'Stalled'}
SUB = {'plans in review': 'plan_review', 'bonding / platting lots': 'plan_bonding', 'site work permitted': 'plan_sitework'}
def stage_key(r, share):
    if r['stage'].strip() == 'Building homes':
        return 'plat_started' if (share != '' and float(share) <= PS['plat_started_max_share']) else 'building'
    if r['type'].strip() == 'Project (plan filed)':
        m = re.search(r'lead stage:\s*([^;]+)', r['note']); sub = (m.group(1).strip().lower() if m else ''); return SUB.get(sub, 'plan')
    if r['type'].strip() == 'Project (subdivided)': return 'plat'
    return 'land'
B_rows = collections.defaultdict(list)
for r in projects:
    lots = parse_num(r['lots']);
    if r['stage'].strip() in NOTFIT or lots is None or lots < 10: continue
    d = parse_date(r['entered_stage_on']) or ''
    hp = parse_num(r['homes_permitted']) or 0; hs = parse_num(r['homes_sold']) or 0
    share = round(max(hp, hs) / lots, 2) if lots else ''
    days = (TODAY - dt.date.fromisoformat(d)).days if d else None
    k = stage_key(r, share)
    rec = max(0.0, 1 - days / PS['recency_zero_days']) if days is not None else 0.0
    need = PS['stage_need'].get(k, 0.0)
    B_rows[r['builder']].append(dict(name=r['project'], type=r['type'].replace('Project (', '').replace(')', ''), stage=r['stage'], date=d, days=days, lots=int(lots), key=k, rec=rec, need=need,
        urg=rec * W['recency'] + need * W['stage_need'], site=r['site_code'], county=r['county'], metro=r['metro'], permitted=int(hp), share=share, land=(r['type'].startswith('Builder land'))))
# strict flag per B project
a_keys = {(c['site_code'], c['builder'], c['project']) for b in A_rows for c in A_rows[b]}
for b, L in B_rows.items():
    for p in L: p['strict'] = (p['site'], b, p['name']) in a_keys and b in A_builders
print('builders with a broad project', len(B_rows), '| projects', sum(len(v) for v in B_rows.values()))

def fmt(p):
    return f"{p['name']} | {p['type']} | {p['stage']}{' (%d of %d permitted)' % (p['permitted'], p['lots']) if p['stage']=='Building homes' else ''} | filed {p['date'] or 'not on record'}{(' (%dd)' % p['days']) if p['days'] is not None else ''} | {p['lots']} lots{'' if p['strict'] else ' | not a Call List fit'}"
def lots_in_play(lead, L):
    t = lead['lots']
    for p in L:
        if p is lead or p['key'] in ('building', 'land'): continue
        if p['days'] is None: t += p['lots'] * PS['lots_in_play']['undated_weight']
        elif p['days'] <= PS['lots_in_play']['window_days']: t += p['lots']
    return t


# ---------------- 2b. tag gap: engaged companies on the sheet that are NOT Homebuilder-tagged ----------------
bdeals = collections.defaultdict(list)
for x in rd(P('data/hubspot/builder-deals-2026-11-28.csv')): bdeals[x['company_id']].append((x['dealname'], STAGES.get(x['dealstage'], x['dealstage'])))
gap = []
for cid, a in allco.items():
    if cid in comp: continue
    life = a['lifecyclestage']
    if life not in ENG_LIFE and not bdeals.get(cid): continue
    w = dict(company_id=cid, name=a['name'])
    b, how, q = match(w)
    if not b or q != 'confirmed': continue
    L = B_rows.get(b, [])
    ds = bdeals.get(cid, [])
    gap.append(dict(company_id=cid, name=a['name'], sheet_builder=b, owner=OWN.get(a['hubspot_owner_id'], a['hubspot_owner_id'] or '(blank)'), lifecycle=LIFE.get(life, life), deals='; '.join(f'{n} ({s})' for n, s in ds),
                    strict_projects=sum(1 for p in L if p['strict']), broad_projects=len(L), on_call_list=cl[b]['section'] if b in cl else ''))
gap.sort(key=lambda g: (-g['strict_projects'], -g['broad_projects'], g['name']))
with open(os.path.join(HERE, 'warm-tag-gap.csv'), 'w', newline='', encoding='utf-8') as f:
    wr = csv.DictWriter(f, fieldnames=['company_id', 'name', 'sheet_builder', 'owner', 'lifecycle', 'deals', 'strict_projects', 'broad_projects', 'on_call_list']); wr.writeheader(); wr.writerows(gap)
print('tag gap (not Homebuilder-tagged, engaged or with a builder deal, confirmed sheet match):', len(gap), 'with a strict project', sum(1 for g in gap if g['strict_projects']), 'with a broad project', sum(1 for g in gap if g['broad_projects']))

# ---------------- 4. score and rank ----------------
out = []
sheet_names = set(bnames)
for w in conf_m + ver_m:
    b = w['sheet_builder']
    if b not in B_rows: w['has_B'] = ''; continue
    L = B_rows[b]; w['has_B'] = 'yes'
    strict = [p for p in L if p['strict']]
    pool = strict or L
    lead = max(pool, key=lambda p: (p['urg'], p['date'] or ''))
    if b in A_builders:  # the Call List's own lead wins ties (undated rows tie on urgency)
        ck = cl[b]['key'].split('|')[0]; cn = cl[b]['project'].strip()
        hit = [p for p in strict if p['site'] == ck and p['name'].strip() == cn]
        if hit: lead = hit[0]
    scored = ''
    if b in A_builders and cl[b]['key'].split('|')[0] == lead['site'] and cl[b]['project'].strip() == lead['name'].strip():
        c = cl[b]; comps = dict(recency=float(c['recency']), stage_need=float(c['stage_need']), unfinanced=float(c['unfinanced']), lots_in_play=float(c['lots_in_play']))
        pf = c['p_financed']; basis = c['p_financed_basis']; src = 'Call List 2026-11-28 components, relationship set to 1.0'
        rel_old = float(c['relationship']); old = float(c['priority_score'])
    else:
        comps = dict(recency=round(lead['rec'], 2), stage_need=lead['need'], unfinanced=0.5, lots_in_play=round(min(1.0, lots_in_play(lead, L) / PS['lots_in_play']['lots_at_full_score']), 2))
        pf = '0.5'; basis = 'not screened (no new Elementix screens in this dry run)'; src = 'recomputed with the Call List formula; loan screen not run'; rel_old = None; old = None
    score = sum(W[k] * v for k, v in comps.items()) + W['relationship'] * 1.0
    w.update(strict_A='yes' if strict else '', lead=lead, lead_strict=lead['strict'], score=round(score, 3), comps=comps, p_financed=pf, p_basis=basis, score_src=src,
             cl_old_score=old, cl_rel_old=rel_old, strict_projects=strict, all_projects=sorted(L, key=lambda p: -p['urg']), cl_flag=(cl[b]['flag'] if b in cl else ''), cl_section=(cl[b]['section'] if b in cl else ''), cl_rank=(cl[b]['rank'] if b in cl else ''))
# one row per sheet builder (several HubSpot companies can match one builder)
g = collections.defaultdict(list)
for w in conf_m + ver_m:
    if w.get('has_B'): g[w['sheet_builder']].append(w)
rows = []
for b, ws in g.items():
    ws.sort(key=lambda w: (w['match_quality'] != 'confirmed', w['last_reply_or_meeting'] == 'not logged', ''.join(chr(255 - ord(ch)) for ch in w['last_reply_or_meeting'])))
    w = ws[0]; w['dups'] = ws[1:]; rows.append(w)
# validation: reproduce Call List score from components
bad = 0; n = 0
for w in rows:
    if w['cl_old_score'] is not None:
        n += 1; s = sum(W[k] * v for k, v in w['comps'].items()) + W['relationship'] * w['cl_rel_old']
        if abs(s - w['cl_old_score']) > 0.0015: bad += 1
print('score reproduction vs Call List', n - bad, 'of', n, 'within 0.0015')
cand_by = {(c['site_code'], c['builder'], c['project'].strip()): c for c in cands}
def why_not(w):
    if w['strict_A']: return ''
    lead = w['lead']; c = cand_by.get((lead['site'], w['sheet_builder'], lead['name'].strip()))
    if c is None: return 'lead project not in candidates.csv'
    if c['status'] == 'dropped': return f"{c['drop_reason']}: {c['drop_detail']}"
    if 'stale filing' in c['flags'].split('; '): return 'stale filing: older than 24 months'
    if w['sheet_builder'] not in cl: return 'removed from the Call List after the loan screen (recorded loan on the site)'
    return 'Call List section: ' + cl[w['sheet_builder']]['section']
for w in rows: w['why_not_strict'] = why_not(w)
rows.sort(key=lambda w: (0 if w['strict_A'] else 1, -w['score'], w['sheet_builder']))
for i, w in enumerate(rows, 1): w['rank'] = i
for w in rows:
    lead = w['lead']; lots_note = f"{lead['lots']} lots"
    st = 'plat recorded' if lead['key'] in ('plat', 'plat_started') and lead['stage'].startswith('Lots planned') else lead['type']
    sec = f"; {len(w['strict_projects'])} Call List project(s) in window" if w['strict_A'] else '; no project meets the Call List rules (broad only)'
    w['why'] = (f"{lead['type']} filed {lead['date'] or 'not on record (undated)'} ({lead['days']}d), {lead['lots']} lots, {lead['stage'].lower()}{sec}; "
                f"{w['lifecycle']}, last reply/meeting {w['last_reply_or_meeting']}" + ("; lost a deal before" if w['lost_deal_before'] else '') + ("; OPEN deal " + w['open_deal_names'] if w['open_deal'] else '') + ("; HOLD deal " + w['open_deal_names'] if w['hold_deal'] and not w['open_deal'] else '')
                + f" (sources: Keenan's sheet 2026-11-27, HubSpot 2026-11-28)")
hdr = ['rank', 'definition', 'builder', 'hubspot_company_id', 'hubspot_name', 'match_quality', 'match_how', 'previous_owner', 'current_owner', 'lifecycle', 'last_reply_or_meeting', 'open_deal_flag', 'hold_deal_flag', 'lost_deal_before',
       'open_or_hold_deals', 'name_review_not_a_builder', 'score_1.0_relationship', 'score_basis', 'p_financed', 'p_financed_basis', 'lead_project', 'lead_type', 'lead_stage', 'lead_filing_date', 'lead_days_since_filed', 'lead_lots', 'lead_metro_county',
       'lead_meets_call_list_rules', 'why_not_on_call_list', 'strict_projects_n', 'broad_projects_n', 'other_projects', 'other_hubspot_company_ids', 'call_list_rank_2026-11-28', 'call_list_flags', 'why_worth_a_call']
with open(os.path.join(HERE, 'warm-ranked.csv'), 'w', newline='', encoding='utf-8') as f:
    wr = csv.writer(f); wr.writerow(hdr)
    for w in rows:
        lead = w['lead']; others = [p for p in w['all_projects'] if p is not lead]
        wr.writerow([w['rank'], 'A strict + B broad' if w['strict_A'] else 'B broad only', w['sheet_builder'], w['company_id'], w['name'], w['match_quality'], w['match_how'], w['previous_owner'], w['current_owner'], w['lifecycle'],
                     w['last_reply_or_meeting'], w['open_deal'], w['hold_deal'], w['lost_deal_before'], w['open_deal_names'], w['name_review'], w['score'], w['score_src'], w['p_financed'], w['p_basis'],
                     lead['name'], lead['type'], lead['stage'], lead['date'] or 'not on record', lead['days'] if lead['days'] is not None else '', lead['lots'], f"{lead['metro']} / {lead['county']}", 'yes' if lead['strict'] else 'no', w['why_not_strict'],
                     len(w['strict_projects']), len(w['all_projects']), ' || '.join(fmt(p) for p in others[:6]) + (f' || (+{len(others)-6} more)' if len(others) > 6 else ''),
                     ';'.join(d['company_id'] for d in w['dups']), w['cl_rank'], w['cl_flag'], w['why']])
for fn, items in (('warm-population.csv', [w for w in warm]),):
    keys = ['company_id', 'name', 'source', 'current_owner', 'previous_owner', 'cleanup_action', 'pool_status', 'lifecycle', 'state', 'why_warm', 'last_reply', 'last_meeting', 'last_reply_or_meeting', 'n_deals', 'open_deal', 'hold_deal', 'open_deal_names', 'lost_deal_before', 'dq', 'lead_quality', 'name_review', 'sheet_builder', 'match_how', 'match_quality', 'has_B', 'strict_A']
    with open(os.path.join(HERE, fn), 'w', newline='', encoding='utf-8') as f:
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); wr.writeheader(); wr.writerows(items)
unm = [w for w in live if not w['match_quality']]
with open(os.path.join(HERE, 'warm-unmatched.csv'), 'w', newline='', encoding='utf-8') as f:
    wr = csv.writer(f); wr.writerow(['company_id', 'name', 'state', 'previous_owner', 'lifecycle', 'last_reply_or_meeting', 'open_deal', 'hold_deal', 'name_review_not_a_builder', 'closest_sheet_builder', 'closeness'])
    for w in sorted(unm, key=lambda w: (w['name_review'], w['name'].lower())):
        m = difflib.get_close_matches(norm(w['name']), nkeys, n=1, cutoff=0.8)
        wr.writerow([w['company_id'], w['name'], w['state'], w['previous_owner'], w['lifecycle'], w['last_reply_or_meeting'], w['open_deal'], w['hold_deal'], w['name_review'], sorted(by_norm[m[0]])[0] if m else '', round(difflib.SequenceMatcher(None, norm(w['name']), m[0]).ratio(), 2) if m else ''])

# ---------------- 5. summary and allocation ----------------
C = collections.Counter
def reps(setrows):
    return C(w['previous_owner'] for w in setrows)
A_set = [w for w in rows if w['strict_A']]; B_set = rows
summ = dict(
    homebuilder_companies_three_books=n_three_hb, warm_total_before_dq=len(warm), warm_by_source=C(w['source'] for w in warm), dq_excluded=len(dqw), dq_by_source=C(w['source'] for w in dqw), dq_reason=C(('lifecycle Disqualified' if w['lifecycle'] == 'Disqualified' else 'lead_quality ' + w['lead_quality']) for w in dqw),
    warm_live=len(live), warm_live_by_source=C(w['source'] for w in live), warm_why=C(w['why_warm'].split('+')[0] if False else ('reply/meeting' if ('reply' in w['why_warm'] or 'meeting' in w['why_warm']) else ('deal' if 'deal' in w['why_warm'] else 'lifecycle only')) for w in live),
    open_deal=sum(1 for w in live if w['open_deal']), hold_deal=sum(1 for w in live if w['hold_deal']), name_review=sum(1 for w in live if w['name_review']),
    match_confirmed=len(conf_m), match_verify=len(ver_m), unmatched=len(unm), unmatched_name_review=sum(1 for w in unm if w['name_review']),
    unmatched_market_states=sum(1 for w in unm if w['state'] in ('TX', 'NC', 'GA', 'Texas', 'North Carolina', 'Georgia', 'SC', 'South Carolina')),
    A_builders=len(A_set), A_builders_confirmed=sum(1 for w in A_set if w['match_quality'] == 'confirmed'), B_builders=len(B_set), B_builders_confirmed=sum(1 for w in B_set if w['match_quality'] == 'confirmed'),
    A_projects=sum(len(w['strict_projects']) for w in A_set), B_projects=sum(len(w['all_projects']) for w in B_set),
    A_open=sum(1 for w in A_set if w['open_deal']), B_open=sum(1 for w in B_set if w['open_deal']), A_hold=sum(1 for w in A_set if w['hold_deal']), B_hold=sum(1 for w in B_set if w['hold_deal']),
    A_by_prev=reps(A_set), B_by_prev=reps(B_set), A_name_review=sum(1 for w in A_set if w['name_review']), B_name_review=sum(1 for w in B_set if w['name_review']),
    sheet_builders_total=len(bnames), sheet_builders_warm_matched=len({w['sheet_builder'] for w in conf_m + ver_m}), land_rows_blank_lots=sum(1 for p in projects if p['stage'].strip() == 'Land, not yet subdivided' and not p['lots'].strip()),
    A_metro=C(w['lead']['metro'] for w in A_set), B_metro=C(w['lead']['metro'] for w in B_set),
)
# allocation: by previous owner vs even (serpentine by rank between Ben and Mike)
def serp(rs):
    a = {'Ben Conte': [], 'Michael Lipman': []}
    for i, w in enumerate(rs):
        a['Ben Conte' if (i % 4) in (0, 3) else 'Michael Lipman'].append(w)
    return a
alloc = {}
for label, S in (('A', A_set), ('B', B_set)):
    prev = {'Ben Conte': [w for w in S if w['previous_owner'] == 'Ben Conte'], 'Michael Lipman': [w for w in S if w['previous_owner'] == 'Michael Lipman'],
            'Christopher Hubler (left; no rep)': [w for w in S if w['previous_owner'] == 'Christopher Hubler'], 'blank / other owner (no rep)': [w for w in S if w['previous_owner'] not in ('Ben Conte', 'Michael Lipman', 'Christopher Hubler')]}
    ev = serp(S)
    alloc[label] = dict(by_previous_owner={k: len(v) for k, v in prev.items()}, even_serpentine={k: len(v) for k, v in ev.items()},
        rough10_prev={k: -(-len(v) // 10) for k, v in prev.items()}, rough10_even={k: -(-len(v) // 10) for k, v in ev.items()},
        first_rough_prev_top10={k: [w['rank'] for w in v[:10]] for k, v in prev.items() if k in ('Ben Conte', 'Michael Lipman')})
    # previous-owner plus Chris's / blank split evenly (serpentine) on top
    rest = [w for w in S if w['previous_owner'] not in ('Ben Conte', 'Michael Lipman')]
    r2 = serp(rest); alloc[label]['prev_plus_rest_even'] = {k: len(prev[k]) + len(r2[k]) for k in ('Ben Conte', 'Michael Lipman')}
summ['allocation'] = alloc
json.dump(summ, open(os.path.join(HERE, 'warm-summary.json'), 'w'), indent=1, default=dict)
print(json.dumps(summ, indent=1, default=dict))
print('\nTOP 12')
for w in rows[:12]:
    print(w['rank'], w['sheet_builder'], w['company_id'], w['previous_owner'], w['lifecycle'], w['last_reply_or_meeting'], w['score'], w['lead']['name'], w['lead']['date'], w['lead']['lots'], w['match_quality'], 'open' if w['open_deal'] else '', 'strict' if w['strict_A'] else '')

# ---------------- 6. markdown tables for findings.md ----------------
def short(p):
    return f"{p['name'].strip()} ({p['type']}, {p['stage'].split(',')[0].lower()}, {p['date'] or 'undated'}, {p['lots']} lots)"
def tbl(S):
    L = ['| # | Builder | HubSpot id | Previous owner | Last reply/meeting | Deal flag | Lead project: type, stage, filed, lots | Other projects | Score |', '|---|---|---|---|---|---|---|---|---|']
    for w in S:
        lead = w['lead']; oth = [p for p in w['all_projects'] if p is not lead]
        flag = ('OPEN ' if w['open_deal'] else '') + ('HOLD ' if w['hold_deal'] else '') + ('lost before' if w['lost_deal_before'] else '')
        L.append(f"| {w['rank']} | {w['sheet_builder']}{' (verify match)' if w['match_quality']=='verify' else ''} | {w['company_id']} | {w['previous_owner'].replace('Christopher Hubler','Chris (left)')} | {w['last_reply_or_meeting']} | {flag.strip() or '-'} | {lead['name'].strip()}: {lead['type']}, {lead['stage'].split(',')[0].lower()}, {lead['date'] or 'undated'}, {lead['lots']} lots | {len(oth)} | {w['score']} |")
    return '\n'.join(L)
open(os.path.join(HERE, 'tables.md'), 'w').write('### A (strict)\n\n' + tbl(A_set) + '\n\n### B-only (broad, not on the Call List)\n\n' + tbl([w for w in rows if not w['strict_A']]) + '\n')
