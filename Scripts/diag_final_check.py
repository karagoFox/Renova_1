# -*- coding: utf-8 -*-
"""Финальная сверка: живые границы трубных стен × живые препятствия."""
import json, re

pipes = [p for p in json.load(open('Scripts/diag_pipes_live_bounds.json', encoding='utf-8'))
         if re.match(r'АМ_\d\d_\d_(Труба|Фитинг|Кабель)_', p['label'])]
print('трубных объектов (живо):', len(pipes))

def ov(a, b):
    dx = min(a['x'][1], b['x'][1]) - max(a['x'][0], b['x'][0])
    dy = min(a['y'][1], b['y'][1]) - max(a['y'][0], b['y'][0])
    dz = min(a['z'][1], b['z'][1]) - max(a['z'][0], b['z'][0])
    return dx * dy * dz if dx > 0 and dy > 0 and dz > 0 else 0.0

def bb(r):
    return {k: (r['min'][k], r['max'][k]) for k in ('x', 'y', 'z')}

cfg = json.load(open('Scripts/pipes_m4_v2_config.json', encoding='utf-8'))
host = {w['tag']: w['fixed'] for w in cfg['walls']}
tag_of = lambda l: re.match(r'АМ_(\d\d_\d)_', l).group(1)

lb = [w for w in json.load(open('Scripts/diag_levelborders_live.json', encoding='utf-8'))
      if w['max']['z'] > -200 and w['min']['z'] < 700]
kt = [k for k in json.load(open('Scripts/diag_ktubes_live.json', encoding='utf-8'))
      if k['max']['z'] > -200 and k['min']['z'] < 700]
doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8')) if d['min']['z'] < 700]
shaft = json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8'))[0]

bad = 0
for wl in lb:
    wb = bb(wl)
    xlong = (wb['x'][1]-wb['x'][0]) > (wb['y'][1]-wb['y'][0])
    wc_y = (wb['y'][0]+wb['y'][1])/2
    for p in pipes:
        if ov(bb(p), wb) > 2e4:
            t = host.get(tag_of(p['label']))
            if xlong and t is not None and abs(wc_y - t) < 60:
                continue
            print('СТЕНА:', p['label'], '×', wl['label']); bad += 1
for k in kt:
    kb = bb(k)
    for p in pipes:
        if ov(bb(p), kb) > 1e4:
            print('КТРУБА:', p['label'], '×', k['label']); bad += 1
sb = bb(shaft)
for p in pipes:
    plan = {'x': bb(p)['x'], 'y': bb(p)['y'], 'z': sb['z']}
    if ov(plan, sb) > 1e4:
        print('ШАХТА(план):', p['label']); bad += 1
fits = [p for p in pipes if 'Фитинг' in p['label']]
for i in range(len(fits)):
    for j in range(i+1, len(fits)):
        if tag_of(fits[i]['label']) == tag_of(fits[j]['label']):
            continue
        if ov(bb(fits[i]), bb(fits[j])) > 1e4:
            print('ФИТИНГИ:', fits[i]['label'], '×', fits[j]['label']); bad += 1
# оборудование System/Room_XX (живо из кэшированного списка валидатора нет — пропускаем,
# equip-проверка отдельным прогоном validate_pipe_conflicts.py)
print('живых конфликтов:', bad)
