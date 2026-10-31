import unreal
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUTS_DIR = os.path.join(SCRIPT_DIR, "layouts")

ASSET_MAP = {
    "cube": "/Engine/BasicShapes/Cube",
    "cylinder": "/Engine/BasicShapes/Cylinder",
    "plane": "/Engine/BasicShapes/Plane",
    "sphere": "/Engine/BasicShapes/Sphere",
    "cone": "/Engine/BasicShapes/Cone",
}

def load_layout(filename):
    path = os.path.join(LAYOUTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_asset_path(asset_key):
    return ASSET_MAP.get(asset_key, asset_key)

def spawn_mesh(location, rotation, scale, asset_key, name, folder):
    asset = unreal.EditorAssetLibrary.load_asset(get_asset_path(asset_key))
    if not asset:
        unreal.log_error(f"Asset not found: {asset_key}")
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(*location), unreal.Rotator(*rotation)
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_actor_label(name)
        actor.set_folder_path(folder)
    return actor

def spawn_light(location, intensity, color, radius, name, folder):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PointLight.static_class(), unreal.Vector(*location)
    )
    if actor:
        comp = actor.point_light_component
        comp.set_intensity(intensity)
        comp.set_light_color(unreal.LinearColor(color[0]/255.0, color[1]/255.0, color[2]/255.0))
        comp.set_attenuation_radius(radius)
        actor.set_actor_label(name)
        actor.set_folder_path(folder)
    return actor

def spawn_water(location, scale, name, folder):
    return spawn_mesh(location, [0,0,0], [scale[0], scale[1], 1], "plane", name, folder)

def place_objects():
    layout = load_layout("floor_minus4_details.json")
    room_centers = {k: v for k, v in layout.get("room_centers", {}).items()}

    for obj in layout.get("objects", []):
        if obj.get("_comment"):
            continue
        try:
            room = obj.get("room", "")
            base = room_centers.get(room, [0, 0, 0])
            off = obj.get("offset", [0, 0, 0])
            loc = [base[i] + off[i] for i in range(3)]

            if obj.get("type") == "light":
                spawn_light(loc, obj.get("intensity", 20),
                    obj.get("color", [255, 200, 150]),
                    obj.get("radius", 1000),
                    obj.get("name", "Light"),
                    obj.get("folder", "Lighting"))
            elif obj.get("type") == "water":
                spawn_water(loc, obj.get("scale", [1, 1]), obj.get("name", "Water"), obj.get("folder", "Blockout/Water"))
            else:
                spawn_mesh(loc,
                    obj.get("rotation", [0, 0, 0]),
                    obj.get("scale", [1, 1, 1]),
                    obj.get("asset", "cube"),
                    obj.get("name", "Object"),
                    obj.get("folder", "Blockout/Details"))
        except Exception as e:
            unreal.log_error(f"Failed: {e}")

    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    level_editor.save_current_level()
    unreal.log("Details placed.")

place_objects()
