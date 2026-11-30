# -*- coding: utf-8 -*-
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'
ROOM = '__ROOM__'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    rows = json.load(open('E:/Games-with-AI/Renova 5.8/Saved/vein_floor_trace_%s.json' % ROOM, 'r'))
    results = []
    for row in rows:
        hits = []
        for p in row['points']:
            try:
                d = call(SCN, 'trace_world', {
                    'start': {'x': p[0], 'y': p[1], 'z': p[2] + 20},
                    'end': {'x': p[0], 'y': p[1], 'z': p[2] - 100}})
                hits.append(d is not None and d <= 45)
            except BaseException:
                hits.append(False)
        results.append({'index': row['index'], 'label': row['label'], 'hits': hits})
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/vein_floor_trace_result_%s.json' % ROOM,
        'content': json.dumps(results, ensure_ascii=False)})
    return {'room': ROOM, 'actors': len(results)}
