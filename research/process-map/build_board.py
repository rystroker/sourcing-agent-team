"""Rebuilds the body of SystemMapOneDoor.dc.html (System map v3). Keeps the file's head, header bubble (the headline is
hand-typed on the canvas) and tail; regenerates the four panels. Counts: runs/2026-12-17 (gates.json, pool.json,
signal-explorer.csv) and data/events/funnel.csv. python3 -I research/process-map/build_board.py [preview.html]"""
import sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SystemMapOneDoor.dc.html")
s = open(P, encoding="utf-8").read()
K = '<div style="position: absolute; left: 84px; top: 202px;'
head = s[:s.index('<div style="position: absolute; left: 64px; top: 184px;')]
hb = s[s.index('<!-- header bubble -->'):s.index(K)]
tail = s[s.index('</div>\n</x-dc>'):]
SH = 'box-shadow: 0 1px 3px rgba(17,19,23,0.06), 0 1px 2px rgba(17,19,23,0.04)'
TOP, H, TY = 184, 826, 898
o = []
def panel(x, w, dark=False):
    bg, bd, dv = ('#002952', '#002952', '#335A80') if dark else ('#FFFFFF', '#D1D5DB', '#E5E7EB')
    o.append(f'<div style="position: absolute; left: {x}px; top: {TOP}px; width: {w}px; height: {H}px; box-sizing: border-box; background: {bg}; border: 1px solid {bd}; border-radius: 12px; {SH}"></div>')
    o.append(f'<div style="position: absolute; left: {x+20}px; top: 240px; width: {w-40}px; height: 1px; background: {dv}"></div>')
def title(x, n, t, fs=16, lh=22):
    return f'<div style="position: absolute; left: {x+20}px; top: 202px; display: flex; align-items: center; gap: 12px"><div style="flex-shrink: 0; width: 32px; height: 32px; border-radius: 50%; background: #002952; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 900">{n}</div><span style="font-size: {fs}px; line-height: {lh}px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; color: #002952">{t}</span></div>'
def vision(x, w, t, c='#111317', fs=17):
    return f'<div style="position: absolute; left: {x+20}px; top: 254px; width: {w-40}px; font-size: {fs}px; line-height: 24px; font-weight: 700; color: {c}">{t}</div>'
def today(x, w, t, dark=False, hd='Today · 2026-12-17'):
    bg, c1, c2 = ('#0A3A6B', '#80C0FF', '#FFFFFF') if dark else ('#F3F4F6', '#4B5563', '#374151')
    return f'<div style="position: absolute; left: {x+20}px; top: {TY}px; width: {w-40}px; height: 96px; box-sizing: border-box; background: {bg}; border-radius: 8px; padding: 10px 14px; display: flex; flex-direction: column; justify-content: center; gap: 4px"><div style="font-size: 11px; line-height: 14px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; color: {c1}">{hd}</div><div style="font-size: 13px; line-height: 18px; font-weight: 400; color: {c2}">{t}</div></div>'
def caps(x, y, t, c='#4B5563'):
    return f'<div style="position: absolute; left: {x}px; top: {y}px; font-size: 12px; line-height: 16px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: {c}">{t}</div>'
def arrow(x, y, i, label, w=40):
    return f'<svg role="img" aria-label="{label}" width="{w}" height="8" viewBox="0 0 {w} 8" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: 8px; overflow: visible; fill: none; stroke: #0073E6; stroke-width: 4; stroke-linecap: round"><defs><marker id="v-arrow-{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="#0073E6" stroke="none"></path></marker></defs><path d="M 2 4 L {w-10} 4" marker-end="url(#v-arrow-{i})"></path></svg>'
