#!/usr/bin/env python3 -I
"""Cleanup v2 (Ryan, 2026-11-28): "No relationships needs to be owned unless there is a specific deal or project
identified." Replaces the 90-day connection keep rule. Reads the SAME pulls as scripts/cleanup_snapshot.py and the v1
list; writes runs/2026-11-28/cleanup-v2/. Never touches HubSpot and never overwrites the v1 files.

  KEEP                       company has an open or HOLD Builder Deal Pipeline record (stage not Funded - Closed / Lost/Dead,
                             the v1 OPEN_OR_HOLD_DEAL definition) and it is owned by a rep Ben/Mike, or sits on a company that
                             rep owns. Pulls are per owning company, so "sits on the rep's company" = the company's current owner.
  NEEDS_OWNER_DEAL_SPECIFIC  same, but the company owner is Christopher Hubler: no change in HubSpot, Ryan decides one at a time.
  RETURN_TO_POOL             everything else: blank owner. previous_owner and pool_status live only in OUR files.
  python3 -I scripts/cleanup_v2.py --pulls runs/2026-11-28/cleanup-pulls --v1 runs/2026-11-28 --warm research/warm/warm-ranked.csv --out runs/2026-11-28/cleanup-v2
"""
import argparse, collections, csv, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('cs', os.path.join(HERE, 'cleanup_snapshot.py'))
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
CHRIS, BEN, MIKE = '488628763', '404745642', '81820750'
REPS = {BEN, MIKE}

