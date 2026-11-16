# -*- coding: utf-8 -*-
"""Проверка стыков: торец каждой трубы должен попадать внутрь bbox фитинга."""
import json

plan = json.load(open('Scripts/net_plan_v3.json', encoding='utf-8'))
b = {a['label']: a for a in json.load(open('Scripts/net_v3_bounds_parsed.json', encoding='utf-8'))['actors']}
bad = []
n = 0
for p in plan['pipes']:  # только горизонтальные/вертикальные трубы с joints
    rot = p['rot']
    ax = 'z' if rot[0] == 90 else ('y' if rot[1] == 90 else 'x')
    a = b[p['label']]
    for side, j in (('min', p['joints'][0]), ('max', p['joints'][1])):
        if j[0] not in ('skvoz', 'tangent'):
            continue
        n += 1
        fit = b[j[1]]
        end = a[side][ax]
        if not (fit['min'][ax] - 0.5 <= end <= fit['max'][ax] + 0.5):
            bad.append((p['label'], side, j[1], round(end, 1),
                        round(fit['min'][ax], 1), round(fit['max'][ax], 1)))
print('joints checked:', n, 'bad:', bad)
