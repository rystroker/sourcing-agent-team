#!/usr/bin/env python3
"""Rank counties by warm Homebuilder companies (read-only; stdlib only; run with python3 -I).

Inputs (all in this repo):
  research/warm/warm-population.csv              658 warm companies; 605 after dq == 'yes' removed
  research/warm/county/raw/homebuilder_company_location.tsv   HubSpot company city/state/zip/address (2026-11-28)
  research/warm/county/raw/deals_builder_pipeline_location.tsv  Builder Deal Pipeline deals: market, city, state, zip
  research/warm/county/ref/geo-data.csv          public ZIP-to-county crosswalk (github scpike/us-state-county-zip,
                                                 one county per ZIP: the county the ZIP is filed under)
  data/sheet-2026-11-27/projects.csv             Keenan's sheet (county + metro already covered)
No mortgage data is used (CLAUDE.md ground rule 3).

Office location, in order: ZIP (5-digit) -> county; else city+state where the crosswalk has exactly one county
for that city; else a hand-built city list (CITY_HAND, below); else unknown. Unknown stays unknown.
Build location (second signal): the zip of the company's Builder Deal Pipeline deals -> county.
Primary county = office county; if no office county, the deal county when exactly one distinct deal county,
else unknown (never a guess). Confidence is carried per company.
"""
import csv, collections, re, os, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
P = lambda *a: os.path.join(ROOT, *a)

ST = {'north carolina': 'NC', 'florida': 'FL', 'texas': 'TX', 'georgia': 'GA', 'california': 'CA', 'arizona': 'AZ',
      'tennessee': 'TN', 'south carolina': 'SC', 'new york': 'NY', 'ohio': 'OH', 'maryland': 'MD', 'utah': 'UT',
      'missouri': 'MO', 'colorado': 'CO', 'alabama': 'AL', 'indiana': 'IN', 'oregon': 'OR', 'virginia': 'VA',
      'washington': 'WA', 'illinois': 'IL', 'new jersey': 'NJ', 'michigan': 'MI', 'massachusetts': 'MA',
      'minnesota': 'MN', 'idaho': 'ID', 'oklahoma': 'OK', 'new mexico': 'NM', 'nevada': 'NV'}

# Hand-built city list: only for cities the crosswalk cannot settle (several counties, or not in it).
# Each is the county holding the city's seat / largest share; confidence is "city (hand)".
CITY_HAND = {
    ('GA', 'atlanta'): 'Fulton',       # crosswalk: Cobb, DeKalb, Fulton; city seat is Fulton
    ('GA', 'suwanee'): 'Gwinnett',     # not in crosswalk; Suwanee is mainly Gwinnett (part Forsyth)
    ('TX', 'hutto'): 'Williamson',     # not in crosswalk (state blank in HubSpot; Hutto TX is the only Hutto in the Austin market)
}

# Metro roll-up: hand-built county lists for the metros that matter here. Key (state, county).
METRO = {}
def _m(name, st, counties):
    for c in counties: METRO[(st, c)] = name
