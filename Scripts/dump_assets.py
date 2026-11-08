import unreal
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "asset_dump.json")

PATHS = [
    "/Game/Fab/Factory_Boiler_and_metal_tanks/factory_boiler_and_metal_tanks/StaticMeshes/factory_boiler_and_metal_tanks",
    "/Game/Fab/Tanks_with_pipes_-_industrial_equipment/tanks_with_pipes_industrial_equipment/StaticMeshes/tanks_with_pipes_industrial_equipment",
    "/Game/Fab/Liquid_storage_models_pack/liquid_storage_models_pack/StaticMeshes/liquid_storage_models_pack",
    "/Game/Fab/Industrial_machine/industrial_machine/StaticMeshes/industrial_machine",
    "/Game/Fab/Copper_Pipe_Section/copper_pipe_section/StaticMeshes/copper_pipe_section",
    "/Game/Fab/Old_Rusted_Modular_Pipes/old_rusted_modular_pipes/StaticMeshes/old_rusted_modular_pipes",
    "/Game/Fab/FREE_Industrial-Stairs/scene/StaticMeshes/scene",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_0",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_1",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_2",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_3",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_4",
    "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_5",
    "/Game/WaterMaterials/Meshes/SM_Water_Plane",
    "/Game/MY_Content/Buildings/House_1/StaticMeshes/House_1",
    "/Game/MY_Content/Buildings/House_2/StaticMeshes/House_2",
    "/Game/MY_Content/Buildings/House_3/StaticMeshes/House_3",
]

result = {}
for p in PATHS:
    asset = unreal.EditorAssetLibrary.load_asset(p)
    if not asset:
        result[p] = {"error": "not found"}
        continue
    try:
        bb = asset.get_bounding_box()
        mn, mx = bb.min, bb.max
        size = [mx.x - mn.x, mx.y - mn.y, mx.z - mn.z]
        result[p] = {
            "class": asset.get_class().get_name(),
            "min": [round(mn.x, 1), round(mn.y, 1), round(mn.z, 1)],
            "max": [round(mx.x, 1), round(mx.y, 1), round(mx.z, 1)],
            "size": [round(v, 1) for v in size],
        }
        try:
            result[p]["triangles"] = asset.get_num_triangles(0)
        except Exception:
            pass
        # material slots
        try:
            mats = asset.static_materials
            result[p]["materials"] = [str(m.material_slot_name) for m in mats]
        except Exception:
            pass
    except Exception as e:
        result[p] = {"error": str(e)}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

unreal.log(f"DUMPED {len(result)} assets")
