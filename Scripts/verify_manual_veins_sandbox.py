# -*- coding: utf-8 -*-
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    labels = json.load(open('E:/Games-with-AI/Renova 5.8/Saved/veins_manual_added_labels.json', 'r'))
    present, missing = [], []
    for label in labels:
        found = call(SCN, 'find_actors', {'name': label, 'tag': '', 'collision_channels': []})
        ok = False
        for a in found:
            rp = a['refPath'] if isinstance(a, dict) else a
            if call(ACT, 'get_label', {'actor': {'refPath': rp}}) == label:
                ok = True
                break
        (present if ok else missing).append(label)
    return {'manual_total': len(labels), 'present': len(present), 'missing': missing}
