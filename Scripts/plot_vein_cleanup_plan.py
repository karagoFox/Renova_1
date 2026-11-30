# -*- coding: utf-8 -*-
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOMS = {
    '01': (-1300, 780, 1420, 2670), '02': (-650, 2240, -390, 710),
    '03': (2850, 4030, -410, 1030), '04': (3860, 4990, 510, 2190),
    '05': (3200, 4070, 1100, 2470), '06': (1150, 3000, 1000, 2480),
    '07': (3400, 4920, 3000, 4190), '08': (4045, 4850, 2495, 5995),
    '09': (2400, 4600, 4150, 5100), '11': (-280, 1880, 4470, 5670),
    '12': (-700, 1190, 2990, 4990), '13': (-980, 990, 2190, 2960),
    '14': (-1220, -320, 880, 2090),
}
pre = json.load(open('Saved/veins_preanalysis_2026-11-29.json', encoding='utf-8'))['veins']
plan = json.load(open('Saved/veins_cleanup_plan_2026-11-29.json', encoding='utf-8'))
bad = {a['label']: a for a in plan['delete']}
manual_bad = {a['label']: a for a in plan['manual_bad']}
fig, ax = plt.subplots(figsize=(12, 13))
for room, (x0, x1, y0, y1) in ROOMS.items():
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor='#888888', linewidth=1))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, 'R' + room, color='#555555', ha='center', va='center', fontsize=8)
for a in pre:
    loc = a['transform']['location']
    if a['label'] in bad:
        color = {'floor': '#d62728', 'wall': '#ff7f0e', 'ceiling': '#9467bd'}[a['kind']]
        size = 22
    elif a['label'] in manual_bad:
        color = '#2ca02c'
        size = 45
    else:
        color = '#333333'
        size = 3
    ax.scatter(loc['x'], loc['y'], s=size, c=color, alpha=0.85 if size > 10 else 0.25, linewidths=0)
ax.set_aspect('equal')
ax.set_title('Vein cleanup plan: red=floor, orange=wall, purple=ceiling, green=manual preserved')
ax.set_xlabel('X cm')
ax.set_ylabel('Y cm')
fig.tight_layout()
fig.savefig('Saved/veins_cleanup_plan_2026-11-29.png', dpi=140)
print('saved Saved/veins_cleanup_plan_2026-11-29.png')
