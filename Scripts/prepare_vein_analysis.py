# -*- coding: utf-8 -*-
import json, math, collections

ROOMS = {
    '01': (-1300, 780, 1420, 2670), '02': (-650, 2240, -390, 710),
    '03': (2850, 4030, -410, 1030), '04': (3860, 4990, 510, 2190),
    '05': (3200, 4070, 1100, 2470), '06': (1150, 3000, 1000, 2480),
    '07': (3400, 4920, 3000, 4190), '08': (4045, 4850, 2495, 5995),
    '09': (2400, 4600, 4150, 5100), '11': (-280, 1880, 4470, 5670),
    '12': (-700, 1190, 2990, 4990), '13': (-980, 990, 2190, 2960),
    '14': (-1220, -320, 880, 2090),
}

veins = json.load(open('Saved/veins_combined_current_2026-11-29.json', encoding='utf-8'))
growth = json.load(open('Saved/growth_current_2026-11-29.json', encoding='utf-8'))
bounds = json.load(open('Scripts/vein_mesh_bounds.json', encoding='utf-8'))
manual = set(json.load(open('Saved/veins_manual_added_labels.json', encoding='utf-8')))
veins = [a for a in veins if a.get('label') and a['label'][1:3] in ROOMS and a.get('mesh')]
growth = [a for a in growth if a.get('label') and a['label'][1:3] in ROOMS]


def forward(rot):
    p = math.radians(rot.get('pitch', 0.0))
    y = math.radians(rot.get('yaw', 0.0))
    return (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))


def dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


for idx, a in enumerate(veins):
    loc, rot, sc = a['transform']['location'], a['transform']['rotation'], a['transform']['scale']
    key = a['mesh'].split('/')[-1].split('.')[0]
    length = bounds.get(key, {'max': {'x': 200.0}})['max']['x'] * sc['x']
    count = max(3, min(18, int(length / 50.0) + 1))
    f = forward(rot)
    p0 = (loc['x'], loc['y'], loc['z'])
    samples = [(p0[0] + f[0] * length * i / (count - 1),
                p0[1] + f[1] * length * i / (count - 1),
                p0[2] + f[2] * length * i / (count - 1)) for i in range(count)]
    room = a['label'][1:3]
    x0, x1, y0, y1 = ROOMS[room]
    if '_Жила_пот' in a['label'] or abs(rot.get('roll', 0.0)) > 150:
        kind = 'ceiling'
        good = sum(abs(p[2] - 500.0) <= 35.0 for p in samples)
        supported = good >= max(2, int(len(samples) * 0.8))
    elif '_Жила_стена' in a['label']:
        kind = 'wall'
        distances = [(abs(p0[0] - x0), 'x0'), (abs(p0[0] - x1), 'x1'),
                     (abs(p0[1] - y0), 'y0'), (abs(p0[1] - y1), 'y1')]
        side = min(distances)[1]
        if side == 'x0':
            good = sum(abs(p[0] - x0) <= 30 for p in samples)
        elif side == 'x1':
            good = sum(abs(p[0] - x1) <= 30 for p in samples)
        elif side == 'y0':
            good = sum(abs(p[1] - y0) <= 30 for p in samples)
        else:
            good = sum(abs(p[1] - y1) <= 30 for p in samples)
        supported = min(distances)[0] <= 35 and good >= max(2, int(len(samples) * 0.8))
    else:
        kind = 'floor'
        supported = None
    a.update({'index': idx, 'kind': kind, 'samples': samples, 'supported': supported,
              'inside': all(x0 - 20 <= p[0] <= x1 + 20 and y0 - 20 <= p[1] <= y1 + 20 for p in samples),
              'manual': a['label'] in manual and '_в2_' not in a['label']})

# Связность с органикой и цепочками других жил.
growth_pts = [(g['transform']['location']['x'], g['transform']['location']['y'], g['transform']['location']['z'])
              for g in growth]
ggrid = collections.defaultdict(list)
gcell = 220.0
for p in growth_pts:
    ggrid[(int(p[0] // gcell), int(p[1] // gcell), int(p[2] // gcell))].append(p)


def near_growth(p, radius):
    c = (int(p[0] // gcell), int(p[1] // gcell), int(p[2] // gcell))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for q in ggrid.get((c[0] + dx, c[1] + dy, c[2] + dz), []):
                    if dist(p, q) <= radius:
                        return True
    return False


parent = list(range(len(veins)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra


anchored = [any(near_growth(p, 220.0) for p in a['samples']) for a in veins]
vgrid = collections.defaultdict(list)
vcell = 100.0
for i, a in enumerate(veins):
    for p in a['samples']:
        c = (int(p[0] // vcell), int(p[1] // vcell), int(p[2] // vcell))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j, q in vgrid.get((c[0] + dx, c[1] + dy, c[2] + dz), []):
                        if j != i and dist(p, q) <= 100.0:
                            union(i, j)
        vgrid[c].append((i, p))
root_anchored = collections.defaultdict(bool)
for i, ok in enumerate(anchored):
    root_anchored[find(i)] = root_anchored[find(i)] or ok
for a in veins:
    a['connected'] = root_anchored[find(a['index'])]

requests = collections.defaultdict(list)
for a in veins:
    if a['kind'] == 'floor':
        requests[a['label'][1:3]].append({'index': a['index'], 'label': a['label'], 'points': a['samples']})

json.dump({'veins': veins, 'growth_count': len(growth)},
          open('Saved/veins_preanalysis_2026-11-29.json', 'w', encoding='utf-8'), ensure_ascii=False)
for room, rows in requests.items():
    json.dump(rows, open('Saved/vein_floor_trace_%s.json' % room, 'w', encoding='utf-8'), ensure_ascii=False)
print('veins', len(veins), 'growth', len(growth))
print('floor requests', {r: len(v) for r, v in sorted(requests.items())})
print('manual', sum(a['manual'] for a in veins), 'anchored', sum(anchored))
