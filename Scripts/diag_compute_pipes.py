# -*- coding: utf-8 -*-
"""Границы АМ_* объектов, вычисленные из конфига (без обращения к редактору)."""
import json

FIT_CROSS = 40.0
ENTRY = 4.0
TEE_SX, TEE_SY, TEE_SZ = 62.1, 41.5, 71.9
ELB_SX, ELB_SY, ELB_SZ, ELB_OPEN = 85.4, 39.6, 81.4, 20.4

cfg = json.load(open('Scripts/pipes_m4_v2_config.json', encoding='utf-8'))

def bboxes_from_wall(w):
    out = []
    diam_cm = w['diam'] * 100
    floor = w['floor']
    sign = 1 if w['inward'] > 0 else -1
    off = w['fixed'] + sign * (diam_cm / 2 + 35)
    s_fit = diam_cm / FIT_CROSS
    tag = w['tag']
    tiers = [floor + t * 100 for t in w['tiers']]
    top_i = len(tiers) - 1
    for ti, z in enumerate(tiers):
        for si, (a0, a1) in enumerate(w['runs']):
            out.append((f"АМ_{tag}_Труба_{ti}_{si}",
                        {'x': (a0, a1), 'y': (off - diam_cm/2, off + diam_cm/2), 'z': (z - diam_cm/2, z + diam_cm/2)},
                        'pipe', tag, ti))
    if w.get('cable'):
        for si, (a0, a1) in enumerate(w['runs']):
            cy = off + sign * 14
            cz = floor + 230
            out.append((f"АМ_{tag}_Кабель_{si}",
                        {'x': (a0, a1), 'y': (cy - 2.5, cy + 2.5), 'z': (cz - 2.5, cz + 2.5)},
                        'cable', tag, 0))
    if not w.get('fittings', True):
        return out
    for ti, z in enumerate(tiers):
        kind = 'elbow' if ti == top_i else 'tee'
        sx, sy, sz = (ELB_SX, ELB_SY, ELB_SZ) if kind == 'elbow' else (TEE_SX, TEE_SY, TEE_SZ)
        cxn = 42.7 if kind == 'elbow' else 31.0
        cx = cxn * s_fit - ENTRY
        z_fit = z - ELB_OPEN * s_fit if kind == 'elbow' else z
        for si, (a0, a1) in enumerate(w['runs']):
            for e, side in ((a0, 'lo'), (a1, 'hi')):
                pos = e - cx if side == 'lo' else e + cx
                out.append((f"АМ_{tag}_Фитинг_{ti}_{side}_{si}",
                            {'x': (pos - sx*s_fit/2, pos + sx*s_fit/2),
                             'y': (off - sy*s_fit/2, off + sy*s_fit/2),
                             'z': (z_fit - sz*s_fit/2, z_fit + sz*s_fit/2)},
                            'fit', tag, ti))
    return out

items = []
for w in cfg['walls']:
    items += bboxes_from_wall(w)
json.dump([{'label': l, 'box': b, 'kind': k, 'wall': t, 'tier': ti} for l, b, k, t, ti in items],
          open('Scripts/diag_pipes_computed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('вычислено объектов:', len(items))
