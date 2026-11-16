# -*- coding: utf-8 -*-
"""Проба вращений pipe02: 4 варианта поворота, bounds каждого."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"
APP = "EditorToolset.EditorAppToolset"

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

ROTS = [("p90", (90, 0, 0)), ("y90", (0, 90, 0)), ("r90", (0, 0, 90)), ("zero", (0, 0, 0))]
refs = []
for name, (p, y, r) in ROTS:
    r_ = call(SCENE, "add_to_scene_from_asset", {
        "asset_path": A_PIPE, "name": f"ДИАГ_{name}",
        "xform": {"location": {"x": 0, "y": 3100, "z": 400},
                  "rotation": {"pitch": p, "yaw": y, "roll": r},
                  "scale": {"x": 2.4, "y": 2.4, "z": 7.2}}})["returnValue"]
    ref = {"refPath": r_["refPath"]}
    refs.append(ref)
    b = call(ACT, "get_actor_bounds", {"actor": ref})["returnValue"]
    sz = (round(b["max"]["x"]-b["min"]["x"],1), round(b["max"]["y"]-b["min"]["y"],1), round(b["max"]["z"]-b["min"]["z"],1))
    print(f"{name}: size XYZ = {sz}")

call(APP, "FocusOnActors", {"actors": refs, "duration": 0.0})
img = call(APP, "CaptureEditorImage", {})
print("capture:", json.dumps(img, ensure_ascii=False)[:300])
