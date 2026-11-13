# -*- coding: utf-8 -*-
"""Схема сверху: арт-пас −4. Зелёные квадраты — новые модели, красные стрелки — лестницы."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp

os_chdir = r"E:\Games-with-AI\Renova 5.8"
import os
os.chdir(os_chdir)

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
plan = json.load(open('Scripts/art_pass_plan.json', encoding='utf-8'))

fig, ax = plt.subplots(figsize=(14, 14))
ax.set_aspect('equal')

# фон: стены/крупные объекты System (серым), вода (голубым)
for a in d:
    lab, L, s = a['label'], a['loc'], a['scale']
    f = a.get('folder') or ''
    if 'Стена' in lab or lab.startswith('Cube') or 'LevelBorder' in lab:
        c = '0.75'
    elif 'Вода' in lab:
        c = '#9ecfff'
    elif 'Перил' in lab:
        c = '#c8956c'
    else:
        continue
    if L[2] > 300:  # не рисуем потолки/трубы высоко
        continue
    ax.add_patch(mp.Rectangle((L[0] - s[0] * 50, L[1] - s[1] * 50),
                              s[0] * 100, s[1] * 100, color=c, zorder=1))

# заменённые объекты (позиции из плана, отмечены как новые А*)
seen = set()
for rec in plan:
    key = (round(rec['loc'][0]), round(rec['loc'][1]))
    if key in seen:
        continue
    seen.add(key)
    x, y = rec['loc'][0], rec['loc'][1]
    sz = rec['prim_scale'][0] * 100 * 0.5
    ax.add_patch(mp.Rectangle((x - sz, y - sz), sz * 2, sz * 2,
                              facecolor='#3fae5a', edgecolor='#14522a', lw=0.6, zorder=3))

# лестницы R12
for (x, y, yaw) in [(-531, 3900, 90), (-100, 3320, 180), (100, 4620, 0)]:
    ax.annotate('', xy=(x, y), xytext=(x - 120, y - 120),
                arrowprops=dict(arrowstyle='->', color='#d62728', lw=2), zorder=4)
    ax.plot(x, y, marker='s', ms=8, color='#d62728', zorder=4)

ax.set_xlim(-1200, 5200)
ax.set_ylim(-300, 6800)
ax.set_xlabel('X, см')
ax.set_ylabel('Y, см')
ax.set_title('Арт-пас −4: 64 модели (зелёный), 3 лестницы R12 (красный)')
ax.grid(True, alpha=0.25)
plt.tight_layout()
plt.savefig('Scripts/scheme_artpass_m4.png', dpi=100)
print('saved Scripts/scheme_artpass_m4.png')
