# -*- coding: utf-8 -*-
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    plan = json.load(open('E:/Games-with-AI/Renova 5.8/Saved/veins_cleanup_plan_2026-11-29.json', 'r'))
    removed = 0
    errors = []
    for item in plan['delete']:
        try:
            call(SCN, 'remove_from_scene', {'actor': {'refPath': item['ref']}})
            removed += 1
        except BaseException as e:
            errors.append({'label': item['label'], 'error': str(e)[:200]})
    call(AST, 'save_assets', {'asset_paths': ['/Game/TFPMovement/Demo/Levels/L_Default_DevMap']})
    return {'removed': removed, 'errors': len(errors), 'error_samples': errors[:10]}
