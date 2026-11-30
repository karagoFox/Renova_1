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

    refs = call(SCN, 'find_actors', {'name': '_Жила', 'tag': '', 'collision_channels': []})
    by_room = {}
    manual = {}
    for a in refs:
        rp = a['refPath'] if isinstance(a, dict) else a
        label = call(ACT, 'get_label', {'actor': {'refPath': rp}})
        by_room[label[1:3]] = by_room.get(label[1:3], 0) + 1
        if label in ('К01_Жила_050', 'К02_Жила_073'):
            manual[label] = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
    return {'remaining': len(refs), 'by_room': by_room, 'manual_preserved': manual}
