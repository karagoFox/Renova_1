# -*- coding: utf-8 -*-
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    plan = json.load(open('E:/Games-with-AI/Renova 5.8/Saved/veins_cleanup_plan_2026-11-29.json', 'r'))
    removed, missing, errors = 0, [], []
    for item in plan['delete']:
        label = item['label']
        try:
            found = call(SCN, 'find_actors', {'name': label, 'tag': '', 'collision_channels': []})
            current = None
            for a in found:
                rp = a['refPath'] if isinstance(a, dict) else a
                actual = call(ACT, 'get_label', {'actor': {'refPath': rp}})
                if actual == label:
                    current = rp
                    break
            if current is None:
                missing.append(label)
                continue
            call(SCN, 'remove_from_scene', {'actor': {'refPath': current}})
            removed += 1
        except BaseException as e:
            errors.append({'label': label, 'error': str(e)[:200]})
    call(AST, 'save_assets', {'asset_paths': ['/Game/TFPMovement/Demo/Levels/L_Default_DevMap']})
    return {'removed': removed, 'already_missing': len(missing), 'errors': errors[:20]}
