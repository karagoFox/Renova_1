# Заражение этажа -3 по навыку place-infection-growth.
# Слизь - в каждой комнате на сухом полу у стен (НЕ на воде).
# У воды: больше налёта и кладок с икринками (5-8) на берегу/конструкциях.
# Эпицентр - R16 (юго-восток), тропа R16 -> C16 -> R15 -> C15 (спавн), префикс К16_.
# Высота пола - трассировкой вниз; дверные зоны (~2 м) чистые.
# Идемпотентно: чистит только Growth_M3. Ручные объекты не трогает.
import unreal
import json
import os
import math
import random

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus3_v3.json"), encoding="utf-8") as f:
    L = json.load(f)
Z0 = L["z0"]
PX = L["scale_m_per_px"] * 100.0
LP = L["lift"]["plan_px"]
LW = L["lift"]["world"]
WX = lambda px: (px - LP[0]) * PX + LW[0]
WY = lambda py: (py - LP[1]) * PX + LW[1]
ROOMS = {r["name"]: r for r in L["rooms"]}
rng = random.Random(20261105)

sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_slime = unreal.EditorAssetLibrary.load_asset("/Game/WaterMaterials/Materials/M_PondScum")
mat_red = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Red")
mat_yellow = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Yellow")
mat_pale = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Pale")

WET = {"Room_02T", "Room_02", "Room_07", "Room_10", "Corr_1015",
       "Room_05", "Room_09", "Room_16"}
EPICENTER = "Room_16"
TRAIL = ["Corr_16", "Room_15", "Corr_15"]  # от R16 к спавну
WATER_RECTS = {}
for w in L["water"]:
    if w["kind"] == "box":
        WATER_RECTS.setdefault(w["room"], []).append(
            (WX(w["x0"]), WY(w["y0"]), WX(w["x1"]), WY(w["y1"])))
    else:
        r = w["diam_m"] * 50
        WATER_RECTS.setdefault(w["room"], []).append(
            (WX(w["cx"]) - r, WY(w["cy"]) - r, WX(w["cx"]) + r, WY(w["cy"]) + r))

DOORS_W = []
for d in L["doors"]:
    if d["axis"] == "h":
        DOORS_W.append((WX(d["pos"]), WY(d["fixed"])))
    else:
        DOORS_W.append((WX(d["fixed"]), WY(d["pos"])))

counters = {}
stats = {"slime": 0, "patina": 0, "clutch": 0, "egg": 0, "shell": 0, "column": 0}
world = None


def spawn(x, y, z, scale, mat, folder, label):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        sph, unreal.Vector(x, y, z))
    if not actor:
        unreal.log_error(f"Spawn failed: {label}")
        return None
    actor.set_actor_scale3d(unreal.Vector(*scale))
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
    actor.set_folder_path(folder)
    if mat:
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, mat)
    return actor


def floor_z(x, y):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, Z0 + 350), unreal.Vector(x, y, Z0 - 250),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
        unreal.DrawDebugTrace.NONE, True)
    if hit and hit.to_tuple()[0]:
        return hit.to_tuple()[5].z
    return None


def near_door(x, y, dist=200):
    return any(math.hypot(x - dx, y - dy) < dist for dx, dy in DOORS_W)


def in_water(room, x, y, margin=30):
    for x0, y0, x1, y1 in WATER_RECTS.get(room, []):
        if min(x0, x1) - margin <= x <= max(x0, x1) + margin and \
           min(y0, y1) - margin <= y <= max(y0, y1) + margin:
            return True
    return False


def room_point(room, fx, fy):
    r = ROOMS[room]
    return WX(r["x0"] + (r["x1"] - r["x0"]) * fx), WY(r["y0"] + (r["y1"] - r["y0"]) * fy)


def clamp_room(room, x, y, margin=35):
    r = ROOMS[room]
    rx0, rx1 = sorted([WX(r["x0"]), WX(r["x1"])])
    ry0, ry1 = sorted([WY(r["y0"]), WY(r["y1"])])
    return min(max(x, rx0 + margin), rx1 - margin), min(max(y, ry0 + margin), ry1 - margin)


def slime_spots(room, count):
    """Пятна слизи на сухом полу у стен. На воду не ставим."""
    r = ROOMS[room]
    placed = 0
    attempts = 0
    while placed < count and attempts < 60:
        attempts += 1
        side = rng.choice("nswe")
        t = rng.uniform(0.15, 0.85)
        inset = rng.uniform(0.04, 0.1)
        fx, fy = {"n": (t, inset), "s": (t, 1 - inset),
                  "w": (inset, t), "e": (1 - inset, t)}[side]
        x, y = room_point(room, fx, fy)
        if near_door(x, y) or in_water(room, x, y):
            continue
        z = floor_z(x, y)
        if z is None:
            continue
        s = rng.uniform(2.0, 5.0) if room not in WET else rng.uniform(2.0, 4.0)
        spawn(x, y, z + 2, (s, s * rng.uniform(0.7, 1.0), 0.06), mat_slime,
              f"Growth_M3/{room}/01_Slime", f"К{room.split('_')[1]}_Слизь")
        stats["slime"] += 1
        placed += 1


def patina_cluster(room, x, y, blobs=None, prefix=None):
    """Комок налёта из нескольких крупных сфер у опоры."""
    if blobs is None:
        blobs = rng.randint(3, 5)
    num = room.split("_")[1]
    prefix = prefix or f"К{num}_Налёт"
    for i in range(blobs):
        ox = x + rng.uniform(-90, 90)
        oy = y + rng.uniform(-90, 90)
        ox, oy = clamp_room(room, ox, oy)
        z = floor_z(ox, oy)
        if z is None:
            continue
        s = rng.uniform(1.1, 2.2)
        spawn(ox, oy, z + s * 18, (s, s * rng.uniform(0.8, 1.1), s * rng.uniform(0.5, 0.9)),
              mat_red, f"Growth_M3/{room}/02_Patina", prefix)
        stats["patina"] += 1