_m('Houston', 'TX', ['Harris', 'Fort Bend', 'Montgomery', 'Brazoria', 'Galveston', 'Waller', 'Liberty', 'Chambers'])
_m('Dallas-Fort Worth', 'TX', ['Dallas', 'Tarrant', 'Collin', 'Denton', 'Rockwall', 'Ellis', 'Kaufman', 'Johnson', 'Parker', 'Hunt', 'Hood'])
_m('Austin', 'TX', ['Travis', 'Williamson', 'Hays', 'Bastrop', 'Caldwell', 'Burnet'])
_m('San Antonio', 'TX', ['Bexar', 'Comal', 'Guadalupe', 'Medina', 'Bandera', 'Kendall'])
_m('Charlotte', 'NC', ['Mecklenburg', 'Union', 'Cabarrus', 'Gaston', 'Iredell', 'Lincoln', 'Rowan', 'Anson', 'Cleveland'])
_m('Charlotte', 'SC', ['York', 'Lancaster', 'Chester'])
_m('Raleigh', 'NC', ['Wake', 'Durham', 'Johnston', 'Harnett', 'Franklin', 'Chatham', 'Orange', 'Granville', 'Person', 'Lee'])
_m('Triad (Greensboro / Winston-Salem)', 'NC', ['Guilford', 'Forsyth', 'Randolph', 'Davidson', 'Rockingham', 'Alamance', 'Davie', 'Stokes'])
_m('Wilmington NC', 'NC', ['New Hanover', 'Brunswick', 'Pender', 'Onslow'])
_m('Atlanta', 'GA', ['Fulton', 'Cobb', 'Gwinnett', 'DeKalb', 'Cherokee', 'Forsyth', 'Clayton', 'Henry', 'Douglas', 'Paulding',
                     'Fayette', 'Coweta', 'Barrow', 'Walton', 'Newton', 'Rockdale', 'Bartow', 'Hall', 'Spalding', 'Jackson', 'Dawson'])
_m('Savannah', 'GA', ['Chatham', 'Effingham', 'Bryan'])
_m('Nashville', 'TN', ['Davidson', 'Williamson', 'Rutherford', 'Wilson', 'Sumner', 'Maury', 'Cheatham', 'Robertson', 'Dickson'])
_m('Knoxville', 'TN', ['Knox', 'Blount', 'Loudon', 'Anderson', 'Sevier'])
_m('Tampa', 'FL', ['Hillsborough', 'Pinellas', 'Pasco', 'Manatee', 'Sarasota', 'Hernando', 'Polk'])
_m('Orlando', 'FL', ['Orange', 'Seminole', 'Osceola', 'Lake', 'Volusia', 'Marion'])
_m('Jacksonville', 'FL', ['Duval', 'St. Johns', 'Clay', 'Nassau'])
_m('Southwest Florida', 'FL', ['Lee', 'Collier', 'Charlotte'])
_m('South Florida', 'FL', ['Miami-Dade', 'Broward', 'Palm Beach', 'St. Lucie', 'Martin'])
_m('Charleston', 'SC', ['Charleston', 'Berkeley', 'Dorchester'])
_m('Greenville-Spartanburg', 'SC', ['Greenville', 'Spartanburg', 'Anderson', 'Pickens'])
_m('Columbia SC', 'SC', ['Richland', 'Lexington', 'Kershaw'])
_m('Phoenix', 'AZ', ['Maricopa', 'Pinal'])
_m('Denver', 'CO', ['Denver', 'Arapahoe', 'Jefferson', 'Adams', 'Douglas', 'Boulder', 'Broomfield', 'El Paso'])
_m('Indianapolis', 'IN', ['Marion', 'Hamilton', 'Hendricks', 'Johnson', 'Hancock', 'Boone'])
_m('Birmingham', 'AL', ['Jefferson', 'Shelby'])
_m('Los Angeles', 'CA', ['Los Angeles', 'Orange', 'Riverside', 'San Bernardino', 'Ventura'])
_m('Boise', 'ID', ['Ada', 'Canyon'])

SUFFIX_MARKET = {'HOU': 'Houston', 'CLT': 'Charlotte', 'ATL': 'Atlanta', 'RDU': 'Raleigh', 'AUS': 'Austin'}


def norm_state(s):
    s = (s or '').strip().strip(',').strip()
    if s.lower() in ('unassigned', 'multi', 'multi-market'): return ''
    return ST.get(s.lower(), s.upper() if len(s) == 2 else s)


