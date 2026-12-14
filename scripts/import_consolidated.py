#!/usr/bin/env python3
"""Copy Keenan's consolidated projects list into the repo for Signal Explorer's Projects view.

Two exports from Keenan's parcel-intel pipeline, joined into one file:
  consolidated_projects_list_<date>.csv          every project (Projects & land, Dallas, held and new leads)
  recent_signal_leads_<date>_loancheck.csv       the sheet's "consolidated projects list" tab: recent-signal
                                                 leads with the loan check, signals and every filing date
A loan-checked lead joins its project by lead_id, else by source tab + site code + project + builder + address.
Phones, emails and the site outline are left out (phones and emails live in HubSpot, never in git).

Writes data/sheet-<date>/consolidated.csv and consolidated-meta.json.
  python3 -I scripts/import_consolidated.py --date 2026-12-14
  python3 -I scripts/import_consolidated.py --date 2026-12-14 --all <path> --loans <path>
"""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTS = os.path.expanduser('~/a1-parcel-intel/data/exports')
NOFNCR = re.compile(r'\bFNCR\b\s*', re.I)
DROP = re.compile(r'^contact_\d+_(phones|emails)$|^site_outline_geojson$')


def newest(pattern, date):
    hits = sorted(p for p in glob.glob(os.path.join(EXPORTS, pattern)) if re.search(r'(\d{4}-\d{2}-\d{2})', p).group(1) <= date)
    return hits[-1] if hits else None


def key(r):
    return (r.get('source_tab', ''), r.get('site_code', ''), r.get('project', ''), r.get('builder', ''), r.get('address', ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--all')
    ap.add_argument('--loans')
    a = ap.parse_args()
    all_p = a.all or newest('consolidated_projects_list_*.csv', a.date)
    loan_p = a.loans or newest('recent_signal_leads_*_loancheck.csv', a.date)
    if not all_p:
        sys.exit('no consolidated_projects_list_*.csv on or before ' + a.date)
    rows = list(csv.DictReader(open(all_p, newline='', encoding='utf-8')))
    cols = [c for c in rows[0] if not DROP.match(c)]
    by_id = {r['lead_id']: r for r in rows if r.get('lead_id')}
    by_key = {}
    for r in rows:
        by_key.setdefault(key(r), []).append(r)
    joined = unmatched = 0
    used = set()
    if loan_p:
        loans = list(csv.DictReader(open(loan_p, newline='', encoding='utf-8')))
        cols += [c for c in loans[0] if c not in cols and not DROP.match(c)]
        for L in loans:
            t = by_id.get(L.get('lead_id')) if L.get('lead_id') else None
            if t is None:
                t = next((r for r in by_key.get(key(L), []) if id(r) not in used), None)
            if t is None:
                t = dict(L)
                rows.append(t)
                unmatched += 1
            else:
                joined += 1
            used.add(id(t))
            for c, v in L.items():
                if v != '' and not DROP.match(c):
                    t[c] = v
            t['loan_checked'] = 'yes'
    cols.append('loan_checked')
    for t in rows:   # Keenan, 2026-12-14: no mention of FNCR in the data
        for c, v in t.items():
            if v and 'fncr' in v.lower():
                t[c] = NOFNCR.sub('', v).strip()
    out = os.path.join(ROOT, 'data', 'sheet-' + a.date)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'consolidated.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    meta = {'date': a.date, 'rows': len(rows), 'columns': len(cols), 'all_projects': os.path.basename(all_p),
            'loan_check': os.path.basename(loan_p) if loan_p else None, 'loan_checked_joined': joined,
            'loan_checked_added': unmatched, 'left_out': 'contact phones and emails, site outline'}
    json.dump(meta, open(os.path.join(out, 'consolidated-meta.json'), 'w'), indent=1)
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
