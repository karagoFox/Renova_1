# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict

def meshpath(a):
    m = a.get('mesh')
    if not m:
        return None
    try:
        return json.loads(m)['staticMesh']['refPath']
    except Exception:
        return None

acts = []
for c in ('M01', 'M02', 'M03', 'M04'):
    acts += json.load(open(f'dump_chunks_2026-11-15/out_mesh/{c}.json', encoding='utf-8'))['actors']

def kind(a):
    m = meshpath(a)
    if not m:
        return 'none'
    if 'PipesKit' in m:
        return 'kit'
    if 'Fab/' in m:
        return 'fab'
    if '/Engine/' in m:
        return 'engine'
    if 'MY_Content' in m:
        return 'my_content'
    return 'other'

print('всего:', len(acts))
print(Counter(kind(a) for a in acts))
eng = [a for a in acts if kind(a) == 'engine']
byf = defaultdict(list)
for a in eng:
    byf[a['folder']].append(a)
lines = []
for f in sorted(byf):
    lines.append(f'{f} ({len(byf[f])})')
    for k, v in Counter(meshpath(a).split('/')[-1] for a in byf[f]).most_common(10):
        lines.append(f'    {v}x {k}')
    for k, v in Counter(a['label'] for a in byf[f]).most_common(12):
        lines.append(f'      {v}x {k}')
open('Scripts/prims_summary.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('engine:', len(eng))
