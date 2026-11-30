# -*- coding: utf-8 -*-
"""Проверка минимальных расстояний между центральными линиями разных трасс -3."""
import json
import os
import numpy as np

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(WS, 'Scripts/tmp_m3')
routes = []
for filename in ('pipes_m3_ref_plan.json', 'pipes_m3_trunk_plan.json'):
    routes.extend(json.load(open(os.path.join(TMP, filename), encoding='utf-8')))


def segment_distance(p1, q1, p2, q2):
    """Минимальное расстояние между двумя отрезками в 3D."""
    p1, q1, p2, q2 = map(np.asarray, (p1, q1, p2, q2))
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = float(d1 @ d1), float(d2 @ d2), float(d2 @ r)
    if a <= 1e-8 and e <= 1e-8:
        return float(np.linalg.norm(r))
    if a <= 1e-8:
        s = 0.0
        t = min(1.0, max(0.0, f / e))
    else:
        c = float(d1 @ r)
        if e <= 1e-8:
            t = 0.0
            s = min(1.0, max(0.0, -c / a))
        else:
            b = float(d1 @ d2)
            denom = a * e - b * b
            s = min(1.0, max(0.0, (b * f - c * e) / denom)) if denom else 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t = 0.0
                s = min(1.0, max(0.0, -c / a))
            elif t > 1.0:
                t = 1.0
                s = min(1.0, max(0.0, (b - c) / a))
    return float(np.linalg.norm(p1 + d1 * s - (p2 + d2 * t)))


hits = []
for i, first in enumerate(routes):
    a_points = [np.array([p['x'], p['y'], p['z']]) for p in first['points']]
    for second in routes[i + 1:]:
        if first['name'].rsplit('_L', 1)[0] == second['name'].rsplit('_L', 1)[0]:
            # Ярусы одного маршрута проверяем тоже: они не должны сливаться.
            pass
        b_points = [np.array([p['x'], p['y'], p['z']]) for p in second['points']]
        best = (1e9, None, None)
        for ai in range(len(a_points) - 1):
            for bi in range(len(b_points) - 1):
                distance = segment_distance(a_points[ai], a_points[ai + 1],
                                            b_points[bi], b_points[bi + 1])
                if distance < best[0]:
                    best = (distance, ai, bi)
        required = (first['diameter'] + second['diameter']) / 2
        if best[0] < required * 0.98:
            hits.append({'a': first['name'], 'b': second['name'],
                         'distance_cm': round(best[0], 1),
                         'required_cm': round(required, 1),
                         'legs': [best[1] + 1, best[2] + 1]})
hits.sort(key=lambda h: h['distance_cm'] / h['required_cm'])
out = os.path.join(TMP, 'pipes_m3_centerline_collisions.json')
json.dump(hits, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({'collision_pairs': len(hits), 'first': hits[:40], 'report': out},
                 ensure_ascii=False, indent=2))
