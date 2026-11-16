# -*- coding: utf-8 -*-
"""Знак смещения pipe02 при yaw=90."""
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

r = call(SCENE, "add_to_scene_from_asset", {
    "asset_path": A_PIPE, "name": "ДИАГ_y90",
    "xform": {"location": {"x": 0, "y": 3100, "z": 400},
              "rotation": {"pitch": 0, "yaw": 90, "roll": 0},
              "scale": {"x": 1, "y": 1, "z": 1}}})["returnValue"]
b = call(ACT, "get_actor_bounds", {"actor": {"refPath": r["refPath"]}})["returnValue"]
print("center y:", (b["max"]["y"] + b["min"]["y"]) / 2 - 3100)
print("min/max y:", b["min"]["y"] - 3100, b["max"]["y"] - 3100)
