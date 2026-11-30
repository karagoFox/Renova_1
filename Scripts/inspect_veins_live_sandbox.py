# -*- coding: utf-8 -*-
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    def describe(a):
        rp = a['refPath'] if isinstance(a, dict) else a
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
        return {'ref': rp, 'label': label, 'mesh': mesh, 'transform': tr}

    v2_refs = call(SCN, 'find_actors', {'name': '_в2_', 'tag': '', 'collision_channels': []})
    v2 = [describe(a) for a in v2_refs]
    spot_refs = call(SCN, 'find_actors', {'name': '_Пятно', 'tag': '', 'collision_channels': []})
    all_spots = [describe(a) for a in spot_refs]
    spots = [a for a in all_spots if a['label'].startswith(('К03_', 'К08_'))]
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/veins_v2_live.json',
        'content': json.dumps({'v2': v2, 'spots_r03_r08': spots}, ensure_ascii=False)})
    return {'v2': len(v2), 'spots': len(spots)}
