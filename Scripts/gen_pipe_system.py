# -*- coding: utf-8 -*-
"""Генератор трубных систем −4.
Для каждой комнаты: до 2 самых длинных стен -> ярусы 0.5/1.1/1.7 м + стояки на концах
+ отводы (шарниры) в каждом узле + кабель Ø8 на 2.3 м. Все координаты общие — стыковка
без зазоров по построению. План -> Scripts/pipe_system_plan.json.
Стены берутся из дампа (LevelBorder/Cube тонкие длинные). Полы — из room_centers.
"""
import json, math, os

os.chdir(r"E:\Games-with-AI\Renova 5.8")
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
L = json.load(open('Scripts/layouts/floor_minus4_details.json', encoding='utf-8'))
CENTERS = {k: v for k, v in L['room_centers'].items()}

# --- стены ---
walls = []
for a in d:
    if (a.get('folder') or '') != 'Structures':
        continue
    if a['class'] != 'StaticMeshActor':
        continue
    x, y, z = a['loc']
    if z > 400:
        continue
    sx, sy, sz = a['scale']
    if sz < 3.5:
        continue
    if sx <= 0.6 and sy >= 2.0:
        walls.append({'x': x, 'y0': y - sy * 50, 'y1': y + sy * 50, 'axis': 'y'})
    elif sy <= 0.6 and sx >= 2.0:
        walls.append({'y': y, 'x0': x - sx * 50, 'x1': x + sx * 50, 'axis': 'x'})
print(f"стен: {len(walls)}")

# --- привязка стен к комнатам по ближайшему центру ---
def room_of(wx, wy):
    best, bd = None, 1e18
    for name, (cx, cy, cz) in CENTERS.items():
        dd = math.hypot(wx - cx, wy - cy)
        if dd < bd:
            bd, best = dd, name
    return best if bd < 1400 else None

room_walls = {}
for w in walls:
    wx = w['x'] if 'x' in w else (w['x0'] + w['x1']) / 2
    wy = w['y'] if 'y' in w else (w['y0'] + w['y1']) / 2
    r = room_of(wx, wy)
    if r:
        room_walls.setdefault(r, []).append(w)

DIAM = {'Room_10': 0.6, 'Room_12': 0.6, 'Room_06': 0.5, 'Room_08': 0.5, 'Room_01': 0.5}
TIERS = [0.5, 1.1, 1.7]
CABLE_Z = 2.3
INSET = 30.0  # см от линии стены внутрь комнаты

plan = []
for room, ws in sorted(room_walls.items()):
    if room.startswith('Corridor'):
        continue
    cx, cy, cz = CENTERS[room]
    floor_z = cz + 50  # center z ~= центр; пол близко (cz - dz?) — используем cz+50 как базу пола
    diam = DIAM.get(room, 0.4)
    # до 2 самых длинных стен
    ws2 = sorted(ws, key=lambda w: (w['y1'] - w['y0']) if w['axis'] == 'y' else (w['x1'] - w['x0']), reverse=True)[:2]
    for wi, w in enumerate(ws2):
        tag = f"{room[5:]}_{wi}"
        if w['axis'] == 'y':  # стена вертикальна: трасса вдоль Y, смещение по X
            x = w['x'] + (INSET if cx > w['x'] else -INSET)
            y0, y1 = w['y0'], w['y1']
            for ti, tz in enumerate(TIERS):
                plan.append({'label': f"АТ_{tag}_Ярус_{ti}", 'kind': 'pipe', 'loc': [x, (y0 + y1) / 2, floor_z + tz * 100],
                             'rot': [90, 90, 0], 'scale': [diam, diam, (y1 - y0) / 100], 'folder': f"ArtPipes/{room}", 'diam': diam})
            # кабель
            plan.append({'label': f"АТ_{tag}_Кабель", 'kind': 'cable', 'loc': [x + 12, (y0 + y1) / 2, floor_z + CABLE_Z * 100],
                         'rot': [90, 90, 0], 'scale': [0.08, 0.08, (y1 - y0) / 100], 'folder': f"ArtPipes/{room}"})
            # стояки на концах (от яруса 0.5 до 1.7)
            for ei, ey in enumerate((y0, y1)):
                z0, z1 = floor_z + TIERS[0] * 100, floor_z + TIERS[-1] * 100
                plan.append({'label': f"АТ_{tag}_Стояк_{ei}", 'kind': 'pipe', 'loc': [x, ey, (z0 + z1) / 2],
                             'rot': [0, 0, 0], 'scale': [diam, diam, (z1 - z0) / 100], 'folder': f"ArtPipes/{room}", 'diam': diam})
                for ti, tz in enumerate(TIERS):
                    plan.append({'label': f"АТ_{tag}_Отвод_{ei}_{ti}", 'kind': 'joint', 'loc': [x, ey, floor_z + tz * 100],
                                 'rot': [0, 0, 0], 'scale': [diam * 1.15, diam * 1.15, diam * 1.15], 'folder': f"ArtPipes/{room}"})
        else:  # стена горизонтальна: трасса вдоль X
            y = w['y'] + (INSET if cy > w['y'] else -INSET)
            x0, x1 = w['x0'], w['x1']
            for ti, tz in enumerate(TIERS):
                plan.append({'label': f"АТ_{tag}_Ярус_{ti}", 'kind': 'pipe', 'loc': [(x0 + x1) / 2, y, floor_z + tz * 100],
                             'rot': [90, 0, 0], 'scale': [diam, diam, (x1 - x0) / 100], 'folder': f"ArtPipes/{room}", 'diam': diam})
            plan.append({'label': f"АТ_{tag}_Кабель", 'kind': 'cable', 'loc': [(x0 + x1) / 2, y + 12, floor_z + CABLE_Z * 100],
                         'rot': [90, 0, 0], 'scale': [0.08, 0.08, (x1 - x0) / 100], 'folder': f"ArtPipes/{room}"})
            for ei, ex in enumerate((x0, x1)):
                z0, z1 = floor_z + TIERS[0] * 100, floor_z + TIERS[-1] * 100
                plan.append({'label': f"АТ_{tag}_Стояк_{ei}", 'kind': 'pipe', 'loc': [ex, y, (z0 + z1) / 2],
                             'rot': [0, 0, 0], 'scale': [diam, diam, (z1 - z0) / 100], 'folder': f"ArtPipes/{room}", 'diam': diam})
                for ti, tz in enumerate(TIERS):
                    plan.append({'label': f"АТ_{tag}_Отвод_{ei}_{ti}", 'kind': 'joint', 'loc': [ex, y, floor_z + tz * 100],
                                 'rot': [0, 0, 0], 'scale': [diam * 1.15, diam * 1.15, diam * 1.15], 'folder': f"ArtPipes/{room}"})

print(f"объектов в плане: {len(plan)}")
json.dump(plan, open('Scripts/pipe_system_plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
by_room = {}
for p in plan:
    by_room.setdefault(p['folder'], 0)
    by_room[p['folder']] += 1
for k, v in sorted(by_room.items()):
    print(f"  {k}: {v}")
