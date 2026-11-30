# -*- coding: utf-8 -*-
import json, math, collections

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'
ROOMS = {
    '01': (-1300, 780, 1420, 2670), '02': (-650, 2240, -390, 710),
    '03': (2850, 4030, -410, 1030), '04': (3860, 4990, 510, 2190),
    '05': (3200, 4070, 1100, 2470), '06': (1150, 3000, 1000, 2480),
    '07': (3400, 4920, 3000, 4190), '08': (4045, 4850, 2495, 5995),
    '09': (2400, 4600, 4150, 5100), '11': (-280, 1880, 4470, 5670),
    '12': (-700, 1190, 2990, 4990), '13': (-980, 990, 2190, 2960),
    '14': (-1220, -320, 880, 2090),
}


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    data = json.load(open('E:/Games-with-AI/Renova 5.8/Saved/veins_growth_current_2026-11-29.json', encoding='utf-8'))
    bounds = json.load(open('E:/Games-with-AI/Renova 5.8/Scripts/vein_mesh_bounds.json', encoding='utf-8'))
    manual = set(json.load(open('E:/Games-with-AI/Renova 5.8/Saved/veins_manual_added_labels.json', encoding='utf-8')))
    veins = [a for a in data['veins'] if a.get('label') and a['label'][1:3] in ROOMS and a.get('mesh')]
    growth = [a for a in data['growth'] if a.get('label') and a['label'][1:3] in ROOMS]

    def forward(rot):
        p = math.radians(rot.get('pitch', 0.0))
        y = math.radians(rot.get('yaw', 0.0))
        return (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))

    def dist(a, b):
        return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)

    for a in veins:
        loc = a['transform']['location']
        rot = a['transform']['rotation']
        sc = a['transform']['scale']
        key = a['mesh'].split('/')[-1].split('.')[0]
        b = bounds.get(key)
        length = (b['max']['x'] if b else 200.0) * sc['x']
        count = max(3, min(18, int(length / 50.0) + 1))
        f = forward(rot)
        p0 = (loc['x'], loc['y'], loc['z'])
        a['samples'] = [(p0[0] + f[0] * length * i / (count - 1),
                         p0[1] + f[1] * length * i / (count - 1),
                         p0[2] + f[2] * length * i / (count - 1)) for i in range(count)]
        room = a['label'][1:3]
        x0, x1, y0, y1 = ROOMS[room]
        if '_Жила_пот' in a['label'] or abs(rot.get('roll', 0.0)) > 150:
            a['kind'] = 'ceiling'
            good = sum(abs(p[2] - 500.0) <= 35.0 for p in a['samples'])
            a['supported'] = good >= max(2, int(len(a['samples']) * 0.8))
        elif '_Жила_стена' in a['label']:
            a['kind'] = 'wall'
            distances = [(abs(p0[0] - x0), 'x0'), (abs(p0[0] - x1), 'x1'),
                         (abs(p0[1] - y0), 'y0'), (abs(p0[1] - y1), 'y1')]
            side = min(distances)[1]
            if side == 'x0':
                good = sum(abs(p[0] - x0) <= 30 for p in a['samples'])
            elif side == 'x1':
                good = sum(abs(p[0] - x1) <= 30 for p in a['samples'])
            elif side == 'y0':
                good = sum(abs(p[1] - y0) <= 30 for p in a['samples'])
            else:
                good = sum(abs(p[1] - y1) <= 30 for p in a['samples'])
            a['supported'] = min(distances)[0] <= 35 and good >= max(2, int(len(a['samples']) * 0.8))
        else:
            a['kind'] = 'floor'
            hits = []
            for p in a['samples']:
                try:
                    d = call(SCN, 'trace_world', {
                        'start': {'x': p[0], 'y': p[1], 'z': p[2] + 20},
                        'end': {'x': p[0], 'y': p[1], 'z': p[2] - 100}})
                    hits.append(d is not None and d <= 45)
                except BaseException:
                    hits.append(False)
            a['supported'] = hits and hits[0] and sum(hits) >= max(2, int(len(hits) * 0.65))
        x0, x1, y0, y1 = ROOMS[a['label'][1:3]]
        a['inside'] = all(x0 - 20 <= p[0] <= x1 + 20 and y0 - 20 <= p[1] <= y1 + 20 for p in a['samples'])

    # Привязка к органике: ближайшие точки роста в пространственной сетке.
    growth_pts = []
    for g in growth:
        t = g['transform']['location']
        growth_pts.append((t['x'], t['y'], t['z']))
    grid = collections.defaultdict(list)
    cell = 220.0
    for p in growth_pts:
        grid[(int(p[0] // cell), int(p[1] // cell), int(p[2] // cell))].append(p)

    def near_growth(p, radius):
        c = (int(p[0] // cell), int(p[1] // cell), int(p[2] // cell))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), []):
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
    roots = collections.defaultdict(bool)
    for i, ok in enumerate(anchored):
        roots[find(i)] = roots[find(i)] or ok
    for i, a in enumerate(veins):
        a['connected'] = roots[find(i)]

    delete, manual_bad = [], []
    for a in veins:
        reasons = []
        if not a['inside']:
            reasons.append('outside')
        if not a['supported']:
            reasons.append('unsupported')
        if not a['connected']:
            reasons.append('detached')
        is_manual = a['label'] in manual and '_в2_' not in a['label']
        if reasons:
            item = {'ref': a['ref'], 'label': a['label'], 'kind': a['kind'],
                    'reasons': reasons, 'location': a['transform']['location'],
                    'mesh': a['mesh']}
            if is_manual:
                manual_bad.append(item)
            else:
                delete.append(item)

    stats = collections.defaultdict(lambda: collections.Counter())
    for a in delete:
        stats[a['label'][1:3]][a['kind'] + ':' + ','.join(a['reasons'])] += 1
    result = {'delete': delete, 'manual_bad': manual_bad,
              'stats': {k: dict(v) for k, v in sorted(stats.items())},
              'totals': {'veins': len(veins), 'growth': len(growth),
                         'delete': len(delete), 'manual_bad': len(manual_bad)}}
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/veins_cleanup_plan_2026-11-29.json',
        'content': json.dumps(result, ensure_ascii=False)})
    return result['totals']
