import unreal
import random
import math

LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
SPHERE = "/Engine/BasicShapes/Sphere"

MAT_SLIME = "/Game/WaterMaterials/Materials/M_PondScum"
MAT_RED = "/Game/MY_Content/Materials/M_Growth_Red"
MAT_YELLOW = "/Game/MY_Content/Materials/M_Growth_Yellow"
MAT_PALE = "/Game/MY_Content/Materials/M_Growth_Pale"

random.seed(20261103)

R = 50.0  # радиус базовой сферы, см

# Центры комнат и уровни пола (из floor_minus4_details.json)
ROOMS = {
    "Room_01": (100, 2100, 0), "Room_02": (1835, 155, 5),
    "Room_03": (3065, 185, 30), "Room_04": (4540, 1495, 55),
    "Room_05": (3565, 1885, 55), "Room_06": (1860, 1625, -95),
    "Room_07": (4175, 3390, 30), "Room_08": (4465, 4950, -5),
    "Room_09": (2940, 5145, -90), "Room_10": (2500, 3400, -45),
    "Room_11": (855, 5330, -145), "Room_12": (195, 3790, -45),
    "Room_13": (-35, 2580, -45), "Room_14": (-95, 1630, -45),
    "Corridor_to_07": (4275, 2650, 30),
}
PREFIX = {f"Room_{i:02d}": f"К{i:02d}" for i in range(1, 15)}
PREFIX["Corridor_to_07"] = "КК1"

# R1 уже заполнена вручную скриптом place_growth_r1.py - туда не лезем
R1_RECT = (-650, 700, 1400, 2420)

# Эпицентр: отстойник R6
TANK = (1860.0, 1625.0)
WATER_Z = -85.0
BRIDGES = ((1860.0, 100.0), (1820.0, 100.0))  # мостик СЮ: |x-1860|, мостик ЗВ: |y-1820|

mesh_asset = unreal.EditorAssetLibrary.load_asset(SPHERE)
mat_slime = unreal.EditorAssetLibrary.load_asset(MAT_SLIME)
mat_red = unreal.EditorAssetLibrary.load_asset(MAT_RED)
mat_yellow = unreal.EditorAssetLibrary.load_asset(MAT_YELLOW)
mat_pale = unreal.EditorAssetLibrary.load_asset(MAT_PALE)

counters = {}
stats = {"slime": 0, "column": 0, "patina": 0, "clutch": 0, "egg": 0,
         "shell": 0, "trace_ok": 0, "trace_fail": 0}
all_actors = []
ignore_for_trace = []
doors = []
world = None


def nearest_room(x, y):
    best, bd = None, 1e18
    for name, (cx, cy, cz) in ROOMS.items():
        d = (x - cx) ** 2 + (y - cy) ** 2
        if d < bd:
            best, bd = name, d
    return best


def floor_z(x, y):
    room = nearest_room(x, y)
    rz = ROOMS[room][2]
    if world is not None:
        hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, rz + 120), unreal.Vector(x, y, rz - 600),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignore_for_trace,
            unreal.DrawDebugTrace.NONE, True)
        if hit:
            stats["trace_ok"] += 1
            return hit.to_tuple()[5].z
        stats["trace_fail"] += 1
        return None  # пола нет - точка вне комнат, туда не ставим
    stats["trace_fail"] += 1
    return float(rz)


def near_door(x, y, dist=200.0):
    return any((x - dx) ** 2 + (y - dy) ** 2 < dist * dist for dx, dy in doors)


def in_r1(x, y):
    x0, x1, y0, y1 = R1_RECT
    return x0 <= x <= x1 and y0 <= y <= y1


