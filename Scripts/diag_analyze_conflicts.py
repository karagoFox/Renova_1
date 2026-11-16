# -*- coding: utf-8 -*-
"""Анализ конфликтов труб −4: двери, шахта, стены-кубы, перекрёстки."""
import json

ZMAX = 700  # верхняя граница полосы этажа −4

pipes = json.load(open('Scripts/diag_pipes_computed.json', encoding='utf-8'))
pipes = [p for p in pipes if p['box']['z'][0] < ZMAX]
print('трубных объектов −4:', len(pipes))

def overlap_vol(a, b):
    dx = min(a['x'][1], b['x'][1]) - max(a['x'][0], b['x'][0])
    dy = min(a['y'][1], b['y'][1]) - max(a['y'][0], b['y'][0])
    dz = min(a['z'][1], b['z'][1]) - max(a['z'][0], b['z'][0])
    return dx * dy * dz if dx > 0 and dy > 0 and dz > 0 else 0.0

def bbox_of(row):
    return {k: (row['min'][k], row['max'][k]) for k in ('x', 'y', 'z')}

doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8'))
         if d['min']['z'] < ZMAX]
shafts = json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8'))
dump = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))

print(f'\n=== 1. трубы × двери (пересечение или <1 м) ===  дверей −4: {len(doors)}')
seen = set()
for d in doors:
    db = bbox_of(d)
    db2 = {'x': (db['x'][0]-100, db['x'][1]+100), 'y': (db['y'][0]-100, db['y'][1]+100), 'z': db['z']}
    for p in pipes:
        v = overlap_vol(p['box'], db)
        key = (p['wall'], d['label'].rsplit('_', 1)[0])
        if v > 1e4:
            print(f"  ПЕРЕСЕЧЕНИЕ {v/1e6:5.2f} м³  {p['label']:26s} × {d['label']}")
            seen.add(key)
        elif key not in seen and overlap_vol(p['box'], db2) > 1e4:
            print(f"  близко (<1м)    {p['label']:26s} × {d['label']}")

print('\n=== 2. трубы × шахта лифта ===')
for s in shafts:
    sb = bbox_of(s)
    sb2 = {'x': (sb['x'][0]-100, sb['x'][1]+100), 'y': (sb['y'][0]-100, sb['y'][1]+100), 'z': sb['z']}
    for p in pipes:
        v = overlap_vol(p['box'], sb)
        if v > 1e4:
            print(f"  ПЕРЕСЕЧЕНИЕ {v/1e6:5.2f} м³  {p['label']:26s} × {s['label']}")
        elif overlap_vol(p['box'], sb2) > 1e4:
            print(f"  над шахтой      {p['label']:26s}")

print('\n=== 3. трубы × стены-кубы Structures (сквозняк) ===')
walls = []
for a in dump:
    if a.get('folder') != 'Structures' or 'Cube' not in a.get('label', ''):
        continue
    x, y, z = a['loc']
    sx, sy, sz = (v * 100 for v in a['scale'])
    if z + sz / 2 < -200 or z - sz / 2 > ZMAX:
        continue
    b = {'x': (x - sx/2, x + sx/2), 'y': (y - sy/2, y + sy/2), 'z': (z - sz/2, z + sz/2)}
    dims = sorted((sx, sy, sz))
    walls.append((a['label'], b, dims))
print(f'кубов Structures в полосе −4: {len(walls)}')
for lab, wb, dims in walls:
    thin = dims[0] < 80 and dims[1] > 250  # стена: тонкая и длинная
    if not thin:
        continue
    for p in pipes:
        v = overlap_vol(p['box'], wb)
        if v > 2e4:
            print(f"  {v/1e6:5.2f} м³  {p['label']:26s} × {lab}  dims={ [round(d) for d in dims] }")

print('\n=== 4. перекрёстки моих трасс (все пары, любые ярусы) ===')
for i in range(len(pipes)):
    for j in range(i+1, len(pipes)):
        a, b = pipes[i], pipes[j]
        if a['wall'] == b['wall']:
            continue
        v = overlap_vol(a['box'], b['box'])
        if v > 1e4:
            print(f"  {v/1e6:5.2f} м³  {a['label']:24s} × {b['label']}")

print('\n=== 5. мои трубы × её трубы (перпендикулярные К-трубы дампа, z>150) ===')
hers = []
for a in dump:
    lab = a.get('label', '')
    if 'Труба' not in lab or lab.startswith('АМ_'):
        continue
    x, y, z = a['loc']
    rot = a.get('rot', [0, 0, 0])
    pitch = rot[0]
    if abs(pitch - 90) < 5:      # горизонтальная, ось после поворота — из scale
        L = a['scale'][2] * 100
        r = a['scale'][0] * 50
        if abs(rot[2]) < 5:      # вдоль X
            b = {'x': (x - L/2, x + L/2), 'y': (y - r, y + r), 'z': (z - r, z + r)}
        else:                    # вдоль Y
            b = {'x': (x - r, x + r), 'y': (y - L/2, y + L/2), 'z': (z - r, z + r)}
    elif abs(pitch) < 5:         # вертикальная
        L = a['scale'][2] * 100
        r = a['scale'][0] * 50
        b = {'x': (x - r, x + r), 'y': (y - r, y + r), 'z': (z - L/2, z + L/2)}
    else:
        continue
    if b['z'][1] < 150:
        continue
    hers.append((lab, b))
print(f'её труб в полосе z>150: {len(hers)}')
for lab, hb in hers:
    for p in pipes:
        v = overlap_vol(p['box'], hb)
        if v > 1e4:
            print(f"  {v/1e6:5.2f} м³  {p['label']:24s} × {lab}")
