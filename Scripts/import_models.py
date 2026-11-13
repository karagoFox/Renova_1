# -*- coding: utf-8 -*-
"""Импорт всех FBX-моделей в /Game/MY_Content/Art/Models через MCP."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")

models = json.load(open('Scripts/art_pass_models.json', encoding='utf-8'))
extra = {"SM_ladder_sectioned_01": "ladder_sectioned_01", "SM_wooden_ladder_02": "wooden_ladder_02",
         "SM_metal_stool_01": "metal_stool_01", "SM_oil_tin": "oil_tin", "SM_metal_trash_can": "metal_trash_can",
         "SM_metal_jerrycan": "metal_jerrycan", "SM_metal_jerrycan_green": "metal_jerrycan_green"}
for k, v in extra.items():
    models[k] = os.path.abspath(os.path.join('Models_src', v + '.fbx'))
json.dump(models, open('Scripts/art_pass_models.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for name, path in models.items():
    if name == "SM_Barrel_01":
        continue
    args = {"folder_path": "/Game/MY_Content/Art/Models", "asset_name": name,
            "source_file": path.replace(os.sep, '/'), "import_materials": False, "combine_meshes": True}
    p = subprocess.run(["python", UE, "call", "editor_toolset.toolsets.static_mesh.StaticMeshTools",
                          "import_file", "-"],
                         input=json.dumps(args), capture_output=True, text=True,
                         encoding='utf-8', errors='replace')
    out = (p.stdout + p.stderr).strip().splitlines()
    print(name, "->", out[-1][:130] if out else "NO OUTPUT", "rc=", p.returncode)
