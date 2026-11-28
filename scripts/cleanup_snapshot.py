#!/usr/bin/env python3 -I
"""Cleanup snapshot: regenerate Ron's change list, the rollback export and the expected counts
for the reset of the reps' builder books (Ryan, 2026-11-27/28; plan: runs/2026-11-28/cleanup-plan.md).

Reads HubSpot pull files (read-only pulls; nothing here writes to HubSpot) and writes, under --out:
  cleanup-ron-list.csv        one row per Homebuilder company owned by Ben, Michael or Chris: action
                              KEEP / RETURN_TO_POOL (clear the owner) / ASSIGN_NAMED_REP (Ryan names the rep)
  cleanup-before-export.csv   the rollback file: EVERY company the three own (all sub-types)
  cleanup-counts.md           the counts the plan quotes, by category and owner
  cleanup-expected.json       the numbers the Sunday checks compare against
  cleanup-checks.md           the runnable HubSpot queries for the after-checks, with the expected numbers filled in

Rule (Ryan): a rep keeps a builder only if, in the last 90 days, the builder replied to that rep (an incoming
email on an email the rep owns) or the rep logged a call where they spoke (Connected or Verified Contact).
Outgoing email, voicemail and no-answer do not count. A deal does not keep a builder. Itani is an exception
while its two Clear to Close deals are open. Christopher Hubler has left: all his builders come back, and
those with a relationship (replied or met ever, or any deal) are ASSIGN_NAMED_REP with the owner left as
"(Ryan names)"; the suggested split in the file is a suggestion only. Returned builders get a BLANK owner
(Ryan, 2026-11-28). The snapshot is taken when Ryan tells the reps; a call logged after that moment does not
rescue a builder (re-run this script at that moment from fresh pulls).

Pull files needed in --pulls (HubSpot connector `query_crm_data`; page with `ORDER BY hs_object_id ASC LIMIT 500
OFFSET n`; the connector returns ~25 rows inline, so save the JSON it writes to a tool-results file and convert
it by script, never retype). OWNERS: ben=404745642, mike=81820750, chris=488628763. Full SQL is in
reference/scoreboard-queries.md under "Cleanup snapshot (reset of the reps' books)".
  companies_<ben|mike|chris>.tsv  every company owned (all sub-types); header = the 13 property names:
        hs_object_id, name, hubspot_owner_id, company_sub_type, lifecyclestage, num_contacted_notes,
        notes_last_contacted, num_associated_deals, domain, lead_quality, state, hubspot_owner_assigneddate, createdate
  replies_<ben|mike|chris>.tsv    incoming emails ever on that owner's Homebuilder companies, per company
        (header labels as the connector returns them: "Company [hs_object_id]", "(Maximum) Activity date [...]")
  meetings_<ben|mike|chris>.tsv   logged meetings ever, per company, same shape
  deals_<ben|mike|chris>.tsv      Builder Deal Pipeline deals on that owner's Homebuilder companies
        (labels "Deal Name [dealname]", "Deal Stage [dealstage]", "Company [hs_object_id]", ...)
  keepreplies_<ben|mike>.tsv      incoming emails on emails the rep owns, company owned by the rep, since cutoff
  keepcalls_<ben|mike>.tsv        Connected / Verified Contact calls by the rep on their companies since cutoff
        (a file whose only line is "empty" means the query returned nothing)
Python 3 standard library only. Run:
  python3 -I scripts/cleanup_snapshot.py --date 2026-11-28 --snapshot-at "2026-11-28 12:30 ET" \
      --pulls runs/2026-11-28/cleanup-pulls --out runs/2026-11-28 --unowned-before 2317
"""
import argparse, collections, csv, datetime as dt, glob, html, json, os, re, sys

OWNERS = {'ben': ('404745642', 'Ben Conte'), 'mike': ('81820750', 'Michael Lipman'),
          'chris': ('488628763', 'Christopher Hubler')}
OWNER_NAME = {v[0]: v[1] for v in OWNERS.values()}
LIFECYCLE = {'lead': '1 Known', 'marketingqualifiedlead': '2 Sales Ready', '1191618385': '3 Working',
             'salesqualifiedlead': '4 Engaged', 'opportunity': '5 Pipeline', 'customer': '6 Customer',
             '1395504544': 'Recycle', '164524984': 'Disqualified'}
