import unreal
import json
import os
import math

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

def spawn_wall(location, scale, rotation=(0, 0, 0), name="Wall"):
    """Стена из куба. Базовый куб 1×1×1 м. scale в метрах."""
    asset = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(*location),
        unreal.Rotator(*rotation)
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_actor_label(name)
        actor.set_folder_path("Blockout/Walls")
    return actor

def spawn_floor(location, scale, name="Floor"):
    """Пол из куба. Толщина 10 см (scale.z = 0.1)."""
    asset = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(*location),
        unreal.Rotator(0, 0, 0)
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], 0.1))
        actor.set_actor_label(name)
        actor.set_folder_path("Blockout/Floors")
    return actor

def spawn_ceiling(location, scale, name="Ceiling"):
    """Потолок из куба. Толщина 10 см."""
    asset = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(*location),
        unreal.Rotator(0, 0, 0)
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], 0.1))
        actor.set_actor_label(name)
        actor.set_folder_path("Blockout/Ceilings")
    return actor

def spawn_water(location, scale, name="Water"):
    """Вода из плоскости. Базовая плоскость 1×1 м."""
    asset = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Plane")
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(*location),
        unreal.Rotator(0, 0, 0)
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], 1))
        actor.set_actor_label(name)
        actor.set_folder_path("Blockout/Water")
    return actor

def spawn_pipe(start, end, radius=0.15, name="Pipe"):
    """Труба из цилиндра. Координаты в см, radius в метрах."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    if length < 1:
        return None
    
    mid_x = (start[0] + end[0]) / 2
    mid_y = (start[1] + end[1]) / 2
    mid_z = (start[2] + end[2]) / 2
    
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx*dx + dy*dy)))
    
    asset = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(mid_x, mid_y, mid_z),
        unreal.Rotator(0, pitch, yaw)
    )
    if actor:
        # Цилиндр базовый: диаметр 1м (50 см радиус), высота 1м
        # radius в метрах, length в см → length/100 в метрах
        actor.set_actor_scale3d(unreal.Vector(radius * 2, radius * 2, length / 100))
        actor.set_actor_label(name)
        actor.set_folder_path("Blockout/Pipes")
    return actor

def spawn_light(location, intensity=5000, color=(255, 200, 150),
                attenuation_radius=800, name="Light"):
    """Точечный свет. Координаты в см."""
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PointLight.static_class(),
        unreal.Vector(*location)
    )
    if actor:
        light_comp = actor.point_light_component
        light_comp.set_intensity(intensity)
        light_comp.set_light_color(unreal.LinearColor(
            color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
        ))
        light_comp.set_attenuation_radius(attenuation_radius)
        actor.set_actor_label(name)
        actor.set_folder_path("Lighting")
    return actor

def spawn_mesh(obj_data):
    """Обычный меш из ассета."""
    asset_path = get_asset_path(obj_data.get("asset", "cube"))
    asset = unreal.EditorAssetLibrary.load_asset(asset_path)
    if not asset:
        unreal.log_error(f"Asset not found: {asset_path}")
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset,
        unreal.Vector(*obj_data["location"]),
        unreal.Rotator(*obj_data.get("rotation", (0, 0, 0)))
    )
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*obj_data.get("scale", (1, 1, 1))))
        actor.set_actor_label(obj_data.get("name", "Object"))
        folder = obj_data.get("folder", "Blockout/Objects")
        actor.set_folder_path(folder)
    return actor

def spawn_object(obj_data):
    obj_type = obj_data.get("type", "mesh")
    name = obj_data.get("name", "Object")
    
    if obj_type == "wall":
        return spawn_wall(
            obj_data["location"], obj_data["scale"],
            obj_data.get("rotation", (0, 0, 0)), name
        )
    elif obj_type == "floor":
        return spawn_floor(obj_data["location"], obj_data["scale"], name)
    elif obj_type == "ceiling":
        return spawn_ceiling(obj_data["location"], obj_data["scale"], name)
    elif obj_type == "water":
        return spawn_water(obj_data["location"], obj_data["scale"], name)
    elif obj_type == "pipe":
        return spawn_pipe(
            obj_data["start"], obj_data["end"],
            obj_data.get("radius", 0.15), name
        )
    elif obj_type == "light":
        return spawn_light(
            obj_data["location"],
            obj_data.get("intensity", 5000),
            tuple(obj_data.get("color", [255, 200, 150])),
            obj_data.get("attenuation_radius", 800),
            name
        )
    else:
        return spawn_mesh(obj_data)

def place_objects():
    layout = load_layout("floor_minus4_blockout.json")
    
    level_path = layout.get("level", "")
    if level_path:
        unreal.EditorLevelLibrary.load_level(level_path)
        unreal.log(f"Loaded level: {level_path}")
    
    for obj in layout.get("objects", []):
        if obj.get("_comment"):
            continue
        try:
            actor = spawn_object(obj)
            if actor:
                unreal.log(f"Spawned {obj.get('name', obj.get('type', 'object'))}")
        except Exception as e:
            unreal.log_error(f"Failed to spawn object: {e}")
    
    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    level_editor.save_current_level()
    unreal.log("Done. Blockout with lighting saved.")

place_objects()
