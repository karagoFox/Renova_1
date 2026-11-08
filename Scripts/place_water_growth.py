# Целевая присыпка водных комнат (R8, R11, R12): наростов больше всего там, где вода.
# Кладки с икринками - на кромке воды. Существующие объекты не удаляются,
# чистые зоны (двери, дальняя глубина R11) свободны. Запускается один раз.
import unreal
import math
import random

random.seed(20261102)

LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
SPHERE = "/Engine/BasicShapes/Sphere"
MAT_SLIME = "/Game/WaterMaterials/Materials/M_PondScum"
MAT_RED = "/Game/MY_Content/Materials/M_Growth_Red"
MAT_YELLOW = "/Game/MY_Content/Materials/M_Growth_Yellow"
MAT_PALE = "/Game/MY_Content/Materials/M_Growth_Pale"

R = 50.0

# Водные зоны: (комната, префикс, центр, полуразмеры, z воды,
#               зоны кладок [(x,y)], углы кромок [(x,y)], лужи на воде [(x,y)], патроны кластеров)
ZONES = [
    {
        "room": "Room_08", "prefix": "К08", "center": [2400, 4585], "half": [1250, 775],
        "water_z": -10.0, "floor_z": -5.0,
        "clutches": [[1250, 3900], [3550, 5250]],
        "corners": [[1200, 3860], [3600, 3860], [1200, 5310], [3600, 5310]],
        "slime": [[1500, 4200], [2400, 3900], [3300, 4700], [2000, 5200]],
        "eggs": [6, 8],
    },
    {
        "room": "Room_11", "prefix": "К11", "center": [855, 5330], "half": [900, 550],
        "water_z": -137.0, "floor_z": -145.0,
        "clutches": [[300, 4860]],
        "corners": [[0, 4830], [1710, 4830], [0, 5420], [1710, 5420]],
        "slime": [[400, 5000], [900, 5200], [1400, 4950]],
        "eggs": [5, 6],
    },
    {
        "room": "Room_12", "prefix": "К12", "center": [195, 4040], "half": [800, 900],
        "water_z": -40.0, "floor_z": -45.0,
        "clutches": [[-450, 3300], [800, 4800]],
        "corners": [[-520, 3220], [910, 3220], [-520, 4860], [910, 4860]],
        "slime": [[-300, 3600], [300, 3400], [700, 4400], [-200, 4700]],
        "eggs": [6, 8],
    },
]

mesh_asset = unreal.EditorAssetLibrary.load_asset(SPHERE)
mats = {k: unreal.EditorAssetLibrary.load_asset(v) for k, v in {
    "slime": MAT_SLIME, "red": MAT_RED, "yellow": MAT_YELLOW, "pale": MAT_PALE}.items()}
doors = []
counters = {}
stats = {"slime": 0, "patina": 0, "clutch": 0, "egg": 0, "shell": 0}


def spawn(x, y, z, sx, sy, sz, mat, room, stage, prefix):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        mesh_asset, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
    if not actor:
        unreal.log_error(f"Spawn failed: {prefix} {(x, y, z)}")
        return None
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(prefix, 0) + 1
    counters[prefix] = n
    actor.set_actor_label(f"{prefix}_В{n:02d}")
    actor.set_folder_path(f"Growth/{room}/{stage}")
    if mats.get(mat):
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, mats[mat])
    return actor


def near_door(x, y, dist=200.0):
    return any((x - dx) ** 2 + (y - dy) ** 2 < dist * dist for dx, dy in doors)


def patina_cluster(zone, x, y, count):
    for _ in range(count):
        a = random.uniform(0, 6.283)
        r = random.uniform(0, 130)
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        if near_door(px, py):
            continue
        s = random.uniform(1.1, 2.5)
        sz = random.uniform(0.5, 1.2)
        spawn(px, py, zone["floor_z"] + R * sz * 0.7, s, s * random.uniform(0.8, 1.2), sz,
              "red", zone["room"], "02_Patina", f"{zone['prefix']}_Налёт")
        stats["patina"] += 1


def clutch(zone, x, y):
    support = zone["floor_z"]
    mass_top = 0.0
    for _ in range(2):
        sx = random.uniform(1.4, 1.8)
        sy = sx * random.uniform(0.8, 1.1)
        sz = random.uniform(0.7, 0.9)
        spawn(x + random.uniform(-45, 45), y + random.uniform(-45, 45),
              support + R * sz * 0.8, sx, sy, sz,
              "red", zone["room"], "03_Clutch", f"{zone['prefix']}_Кладка")
        stats["clutch"] += 1
        mass_top = max(mass_top, support + R * sz * 1.6)
    for _ in range(random.randint(3, 4)):
        a = random.uniform(0, 6.283)
        r = random.uniform(30, 90)
        spawn(x + r * math.cos(a), y + r * math.sin(a), mass_top + random.uniform(-10, 15),
              random.uniform(0.35, 0.55), random.uniform(0.3, 0.5), random.uniform(0.18, 0.28),
              "pale", zone["room"], "03_Clutch", f"{zone['prefix']}_Пустая_оболочка")
        stats["shell"] += 1
    for _ in range(random.randint(*zone["eggs"])):
        s = 0.375
        a = random.uniform(0, 6.283)
        r = random.uniform(0, 70)
        spawn(x + r * math.cos(a), y + r * math.sin(a), mass_top + R * s * 0.5 + random.uniform(0, 15),
              s, s, s, "yellow", zone["room"], "03_Clutch", f"{zone['prefix']}_Икринка")
        stats["egg"] += 1


def main():
    global doors
    unreal.EditorLevelLibrary.load_level(LEVEL)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_actor_label().endswith(("_BP", "_BP2")):
            loc = a.get_actor_location()
            doors.append((loc.x, loc.y))

    for zone in ZONES:
        for x, y in zone["slime"]:
            if near_door(x, y):
                continue
            sz = random.uniform(0.04, 0.07)
            spawn(x, y, zone["water_z"] + 2, random.uniform(1.8, 3.2), random.uniform(1.4, 2.4), sz,
                  "slime", zone["room"], "01_Slime", f"{zone['prefix']}_Слизь")
            stats["slime"] += 1
        for x, y in zone["corners"]:
            patina_cluster(zone, x, y, random.randint(5, 8))
        for x, y in zone["clutches"]:
            if near_door(x, y, 300):
                continue
            clutch(zone, x, y)

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"Water growth placed: {stats}")


main()