# The 9 open Chris-owned deals: stage/amount/company from HubSpot read 2026-11-28 (read-only query, deal owner in Ben/Mike/Chris)
CHRIS_DEALS = [
 ('65355070586', 'PiedmontResidential_Borrowing Base_ATL', 'LOI Issued', '2026-10-26', 375000, 'Piedmont Residential', '17253890422', 'Homebuilder', 'Christopher Hubler'),
 ('63027810440', 'FarrellProperties_Aurora_BTV', 'Capital Review', '2026-09-29', 500000, 'Farrell Properties', '56586556180', 'Homebuilder', 'Christopher Hubler'),
 ('64175470403', 'Newcastle Homes_Borrowing Base_BHM', 'Document Gathering', '2026-11-09', 500000, 'Newcastle Homes', '26592600219', 'Homebuilder', 'Christopher Hubler'),
 ('61646341020', 'StanleyMartin_Darlington_ATL', 'Funded - Active', '2026-07-01', 53920, 'Stanley Martin', '61434993301', 'Homebuilder', 'Ben Conte'),
 ('43657404421', 'Brighton Communities_Pinnacle Phase 2_BOI', 'HOLD', '2026-07-01', 79663.92, 'Brighton Communities', '20622644258', 'Homebuilder', 'Christopher Hubler'),
 ('61640356409', 'BeachCompany_ParadiseIsland_CHS', 'HOLD', '2026-09-29', 109462.5, 'The Beach Company', '55375878957', 'Land Developer (not Homebuilder, outside the 1,949)', 'Christopher Hubler'),
 ('64986266737', 'Southvale_Canton Hwy_ATL', 'HOLD', '2026-10-07', 100000, 'SouthVale', '55383804590', 'Land Developer (not Homebuilder, outside the 1,949)', 'Christopher Hubler'),
 ('63436461750', 'Ashton Gray_Ashton Bend_AUS', 'HOLD', '2026-10-25', 130000, 'Ashton Gray Development', '21136474181', 'Homebuilder', 'Christopher Hubler'),
 ('61916995991', 'HavennHomes_LocustGrove_ATL', 'HOLD', '2026-08-04', 13293, 'Havenn Homes', '42043669030', 'Homebuilder', 'Christopher Hubler'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pulls', required=True); ap.add_argument('--v1', required=True)
    ap.add_argument('--warm', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    v1 = list(csv.DictReader(open(os.path.join(a.v1, 'cleanup-ron-list.csv'), newline='')))
    # open deals per company (all pulls, every deal row; owner as named in the pull)
    deals = collections.defaultdict(dict)
    for k in ('ben', 'mike', 'chris'):
        rows = cs.read_tsv(os.path.join(a.pulls, f'deals_{k}.tsv'))
        if not rows: continue
        dn, ds, do = cs.col(rows[0], 'Deal Name'), cs.col(rows[0], 'Deal Stage'), cs.col(rows[0], 'Deal owner')
        did, ck = cs.col(rows[0], 'Deal [hs_object_id]'), cs.company_id_col(rows)
        for r in rows:
            sid = re.search(r'\((\d+)\)', r[ds]).group(1)
            if sid in cs.CLOSED: continue
            own = re.sub(r'\s*\(\d+\)', '', r[do]).strip()
            deals[r[ck]][r[did]] = (r[dn].strip(), cs.STAGES[sid], own)
    # company facts for rows that were KEEP in v1 (v1 category says only "Kept"): recompute the category ladder
    base = '/'.join(a.pulls.split('/')[:-1]) or '.'
    allco = {}
    for k in ('ben', 'mike', 'chris'):
        for r in cs.read_tsv(os.path.join(a.pulls, f'companies_{k}.tsv')): allco[r['hs_object_id']] = r
    reply, meet = {}, {}
    for k in ('ben', 'mike', 'chris'):
        reply.update(cs.last_by_company(os.path.join(a.pulls, f'replies_{k}.tsv')))
        meet.update(cs.last_by_company(os.path.join(a.pulls, f'meetings_{k}.tsv')))

    def category(i, r):
        lc = cs.LIFECYCLE.get(r['lifecyclestage'], r['lifecyclestage']); n = int(float(r['num_contacted_notes'] or 0))
        eng = bool(reply.get(i) or meet.get(i)) or lc in ('4 Engaged', '5 Pipeline', '6 Customer')
        if lc == 'Disqualified': return 'Disqualified'
        if eng: return 'Engaged before, now cold'
        if n == 0: return 'Never contacted'
        if n <= 3: return 'Started, unfinished (1-3)'
        if n <= 9: return 'Finished, no reply (4-9)'
        return 'Over-worked, no reply (10+)'
    out, diff = [], []
    for r in v1:
        i, oid = r['company_id'], r['current_owner_id']
        dd = deals.get(i, {})
        flags = [f for f in r['flags'].split(';') if f and f != 'OPEN_OR_HOLD_DEAL']
        cat = r['category'] if r['category'] != 'Kept' else category(i, allco[i])
        pool = r['pool_status']
        if dd:
            flags.append('OPEN_OR_HOLD_DEAL')
            act = 'NEEDS_OWNER_DEAL_SPECIFIC' if oid == CHRIS else 'KEEP'
            why = 'open/HOLD deal: ' + '; '.join(f'{n} ({s}, deal owner {o})' for n, s, o in dd.values())
            pool = 'Needs owner (deal-specific)' if act != 'KEEP' else ''
        else:
            act = 'RETURN_TO_POOL'
            why = 'no open or HOLD deal on the company; no relationship is owned without a deal or project (Ryan 2026-11-28)'
            pool = ('Warm: engaged before' if cat == 'Engaged before, now cold' else 'Disqualified' if cat == 'Disqualified' else 'Returned')
            if i in ('19109070614', '9127659191'): pool = 'Not a builder'
        prev = r['current_owner'] if act != 'KEEP' else ''
        row = dict(company_id=i, name=r['name'], current_owner_id=oid, current_owner=r['current_owner'], action_v2=act, action_v1=r['action'],
                   previous_owner=prev, pool_status=pool, category=cat, reason=why, flags=';'.join(flags),
                   open_deals=' | '.join(f'{d}:{n} [{s}] owner {o}' for d, (n, s, o) in dd.items()),
                   lifecycle_stage=r['lifecycle_stage'], logged_contacts=r['logged_contacts'], last_reply_or_meeting=r['last_reply_or_meeting'],
                   snapshot_at=r['snapshot_at'])
        out.append(row)
        if (r['action'], act) not in (('RETURN_TO_POOL', 'RETURN_TO_POOL'), ('KEEP', 'KEEP')) and not (r['action'] == 'RETURN_TO_POOL' and act == 'NEEDS_OWNER_DEAL_SPECIFIC' and False):
            diff.append(row)
    os.makedirs(a.out, exist_ok=True)
    def wr(name, rows, cols=None):
        cols = cols or list(rows[0].keys())
        with open(os.path.join(a.out, name), 'w', newline='') as f:
            w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    order = {'KEEP': 0, 'NEEDS_OWNER_DEAL_SPECIFIC': 1, 'RETURN_TO_POOL': 2}
    out.sort(key=lambda x: (order[x['action_v2']], x['current_owner'], x['category'], x['name'].lower()))
    wr('change-list.csv', out)
    wr('v1-v2-changes.csv', sorted(diff, key=lambda x: (x['current_owner'], x['action_v1'], x['name'].lower())))
    wr('needs-owner-deal-specific.csv', [x for x in out if x['action_v2'] == 'NEEDS_OWNER_DEAL_SPECIFIC'])
    hdr = ['deal_id', 'deal_name', 'stage', 'in_stage_since', 'amount', 'company', 'company_id', 'company_type', 'company_owner_today', 'suggested_owner', 'ryan_decides_one_at_a_time']
    with open(os.path.join(a.out, 'chris-open-deals.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(hdr)
        for d in CHRIS_DEALS: w.writerow(list(d[:8]) + [d[8], '', ''])
    # warm builders with a qualifying project, not yet allocated
    byid = {x['company_id']: x for x in out}
    warm = [r for r in csv.DictReader(open(a.warm, newline='')) if r['definition'].startswith('A strict')]
    wl = []
    for r in warm:
        x = byid.get(r['hubspot_company_id'])
        wl.append(dict(builder=r['builder'], hubspot_company_id=r['hubspot_company_id'], owner_today=r['current_owner'], lifecycle=r['lifecycle'],
                       last_reply_or_meeting=r['last_reply_or_meeting'], lead_project=r['lead_project'], lead_stage=r['lead_stage'],
                       lead_lots=r['lead_lots'], lead_metro=r['lead_metro_county'], strict_projects_n=r['strict_projects_n'],
                       call_list_rank=r['call_list_rank_2026-11-28'], p_financed=r['p_financed'],
                       v2_action=(x['action_v2'] if x else 'not in the 1,949 (not a Homebuilder owned by the three)'),
                       v2_pool_status=(x['pool_status'] if x else ''), open_deal=('yes' if x and x['open_deals'] else '')))
    wr('project-identified-not-allocated.csv', wl)

    # counts
    names = {BEN: 'Ben Conte', MIKE: 'Michael Lipman', CHRIS: 'Christopher Hubler'}
    c2 = collections.Counter((x['current_owner_id'], x['action_v2']) for x in out)
    c1 = collections.Counter((x['current_owner_id'], x['action_v1']) for x in out)
    pool = collections.Counter(x['pool_status'] for x in out if x['action_v2'] == 'RETURN_TO_POOL')
    ret_ids = {x['company_id'] for x in out if x['action_v2'] == 'RETURN_TO_POOL'}
    allc = collections.Counter(r['hubspot_owner_id'] for r in allco.values())
    after_all = collections.Counter(r['hubspot_owner_id'] for i, r in allco.items() if i not in ret_ids)
    eng_b = collections.Counter(r['hubspot_owner_id'] for r in allco.values() if r['lifecyclestage'] == 'salesqualifiedlead')
    eng_a = collections.Counter(r['hubspot_owner_id'] for i, r in allco.items() if r['lifecyclestage'] == 'salesqualifiedlead' and i not in ret_ids)
    v1exp = json.load(open(os.path.join(a.v1, 'cleanup-expected.json')))
    exp = dict(version='v2', snapshot_at=v1exp['snapshot_at'], homebuilder_owned_before=v1exp['homebuilder_owned_before'],
               all_owned_before=v1exp['all_owned_before'], before_export_rows=v1exp['before_export_rows'],
               keep_rows={names[o]: c2[(o, 'KEEP')] for o in names}, needs_owner_rows={names[o]: c2[(o, 'NEEDS_OWNER_DEAL_SPECIFIC')] for o in names},
               return_rows=len(ret_ids), return_rows_by_owner={names[o]: c2[(o, 'RETURN_TO_POOL')] for o in names},
               unowned_homebuilder_before=v1exp['unowned_homebuilder_before'], unowned_homebuilder_after=v1exp['unowned_homebuilder_before'] + len(ret_ids),
               pool_status_counts=dict(pool), all_owned_after={names[o]: after_all[o] for o in names},
               engaged_lifecycle_before={names[o]: eng_b[o] for o in names}, engaged_lifecycle_after={names[o]: eng_a[o] for o in names},
               keep_ids=sorted(x['company_id'] for x in out if x['action_v2'] == 'KEEP'),
               needs_owner_ids=sorted(x['company_id'] for x in out if x['action_v2'] == 'NEEDS_OWNER_DEAL_SPECIFIC'))
    json.dump(exp, open(os.path.join(a.out, 'expected.json'), 'w'), indent=1)
    with open(os.path.join(a.out, 'counts.md'), 'w') as f:
        f.write('# Cleanup v2 counts (open/HOLD deal keeps)\n\nSnapshot %s (same pulls as v1). Generated by `scripts/cleanup_v2.py`.\n\n' % v1exp['snapshot_at'])
        f.write('| Owner | Homebuilder owned | v1 keep | v1 return | v2 keep | v2 needs owner (deal-specific) | v2 return |\n|---|---|---|---|---|---|---|\n')
        for o in names:
            f.write(f"| {names[o]} | {v1exp['homebuilder_owned_before'][names[o]]} | {c1[(o,'KEEP')]} | {c1[(o,'RETURN_TO_POOL')]} | {c2[(o,'KEEP')]} | {c2[(o,'NEEDS_OWNER_DEAL_SPECIFIC')]} | {c2[(o,'RETURN_TO_POOL')]} |\n")
        T = lambda d, k: sum(v for (o, ac), v in d.items() if ac == k)
        f.write(f"| **Total** | {len(out)} | {T(c1,'KEEP')} | {T(c1,'RETURN_TO_POOL')} | {T(c2,'KEEP')} | {T(c2,'NEEDS_OWNER_DEAL_SPECIFIC')} | {T(c2,'RETURN_TO_POOL')} |\n\n")
        f.write('Pool status of the returned (our files only): ' + ', '.join(f'{k} {v}' for k, v in sorted(pool.items())) + '\n\n')
        f.write('Companies changing action v1 to v2: %d (see v1-v2-changes.csv).\n' % len(diff))
    print(open(os.path.join(a.out, 'counts.md')).read())
    for d in sorted(diff, key=lambda x: (x['current_owner'], x['action_v1'])):
        print(d['current_owner'], d['action_v1'], '->', d['action_v2'], d['name'], '|', d['open_deals'][:90] if d['open_deals'] else d['category'])

main()
