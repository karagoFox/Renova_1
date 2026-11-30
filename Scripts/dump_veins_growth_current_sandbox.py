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

    def describe(a, with_mesh=True):
        rp = a['refPath'] if isinstance(a, dict) else a
        item = {'ref': rp,
                'label': call(ACT, 'get_label', {'actor': {'refPath': rp}}),
                'transform': call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}}),
                'mesh': ''}
        if not with_mesh:
            return item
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
                    item['mesh'] = str(sm.get('refPath') if isinstance(sm, dict) else sm)
            except BaseException:
                pass
            break
        return item

    vein_refs = call(SCN, 'find_actors', {'name': '_Жила', 'tag': '', 'collision_channels': []})
    veins = [describe(a) for a in vein_refs]

    growth_by_ref = {}
    for needle in ('_Налёт', '_Кладка', '_Нарост', '_Икринка', '_Пустая_оболочка', '_Пятно', '_Слизь'):
        refs = call(SCN, 'find_actors', {'name': needle, 'tag': '', 'collision_channels': []})
        for a in refs:
            rp = a['refPath'] if isinstance(a, dict) else a
            if rp not in growth_by_ref:
                growth_by_ref[rp] = describe(a)
    growth = list(growth_by_ref.values())
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/veins_growth_current_2026-11-29.json',
        'content': json.dumps({'veins': veins, 'growth': growth}, ensure_ascii=False)})
    return {'veins': len(veins), 'growth': len(growth)}
