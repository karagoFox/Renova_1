# -*- coding: utf-8 -*-
"""Назначает M_Base_Fill на все слоты всех импортированных мешей."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
models = json.load(open('Scripts/art_pass_models.json', encoding='utf-8'))
MAT = "/Game/MY_Content/Art/Materials/M_Base_Fill.M_Base_Fill"
SM = "editor_toolset.toolsets.static_mesh.StaticMeshTools"

def call(toolset, tool, args):
    p = subprocess.run(["python", UE, "call", toolset, tool, "-"],
                         input=json.dumps(args), capture_output=True, text=True,
                         encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool} failed: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

for name in models:
    ref = f"/Game/MY_Content/Art/Models/{name}.{name}"
    slots = call(SM, "get_material_slots", {"mesh": {"refPath": ref}})["returnValue"]
    for s in slots:
        r = call(SM, "set_material", {"mesh": {"refPath": ref}, "slot_name": s,
                                      "material": {"refPath": MAT}})
        ok = r.get("returnValue")
        print(f"{name} [{s}] -> {ok}")
        if ok is not True:
            print("  !!! failed")
print("DONE")
