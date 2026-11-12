# Блокаут этажа -3 (насосная станция) по layouts/floor_minus3_blockout.json.
# Архитектура: полы, потолки, стены с дверными проёмами, лестница в R15, вода.
# Системы: насосные группы, резервуары, фильтры, коллекторы, трубы вдоль стен.
# Все объекты - в папках *_M3, префикс имён Н.. Перезапуск: сначала чистит *_M3.
import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(SCRIPT_DIR, "layouts", "floor_minus3_blockout.json")
MAT_GRID = "/Game/TFPMovement/Demo/EpicContent/LevelPrototyping/Materials/MI_PrototypeGrid_Dark"
MAT_WATER = "/Game/WaterMaterials/Materials/M_PondScum"
MAT_GROWTH_RED = "/Game/MY_Content/Materials/M_Growth_Red"

with open(LAYOUT, "r", encoding="utf-8") as f:
    L = json.load(f)

Z0 = L["z0"]            # 600
H = L["wall_h"]         # 400
T = L["wall_t"] * 100   # 50 см
WX = lambda x: (x - L["lift"]["plan_x"]) * 100.0 + L["lift"]["world_x"]
WY = lambda y: (y - L["lift"]["plan_y"]) * 100.0 + L["lift"]["world_y"]

cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_grid = unreal.EditorAssetLibrary.load_asset(MAT_GRID)
mat_water = unreal.EditorAssetLibrary.load_asset(MAT_WATER)
mat_red = unreal.EditorAssetLibrary.load_asset(MAT_GROWTH_RED)

counters = {}
stats = {"floor": 0, "ceil": 0, "wall": 0, "door": 0, "water": 0,
         "pump": 0, "tank": 0, "filter": 0, "pipe": 0, "props": 0, "stairs": 0}


def spawn(asset, x, y, z, sx, sy, sz, folder, label, mat=None, rot=(0, 0, 0)):
    # rot = (pitch, yaw, roll) - передаём ТОЛЬКО ключами: позиционный порядок
    # конструктора unreal.Rotator - (roll, pitch, yaw) (проверено пробой 11.11)!
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(x, y, z),
        unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    if not actor:
        unreal.log_error(f"Spawn failed: {label}")
        return None
    # кубы: размеры приходят в см (базовый куб 1 м), цилиндры/сферы - уже в м
    if asset == cube:
        sx, sy, sz = sx / 100.0, sy / 100.0, sz / 100.0
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    key = label
    n = counters.get(key, 0) + 1
    counters[key] = n
    actor.set_actor_label(f"{key}_{n:02d}")
    actor.set_folder_path(folder)
    if mat:
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, mat)
    return actor


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        f = str(actor.get_folder_path())
        if f.endswith("_M3") or "_M3/" in f:
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M3 cleanup: removed {removed}")


def box(x0, y0, x1, y1):
    return WX((x0 + x1) / 2), WY((y0 + y1) / 2), (x1 - x0) * 100, (y1 - y0) * 100


def place_floors_ceilings():
    for r in L["rooms"]:
        cx, cy, w, d = box(r["x0"], r["y0"], r["x1"], r["y1"])
        spawn(cube, cx, cy, Z0 - 5, w, d, 10, "Structures_M3", f"Н_{r['name']}_Пол", mat_grid)
        spawn(cube, cx, cy, Z0 + H + 5, w, d, 10, "Structures_M3", f"Н_{r['name']}_Потолок", mat_grid)
        stats["floor"] += 1
        stats["ceil"] += 1


def edges_and_doors():
    """Уникальные рёбра комнат + распределение дверей по рёбрам."""
    edges = {}
    for r in L["rooms"]:
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                     ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
            key = (tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in b))
            rkey = (key[1], key[0])
            edges.setdefault(rkey if rkey in edges else key, [])
    door_map = {}
    for d in L["doors"]:
        door_map.setdefault(round(d["y"] if d["axis"] == "h" else d["x"], 1), []).append(d)
    return edges, door_map