X1, W1 = 64, 380; X2, W2 = 484, 620; XL, WL = 1128, 280; X3, W3 = 1456, 400
panel(X1, W1); panel(X2, W2); panel(XL, WL, True); panel(X3, W3)
o.append(title(X1, 1, 'Builder Signal<br>Master Data Table', 14, 18)); o.append(title(X2, 2, 'The gate engine')); o.append(title(X3, 3, 'Allocation Pool'))
o.append(f'<div style="position: absolute; left: {XL+20}px; top: 202px; display: flex; align-items: center; gap: 10px"><div style="flex-shrink: 0; width: 32px; height: 32px; border-radius: 50%; background: #80C0FF; display: flex; align-items: center; justify-content: center"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#002952" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4h12a2 2 0 0 1 2 2v14H7a2 2 0 0 1-2-2z"></path><path d="M9 9h6"></path><path d="M9 13h6"></path></svg></div><span style="font-size: 14px; line-height: 22px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; white-space: nowrap; color: #80C0FF">The Project Ledger</span></div>')
o.append(vision(X1, W1, 'Keenan drops one list. Every project, with all its data, lands here once.'))
o.append(vision(X2, W2, 'Seven free checks, in the same order, for every project. Through all seven, the lead is qualified.'))
o.append(vision(XL, WL, 'Every lead’s history, from raw to qualified.', '#FFFFFF', 16))
o.append(vision(X3, W3, 'Qualified leads wait here. The Sales Manager stages when they flow to the reps.'))
# ---- 1 master data table
x = X1 + 20; w = W1 - 40
o.append(f'<div style="position: absolute; left: {x}px; top: 322px; width: {w}px; height: 64px; box-sizing: border-box; background: #FFFFFF; border: 2px solid #0073E6; border-radius: 8px; padding: 8px 14px; display: flex; align-items: center; gap: 14px"><svg aria-hidden="true" width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#0073E6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0"><path d="M12 3v12"></path><path d="M7 10l5 5 5-5"></path><path d="M4 20h16"></path></svg><span style="font-size: 13px; line-height: 18px; font-weight: 300; color: #374151"><b style="font-size: 17px; line-height: 22px; font-weight: 700; color: #111317">Keenan’s one list</b><br>every project · all its data · one drop</span></div>')
o.append(f'<svg aria-hidden="true" width="8" height="30" viewBox="0 0 8 30" style="position: absolute; left: {x+w//2-4}px; top: 388px; width: 8px; height: 30px; overflow: visible; fill: none; stroke: #0073E6; stroke-width: 3; stroke-linecap: round"><defs><marker id="v-arrow-d" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="#0073E6" stroke="none"></path></marker></defs><path d="M 4 2 L 4 22" marker-end="url(#v-arrow-d)"></path></svg>')
cols = [('Builder', 66), ('Project', 70), ('Stage', 46), ('Lots', 30), ('Rep status', 62)]
hdr = ''.join(f'<span style="width: {cw}px; flex-shrink: 0; white-space: nowrap; font-size: 10px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; color: #002952">{c}</span>' for c, cw in cols)
def trow(ws, cc):
    return '<div style="height: 26px; display: flex; align-items: center; gap: 8px; border-top: 1px solid #E5E7EB; padding: 0 12px">' + ''.join(f'<span style="width: {cw}px; flex-shrink: 0"><span style="display: block; width: {f}px; height: 7px; border-radius: 4px; background: {c}"></span></span>' for (n, cw), f, c in zip(cols, ws, cc)) + '</div>'
G = '#9CA3AF'; B = '#B3D8FF'
rows = trow([56, 62, 34, 18, 50], [G, B, B, B, '#002952']) + trow([62, 54, 40, 22, 44], [G, B, B, B, '#0073E6']) + trow([48, 66, 30, 14, 48], [G, B, B, B, '#80C0FF']) + trow([58, 58, 38, 20, 36], [G, B, B, B, '#D1D5DB'])
o.append(f'<div role="img" aria-label="The master table: one row per project, with builder, project, stage, lots and rep status" style="position: absolute; left: {x}px; top: 424px; width: {w}px; box-sizing: border-box; background: #F5FAFF; border: 1px solid #D1D5DB; border-radius: 8px; overflow: hidden"><div style="height: 30px; display: flex; align-items: center; gap: 8px; padding: 0 12px; background: #E5F2FF">{hdr}</div>{rows}</div>')
o.append(f'<div style="position: absolute; left: {x}px; top: 568px; width: {w}px; font-size: 13px; line-height: 18px; font-weight: 400; color: #374151">One row per project. The one source of truth for builder permit market data.</div>')
o.append(f'<div style="position: absolute; left: {x}px; top: 620px; display: flex; align-items: baseline; gap: 10px"><span style="font-size: 44px; line-height: 48px; font-weight: 800; color: #002952">894</span><span style="font-size: 15px; font-weight: 700; color: #111317">projects in the table</span></div>')
o.append(caps(x, 688, 'Rep status'))
bar = ''.join(f'<div style="flex: {n} 0 0; background: {c}"></div>' for n, c in [(123, '#002952'), (219, '#0073E6'), (230, '#80C0FF'), (322, '#E5E7EB')])
o.append(f'<div role="img" aria-label="Rep status of 894 projects: 123 in a Rough now, 219 allocated, 230 touched, 322 never with a rep" style="position: absolute; left: {x}px; top: 710px; width: {w}px; height: 20px; display: flex; gap: 2px; border-radius: 3px; overflow: hidden">{bar}</div>')
def leg(c, name, note, n, border=''):
    return f'<div style="height: 28px; display: flex; align-items: center; gap: 10px"><div style="width: 12px; height: 12px; box-sizing: border-box; border-radius: 2px; background: {c}{border}"></div><span style="width: 118px; font-size: 14px; font-weight: 700; color: #111317">{name}</span><span style="flex: 1; font-size: 13px; font-weight: 300; color: #374151">{note}</span><span style="font-size: 15px; font-weight: 800; color: #002952">{n}</span></div>'