STAGES = {'1158225588': 'New Submission', '1322133851': 'Capital Review', '1158225589': 'LOI Issued',
          '1158225591': 'Document Gathering', '1158225592': 'Underwriting', '1319909426': 'Clear to Close',
          '1319909427': 'Funded - Active', '1158225593': 'Funded - Closed', '1158225664': 'Lost/Dead',
          '1387982883': 'HOLD'}
CLOSED = {'1158225593', '1158225664'}
CAT_TEXT = {
    'Never contacted': 'never contacted (0 logged contacts)',
    'Started, unfinished (1-3)': '1-3 logged contacts, no reply, no meeting',
    'Finished, no reply (4-9)': '4-9 logged contacts, no reply, no meeting',
    'Over-worked, no reply (10+)': '10+ logged contacts, no reply, no meeting',
    'Replied or met, cold': 'replied or met before; no spoken call or reply to the rep in 90 days',
    'Disqualified': 'lifecycle stage is Disqualified'}
CAT_ORDER = list(CAT_TEXT)
# Name check only (a hint for a person to confirm, never a finding): lenders, brokers, law, banks, tech.
NAME_REVIEW = re.compile(r'\bbank\b|lending|lender|mortgage|financ|insurance|\blaw\b|google|roofstock|coldwell|'
                         r'keller williams|realty|\bcapital\b|investment|\bfund\b|advisor|brokerage', re.I)


def read_tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        lines = f.read().splitlines()
    if not lines or lines[0].strip() == 'empty':
        return []
    return list(csv.DictReader(lines, delimiter='\t'))


def col(row, *needles):
    for k in row:
        if all(n in k for n in needles):
            return k
    raise KeyError(needles)


def to_dt(v):
    """HubSpot dates come back as epoch milliseconds or ISO text; return a UTC datetime or None."""
    v = (v or '').strip()
    if not v:
        return None
    if re.fullmatch(r'\d{10,}', v):
        return dt.datetime.fromtimestamp(int(v) / 1000, dt.timezone.utc)
    try:
        d = dt.datetime.fromisoformat(v.replace('Z', '+00:00'))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return dt.datetime.combine(dt.date.fromisoformat(v[:10]), dt.time(), dt.timezone.utc)


def fmt(d):
    return d.strftime('%Y-%m-%d %H:%M:%S') if d else ''


def day(v):
    d = to_dt(v)
    return d.date() if d else None


def company_id_col(rows, prefer='Company [hs_object_id]'):
    for k in rows[0]:
        if k.startswith(prefer):
            return k
    return [k for k in rows[0] if 'hs_object_id' in k][0]


