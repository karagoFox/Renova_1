# -*- coding: utf-8 -*-
"""Фаза 2 (локально): по m4_scan.json строит план расстановки светильников -4.
Выход: Scripts/m4_light_plan.json -> для спавнера."""
import json, math, os, random

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scan = json.load(open(os.path.join(WS, 'Saved/m4_scan.json'), encoding='utf-8'))
pts = scan['points']
lights = scan['lights']
poi = scan['poi']

GRID = 550.0          # индустриальная сетка
SNAP = 170.0          # допуск привязки узла сетки к точке скана
MIN_LAMP = 450.0      # мин. дистанция между светильниками
PROTECT = 350.0       # защита существующего света
random.seed(404)

# --- узлы сетки -> ближайшая точка скана ---
nodes = {}
for p in pts:
    gx = round(p['x'] / GRID) * GRID
    gy = round(p['y'] / GRID) * GRID
    d = math.hypot(p['x'] - gx, p['y'] - gy)
    if d <= SNAP:
        key = (gx, gy)
        if key not in nodes or d < nodes[key][0]:
            nodes[key] = (d, p)
cands = [v[1] for v in nodes.values()]

# --- защита существующих источников ---
def far_from_lights(p):
    for L in lights:
        if L['x'] is None:
            continue
        if abs(L['z'] - p['ceil']) < 700 and math.hypot(p['x'] - L['x'], p['y'] - L['y']) < PROTECT:
            return False
    return True
cands = [p for p in cands if far_from_lights(p)]
# отсечь точки, где "потолок" на самом деле труба/оборудование (высота < 2.5 м)
cands = [p for p in cands if p['ceil'] - p['floor'] >= 250.0]

# --- разреживание (greedy, с приоритетом центральности комнат) ---
def local_density(p):
    r = 0
    for q in pts:
        if abs(q['x'] - p['x']) <= 600 and abs(q['y'] - p['y']) <= 600:
            if math.hypot(q['x'] - p['x'], q['y'] - p['y']) <= 600:
                r += 1
    return r
cands.sort(key=lambda p: -local_density(p))
chosen = []
for p in cands:
    if all(math.hypot(p['x'] - q['x'], p['y'] - q['y']) >= MIN_LAMP for q in chosen):
        chosen.append(p)

# --- тип: зал (потолочный) vs коридор (настенный) ---
lamps = []
for p in chosen:
    dens = local_density(p)
    corridor = dens < 12           # полное окно 12x12 м ~= 25 точек
    lamps.append({'x': p['x'], 'y': p['y'], 'floor': p['floor'], 'ceil': p['ceil'],
                  'kind': 'wall' if corridor else 'ceil'})

# --- акценты над дверями/лестницами ---
for d in poi:
    if d['x'] is None:
        continue
    best = None
    for p in pts:
        dist = math.hypot(p['x'] - d['x'], p['y'] - d['y'])
        if dist <= 320 and (best is None or dist < best[0]):
            best = (dist, p)
    if best is None:
        continue
    p = best[1]
    if all(math.hypot(p['x'] - q['x'], p['y'] - q['y']) >= 250 for q in lamps):
        lamps.append({'x': p['x'], 'y': p['y'], 'floor': p['floor'], 'ceil': p['ceil'],
                      'kind': 'accent', 'poi': d['kind']})

# --- состояния 65/20/15 ---
for L in lamps:
    r = random.random()
    if L['kind'] == 'accent':
        L['state'] = 'emergency' if r < 0.6 else ('working' if r < 0.85 else 'broken')
    elif r < 0.65:
        L['state'] = 'working'
    elif r < 0.85:
        L['state'] = 'emergency'
    else:
        L['state'] = 'broken'
    L['tilt'] = round(random.uniform(3, 8), 1) if random.random() < 0.15 else 0.0
    L['yaw'] = random.choice([0, 90, 180, 270])
    L['shadow'] = random.random() < 0.35

plan = {'lamps': lamps}
out = os.path.join(WS, 'Saved/m4_light_plan.json')
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print('lamps:', len(lamps), Counter((l['kind'], l['state']) for l in lamps))
print('->', out)