def spawn(x, y, z, sx, sy, sz, material, room, stage, prefix):
    folder = f"Growth/{room}/{stage}"
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        mesh_asset, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
    if not actor:
        unreal.log_error(f"Spawn failed: {prefix} {(x, y, z)}")
        return None
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(prefix, 0) + 1
    counters[prefix] = n
    actor.set_actor_label(f"{prefix}_{n:02d}")
    actor.set_folder_path(folder)
    if material:
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, material)
    return actor


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        folder = str(actor.get_folder_path())
        if folder.startswith("Growth/") and not folder.startswith("Growth/Room_01"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"Growth all cleanup: removed {removed}")


def place_slime_everywhere():
    for a in all_actors:
        if a["folder"] != "Structures" or not a["label"].startswith("LevelBorder"):
            continue
        cx, cy, cz = a["loc"]
        length = a["scale"][0] * 100.0
        thick = a["scale"][1] * 100.0
        if length < 150:
            continue
        yaw = math.radians(a["rot"][1])
        cos_y, sin_y = math.cos(yaw), math.sin(yaw)
        n = min(3, max(1, int(length / 500)))
        for side in (1, -1):
            for _ in range(n):
                t = random.uniform(-length / 2 + 60, length / 2 - 60)
                off = side * (thick / 2 + random.uniform(35, 95))
                x = cx + t * cos_y - off * sin_y
                y = cy + t * sin_y + off * cos_y
                if in_r1(x, y) or near_door(x, y):
                    continue
                room = nearest_room(x, y)
                sz = random.uniform(0.04, 0.07)
                fz = floor_z(x, y)
                if fz is None:
                    continue
                z = fz + R * sz * 0.5
                spawn(x, y, z, random.uniform(1.2, 2.6), random.uniform(1.0, 2.0),
                      sz, mat_slime, room, "01_Slime", f"{PREFIX[room]}_Слизь")
                stats["slime"] += 1


def on_bridge(x, y):
    return abs(x - BRIDGES[0][0]) < BRIDGES[0][1] or abs(y - BRIDGES[1][0]) < BRIDGES[1][1]


