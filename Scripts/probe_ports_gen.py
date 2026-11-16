# -*- coding: utf-8 -*-
"""Генератор args.json для пробного зонда: эмпирическая карта открытых торцев
горизонтальных уголков pipe04 (ротаторы из дампа) через trace_world."""
import json

SCRIPT = r'''
import json

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

P04 = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04"

def trace(p0, p1):
    r = call("editor_toolset.toolsets.scene.SceneTools.trace_world",
             {"start": {"x": p0[0], "y": p0[1], "z": p0[2]},
              "end": {"x": p1[0], "y": p1[1], "z": p1[2]}})
    return r["returnValue"]

def run():
    # cleanup
    for pat in ("CALIB_HP",):
        old = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
                   {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
        for o in old:
            call("editor_toolset.toolset.scene.SceneTools.remove_from_scene", {"actor": o})
    rots = [(0,0,90),(0,-90,90),(0,90,-90),(0,180,90)]
    out = {}
    refs = []
    for i, rot in enumerate(rots):
        x = 9000 + i*300
        r = call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",
                 {"asset_path": P04, "name": "CALIB_HP_%d" % i,
                  "xform": {"location": {"x": x, "y": -3000, "z": 300},
                            "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                            "scale": {"x": 1.0, "y": 1.0, "z": 1.0}}})
        refs.append((rot, x, r["returnValue"]))
    for rot, x, ref in refs:
        b = call("editor_toolset.toolsets.actor.ActorTools.get_actor_bounds", {"actor": ref})["returnValue"]
        d = {"bbox": b}
        # лучи вдоль X и Y на высоте оси (z=300); старт +/-90 от пивота
        d["fromE"] = trace([x+90, -3000, 300], [x-90, -3000, 300])
        d["fromW"] = trace([x-90, -3000, 300], [x+90, -3000, 300])
        d["fromN"] = trace([x, -2910, 300], [x, -3090, 300])
        d["fromS"] = trace([x, -3090, 300], [x, -2910, 300])
        # вертикальные лучи в центре: проверить открытость верха/низа
        d["fromU"] = trace([x, -3000, 390], [x, -3000, 210])
        d["fromD"] = trace([x, -3000, 210], [x, -3000, 390])
        out[str(rot)] = d
    for rot, x, ref in refs:
        call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": ref})
    return out
'''

json.dump({"script": SCRIPT}, open('Scripts/probe_ports.args.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written Scripts/probe_ports.args.json')
