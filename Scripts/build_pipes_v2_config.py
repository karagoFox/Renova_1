# -*- coding: utf-8 -*-
"""Сборка конфига для pipes_place.py: все стены −4, кроме 09_* (ручные правки)
и dor_to_07 (нет этажа). Ярусы по правилам навыка: база 0.5 м, шаг = высота
тройника в масштабе (71.9·s_fit), верхний — авто по цепочке уголка."""
import json, re

FLOORS = {'01_0': 105.0, '01_1': 105.0, '02_0': 95.0, '02_1': 105.0,
          '03_0': 105.0, '03_1': 105.0, '04_0': 105.0, '04_1': 105.0, '05_0': 105.0,
          '07_0': -40.0, '07_1': -40.0, '08_0': -40.0, '08_1': -40.0,
          '10_0': 5.0, '10_1': 5.0,
          '11_0': -95.0, '11_1': -95.0, '12_0': 20.0, '12_1': 20.0,
          '13_0': 5.0, '13_1': 105.0, '14_0': 105.0, '14_1': 105.0}

TEE_H = 71.9
DOOR_MARGIN = 120.0

walls = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))

def pct(vals, p):
    vals = sorted(vals)
    return vals[max(0, min(len(vals) - 1, int(len(vals) * p)))]

room_bbox = {}
for a in d:
    f = a.get('folder') or ''
    m = re.search(r'Room_(\d\d)', f)
    if not m or '_M2' in f or '_M3' in f:
        continue
    r = 'Room_' + m.group(1)
    L = a['loc']
    room_bbox.setdefault(r, {'xs': [], 'ys': []})
    room_bbox[r]['xs'].append(L[0])
    room_bbox[r]['ys'].append(L[1])
BBOX = {}
for r, v in room_bbox.items():
    if len(v['xs']) < 8:
        continue
    BBOX[r] = (pct(v['xs'], 0.03), pct(v['ys'], 0.03), pct(v['xs'], 0.97), pct(v['ys'], 0.97))

doors = []
groups = {}
for a in d:
    lab = a['label']
    m = re.match(r'Дверь_(\w+?)_(\w+?)(_2)?_наличник_', lab)
    if m:
        groups.setdefault((m.group(1), m.group(2), m.group(3) or ''), []).append(a['loc'])
for (room, side, n), locs in groups.items():
    xs = [l[0] for l in locs]; ys = [l[1] for l in locs]
    doors.append({'cx': (min(xs) + max(xs)) / 2, 'cy': (min(ys) + max(ys)) / 2})

out_walls = []
skipped = []
for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if tag.startswith('09') or tag.startswith('dor_to_07'):
        skipped.append(tag)
        continue
    if tag not in FLOORS:
        skipped.append(tag + ' (нет этажа)')
        continue
    bb = BBOX.get(room)
    if bb:
        a0 = max(a0, bb[0] + 45)
        a1 = min(a1, bb[2] - 45)
    if a1 - a0 < 150:
        skipped.append(tag + ' (короткий)')
        continue
    cuts = []
    for dr in doors:
        if abs(dr['cy'] - fixed) < 80:
            dc = dr['cx']
            cuts.append((dc - DOOR_MARGIN, dc + DOOR_MARGIN))
    segs = [(a0, a1)]
    for c0, c1 in sorted(cuts):
        new = []
        for s0, s1 in segs:
            if c1 <= s0 or c0 >= s1:
                new.append((s0, s1))
            else:
                if c0 - s0 > 60:
                    new.append((s0, c0))
                if s1 - c1 > 60:
                    new.append((c1, s1))
        segs = new
    s_fit = round(diam * 100 / 40.0, 3)
    # цепочка колонны: tier1 = tier0 + высота тройника; top = tier1 + полусумма
    # (тройник+уголок) + отверстие уголка — всё в масштабе s_fit
    t0 = 0.5
    t1 = t0 + TEE_H * s_fit / 100.0
    ttop = t1 + (TEE_H + 81.4) / 2 * s_fit / 100.0 + 20.4 * s_fit / 100.0
    out_walls.append({
        'room': room, 'tag': tag, 'axis': axis, 'fixed': fixed, 'inward': inward,
        'diam': diam, 'floor': FLOORS[tag],
        'tiers': [t0, round(t1, 2), round(ttop, 2)],
        'runs': [[round(s0, 1), round(s1, 1)] for s0, s1 in segs],
        'fittings': True, 'cable': True,
    })
    print(f"{tag}: {len(segs)} сегм, ярусы {t0}/{round(t1,2)}/{round(ttop,2)}, s_fit={s_fit}")

cfg = {'prefix': 'АМ_', 'folder_base': 'ArtPipes', 'walls': out_walls}
json.dump(cfg, open('Scripts/pipes_m4_v2_config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"стен в конфиге: {len(out_walls)}, пропущено: {skipped}")