def last_by_company(path):
    out = {}
    rows = read_tsv(path)
    if not rows:
        return out
    ck = company_id_col(rows)
    tk = col(rows[0], 'Activity date')
    for r in rows:
        d = day(r[tk])
        if d and (r[ck] not in out or d > out[r[ck]]):
            out[r[ck]] = d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True, help='as-of date, YYYY-MM-DD (US Eastern)')
    ap.add_argument('--snapshot-at', required=True, help='exact snapshot time to stamp, e.g. "2026-11-28 12:30 ET"')
    ap.add_argument('--pulls', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--unowned-before', type=int, default=None,
                    help='Homebuilder companies with no owner at the snapshot (HubSpot count), for the pool check')
    ap.add_argument('--exception', action='append', default=['31573496140=404745642:Itani Development, two Clear to Close deals open (Ryan 2026-11-27)'],
                    help='company_id=owner_id:reason, kept despite no connection')
    ap.add_argument('--expect-owned', default=None, help='ben=N,mike=N,chris=N: abort if a company pull has another row count')
    a = ap.parse_args()

    asof = dt.date.fromisoformat(a.date)
    cutoff = asof - dt.timedelta(days=90)
    d14 = asof - dt.timedelta(days=14)
    exceptions = {}
    for e in a.exception:
        cid, rest = e.split('=', 1)
        oid, why = rest.split(':', 1)
        exceptions[cid] = (oid, why)

    # companies: every company owned by the three, all sub-types (the rollback export), then the Homebuilder subset
    allco = []
    for k in OWNERS:
        rows = read_tsv(os.path.join(a.pulls, f'companies_{k}.tsv'))
        if a.expect_owned:
            want = dict(x.split('=') for x in a.expect_owned.split(','))
            if k in want and len(rows) != int(want[k]):
                sys.exit(f'companies_{k}.tsv has {len(rows)} rows, expected {want[k]}')
        allco += rows
    ids = [r['hs_object_id'] for r in allco]
    if len(ids) != len(set(ids)):
        sys.exit('duplicate company ids in the company pulls')
    for r in allco:
        r['name'] = html.unescape(r['name'])
    hb = [r for r in allco if r['company_sub_type'] == 'Homebuilder']

    reply, meet = {}, {}
    for k in OWNERS:
        reply.update(last_by_company(os.path.join(a.pulls, f'replies_{k}.tsv')))
        meet.update(last_by_company(os.path.join(a.pulls, f'meetings_{k}.tsv')))
    deals = collections.defaultdict(list)
    for k in OWNERS:
        rows = read_tsv(os.path.join(a.pulls, f'deals_{k}.tsv'))
        if not rows:
            continue
        dn, ds = col(rows[0], 'Deal Name'), col(rows[0], 'Deal Stage')
        ck = company_id_col(rows)
        for r in rows:
            sid = re.search(r'\((\d+)\)', r[ds]).group(1)
            deals[r[ck]].append((r[dn].strip(), sid))
    keep_reason = {}
    for k in ('ben', 'mike'):
        oid = OWNERS[k][0]
        for r in read_tsv(os.path.join(a.pulls, f'keepreplies_{k}.tsv')):
            ck = company_id_col([r])
            d = day(r[col(r, 'Activity date')])
            keep_reason.setdefault((r[ck], oid), []).append(('reply', d))
        for r in read_tsv(os.path.join(a.pulls, f'keepcalls_{k}.tsv')):
            ck = company_id_col([r])
            d = day(r[col(r, 'Activity date')])
            keep_reason.setdefault((r[ck], oid), []).append(('spoken call', d))

    domains = collections.Counter(r['domain'].strip().lower() for r in hb if r['domain'].strip())
    snap = a.snapshot_at
    named_hot = {}
    rows_out, cat_count, flag_count = [], collections.Counter(), collections.Counter()
    for r in hb:
        i, o = r['hs_object_id'], r['hubspot_owner_id']
        n = int(float(r['num_contacted_notes'] or 0))
        lc = LIFECYCLE.get(r['lifecyclestage'], r['lifecyclestage'])
        rep, mt = reply.get(i), meet.get(i)
        engaged = bool(rep or mt)
        lastrm = max([x for x in (rep, mt) if x] or [None])
        alld = deals.get(i, [])
        opend = [x for x in alld if x[1] not in CLOSED]
        kept_evidence = keep_reason.get((i, o))
        is_exc = i in exceptions and exceptions[i][0] == o
        kept = bool(kept_evidence) or is_exc
        if kept:
            cat = 'Kept'
        elif lc == 'Disqualified':
            cat = 'Disqualified'
        elif engaged:
            cat = 'Replied or met, cold'
        elif n == 0:
            cat = 'Never contacted'
        elif n <= 3:
            cat = 'Started, unfinished (1-3)'
        elif n <= 9:
            cat = 'Finished, no reply (4-9)'
        else:
            cat = 'Over-worked, no reply (10+)'
        flags = []
        if NAME_REVIEW.search(r['name']):
            flags.append('NAME_REVIEW_NOT_A_BUILDER')
        if r['domain'].strip() and domains[r['domain'].strip().lower()] > 1:
            flags.append('SHARED_DOMAIN_DUPLICATE_CHECK')
        if lastrm and not kept and o != OWNERS['chris'][0] and lastrm >= cutoff:
            flags.append('REPLIED_TO_SOMEONE_ELSE_IN_90D')
        if lastrm and not kept and lastrm >= d14:
            flags.append('REPLY_OR_MEETING_LAST_14D')
        if opend:
            flags.append('OPEN_OR_HOLD_DEAL')
        if lc == 'Disqualified' and engaged:
            flags.append('DQ_BUT_REPLIED_BEFORE')
        if kept and i in ('19109070614', '9127659191'):
            flags.append('FIX_TAG_NOT_A_BUILDER')
        new_owner, sugg, pool = '', '', ''
        if kept:
            action = 'KEEP'
            if is_exc and not kept_evidence:
                reason = 'kept: exception, ' + exceptions[i][1]
            else:
                ev = sorted(kept_evidence, key=lambda x: x[1] or dt.date.min)[-1]
                reason = f'kept: {ev[0]} to the rep on {ev[1]} (cutoff {cutoff})'
        elif o == OWNERS['chris'][0] and (engaged or alld):
            action, new_owner = 'ASSIGN_NAMED_REP', '(Ryan names)'
            hot = bool(lastrm and lastrm >= cutoff)
            sugg = 'Ben Conte' if (alld or hot) else 'Michael Lipman'
            why = []
            if alld:
                why.append('has a deal on record')
            if engaged:
                why.append(f'replied or met before (last {lastrm})')
            reason = 'departed owner; relationship to keep: ' + ' and '.join(why)
            if lc == 'Disqualified':
                flags.append('DQ_CONFIRM_BEFORE_NAMING')
        else:
            action = 'RETURN_TO_POOL'
            reason = ('departed owner; ' if o == OWNERS['chris'][0] else
                      'no spoken call or reply to the rep in 90 days; ') + CAT_TEXT[cat]
            if opend:
                reason += '; open/HOLD deal treated as not live until decided or closed'
            pool = ('Warm: replied before' if cat == 'Replied or met, cold' else
                    'Disqualified' if cat == 'Disqualified' else 'Returned')
        cat_count[(o, action if action != 'RETURN_TO_POOL' and cat == 'Kept' else cat)] += 1
        flag_count.update(flags)
        prev = OWNER_NAME[o] if action != 'KEEP' else ''
        rows_out.append([i, r['name'], o, OWNER_NAME[o], action, new_owner, sugg, pool, prev, cat, reason, ';'.join(flags), lc, n,
                         lastrm or '', snap, str(cutoff)])
    rows_out.sort(key=lambda x: (x[4], x[3], x[9], x[1].lower()))

    os.makedirs(a.out, exist_ok=True)
    hdr = ['company_id', 'name', 'current_owner_id', 'current_owner', 'action', 'new_owner',
           'suggested_new_owner_for_ryan', 'pool_status', 'previous_owner', 'category', 'reason', 'flags', 'lifecycle_stage', 'logged_contacts',
           'last_reply_or_meeting', 'snapshot_at', 'cutoff_90d']
    with open(os.path.join(a.out, 'cleanup-ron-list.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(hdr)
        w.writerows(rows_out)

    # rollback export: every company the three own, all sub-types
    with open(os.path.join(a.out, 'cleanup-before-export.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Record ID', 'Name', 'Company owner ID', 'Company owner', 'Owner assigned date',
                    'Lifecycle stage', 'Last contacted', 'Number of times contacted', 'Create date',
                    'Company type', 'Snapshot at'])
        for r in sorted(allco, key=lambda r: (r['hubspot_owner_id'], int(r['hs_object_id']))):
            w.writerow([r['hs_object_id'], r['name'], r['hubspot_owner_id'], OWNER_NAME[r['hubspot_owner_id']],
                        fmt(to_dt(r['hubspot_owner_assigneddate'])),
                        LIFECYCLE.get(r['lifecyclestage'], r['lifecyclestage']),
                        fmt(to_dt(r['notes_last_contacted'])), r['num_contacted_notes'],
                        fmt(to_dt(r['createdate'])), r['company_sub_type'], snap])

    # counts and expected numbers
    by_owner_all = collections.Counter(r['hubspot_owner_id'] for r in allco)
    by_owner_hb = collections.Counter(r['hubspot_owner_id'] for r in hb)
    act = collections.Counter((x[2], x[4]) for x in rows_out)
    returns = sum(v for (o, ac), v in act.items() if ac == 'RETURN_TO_POOL')
    named = sum(v for (o, ac), v in act.items() if ac == 'ASSIGN_NAMED_REP')
    keeps = {o: act[(o, 'KEEP')] for o in OWNER_NAME}
    sugg_c = collections.Counter(x[6] for x in rows_out if x[4] == 'ASSIGN_NAMED_REP')
    pool_c = collections.Counter(x[7] for x in rows_out if x[4] == 'RETURN_TO_POOL')
    eng_before = collections.Counter(r['hubspot_owner_id'] for r in allco if r['lifecyclestage'] == 'salesqualifiedlead')
    ret_ids = {x[0] for x in rows_out if x[4] == 'RETURN_TO_POOL'}
    eng_after = collections.Counter(r['hubspot_owner_id'] for r in allco if r['lifecyclestage'] == 'salesqualifiedlead' and r['hs_object_id'] not in ret_ids)
    other_after = collections.Counter(r['hubspot_owner_id'] for r in allco if r['hs_object_id'] not in ret_ids)
    expected = {
        'snapshot_at': snap, 'as_of': str(asof), 'cutoff_90d': str(cutoff),
        'homebuilder_owned_before': {OWNER_NAME[o]: by_owner_hb[o] for o in OWNER_NAME},
        'all_owned_before': {OWNER_NAME[o]: by_owner_all[o] for o in OWNER_NAME},
        'before_export_rows': len(allco),
        'keep_rows': {OWNER_NAME[o]: keeps[o] for o in OWNER_NAME},
        'return_rows': returns, 'named_rep_rows': named,
        'suggested_split': dict(sugg_c),
        'homebuilder_owned_after_ben': keeps[OWNERS['ben'][0]], 'homebuilder_owned_after_mike': keeps[OWNERS['mike'][0]],
        'homebuilder_owned_after_chris': 0 if named == 0 else 'ASSIGN_NAMED_REP rows move to the named rep(s); 0 left with Chris',
        'unowned_homebuilder_before': a.unowned_before,
        'unowned_homebuilder_after': (a.unowned_before + returns) if a.unowned_before is not None else None,
        'pool_status_counts': dict(pool_c),
        'all_owned_after_before_naming': {OWNER_NAME[o]: other_after[o] for o in OWNER_NAME},
        'engaged_lifecycle_before': {OWNER_NAME[o]: eng_before[o] for o in OWNER_NAME},
        'engaged_lifecycle_after_before_naming': {OWNER_NAME[o]: eng_after[o] for o in OWNER_NAME},
        'keep_ids': sorted(x[0] for x in rows_out if x[4] == 'KEEP'),
        'return_ids_count': returns, 'named_ids_count': named,
    }
    with open(os.path.join(a.out, 'cleanup-expected.json'), 'w') as f:
        json.dump(expected, f, indent=1)

    with open(os.path.join(a.out, 'cleanup-counts.md'), 'w') as f:
        f.write(f'# Cleanup snapshot counts\n\nSnapshot {snap}; as-of {asof}; 90-day cutoff {cutoff} (connected on or after it).\n'
                f'Generated by `scripts/cleanup_snapshot.py` from `{a.pulls}`.\n\n')
        f.write('| Owner | All companies owned | Homebuilder owned | Keep | Return | Named rep (Ryan names) |\n|---|---|---|---|---|---|\n')
        for o, nm in OWNER_NAME.items():
            f.write(f'| {nm} | {by_owner_all[o]} | {by_owner_hb[o]} | {act[(o, "KEEP")]} | {act[(o, "RETURN_TO_POOL")]} | {act[(o, "ASSIGN_NAMED_REP")]} |\n')
        f.write(f'| **Total** | {len(allco)} | {len(hb)} | {sum(keeps.values())} | {returns} | {named} |\n\n')
        f.write('Returned (RETURN_TO_POOL) plus named (ASSIGN_NAMED_REP) builders by category:\n\n')
        f.write('| Category | ' + ' | '.join(OWNER_NAME.values()) + ' | Total |\n|---|---|---|---|---|\n')
        cc = collections.Counter((x[2], x[9]) for x in rows_out if x[4] != 'KEEP')
        for c in CAT_ORDER:
            vals = [cc[(o, c)] for o in OWNER_NAME]
            f.write(f'| {c} | ' + ' | '.join(map(str, vals)) + f' | {sum(vals)} |\n')
        f.write(f'\nSuggested split of the named rep set (a suggestion, Ryan names): {dict(sugg_c)}\n')
        f.write('\nFlags (overlays, none changes the action): ' + ', '.join(f'{k} {v}' for k, v in sorted(flag_count.items())) + '\n')
        f.write('\nNot a finding: NAME_REVIEW_NOT_A_BUILDER is a keyword check; Ron or Keenan confirms.\n')
    keep_ids = ', '.join(f"'{i}'" for i in expected['keep_ids'])
    ua = expected['unowned_homebuilder_after']
    with open(os.path.join(a.out, 'cleanup-checks.md'), 'w') as f:
        f.write(f"""# Cleanup after-checks (run read-only after Ron says he is done)

Snapshot {snap}; cutoff {cutoff}. Generated by `scripts/cleanup_snapshot.py`; the numbers are expected values from that snapshot.
Run each query with the HubSpot connector (`query_crm_data`, call `tool_guidance` first; `COUNT(*)`; two GROUP BY at most).
Owners: Ben 404745642, Mike 81820750, Chris 488628763. "Before naming" = Ryan has not yet named the rep(s) for the {named} ASSIGN_NAMED_REP rows;
once he has, those rows count under the named rep(s) (the file's suggested split is Ben {sugg_c.get('Ben Conte', 0)} / Mike {sugg_c.get('Michael Lipman', 0)}, not decided).
A check passes only when every number matches; any difference stops the work and goes on Ryan's note.

**K1 Homebuilder companies by owner**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IN ('404745642','81820750','488628763') GROUP BY hubspot_owner_id`
Expected: Ben {keeps[OWNERS['ben'][0]]} (plus his named share), Mike {keeps[OWNERS['mike'][0]]} (plus his named share), Chris 0 once the {named} named rows are assigned ({named} still with Chris before that).

**K2 Homebuilder companies with no owner (the pool)**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IS NULL GROUP BY hubspot_owner_id`
Expected: the row "Unassigned" = {ua} ({a.unowned_before} before + {returns} returned). Later companies that lose an owner for other reasons would add to it; there should be none.

**K3 the {len(expected['keep_ids'])} KEEP rows are unchanged**
`SELECT hs_object_id, hubspot_owner_id FROM COMPANY WHERE hs_object_id IN ({keep_ids})`
Expected: {len(expected['keep_ids'])} rows, each with the owner in `cleanup-ron-list.csv` (Ben {keeps[OWNERS['ben'][0]]}, Mike {keeps[OWNERS['mike'][0]]}).

**K4 every RETURN row has no owner, and carries a Pool status** (Ron's properties; internal names assumed `pool_status` and `previous_owner`, confirm after he creates them)
`SELECT pool_status, COUNT(*) FROM COMPANY WHERE hubspot_owner_id IS NULL AND pool_status IS NOT NULL GROUP BY pool_status`
Expected: {', '.join(f'{k} {v}' for k, v in sorted(pool_c.items()))} (total {returns}).
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE pool_status IS NOT NULL AND hubspot_owner_id IS NOT NULL GROUP BY hubspot_owner_id` Expected: no rows.

**K5 before-export count against HubSpot, and what the three own now**
Before-export file: {len(allco)} rows (Ben {by_owner_all[OWNERS['ben'][0]]}, Mike {by_owner_all[OWNERS['mike'][0]]}, Chris {by_owner_all[OWNERS['chris'][0]]}), taken from HubSpot's own owned counts `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hubspot_owner_id IN ('404745642','81820750','488628763') GROUP BY hubspot_owner_id`.
After: the same query, expected Ben {expected['all_owned_after_before_naming']['Ben Conte']}, Mike {expected['all_owned_after_before_naming']['Michael Lipman']}, Chris {expected['all_owned_after_before_naming']['Christopher Hubler']} before naming (Chris's {named} named rows still with him); after naming, Chris falls by {named} and Ben and Mike rise by their shares.

**K6 Scoreboard owner counts (Engaged by company owner, query G1 in `reference/scoreboard-queries.md`)**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id`
Expected for the three owners (all sub-types): before Ben {expected['engaged_lifecycle_before']['Ben Conte']}, Mike {expected['engaged_lifecycle_before']['Michael Lipman']}, Chris {expected['engaged_lifecycle_before']['Christopher Hubler']}; after (before naming) Ben {expected['engaged_lifecycle_after_before_naming']['Ben Conte']}, Mike {expected['engaged_lifecycle_after_before_naming']['Michael Lipman']}, Chris {expected['engaged_lifecycle_after_before_naming']['Christopher Hubler']}. Returned builders move to "no owner", so the Scoreboard's per-rep Engaged counts fall by exactly that difference; flag it on the Scoreboard note.

**K7 Chris's open deals have a new owner (only after Ryan names them)**
`SELECT hubspot_owner_id, dealstage, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id = '488628763' AND dealstage NOT IN ('1158225593','1158225664') GROUP BY hubspot_owner_id, dealstage`
Expected: 9 before, no rows after.

**K8 rollback readiness**: `cleanup-before-export.csv` has {len(allco)} data rows and its Record IDs are unique (`python3 -I -c` count or `wc -l` minus 1).
""")
    print(open(os.path.join(a.out, 'cleanup-counts.md')).read())
    print('wrote cleanup-ron-list.csv,', len(rows_out), 'rows; cleanup-before-export.csv,', len(allco), 'rows')


if __name__ == '__main__':
    main()
