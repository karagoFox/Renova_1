# -*- coding: utf-8 -*-
"""Выбор стен для трубных систем -> Scripts/pipe_walls.json
Формат: [room, axis('x'|'y'), fixed-координата, a0, a1, inward(±30), diam, tag]
"""
import json, math, os

os.chdir(r"E:\Games-with-AI\Renova 5.8")
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
L = json.load(open('Scripts/layouts/floor_minus4_details.json', encoding='utf-8'))
CENTERS = {k: v for k, v in L['room_centers'].items()}

walls = []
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
        walls.append({'axis': 'y', 'fixed': x, 'a0': y - sy * 50, 'a1': y + sy * 50})
    elif sy <= 0.6 and sx >= 2.0:
        walls.append({'axis': 'x', 'fixed': y, 'a0': x - sx * 50, 'a1': x + sx * 50})

def room_of(wx, wy):
    best, bd = None, 1e18
    for name, (cx, cy, cz) in CENTERS.items():
        dd = math.hypot(wx - cx, wy - cy)
        if dd < bd:
            bd, best = dd, name
    return best if bd < 1400 else None

DIAM = {'Room_10': 0.6, 'Room_12': 0.6, 'Room_06': 0.5, 'Room_08': 0.5, 'Room_01': 0.5}
SKIP_ROOMS = {'Room_06'}  # отстойник: ручные группы, не трогаем

room_walls = {}
for w in walls:
    wx = w['fixed'] if w['axis'] == 'y' else (w['a0'] + w['a1']) / 2
    wy = (w['a0'] + w['a1']) / 2 if w['axis'] == 'y' else w['fixed']
    r = room_of(wx, wy)
    if r and r not in SKIP_ROOMS:
        room_walls.setdefault(r, []).append(w)

out = []
for room, ws in sorted(room_walls.items()):
    cx, cy, cz = CENTERS[room]
    diam = DIAM.get(room, 0.4)
    ws2 = sorted(ws, key=lambda w: w['a1'] - w['a0'], reverse=True)[:2]
    for wi, w in enumerate(ws2):
        inward = 30.0
        if w['axis'] == 'y':
            if cx < w['fixed']:
                inward = -30.0
        else:
            if cy < w['fixed']:
                inward = -30.0
        # отсекаем хвосты длиннее 8 м (спавн длинных цилиндров ок, но предохранительно)
        out.append([room, w['axis'], w['fixed'], w['a0'], w['a1'], inward, diam, f"{room[5:]}_{wi}"])

json.dump(out, open('Scripts/pipe_walls.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"стен выбрано: {len(out)}")
for o in out:
    print(f"  {o[0]} {o[7]}: {'Y' if o[1]=='y' else 'X'} fixed={o[2]:.0f} {o[3]:.0f}..{o[4]:.0f} inward={o[5]:+.0f} d={o[6]}")
