# -*- coding: utf-8 -*-
"""Список примитивов-заглушек на -4 с трансформами (детали + лестницы + двери)."""
import json
from collections import defaultdict

d = json.load(open('Scripts/level_dump_full_2026-11-15_after_network_v3.json', encoding='utf-8'))['actors']

TARGET_FOLDERS_PREFIX = ('Details/', 'Blockout/Room_06', 'Blockout/Room_08', 'Blockout/Doors')
SKIP = ('Вода', 'Настил', 'Решетка', 'Boolean')

rows = []
for a in d:
    f = a['folder']
    if not f.startswith(TARGET_FOLDERS_PREFIX):
        continue
    lab = a['label']
    if any(s in lab for s in SKIP):
        continue
    # размер примитива = scale*100 (базовый куб/цилиндр 100 см)
    sx, sy, sz = a['scale']
    rows.append({
        'label': lab, 'folder': f, 'loc': a['loc'], 'rot': a['rot'], 'scale': a['scale'],
        'size': [round(sx * 100, 1), round(sy * 100, 1), round(sz * 100, 1)],
    })
rows.sort(key=lambda r: (r['folder'], r['label']))
json.dump(rows, open('Scripts/replace_targets.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
byf = defaultdict(list)
for r in rows:
    byf[r['folder']].append(r)
for f in sorted(byf):
    print(f, len(byf[f]))
    for r in byf[f]:
        print('   ', r['label'], 'size', r['size'], 'loc', r['loc'], 'rot', r['rot'])