def clutch(room, x, y, eggs=None, prefix=None):
    """Кладка: масса + икринки + пустые оболочки. На берегу/конструкции."""
    num = room.split("_")[1]
    z = floor_z(x, y)
    if z is None:
        return
    eggs = eggs if eggs is not None else rng.randint(5, 8)
    mass_s = rng.uniform(1.6, 2.4)
    spawn(x, y, z + mass_s * 20, (mass_s, mass_s, mass_s * 0.8), mat_red,
          f"Growth_M3/{room}/03_Clutch", prefix or f"К{num}_Кладка")
    stats["clutch"] += 1
    for i in range(eggs):
        a = 6.283 * i / max(eggs, 1) + rng.uniform(-0.2, 0.2)
        ex = x + math.cos(a) * mass_s * 22
        ey = y + math.sin(a) * mass_s * 22
        ex, ey = clamp_room(room, ex, ey)
        spawn(ex, ey, z + mass_s * 45 + rng.uniform(0, 25), (0.375, 0.375, 0.45),
              mat_yellow, f"Growth_M3/{room}/03_Clutch", f"К{num}_Икринка")
        stats["egg"] += 1
    for i in range(rng.randint(2, 4)):
        ex = x + rng.uniform(-70, 70)
        ey = y + rng.uniform(-70, 70)
        ex, ey = clamp_room(room, ex, ey)
        spawn(ex, ey, z + 15, (0.375, 0.375, 0.3), mat_pale,
              f"Growth_M3/{room}/03_Clutch", f"К{num}_Пустая_оболочка")
        stats["shell"] += 1


def water_edge_points(room, count):
    """Точки по кромке воды (на берегу, не в воде)."""
    pts = []
    rects = WATER_RECTS.get(room, [])
    if not rects:
        return pts
    x0, y0, x1, y1 = rects[0]
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    for i in range(count * 8):
        if len(pts) >= count:
            break
        side = rng.choice("nswe")
        if side == "n":
            x, y = rng.uniform(x0, x1), y0 - rng.uniform(40, 90)
        elif side == "s":
            x, y = rng.uniform(x0, x1), y1 + rng.uniform(40, 90)
        elif side == "w":
            x, y = x0 - rng.uniform(40, 90), rng.uniform(y0, y1)
        else:
            x, y = x1 + rng.uniform(40, 90), rng.uniform(y0, y1)
        r = ROOMS[room]
        rx0, rx1 = sorted([WX(r["x0"]), WX(r["x1"])])
        ry0, ry1 = sorted([WY(r["y0"]), WY(r["y1"])])
        if not (rx0 + 40 < x < rx1 - 40 and ry0 + 40 < y < ry1 - 40):
            continue
        if near_door(x, y) or in_water(room, x, y):
            continue
        pts.append((x, y))
    return pts


def corner_points(room, count):
    pts = []
    for fx, fy in [(0.07, 0.07), (0.93, 0.07), (0.07, 0.93), (0.93, 0.93)]:
        x, y = room_point(room, fx, fy)
        if near_door(x, y) or in_water(room, x, y):
            continue
        pts.append((x, y))
    rng.shuffle(pts)
    return pts[:count]


def main():
    global world
    unreal.EditorLevelLibrary.load_level(L["level"])
    world = unreal.EditorLevelLibrary.get_editor_world()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        if str(actor.get_folder_path()).startswith("Growth_M3"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M3 growth cleanup: removed {removed}")

    for name in ROOMS:
        if name in WET:
            # слизь только на сухих участках у стен (не на воде)
            slime_spots(name, 2)
            pts = water_edge_points(name, 5 if name != EPICENTER else 8)
            for i, (x, y) in enumerate(pts):
                patina_cluster(name, x, y, blobs=rng.randint(4, 6))
                if i % 2 == 0:
                    clutch(name, x, y)
        else:
            slime_spots(name, 3)
            for x, y in corner_points(name, 2 if name.startswith("Room") else 1):
                patina_cluster(name, x, y)
        if name in TRAIL:
            # тропа заражения от R16 к спавну, префикс эпицентра К16_
            for x, y in corner_points(name, 2):
                patina_cluster(name, x, y, prefix="К16_Налёт")
                clutch(name, x, y, prefix="К16_Кладка")
        if name == "Room_01":
            # у лифта кладки почти пустые: 2-4 икринки, больше оболочек
            for x, y in corner_points(name, 1):
                clutch(name, x, y, eggs=rng.randint(2, 4))
        if name == EPICENTER:
            # юго-восточный угол - самый густой очаг + колонны ~3 м
            for fx, fy in [(0.85, 0.85), (0.75, 0.9), (0.9, 0.7)]:
                x, y = room_point(name, fx, fy)
                if not near_door(x, y):
                    patina_cluster(name, x, y, blobs=6)
                    clutch(name, x, y, eggs=8)
            for fx, fy in [(0.8, 0.75), (0.88, 0.88), (0.7, 0.85)]:
                x, y = room_point(name, fx, fy)
                z = floor_z(x, y)
                if z is not None:
                    spawn(x, y, z + 150, (0.9, 0.9, 3.0), mat_red,
                          f"Growth_M3/{name}/02_Patina", "К16_Нарост_колонна")
                    stats["column"] += 1

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M3 growth placed: {stats}")


main()
