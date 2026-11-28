"""Compare shadow Call Lists (baseline rules vs live / low / high stage scores). python3 -I, stdlib."""
import csv, sys, os
base = sys.argv[1]
def load(v):
    p = os.path.join(base, v, 'call-list.csv'); L = list(csv.DictReader(open(p)))
    return {r['key']: r for r in L}, L
cur, curL = load('baseline'); pro, proL = load("live"); lo, _ = load('low'); hi, _ = load('high')
def rk(r): return r['rank'] if r['section'] == 'ranked' else r['section']
print('## Shadow Call List: v.2 scores (baseline) vs live v.7 scores (the v1 proposal, applied) and the v2 low/high bands (Houston + Charlotte, cap 40, same decisions as runs/2026-11-27)\n')
print('Sections: ranked (with rank) / next up / needs a person / clean-up / unverified / stale / dropped. Rows listed where the section or rank changes, or the stage key is a plan sub-stage or plat_started.\n')
print('| builder | stage key | days | baseline | live | low band | high band | p_fin cur -> prop | score cur -> prop | why (live row) |')
print('|---|---|---|---|---|---|---|---|---|---|')
keys = list(dict.fromkeys(list(cur) + list(pro)))
moved = 0
for k in keys:
    c, p = cur.get(k), pro.get(k)
    if not c or not p: continue
    sk = p['stage key'] or c['stage key']
    ch = rk(c) != rk(p)
    if ch or sk in ('plan_review', 'plan_sitework', 'plan_bonding', 'plat_started'):
        moved += ch
        print(f"| {p['builder'][:28]} | {sk} | {p['days since filed']} | {rk(c)} | {rk(p)} | {rk(lo[k]) if k in lo else '-'} | {rk(hi[k]) if k in hi else '-'} | {c['p_financed']} -> {p['p_financed']} | {c['priority_score']} -> {p['priority_score']} | {p['why it ranks here'][:110].replace('|','/')} |")
print(f'\nRows whose section or rank changed: {moved} of {len(keys)}.\n')
print('### Top 20, side by side\n')
print('| # | baseline | live |')
print('|---|---|---|')
cr = [r for r in curL if r['section'] == 'ranked'][:20]; pr = [r for r in proL if r['section'] == 'ranked'][:20]
for i in range(max(len(cr), len(pr))):
    a = f"{cr[i]['builder'][:26]} ({cr[i]['stage key']}, {cr[i]['days since filed']} d)" if i < len(cr) else ''
    b = f"{pr[i]['builder'][:26]} ({pr[i]['stage key']}, {pr[i]['days since filed']} d)" if i < len(pr) else ''
    print(f'| {i+1} | {a} | {b} |')
print('\n### Dropped by judgment under live but not baseline\n')
for k in keys:
    c, p = cur.get(k), pro.get(k)
    if c and p and p['section'].startswith('dropped') and not c['section'].startswith('dropped'):
        print(f"- {p['builder']} ({p['stage key']}, {p['days since filed']} d): p_financed {c['p_financed']} -> {p['p_financed']}; basis: {p['p_financed_basis'][:140]}")
