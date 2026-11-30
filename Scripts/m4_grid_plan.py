# -*- coding: utf-8 -*-
"""План сетки освещения -4 (полный охват, без радиуса вокруг камеры).
Вход: Saved/m4_scan.json (скан пола/потолка всего этажа, шаг 300).
Выход: Saved/m4_grid_plan.json — узлы сетки 350 см, где подтверждены пол и потолок.
Правила владельца (29.11): сетка по ВСЕМУ боксу уровня, каждая комната >= 2-4 источника."""
import json, math, os, random
from collections import Counter

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scan = json.load(open(os.path.join(WS, 'Saved/m4_scan.json'), encoding='utf-8'))
pts = scan['points']
lights = scan['lights']

GRID = 350.0
SNAP = 170.0
PROTECT = 350.0       # не дублировать существующие (не наши) источники
random.seed(4041)

# --- узлы сетки -> ближайшая валидная точка скана ---
nodes = {}
for p in pts:
    if p['ceil'] - p['floor'] < 250.0:
        continue
    gx = round(p['x'] / GRID) * GRID
    gy = round(p['y'] / GRID) * GRID
    d = math.hypot(p['x'] - gx, p['y'] - gy)
    if d <= SNAP:
        key = (gx, gy)
        if key not in nodes or d < nodes[key][0]:
            nodes[key] = (d, p)
cands = [v[1] for v in nodes.values()]

# --- защита существующих источников (не Л4) ---
def far_from_lights(p):
    for L in lights:
        if L['x'] is None:
            continue
        ref = L.get('ref', '')
        if 'SpotLight' in ref or 'Л4' in ref:
            continue  # наши споты всё равно будут снесены cleanup
        if abs(L['z'] - p['ceil']) < 700 and math.hypot(p['x'] - L['x'], p['y'] - L['y']) < PROTECT:
            return False
    return True
cands = [p for p in cands if far_from_lights(p)]
cands.sort(key=lambda p: (p['x'], p['y']))

# --- состояния 65/20/15 ---
lamps = []
for p in cands:
    r = random.random()
    state = 'working' if r < 0.65 else ('emergency' if r < 0.85 else 'broken')
    lamps.append({'x': p['x'], 'y': p['y'], 'floor': p['floor'], 'ceil': p['ceil'],
                  'state': state, 'shadow': random.random() < 0.35})

plan = {'lamps': lamps,
        'bbox': {'x': [min(p['x'] for p in pts), max(p['x'] for p in pts)],
                 'y': [min(p['y'] for p in pts), max(p['y'] for p in pts)]}}
out = os.path.join(WS, 'Saved/m4_grid_plan.json')
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('grid lamps:', len(lamps), Counter(l['state'] for l in lamps))
print('bbox X: %.0f..%.0f  Y: %.0f..%.0f' % (plan['bbox']['x'][0], plan['bbox']['x'][1],
                                             plan['bbox']['y'][0], plan['bbox']['y'][1]))
print('->', out)
