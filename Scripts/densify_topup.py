import unreal
import math
import random
import os

LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
BASIC = {"cube": "/Engine/BasicShapes/Cube", "cylinder": "/Engine/BasicShapes/Cylinder"}

TYPES = {
    "tank":    ("cylinder", (2.4, 2.4, 3.0), 150, 4.5),
    "pump":    ("cylinder", (1.6, 1.6, 2.0), 100, 2.0),
    "machine": ("cube", (1.8, 1.2, 1.8), 90, 2.2),
    "crate":   ("cube", (0.9, 0.7, 0.7), 35, 0.63),
    "barrel":  ("cylinder", (0.7, 0.7, 1.0), 50, 0.38),
    "pipe_floor": ("cylinder", None, 0, 3.2),
    "debris":  ("cube", None, 15, 1.5),
    "panel":   ("cube", (0.9, 0.35, 1.5), 75, 0.36),
}

# комнаты с недобором: текущее покрытие из прошлого прохода
ROOMS = [
    ("Room_05", 3565, 1885, 600, 500, 55, 0.37, ["pump", "machine", "panel", "barrel", "crate", "pipe_floor", "tank"]),
    ("Room_06", 1860, 1625, 1800, 1800, -95, 0.52, ["pump", "tank", "crate", "pipe_floor"]),
    ("Room_07", 4175, 3390, 450, 1100, 30, 0.51, ["tank", "crate", "barrel", "pipe_floor", "debris"]),
    ("Room_13", -35, 2580, 600, 300, -45, 0.46, ["crate", "panel", "machine", "pipe_floor", "barrel"]),
    ("Room_14", -95, 1630, 600, 600, -45, 0.56, ["machine", "crate", "barrel", "debris", "tank", "pipe_floor"]),
]


def spawn(asset_key, loc, scale, rot, name, folder):
    asset = unreal.EditorAssetLibrary.load_asset(BASIC[asset_key])
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(asset, unreal.Vector(*loc), unreal.Rotator(*rot))
    if actor:
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_actor_label(name)
        actor.set_folder_path(folder)


def pipe(start, end, radius, name, folder):
    dx, dy, dz = (end[i] - start[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid = [(start[i] + end[i]) / 2 for i in range(3)]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    spawn("cylinder", mid, (radius * 2, radius * 2, length / 100), (0, pitch, yaw), name, folder)


unreal.EditorLevelLibrary.load_level(LEVEL)

for name, cx, cy, w, h, z, start_cov, mix in ROOMS:
    rng = random.Random(name + "_topup")
    area = (w / 100) * (h / 100)
    placed = []
    covered = area * start_cov
    attempts = 0
    idx = 100  # продолжаем нумерацию
    while covered < area * 0.65 and attempts < 600 and idx < 160:
        attempts += 1
        t = rng.choice(mix)
        x = cx + rng.uniform(-w / 2 + 100, w / 2 - 100)
        y = cy + rng.uniform(-h / 2 + 100, h / 2 - 100)
        if abs(x - cx) < 120 and abs(y - cy) < 120:
            continue
        r = 90 if t in ("tank", "pump", "machine") else 55
        if any(math.hypot(x - px, y - py) < (r + pr) * 0.6 for px, py, pr in placed):
            continue
        placed.append((x, y, r))
        idx += 1
        folder = f"Density/{name}"
        label = f"{name.split('_')[1]}_{t}_{idx:03d}"
        if t == "pipe_floor":
            yaw = rng.uniform(0, 360)
            length = rng.uniform(300, 500)
            rad = math.radians(yaw)
            dx, dy = math.cos(rad) * length / 2, math.sin(rad) * length / 2
            pipe([x - dx, y - dy, z + 30], [x + dx, y + dy, z + 30], 0.3, label, folder)
        elif t == "debris":
            sc = (rng.uniform(0.8, 2.0), rng.uniform(0.6, 1.5), rng.uniform(0.3, 0.8))
            spawn("cube", (x, y, z + sc[2] * 30), sc, (0, rng.uniform(-15, 15), rng.uniform(0, 360)), label, folder)
        else:
            shape, sc, zoff, _ = TYPES[t]
            spawn(shape, (x, y, z + zoff), sc, (0, 0, rng.uniform(0, 360)), label, folder)
        covered += TYPES[t][3]
    unreal.log(f"{name}: topped to ~{round(covered / area * 100)}%")

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Topup done. Level saved.")
