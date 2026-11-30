# -*- coding: utf-8 -*-
import json, glob, collections, os

data = json.load(open('Saved/veins_preanalysis_2026-11-29.json', encoding='utf-8'))
veins = data['veins']
trace = {}
for path in glob.glob('Saved/vein_floor_trace_result_*.json'):
    for row in json.load(open(path, encoding='utf-8')):
        trace[row['index']] = row['hits']
missing = []
for a in veins:
    if a['kind'] == 'floor':
        hits = trace.get(a['index'])
        if hits is None:
            missing.append(a['label'])
            a['supported'] = False
        else:
            a['supported'] = hits[0] and sum(hits) >= max(2, int(len(hits) * 0.65))

delete, manual_bad = [], []
for a in veins:
    reasons = []
    if not a['supported']:
        reasons.append('unsupported')
    if not a['connected']:
        reasons.append('detached')
    if reasons:
        item = {'ref': a['ref'], 'label': a['label'], 'kind': a['kind'], 'reasons': reasons,
                'location': a['transform']['location'], 'rotation': a['transform']['rotation'],
                'scale': a['transform']['scale'], 'mesh': a['mesh'],
                'supported': a['supported'], 'connected': a['connected'], 'inside': a['inside']}
        if a['manual']:
            manual_bad.append(item)
        else:
            delete.append(item)

stats = collections.defaultdict(collections.Counter)
for a in delete:
    stats[a['label'][1:3]][a['kind'] + ':' + ','.join(a['reasons'])] += 1
result = {'delete': delete, 'manual_bad': manual_bad,
          'stats': {k: dict(v) for k, v in sorted(stats.items())},
          'totals': {'veins': len(veins), 'growth': data['growth_count'],
                     'delete': len(delete), 'manual_bad': len(manual_bad),
                     'missing_traces': len(missing)}}
json.dump(result, open('Saved/veins_cleanup_plan_2026-11-29.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print(json.dumps(result['totals'], ensure_ascii=False))
for room, rows in result['stats'].items():
    print('R' + room, rows)
print('manual_bad', [(a['label'], a['reasons']) for a in manual_bad[:30]])
if missing:
    print('missing', missing[:20])
