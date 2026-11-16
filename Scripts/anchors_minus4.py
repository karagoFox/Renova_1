# -*- coding: utf-8 -*-
import json
from collections import defaultdict

b = json.load(open('Scripts/level_dump_full_2026-11-15_after_pipes_fix.json', encoding='utf-8'))['actors']

def rect(x):
    lx, ly, lz = x['loc']
    sx, sy, sz = [v * 100 for v in x['scale']]
    yaw = x['rot'][1] % 180
    if abs(yaw - 90) < 1:
        sx, sy = sy, sx
    return (round(lx - sx / 2), round(ly - sy / 2), round(sx), round(sy))

print('== ДВЕРИ ==')
doors = sorted([x for x in b if x['label'].startswith('Дверь_')], key=lambda d: d['label'])
for x in doors:
    print('  %-36s loc=(%.0f, %.0f, %.0f)' % (x['label'][:34], x['loc'][0], x['loc'][1], x['loc'][2]))

print('== ВОДА (-4) ==')
for x in b:
    if 'Вода' in x['label'] and 50 <= x['loc'][2] <= 600 and not x['folder'].startswith(('Structures_M', 'System_M', 'Growth_M', 'Blockout_M')):
        print('  %-26s rect=%s' % (x['label'][:24], rect(x)))

print('== ОБОРУДОВАНИЕ (группы) ==')
g = defaultdict(list)
for x in b:
    if x['label'].startswith(('К01', 'К03', 'К06', 'К08', 'К10', 'К11', 'К12')) and \
       x['folder'].split('/')[0] in ('System', 'Details') and \
       -200 <= x['loc'][2] <= 700 and not x['folder'].startswith('System_M'):
        g[x['label'][:4]].append((x['label'], round(x['loc'][0]), round(x['loc'][1]), round(x['loc'][2])))
for k in sorted(g):
    xs = [p[1] for p in g[k]]
    ys = [p[2] for p in g[k]]
    print('  %s: n=%d x %d..%d y %d..%d' % (k, len(g[k]), min(xs), max(xs), min(ys), max(ys)))
    for p in g[k][:8]:
        print('      %s %s %s %s' % p)
