# -*- coding: utf-8 -*-
"""Назначить пересобранный Boolean_8BCE48B9 (v3) на актор StaticMeshActor_88,
вернуть материал пола и коллизию complex-as-simple."""
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'

MESH = '/Game/TFPMovement/Demo/Levels/_GENERATED/Настя/Boolean_8BCE48B9.Boolean_8BCE48B9'
FLOOR = '/Game/MY_Content/Materials/MI_Surface_Floor.MI_Surface_Floor'


def run():
    log = []

    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    # 1. найти актор
    refs = call(SCN, 'find_actors', {'name': 'Boolean', 'tag': '', 'collision_channels': []})
    log.append('find_actors Boolean -> %s' % refs)
    actor = None
    for r in refs:
        rp = r.get('refPath') if isinstance(r, dict) else r
        if 'StaticMeshActor_88' in rp:
            actor = rp
    if not actor and refs:
        actor = refs[0].get('refPath') if isinstance(refs[0], dict) else refs[0]
    log.append('actor = %s' % actor)

    # 2. root component
    comp = call(ACT, 'get_root_component', {'actor': {'refPath': actor}})
    comp_path = comp.get('refPath') if isinstance(comp, dict) else comp
    log.append('component = %s' % comp_path)

    # 3. назначить меш и материал
    ok1 = call(OBJ, 'set_properties', {'instance': {'refPath': comp_path},
                                       'values': json.dumps({'StaticMesh': {'refPath': MESH}})})
    log.append('set StaticMesh -> %s' % ok1)
    ok2 = call(OBJ, 'set_properties', {'instance': {'refPath': comp_path},
                                       'values': json.dumps({'OverrideMaterials': [{'refPath': FLOOR}]})})
    log.append('set OverrideMaterials -> %s' % ok2)

    # 4. коллизия complex-as-simple на ассете
    ok3 = call(OBJ, 'set_properties', {'instance': {'refPath': MESH},
                                       'values': json.dumps({'BodySetup': {'CollisionTraceFlag': 2}})})
    log.append('set CollisionTraceFlag -> %s' % ok3)

    # 5. проверка
    verts = call(SM, 'get_vertex_count', {'mesh': {'refPath': MESH}})
    log.append('vertex_count = %s' % verts)
    slots = call(SM, 'get_material_slots', {'mesh': {'refPath': MESH}})
    log.append('material_slots = %s' % slots)

    return {'log': log}
