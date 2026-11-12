# Блокаут этажа -3 по layouts/floor_minus3_v3.json (цветной референс).
# Разная высота полов (мокрые зоны ниже), ступени в дверях с перепадом,
# водные каналы R02T->R02->R07->R10->Corr_1015, бассейны R5/R9/R16.
# Оборудование по референсу: насосы, компрессоры, теплообменники, клапаны, трубы.
# Кубы в см (делим на 100), цилиндры/сферы в м. Папки *_M3, префикс Н_.
import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(SCRIPT_DIR, "layouts", "floor_minus3_v3.json")
MAT_GRID = "/Game/TFPMovement/Demo/EpicContent/LevelPrototyping/Materials/MI_PrototypeGrid_Dark"
MAT_WATER = "/Game/WaterMaterials/Materials/M_PondScum"

with open(LAYOUT, "r", encoding="utf-8") as f:
    L = json.load(f)

Z0 = L["z0"]
H = L["wall_h"]
T = L["wall_t"]
PX = L["scale_m_per_px"] * 100.0
LP = L["lift"]["plan_px"]
LW = L["lift"]["world"]
WX = lambda px: (px - LP[0]) * PX + LW[0]
WY = lambda py: (py - LP[1]) * PX + LW[1]
DOOR_HALF_PX = 1.0 / L["scale_m_per_px"]

cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_grid = unreal.EditorAssetLibrary.load_asset(MAT_GRID)
mat_water = unreal.EditorAssetLibrary.load_asset(MAT_WATER)

counters = {}
stats = {"floor": 0, "ceil": 0, "wall": 0, "door": 0, "water": 0,
         "pump": 0, "tank": 0, "filter": 0, "pipe": 0, "props": 0, "stairs": 0}
ROOMS = {r["name"]: r for r in L["rooms"]}
MIN_DZ = min(r["dz"] for r in L["rooms"])


def Z(room):
    return Z0 + ROOMS[room]["dz"]


def spawn(asset, x, y, z, sx, sy, sz, folder, label, mat=None, rot=(0, 0, 0)):
    # rot = (pitch, yaw, roll) - передаём ТОЛЬКО ключами: позиционный порядок
    # конструктора unreal.Rotator - (roll, pitch, yaw) (проверено пробой 11.11)!
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(x, y, z),
        unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    if not actor:
        unreal.log_error(f"Spawn failed: {label}")
        return None
    if asset == cube:
        sx, sy, sz = sx / 100.0, sy / 100.0, sz / 100.0
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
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


def rect(name):
    r = ROOMS[name]
    return r["x0"], r["y0"], r["x1"], r["y1"]


def frac(name, fx, fy):
    x0, y0, x1, y1 = rect(name)
    return WX(x0 + (x1 - x0) * fx), WY(y0 + (y1 - y0) * fy)


def place_floors_ceilings():
    for name, r in ROOMS.items():
        cx, cy = WX((r["x0"] + r["x1"]) / 2), WY((r["y0"] + r["y1"]) / 2)
        w, d = (r["x1"] - r["x0"]) * PX, (r["y1"] - r["y0"]) * PX
        spawn(cube, cx, cy, Z(name) - 5, w, d, 10, "Structures_M3", f"Н_{name}_Пол", mat_grid)
        spawn(cube, cx, cy, Z0 + H + 5, w, d, 10, "Structures_M3", f"Н_{name}_Потолок", mat_grid)
        stats["floor"] += 1
        stats["ceil"] += 1


