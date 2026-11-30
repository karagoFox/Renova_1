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

    refs = call(SCN, 'find_actors', {'name': '_в2_', 'tag': '', 'collision_channels': []})
    out = []
    for a in refs:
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
        loc = tr['location']
        try:
            dist = call(SCN, 'trace_world', {
                'start': {'x': loc['x'], 'y': loc['y'], 'z': loc['z'] + 30},
                'end': {'x': loc['x'], 'y': loc['y'], 'z': loc['z'] - 300}})
            floor_z = loc['z'] + 30 - dist if dist is not None else None
        except BaseException:
            floor_z = None
        out.append({'ref': rp, 'label': label, 'mesh': mesh, 'transform': tr,
                    'floor_z': floor_z,
                    'floor_delta': loc['z'] - floor_z if floor_z is not None else None})
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/veins_v2_verified.json',
        'content': json.dumps(out, ensure_ascii=False)})
    counts = {}
    for a in out:
        room = a['label'][1:3]
        counts[room] = counts.get(room, 0) + 1
    return {'total': len(out), 'rooms': counts}
