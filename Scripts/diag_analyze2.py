# -*- coding: utf-8 -*-
"""Проверка труб × стены LevelBorder (сквозняк) + координаты дверей/шахты для резки."""
import json

ZMAX = 700
pipes = [p for p in json.load(open('Scripts/diag_pipes_computed.json', encoding='utf-8'))
         if p['box']['z'][0] < ZMAX]
dump = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8'))
         if d['min']['z'] < ZMAX]

def overlap_vol(a, b):
    dx = min(a['x'][1], b['x'][1]) - max(a['x'][0], b['x'][0])
    dy = min(a['y'][1], b['y'][1]) - max(a['y'][0], b['y'][0])
    dz = min(a['z'][1], b['z'][1]) - max(a['z'][0], b['z'][0])
    return dx * dy * dz if dx > 0 and dy > 0 and dz > 0 else 0.0

def bbox_of(row):
    return {k: (row['min'][k], row['max'][k]) for k in ('x', 'y', 'z')}

# стены −4: LevelBorder*
print('=== трубы × LevelBorder (сквозняк; host-стены исключены) ===')
walls = []
for a in dump:
    if not a.get('label', '').startswith('LevelBorder'):
        continue
    x, y, z = a['loc']
    sx, sy, sz = (v * 100 for v in a['scale'])
    if z + sz / 2 < -200 or z - sz / 2 > ZMAX:
        continue
    walls.append((a['label'], {'x': (x - sx/2, x + sx/2), 'y': (y - sy/2, y + sy/2), 'z': (z - sz/2, z + sz/2)}))
print('стен LevelBorder −4:', len(walls))
cfg = json.load(open('Scripts/pipes_m4_v2_config.json', encoding='utf-8'))
host = {w['tag']: (w['fixed'], w['axis']) for w in cfg['walls']}
for lab, wb in walls:
    horiz = 'x' if (wb['x'][1]-wb['x'][0]) > (wb['y'][1]-wb['y'][0]) else 'y'
    for p in pipes:
        v = overlap_vol(p['box'], wb)
        if v <= 2e4:
            continue
        # host-стена: параллельна трассе и лежит на её линии fixed
        t, ax = host.get(p['wall'], (None, None))
        if ax == 'x' and horiz == 'x' and t is not None and abs(((wb['y'][0]+wb['y'][1])/2) - t) < 60:
            continue
        print(f"  {v/1e6:5.2f} м³  {p['label']:26s} × {lab}")

print('\n=== двери −4: группы и координаты (для резки) ===')
groups = {}
for d in doors:
    key = d['label'].rsplit('_', 1)[0]
    groups.setdefault(key, []).append(d)
for key, ds in sorted(groups.items()):
    xs = [d['min']['x'] for d in ds] + [d['max']['x'] for d in ds]
    ys = [d['min']['y'] for d in ds] + [d['max']['y'] for d in ds]
    zs = [d['min']['z'] for d in ds] + [d['max']['z'] for d in ds]
    is_bp = any('_BP' in d['label'] for d in ds)
    print(f"  {key:28s} x[{min(xs):7.0f},{max(xs):7.0f}] y[{min(ys):7.0f},{max(ys):7.0f}] z[{min(zs):5.0f},{max(zs):5.0f}]{'  BP!' if is_bp else ''}")

print('\n=== шахта (план) ===')
for s in json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8')):
    print(f"  {s['label']}: x[{s['min']['x']},{s['max']['x']}] y[{s['min']['y']},{s['max']['y']}]")
