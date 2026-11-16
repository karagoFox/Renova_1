# -*- coding: utf-8 -*-
"""Патч конфига труб по живым данным + офлайн-перепроверка всех конфликтов."""
import json

cfg = json.load(open('Scripts/pipes_m4_v2_config.json', encoding='utf-8'))

DROP = {'01_0', '01_1', '02_0', '07_1', '10_1'}
NEW_RUNS = {
    '02_1': [[1045.0, 1305.0]],
    '03_1': [[2335.0, 2840.0]],
    '04_0': [[4229.0, 4410.0]],
    '04_1': [[4530.0, 4810.0]],
    '07_0': [[3724.0, 4075.0]],
    '08_0': [[4280.0, 4635.0]],
    '08_1': [[4280.0, 4635.0]],
    '10_0': [[1785.0, 2125.0]],
    '11_0': [[875.0, 1655.0]],
    '11_1': [[-59.5, 1655.0]],
    '12_0': [[-410.0, 430.0]],
    '13_0': [[-590.0, -150.0]],
    '13_1': [[-300.0, -50.0]],
    '14_0': [[-335.0, 205.0]],
}

walls_out = []
for w in cfg['walls']:
    if w['tag'] in DROP:
        w2 = dict(w)
        w2['runs'] = []
        w2['fittings'] = False
        w2['cable'] = False
        walls_out.append(w2)
    elif w['tag'] in NEW_RUNS:
        w2 = dict(w)
        w2['runs'] = NEW_RUNS[w['tag']]
        walls_out.append(w2)
    else:
        walls_out.append(w)
cfg['walls'] = walls_out
json.dump(cfg, open('Scripts/pipes_m4_v2_config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('конфиг обновлён: снято стен', sorted(DROP), ', перекроено', len(NEW_RUNS))

# --- офлайн-перепроверка ---
FIT_CROSS = 40.0
ENTRY = 4.0
TEE_SX, TEE_SY, TEE_SZ = 62.1, 41.5, 71.9
ELB_SX, ELB_SY, ELB_SZ, ELB_OPEN = 85.4, 39.6, 81.4, 20.4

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
                        {'x': (a0, a1), 'y': (off - diam_cm/2, off + diam_cm/2), 'z': (z - diam_cm/2, z + diam_cm/2)}, tag))
    if w.get('cable'):
        for si, (a0, a1) in enumerate(w['runs']):
            cy = off + sign * 14
            out.append((f"АМ_{tag}_Кабель_{si}",
                        {'x': (a0, a1), 'y': (cy - 2.5, cy + 2.5), 'z': (floor + 230 - 2.5, floor + 230 + 2.5)}, tag))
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
                             'z': (z_fit - sz*s_fit/2, z_fit + sz*s_fit/2)}, tag))
    return out

items = []
for w in cfg['walls']:
    items += bboxes_from_wall(w)
print('объектов после патча:', len(items))

def ov(a, b):
    dx = min(a['x'][1], b['x'][1]) - max(a['x'][0], b['x'][0])
    dy = min(a['y'][1], b['y'][1]) - max(a['y'][0], b['y'][0])
    dz = min(a['z'][1], b['z'][1]) - max(a['z'][0], b['z'][0])
    return dx * dy * dz if dx > 0 and dy > 0 and dz > 0 else 0.0

def bb(r):
    return {k: (r['min'][k], r['max'][k]) for k in ('x', 'y', 'z')}

lb = [w for w in json.load(open('Scripts/diag_levelborders_live.json', encoding='utf-8'))
      if w['max']['z'] > -200 and w['min']['z'] < 700]
kt = [k for k in json.load(open('Scripts/diag_ktubes_live.json', encoding='utf-8'))
      if k['max']['z'] > -200 and k['min']['z'] < 700]
doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8')) if d['min']['z'] < 700]
shaft = json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8'))[0]
host = {w['tag']: w['fixed'] for w in cfg['walls']}

bad = 0
for wl in lb:
    wb = bb(wl)
    xlong = (wb['x'][1]-wb['x'][0]) > (wb['y'][1]-wb['y'][0])
    wc_y = (wb['y'][0]+wb['y'][1])/2
    for lab, pb, tag in items:
        if ov(pb, wb) > 2e4:
            t = host.get(tag)
            if xlong and t is not None and abs(wc_y - t) < 60:
                continue
            print('СТЕНА:', lab, '×', wl['label']); bad += 1
for k in kt:
    kb = bb(k)
    for lab, pb, tag in items:
        if ov(pb, kb) > 1e4:
            print('КТРУБА:', lab, '×', k['label']); bad += 1
for d in doors:
    db = bb(d)
    db2 = {'x': (db['x'][0]-140, db['x'][1]+140), 'y': (db['y'][0]-140, db['y'][1]+140), 'z': db['z']}
    for lab, pb, tag in items:
        if '_BP' in d['label'] and ov(pb, db2) > 1e4:
            print('ДВЕРЬ BP:', lab, '×', d['label']); bad += 1
# шахта в плане (z игнорируем)
sb = bb(shaft)
for lab, pb, tag in items:
    plan = {'x': pb['x'], 'y': pb['y'], 'z': (sb['z'][0], sb['z'][1])}
    if ov(plan, sb) > 1e4:
        print('ШАХТА(план):', lab); bad += 1
# фитинги соседних трасс
fits = [(lab, pb) for lab, pb, tag in items if 'Фитинг' in lab]
for i in range(len(fits)):
    for j in range(i+1, len(fits)):
        a, b = fits[i], fits[j]
        if a[0].split('_Фитинг')[0] == b[0].split('_Фитинг')[0]:
            continue
        if ov(a[1], b[1]) > 1e4:
            print('ФИТИНГИ:', a[0], '×', b[0]); bad += 1
print('конфликтов после патча:', bad)
