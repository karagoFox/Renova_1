# -*- coding: utf-8 -*-
"""Дамп всех жил -4: label, transform, mesh. Батчами по 250."""
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'

BATCH_START = 0
BATCH_END = 99999


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    refs = call(SCN, 'find_actors', {'name': 'Жила', 'tag': '', 'collision_channels': []})
    out = []
    for i, a in enumerate(refs):
        if i < BATCH_START or i > BATCH_END:
            continue
        rp = a['refPath'] if isinstance(a, dict) else a
        try:
            label = call(ACT, 'get_label', {'actor': {'refPath': rp}})
            tr = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
            mesh = ''
            comps = call(ACT, 'get_components', {'actor': {'refPath': rp}})
            for c in comps or []:
                crp = c.get('refPath') if isinstance(c, dict) else c
                if 'StaticMeshComponent' not in str(crp):
                    continue
                try:
                    props = call(OBJ, 'get_properties', {'instance': {'refPath': crp},
                                                         'properties': ['StaticMesh']})
                    if isinstance(props, str):
                        props = json.loads(props)
                    sm = props.get('StaticMesh')
                    if sm:
                        mesh = str(sm.get('refPath') if isinstance(sm, dict) else sm)
                except BaseException:
                    pass
                break
            out.append({'ref': rp, 'label': label, 'mesh': mesh, 'transform': tr})
        except BaseException as e:
            out.append({'ref': rp, 'error': str(e)[:150]})
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/veins_dump_%d.json' % BATCH_START,
        'content': json.dumps(out, ensure_ascii=False)})
    return {'total': len(refs), 'scanned': len(out)}
