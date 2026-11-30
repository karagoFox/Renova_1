# -*- coding: utf-8 -*-
"""Дифф исходной раскладки жил и текущего уровня (правки владельца)."""
import json, glob, math, collections

orig = json.load(open('Saved/veins_original.json', encoding='utf-8'))
cur = {}
for f in glob.glob('Saved/veins_dump_*.json'):
    for a in json.load(open(f, encoding='utf-8')):
        if 'label' in a:
            cur[a['label']] = a
print('original:', len(orig), 'current:', len(cur))

deleted, moved, rescaled, rotated, same, added = [], [], [], [], 0, []
for nm, o in orig.items():
    c = cur.get(nm)
    if not c:
        deleted.append((nm, o))
        continue
    t = c['transform']
    loc, rot, sc = t['location'], t['rotation'], t['scale']
    dist = math.dist((o['x'], o['y'], o['z']), (loc['x'], loc['y'], loc['z']))
    ds = max(abs(o['sx'] - sc['x']), abs(o['sy'] - sc['y']), abs(o['sz'] - sc['z']))
    dr = max(abs(o['pitch'] - rot['pitch']), abs(o['roll'] - rot['roll']),
             abs((o['yaw'] - rot['yaw'] + 180) % 360 - 180))
    flags = []
    if dist > 5:
        moved.append((nm, dist, o, c))
        flags.append('moved')
    if ds > 0.05:
        rescaled.append((nm, o, c))
        flags.append('scaled')
    if dr > 5:
        rotated.append((nm, o, c))
        flags.append('rotated')
    if not flags:
        same += 1
for nm in cur:
    if nm not in orig:
        added.append(nm)

print('unchanged:', same, '| moved:', len(moved), '| rescaled:', len(rescaled),
      '| rotated:', len(rotated), '| deleted:', len(deleted), '| added:', len(added))


def room(nm):
    return nm[1:3]


def kind(nm):
    if '_пот_' in nm:
        return 'ceil'
    if '_стена_' in nm:
        return 'wall'
    return 'floor'


for label, items in (('DELETED', deleted), ('MOVED', moved), ('SCALED', rescaled), ('ROTATED', rotated)):
    agg = collections.Counter((room(nm), kind(nm)) for nm, *_ in items)
    print('\n%s by room/kind:' % label, dict(sorted(agg.items())))

print('\n--- moved samples ---')
for nm, dist, o, c in sorted(moved, key=lambda v: -v[1])[:20]:
    loc = c['transform']['location']
    print('%s d=%.0f  (%.0f,%.0f,%.0f)->(%.0f,%.0f,%.0f)' %
          (nm, dist, o['x'], o['y'], o['z'], loc['x'], loc['y'], loc['z']))

print('\n--- deleted floor/wall/ceil per room ---')
agg = collections.defaultdict(list)
for nm, o in deleted:
    agg[(room(nm), kind(nm))].append(nm)
for k in sorted(agg):
    print(k, len(agg[k]))

print('\n--- added labels ---')
print(added[:40])

print('\n--- rescaled samples ---')
for nm, o, c in rescaled[:12]:
    sc = c['transform']['scale']
    print('%s (%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)' % (nm, o['sx'], o['sy'], o['sz'], sc['x'], sc['y'], sc['z']))

json.dump({'deleted': [nm for nm, _ in deleted],
           'moved': {nm: {'dist': d, 'orig': o, 'cur': c['transform']} for nm, d, o, c in moved},
           'added': added},
          open('Saved/veins_diff.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
