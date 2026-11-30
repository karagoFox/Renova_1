# -*- coding: utf-8 -*-
# Выполняется внутри редактора UE (ue-mcp.py py): экспорт оригинального булина в OBJ
import unreal

ORIG = '/Game/TFPMovement/Demo/Levels/_GENERATED/Настя/Boolean_8BCE48B9_orig.Boolean_8BCE48B9_orig'
mesh = unreal.load_asset(ORIG)
print('loaded:', mesh is not None)

task = unreal.AssetExportTask()
task.object = mesh
task.filename = 'E:/Games-with-AI/Renova 5.8/Assets/Boolean_orig.obj'
task.automated = True
task.replace_identical = True
task.prompt = False
ok = unreal.Exporter.run_asset_export_task(task)
print('export ok:', ok)