def place_walls():
    edges, door_map = edges_and_doors()
    assigned = set()  # дверь закрепляется за первым подходящим ребром
    for (a, b) in edges:
        horiz = abs(a[1] - b[1]) < 0.01
        fixed = a[1] if horiz else a[0]
        lo, hi = sorted((a[0], b[0])) if horiz else sorted((a[1], b[1]))
        # двери на этом рёбре
        cuts = []
        for pos, ds in door_map.items():
            for d in ds:
                if id(d) in assigned:
                    continue
                if horiz and d["axis"] == "h" and abs(d["y"] - fixed) < 0.26:
                    p = d["x"]
                    if lo - 0.5 <= p <= hi + 0.5:
                        cuts.append((p, d))
                if not horiz and d["axis"] == "v" and abs(d["x"] - fixed) < 0.26:
                    p = d["y"]
                    if lo - 0.5 <= p <= hi + 0.5:
                        cuts.append((p, d))
        cuts.sort()
        for _, d in cuts:
            assigned.add(id(d))
        cur = lo
        segments = []
        for pos, d in cuts:
            if pos - 1.2 > cur:
                segments.append((cur, pos - 1.0))
            segments.append(("door", pos, d))
            cur = pos + 1.0
        if hi - 0.2 > cur:
            segments.append((cur, hi))
        for seg in segments:
            if seg[0] == "door":
                _, pos, d = seg
                cx = WX(pos) if horiz else WX(fixed)
                cy = WY(fixed) if horiz else WY(pos)
                # наличники по бокам и перемычка над проёмом
                jx, jy = (WX(pos - 1.0), WY(fixed)) if horiz else (WX(fixed), WY(pos - 1.0))
                spawn(cube, jx, jy, Z0 + 110, 25, T, 220, "Blockout_M3/Doors", "Н_Дверь_наличник", rot=(0, 0, 0))
                jx, jy = (WX(pos + 1.0), WY(fixed)) if horiz else (WX(fixed), WY(pos + 1.0))
                spawn(cube, jx, jy, Z0 + 110, 25, T, 220, "Blockout_M3/Doors", "Н_Дверь_наличник")
                spawn(cube, cx, cy, Z0 + 232, 225, T, 25, "Blockout_M3/Doors", "Н_Дверь_перемычка")
                stats["door"] += 1
            else:
                s, e = seg
                mid, ln = (s + e) / 2, (e - s) * 100
                if ln < 30:
                    continue
                cx = WX(mid) if horiz else WX(fixed)
                cy = WY(fixed) if horiz else WY(mid)
                spawn(cube, cx, cy, Z0 + H / 2,
                      ln if horiz else T, T if horiz else ln, H,
                      "Structures_M3", "Н_Стена")
                stats["wall"] += 1


def place_water():
    for w in L["water"]:
        cx, cy = WX(w["cx"]), WY(w["cy"])
        spawn(cube, cx, cy, w["z"], w["sx"] * 100, w["sy"] * 100, 8,
              "Details_M3/" + w["room"], "Н_Вода", mat_water)
        stats["water"] += 1
    # резервуар R5: ограждающие стенки бассейна и колонны в воде
    for w in L["water"]:
        if w["room"] != "Room_05":
            continue
        x0 = w["cx"] - w["sx"] / 2
        x1 = w["cx"] + w["sx"] / 2
        y0 = w["cy"] - w["sy"] / 2
        y1 = w["cy"] + w["sy"] / 2
        rim = 130
        for (ax0, ay0, ax1, ay1) in [(x0, y0, x1, y0), (x0, y1, x1, y1),
                                     (x0, y0, x0, y1), (x1, y0, x1, y1)]:
            cx, cy = WX((ax0 + ax1) / 2), WY((ay0 + ay1) / 2)
            ln = (max(ax1 - ax0, ay1 - ay0)) * 100
            horiz = ay0 == ay1
            spawn(cube, cx, cy, Z0 + rim / 2, ln if horiz else 20, 20 if horiz else ln, rim,
                  "Details_M3/Room_05", "Н_Резервуар_борт")
        for i in range(6):
            px = WX(x0 + 1.5 + (w["sx"] - 3) * (i / 5))
            spawn(cyl, px, WY(w["cy"]), Z0 + 60, 0.8, 0.8, 2.4,
                  "Details_M3/Room_05", "Н_Резервуар_колонна")


