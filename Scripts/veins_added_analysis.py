# -*- coding: utf-8 -*-
"""Анализ вручную ДОБАВЛЕННЫХ владельцем жил (65) и удалённых:
позиции, меши, масштаб, связь в цепочки и с кластерами наростов."""
import json, glob, math, collections

orig = json.load(open('Saved/veins_original.json', encoding='utf-8'))
cur = {}
for f in glob.glob('Saved/veins_dump_*.json'):
    for a in json.load(open(f, encoding='utf-8')):
        if 'label' in a:
            cur[a['label']] = a
added = [nm for nm in cur if nm not in orig]


def room(nm):
    return nm[1:3]


byroom = collections.defaultdict(list)
for nm in added:
    byroom[room(nm)].append(nm)

for r in sorted(byroom):
    print('\n=== R%s: %d added ===' % (r, len(byroom[r])))
    for nm in sorted(byroom[r]):
        a = cur[nm]
        t = a['transform']
        loc, rot, sc = t['location'], t['rotation'], t['scale']
        mesh = a['mesh'].split('/')[-1].split('.')[0]
        print('%s mesh=%s pos=(%.0f,%.0f,%.0f) rot=(p%.0f,y%.0f,r%.0f) sc=(%.2f,%.2f,%.2f)' %
              (nm, mesh, loc['x'], loc['y'], loc['z'], rot['pitch'], rot['yaw'], rot['roll'],
               sc['x'], sc['y'], sc['z']))

# статистика мешей у добавленных vs всех
c_add = collections.Counter(cur[nm]['mesh'].split('/')[-1].split('.')[0] for nm in added)
c_all = collections.Counter(a['mesh'].split('/')[-1].split('.')[0] for a in cur.values())
print('\nadded meshes:', dict(c_add))
print('all meshes:', dict(c_all))

# масштаб добавленных
scs = [cur[nm]['transform']['scale']['x'] for nm in added]
if scs:
    print('added scale x: min %.2f max %.2f mean %.2f' % (min(scs), max(scs), sum(scs) / len(scs)))