o.append(f'<div style="position: absolute; left: {x}px; top: 744px; width: {w}px; display: flex; flex-direction: column; gap: 4px">' + leg('#002952', 'In a Rough now', 'slot today', 123) + leg('#0073E6', 'Allocated', 'past slot or rep-owned', 219) + leg('#80C0FF', 'Touched', 'logged outreach', 230) + leg('#E5E7EB', '—', 'never with a rep', 322, '; border: 1px solid #9CA3AF') + '</div>')
o.append(today(X1, W1, '3 interim uploads feed the table. They retire when Keenan’s one list lands. 628 of 894 projects are on the ledger.'))
o.append(arrow(X1 + W1, 580, 1, 'Every project in the table goes through the gate engine'))
# ---- 2 gate engine: seven gates, then qualified
R0, RH = 334, 58
QY = R0 + 7 * RH + 10          # the Qualified lead banner
x = X2 + 20; w = W2 - 40
o.append(f'<div style="position: absolute; left: {x+w-176}px; top: 312px; width: 176px; display: flex; gap: 8px; white-space: nowrap; font-size: 10px; line-height: 14px; font-weight: 800; letter-spacing: 0.04em; text-transform: uppercase"><span style="width: 84px; text-align: center; color: #4B5563">held today</span><span style="width: 84px; text-align: center; color: #002952">on ledger</span></div>')
pill = '<span style="flex-shrink: 0; width: 84px; text-align: center; white-space: nowrap; font-size: 13px; line-height: 24px; font-weight: 700; color: {c}; background: {b}; border-radius: 12px">{t}</span>'
gates = [(1, 'Builder Named', 'a company or person is named on the filing', '63 held', '3'),
         (2, 'Call Window', 'a recent plat or plan, inside the call window', '537 held', '70'),
         (3, 'Homebuilder', 'builds homes; land developers pass, labeled', '148 held', '144'),
         (4, '5+ Lots', 'five or more lots on a plat or filed plan', '31 held', '27'),
         (5, 'No Loan Yet', 'construction loans cover under 75% of lots', '0 held', '235 checks'),
         (6, 'Own Project', 'the project is this builder’s own', '0 held', None),
         (7, 'Contact on File', 'HubSpot first, then the table', '0 held', None)]
g = f'<div style="position: absolute; left: {x}px; top: {R0}px; width: {w}px; display: flex; flex-direction: column">'
for n, name, note, held, l in gates:
    z = held[0] == '0'
    g += f'<div style="height: {RH}px; box-sizing: border-box; display: flex; align-items: center; gap: 10px; border-bottom: 1px solid #F3F4F6; padding: 0 0 0 4px"><div style="flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; background: #002952; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 800">{n}</div><span style="flex: 1; min-width: 0"><span style="display: block; white-space: nowrap; font-size: 16px; line-height: 21px; font-weight: 700; color: #111317">{name}</span><span style="display: block; white-space: nowrap; overflow: hidden; font-size: 12px; line-height: 16px; font-weight: 400; color: #374151">{note}</span></span>'
    g += pill.format(c='#4B5563' if z else '#002952', b='#F3F4F6' if z else '#E5F2FF', t=held)
    g += (pill.format(c='#80C0FF', b='#002952', t=l) if l else pill.format(c='#4B5563', b='#FFFFFF; border: 1px dashed #9CA3AF; box-sizing: border-box; line-height: 22px', t='not yet')) + '</div>'