def pump_group(room, x, y, big=False):
    """Насос как агрегат: фундамент, корпус, цилиндр, подача/отвод, задвижка."""
    s = 1.4 if big else 1.0
    f = f"System_M3/{room}"
    spawn(cube, WX(x), WY(y), Z0 + 10 * s, 120 * s, 90 * s, 20, f, "Н_Насос_фундамент")
    spawn(cube, WX(x), WY(y), Z0 + 45 * s, 80 * s, 60 * s, 70 * s, f, "Н_Насос_корпус")
    spawn(cyl, WX(x), WY(y), Z0 + (80 + 35) * s, 0.55 * s, 0.55 * s, 1.4 * s, f, "Н_Насос_цилиндр")
    # подача/отвод по оси x
    spawn(cyl, WX(x - 1.6 * s), WY(y), Z0 + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_подача", rot=(90, 0, 0))
    spawn(cyl, WX(x + 1.6 * s), WY(y), Z0 + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_отвод", rot=(90, 0, 0))
    spawn(sph, WX(x + 3.1 * s), WY(y), Z0 + 45 * s, 0.5 * s, 0.5 * s, 0.5 * s, f, "Н_Задвижка")
    stats["pump"] += 1


def pipe_run(room, x0, y0, x1, y1, z, diameter, along_wall=True):
    """Прямой горизонтальный участок трубы."""
    cx, cy = WX((x0 + x1) / 2), WY((y0 + y1) / 2)
    ln = math.hypot(x1 - x0, y1 - y0) * 100
    horiz = abs(y1 - y0) < 0.01
    # труба лежит с pitch (ось Y) = 90; направление - yaw: 0 вдоль X, 90 вдоль Y (см. AGENTS.md §11)
    spawn(cyl, cx, cy, Z0 + z, diameter, diameter, ln / 100,
          f"System_M3/{room}", "Н_Труба", rot=(90, 0, 0) if horiz else (90, 90, 0))
    stats["pipe"] += 1


def place_equipment():
    # R3 насосный зал А: ряд из 3 насосов + коллектор
    for i, x in enumerate((8, 18, 28)):
        pump_group("Room_03", x, 20, big=False)
    pipe_run("Room_03", 5, 26, 35, 26, 40, 1.4)   # коллектор вдоль зала
    pipe_run("Room_03", 8, 26, 8, 21.5, 40, 0.6)
    pipe_run("Room_03", 18, 26, 18, 21.5, 40, 0.6)
    pipe_run("Room_03", 28, 26, 28, 21.5, 40, 0.6)
    # R4 насосный зал В: 2 крупных насоса + центральная машина, самые толстые трубы
    pump_group("Room_04", 55, 20, big=True)
    pump_group("Room_04", 70, 20, big=True)
    spawn(cube, WX(62.5), WY(26), Z0 + 60, 150, 120, 120, "System_M3/Room_04", "Н_Машина_центральная")
    spawn(cyl, WX(62.5), WY(26), Z0 + 150, 1.2, 1.2, 1.6, "System_M3/Room_04", "Н_Машина_барабан")
    pipe_run("Room_04", 47, 28.5, 78, 28.5, 50, 2.0)
    pipe_run("Room_04", 55, 28.5, 55, 22.5, 50, 0.8)
    pipe_run("Room_04", 70, 28.5, 70, 22.5, 50, 0.8)
    # R6 резервуар реагентов: горизонтальная цистерна на седлах
    spawn(cyl, WX(20), WY(36), Z0 + 70, 2.2, 2.2, 26, "Details_M3/Room_06", "Н_Цистерна_реагентов", rot=(90, 0, 0))
    spawn(cube, WX(10), WY(36), Z0 + 25, 60, 120, 50, "Details_M3/Room_06", "Н_Седло")
    spawn(cube, WX(30), WY(36), Z0 + 25, 60, 120, 50, "Details_M3/Room_06", "Н_Седло")
    pipe_run("Room_06", 20, 36, 20, 32.5, 30, 0.5)
    stats["tank"] += 1
    # R8/R9 фильтрационные камеры: ряды фильтров с общим коллектором
    for room, xs in [("Room_08", (57, 62, 67)), ("Room_09", (78, 84, 90, 96))]:
        for x in xs:
            spawn(cyl, WX(x), WY(36), Z0 + 90, 1.1, 1.1, 3.6, f"System_M3/{room}", "Н_Фильтр")
            pipe_run(room, x, 36, x, 33.5, 130, 0.35)
            stats["filter"] += 1
        pipe_run(room, xs[0] - 2, 33, xs[-1] + 2, 33, 130, 0.7)
    # R10 центральный узел: кольцо перил + центральная колонна + радиальные трубы
    ring_cx, ring_cy, ring_r = 51, 64, 9
    for i in range(12):
        a = 6.283 * i / 12
        px, py = ring_cx + ring_r * math.cos(a), ring_cy + ring_r * math.sin(a)
        spawn(cube, WX(px), WY(py), Z0 + 55, 8, 8, 110, "System_M3/Room_10", "Н_Перила_стойка")
    for i in range(12):
        a = 6.283 * (i + 0.5) / 12
        px, py = ring_cx + ring_r * math.cos(a), ring_cy + ring_r * math.sin(a)
        seg = 2 * ring_r * math.sin(3.1416 / 12) * 100
        spawn(cube, WX(px), WY(py), Z0 + 105, seg, 6, 8, "System_M3/Room_10", "Н_Перила_поручень", rot=(0, 0, -math.degrees(a)))
    spawn(cyl, WX(ring_cx), WY(ring_cy), Z0 + 100, 1.5, 1.5, 4.0, "System_M3/Room_10", "Н_Центральная_колонна")
    for a in (0, 90, 180, 270):
        rad = math.radians(a)
        pipe_run("Room_10", ring_cx, ring_cy,
                 ring_cx + 12 * math.cos(rad), ring_cy + 12 * math.sin(rad), 15, 1.0)
    # R11 узел ввода реагентов: задвижки на стене
    for i in range(4):
        spawn(sph, WX(8 + i * 4), WY(41.2), Z0 + 120, 0.5, 0.5, 0.5, "System_M3/Room_11", "Н_Вентиль")
        spawn(cyl, WX(8 + i * 4), WY(41.2), Z0 + 60, 0.3, 0.3, 2.0, "System_M3/Room_11", "Н_Стояк")
    pipe_run("Room_11", 6, 41.2, 22, 41.2, 120, 0.5)
    # R13 комната отдыха: стол, лавки, шкафы
    spawn(cube, WX(14), WY(64), Z0 + 45, 160, 90, 8, "Details_M3/Room_13", "Н_Стол")
    spawn(cube, WX(14), WY(60.5), Z0 + 25, 160, 30, 40, "Details_M3/Room_13", "Н_Лавка")
    spawn(cube, WX(14), WY(67.5), Z0 + 25, 160, 30, 40, "Details_M3/Room_13", "Н_Лавка")
    for i in range(3):
        spawn(cube, WX(4 + i * 2), WY(74.5), Z0 + 90, 60, 40, 180, "Details_M3/Room_13", "Н_Шкаф")
    stats["props"] += 6
    # R14 склад: стеллажи + штабеля ящиков аккуратными рядами
    for r in range(2):
        for i in range(4):
            spawn(cube, WX(8 + i * 6), WY(80 + r * 5), Z0 + 75, 60, 180, 150,
                  "Details_M3/Room_14", "Н_Стеллаж")
    for i in range(3):
        for j in range(2):
            spawn(cube, WX(30 + i * 3), WY(84 + j * 2.2), Z0 + 25, 60, 50, 50,
                  "Details_M3/Room_14", "Н_Ящик")
    stats["props"] += 14
    # R16 сливной тоннель: трубы вдоль стен, задвижки
    pipe_run("Room_16", 64, 80, 101, 80, 60, 1.2)
    pipe_run("Room_16", 64, 98, 101, 98, 60, 1.2)
    for i in range(3):
        spawn(sph, WX(70 + i * 12), WY(80), Z0 + 60, 0.6, 0.6, 0.6, "System_M3/Room_16", "Н_Задвижка")
    # Вдоль стен коридоров и залов - тонкие трубы и кабели (под потолком)
    for room, x0, y0, x1, y1 in [
        ("Room_02", 38.6, 10, 38.6, 49), ("Room_07", 39, 33, 39, 49),
        ("Room_12", 67, 41, 102, 41), ("Room_03", 3, 10, 3, 31),
        ("Room_04", 77, 10, 77, 31), ("Room_13", 3, 57, 3, 75),
        ("Room_14", 3, 77, 3, 91), ("Room_15", 61, 79, 61, 105),
    ]:
        pipe_run(room, x0, y0, x1, y1, 320, 0.35)
        pipe_run(room, x0 + 0.5, y0, x1 + 0.5 if x0 == x1 else y1, y1 if x0 == x1 else y1, 300, 0.12)


def place_stairs():
    st = L["stairs"]
    x, y, w = st["x"], st["y"], st["width"]
    n, rise = st["steps"], st["rise"]
    depth = 0.45
    for i in range(n):
        sy = y + (i + 0.5) * depth
        h = rise * (i + 1)
        spawn(cube, WX(x), WY(sy), Z0 + h / 2, w * 100, depth * 100, h,
              "Blockout_M3/Room_15", "Н_Лестница_ступень")
        stats["stairs"] += 1
    # площадка вверху у северной стены R15
    spawn(cube, WX(x), WY(y - 1.5), Z0 + rise * n - 5, w * 100, 300, 10,
          "Blockout_M3/Room_15", "Н_Лестница_площадка")


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    place_floors_ceilings()
    place_walls()
    place_water()
    place_equipment()
    place_stairs()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M3 blockout placed: {stats}")


main()