def load():
    cw = list(csv.DictReader(open(os.path.join(HERE, 'ref', 'geo-data.csv'))))
    zip2 = {r['zipcode'].zfill(5): (r['state_abbr'], r['county']) for r in cw}
    global ZIPCITY
    ZIPCITY = {r['zipcode'].zfill(5): r['city'].lower() for r in cw}
    city2 = collections.defaultdict(set)
    for r in cw:
        if not r['city'].lower().startswith('zcta'): city2[(r['state_abbr'], r['city'].lower())].add(r['county'])
    return zip2, city2


def zip5(z):
    m = re.match(r'^\s*(\d{5})(?:-\d{4})?\s*$', z or '')
    return m.group(1) if m else ''


def office(r, zip2, city2):
    """-> (state, county, conf, note)"""
    st, city = norm_state(r['state']), (r['city'] or '').strip().lower()
    z = zip5(r['zip'])
    if z and z in zip2 and z != '00000':
        zs, zc = zip2[z]
        if not st or st == zs: return zs, zc, 'zip', ''
        # zip and HubSpot state disagree: trust the zip only if the crosswalk's city for that zip equals the HubSpot city
        # (then the state field is the wrong one); otherwise the record is internally inconsistent and stays unknown.
        if city and ZIPCITY.get(z, '') == city: return zs, zc, 'zip', f'zip says {zs}, HubSpot state says {st}; city agrees with zip'
        return st, '', 'unknown', f'zip says {zs}, HubSpot state says {st}; city does not settle it: conflict, not used'
    if city and st:
        k = (st, city)
        if k in CITY_HAND: return st, CITY_HAND[k], 'city (hand)', 'crosswalk has several counties' if len(city2.get(k, ())) > 1 else ''
        cs = city2.get(k, set())
        if len(cs) == 1: return st, next(iter(cs)), 'city', ''
        if len(cs) > 1: return st, '', 'unknown', 'city spans several counties: ' + '/'.join(sorted(cs))
    if city and not st and ('', 'hutto') and (('TX', city) in CITY_HAND): return 'TX', CITY_HAND[('TX', city)], 'city (hand)', 'state blank in HubSpot'
    return st, '', 'unknown', 'no usable zip or city+state' + (' (non-US)' if st and len(st) > 2 and st not in ST.values() else '')


