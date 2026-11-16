# -*- coding: utf-8 -*-
"""Схема проекта потолочной сети по ceiling_network_draft.json."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp

d = json.load(open('Scripts/ceiling_network_draft.json', encoding='utf-8'))
b = json.load(open('Scripts/level_dump_full_2026-11-15_after_pipes_fix.json', encoding='utf-8'))['actors']

def rect(x):
    lx, ly, lz = x['loc']
    sx, sy, sz = [v * 100 for v in x['scale']]
    yaw = x['rot'][1] % 180
    if abs(yaw - 90) < 1:
        sx, sy = sy, sx
    return (lx - sx / 2, ly - sy / 2, lx + sx / 2, ly + sy / 2, lz - sz / 2, lz + sz / 2)

fig, ax = plt.subplots(figsize=(15, 15))

for (x0, y0, x1, y1) in d['walls']:
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc='0.85', ec='k', lw=0.3))
for lbl, r in d['pools']:
    ax.add_patch(mp.Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1],
                               fc='tab:cyan', ec='tab:blue', alpha=0.45, lw=0.8))
for x in b:
    if x['label'].startswith(('К01', 'К03', 'К06', 'К08', 'К10', 'К11', 'К12')) and \
       x['folder'].split('/')[0] in ('System', 'Details') and \
       -200 <= x['loc'][2] <= 700 and not x['folder'].startswith('System_M'):
        lbl = x['label']
        if any(s in lbl for s in ('Слизь', 'Налёт', 'Икринка', 'Кладка', 'оболочка')):
            continue
        r = rect(x)
        ax.add_patch(mp.Rectangle((r[0], r[1]), max(r[2] - r[0], 40), max(r[3] - r[1], 40),
                                   fc='none', ec='tab:red', lw=0.6))
for lbl, dx, dy in d['doors']:
    ax.plot(dx, dy, 's', ms=7, color='tab:green', mec='k')
for x in b:
    if x['label'].startswith('АМ_') and 'Труба' in x['label']:
        big = x['label'].startswith('АМ_Потолок')
        ax.plot(x['loc'][0], x['loc'][1], 'o' if big else '.',
                ms=5 if big else 2, color='tab:blue' if big else 'tab:orange')

COLORS = {60: '#c00000', 40: '#c00000', 25: '#e07000'}
for r_ in d['routes']:
    pts = r_['pts']
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    lw = {60: 11, 40: 9, 25: 5}[r_['diam']]
    ax.plot(xs, ys, '-', color=COLORS[r_['diam']], lw=lw, alpha=0.8,
            solid_capstyle='round', zorder=5)
    # параллельная «сестра» для пучка (визуально: сеть из 2 труб на стволе)
    if r_['diam'] == 40:
        ax.plot(xs, ys, '-', color='#7030a0', lw=3.5, alpha=0.8,
                solid_capstyle='round', zorder=6, dashes=(1, 0))
    mid = pts[len(pts) // 2]
    ax.annotate('%s Ø%d' % (r_['name'], r_['diam']), mid, fontsize=10,
                color=COLORS[r_['diam']], weight='bold', zorder=7,
                xytext=(8, 8), textcoords='offset points')
    ax.plot(pts[-1][0], pts[-1][1], 'v', ms=10, color='k', zorder=7)

for k, (x, y) in d['nodes'].items():
    ax.plot(x, y, 'o', ms=6, color='k', zorder=8)
    ax.annotate(k, (x, y), fontsize=9, weight='bold', zorder=9,
                xytext=(6, 6), textcoords='offset points')

sh = [x for x in b if x['label'] == 'К02_Шахта'][0]
r = rect(sh)
ax.add_patch(mp.Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc='none', ec='magenta', lw=1.5))
ax.annotate('ШАХТА R2 -> -3', ((r[0]+r[2])/2, r[1]-70), color='magenta', fontsize=10,
            ha='center', weight='bold')

ax.set_aspect('equal')
ax.grid(alpha=0.2)
ax.set_xlabel('X, см')
ax.set_ylabel('Y, см')
ax.set_xlim(-1400, 5400)
ax.set_ylim(-700, 6900)
ax.set_title('ПРОЕКТ сети: ствол Ø40 (красный) + параллель Ø25 (фиолет), спуски Ø25 (оранж) | v-метки — точки спуска')
fig.tight_layout()
fig.savefig('Scripts/ceiling_network_proposal_2026-11-15.png', dpi=95)
print('saved')