o.append(g + '</div>')
o.append(f'<div style="position: absolute; left: {x}px; top: {QY}px; width: {w}px; height: 56px; box-sizing: border-box; background: #E5F2FF; border: 2px solid #0073E6; border-radius: 10px; padding: 0 0 0 14px; display: flex; align-items: center; gap: 10px"><svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#0073E6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0"><path d="M4 12.5 L9.5 18 L20 6.5"></path></svg><span style="flex: 1; min-width: 0"><span style="display: block; font-size: 16px; line-height: 21px; font-weight: 800; color: #002952">Qualified lead</span><span style="display: block; font-size: 12px; line-height: 16px; font-weight: 400; color: #374151">through all seven gates · no approval gate</span></span>' + pill.format(c='#FFFFFF', b='#0073E6', t='29 today') + pill.format(c='#80C0FF', b='#002952', t='9 on ledger') + '</div>')
o.append(caps(x, QY + 68, 'On qualifying, automatic'))
qc = ''.join(f'<span style="box-sizing: border-box; flex: 1; height: 34px; background: #F5FAFF; border: 1px solid #D1D5DB; border-radius: 6px; display: flex; align-items: center; justify-content: center; gap: 6px; font-size: 13px; font-weight: 700; color: #111317">{t}<span style="font-weight: 300; color: #374151">{n}</span></span>' for t, n in [('Contact Lookup', 'paid · up to 25 a day'), ('HubSpot Record', 'company, contact, Lead')])
o.append(f'<div style="position: absolute; left: {x}px; top: {QY + 90}px; width: {w}px; display: flex; gap: 8px">{qc}</div>')
o.append(today(X2, W2, '808 rows checked: 779 held at a gate, 29 qualified. The ledger holds 253 of those 808 results. Own Project and Contact on File are not measured yet.'))
# ---- the ledger, row-aligned with the gates
x = XL + 20; w = WL - 40; SP = x + 7
o.append(f'<div aria-hidden="true" style="position: absolute; left: {SP-1}px; top: 322px; width: 2px; height: {QY+28-322}px; background: #335A80"></div>')
def lrow(y, h, label, kind):
    if kind == 'cap':
        dot = '<span style="flex-shrink: 0; width: 16px; height: 16px; box-sizing: border-box; border-radius: 50%; background: #80C0FF; border: 3px solid #002952; outline: 2px solid #80C0FF"></span>'
        lab = f'<span style="flex: 1; white-space: nowrap; font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: #80C0FF">{label}</span>'
    elif kind == 'none':
        dot = '<span style="flex-shrink: 0; width: 16px; display: flex; justify-content: center"><span style="width: 8px; height: 8px; box-sizing: border-box; border-radius: 50%; background: #002952; border: 2px solid #6B8CAE"></span></span>'
        lab = f'<span style="flex: 1; white-space: nowrap; font-size: 15px; font-weight: 400; color: #D6E4F2">{label} · <i>not yet</i></span>'
    else:
        dot = '<span style="flex-shrink: 0; width: 16px; display: flex; justify-content: center"><span style="width: 10px; height: 10px; border-radius: 50%; background: #80C0FF"></span></span>'
        lab = f'<span style="flex: 1; white-space: nowrap; font-size: 15px; font-weight: 600; color: #FFFFFF">{label}</span>'
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; display: flex; align-items: center; gap: 12px">{dot}{lab}</div>'
def link(y):
    return f'<div aria-hidden="true" style="position: absolute; left: {X2+W2+2}px; top: {y-1}px; width: {XL-X2-W2-4}px; height: 0; border-top: 2px dotted #80C0FF"></div>'
