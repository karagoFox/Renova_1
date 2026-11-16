# -*- coding: utf-8 -*-
"""Калибровка pivot'ов модулей PipesKit.
Для каждого (меш, ориентация) спавнит временный актёр в масштабе 1,
измеряет смещение габаритного центра от позиции спавна (v = R(c_local)).
Результат — Scripts/kit_calibration.json: {mesh: {rot_name: {"v": [x,y,z]}}}.
Использование при спавне: actor_loc = target - s_permuted * v,
где s_permuted переставляет оси масштаба по маппингу локальная->мир.
"""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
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
MESHES = {
    "pipe02": KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02",
    "elbow":  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04",
    "tee":    KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe06",
    "valve":  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe08",
    "cab_long":  KIT + "modular_electric_cables_cable_straight_long",
    "cab_medium": KIT + "modular_electric_cables_cable_straight_medium",
}
ROTS = {"X": [90, 0, 0], "Y": [90, 90, 0], "Z": [0, 0, 0]}

cal = {}
SPAWN_AT = {"x": 10000.0, "y": 10000.0, "z": 2000.0}
for mkey, path in MESHES.items():
    cal[mkey] = {}
    for rname, rot in ROTS.items():
        if mkey.startswith("cab") and rname == "Z":
            continue
        r = call(SCENE, "add_to_scene_from_asset", {
            "asset_path": path, "name": "КАЛИБ",
            "xform": {"location": dict(SPAWN_AT),
                      "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                      "scale": {"x": 1, "y": 1, "z": 1}}})["returnValue"]
        ref = r["refPath"]
        b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref}})["returnValue"]
        call(SCENE, "remove_from_scene", {"actor": {"refPath": ref}})
        cx = (b["min"]["x"] + b["max"]["x"]) / 2 - SPAWN_AT["x"]
        cy = (b["min"]["y"] + b["max"]["y"]) / 2 - SPAWN_AT["y"]
        cz = (b["min"]["z"] + b["max"]["z"]) / 2 - SPAWN_AT["z"]
        cal[mkey][rname] = {"v": [round(cx, 2), round(cy, 2), round(cz, 2)]}
        print(mkey, rname, cal[mkey][rname]["v"])
json.dump(cal, open('Scripts/kit_calibration.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("saved")
