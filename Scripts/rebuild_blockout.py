import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUTS = os.path.join(SCRIPT_DIR, "layouts")
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

BASIC = {
    "cube": "/Engine/BasicShapes/Cube",
    "cylinder": "/Engine/BasicShapes/Cylinder",
    "plane": "/Engine/BasicShapes/Plane",
    "sphere": "/Engine/BasicShapes/Sphere",
    "cone": "/Engine/BasicShapes/Cone",
}

# из details не восстанавливаем: наросты (уже стоят) и кубы-лестницы (заменены ступенями)
SKIP_DETAILS = {"К02_Лестница_1", "К02_Лестница_2",
                "К06_Лестница_С", "К06_Лестница_Ю", "К06_Лестница_З", "К06_Лестница_В"}


def spawn(asset_key, loc, scale=(1, 1, 1), rot=(0, 0, 0), name="Object", folder="Blockout"):
    path = BASIC.get(asset_key, asset_key)
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not asset:
        unreal.log_error(f"Asset not found: {path}")
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(*loc), unreal.Rotator(*rot))
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_actor_label(name)
        actor.set_folder_path(folder)
    return actor


def spawn_pipe(start, end, radius, name, folder):
    dx, dy, dz = (end[i] - start[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1:
        return
    mid = [(start[i] + end[i]) / 2 for i in range(3)]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    spawn("cylinder", mid, (radius * 2, radius * 2, length / 100),
          (0, pitch, yaw), name, folder)


def spawn_stairs(loc, yaw, width, rise, run, name, folder):
    """Марш ступенями. Старт от loc (низ), подъём по направлению yaw."""
    n = max(2, round(rise / 20))          # ступень ~20 см
    step_rise = rise / n
    step_run = run / n
    rad = math.radians(yaw)
    fx, fy = math.cos(rad), math.sin(rad)  # направление подъёма
    for i in range(n):
        h = step_rise * (i + 1)
        cx = loc[0] + fx * step_run * (i + 0.5)
        cy = loc[1] + fy * step_run * (i + 0.5)
        cz = loc[2] + h / 2
        # куб тянется вдоль направления марша (размеры в метрах)
        sx, sy = (step_run / 100, width / 100) if abs(fx) > 0.5 else (width / 100, step_run / 100)
        spawn("cube", (cx, cy, cz), (sx, sy, h / 100),
              (0, 0, 0), f"{name}_ступень_{i+1:02d}", folder)


def spawn_ladder(loc, height, yaw, name, folder):
    """Вертикальная лестница: 2 направляющие + ступени через 30 см. Ширина вдоль yaw."""
    rad = math.radians(yaw)
    rx, ry = math.cos(rad), math.sin(rad)  # поперёк лестницы (вдоль стены)
    w = 40  # половина ширины, см
    for side in (-1, 1):
        spawn("cube", (loc[0] + rx * w * side, loc[1] + ry * w * side, loc[2] + height / 2),
              (0.06, 0.06, height / 100), (0, 0, yaw), f"{name}_рельс_{side}", folder)
    n = int(height / 30)
    for i in range(1, n + 1):
        spawn("cube", (loc[0], loc[1], loc[2] + i * 30),
              (0.8, 0.08, 0.04), (0, 0, yaw), f"{name}_ступень_{i:02d}", folder)


def spawn_door(loc, yaw, width, height, name, folder):
    """Дверной блок: 2 наличника + перемычка + полотно. Проём вдоль стены (направление yaw)."""
    rad = math.radians(yaw)
    rx, ry = math.cos(rad), math.sin(rad)
    w = width / 2
    for side in (-1, 1):
        spawn("cube", (loc[0] + rx * w * side, loc[1] + ry * w * side, loc[2] + height / 2),
              (0.25, 0.35, height / 100), (0, 0, yaw), f"{name}_наличник_{side}", folder)
    spawn("cube", (loc[0], loc[1], loc[2] + height + 12),
          (width / 100 + 0.5, 0.35, 0.25), (0, 0, yaw), f"{name}_перемычка", folder)
    spawn("cube", (loc[0], loc[1], loc[2] + height / 2),
          (width / 100 - 0.2, 0.1, height / 100 - 0.1), (0, 0, yaw), f"{name}_полотно", folder)


def cleanup_props():
    removed = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if str(a.get_folder_path()).startswith("Props"):
            unreal.EditorLevelLibrary.destroy_actor(a)
            removed += 1
    unreal.log(f"Props removed: {removed}")


def replay_details():
    with open(os.path.join(LAYOUTS, "floor_minus4_details.json"), encoding="utf-8") as f:
        layout = json.load(f)
    centers = layout["room_centers"]
    placed = 0
    for obj in layout["objects"]:
        if obj.get("_comment"):
            continue
        name = obj.get("name", "")
        if name in SKIP_DETAILS or "Нарост" in name or "Яйц" in name:
            continue
        base = centers.get(obj.get("room", ""), [0, 0, 0])
        off = obj.get("offset", [0, 0, 0])
        loc = [base[i] + off[i] for i in range(3)]
        folder = obj.get("folder", "Blockout/Details")
        if obj.get("type") == "light":
            continue  # свет уже стоит
        if obj.get("type") == "water":
            sc = obj.get("scale", [1, 1])
            spawn("plane", loc, (sc[0], sc[1], 1), name=name, folder=folder)
        else:
            spawn(obj.get("asset", "cube"), loc, obj.get("scale", [1, 1, 1]),
                  obj.get("rotation", [0, 0, 0]), name, folder)
        placed += 1
    unreal.log(f"Details restored: {placed}")


def apply_extras():
    with open(os.path.join(LAYOUTS, "floor_minus4_blockout_v2.json"), encoding="utf-8") as f:
        layout = json.load(f)
    count = 0
    for obj in layout["objects"]:
        if obj.get("_comment"):
            continue
        t = obj["type"]
        if t == "stairs":
            spawn_stairs(obj["loc"], obj["yaw"], obj["width"], obj["rise"], obj["run"],
                         obj["name"], obj["folder"])
        elif t == "ladder":
            spawn_ladder(obj["loc"], obj["height"], obj["yaw"], obj["name"], obj["folder"])
        elif t == "door":
            spawn_door(obj["loc"], obj["yaw"], obj["width"], obj["height"], obj["name"], obj["folder"])
        elif t == "pipe":
            spawn_pipe(obj["start"], obj["end"], obj["radius"], obj["name"], obj["folder"])
        elif t == "sphere":
            spawn("sphere", obj["loc"], obj["scale"], name=obj["name"], folder=obj["folder"])
        count += 1
    unreal.log(f"Extras applied: {count}")


unreal.EditorLevelLibrary.load_level(LEVEL)
cleanup_props()
replay_details()
apply_extras()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Detailed blockout done. Level saved.")
