# -*- coding: utf-8 -*-
"""Снимает bounds всех импортированных мешей -> Scripts/model_bounds.json"""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
models = json.load(open('Scripts/art_pass_models.json', encoding='utf-8'))
out = {}
for name in models:
    ref = {"mesh": {"refPath": f"/Game/MY_Content/Art/Models/{name}.{name}"}}
    p = subprocess.run(["python", UE, "call", "editor_toolset.toolsets.static_mesh.StaticMeshTools",
                          "get_bounds", "-"], input=json.dumps(ref), capture_output=True, text=True,
                         encoding='utf-8', errors='replace')
    try:
        r = json.loads(p.stdout)
        b = r["returnValue"]
        out[name] = {"min": b["min"], "max": b["max"]}
        size = [b["max"][k] - b["min"][k] for k in "xyz"]
        print(f"{name}: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} cm, minz={b['min']['z']:.1f}")
    except Exception as e:
        print(name, "ERR", p.stdout[:200], p.stderr[:200])
json.dump(out, open('Scripts/model_bounds.json', 'w'), indent=1)
print("saved Scripts/model_bounds.json")
