# Заражение этажа -2 (навык расстановки заражения, адаптация place_growth_m3.py).
# Слизь - в каждой комнате на сухом полу у стен (НЕ на воде).
# R15 (очистной приёмок, затоплен) - самая заражённая: кластеры налёта по кромкам
# воды + кладки с икринками (5-8) на сухом берегу. Слизи на воде нет.
# Эпицентр владелец для -2 не назначал - тропы и колонн нет.
# Высота пола - трассировкой вниз (от 1110); дверные зоны (~2 м) чистые;
# шахта лифта в R15 исключена (точки в проёме не ставятся).
# Идемпотентно: чистит только Growth_M2. Ручные объекты не трогает.
import unreal
import json
import os
import math
import random

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus2.json"), encoding="utf-8") as f:
    L = json.load(f)
Z0 = 1110  # ходовая поверхность -2; L["z0"]=1020 устарело - не использовать
PX = L["scale_m_per_px"] * 100.0
SP = L["spawn"]["plan_px"]
SW = L["spawn"]["world"]
WX = lambda px: (px - SP[0]) * PX + SW[0]
WY = lambda py: (py - SP[1]) * PX + SW[1]
ROOMS = {r["name"]: r for r in L["rooms"]}
rng = random.Random(20261112)

sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_slime = unreal.EditorAssetLibrary.load_asset("/Game/WaterMaterials/Materials/M_PondScum")
mat_red = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Red")
mat_yellow = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Yellow")
mat_pale = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Materials/M_Growth_Pale")

WET = {"Room_15"}
# вода R15 - 3 части вокруг шахты (618..692, 925..1045), plan px -> world
WATER_RECTS = {"Room_15": [
    (WX(500), WY(885), WX(612), WY(1065)),
    (WX(698), WY(885), WX(780), WY(1065)),
    (WX(612), WY(1048), WX(698), WY(1065)),
]}
# проём шахты - туда ничего не ставим
SHAFT = (WX(618), WY(925), WX(692), WY(1045))

DOORS_W = []
for d in L["doors"]:
    if d["axis"] == "h":
        DOORS_W.append((WX(d["pos"]), WY(d["fixed"])))
    else:
        DOORS_W.append((WX(d["fixed"]), WY(d["pos"])))

counters = {}
stats = {"slime": 0, "patina": 0, "clutch": 0, "egg": 0, "shell": 0}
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
        z = hit.to_tuple()[5].z
        # ниже ходовой поверхности - значит проём шахты/провал: не ставим
        if z < Z0 - 60:
            return None
        return z
    return None


def near_door(x, y, dist=200):
    return any(math.hypot(x - dx, y - dy) < dist for dx, dy in DOORS_W)


def in_rects(x, y, rects, margin=30):
    for x0, y0, x1, y1 in rects:
        if min(x0, x1) - margin <= x <= max(x0, x1) + margin and \
           min(y0, y1) - margin <= y <= max(y0, y1) + margin:
            return True
    return False


def in_water(room, x, y, margin=30):
    return in_rects(x, y, WATER_RECTS.get(room, []), margin)


def in_shaft(x, y, margin=40):
    return in_rects(x, y, [SHAFT], margin)


def room_point(room, fx, fy):
    r = ROOMS[room]
    return WX(r["x0"] + (r["x1"] - r["x0"]) * fx), WY(r["y0"] + (r["y1"] - r["y0"]) * fy)


def clamp_room(room, x, y, margin=35):
    r = ROOMS[room]
    rx0, rx1 = sorted([WX(r["x0"]), WX(r["x1"])])
    ry0, ry1 = sorted([WY(r["y0"]), WY(r["y1"])])
    return min(max(x, rx0 + margin), rx1 - margin), min(max(y, ry0 + margin), ry1 - margin)


def blocked(room, x, y):
    return near_door(x, y) or in_water(room, x, y) or in_shaft(x, y)


def slime_spots(room, count):
    """Пятна слизи на сухом полу у стен. На воду и в шахту не ставим."""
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
        if blocked(room, x, y):
            continue
        z = floor_z(x, y)
        if z is None:
            continue
        s = rng.uniform(2.0, 5.0) if room not in WET else rng.uniform(2.0, 4.0)
        spawn(x, y, z + 2, (s, s * rng.uniform(0.7, 1.0), 0.06), mat_slime,
              f"Growth_M2/{room}/01_Slime", f"К{room.split('_')[1]}_Слизь")
        stats["slime"] += 1
        placed += 1