def place_epicenter():
    room = "Room_06"
    cx, cy = TANK

    # Высокие органические колонны (до 3 м) из воды у края отстойника
    for ang in (30, 75, 135, 200, 230, 320):
        rad = math.radians(ang)
        x = cx + 1050 * math.cos(rad)
        y = cy + 1050 * math.sin(rad)
        height = random.uniform(220, 300)
        spawn(x, y, WATER_Z + 20, 1.6, 1.6, 0.8, mat_red, room, "02_Patina", "К06_Налёт")
        stats["patina"] += 1
        sz = height / 100.0
        spawn(x, y, WATER_Z + height / 2, 0.7, 0.7, sz, mat_red, room, "02_Patina", "К06_Нарост_колонна")
        stats["column"] += 1
        # комки налёта у основания колонны
        for _ in range(4):
            a2 = random.uniform(0, 6.283)
            r2 = random.uniform(60, 140)
            px, py = x + r2 * math.cos(a2), y + r2 * math.sin(a2)
            if on_bridge(px, py):
                continue
            s = random.uniform(0.35, 0.7)
            spawn(px, py, WATER_Z + R * s * 0.4, s, s, s * 0.7, mat_red, room, "02_Patina", "К06_Налёт")
            stats["patina"] += 1

    # Крупные кладки рядом с насосами (на кольцевой площадке)
    pumps = [(2284.264, 2379.264), (1435.736, 2379.264),
             (1435.736, 1225.736), (2269.264, 1225.736)]
    for px, py in pumps:
        dx, dy = px - cx, py - cy
        d = math.hypot(dx, dy)
        nx, ny = dx / d, dy / d
        tx, ty = -ny, nx
        kx = px + nx * 180 + tx * 120
        ky = py + ny * 180 + ty * 120
        gz = floor_z(kx, ky)
        if gz is None:
            gz = float(ROOMS[room][2])
        mass_top = 0.0
        for _ in range(2):
            sx, sy, sz = random.uniform(1.4, 1.8), random.uniform(1.2, 1.6), random.uniform(0.7, 0.9)
            spawn(kx + random.uniform(-40, 40), ky + random.uniform(-40, 40),
                  gz + R * sz * 0.8, sx, sy, sz, mat_red, room, "03_Clutch", "К06_Кладка")
            stats["clutch"] += 1
            mass_top = max(mass_top, R * sz * 1.6)
        for _ in range(random.randint(3, 4)):
            a2 = random.uniform(0, 6.283)
            r2 = random.uniform(40, 90)
            spawn(kx + r2 * math.cos(a2), ky + r2 * math.sin(a2),
                  gz + mass_top * random.uniform(0.5, 0.85),
                  random.uniform(0.35, 0.55), random.uniform(0.3, 0.5), random.uniform(0.18, 0.28),
                  mat_pale, room, "03_Clutch", "К06_Пустая_оболочка")
            stats["shell"] += 1
        for _ in range(random.randint(6, 8)):
            s = random.uniform(0.18, 0.26)
            a2 = random.uniform(0, 6.283)
            r2 = random.uniform(0, 70)
            spawn(kx + r2 * math.cos(a2), ky + r2 * math.sin(a2),
                  gz + mass_top * random.uniform(0.7, 1.0) + R * s * 0.5,
                  s, s, s * 1.15, mat_yellow, room, "03_Clutch", "К06_Икринка")
            stats["egg"] += 1
        for _ in range(4):
            a2 = random.uniform(0, 6.283)
            r2 = random.uniform(90, 160)
            gx, gy = kx + r2 * math.cos(a2), ky + r2 * math.sin(a2)
            s = random.uniform(0.4, 0.8)
            fz = floor_z(gx, gy)
            if fz is None:
                continue
            spawn(gx, gy, fz + R * s * 0.4, s, s, s * 0.6,
                  mat_red, room, "02_Patina", "К06_Налёт")
            stats["patina"] += 1

    # Слизь на поверхности воды у краёв отстойника
    placed_water = 0
    attempts = 0
    while placed_water < 8 and attempts < 60:
        attempts += 1
        a2 = random.uniform(0, 6.283)
        r2 = random.uniform(700, 1000)
        x, y = cx + r2 * math.cos(a2), cy + r2 * math.sin(a2)
        if on_bridge(x, y):
            continue
        sz = random.uniform(0.05, 0.08)
        spawn(x, y, WATER_Z + 2, random.uniform(1.5, 2.5), random.uniform(1.2, 2.0), sz,
              mat_slime, room, "01_Slime", "К06_Слизь")
        stats["slime"] += 1
        placed_water += 1


def main():
    global all_actors, ignore_for_trace, doors, world
    unreal.EditorLevelLibrary.load_level(LEVEL)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = sub.get_all_level_actors()
    all_actors = []
    doors = []
    for a in actors:
        all_actors.append({
            "label": a.get_actor_label(),
            "folder": str(a.get_folder_path()),
            "loc": [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z],
            "rot": [a.get_actor_rotation().pitch, a.get_actor_rotation().yaw, a.get_actor_rotation().roll],
            "scale": [a.get_actor_scale3d().x, a.get_actor_scale3d().y, a.get_actor_scale3d().z],
        })
        if a.get_folder_path() != unreal.Name("Structures"):
            ignore_for_trace.append(a)
        if a.get_actor_label().endswith("_BP") or a.get_actor_label().endswith("_BP2"):
            loc = a.get_actor_location()
            doors.append((loc.x, loc.y))
    try:
        world = unreal.EditorLevelLibrary.get_editor_world()
    except Exception as exc:
        unreal.log_warning(f"No editor world for traces: {exc}")
        world = None
    unreal.log(f"Doors found: {len(doors)}, world: {world is not None}")

    cleanup()
    place_slime_everywhere()
    place_epicenter()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"Growth all placed: {stats}")


main()
