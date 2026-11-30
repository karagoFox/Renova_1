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

    by_ref = {}
    for needle in ('_Налёт', '_Кладка', '_Нарост', '_Икринка', '_Пустая_оболочка', '_Пятно', '_Слизь'):
        refs = call(SCN, 'find_actors', {'name': needle, 'tag': '', 'collision_channels': []})
        for a in refs:
            rp = a['refPath'] if isinstance(a, dict) else a
            if rp in by_ref:
                continue
            by_ref[rp] = {'ref': rp,
                          'label': call(ACT, 'get_label', {'actor': {'refPath': rp}}),
                          'transform': call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})}
    growth = list(by_ref.values())
    call(AST, 'write_file', {
        'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/growth_current_2026-11-29.json',
        'content': json.dumps(growth, ensure_ascii=False)})
    return {'growth': len(growth)}
