# -*- coding: utf-8 -*-
"""Нативные размеры pipe02: scale (1,1,1), нулевой поворот и др. пробы."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

A_PIPE = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"

for ref in call(SCENE, "find_actors", {"name": "ДИАГ_", "tag": "", "collision_channels": []})["returnValue"]:
    call(SCENE, "remove_from_scene", {"actor": ref})

PROBES = [
    ("nat_zero",  (0, 0, 0),   (1, 1, 1)),
    ("nat_s2x",   (0, 0, 0),   (2, 1, 1)),
    ("nat_s2z",   (0, 0, 0),   (1, 1, 2)),
    ("nat_p90",   (90, 0, 0),  (1, 1, 1)),
]
for name, (p, y, r_), (sx, sy, sz) in PROBES:
    r__ = call(SCENE, "add_to_scene_from_asset", {
        "asset_path": A_PIPE, "name": f"ДИАГ_{name}",
        "xform": {"location": {"x": 0, "y": 3100, "z": 400},
                  "rotation": {"pitch": p, "yaw": y, "roll": r_},
                  "scale": {"x": sx, "y": sy, "z": sz}}})["returnValue"]
    b = call(ACT, "get_actor_bounds", {"actor": {"refPath": r__["refPath"]}})["returnValue"]
    sz3 = (round(b["max"]["x"]-b["min"]["x"],1), round(b["max"]["y"]-b["min"]["y"],1), round(b["max"]["z"]-b["min"]["z"],1))
    ctr = (round((b["max"]["x"]+b["min"]["x"])/2,1), round((b["max"]["y"]+b["min"]["y"])/2,1), round((b["max"]["z"]+b["min"]["z"])/2,1))
    print(f"{name}: size={sz3} center={ctr}")
