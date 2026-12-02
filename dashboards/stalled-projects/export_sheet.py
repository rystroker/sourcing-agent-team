import json, re, collections, urllib.parse, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule, DataBarRule
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L
B = '/tmp/claude-0/-home-user-sourcing-agent-team/ee8c75ab-9091-5140-9c2d-7af5f4de2424/scratchpad/blobs/'
P = json.load(open(B + '3a9dc4c6cc709417ab197c5e48a90a48.json'))['rows']
H = {h['builder']: h for h in json.load(open(B + '4544b0347187bbec60ea92b80d0f0640.json'))['rows']}
ST = {'13': 'GA', '37': 'NC', '45': 'SC', '48': 'TX'}
SHORT = {'Land, not yet subdivided': 'Land', 'Lots planned or platted, no homes started': 'Lots ready', 'Building homes': 'Building', 'Stalled': 'Stalled', 'Sold out': 'Sold out', 'Built out (inactive 3+ yrs)': 'Built out'}
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def addm(d, n):
    if not d: return None
    y, m = int(d[:4]), int(d[5:7]) - 1 + n
    y += m // 12; m %= 12
    return '%d-%02d%s' % (y, m + 1, d[7:])
def mon(d): return MON[int(d[5:7]) - 1] + ' ' + d[:4] if d else 'not on record'
stalled = [p for p in P if p['stage'] == 'Stalled']
sb = collections.Counter(p['builder'] for p in stalled)
rows = []
for p in stalled:
    lots, sold, perm = p['lots'], p['homes_sold'] or 0, p['homes_permitted'] or 0
    so = 'stage from sales' in (p['note'] or '')
    pct = sold / lots if lots else None
    base = None if pct is None else 'Stopped early' if pct < .25 else 'Stopped midway' if pct < .75 else 'Last few lots'
    started = max(perm, sold)
    h = H.get(p['builder'], {})
    ok = h.get('match_confidence') in ('High', 'Medium')
    st = ST.get((p['site_code'] or '')[2:4])
    addr = (p['address'] or '').strip()
    full = addr if re.search(r'\b(TX|NC|SC|GA)\b', addr) else (addr + ', ' + (p['county'] + ' County, ' if p['county'] else '') + (st or '')) if addr else ''
    m = p['months_in_stage']
    last = addm(p['entered_stage_on'], -12)
    quiet = round(m + 12, 1) if m is not None else None
    readout = '%d of %d lots started, %d sold (%d%%)' % (started, lots, sold, round(100 * (pct or 0)))
    readout += '. This county publishes few permits, so started is read from sales.' if so else '; %d started homes unsold and %d lots never started.' % (max(perm - sold, 0), max(lots - started, 0))
    readout += ' Last permit or sale about %s, %s months quiet. Built out if nothing happens by %s.' % (mon(last), quiet, mon(addm(p['entered_stage_on'], 24)))
    rows.append(dict(
        project=p['project'], builder=p['builder'], acres=p['acres'], county=p['county'], state=st,
        address=addr or 'not on record', map=('https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(full)) if full else None,
        stopped=(base + (' *' if so else '')) if base else None, quiet=quiet, lots=lots, started=started, pct=pct,
        not_started='not on record' if so else max(lots - started, 0), unsold='not on record' if so else max(perm - sold, 0),
        hs_company=h.get('hubspot_company') if ok else None, hs_url=h.get('hubspot_url') if ok else None,
        lifecycle=h.get('hubspot_status') if ok else ('Unconfirmed match' if h.get('match_confidence') == 'Low' else 'Not in HubSpot'),
        last_contacted=(h.get('hubspot_last_contacted') or 'not logged') if ok else None,
        metro=p['metro'], last=last, since=p['entered_stage_on'], built_out_by=addm(p['entered_stage_on'], 24),
        sold=sold, permitted='not on record' if so else perm, owner=(h.get('hubspot_owner') or 'No owner') if ok else None,
        match=h.get('match_confidence') or 'No match', match_score=h.get('match_score'), b_stalled=sb[p['builder']],
        b_projects=p['builder_projects_in_list'], entity=p['builder_entity'], style=p['style'], site_code=p['site_code'],
        note=p['note'], sheet_row=p['sheet_row'], readout=readout, sales_only=so))
order = {'Stopped early': 0, 'Stopped midway': 1, 'Last few lots': 2}
rows.sort(key=lambda r: (order.get((r['stopped'] or '').rstrip(' *'), 9), r['sales_only'], r['quiet'] or 999))

wb = Workbook()
hdr_fill = PatternFill('solid', fgColor='1E2320'); hdr_font = Font(bold=True, color='FFFFFF')
band_fill = PatternFill('solid', fgColor='E8EEEA'); band_font = Font(bold=True, color='3C4A43')
thin = Side(style='thin', color='D6DDD8')
link_font = Font(color='2F63C8', underline='single')

# --- Tab 1: Stalled projects
ws = wb.active; ws.title = 'Stalled projects'
cols = [  # (group, header, key, width, fmt, tooltip)
 ('Which project', 'Project', 'project', 30, None, "Project name on Keenan's sheet"),
 ('Which project', 'Builder', 'builder', 26, None, "Builder on Keenan's sheet"),
 ('Which project', 'Acres', 'acres', 8, '0.00', 'Total acres on record'),
 ('Which project', 'County', 'county', 12, None, 'County'),
 ('Which project', 'State', 'state', 7, None, 'From the county code in the site code'),
 ('Which project', 'Address', 'address', 32, None, "Street address on Keenan's sheet"),
 ('Which project', 'Map', 'map', 8, None, 'Opens the address in Google Maps (street + county + state where the sheet gives only a street)'),
 ('Where it stopped', 'Stopped at', 'stopped', 16, None, 'Under 25% of lots sold: Stopped early; 25% to under 75%: Stopped midway; 75% to under 95%: Last few lots. * = sales-only county'),
 ('Where it stopped', 'Months quiet', 'quiet', 9, '0.0', 'Months since the last permit or sale, to 24 Nov 2026'),
 ("What's left", 'Lots', 'lots', 7, '0', 'Lots on the sheet'),
 ("What's left", 'Homes started', 'started', 9, '0', 'The higher of permitted and sold'),
 ("What's left", '% sold', 'pct', 8, '0%', 'Homes sold / lots'),
 ("What's left", 'Lots not started', 'not_started', 10, '0', 'Lots minus homes started; not on record in sales-only counties'),
 ("What's left", 'Unsold homes', 'unsold', 10, '0', 'Started, not sold; not on record in sales-only counties'),
 ('Who we know', 'HubSpot company', 'hs_company', 26, None, 'Matched HubSpot company (High or Medium match only)'),
 ('Who we know', 'HubSpot', 'hs_url', 9, None, 'Open the HubSpot company record'),
 ('Who we know', 'Lifecycle', 'lifecycle', 16, None, 'HubSpot lifecycle stage of the matched company'),
 ('Who we know', 'Last contacted', 'last_contacted', 12, None, 'HubSpot last contacted'),
 ('More detail', 'Metro', 'metro', 11, None, 'Metro area'),
 ('More detail', 'Last permit/sale', 'last', 12, None, "About 12 months before the sheet's stall date"),
 ('More detail', 'Stalled since', 'since', 12, None, 'Date the sheet marks the project Stalled'),
 ('More detail', 'Built out by', 'built_out_by', 12, None, 'The sheet calls it Built out if nothing happens by this date'),
 ('More detail', 'Sold', 'sold', 7, '0', 'Homes sold to a first buyer'),
 ('More detail', 'Permitted', 'permitted', 9, '0', 'Lots with a building permit'),
 ('More detail', 'HubSpot owner', 'owner', 15, None, 'HubSpot company owner (High and Medium matches)'),
 ('More detail', 'Match', 'match', 9, None, 'High 90-100, Medium 82-89, Low 72-81'),
 ('More detail', 'Match score', 'match_score', 8, '0', 'Fuzzy-match score, 0-100'),
 ("More detail", "Builder's stalled", 'b_stalled', 9, '0', 'Stalled projects this builder has on the sheet'),
 ("More detail", "Builder's projects", 'b_projects', 9, '0', 'All projects this builder has on the sheet'),
 ('More detail', 'Builder entity', 'entity', 28, None, 'The company name on the records'),
 ('More detail', 'Style', 'style', 11, None, 'subdivision or infill'),
 ('More detail', 'Site code', 'site_code', 15, None, 'Permanent site ID'),
 ('More detail', 'Note', 'note', 30, None, 'Caveats on the row'),
 ('More detail', 'Sheet row', 'sheet_row', 8, '0', "Row in the Projects & land tab of Keenan's sheet"),
 ('More detail', 'Read-out', 'readout', 70, None, 'The project in one line, from the numbers above'),
]
# band row
start = 1; prev = None
for i, c in enumerate(cols, 1):
    if c[0] != prev:
        if prev is not None:
            ws.merge_cells(start_row=1, start_column=start, end_row=1, end_column=i - 1)
        ws.cell(1, i, c[0]); start = i; prev = c[0]
ws.merge_cells(start_row=1, start_column=start, end_row=1, end_column=len(cols))
for i in range(1, len(cols) + 1):
    x = ws.cell(1, i); x.fill = band_fill; x.font = band_font; x.alignment = Alignment(horizontal='left')
for i, c in enumerate(cols, 1):
    x = ws.cell(2, i, c[1]); x.fill = hdr_fill; x.font = hdr_font; x.alignment = Alignment(wrap_text=True, vertical='center')
    x.comment = Comment(c[5], 'Claude')
    ws.column_dimensions[L(i)].width = c[3]
ws.cell(2, 1).comment = Comment("Source: Keenan's sheet \"builders and projects for Ellington\", Projects & land tab (Stalled rows, 10-75 lots), as of 24 Nov 2026; HubSpot fuzzy name match read 24 Nov 2026. 199 rows. Exported by Claude 2026-12-02 from the Stalled Projects page.", 'Claude')
for r, row in enumerate(rows, 3):
    for i, c in enumerate(cols, 1):
        v = row[c[2]]
        x = ws.cell(r, i)
        if c[2] in ('map', 'hs_url'):
            if v:
                x.value = '=HYPERLINK("%s","%s")' % (v, 'Map' if c[2] == 'map' else 'Open'); x.font = link_font
            continue
        x.value = v
        if c[4] and isinstance(v, (int, float)): x.number_format = c[4]
        if c[2] in ('project',): x.font = Font(bold=True)
n = len(rows) + 2
ws.freeze_panes = 'C3'
ws.auto_filter.ref = 'A2:%s%d' % (L(len(cols)), n)
ws.row_dimensions[2].height = 32
si = [c[2] for c in cols].index('stopped') + 1
col = L(si)
for txt, color in (('Stopped early', 'F8D7C8'), ('Stopped midway', 'FBEBC2'), ('Last few lots', 'D5EEDF')):
    ws.conditional_formatting.add('%s3:%s%d' % (col, col, n), FormulaRule(formula=['LEFT($%s3,%d)="%s"' % (col, len(txt), txt)], fill=PatternFill('solid', fgColor=color)))
pc = L([c[2] for c in cols].index('pct') + 1)
ws.conditional_formatting.add('%s3:%s%d' % (pc, pc, n), DataBarRule(start_type='num', start_value=0, end_type='num', end_value=1, color='82D0AA'))
first_more = [c[0] for c in cols].index('More detail') + 1
ws.column_dimensions.group(L(first_more), L(len(cols)), hidden=False, outline_level=1)

# --- Tab 2: Builders
wb2 = wb.create_sheet('Builders')
bcols = ['Builder', 'Stalled projects', 'Stopped early', 'Stopped midway', 'Last few lots', 'Lots on stalled projects', 'Lots not started (permit data)', 'Unsold homes (permit data)', 'Sales-only projects', 'All projects on the sheet', 'Metros', 'HubSpot company', 'HubSpot', 'Lifecycle', 'HubSpot owner', 'Last contacted']
for i, h in enumerate(bcols, 1):
    x = wb2.cell(1, i, h); x.fill = hdr_fill; x.font = hdr_font; x.alignment = Alignment(wrap_text=True, vertical='center')
wb2.cell(1, 1).comment = Comment("One row per builder with a stalled project. The counts are formulas over the 'Stalled projects' tab, so they follow any edit there.", 'Claude')
S = "'Stalled projects'!"
bc = {c[2]: L(i) for i, c in enumerate(cols, 1)}
rng = lambda k: S + '$%s$3:$%s$%d' % (bc[k], bc[k], n)
blist = sorted({r['builder'] for r in rows}, key=lambda b: (-sb[b], b))
for r, b in enumerate(blist, 2):
    one = next(x for x in rows if x['builder'] == b)
    A = '$A%d' % r
    vals = [b,
      '=COUNTIF(%s,%s)' % (rng('builder'), A),
      '=COUNTIFS(%s,%s,%s,"Stopped early*")' % (rng('builder'), A, rng('stopped')),
      '=COUNTIFS(%s,%s,%s,"Stopped midway*")' % (rng('builder'), A, rng('stopped')),
      '=COUNTIFS(%s,%s,%s,"Last few lots*")' % (rng('builder'), A, rng('stopped')),
      '=SUMIF(%s,%s,%s)' % (rng('builder'), A, rng('lots')),
      '=SUMIF(%s,%s,%s)' % (rng('builder'), A, rng('not_started')),
      '=SUMIF(%s,%s,%s)' % (rng('builder'), A, rng('unsold')),
      '=COUNTIFS(%s,%s,%s,"*~*")' % (rng('builder'), A, rng('stopped')),
      one['b_projects'],
      ', '.join(sorted({x['metro'] for x in rows if x['builder'] == b})),
      one['hs_company'], None, one['lifecycle'], one['owner'], one['last_contacted']]
    for i, v in enumerate(vals, 1):
        x = wb2.cell(r, i, v)
    if one['hs_url']:
        x = wb2.cell(r, 13, '=HYPERLINK("%s","Open")' % one['hs_url']); x.font = link_font
for i, w in enumerate([28, 9, 9, 9, 9, 10, 12, 11, 9, 10, 22, 26, 9, 16, 15, 12], 1):
    wb2.column_dimensions[L(i)].width = w
wb2.freeze_panes = 'B2'; wb2.auto_filter.ref = 'A1:P%d' % (len(blist) + 1); wb2.row_dimensions[1].height = 44

# --- Tab 3: Their other projects
wb3 = wb.create_sheet('All their projects')
bset = set(blist)
pcols = [('Builder', 'builder', 26), ('Project', 'project', 30), ('Stage', 'stage', 12), ('Stage started', 'entered_stage_on', 12), ('Months in stage', 'months_in_stage', 9), ('Lots', 'lots', 7), ('Permitted', 'homes_permitted', 9), ('Sold', 'homes_sold', 7), ('Acres', 'acres', 8), ('Type', 'type', 22), ('Metro', 'metro', 11), ('County', 'county', 12), ('Address', 'address', 32), ('Site code', 'site_code', 15), ('Note', 'note', 30), ('Sheet row', 'sheet_row', 8)]
for i, (h, k, w) in enumerate(pcols, 1):
    x = wb3.cell(1, i, h); x.fill = hdr_fill; x.font = hdr_font; wb3.column_dimensions[L(i)].width = w
wb3.cell(1, 1).comment = Comment("Source: Keenan's sheet, Projects & land tab, as of 24 Nov 2026: every project and land parcel of the builders on the Builders tab, any stage.", 'Claude')
SO = ['Stalled', 'Building', 'Lots ready', 'Land', 'Sold out', 'Built out']
allp = sorted([p for p in P if p['builder'] in bset], key=lambda p: (p['builder'], SO.index(SHORT.get(p['stage'], p['stage'])) if SHORT.get(p['stage']) in SO else 9, p['project'] or ''))
for r, p in enumerate(allp, 2):
    for i, (h, k, w) in enumerate(pcols, 1):
        v = SHORT.get(p[k], p[k]) if k == 'stage' else p[k]
        wb3.cell(r, i, v)
wb3.freeze_panes = 'C2'; wb3.auto_filter.ref = 'A1:%s%d' % (L(len(pcols)), len(allp) + 1)

# --- Tab 4: Read me
rm = wb.create_sheet('Read me')
lines = [
 ('Stalled Projects', ''),
 ('What this is', "Every project Keenan's sheet marks Stalled (199 projects, 137 builders), exported from the Stalled Projects page on 2026-12-02."),
 ('How to use it', "Tab 'Stalled projects' is the top panel: filter and sort with the header row. Columns are grouped as a story: Which project, Where it stopped, What's left, Who we know; 'More detail' can be collapsed with the [-] above the columns. Hover a header for its definition. Tab 'Builders' is the builder behind each project (counts are formulas over the first tab). Tab 'All their projects' lists every project those builders have, any stage."),
 ('Stalled', 'Permits or sales exist, but none in the last 12 to 36 months, and under 95% of lots are sold. The sheet dates the stall 12 months after the last permit or sale; after 36 quiet months it calls the project Built out. The records do not say why a project stalled.'),
 ('Stopped at', 'Under 25% of lots sold: Stopped early. 25% to under 75%: Stopped midway. 75% to under 95%: Last few lots.'),
 ('* sales-only county', 'The county publishes few permits, so homes started is read from sales, and lots not started and unsold homes are not on record.'),
 ('State', 'From the county code in the site code (13 GA, 37 NC, 45 SC, 48 TX).'),
 ('HubSpot', 'Company, lifecycle, owner and last contacted come from a fuzzy name match read 24 Nov 2026, shown only for High (90+) and Medium (82-89) matches.'),
 ('Limits', "Keenan's Projects tab lists 10-75 lot projects only. Nothing here is estimated. This is a copy: it does not update when Keenan's sheet or HubSpot changes."),
 ('Not decided', 'Whether a stalled project is a reason to call is not yet decided (Ryan).'),
]
for r, (a, b) in enumerate(lines, 1):
    rm.cell(r, 1, a).font = Font(bold=True, size=14 if r == 1 else 11); rm.cell(r, 2, b).alignment = Alignment(wrap_text=True, vertical='top')
rm.column_dimensions['A'].width = 20; rm.column_dimensions['B'].width = 110

# --- Tab 5: Data Sources (last)
ds = wb.create_sheet('Data Sources')
dh = ['Written to', 'Source', 'Object', 'Obtained via', 'Query or request', 'Parameters', 'Run at', 'Requested by', 'Row count', 'Changes after retrieval', 'Notes']
for i, h in enumerate(dh, 1):
    x = ds.cell(1, i, h); x.fill = hdr_fill; x.font = hdr_font
drows = [
 ["'Stalled projects'!A2:%s%d" % (L(len(cols)), n), "Keenan's sheet (Google Sheet 1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o)", 'Projects & land tab', 'Snapshot file attached to the Builder Stage Radar page', 'Rows with stage = Stalled', '', '2026-11-24 (snapshot date)', 'Ryan Stroker', len(rows), 'Added State, Map, Stopped at, Months quiet, Homes started, Lots not started, Unsold homes, Built out by, Read-out (all worked out from the row); joined the HubSpot match by builder; sorted by Stopped at, then months quiet', ''],
 ["'Stalled projects' HubSpot columns", 'HubSpot (fuzzy name match)', 'COMPANY', 'Match file attached to the Builder Stage Radar page', 'Best-matching company per builder', '', '2026-11-24', 'Ryan Stroker', len(H), 'Shown only for High and Medium matches', ''],
 ["'All their projects'!A1:%s%d" % (L(len(pcols)), len(allp) + 1), "Keenan's sheet", 'Projects & land tab', 'Same snapshot', 'All rows of builders with a stalled project', '', '2026-11-24 (snapshot date)', 'Ryan Stroker', len(allp), 'Stage shortened to Land / Lots ready / Building / Stalled / Sold out / Built out', ''],
]
for r, d in enumerate(drows, 2):
    for i, v in enumerate(d, 1): ds.cell(r, i, v)
for i, w in enumerate([28, 30, 18, 30, 30, 10, 20, 14, 9, 50, 10], 1): ds.column_dimensions[L(i)].width = w
wb.save(sys.argv[1])
print(len(rows), len(blist), len(allp))