def union_intervals(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 0.6:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def place_walls():
    # стены от самого низкого пола до общего потолка - без щелей между уровнями
    wall_bottom = Z0 + MIN_DZ
    wall_top = Z0 + H
    wall_h = wall_top - wall_bottom
    wall_cz = (wall_bottom + wall_top) / 2
    lines = {}
    for r in L["rooms"]:
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        for axis, fixed, lo, hi in [("h", y0, x0, x1), ("h", y1, x0, x1),
                                    ("v", x0, y0, y1), ("v", x1, y0, y1)]:
            lines.setdefault((axis, round(fixed, 1)), []).append((lo, hi))
    doors_by_line = {}
    for d in L["doors"]:
        doors_by_line.setdefault((d["axis"], round(d["fixed"], 1)), []).append(d)
    for (axis, fixed), intervals in lines.items():
        merged = union_intervals(intervals)
        cuts = sorted(doors_by_line.get((axis, fixed), []), key=lambda d: d["pos"])
        cur_segments = [tuple(s) for s in merged]
        for d in cuts:
            p = d["pos"]
            zbase = Z0 + max(ROOMS[d["a"]]["dz"], ROOMS[d["b"]]["dz"])
            zlow = Z0 + min(ROOMS[d["a"]]["dz"], ROOMS[d["b"]]["dz"])
            new_segments = []
            placed = False
            for lo, hi in cur_segments:
                if lo - 0.6 <= p <= hi + 0.6 and not placed:
                    placed = True
                    if p - DOOR_HALF_PX - lo > 4:
                        new_segments.append((lo, p - DOOR_HALF_PX))
                    if hi - (p + DOOR_HALF_PX) > 4:
                        new_segments.append((p + DOOR_HALF_PX, hi))
                    for sgn in (-1, 1):
                        jp = p + sgn * DOOR_HALF_PX
                        jx, jy = (WX(jp), WY(fixed)) if axis == "h" else (WX(fixed), WY(jp))
                        jsx, jsy = (25, T * 100) if axis == "h" else (T * 100, 25)
                        spawn(cube, jx, jy, zbase + 110, jsx, jsy, 220,
                              "Blockout_M3/Doors", f"Н_Дверь_{d['a']}_{d['b']}_наличник")
                    cx, cy = (WX(p), WY(fixed)) if axis == "h" else (WX(fixed), WY(p))
                    lw = 2 * DOOR_HALF_PX * PX + 25
                    spawn(cube, cx, cy, zbase + 232, lw if axis == "h" else T * 100,
                          T * 100 if axis == "h" else lw, 25,
                          "Blockout_M3/Doors", f"Н_Дверь_{d['a']}_{d['b']}_перемычка")
                    # ступени при перепаде высот: со стороны нижнего помещения
                    delta = zbase - zlow
                    if delta > 1:
                        n_steps = max(2, round(delta / 25))
                        rise = delta / n_steps
                        depth_px = 0.45 / L["scale_m_per_px"]
                        # нижнее помещение: в какую сторону от стены идут ступени
                        low_room = d["a"] if ROOMS[d["a"]]["dz"] < ROOMS[d["b"]]["dz"] else d["b"]
                        lr = ROOMS[low_room]
                        for i in range(n_steps):
                            hgt = delta - rise * i
                            if axis == "h":
                                inward = 1 if (lr["y0"] + lr["y1"]) / 2 > fixed else -1
                                py = fixed + inward * (i + 0.5) * depth_px
                                spawn(cube, WX(p), WY(py), zlow + hgt / 2,
                                      2 * DOOR_HALF_PX * PX, depth_px * PX, hgt,
                                      "Blockout_M3/Doors", "Н_Дверь_ступень")
                            else:
                                inward = 1 if (lr["x0"] + lr["x1"]) / 2 > fixed else -1
                                px = fixed + inward * (i + 0.5) * depth_px
                                spawn(cube, WX(px), WY(p), zlow + hgt / 2,
                                      depth_px * PX, 2 * DOOR_HALF_PX * PX, hgt,
                                      "Blockout_M3/Doors", "Н_Дверь_ступень")
                    stats["door"] += 1
                else:
                    new_segments.append((lo, hi))
            cur_segments = new_segments
        for lo, hi in cur_segments:
            ln = (hi - lo) * PX
            if ln < 30:
                continue
            mid = (lo + hi) / 2
            cx, cy = (WX(mid), WY(fixed)) if axis == "h" else (WX(fixed), WY(mid))
            spawn(cube, cx, cy, wall_cz,
                  ln if axis == "h" else T * 100, T * 100 if axis == "h" else ln, wall_h,
                  "Structures_M3", "Н_Стена")
            stats["wall"] += 1


def pipe_run(room, p0, p1, z, diameter):
    cx, cy = WX((p0[0] + p1[0]) / 2), WY((p0[1] + p1[1]) / 2)
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * PX
    horiz = abs(p1[1] - p0[1]) < 0.6
    # труба лежит ТОЛЬКО с pitch (ось Y) = 90; направление - yaw: 0 вдоль X, 90 вдоль Y.
    # rot здесь (pitch, yaw, roll) - см. AGENTS.md §11; дамп хранит (roll, pitch, yaw).
    rot = (90, 0, 0) if horiz else (90, 90, 0)
    spawn(cyl, cx, cy, Z(room) + z, diameter, diameter, ln / 100.0,
          f"System_M3/{room}", "Н_Труба", rot=rot)
    stats["pipe"] += 1


def wall_pipes(room, z_list=(60,), diameter=0.6, sides="nswe"):
    """Трубы вдоль внутренних стен комнаты по периметру (по системе)."""
    x0, y0, x1, y1 = rect(room)
    for z in z_list:
        if "n" in sides:
            pipe_run(room, (x0 + 12, y0 + 12), (x1 - 12, y0 + 12), z, diameter)
        if "s" in sides:
            pipe_run(room, (x0 + 12, y1 - 12), (x1 - 12, y1 - 12), z, diameter)
        if "w" in sides:
            pipe_run(room, (x0 + 12, y0 + 12), (x0 + 12, y1 - 12), z, diameter)
        if "e" in sides:
            pipe_run(room, (x1 - 12, y0 + 12), (x1 - 12, y1 - 12), z, diameter)


def place_water():
    for w in L["water"]:
        room = w["room"]
        zw = Z(room) + w["depth"] * 100
        if w["kind"] == "cyl":
            spawn(cyl, WX(w["cx"]), WY(w["cy"]), zw, w["diam_m"], w["diam_m"], 0.08,
                  "Details_M3/" + room, "Н_Вода", mat_water)
        else:
            cx, cy = WX((w["x0"] + w["x1"]) / 2), WY((w["y0"] + w["y1"]) / 2)
            sx, sy = (w["x1"] - w["x0"]) * PX, (w["y1"] - w["y0"]) * PX
            spawn(cube, cx, cy, zw, sx, sy, 8, "Details_M3/" + room, "Н_Вода", mat_water)
        stats["water"] += 1
        if room == "Room_05":
            rim = 130
            for (ax0, ay0, ax1, ay1) in [(w["x0"], w["y0"], w["x1"], w["y0"]),
                                         (w["x0"], w["y1"], w["x1"], w["y1"]),
                                         (w["x0"], w["y0"], w["x0"], w["y1"]),
                                         (w["x1"], w["y0"], w["x1"], w["y1"])]:
                cx, cy = WX((ax0 + ax1) / 2), WY((ay0 + ay1) / 2)
                ln = max(ax1 - ax0, ay1 - ay0) * PX
                horiz = ay0 == ay1
                spawn(cube, cx, cy, Z(room) + rim / 2, ln if horiz else 20,
                      20 if horiz else ln, rim, "Details_M3/Room_05", "Н_Резервуар_борт")
            for i in range(6):
                px = w["x0"] + (w["x1"] - w["x0"]) * (0.1 + 0.8 * i / 5)
                spawn(cyl, WX(px), WY((w["y0"] + w["y1"]) / 2), Z(room) + 60, 0.8, 0.8, 2.4,
                      "Details_M3/Room_05", "Н_Резервуар_колонна")


def pump_group(room, fx, fy, big=False):
    s = 1.4 if big else 1.0
    x, y = frac(room, fx, fy)
    f = f"System_M3/{room}"
    z = Z(room)
    spawn(cube, x, y, z + 10 * s, 120 * s, 90 * s, 20, f, "Н_Насос_фундамент")
    spawn(cube, x, y, z + 45 * s, 80 * s, 60 * s, 70 * s, f, "Н_Насос_корпус")
    spawn(cyl, x, y, z + 115 * s, 0.55 * s, 0.55 * s, 1.4 * s, f, "Н_Насос_цилиндр")
    spawn(cyl, x - 160 * s, y, z + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_подача", rot=(90, 0, 0))
    spawn(cyl, x + 160 * s, y, z + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_отвод", rot=(90, 0, 0))
    spawn(sph, x + 310 * s, y, z + 45 * s, 0.5 * s, 0.5 * s, 0.5 * s, f, "Н_Задвижка")
    stats["pump"] += 1


def machine_group(room, fx, fy):
    """Компрессор/машина: блок + барабан сверху + отвод."""
    x, y = frac(room, fx, fy)
    f = f"System_M3/{room}"
    z = Z(room)
    spawn(cube, x, y, z + 60, 150, 120, 120, f, "Н_Машина_корпус")
    spawn(cyl, x, y, z + 150, 1.2, 1.2, 1.6, f, "Н_Машина_барабан")
    spawn(cyl, x + 140, y, z + 60, 0.4, 0.4, 2.4, f, "Н_Машина_отвод", rot=(90, 0, 0))
    stats["props"] += 1


def place_equipment():
    # R3 насосный зал А: центральный крупный насос + 2 поменьше + контур труб
    pump_group("Room_03", 0.5, 0.4, big=True)
    pump_group("Room_03", 0.28, 0.72)
    pump_group("Room_03", 0.72, 0.72)
    wall_pipes("Room_03", z_list=(60,), diameter=0.8, sides="nsw")
    wall_pipes("Room_03", z_list=(320,), diameter=0.35, sides="n")
    # R4 насосный зал В: 2 насоса + машина, самые толстые трубы
    pump_group("Room_04", 0.35, 0.35, big=True)
    pump_group("Room_04", 0.65, 0.35, big=True)
    machine_group("Room_04", 0.5, 0.72)
    wall_pipes("Room_04", z_list=(50,), diameter=2.0, sides="sw")
    # R5 резервуар: трубы вокруг бассейна + вентили
    wall_pipes("Room_05", z_list=(140,), diameter=0.6, sides="we")
    for i in range(2):
        vx, vy = frac("Room_05", 0.08, 0.3 + 0.35 * i)
        spawn(sph, vx, vy, Z("Room_05") + 140, 0.5, 0.5, 0.5, "System_M3/Room_05", "Н_Вентиль")
    # R6 цистерна реагентов на седлах (опасная зона)
    x0, y0, x1, y1 = rect("Room_06")
    cx, cy = frac("Room_06", 0.5, 0.55)
    length_m = (x1 - x0) * 0.7 * PX / 100.0
    spawn(cyl, cx, cy, Z("Room_06") + 70, 2.2, 2.2, length_m,
          "Details_M3/Room_06", "Н_Цистерна_реагентов", rot=(90, 0, 0))
    for fx in (0.25, 0.75):
        sx_, sy_ = frac("Room_06", fx, 0.55)
        spawn(cube, sx_, sy_, Z("Room_06") + 25, 60, 120, 50, "Details_M3/Room_06", "Н_Седло")
    pipe_run("Room_06", ((x0 + x1) / 2, (y0 + y1) / 2), ((x0 + x1) / 2, y0 + 20), 30, 0.5)
    stats["tank"] += 1
    # R7 канал: трубы вдоль восточной стены + вентиль у бассейна
    wall_pipes("Room_07", z_list=(80, 140), diameter=0.5, sides="e")
    vx, vy = frac("Room_07", 0.85, 0.85)
    spawn(sph, vx, vy, Z("Room_07") + 80, 0.5, 0.5, 0.5, "System_M3/Room_07", "Н_Вентиль")
    # R8 фильтрационная 1: ряд фильтров + коллектор
    for room, n in [("Room_08", 3), ("Room_09", 4)]:
        x0, y0, x1, y1 = rect(room)
        for i in range(n):
            fx = 0.15 + 0.7 * i / (n - 1)
            fx_, fy_ = frac(room, fx, 0.45)
            spawn(cyl, fx_, fy_, Z(room) + 90, 1.1, 1.1, 3.6, f"System_M3/{room}", "Н_Фильтр")
            px = x0 + (x1 - x0) * fx
            pipe_run(room, (px, y0 + (y1 - y0) * 0.45), (px, y0 + 25), 130, 0.35)
            stats["filter"] += 1
        pipe_run(room, (x0 + 20, y0 + 25), (x1 - 20, y0 + 25), 130, 0.7)
    # R9 дополнительно: стояки у восточной стены
    wall_pipes("Room_09", z_list=(70,), diameter=0.5, sides="e")
    # R10 круглый бассейн: колонна в центре, кольцо перил, радиальные трубы
    cx, cy = frac("Room_10", 0.5, 0.5)
    pcx = (rect("Room_10")[0] + rect("Room_10")[2]) / 2
    pcy = (rect("Room_10")[1] + rect("Room_10")[3]) / 2
    r_px = 3.9 / L["scale_m_per_px"]  # кольцо чуть шире бассейна 6.5 м
    for i in range(12):
        a = 6.283 * i / 12
        px, py = pcx + r_px * math.cos(a), pcy + r_px * math.sin(a)
        spawn(cube, WX(px), WY(py), Z("Room_10") + 55, 8, 8, 110, "System_M3/Room_10", "Н_Перила_стойка")
    for i in range(12):
        a = 6.283 * (i + 0.5) / 12
        px, py = pcx + r_px * math.cos(a), pcy + r_px * math.sin(a)
        seg = 2 * 3.9 * math.sin(3.1416 / 12) * 100
        spawn(cube, WX(px), WY(py), Z("Room_10") + 105, seg, 6, 8, "System_M3/Room_10", "Н_Перила_поручень",
              rot=(0, -math.degrees(a), 0))
    spawn(cyl, cx, cy, Z("Room_10") + 100, 1.5, 1.5, 4.0, "System_M3/Room_10", "Н_Центральная_колонна")
    for a in (0, 180):
        rad = math.radians(a)
        pipe_run("Room_10", (pcx, pcy), (pcx + r_px * 1.35 * math.cos(rad), pcy + r_px * 1.35 * math.sin(rad)), 15, 1.0)
    # R11 решётка запорных клапанов 4x3 + коллекторы по рядам
    for row in range(3):
        fy = 0.25 + 0.25 * row
        pipe_run("Room_11", (rect("Room_11")[0] + 20, rect("Room_11")[1] + (rect("Room_11")[3] - rect("Room_11")[1]) * fy),
                 (rect("Room_11")[2] - 20, rect("Room_11")[1] + (rect("Room_11")[3] - rect("Room_11")[1]) * fy), 120, 0.5)
        for col in range(4):
            vx, vy = frac("Room_11", 0.2 + 0.2 * col, fy)
            spawn(sph, vx, vy, Z("Room_11") + 120, 0.5, 0.5, 0.5, "System_M3/Room_11", "Н_Вентиль")
            spawn(cyl, vx, vy, Z("Room_11") + 60, 0.3, 0.3, 2.0, "System_M3/Room_11", "Н_Стояк")
    # R12 теплообменный узел: 3 вертикальных теплообменника + плотные трубы
    for i in range(3):
        hx, hy = frac("Room_12", 0.35 + 0.15 * i, 0.4)
        spawn(cyl, hx, hy, Z("Room_12") + 160, 1.6, 1.6, 3.2, "System_M3/Room_12", "Н_Теплообменник")
        spawn(sph, hx, hy, Z("Room_12") + 330, 0.4, 0.4, 0.4, "System_M3/Room_12", "Н_Вентиль")
        stats["tank"] += 1
    wall_pipes("Room_12", z_list=(60, 110, 160), diameter=0.6, sides="s")
    wall_pipes("Room_12", z_list=(80,), diameter=0.8, sides="e")
    for i in range(3):
        vx, vy = frac("Room_12", 0.88, 0.25 + 0.25 * i)
        spawn(sph, vx, vy, Z("Room_12") + 80, 0.5, 0.5, 0.5, "System_M3/Room_12", "Н_Вентиль")
    # R13 компрессорная: 2 компрессорных агрегата + трубы
    machine_group("Room_13", 0.3, 0.45)
    machine_group("Room_13", 0.7, 0.45)
    wall_pipes("Room_13", z_list=(90,), diameter=0.6, sides="n")
    stats["props"] += 0
    # R14 склад: стеллажи + ящики аккуратными рядами
    for row in range(2):
        for i in range(4):
            sx_, sy_ = frac("Room_14", 0.12 + 0.14 * i, 0.25 + 0.35 * row)
            spawn(cube, sx_, sy_, Z("Room_14") + 75, 60, 180, 150, "Details_M3/Room_14", "Н_Стеллаж")
    for i in range(3):
        for j in range(2):
            bx_, by_ = frac("Room_14", 0.78 + 0.07 * i, 0.3 + 0.2 * j)
            spawn(cube, bx_, by_, Z("Room_14") + 25, 60, 50, 50, "Details_M3/Room_14", "Н_Ящик")
    stats["props"] += 14
    # R16 трубы у восточной стены + вентили + стояки
    wall_pipes("Room_16", z_list=(60, 120), diameter=0.8, sides="e")
    wall_pipes("Room_16", z_list=(60,), diameter=1.2, sides="n")
    for i in range(4):
        vx, vy = frac("Room_16", 0.9, 0.2 + 0.2 * i)
        spawn(sph, vx, vy, Z("Room_16") + 90, 0.6, 0.6, 0.6, "System_M3/Room_16", "Н_Задвижка")
        spawn(cyl, vx, vy, Z("Room_16") + 60, 0.35, 0.35, 2.4, "System_M3/Room_16", "Н_Стояк")
    # потолочные трассы в коридорах
    for room, side in [("Room_02", "w"), ("Room_07", "e"), ("Corr_09", "n"),
                       ("Corr_12", "e"), ("Corr_1015", "w"), ("Room_15", "w"),
                       ("Room_02T", "n")]:
        x0, y0, x1, y1 = rect(room)
        if side == "w":
            pipe_run(room, (x0 + 10, y0 + 10), (x0 + 10, y1 - 10), 320, 0.35)
        elif side == "e":
            pipe_run(room, (x1 - 10, y0 + 10), (x1 - 10, y1 - 10), 320, 0.35)
        else:
            pipe_run(room, (x0 + 10, y0 + 10), (x1 - 10, y0 + 10), 320, 0.35)


def place_stairs():
    st = L["stairs"]
    room = st["room"]
    x0, y0, x1, y1 = rect(room)
    cx_px = (x0 + x1) / 2
    n = st["steps"]
    rise = st["rise_cm"]
    depth = 0.45
    depth_px = depth / L["scale_m_per_px"]
    start_py = y1 - 25
    for i in range(n):
        py = start_py - (i + 0.5) * depth_px
        h = rise * (i + 1)
        spawn(cube, WX(cx_px), WY(py), Z(room) + h / 2, st["width_m"] * 100, depth * 100, h,
              "Blockout_M3/Room_15", "Н_Лестница_ступень")
        stats["stairs"] += 1
    top_py = start_py - n * depth_px
    spawn(cube, WX(cx_px), WY(top_py - 12), Z(room) + rise * n - 5, st["width_m"] * 100, 180, 10,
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
    unreal.log(f"M3 v3 blockout placed: {stats}")


main()
