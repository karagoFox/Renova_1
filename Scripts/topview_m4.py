# -*- coding: utf-8 -*-
import json, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

items = json.load(open('Scripts/dump_2026-11-16.json', encoding='utf-8'))

walls, water, models, misc, lights = [], [], [], [], []
for it in items:
    lab = it['label']
    xf = it.get('xf') or {}
    loc = xf.get('location', {})
    sc = xf.get('scale', {})
    rot = xf.get('rotation', {})
    if not loc: continue
    x, y, z = loc.get('x', 0), loc.get('y', 0), loc.get('z', 0)
    rec = (x, y, z, sc.get('x', 1), sc.get('y', 1), rot.get('yaw', 0), lab)
    if lab.startswith('Н_Стена'):
        walls.append(rec)
    elif lab.startswith('Н_Вода'):
        water.append(rec)
    elif lab.startswith('SM_'):
        models.append(rec)
    elif lab == 'К04_Вентилятор':
        misc.append(rec)
    elif lab.startswith('Н_Свет'):
        lights.append(rec)

fig, ax = plt.subplots(figsize=(16, 14))
# стены: куб 1x1x1м, масштаб в метрах * 100 = см; yaw кратен 90
for x, y, z, sx, sy, yaw, lab in walls:
    w, h = sx * 100, sy * 100
    ax.add_patch(Rectangle((x - w/2, y - h/2), w, h, color='gray', alpha=0.6))
for x, y, z, sx, sy, yaw, lab in water:
    w, h = sx * 100, sy * 100
    ax.add_patch(Rectangle((x - w/2, y - h/2), w, h, color='teal', alpha=0.5))
for x, y, z, sx, sy, yaw, lab in models:
    ax.plot(x, y, 'r^', ms=8)
    ax.annotate(lab, (x, y), fontsize=7, color='red')
for x, y, z, sx, sy, yaw, lab in misc:
    ax.plot(x, y, 'mo', ms=10)
    ax.annotate(lab, (x, y), fontsize=8, color='magenta')

ax.set_xlim(-1200, 6600)
ax.set_ylim(-1000, 6600)
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.set_title('Floor -4 top view (walls gray, water teal, SM models red, stubs magenta)')
plt.savefig('Scripts/topview_m4_2026-11-16.png', dpi=110, bbox_inches='tight')
print('saved', len(walls), 'walls', len(water), 'water', len(models), 'models')
