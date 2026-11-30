# -*- coding: utf-8 -*-
"""Крупные магистральные ярусы -3 поверх малых подводов оборудования."""
import json
import os

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(WS, 'Scripts/layouts/floor_minus3_v3.json'), encoding='utf-8'))
LP = L['lift']['plan_px']; LW = L['lift']['world']; PX = L['scale_m_per_px'] * 100.0
FLOOR = {'Room_03': 605, 'Room_04': 605, 'Room_05': 595, 'Room_06': 605,
         'Room_08': 605, 'Room_09': 595, 'Room_10': 605, 'Room_11': 605,
         'Room_12': 620, 'Room_13': 605, 'Room_14': 605, 'Room_16': 615}


def p2w(px, py):
    return ((px - LP[0]) * PX + LW[0], (py - LP[1]) * PX + LW[1])


# Маршруты только вдоль стен без дверей либо с явным отступом от проёма.
LOW = [
    # R03: у западной стены x=360 — магистраль R03_Main идёт по y=350 от x=390.
    ('R03', 'Room_03', [(360, 370), (360, 180), (550, 180)], 120),
    # R04: у северной стены y=350 — коллектор R04 идёт по y=320 до x=900.
    ('R04', 'Room_04', [(745, 350), (930, 350), (930, 270)], 120),
    ('R05', 'Room_05', [(990, 110), (1100, 110), (1100, 370)], 120),
    # R06: ярус у южной стены y=535 — кольцо R06_Main занимает запад и восток.
    ('R06', 'Room_06', [(420, 535), (560, 535)], 120),
    # R08: конец x=930 — у магистрали R08 вертикальный стояк в (950,480).
    ('R08', 'Room_08', [(815, 418), (930, 418)], 120),
    # R09: ярус у северной стены y=418, конец x=1155 — магистраль R09_Main
    # идёт по x=1170 и y=500 на z=670.
    ('R09', 'Room_09', [(1000, 421), (1155, 421)], 120),
    ('R11', 'Room_11', [(595, 560), (595, 690)], 120),
    ('R12', 'Room_12', [(900, 765), (1200, 765)], 120),
    # R13: магистраль R13_Main — кольцо x=380/565/585, y=735/850;
    # западный ярус сужен до y 745..840, восточный прижат к стене x=595.
    ('R13W', 'Room_13', [(400, 745), (400, 840)], 100),
    ('R13E', 'Room_13', [(595, 735), (595, 850)], 100),
    # R14: старт сдвинут до x=340 — магистраль R14 идёт по x=320 на z=935.
    ('R14', 'Room_14', [(340, 1000), (560, 1000)], 120),
    ('R16', 'Room_16', [(1170, 830), (1170, 1030), (1040, 1030)], 120),
]
HIGH = [
    ('R03', 'Room_03', [(385, 350), (385, 195), (570, 195)], 100),
    ('R09', 'Room_09', [(1120, 435), (1180, 435), (1180, 500)], 90),
    ('R12', 'Room_12', [(900, 750), (1180, 750)], 90),
]

ROOM_RECTS = {r['name']: r for r in L['rooms']}

# Террасирование ярусов внутрь комнаты: соседние Ø120/Ø100 трубы на одном XY
# с шагом высоты 60 см входят друг в друга. Сдвигаем каждый следующий ярус
# внутрь на STEP пикселей: distance = sqrt(117^2 + 60^2) ~= 131.5 > 120.
# Сдвиг — эрозия ломаной: каждый сегмент движется строго перпендикулярно
# себе в сторону центра комнаты, поэтому труба остаётся параллельна стене
# и не выходит за границы комнаты и дверные проёмы.
STEP = 18.0  # 18 px * 6.5 см = 117 см
# Базовый дополнительный шаг для L1, чтобы разойтись с существующей магистралью.
TERRACE_BASE = {}


def _unit(dx, dy):
    import math
    l = math.hypot(dx, dy)
    return (dx / l, dy / l)


def erode(pts, room, step):
    """Сместить ломаную внутрь комнаты на step пикселей (митре в углах)."""
    import math
    r = ROOM_RECTS[room]
    cx, cy = (r['x0'] + r['x1']) / 2.0, (r['y0'] + r['y1']) / 2.0
    normals = []
    for i in range(len(pts) - 1):
        dx, dy = _unit(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        nx, ny = -dy, dx
        mx = (pts[i][0] + pts[i + 1][0]) / 2.0 + nx
        my = (pts[i][1] + pts[i + 1][1]) / 2.0 + ny
        if (mx - cx) ** 2 + (my - cy) ** 2 > \
           ((pts[i][0] + pts[i + 1][0]) / 2.0 - cx) ** 2 + \
           ((pts[i][1] + pts[i + 1][1]) / 2.0 - cy) ** 2:
            nx, ny = -nx, -ny
        normals.append((nx, ny))
    out = []
    for i, (px, py) in enumerate(pts):
        if i == 0:
            nx, ny = normals[0]
        elif i == len(pts) - 1:
            nx, ny = normals[-1]
        else:
            # Митре: угол смещается на (n1+n2)/(1+n1·n2)*step,
            # тогда угол держит полный отступ step от обоих плечей.
            dot = normals[i - 1][0] * normals[i][0] + normals[i - 1][1] * normals[i][1]
            nx = (normals[i - 1][0] + normals[i][0]) / (1.0 + dot)
            ny = (normals[i - 1][1] + normals[i][1]) / (1.0 + dot)
        out.append((px + nx * step, py + ny * step))
    return out


def make_route(name, room, pts, diam, z, level):
    pp = []
    for px, py in pts:
        x, y = p2w(px, py)
        pp.append({'px': round(px, 2), 'py': round(py, 2),
                   'x': round(x, 3), 'y': round(y, 3),
                   'z': z, 'level': level})
    return {'name': name, 'short': name, 'room': room,
            'diameter': diam, 'points': pp}


routes = []
for base, room, pts, diam in LOW:
    tb = TERRACE_BASE.get(base, 0)
    for tier, height in enumerate((50, 110, 170, 230), 1):
        n = tb + (tier - 1)
        pts2 = erode(pts, room, STEP * n) if n else [tuple(p) for p in pts]
        routes.append(make_route('M3_T_%s_L%d' % (base, tier), room,
                                 pts2, diam, FLOOR[room] + height, 'L'))
for base, room, pts, diam in HIGH:
    pts2 = erode(pts, room, STEP)
    routes.append(make_route('M3_T_%s_H' % base, room, pts2, diam,
                             FLOOR[room] + 350, 'H'))

out = os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_trunk_plan.json')
json.dump(routes, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('trunk routes', len(routes), 'straight legs', sum(len(r['points']) - 1 for r in routes),
      'elbows', sum(len(r['points']) - 2 for r in routes))
