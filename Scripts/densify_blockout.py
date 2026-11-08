import unreal
import json
import os
import math
import random

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

BASIC = {
    "cube": "/Engine/BasicShapes/Cube",
    "cylinder": "/Engine/BasicShapes/Cylinder",
    "plane": "/Engine/BasicShapes/Plane",
    "sphere": "/Engine/BasicShapes/Sphere",
}


def spawn(asset_key, loc, scale=(1, 1, 1), rot=(0, 0, 0), name="Object", folder="Blockout"):
    asset = unreal.EditorAssetLibrary.load_asset(BASIC.get(asset_key, asset_key))
    if not asset:
        return None
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(*loc), unreal.Rotator(*rot))
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_actor_label(name)
        actor.set_folder_path(folder)
    return actor


def pipe(start, end, radius, name, folder):
    dx, dy, dz = (end[i] - start[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1:
        return
    mid = [(start[i] + end[i]) / 2 for i in range(3)]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    spawn("cylinder", mid, (radius * 2, radius * 2, length / 100), (0, pitch, yaw), name, folder)


# ---------- A. Утолщение существующих труб ----------
def thicken_pipes():
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        label = a.get_actor_label()
        if not any(k in label for k in ("Труба", "Магистраль", "Коллектор")):
            continue
        if a.get_class().get_name() != "StaticMeshActor":
            continue
        s = a.get_actor_scale3d()
        f = 2.2 if "К10_" in label else 1.5
        a.set_actor_scale3d(unreal.Vector(s.x * f, s.y * f, s.z))
        n += 1
    unreal.log(f"Thickened pipes: {n}")


# ---------- B. Трубы и кабели под потолком вдоль стен ----------
def ceiling_lines():
    centers = [(100, 2100), (1835, 155), (3065, 185), (4540, 1495), (3565, 1885),
               (1860, 1625), (4175, 3390), (4465, 4950), (2940, 5145), (2500, 3400),
               (855, 5330), (195, 3790), (-35, 2580), (-95, 1630)]
    cx = sum(p[0] for p in centers) / len(centers)
    cy = sum(p[1] for p in centers) / len(centers)
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("LevelBorder"):
            continue
        loc = a.get_actor_location()
        s = a.get_actor_scale3d()
        yaw = a.get_actor_rotation().yaw
        half_len = s.x * 50  # см, куб 1 м
        along_x = abs(abs(yaw) - 90) > 45
        # перпендикуляр стены, смещение в сторону центра карты
        if along_x:
            d = (1, 0)
            perp = (0, 1 if cy > loc.y else -1)
        else:
            d = (0, 1)
            perp = (1 if cx > loc.x else -1, 0)
        start = [loc.x - d[0] * half_len, loc.y - d[1] * half_len]
        end = [loc.x + d[0] * half_len, loc.y + d[1] * half_len]
        # толстая труба под потолком
        p1 = [start[0] + perp[0] * 45, start[1] + perp[1] * 45, 450]
        p2 = [end[0] + perp[0] * 45, end[1] + perp[1] * 45, 450]
        pipe(p1, p2, 0.2, f"Потолок_Труба_{label}", "Blockout/CeilingLines")
        # кабель тонкий рядом
        c1 = [start[0] + perp[0] * 75, start[1] + perp[1] * 75, 415]
        c2 = [end[0] + perp[0] * 75, end[1] + perp[1] * 75, 415]
        pipe(c1, c2, 0.04, f"Потолок_Кабель_{label}", "Blockout/CeilingLines")
        n += 2
    unreal.log(f"Ceiling lines: {n}")


# ---------- C. Уплотнение комнат до ~65% ----------
# тип: (форма, scale_xy_z в метрах, z-центр от пола, площадь м2)
TYPES = {
    "tank":    ("cylinder", (2.4, 2.4, 3.0), 150, 4.5),
    "pump":    ("cylinder", (1.6, 1.6, 2.0), 100, 2.0),
    "machine": ("cube", (1.8, 1.2, 1.8), 90, 2.2),
    "crate":   ("cube", (0.9, 0.7, 0.7), 35, 0.63),
    "barrel":  ("cylinder", (0.7, 0.7, 1.0), 50, 0.38),
    "pipe_floor": ("cylinder", None, 0, 3.2),  # особая обработка
    "debris":  ("cube", None, 15, 1.5),
    "panel":   ("cube", (0.9, 0.35, 1.5), 75, 0.36),
}

ROOMS = [
    # name, cx, cy, w, h, z, микс типов
    ("Room_01", 100, 2100, 700, 700, 0, ["tank", "pump", "crate", "barrel", "pipe_floor", "debris"]),
    ("Room_03", 3065, 185, 1500, 700, 30, ["tank", "pump", "machine", "crate", "pipe_floor"]),
    ("Room_04", 4540, 1495, 600, 800, 55, ["tank", "pump", "crate", "barrel", "pipe_floor"]),
    ("Room_05", 3565, 1885, 600, 500, 55, ["pump", "machine", "panel", "barrel", "crate", "pipe_floor"]),
    ("Room_06", 1860, 1625, 1800, 1800, -95, ["pump", "tank", "crate", "pipe_floor"]),
    ("Room_07", 4175, 3390, 450, 1100, 30, ["tank", "crate", "barrel", "pipe_floor", "debris"]),
    ("Room_08", 4465, 4950, 350, 900, -5, ["crate", "barrel", "pipe_floor", "debris", "pump"]),
    ("Room_09", 2940, 5145, 1100, 900, -90, ["debris", "debris", "pipe_floor", "crate", "barrel", "machine"]),
    ("Room_10", 2500, 3400, 1800, 1000, -45, ["tank", "tank", "pump", "machine", "crate", "panel", "pipe_floor"]),
    ("Room_11", 855, 5330, 800, 1200, -145, ["tank", "crate", "barrel", "pipe_floor"]),
    ("Room_12", 195, 3790, 1300, 1500, -45, ["pump", "tank", "barrel", "crate", "pipe_floor"]),
    ("Room_13", -35, 2580, 600, 300, -45, ["crate", "panel", "machine", "pipe_floor"]),
    ("Room_14", -95, 1630, 600, 600, -45, ["machine", "crate", "barrel", "debris", "tank", "pipe_floor"]),
]

TARGET = 0.65  # доля площади под объектами


def densify():
    for name, cx, cy, w, h, z, mix in ROOMS:
        rng = random.Random(name)
        area = (w / 100) * (h / 100)
        placed = []  # (x, y, r)
        covered = 0.0
        attempts = 0
        idx = 0
        while covered < area * TARGET and attempts < 400 and idx < 70:
            attempts += 1
            t = rng.choice(mix)
            x = cx + rng.uniform(-w / 2 + 100, w / 2 - 100)
            y = cy + rng.uniform(-h / 2 + 100, h / 2 - 100)
            # не ставим в центр комнаты (проходы)
            if abs(x - cx) < 120 and abs(y - cy) < 120:
                continue
            r = 90 if t in ("tank", "pump", "machine") else 55
            if any(math.hypot(x - px, y - py) < (r + pr) * 0.75 for px, py, pr in placed):
                continue
            placed.append((x, y, r))
            idx += 1
            folder = f"Density/{name}"
            label = f"{name.split('_')[1]}_{t}_{idx:02d}"
            if t == "pipe_floor":
                yaw = rng.uniform(0, 360)
                length = rng.uniform(300, 500)
                rad = math.radians(yaw)
                dx, dy = math.cos(rad) * length / 2, math.sin(rad) * length / 2
                pipe([x - dx, y - dy, z + 30], [x + dx, y + dy, z + 30], 0.3, label, folder)
            elif t == "debris":
                sc = (rng.uniform(0.8, 2.0), rng.uniform(0.6, 1.5), rng.uniform(0.3, 0.8))
                spawn("cube", (x, y, z + sc[2] * 30), sc, (0, rng.uniform(-15, 15), rng.uniform(0, 360)),
                      label, folder)
            else:
                shape, sc, zoff, _ = TYPES[t]
                spawn(shape, (x, y, z + zoff), sc, (0, 0, rng.uniform(0, 360)), label, folder)
            covered += TYPES[t][3]
        unreal.log(f"{name}: +{idx} objects, coverage ~{round(covered / area * 100)}%")


unreal.EditorLevelLibrary.load_level(LEVEL)
thicken_pipes()
ceiling_lines()
densify()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Densify done. Level saved.")
