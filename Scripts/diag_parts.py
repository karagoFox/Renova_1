# -*- coding: utf-8 -*-
"""Нативные размеры остальных частей кита: elbow, tee, кабели — scale (1,1,1)."""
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

KIT = "/Game/MY_Content/Art/Models/PipesKit/"
PARTS = [
    ("elbow",  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04"),
    ("tee",    KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe06"),
    ("valve",  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe08"),
    ("cab_l",  KIT + "modular_electric_cables_cable_straight_long"),
    ("cab_m",  KIT + "modular_electric_cables_cable_straight_medium"),
    ("cab_mount", KIT + "modular_electric_cables_cable_mount"),
]

for ref in call(SCENE, "find_actors", {"name": "ДИАГ_", "tag": "", "collision_channels": []})["returnValue"]:
    call(SCENE, "remove_from_scene", {"actor": ref})

for name, asset in PARTS:
    try:
        r = call(SCENE, "add_to_scene_from_asset", {
            "asset_path": asset, "name": f"ДИАГ_{name}",
            "xform": {"location": {"x": 0, "y": 3100, "z": 400},
                      "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
                      "scale": {"x": 1, "y": 1, "z": 1}}})["returnValue"]
        b = call(ACT, "get_actor_bounds", {"actor": {"refPath": r["refPath"]}})["returnValue"]
        size = (round(b["max"]["x"]-b["min"]["x"],1), round(b["max"]["y"]-b["min"]["y"],1), round(b["max"]["z"]-b["min"]["z"],1))
        off = (round((b["max"]["x"]+b["min"]["x"])/2 - 0,1), round((b["max"]["y"]+b["min"]["y"])/2 - 3100,1), round((b["max"]["z"]+b["min"]["z"])/2 - 400,1))
        # off = центр геометрии относительно pivot
        print(f"{name}: size={size} geom_center_rel_pivot={off}")
    except Exception as e:
        print(f"{name}: ОШИБКА {e}")
