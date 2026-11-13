# -*- coding: utf-8 -*-
"""Лестницы в бассейн R12. Идемпотентно."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

# (label, x, y, yaw) — верх лестницы на z=15 (выше воды +10 и палубы +5)
LADDERS = [
    ("К12_Лестница_запад",  -531.0, 3900.0,  90.0),   # западная стена бассейна
    ("К12_Лестница_юг",     -100.0, 3320.0, 180.0),   # южная стена
    ("К12_Лестница_север",   100.0, 4620.0,   0.0),   # северная стена
]
TOP_Z = 15.0
H = 213.5  # высота SM_ladder_sectioned_01, см

for label, x, y, yaw in LADDERS:
    ex = call("find_actors", {"name": label, "tag": "", "collision_channels": []})["returnValue"]
    if ex:
        print(label, "уже есть")
        continue
    r = call("add_to_scene_from_asset", {
        "asset_path": "/Game/MY_Content/Art/Models/SM_ladder_sectioned_01",
        "name": label,
        "xform": {
            "location": {"x": x, "y": y, "z": TOP_Z - H},
            "rotation": {"pitch": 0.0, "yaw": yaw, "roll": 0.0},
            "scale": {"x": 1.0, "y": 1.0, "z": 1.0},
        },
    })
    ref = r["returnValue"]["refPath"] if isinstance(r["returnValue"], dict) else r["returnValue"]
    call("set_actor_folder", {"actor": {"refPath": ref}, "folder_path": "Art/Room_12"})
    print(label, "поставлена")
print("DONE")
