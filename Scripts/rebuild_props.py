import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(SCRIPT_DIR, "layouts", "floor_minus4_props.json")

ASSETS = {
    "boiler": "/Game/Fab/Factory_Boiler_and_metal_tanks/factory_boiler_and_metal_tanks/StaticMeshes/factory_boiler_and_metal_tanks",
    "tanks": "/Game/Fab/Tanks_with_pipes_-_industrial_equipment/tanks_with_pipes_industrial_equipment/StaticMeshes/tanks_with_pipes_industrial_equipment",
    "storage": "/Game/Fab/Liquid_storage_models_pack/liquid_storage_models_pack/StaticMeshes/liquid_storage_models_pack",
    "machine": "/Game/Fab/Industrial_machine/industrial_machine/StaticMeshes/industrial_machine",
    "pipes_big": "/Game/Fab/Old_Rusted_Modular_Pipes/old_rusted_modular_pipes/StaticMeshes/old_rusted_modular_pipes",
    "pipes_small": "/Game/Fab/Copper_Pipe_Section/copper_pipe_section/StaticMeshes/copper_pipe_section",
    "stairs": "/Game/Fab/FREE_Industrial-Stairs/scene/StaticMeshes/scene",
    "platform": "/Game/Fab/Megascans/3D/Modular_Stairs_Kit_wlombbzdw/Medium/SM_wlombbzdw_tier_2/StaticMeshes/SM_wlombbzdw_4",
    "water": "/Game/WaterMaterials/Meshes/SM_Water_Plane",
    "sphere": "/Engine/BasicShapes/Sphere",
}

WATER_MATERIAL = "/Game/WaterMaterials/Materials/M_Lake"

# ---------- cleanup rules ----------
DELETE_FOLDERS = ("Blockout",)          # старый 5-комнатный блокаут
DELETE_DETAILS_EXCEPT = ("Нарост", "Яйц")  # в Details оставляем только наросты
DELETE_LABELS = {"Свет_отстойник", "Свет_коридор_восток", "Cube", "Boolean4"}


def cleanup():
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    removed = 0
    for a in actors:
        try:
            label = a.get_actor_label()
            folder = str(a.get_folder_path())
            loc = a.get_actor_location()

            if folder.split("/")[0] in DELETE_FOLDERS:
                kill = True
            elif folder.startswith("Details") and not any(k in label for k in DELETE_DETAILS_EXCEPT):
                kill = True
            elif label in DELETE_LABELS:
                kill = True
            elif label == "К06_Свет" and abs(loc.x) < 10 and abs(loc.y) < 10:
                kill = True  # дубликат света в начале координат
            else:
                kill = False

            if kill:
                unreal.EditorLevelLibrary.destroy_actor(a)
                removed += 1
        except Exception as e:
            unreal.log_error(f"cleanup failed for actor: {e}")
    unreal.log(f"Cleanup: removed {removed} actors")


def get_size(asset):
    bb = asset.get_bounding_box()
    return [
        bb.max.x - bb.min.x,
        bb.max.y - bb.min.y,
        bb.max.z - bb.min.z,
    ], bb


def as_scale3(value):
    if isinstance(value, (int, float)):
        return [value, value, value]
    return list(value)


def spawn_prop(obj, base):
    key = obj["asset"]
    path = ASSETS.get(key, key)
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not asset:
        unreal.log_error(f"Asset not found: {path}")
        return None

    size, bb = get_size(asset)

    if "target_height" in obj:
        s = obj["target_height"] / max(size[2], 0.001)
        scale = [s, s, s]
    else:
        scale = as_scale3(obj.get("scale", 1.0))

    yaw = obj.get("yaw", 0)
    off = obj.get("offset", [0, 0, 0])
    pos = unreal.Vector(base[0] + off[0], base[1] + off[1], base[2] + off[2])

    # компенсация пивота: низ-центр bbox -> pos
    anchor_local = unreal.Vector(
        (bb.min.x + bb.max.x) / 2 * scale[0],
        (bb.min.y + bb.max.y) / 2 * scale[1],
        bb.min.z * scale[2],
    )
    rad = math.radians(yaw)
    cos_y, sin_y = math.cos(rad), math.sin(rad)
    anchor_world = unreal.Vector(
        anchor_local.x * cos_y - anchor_local.y * sin_y,
        anchor_local.x * sin_y + anchor_local.y * cos_y,
        anchor_local.z,
    )
    loc = pos - anchor_world
    rot = unreal.Rotator(0, yaw, 0)

    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(asset, loc, rot)
    if not actor:
        unreal.log_error(f"Spawn failed: {obj['name']}")
        return None
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_actor_label(obj["name"])
    actor.set_folder_path(obj.get("folder", "Props"))

    if key == "water":
        mat = unreal.EditorAssetLibrary.load_asset(WATER_MATERIAL)
        if mat:
            comps = actor.get_components_by_class(unreal.StaticMeshComponent)
            for c in comps:
                c.set_material(0, mat)

    return actor


def main():
    with open(LAYOUT, "r", encoding="utf-8") as f:
        layout = json.load(f)

    unreal.EditorLevelLibrary.load_level(layout["level"])

    cleanup()

    centers = layout["room_centers"]
    placed = 0
    for obj in layout["objects"]:
        if obj.get("_comment"):
            continue
        base = centers.get(obj.get("room", ""), [0, 0, 0])
        try:
            if spawn_prop(obj, base):
                placed += 1
        except Exception as e:
            unreal.log_error(f"Failed {obj.get('name')}: {e}")

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"Done. Placed {placed} props. Level saved.")


main()
