# -*- coding: utf-8 -*-
"""Экспорт оригинального булина в OBJ + информация о слотах."""
import json

SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'

ORIG = '/Game/TFPMovement/Demo/Levels/_GENERATED/Настя/Boolean_8BCE48B9_orig.Boolean_8BCE48B9_orig'


def run():
    log = []

    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    log.append('slots: %s' % call(SM, 'get_material_slots', {'mesh': {'refPath': ORIG}}))
    log.append('verts: %s' % call(SM, 'get_vertex_count', {'mesh': {'refPath': ORIG}}))
    log.append('bounds: %s' % call(SM, 'get_bounds', {'mesh': {'refPath': ORIG}}))

    # экспорт через AssetExportTask
    import unreal
    mesh = unreal.load_asset(ORIG)
    task = unreal.AssetExportTask()
    task.object = mesh
    task.filename = 'E:/Games-with-AI/Renova 5.8/Assets/Boolean_orig.obj'
    task.automated = True
    task.replace_identical = True
    task.prompt = False
    task.options = unreal.ObjExportOptions()
    ok = unreal.Exporter.run_asset_export_task(task)
    log.append('export ok: %s' % ok)
    return {'log': log}
