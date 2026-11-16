# -*- coding: utf-8 -*-
"""Схема сверху: трубы −4 (по ярусам), стены LevelBorder, двери, шахта."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

pipes = [p for p in json.load(open('Scripts/diag_pipes_computed.json', encoding='utf-8'))
         if p['box']['z'][0] < 700 and p['kind'] == 'pipe']
dump = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8'))
         if d['min']['z'] < 700]
shaft = json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8'))[0]

fig, ax = plt.subplots(figsize=(15, 15))

# стены
for a in dump:
    if not a.get('label', '').startswith('LevelBorder'):
        continue
    x, y, z = a['loc']
    sx, sy, sz = (v * 100 for v in a['scale'])
    if z + sz / 2 < -200 or z - sz / 2 > 700:
        continue
    ax.add_patch(Rectangle((x - sx/2, y - sy/2), sx, sy, color='lightgray', zorder=1))
    ax.text(x, y, a['label'].replace('LevelBorder', 'LB'), ha='center', va='center', fontsize=6, color='gray', zorder=2)

# двери (BP — красным, наличники — розовым)
for d in doors:
    x0, y0, x1, y1 = d['min']['x'], d['min']['y'], d['max']['x'], d['max']['y']
    is_bp = '_BP' in d['label']
    ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False,
                           edgecolor='red' if is_bp else 'pink',
                           linewidth=1.2 if is_bp else 0.7, zorder=3))

# шахта
ax.add_patch(Rectangle((shaft['min']['x'], shaft['min']['y']),
                       shaft['max']['x']-shaft['min']['x'], shaft['max']['y']-shaft['min']['y'],
                       fill=False, edgecolor='purple', linewidth=2, zorder=4))
ax.text((shaft['min']['x']+shaft['max']['x'])/2, (shaft['min']['y']+shaft['max']['y'])/2,
        'ШАХТА', ha='center', va='center', color='purple', fontsize=8, zorder=5)

# трубы по ярусам
colors = {0: '#2255cc', 1: '#228844', 2: '#cc6600'}
for p in pipes:
    b = p['box']
    ax.add_patch(Rectangle((b['x'][0], b['y'][0]), b['x'][1]-b['x'][0], b['y'][1]-b['y'][0],
                           color=colors[p['tier']], alpha=0.85, zorder=6))
    if p['tier'] == 0:
        mx = (b['x'][0]+b['x'][1])/2
        ax.text(mx, b['y'][0]-25, p['wall'], ha='center', va='top', fontsize=7, color='black', zorder=7)

ax.set_xlim(-1100, 6600)
ax.set_ylim(-800, 6600)
ax.set_aspect('equal')
ax.set_xlabel('x, см')
ax.set_ylabel('y, см')
ax.set_title('Трубы −4 (синий яр.0, зелёный яр.1, оранжевый яр.2) × стены LB × двери (красн. BP) × шахта')
ax.grid(alpha=0.3)
plt.savefig('Scripts/scheme_conflicts_m4.png', dpi=110, bbox_inches='tight')
print('saved Scripts/scheme_conflicts_m4.png')