def patina_cluster(room, x, y, blobs=None, prefix=None):
    """Комок налёта из нескольких крупных сфер (1.1-2.5 м), не россыпью мелких."""
    if blobs is None:
        blobs = rng.randint(3, 5)
    num = room.split("_")[1]
    prefix = prefix or f"К{num}_Налёт"
    for i in range(blobs):
        ox = x + rng.uniform(-90, 90)
        oy = y + rng.uniform(-90, 90)
        ox, oy = clamp_room(room, ox, oy)
        if in_shaft(ox, oy):
            continue
        z = floor_z(ox, oy)
        if z is None:
            continue
        s = rng.uniform(1.1, 2.2)
        spawn(ox, oy, z + s * 18, (s, s * rng.uniform(0.8, 1.1), s * rng.uniform(0.5, 0.9)),
              mat_red, f"Growth_M2/{room}/02_Patina", prefix)
        stats["patina"] += 1


def clutch(room, x, y, eggs=None, prefix=None):
    """Кладка: масса + икринки (scale 0.375) + пустые оболочки. На сухом берегу."""
    num = room.split("_")[1]
    if in_shaft(x, y):
        return
    z = floor_z(x, y)
    if z is None:
        return
    eggs = eggs if eggs is not None else rng.randint(5, 8)
    mass_s = rng.uniform(1.6, 2.4)
    spawn(x, y, z + mass_s * 20, (mass_s, mass_s, mass_s * 0.8), mat_red,
          f"Growth_M2/{room}/03_Clutch", prefix or f"К{num}_Кладка")
    stats["clutch"] += 1
    for i in range(eggs):
        a = 6.283 * i / max(eggs, 1) + rng.uniform(-0.2, 0.2)
        ex = x + math.cos(a) * mass_s * 22
        ey = y + math.sin(a) * mass_s * 22
        ex, ey = clamp_room(room, ex, ey)
        if in_shaft(ex, ey):
            continue
        spawn(ex, ey, z + mass_s * 45 + rng.uniform(0, 25), (0.375, 0.375, 0.45),
              mat_yellow, f"Growth_M2/{room}/03_Clutch", f"К{num}_Икринка")
        stats["egg"] += 1
    for i in range(rng.randint(2, 4)):
        ex = x + rng.uniform(-70, 70)
        ey = y + rng.uniform(-70, 70)
        ex, ey = clamp_room(room, ex, ey)
        if in_shaft(ex, ey):
            continue
        ez = floor_z(ex, ey)
        if ez is None:
            continue
        spawn(ex, ey, ez + 15, (0.375, 0.375, 0.3), mat_pale,
              f"Growth_M2/{room}/03_Clutch", f"К{num}_Пустая_оболочка")
        stats["shell"] += 1


def water_edge_points(room, count):
    """Точки по кромке воды (на берегу, не в воде, не в шахте)."""
    pts = []
    for rect in WATER_RECTS.get(room, []):
        x0, y0, x1, y1 = rect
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
            if blocked(room, x, y):
                continue
            pts.append((x, y))
    return pts


def corner_points(room, count):
    pts = []
    for fx, fy in [(0.07, 0.07), (0.93, 0.07), (0.07, 0.93), (0.93, 0.93)]:
        x, y = room_point(room, fx, fy)
        if blocked(room, x, y):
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
        if str(actor.get_folder_path()).startswith("Growth_M2"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M2 growth cleanup: removed {removed}")

    for name in ROOMS:
        is_room = name.startswith("Room")
        if name in WET:
            # слизь только на сухих участках у стен (не на воде)
            slime_spots(name, 2)
            pts = water_edge_points(name, 8)
            for i, (x, y) in enumerate(pts):
                patina_cluster(name, x, y, blobs=rng.randint(4, 6))
                if i % 2 == 0:
                    clutch(name, x, y)
        else:
            slime_spots(name, 3 if is_room else 2)
            for x, y in corner_points(name, 2 if is_room else 1):
                patina_cluster(name, x, y)

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M2 growth placed: {stats}")


main()