o.append(lrow(306, 24, 'Raw lead · ingested', 'cap'))
for i, (n, name, note, held, l) in enumerate(gates):
    y = R0 + i * RH
    o.append(lrow(y, RH, name, 'ev' if l else 'none')); o.append(link(y + RH // 2))
o.append(lrow(QY, 56, 'Qualified lead', 'cap')); o.append(link(QY + 28))
o.append(f'<div style="position: absolute; left: {x}px; top: {QY+66}px; width: {w}px; font-size: 12px; line-height: 17px; font-weight: 400; color: #D6E4F2">Solid dot: the ledger measures that gate. Hollow dot: not yet.</div>')
o.append(today(XL, WL, 'One entry per gate, in gate order. As a gate is tuned, the ledger measures it.', True, 'Measures every gate'))
o.append(arrow(XL + WL, 580, 2, 'Qualified leads go to the Allocation Pool', 48))
# ---- 3 allocation pool: staging, not a gate
x = X3 + 20; w = W3 - 40
o.append(caps(x, 346, 'Today’s pool · 894 projects'))
pb = ''.join(f'<div style="flex: {n} 0 0; background: {c}"></div>' for n, c in [(663, '#9CA3AF'), (204, '#002952'), (18, '#80C0FF'), (9, '#0073E6')])
o.append(f'<div role="img" aria-label="Pool of 894 projects: 663 held at a gate, 204 already with a rep, 18 not yet scored, 9 qualified and waiting for release, 0 released" style="position: absolute; left: {x}px; top: 370px; width: {w}px; height: 20px; display: flex; gap: 2px; border-radius: 3px; overflow: hidden">{pb}</div>')
def prow(c, t, n, sub='', hl=False):
    col = '#0059B2' if hl else '#111317'; nc = '#0059B2' if hl else '#002952'
    return f'<div style="height: 44px; display: flex; align-items: center; gap: 10px; border-bottom: 1px solid #F3F4F6"><div style="flex-shrink: 0; width: 12px; height: 12px; box-sizing: border-box; border-radius: 2px; background: {c}"></div><span style="flex: 1; font-size: 15px; line-height: 17px; font-weight: {800 if hl else 700}; color: {col}">{t}<span style="display: block; font-size: 12px; line-height: 15px; font-weight: 300; color: #374151">{sub}</span></span><span style="font-size: 17px; font-weight: 800; color: {nc}">{n}</span></div>'
o.append(f'<div style="position: absolute; left: {x}px; top: 400px; width: {w}px; display: flex; flex-direction: column">' + prow('#9CA3AF', 'Held at a gate', 663, 'not with a rep') + prow('#002952', 'Already with a rep', 204, 'not offered again') + prow('#80C0FF', 'Not yet scored', 18) + prow('#0073E6', 'Qualified, waiting for release', 9, 'not with a rep') + prow('#FFFFFF; border: 2px solid #0059B2', 'Released today', 0, '', True) + '</div>')
o.append(f'<div style="position: absolute; left: {x}px; top: 636px; width: {w}px; height: 76px; box-sizing: border-box; background: #002952; border-radius: 10px; padding: 0 14px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; text-align: center"><span style="font-size: 16px; line-height: 21px; font-weight: 800; color: #80C0FF">Sales Manager stages the release</span><span style="font-size: 12px; line-height: 16px; font-weight: 400; color: #FFFFFF">a timing tool, not a gate: when qualified leads flow to the reps</span></div>')
o.append(caps(x, 724, 'On release'))
chips = ''.join(f'<span style="box-sizing: border-box; width: {(w-8)//2}px; height: 30px; background: #F5FAFF; border: 1px solid #D1D5DB; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; color: #111317">{t}</span>' for t in ['Rep Assigned', 'Loop Enrolled'])
o.append(f'<div style="position: absolute; left: {x}px; top: 746px; width: {w}px; display: flex; flex-wrap: wrap; gap: 8px">{chips}</div>')
o.append(f'<div style="position: absolute; left: {x}px; top: 800px; width: {w}px; height: 60px; box-sizing: border-box; background: #F5FAFF; border: 1px solid #80C0FF; border-radius: 10px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px"><span style="font-size: 15px; line-height: 20px; font-weight: 800; color: #002952">Loads into the rep’s Rough</span><span style="font-size: 12px; line-height: 16px; font-weight: 400; color: #374151">25 slots per rep · not on this board</span></div>')
o.append(today(X3, W3, '0 released. 9 qualified leads wait for release. A project already with a rep counts there first.'))
o.append('<div style="position: absolute; left: 64px; top: 1030px; width: 1792px; font-size: 11px; line-height: 16px; font-weight: 400; color: #4B5563">Every weekday: the 6:02 AM ET run · Data refresh every 2 hours, 7:37 AM–5:37 PM ET · counts: runs/2026-12-17 and the funnel log · decisions: D-035, D-047, D-048, D-052 to D-055 · Avenue One · confidential and proprietary</div>')
out = head + '\n'.join(o[:8]) + '\n\n' + hb + '\n'.join(o[8:]) + '\n\n' + tail
assert 'Ryan' not in out
open(P, 'w', encoding='utf-8').write(out)
if len(sys.argv) > 1:
    t = out.replace('<x-dc>', '<div>').replace('</x-dc>', '</div>').replace('<helmet>', '').replace('</helmet>', '').replace('<script src="./support.js"></script>', '')
    open(sys.argv[1], 'w', encoding='utf-8').write(t)
