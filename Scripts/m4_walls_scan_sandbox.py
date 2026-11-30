# -*- coding: utf-8 -*-
"""Скан стен/колонн для сеточной расстановки светильников -4.
Только Wall/Pillar/Column/Block (+ рус. Стена/Колонна) в имени актора или меша,
без WorldGridMaterial. Пишет Saved/m4_walls_scan.json."""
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

    patterns = ['Wall', 'Pillar', 'Column', 'Block', 'Стена', 'Колонна', 'LevelBorder']
    seen = {}
    for p in patterns:
        try:
            found = call(SCN, 'find_actors', {'name': p, 'tag': '', 'collision_channels': []})
        except Exception:
            found = []
        for a in found or []:
            rp = a.get('refPath') if isinstance(a, dict) else a
            if rp:
                seen[rp] = True
    refs = sorted(seen.keys())

    out = []
    for i, rp in enumerate(refs):
        if i < BATCH_START or i > BATCH_END:
            continue
        try:
            tr = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
            label = call(ACT, 'get_label', {'actor': {'refPath': rp}})
            mesh_path = ''
            mats = []
            comps = call(ACT, 'get_components', {'actor': {'refPath': rp}})
            for c in comps or []:
                crp = c.get('refPath') if isinstance(c, dict) else c
                if 'StaticMeshComponent' not in str(crp):
                    continue
                try:
                    props = call(OBJ, 'get_properties', {'instance': {'refPath': crp},
                                                         'properties': ['StaticMesh', 'OverrideMaterials']})
                    if isinstance(props, str):
                        props = json.loads(props)
                    sm = props.get('StaticMesh')
                    if sm:
                        mesh_path = str(sm)
                    om = props.get('OverrideMaterials')
                    if om:
                        mats.append(str(om))
                except Exception:
                    pass
                break
            out.append({'ref': rp, 'label': label, 'mesh': mesh_path,
                        'mats': mats, 'transform': tr})
        except Exception as e:
            out.append({'ref': rp, 'error': str(e)[:200]})

    return {'total_refs': len(refs), 'scanned': len(out),
            'saved': call(AST, 'write_file', {
                'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/m4_walls_scan_%d_%d.json' % (BATCH_START, BATCH_END),
                'content': json.dumps(out, ensure_ascii=False)})}
