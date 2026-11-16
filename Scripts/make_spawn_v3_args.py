# -*- coding: utf-8 -*-
"""Сборка spawn_net_v3.args.json из net_plan_v3.json."""
import json

plan = json.load(open('Scripts/net_plan_v3.json', encoding='utf-8'))
KIT = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_"
ASSETS = {'pipe02': KIT + 'pipe02', 'pipe04': KIT + 'pipe04',
          'pipe06': KIT + 'pipe06', 'cross': KIT + 'pipe07'}

ops = []
for f in plan['fittings']:
    ops.append({'asset': ASSETS[f['asset']], 'name': f['label'],
                'pivot': f['loc'], 'rot': f['rot'], 'scale': f['scale']})
for p in plan['pipes'] + plan['verticals']:
    ops.append({'asset': ASSETS['pipe02'], 'name': p['label'],
                'pivot': p['loc'], 'rot': p['rot'], 'scale': p['scale']})

script = """import json

PLAN = json.loads(r\"\"\"%s\"\"\")
FOLDER = "ArtPipes/CeilingNet"
PREFIX = "АМ_Сеть_"

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

def run():
    log = {"removed": 0, "created": 0, "errors": []}
    for pref in (PREFIX, "CALIB_"):
        refs = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
                    {"name": pref, "tag": "", "collision_channels": []})["returnValue"]
        for a in refs:
            try:
                lbl = call("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"]
                if lbl.startswith(pref):
                    call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": a})
                    log["removed"] += 1
            except Exception as e:
                log["errors"].append("cleanup: " + str(e))
    for op in PLAN:
        try:
            p = op["pivot"]; r = op["rot"]; s = op["scale"]
            res = call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset", {
                "asset_path": op["asset"], "name": op["name"],
                "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                          "rotation": {"pitch": r[0], "yaw": r[1], "roll": r[2]},
                          "scale": {"x": s[0], "y": s[1], "z": s[2]}}})["returnValue"]
            call("editor_toolset.toolsets.scene.SceneTools.set_actor_folder",
                 {"actor": {"refPath": res["refPath"]}, "folder_path": FOLDER})
            log["created"] += 1
        except Exception as e:
            log["errors"].append(op["name"] + ": " + str(e))
    log["planned"] = len(PLAN)
    return log
""" % json.dumps(ops, ensure_ascii=False)

json.dump({'script': script},
          open('Scripts/spawn_net_v3.args.json', 'w', encoding='utf-8'),
          ensure_ascii=False)
print('ops:', len(ops))
