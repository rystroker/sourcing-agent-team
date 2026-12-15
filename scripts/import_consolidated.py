#!/usr/bin/env python3
"""Copy the sheet's "consolidated projects list" tab into the repo for Signal Explorer's Projects view.

Two ways in, the same rows in the same order (Source Repoint chunk 1, 2026-12-15: the cloud pull matched the export
on all 634 rows; only number format and trailing spaces differed):
  --raw DIR : the cloud path. A subagent pulls the tab (sheet 1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o, gid 582686848)
              with Sheets get_values in 100-row chunks of three column sets that skip the phone and email columns and the
              site outline: a = A..CJ, b = CM..CN, c = CQ..DG, written verbatim as DIR/<set>-NN.json (scripts/pull_sheet.md).
  --tab / default: Keenan's parcel-intel export recent_signal_leads_<date>_loancheck.csv on Ryan's Mac (the fallback). Only those rows go in (Keenan, 2026-12-14, "A": the view matches the tab exactly).
Phones, emails and the site outline are left out (phones and emails live in HubSpot, never in git).
No mention of FNCR in the data (Keenan, 2026-12-14).
One row per project + builder (Keenan, 2026-12-14), matched ignoring case and spacing. The row kept: the one with
a site code (a project, not a raw parcel), then the newest latest signal, then the most filled cells. Each other
row is listed on the kept row in merged_rows (site or parcel, address, stage, signal, loan check, tab).

Writes data/sheet-<date>/consolidated.csv and consolidated-meta.json.
  python3 -I scripts/import_consolidated.py --date 2026-12-14
  python3 -I scripts/import_consolidated.py --date 2026-12-14 --tab <path>
  python3 -I scripts/import_consolidated.py --date 2026-12-16 --raw data/sheet-2026-12-16/raw/consolidated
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


SETS = ('a', 'b', 'c')


def read_raw(d):
    """Stitch the three column sets back into one row per sheet row. Each set's files are read in NN order."""
    parts = {}
    for k in SETS:
        fs = sorted(glob.glob(os.path.join(d, f'{k}-[0-9][0-9].json')))
        if not fs:
            sys.exit(f'no {k}-NN.json in {d}')
        parts[k] = [r for f in fs for r in json.load(open(f, encoding='utf-8'))]
    n = {len(v) for v in parts.values()}
    if len(n) != 1:
        sys.exit(f'column sets disagree on row count: ' + ', '.join(f'{k}={len(v)}' for k, v in parts.items()))
    heads = [parts[k][0] for k in SETS]
    head = [c for h in heads for c in h]
    if len(set(head)) != len(head) or any(DROP.match(c) for c in head):
        sys.exit('pulled header repeats a column or carries a phone, email or outline column')
    rows = []
    for i in range(1, len(parts['a'])):
        cells = []
        for k, h in zip(SETS, heads):
            r = parts[k][i]
            cells += (list(r) + [''] * len(h))[:len(h)]
        if any(str(c).strip() for c in cells):
            rows.append(dict(zip(head, (str(c) for c in cells))))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--tab', help='the tab export; default: newest recent_signal_leads_*_loancheck.csv on or before --date')
    ap.add_argument('--out', help='write here instead of data/sheet-<date>/ (shadow runs, tests)')
    ap.add_argument('--raw', help='folder of get_values parts a-NN.json, b-NN.json, c-NN.json (the cloud pull)')
    a = ap.parse_args()
    if a.raw:
        src = 'Sheets get_values, tab gid 582686848'
        rows = read_raw(a.raw)
    else:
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
    out = a.out or os.path.join(ROOT, 'data', 'sheet-' + a.date)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'consolidated.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    meta = {'date': a.date, 'rows': len(rows), 'columns': len(cols), 'source': src if a.raw else os.path.basename(src),
            'tab': 'consolidated projects list', 'tab_rows': len(rows) + merged, 'duplicates_merged': merged, 'left_out': 'contact phones and emails, site outline'}
    json.dump(meta, open(os.path.join(out, 'consolidated-meta.json'), 'w'), indent=1)
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
