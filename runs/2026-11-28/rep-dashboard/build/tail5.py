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
