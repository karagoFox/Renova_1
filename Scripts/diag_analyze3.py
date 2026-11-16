# -*- coding: utf-8 -*-
"""Финальный анализ по ЖИВЫМ данным: стены, К-трубы, двери, шахта."""
import json

ZMIN, ZMAX = -200, 700
pipes = [p for p in json.load(open('Scripts/diag_pipes_computed.json', encoding='utf-8'))
         if p['box']['z'][0] < ZMAX]
walls = [w for w in json.load(open('Scripts/diag_levelborders_live.json', encoding='utf-8'))
         if w['max']['z'] > ZMIN and w['min']['z'] < ZMAX]
ktubes = [k for k in json.load(open('Scripts/diag_ktubes_live.json', encoding='utf-8'))
          if k['max']['z'] > ZMIN and k['min']['z'] < ZMAX]
doors = [d for d in json.load(open('Scripts/diag_doors_bounds.json', encoding='utf-8'))
         if d['min']['z'] < ZMAX]
shaft = json.load(open('Scripts/diag_shaft_bounds.json', encoding='utf-8'))[0]
cfg = json.load(open('Scripts/pipes_m4_v2_config.json', encoding='utf-8'))
host = {w['tag']: w['fixed'] for w in cfg['walls']}

def ov(a, b):
    dx = min(a['x'][1], b['x'][1]) - max(a['x'][0], b['x'][0])
    dy = min(a['y'][1], b['y'][1]) - max(a['y'][0], b['y'][0])
    dz = min(a['z'][1], b['z'][1]) - max(a['z'][0], b['z'][0])
    return dx * dy * dz if dx > 0 and dy > 0 and dz > 0 else 0.0

def bb(r):
    return {k: (r['min'][k], r['max'][k]) for k in ('x', 'y', 'z')}

print(f'труб: {len(pipes)}, стен −4: {len(walls)}, К-труб −4: {len(ktubes)}, дверей −4: {len(doors)}')

print('\n=== A. сквозняк через стены (host исключены) ===')
for wl in walls:
    wb = bb(wl)
    wc_y = (wb['y'][0]+wb['y'][1])/2
    wc_x = (wb['x'][0]+wb['x'][1])/2
    xlong = (wb['x'][1]-wb['x'][0]) > (wb['y'][1]-wb['y'][0])
    for p in pipes:
        v = ov(p['box'], wb)
        if v <= 2e4:
            continue
        t = host.get(p['wall'])
        if t is not None and xlong and abs(wc_y - t) < 60:
            continue  # host-стена
        print(f"  {v/1e6:5.2f} м³  {p['label']:26s} × {wl['label']}  y[{wc_y:.0f}] x[{wb['x'][0]:.0f},{wb['x'][1]:.0f}]")

print('\n=== B. трубы × К-трубы (план и высота) ===')
for k in ktubes:
    kb = bb(k)
    for p in pipes:
        v = ov(p['box'], kb)
        if v > 1e4:
            print(f"  {v/1e6:5.2f} м³  {p['label']:26s} × {k['label']}")

print('\n=== C. дверные BP (отступ <1.4 м по плану) ===')
for d in doors:
    if '_BP' not in d['label']:
        continue
    db = bb(d)
    db2 = {'x': (db['x'][0]-140, db['x'][1]+140), 'y': (db['y'][0]-140, db['y'][1]+140), 'z': db['z']}
    for p in pipes:
        if ov(p['box'], db) > 1e4:
            print(f"  ПЕРЕСЕЧЕНИЕ  {p['label']:26s} × {d['label']}")
        elif ov(p['box'], db2) > 1e4:
            print(f"  <1.4м        {p['label']:26s} × {d['label']}")

print('\n=== D. шахта в плане +1 м ===')
sb = bb(shaft)
sb2 = {'x': (sb['x'][0]-100, sb['x'][1]+100), 'y': (sb['y'][0]-100, sb['y'][1]+100), 'z': sb['z']}
for p in pipes:
    if ov(p['box'], sb2) > 1e4:
        v = ov(p['box'], sb)
        print(f"  {'ПЕРЕСЕЧЕНИЕ' if v > 1e4 else 'в зоне+1м '}  {p['label']}")

print('\n=== E. соседние трассы < 60 см между осями (двойные перегородки) ===')
pl = [p for p in pipes if p['kind'] == 'pipe' and p['tier'] == 0]
for i in range(len(pl)):
    for j in range(i+1, len(pl)):
        a, b = pl[i], pl[j]
        if a['wall'] == b['wall']:
            continue
        ay = (a['box']['y'][0]+a['box']['y'][1])/2
        by = (b['box']['y'][0]+b['box']['y'][1])/2
        if abs(ay-by) < 60:
            xo = min(a['box']['x'][1], b['box']['x'][1]) - max(a['box']['x'][0], b['box']['x'][0])
            if xo > 0:
                print(f"  оси {ay:.0f}/{by:.0f}  {a['label']:22s} × {b['label']}  перекр. x {xo:.0f} см")

print('\n=== F. стены для ручных проверок позиций ===')
for tag in ('04_0', '12_0'):
    t = host[tag]
    near = [wl['label'] for wl in walls if abs((bb(wl)['y'][0]+bb(wl)['y'][1])/2 - t) < 150]
    print(f"  {tag} fixed={t}: рядом {near}")
for wl in walls:
    wb = bb(wl)
    if wb['x'][0] < 4300 and wb['x'][1] > 4100 and 800 < (wb['y'][0]+wb['y'][1])/2 < 1100:
        print(f"  LB у 04_0: {wl['label']} x[{wb['x'][0]:.0f},{wb['x'][1]:.0f}] y[{wb['y'][0]:.0f},{wb['y'][1]:.0f}] z[{wb['z'][0]:.0f},{wb['z'][1]:.0f}]")
