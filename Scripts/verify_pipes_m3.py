# -*- coding: utf-8 -*-
"""Числовая проверка и схема сверху по фактическим bounds труб -3."""
import json
import os
import re
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(WS, 'Scripts/tmp_m3')
D = json.load(open(os.path.join(WS, 'Saved/pipes_m3_dump.json'), encoding='utf-8'))
L = json.load(open(os.path.join(WS, 'Scripts/layouts/floor_minus3_v3.json'), encoding='utf-8'))
PLAN = []
for plan_file in ('pipes_m3_ref_plan.json', 'pipes_m3_trunk_plan.json'):
    PLAN.extend(json.load(open(os.path.join(TMP, plan_file), encoding='utf-8')))
LP = L['lift']['plan_px']
LW = L['lift']['world']
PX = L['scale_m_per_px'] * 100.0
ROOMS = {r['name']: r for r in L['rooms']}


def w2p(x, y):
    return ((x - LW[0]) / PX + LP[0], (y - LW[1]) / PX + LP[1])


def rect_hit(a, b):
    return not (a[1] < b[0] or a[0] > b[1] or a[3] < b[2] or a[2] > b[3])


def pxbounds(a):
    bb = a['bounds']
    p0 = w2p(bb['min']['x'], bb['min']['y'])
    p1 = w2p(bb['max']['x'], bb['max']['y'])
    return (min(p0[0], p1[0]), max(p0[0], p1[0]),
            min(p0[1], p1[1]), max(p0[1], p1[1]))


outside = []
door_hits = []
door_clearance = []
for a in D:
    if not a.get('bounds') or not a.get('room'):
        continue
    bb = pxbounds(a)
    r = ROOMS[a['room']]
    # Допуск 2 px = 13 см на допуски габаритов/толщину стены.
    if bb[0] < r['x0'] - 2 or bb[1] > r['x1'] + 2 or bb[2] < r['y0'] - 2 or bb[3] > r['y1'] + 2:
        outside.append({'label': a['label'], 'bounds_px': [round(v, 1) for v in bb]})
    for door in L['doors']:
        if a['room'] not in (door['a'], door['b']):
            continue
        if door['axis'] == 'h':
            hard = (door['pos'] - 15.4, door['pos'] + 15.4,
                    door['fixed'] - 2.7, door['fixed'] + 2.7)
            clear = (door['pos'] - 30.8, door['pos'] + 30.8,
                     door['fixed'] - 15.4, door['fixed'] + 15.4)
        else:
            hard = (door['fixed'] - 2.7, door['fixed'] + 2.7,
                    door['pos'] - 15.4, door['pos'] + 15.4)
            clear = (door['fixed'] - 15.4, door['fixed'] + 15.4,
                     door['pos'] - 30.8, door['pos'] + 30.8)
        if rect_hit(bb, hard):
            door_hits.append({'label': a['label'], 'door': door['a'] + '/' + door['b']})
        elif rect_hit(bb, clear):
            door_clearance.append({'label': a['label'], 'door': door['a'] + '/' + door['b']})

