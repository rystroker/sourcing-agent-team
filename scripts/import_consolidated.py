#!/usr/bin/env python3
"""Copy the sheet's "consolidated projects list" tab into the repo for Signal Explorer's Projects view.

The tab (sheet 1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o, gid 582686848) is too large for the Sheets connector,
so this copies the export it is loaded from: Keenan's parcel-intel recent_signal_leads_<date>_loancheck.csv, the
same rows in the same order. Only those rows go in (Keenan, 2026-12-14, "A": the view matches the tab exactly).
Phones, emails and the site outline are left out (phones and emails live in HubSpot, never in git).
No mention of FNCR in the data (Keenan, 2026-12-14).
One row per project + builder (Keenan, 2026-12-14), matched ignoring case and spacing. The row kept: the one with
a site code (a project, not a raw parcel), then the newest latest signal, then the most filled cells. Each other
row is listed on the kept row in merged_rows (site or parcel, address, stage, signal, loan check, tab).

Writes data/sheet-<date>/consolidated.csv and consolidated-meta.json.
  python3 -I scripts/import_consolidated.py --date 2026-12-14
  python3 -I scripts/import_consolidated.py --date 2026-12-14 --tab <path>
"""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTS = os.path.expanduser('~/a1-parcel-intel/data/exports')
NOFNCR = re.compile(r'\bFNCR\b\s*', re.I)
DROP = re.compile(r'^contact_\d+_(phones|emails)$|^site_outline_geojson$')


def newest(pattern, date):
    hits = sorted(p for p in glob.glob(os.path.join(EXPORTS, pattern)) if re.search(r'(\d{4}-\d{2}-\d{2})', p).group(1) <= date)
    return hits[-1] if hits else None


def norm(s):
    return re.sub(r'\s+', ' ', (s or '').strip().lower())


def brief(r):
    bits = [r.get('site_code') or ('parcel ' + r['parcel_apn'] if r.get('parcel_apn') else ''), r.get('address', ''),
            r.get('stage', ''), ' '.join(x for x in (r.get('latest_signal', ''), r.get('latest_signal_on', '')) if x),
            'loan check: ' + r['loan_check'] if r.get('loan_check') else '', '(' + r['source_tab'] + ')' if r.get('source_tab') else '']
    return ' · '.join(b for b in bits if b.strip())


def dedupe(rows):
    groups = {}
    for r in rows:
        groups.setdefault((norm(r.get('project')), norm(r.get('builder'))), []).append(r)
    out, merged = [], 0
    for r in rows:
        g = groups[(norm(r.get('project')), norm(r.get('builder')))]
        if r is not g[0]:
            continue
        keep = max(g, key=lambda x: (bool(x.get('site_code')), x.get('latest_signal_on', ''), sum(1 for v in x.values() if v)))
        rest = [x for x in g if x is not keep]
        if rest:
            keep['merged_rows'] = f"{len(rest)} more row{'s' if len(rest) > 1 else ''} for this project + builder: " + ' | '.join(brief(x) for x in rest)
            merged += len(rest)
        out.append(keep)
    return out, merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--tab', help='the tab export; default: newest recent_signal_leads_*_loancheck.csv on or before --date')
    a = ap.parse_args()
    src = a.tab or newest('recent_signal_leads_*_loancheck.csv', a.date)
    if not src:
        sys.exit('no recent_signal_leads_*_loancheck.csv on or before ' + a.date)
    rows = list(csv.DictReader(open(src, newline='', encoding='utf-8')))
    cols = [c for c in rows[0] if not DROP.match(c)]
    rows, merged = dedupe(rows)
    cols.append('merged_rows')
    for t in rows:
        for c, v in t.items():
            if v and 'fncr' in v.lower():
                t[c] = NOFNCR.sub('', v).strip()
    out = os.path.join(ROOT, 'data', 'sheet-' + a.date)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'consolidated.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    meta = {'date': a.date, 'rows': len(rows), 'columns': len(cols), 'source': os.path.basename(src),
            'tab': 'consolidated projects list', 'tab_rows': len(rows) + merged, 'duplicates_merged': merged, 'left_out': 'contact phones and emails, site outline'}
    json.dump(meta, open(os.path.join(out, 'consolidated-meta.json'), 'w'), indent=1)
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
