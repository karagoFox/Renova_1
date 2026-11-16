# -*- coding: utf-8 -*-
import json

plan = json.load(open('Scripts/net_plan_v3.json', encoding='utf-8'))
b = {a['label']: a for a in json.load(open('Scripts/net_v3_bounds_parsed.json', encoding='utf-8'))['actors']}
plan_items = {p['label']: p for p in plan['pipes'] + plan['verticals']}
bad = []
for lab, p in plan_items.items():
    a = b.get(lab)
    if not a:
        bad.append((lab, 'MISSING'))
        continue
    rot = p['rot']
    if rot[0] == 90:
        ax = 'z'
    elif rot[1] == 90:
        ax = 'y'
    else:
        ax = 'x'
    lo, hi = a['min'][ax], a['max'][ax]
    exp = p.get('span')
    if exp:
        mid = (lo + hi) / 2
        emid = sum(exp) / 2
        if abs(mid - emid) > 30 or (hi - lo) < (exp[1] - exp[0]) - 40:
            bad.append((lab, round(lo, 1), round(hi, 1), exp))
    else:
        L = p['scale'][0] * 1407.3
        if (hi - lo) < L * 0.85:
            bad.append((lab, round(hi - lo, 1), round(L, 1)))
print('checked:', len(plan_items), 'problems:', bad[:20])
fplan = {f['label']: f for f in plan['fittings']}
print('fittings missing:', [l for l in fplan if l not in b])
c = b['АМ_Сеть_Крест_M4xM1']
print('cross bbox min:', {k: round(v, 1) for k, v in c['min'].items()})
print('cross bbox max:', {k: round(v, 1) for k, v in c['max'].items()})