fig, ax = plt.subplots(figsize=(13, 12))
for r in L['rooms']:
    ax.add_patch(Rectangle((r['x0'], r['y0']), r['x1'] - r['x0'], r['y1'] - r['y0'],
                           fill=False, ec='#777777', lw=.8))
    ax.text((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2,
            r['name'].replace('Room_', 'R').replace('Corr_', 'C'),
            ha='center', va='center', fontsize=7, color='#999999')
for door in L['doors']:
    if door['axis'] == 'h':
        ax.plot([door['pos'] - 15.4, door['pos'] + 15.4], [door['fixed']] * 2,
                color='#2e9dff', lw=4)
    else:
        ax.plot([door['fixed']] * 2, [door['pos'] - 15.4, door['pos'] + 15.4],
                color='#2e9dff', lw=4)
for a in D:
    if not a.get('bounds'):
        continue
    bb = pxbounds(a)
    z = (a['bounds']['min']['z'] + a['bounds']['max']['z']) / 2
    col = '#e27a24' if z < 820 else '#e6b800'
    if a['kind'] == 'pipe':
        size = a['bounds']['max']
        mn = a['bounds']['min']
        spans = {k: size[k] - mn[k] for k in ('x', 'y', 'z')}
        axis = max(spans, key=spans.get)
        c0 = w2p(mn['x'], mn['y']); c1 = w2p(size['x'], size['y'])
        if axis == 'x':
            y = (c0[1] + c1[1]) / 2
            ax.plot([c0[0], c1[0]], [y, y], color=col, lw=1.5, solid_capstyle='butt')
        elif axis == 'y':
            x = (c0[0] + c1[0]) / 2
            ax.plot([x, x], [c0[1], c1[1]], color=col, lw=1.5, solid_capstyle='butt')
        else:
            ax.plot((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2, 's', ms=4, color=col)
    else:
        ax.add_patch(Rectangle((bb[0], bb[2]), max(bb[1] - bb[0], .8),
                               max(bb[3] - bb[2], .8), fill=False, ec=col, lw=.8))
ax.plot(*L['spawn_px'], marker='*', ms=14, color='#ff40ff')
ax.set_xlim(280, 1240); ax.set_ylim(1080, 0); ax.set_aspect('equal')
ax.set_title('Floor -3 ACTUAL pipe bounds; orange=collectors, yellow=mains, blue=doors')
fig.savefig(os.path.join(TMP, 'pipes_m3_actual.png'), dpi=110)
plt.close(fig)

route_names = set(rt['name'] for rt in PLAN)
present = set()
diameters = []
for a in D:
    m = re.match(r'АМ_Путь_(M3_.+?)_(?:Труба|Фитинг)_', a['label'])
    if m:
        present.add(m.group(1))
    scale = a.get('transform', {}).get('scale', {})
    if a['kind'] == 'pipe':
        mesh = a.get('mesh') or ''
        if 'SM_Pipe04a_' in mesh or 'SM_Pipe04b_' in mesh:
            diameters.append(str(round(scale.get('y', 0) * 150)))
        elif 'SM_Pipe01a_' in mesh or 'SM_Pipe01c_' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 40)))
        elif 'SM_Pipe01b_' in mesh or 'SM_Pipe02a_' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 30)))
        elif 'SM_Pipe02b_' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 20)))
        elif 'SM_Pipe03a_' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 11)))
        else:
            diameters.append(str(round(scale.get('y', 0) * 49.6)))
    else:
        mesh = a.get('mesh') or ''
        if 'SM_Pipe04a_joint' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 150)))
        elif 'SM_Pipe01a_joint' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 40)))
        elif 'SM_Pipe02a_joint' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 30)))
        elif 'SM_Pipe03a_joint' in mesh:
            diameters.append(str(round(scale.get('x', 0) * 11)))
        else:
            diameters.append(str(round(scale.get('x', 0) * 40)))
summary = {
    'actors': len(D),
    'kinds': dict(Counter(a['kind'] for a in D)),
    'meshes': dict(Counter((a.get('mesh') or 'NONE').rsplit('_', 1)[-1] for a in D)),
    'diameters_cm': dict(Counter(diameters)),
    'trunk_actors': sum(a['label'].startswith('АМ_Путь_M3_T_') for a in D),
    'routes_expected': len(PLAN),
    'routes_with_geometry': len(route_names & present),
    'missing_routes': sorted(route_names - present),
    'outside_room': outside,
    'door_intersections': door_hits,
    'door_clearance_warnings': door_clearance,
    'scheme': os.path.join(TMP, 'pipes_m3_actual.png'),
}
json.dump(summary, open(os.path.join(TMP, 'pipes_m3_audit.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