def main():
    zip2, city2 = load()
    loc = {r['hs_object_id']: r for r in csv.DictReader(open(os.path.join(HERE, 'raw', 'homebuilder_company_location.tsv')), delimiter='\t')}
    deals = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(HERE, 'raw', 'deals_builder_pipeline_location.tsv')), delimiter='\t'):
        deals[r['company_id']].append(r)
    pop = [x for x in csv.DictReader(open(P('research', 'warm', 'warm-population.csv'))) if x['dq'] != 'yes']
    assert len(pop) == 605, len(pop)

    SHEET_METROS = set(r['metro'] for r in csv.DictReader(open(P('data', 'sheet-2026-11-27', 'projects.csv'))))
    sheet = collections.defaultdict(set)  # (state, county) -> metros on Keenan's sheet
    SHEET_ST = {('Houston', 'Harris'): 'TX'}
    sheet_rows = list(csv.DictReader(open(P('data', 'sheet-2026-11-27', 'projects.csv'))))
    SC_COUNTIES = {'York', 'Lancaster', 'Chester'}
    for r in sheet_rows:
        m, c = r['metro'], r['county']
        s = {'Houston': 'TX', 'Austin': 'TX', 'Atlanta': 'GA', 'Raleigh': 'NC'}.get(m) or ('SC' if c in SC_COUNTIES else 'NC')
        sheet[(s, c)].add(m)

    out = []
    for x in pop:
        r = loc[x['company_id']]
        s, c, conf, note = office(r, zip2, city2)
        # build signal from deals
        dc, dm = set(), set()
        for d in deals.get(x['company_id'], []):
            z = zip5(d['deal_zip'])
            if z and z in zip2: dc.add(zip2[z])
            elif d['deal_zip'] in ('', 'Unassigned', '0'):
                dds, dcity = norm_state(d['deal_state']), d['deal_city'].strip().lower()
                if dds and dcity and len(city2.get((dds, dcity), ())) == 1: dc.add((dds, next(iter(city2[(dds, dcity)]))))
            suf = d['dealname'].strip().rsplit('_', 1)[-1].split()[0] if '_' in d['dealname'] else ''
            dm.add(d['market'] if d['market'] not in ('Unassigned', 'Multi') else ('suffix:' + suf if suf else ''))
        dm.discard('')
        if c: ps, pc, pconf = s, c, conf
        elif len(dc) == 1: (ps, pc), pconf = next(iter(dc)), 'deal zip (only signal)'
        elif len(dc) > 1: ps, pc, pconf = '', '', 'unknown'; note = (note + '; ' if note else '') + 'deals in several counties, no office county'
        else: ps, pc, pconf = s, '', 'unknown'
        out.append(dict(company_id=x['company_id'], name=x['name'], on_sheet=bool(x['sheet_builder']), state=ps, county=pc, conf=pconf, note=note,
                        office_city=r['city'].strip(), office_zip=r['zip'].strip(), office_state=r['state'].strip(),
                        deal_counties=sorted(f'{c2} {s2}' for s2, c2 in dc), deal_markets=sorted(dm), n_deals=len(deals.get(x['company_id'], [])),
                        recent=x['last_reply_or_meeting'], nr=x['name_review'] == 'yes', open_deal=bool(x['open_deal']), life=x['lifecycle']))

    def metro_of(s, c):
        if (s, c) in sheet: return sorted(sheet[(s, c)])[0]
        return METRO.get((s, c), f'Other ({s})')

    def agg(rows):
        d = collections.defaultdict(list)
        for o in rows:
            if o['county']: d[(o['state'], o['county'])].append(o)
        return d

    allw, unm = agg(out), agg([o for o in out if not o['on_sheet']])
    # build-signal counts: distinct companies with at least one deal zip in the county
    build = collections.defaultdict(set)
    for o in out:
        for dcs in o['deal_counties']:
            cc, ss = dcs.rsplit(' ', 1); build[(ss, cc)].add(o['company_id'])
    build_unm = collections.defaultdict(set)
    for o in out:
        if not o['on_sheet']:
            for dcs in o['deal_counties']:
                cc, ss = dcs.rsplit(' ', 1); build_unm[(ss, cc)].add(o['company_id'])

    def top(rows, n=5):
        # open Builder Deal first, then most recent reply/meeting first, then name
        rows = sorted(rows, key=lambda o: o['name'])
        rows.sort(key=lambda o: o['recent'] or '', reverse=True)
        rows.sort(key=lambda o: 0 if o['open_deal'] else 1)
        return '; '.join(o['name'] for o in rows[:n])

    keys = set(allw) | set(unm)
    rows = []
    for k in keys:
        a, u = allw.get(k, []), unm.get(k, [])
        rows.append(dict(state=k[0], county=k[1], metro=metro_of(*k), on_keenan_sheet='yes' if k in sheet else 'no',
                         warm_all=len(a), warm_not_on_sheet=len(u), warm_on_sheet=len(a) - len(u), warm_not_on_sheet_name_review_flag=sum(1 for o in u if o['nr']),
                         of_which_zip_or_city_office=sum(1 for o in a if o['conf'] in ('zip', 'city', 'city (hand)')),
                         of_which_deal_only=sum(1 for o in a if o['conf'].startswith('deal')),
                         build_signal_all=len(build.get(k, ())), build_signal_not_on_sheet=len(build_unm.get(k, ())),
                         top_builders_not_on_sheet=top(u), top_builders_all=top(a)))
    rows.sort(key=lambda r: (-r['warm_all'], r['state'], r['county']))
    for i, r in enumerate(rows, 1): r['rank_all'] = i
    for i, r in enumerate(sorted(rows, key=lambda r: (-r['warm_not_on_sheet'], r['state'], r['county'])), 1): r['rank_not_on_sheet'] = i
    hdr = ['rank_all', 'rank_not_on_sheet', 'state', 'county', 'metro', 'on_keenan_sheet', 'warm_all', 'warm_not_on_sheet', 'warm_not_on_sheet_name_review_flag', 'warm_on_sheet',
           'of_which_zip_or_city_office', 'of_which_deal_only', 'build_signal_all', 'build_signal_not_on_sheet', 'top_builders_not_on_sheet', 'top_builders_all']
    with open(os.path.join(HERE, 'counties-ranked.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(rows)

    # metro roll-up
    met = collections.defaultdict(lambda: dict(all=0, unm=0, counties=set(), sheet=False))
    for r in rows:
        m = met[r['metro']]; m['all'] += r['warm_all']; m['unm'] += r['warm_not_on_sheet']; m['counties'].add(f"{r['county']} {r['state']}")
        m['sheet'] = r['metro'] in SHEET_METROS
    with open(os.path.join(HERE, 'metros-ranked.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['metro', 'warm_all', 'warm_not_on_sheet', 'metro_on_keenan_sheet', 'counties_with_warm_builders'])
        for m, v in sorted(met.items(), key=lambda kv: -kv[1]['all']): w.writerow([m, v['all'], v['unm'], 'yes' if v['sheet'] else 'no', '; '.join(sorted(v['counties']))])

    # per-company file (location and confidence), for audit
    with open(os.path.join(HERE, 'company-county.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['company_id', 'name', 'on_keenan_sheet', 'state', 'county', 'confidence', 'note', 'office_city', 'office_state', 'office_zip', 'n_builder_deals', 'deal_counties', 'deal_markets'])
        for o in out: w.writerow([o['company_id'], o['name'], 'yes' if o['on_sheet'] else 'no', o['state'], o['county'], o['conf'], o['note'], o['office_city'], o['office_state'], o['office_zip'], o['n_deals'], '; '.join(o['deal_counties']), '; '.join(o['deal_markets'])])

    conf = collections.Counter(o['conf'] for o in out)
    unk = [o for o in out if not o['county']]
    summ = dict(n=len(out), n_not_on_sheet=sum(1 for o in out if not o['on_sheet']), conf=conf, conf_not_on_sheet=collections.Counter(o['conf'] for o in out if not o['on_sheet']),
                unknown=len(unk), unknown_not_on_sheet=sum(1 for o in unk if not o['on_sheet']), unknown_with_state=sum(1 for o in unk if o['state']),
                unknown_state_by=collections.Counter(o['state'] or '(blank)' for o in unk).most_common(8),
                zip_state_conflicts=sum(1 for o in out if 'zip says' in o['note']), conflicts_unresolved=sum(1 for o in out if 'conflict, not used' in o['note']),
                companies_with_deals=sum(1 for o in out if o['n_deals']), deal_county_known=sum(1 for o in out if o['deal_counties']),
                office_and_deal_differ=sum(1 for o in out if o['deal_counties'] and o['conf'] in ('zip', 'city', 'city (hand)') and f"{o['county']} {o['state']}" not in o['deal_counties']),
                city_hand_used=[(o['office_city'], o['state'], o['county']) for o in out if o['conf'] == 'city (hand)'],
                counties=len(rows))
    json.dump(summ, open(os.path.join(HERE, 'summary.json'), 'w'), indent=1, default=lambda v: dict(v) if isinstance(v, collections.Counter) else list(v))
    print(json.dumps(summ, indent=1, default=lambda v: dict(v)))
    for r in rows[:25]: print(r['rank_all'], r['rank_not_on_sheet'], r['state'], r['county'], r['metro'], r['on_keenan_sheet'], r['warm_all'], r['warm_not_on_sheet'], r['build_signal_all'])


if __name__ == '__main__':
    main()
