# -*- coding: utf-8 -*-
"""Схема трубных трасс −4 (сверху): ярусы, стояки, кабели."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.chdir(r"E:\Games-with-AI\Renova 5.8")
walls = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
L = json.load(open('Scripts/layouts/floor_minus4_details.json', encoding='utf-8'))
CENTERS = L['room_centers']

# Полa подтверждены пробами (z0=140/260) и стенами (нижние грани) после v2.
# dor_to_07_* и 05_1 не существуют: сегменты слишком короткие после обрезки по комнатам.
FLOORS = {'01_0': 105, '01_1': 105, '02_0': 95, '02_1': 105,
          '03_0': 105, '03_1': 105, '04_0': 105, '04_1': 105, '05_0': 105,
          '07_0': -40, '07_1': -40, '08_0': -40, '08_1': -40, '09_0': -40, '09_1': -40,
          '10_0': 5, '10_1': 5, '11_0': -95, '11_1': -95, '12_0': 20, '12_1': 20,
          '13_0': 5, '13_1': 105, '14_0': 105, '14_1': 105}

fig, ax = plt.subplots(figsize=(14, 14))
ax.set_aspect('equal')

# стены
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
for a in d:
    if (a.get('folder') or '') != 'Structures' or a['class'] != 'StaticMeshActor':
        continue
    x, y, z = a['loc']
    if z > 400:
        continue
    sx, sy, sz = a['scale']
    if sz < 3.5:
        continue
    if sx <= 0.6 and sy >= 2.0:
        ax.add_patch(plt.Rectangle((x - 15, y - sy * 50), 30, sy * 100, color='0.8', zorder=1))
    elif sy <= 0.6 and sx >= 2.0:
        ax.add_patch(plt.Rectangle((x - sx * 50, y - 15), sx * 100, 30, color='0.8', zorder=1))

# трассы
for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    floor = FLOORS.get(tag)
    if floor is None:
        continue
    off = fixed + inward
    # три яруса (линии смещены визуально на 2 см для читаемости)
    for k, dz in enumerate((-2, 0, 2)):
        if axis == 'y':
            ax.plot([off + dz, off + dz], [a0, a1], color='#2266cc', lw=1.6, zorder=3)
        else:
            ax.plot([a0, a1], [off + dz, off + dz], color='#2266cc', lw=1.6, zorder=3)
    # кабель
    cab = off + (14 if inward > 0 else -14)
    if axis == 'y':
        ax.plot([cab, cab], [a0, a1], color='#cc8822', lw=1, ls=':', zorder=3)
    else:
        ax.plot([a0, a1], [cab, cab], color='#cc8822', lw=1, ls=':', zorder=3)
    # стояки
    for e in (a0, a1):
        if axis == 'y':
            ax.plot([off, off], [e, e], marker='o', ms=5, color='#22aa44', zorder=4)
        else:
            ax.plot([e, e], [off, off], marker='o', ms=5, color='#22aa44', zorder=4)

for name, (cx, cy, cz) in CENTERS.items():
    ax.annotate(name.replace('Room_', 'R').replace('Corridor_to_07', 'Кор'), (cx, cy),
                fontsize=9, ha='center', color='0.3', zorder=5)

ax.set_xlim(-1900, 6400)
ax.set_ylim(-900, 6700)
ax.set_title('Трубные системы −4: ярусы (синие), кабели (оранжевые точки), стояки (зелёные)')
ax.set_xlabel('X, см')
ax.set_ylabel('Y, см')
ax.grid(True, alpha=0.2)
plt.tight_layout()
plt.savefig('Scripts/scheme_pipes_m4.png', dpi=100)
print('saved Scripts/scheme_pipes_m4.png')
